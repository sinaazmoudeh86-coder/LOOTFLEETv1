// Loot Fleet v2 · Black Market: one-time ship purchases on the website (Stripe Checkout) → bm_own_v2
//
// POST with the pilot's Supabase session (Authorization: Bearer <access token>):
//   {buy: sku}       → {url}: a Stripe Checkout page for that ship, for this pilot. {own, sku} if the pilot owns it already.
//   {claim: session} → back from Checkout: the session must be paid, unrefunded and made for this pilot. Grants the ship → {own, sku}.
//                      {pending: true, own} while the payment has not settled yet.
//   {restore: true}  → finds this pilot's paid, unrefunded Black Market payments in Stripe and grants anything missing → {own}.
//
// The browser only ever names a ship. Prices, names and what a payment is worth are decided here.
// A ship is granted in two places, so a closed tab cannot lose a purchase: here (claim) and in stripe-webhook-v2
// (checkout.session.completed). Both write the same row, keyed by pilot and ship; the second write is a no-op.
//
// Test hook: header x-lf-key = FEED_KEY plus body.uid acts as that pilot. It can open a Checkout page or re-run claim/restore
// for that pilot; it cannot grant a ship that was not paid for.
//
// Secrets: STRIPE_SECRET_KEY, FEED_KEY (SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are built in).
// Deploy with Verify JWT OFF; the function checks the session itself.
import Stripe from "https://esm.sh/stripe@14.25.0?target=deno";
import { createClient } from "https://esm.sh/@supabase/supabase-js@2.45.4";

const stripe = new Stripe(Deno.env.get("STRIPE_SECRET_KEY") ?? "", { apiVersion: "2024-04-10", httpClient: Stripe.createFetchHttpClient() });
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const SITE = "https://lootfleet.com";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-lf-key", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { ...CORS, "content-type": "application/json" } });
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const SESSION = /^cs_(live|test)_[A-Za-z0-9]{8,250}$/;

// The catalogue. cents is the price in US cents. Keep in step with the game (SHIPS[k].bm.usd) and stripe-webhook-v2 (BM_SKUS).
const SHIPS: Record<string, { name: string; cents: number; level: string }> = {
  nightshade: { name: "Nightshade", cents: 700, level: "Carrier level" },
  hemlock: { name: "Hemlock", cents: 4000, level: "Supercarrier level" },
  basilisk: { name: "Basilisk", cents: 18900, level: "Titan level" },
};

async function owned(uid: string): Promise<string[]> {
  const { data, error } = await db.from("bm_own_v2").select("sku").eq("user_id", uid);
  if (error) throw error;
  return (data || []).map((r: { sku: string }) => r.sku);
}

// One row per pilot and ship. A second grant of the same ship changes nothing.
async function grant(uid: string, sku: string, ref: string, amount: number | null) {
  const { error } = await db.from("bm_own_v2").upsert({ user_id: uid, sku, src: "stripe", ref, amount }, { onConflict: "user_id,sku", ignoreDuplicates: true });
  if (error) throw error;
}

// A payment counts when it succeeded and has not been refunded or disputed.
function settled(pi: Stripe.PaymentIntent): boolean {
  if (pi.status !== "succeeded") return false;
  const ch = pi.latest_charge as Stripe.Charge | string | null;
  if (ch && typeof ch === "object") return !ch.refunded && !(ch.amount_refunded > 0) && !ch.disputed;
  return true;
}

