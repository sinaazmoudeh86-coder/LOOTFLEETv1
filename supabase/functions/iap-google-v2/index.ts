// Loot Fleet v2 · Google Play subscription → pro_v2.google_until (trigger combines into pro_until)
//                 and Black Market ships (one-time products) → bm_own_v2
// Callers:
//   1. The Android app: POST {tokens:[{productId, token}]} with the player's Supabase session.
//   2. The daily refresh cron: POST {refresh:true} with header x-lf-key = FEED_KEY. Re-checks every
//      stored purchase token so renewals, cancellations and refunds land without the app opening.
// Every token is checked with the Google Play Developer API (purchases.subscriptionsv2.get; purchases.products.get for ships).
//
// Black Market ships: a ship bought in the app unlocks on that device straight away (Play says so). This function is what ties
// the purchase to a pilot account, so the ship follows the pilot to the website and to other devices. One purchase belongs to
// one pilot. Test purchases (licence testers) are not tied to an account. The app answer always carries bm (every ship this
// pilot owns, from any store) and bm_other (ships in this request that belong to another pilot). The daily refresh takes a
// ship back when Play reports its purchase cancelled or refunded.
// Secrets: GOOGLE_SERVICE_ACCOUNT (service-account JSON key with Play Console access), FEED_KEY.
// Deploy with Verify JWT OFF; the app path checks the session itself.
import { createClient } from "https://esm.sh/@supabase/supabase-js@2.45.4";

const PACKAGE = "com.lootfleet.app";
const PRODUCTS = new Set(["pro_monthly_v2"]);
// Black Market ships. Keep in step with the game (BM_IAP), bm-shop-v2 and iap-apple-v2.
const BM: Record<string, string> = { bm_nightshade: "nightshade", bm_hemlock: "hemlock", bm_basilisk: "basilisk" };
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-lf-key", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { ...CORS, "content-type": "application/json" } });

// ---- Google OAuth with the service account (RS256 JWT → access token), cached ----
let cached: { token: string; exp: number } | null = null;
const b64url = (b: ArrayBuffer | Uint8Array | string) => {
  const bytes = typeof b === "string" ? new TextEncoder().encode(b) : new Uint8Array(b as ArrayBuffer);
  let s = ""; for (const x of bytes) s += String.fromCharCode(x);
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
};
async function googleToken(): Promise<string> {
  if (cached && cached.exp > Date.now() + 60_000) return cached.token;
  const raw = Deno.env.get("GOOGLE_SERVICE_ACCOUNT");
  if (!raw) throw new Error("GOOGLE_SERVICE_ACCOUNT is not set");
  const sa = JSON.parse(raw);
  const now = Math.floor(Date.now() / 1000);
  const head = b64url(JSON.stringify({ alg: "RS256", typ: "JWT" }));
  const claim = b64url(JSON.stringify({ iss: sa.client_email, scope: "https://www.googleapis.com/auth/androidpublisher", aud: "https://oauth2.googleapis.com/token", iat: now, exp: now + 3600 }));
  const pem = String(sa.private_key).replace(/-----[^-]+-----/g, "").replace(/\s+/g, "");
  const der = Uint8Array.from(atob(pem), (c) => c.charCodeAt(0));
  const key = await crypto.subtle.importKey("pkcs8", der, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(head + "." + claim));
  const r = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion: head + "." + claim + "." + b64url(sig) }),
  });
  const j = await r.json();
  if (!r.ok || !j.access_token) throw new Error("google auth failed: " + (j.error_description || j.error || r.status));
  cached = { token: j.access_token, exp: Date.now() + (j.expires_in || 3600) * 1000 };
  return cached.token;
}