async function buy(uid: string, email: string | null, sku: string) {
  const ship = SHIPS[sku];
  if (!ship) return json({ error: "That ship is not for sale." }, 400);
  const have = await owned(uid);
  if (have.includes(sku)) return json({ own: have, sku });
  const meta = { kind: "bm", sku, uid };
  const s = await stripe.checkout.sessions.create({
    mode: "payment",
    line_items: [{
      quantity: 1,
      price_data: {
        currency: "usd",
        unit_amount: ship.cents,
        product_data: {
          name: `Loot Fleet: ${ship.name}`,
          description: `${ship.level} Black Market ship for your Loot Fleet pilot account. One-time purchase, no subscription. Delivered to your fleet as soon as the payment goes through.`,
          images: [`${SITE}/img/bm-${sku}.jpg`],
        },
      },
    }],
    client_reference_id: uid,
    metadata: meta,
    payment_intent_data: { metadata: meta, description: `Loot Fleet Black Market: ${ship.name}` },
    ...(email ? { customer_email: email } : {}),
    success_url: `${SITE}/game?bm=ok&sid={CHECKOUT_SESSION_ID}`,
    cancel_url: `${SITE}/game?bm=cancel`,
    expires_at: Math.floor(Date.now() / 1000) + 3600,
  });
  if (!s.url) return json({ error: "Checkout did not open. Nothing was charged." }, 502);
  return json({ url: s.url });
}

async function claim(uid: string, sid: string) {
  if (!SESSION.test(sid)) return json({ error: "That checkout is not recognised." }, 400);
  let s: Stripe.Checkout.Session;
  try {
    s = await stripe.checkout.sessions.retrieve(sid, { expand: ["payment_intent.latest_charge"] });
  } catch (e) {
    if ((e as { code?: string }).code === "resource_missing") return json({ error: "That checkout is not recognised." }, 400);
    throw e;
  }
  const m = s.metadata || {};
  const sku = String(m.sku || "");
  if (s.mode !== "payment" || m.kind !== "bm" || !SHIPS[sku]) return json({ error: "That checkout is not a Black Market purchase." }, 400);
  if (m.uid !== uid) return json({ error: "That purchase was made by a different pilot." }, 403);
  const pi = s.payment_intent as Stripe.PaymentIntent | string | null;
  if (s.payment_status !== "paid" || !pi || typeof pi === "string") return json({ pending: true, own: await owned(uid) });
  if (!settled(pi)) return json({ error: "That payment was refunded.", own: await owned(uid) }, 409);
  await grant(uid, sku, pi.id, s.amount_total ?? null);
  return json({ own: await owned(uid), sku });
}

async function restore(uid: string) {
  try {
    const found = await stripe.paymentIntents.search({ query: `metadata['uid']:'${uid}' AND metadata['kind']:'bm' AND status:'succeeded'`, limit: 30, expand: ["data.latest_charge"] });
    for (const pi of found.data) {
      const sku = String(pi.metadata?.sku || "");
      if (!SHIPS[sku] || pi.metadata?.uid !== uid || !settled(pi)) continue;
      await grant(uid, sku, pi.id, pi.amount_received ?? pi.amount ?? null);
    }
  } catch (e) {
    console.log("restore search failed", (e as Error).message);
  }
  return json({ own: await owned(uid) });
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  let body: any;
  try { body = await req.json(); } catch { return json({ error: "bad json" }, 400); }
  try {
    let uid = "", email: string | null = null;
    const key = Deno.env.get("FEED_KEY");
    if (key && req.headers.get("x-lf-key") === key && UUID.test(String(body?.uid || ""))) {
      uid = String(body.uid);
    } else {
      const jwt = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
      const { data: u, error: ue } = await db.auth.getUser(jwt);
      if (ue || !u?.user) return json({ error: "Sign in first." }, 401);
      uid = u.user.id; email = u.user.email ?? null;
    }
    if (typeof body?.buy === "string") return await buy(uid, email, body.buy);
    if (typeof body?.claim === "string") return await claim(uid, body.claim);
    if (body?.restore) return await restore(uid);
    return json({ error: "Nothing to do." }, 400);
  } catch (e) {
    console.log("bm-shop error", (e as Error).message);
    return json({ error: "The Black Market is closed for a moment. Nothing was charged. Try again in a minute." }, 500);
  }
});