// Ask Google about one purchase token → when Pro from Play ends, or null if it isn't ours.
async function check(token: string) {
  const url = `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/${PACKAGE}/purchases/subscriptionsv2/tokens/${encodeURIComponent(token)}`;
  const r = await fetch(url, { headers: { authorization: "Bearer " + await googleToken() } });
  if (r.status === 404 || r.status === 410) return null;
  const s = await r.json();
  if (!r.ok) throw new Error("play api: " + (s.error?.message || r.status));
  const items = (s.lineItems || []).filter((l: any) => PRODUCTS.has(l.productId));
  if (!items.length) return null;
  let end = 0;
  for (const l of items) end = Math.max(end, Date.parse(l.expiryTime || "") || 0);
  // a refunded / revoked purchase ends now
  if (s.subscriptionState === "SUBSCRIPTION_STATE_EXPIRED" || s.subscriptionState === "SUBSCRIPTION_STATE_PENDING") end = Math.min(end, Date.now());
  return {
    until: new Date(end).toISOString(), product: items[0].productId, end,
    account: s.externalAccountIdentifiers?.obfuscatedExternalAccountId ?? null,
    acknowledged: s.acknowledgementState === "ACKNOWLEDGEMENT_STATE_ACKNOWLEDGED",
  };
}

async function acknowledge(productId: string, token: string) {
  const url = `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/${PACKAGE}/purchases/subscriptions/${encodeURIComponent(productId)}/tokens/${encodeURIComponent(token)}:acknowledge`;
  await fetch(url, { method: "POST", headers: { authorization: "Bearer " + await googleToken(), "content-type": "application/json" }, body: "{}" }).catch(() => {});
}

// ---- Black Market ships ----
// Ask Google about a one-time purchase → state 0 bought, 1 cancelled or refunded, 2 pending; null if Play does not know the token.
async function checkShip(productId: string, token: string) {
  const url = `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/${PACKAGE}/purchases/products/${encodeURIComponent(productId)}/tokens/${encodeURIComponent(token)}`;
  const r = await fetch(url, { headers: { authorization: "Bearer " + await googleToken() } });
  if (r.status === 404 || r.status === 410) return null;
  const p = await r.json();
  if (!r.ok) throw new Error("play api: " + (p.error?.message || r.status));
  return { state: Number(p.purchaseState ?? -1), acknowledged: Number(p.acknowledgementState) === 1, test: p.purchaseType === 0 };
}
async function acknowledgeShip(productId: string, token: string) {
  const url = `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/${PACKAGE}/purchases/products/${encodeURIComponent(productId)}/tokens/${encodeURIComponent(token)}:acknowledge`;
  await fetch(url, { method: "POST", headers: { authorization: "Bearer " + await googleToken(), "content-type": "application/json" }, body: "{}" }).catch(() => {});
}
async function bmOwned(uid: string): Promise<string[]> {
  const { data } = await db.from("bm_own_v2").select("sku").eq("user_id", uid);
  return (data || []).map((r: { sku: string }) => r.sku);
}
// A ship purchase token for this pilot: "ok" = theirs, "other" = belongs to another pilot, "skip" = nothing to record.
async function bmGrant(uid: string, productId: string, token: string): Promise<"ok" | "other" | "skip"> {
  const sku = BM[productId];
  if (!sku || !token || token.length > 2000) return "skip";
  const p = await checkShip(productId, token);
  if (!p) return "skip";
  if (p.state === 1) { await db.from("bm_own_v2").delete().eq("src", "google").eq("ref", token); return "skip"; } // cancelled or refunded
  if (p.state !== 0) return "skip"; // pending: not paid yet
  if (!p.acknowledged) await acknowledgeShip(productId, token);
  if (p.test) return "skip"; // licence-tester purchases unlock on the device only
  const { data: held } = await db.from("bm_own_v2").select("user_id").eq("src", "google").eq("ref", token).maybeSingle();
  if (held) return held.user_id === uid ? "ok" : "other";
  const { error } = await db.from("bm_own_v2").upsert({ user_id: uid, sku, src: "google", ref: token, amount: null }, { onConflict: "user_id,sku", ignoreDuplicates: true });
  if (error) { if ((error as { code?: string }).code === "23505") return "other"; throw error; }
  return "ok";
}
// Never throws: a problem with a ship must not get in the way of Pro.
async function bmFromApp(uid: string, ships: { productId: string; token: string }[]): Promise<{ bm?: string[]; bm_other?: string[] }> {
  try {
    const other: string[] = [];
    for (const s of ships.slice(0, 6)) {
      try { if ((await bmGrant(uid, s.productId, s.token)) === "other") other.push(BM[s.productId]); } catch (e) { console.log("bm grant failed", (e as Error).message); }
    }
    return { bm: await bmOwned(uid), bm_other: other };
  } catch (e) { console.log("bm failed", (e as Error).message); return {}; }
}

async function fromApp(req: Request, body: any) {
  const jwt = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: u, error: ue } = await db.auth.getUser(jwt);
  if (ue || !u?.user) return json({ error: "sign in first" }, 401);
  const uid = u.user.id;
  const list: any[] = Array.isArray(body.tokens) ? body.tokens.slice(0, 14) : [];
  let best: any = null, bestToken = "";
  const ships: { productId: string; token: string }[] = [];
  for (const t of list) {
    const tok = String(t?.token || "");
    if (!tok) continue;
    if (BM[String(t?.productId || "")]) { ships.push({ productId: String(t.productId), token: tok }); continue; }
    try {
      const e = await check(tok);
      if (!e) continue;
      if (!e.acknowledged && e.end > Date.now()) await acknowledge(e.product, tok);
      if (!best || e.end > best.end) { best = e; bestToken = tok; }
    } catch (err) { console.log("token check failed", (err as Error).message); }
  }
  const bm = await bmFromApp(uid, ships);
  if (!best) return json({ ok: true, google_until: null, ...bm });
  const { data: other } = await db.from("pro_v2").select("user_id").eq("google_token", bestToken).neq("user_id", uid).maybeSingle();
  if (other) return json({ error: "This Google Play subscription is already linked to another Loot Fleet account.", ...bm }, 409);
  const { error } = await db.from("pro_v2").upsert({ user_id: uid, google_until: best.until, google_token: bestToken, google_product: best.product, updated_at: new Date().toISOString() });
  if (error) throw error;
  const { data: row } = await db.from("pro_v2").select("pro_until").eq("user_id", uid).maybeSingle();
  return json({ ok: true, google_until: best.until, pro_until: row?.pro_until ?? null, ...bm });
}

async function refreshAll() {
  // only rows whose Play entitlement could have changed: ending within 3 days or ended in the last 7
  const lo = new Date(Date.now() - 7 * 864e5).toISOString(), hi = new Date(Date.now() + 3 * 864e5).toISOString();
  const { data: rows, error } = await db.from("pro_v2").select("user_id, google_token").not("google_token", "is", null).gte("google_until", lo).lte("google_until", hi).limit(500);
  if (error) throw error;
  let n = 0;
  for (const r of rows || []) {
    try {
      const e = await check(r.google_token);
      const until = e ? e.until : new Date().toISOString();
      await db.from("pro_v2").update({ google_until: until, updated_at: new Date().toISOString() }).eq("user_id", r.user_id);
      n++;
    } catch (err) { console.log("refresh failed", (err as Error).message); }
  }
  // Black Market ships bought on Play in the last 120 days: a refund or chargeback takes the ship back
  let gone = 0;
  try {
    const since = new Date(Date.now() - 120 * 864e5).toISOString();
    const { data: ships } = await db.from("bm_own_v2").select("user_id, sku, ref").eq("src", "google").gte("at", since).limit(400);
    for (const s of ships || []) {
      try {
        const p = await checkShip("bm_" + s.sku, s.ref);
        if (p && p.state === 1) { await db.from("bm_own_v2").delete().eq("user_id", s.user_id).eq("sku", s.sku).eq("src", "google"); gone++; }
      } catch (err) { console.log("ship refresh failed", (err as Error).message); }
    }
  } catch (err) { console.log("ship refresh failed", (err as Error).message); }
  return json({ ok: true, refreshed: n, ships_removed: gone });
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  let body: any;
  try { body = await req.json(); } catch { return json({ error: "bad json" }, 400); }
  try {
    if (body?.refresh) {
      const k = Deno.env.get("FEED_KEY");
      if (!k || req.headers.get("x-lf-key") !== k) return json({ error: "forbidden" }, 403);
      return await refreshAll();
    }
    return await fromApp(req, body || {});
  } catch (e) {
    return json({ error: (e as Error).message }, 500);
  }
});
