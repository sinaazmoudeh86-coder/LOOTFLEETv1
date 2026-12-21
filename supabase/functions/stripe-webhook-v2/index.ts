// Loot Fleet v2 · Stripe webhook → pro_v2.stripe_until (trigger combines into pro_until)
// Deploy: Supabase > Edge Functions > new function "stripe-webhook-v2", Verify JWT OFF.
// Secrets: STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET (SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are built in).
// Stripe events: checkout.session.completed, invoice.paid, customer.subscription.updated, customer.subscription.deleted
import Stripe from "https://esm.sh/stripe@14.25.0?target=deno";
import { createClient } from "https://esm.sh/@supabase/supabase-js@2.45.4";

const stripe = new Stripe(Deno.env.get("STRIPE_SECRET_KEY")!, { apiVersion: "2024-04-10", httpClient: Stripe.createFetchHttpClient() });
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const GRACE = 24 * 3600; // one day of grace past the paid period, covers renewal lag
const iso = (sec: number) => new Date((sec + GRACE) * 1000).toISOString();
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

async function setBySub(sub: Stripe.Subscription, userId?: string | null) {
  const until = sub.status === "canceled" || sub.status === "incomplete_expired"
    ? new Date((sub.ended_at ?? Math.floor(Date.now() / 1000)) * 1000).toISOString()
    : iso((sub as any).current_period_end ?? (sub as any).items?.data?.[0]?.current_period_end);
  if (userId) {
    const { error } = await db.from("pro_v2").upsert({ user_id: userId, stripe_until: until, stripe_customer: String(sub.customer), stripe_sub: sub.id, updated_at: new Date().toISOString() });
    if (error) throw error;
  } else {
    const { error } = await db.from("pro_v2").update({ stripe_until: until, updated_at: new Date().toISOString() }).eq("stripe_sub", sub.id);
    if (error) throw error;
  }
}

Deno.serve(async (req) => {
  const sig = req.headers.get("stripe-signature");
  const body = await req.text();
  let ev: Stripe.Event;
  try {
    ev = await stripe.webhooks.constructEventAsync(body, sig!, Deno.env.get("STRIPE_WEBHOOK_SECRET")!);
  } catch (e) {
    return new Response(`bad signature: ${(e as Error).message}`, { status: 400 });
  }
  try {
    if (ev.type === "checkout.session.completed") {
      const s = ev.data.object as Stripe.Checkout.Session;
      const uid = s.client_reference_id;
      if (s.mode === "subscription" && s.subscription && uid && UUID.test(uid)) {
        await setBySub(await stripe.subscriptions.retrieve(String(s.subscription)), uid);
      }
    } else if (ev.type === "invoice.paid") {
      const inv = ev.data.object as any;
      // the field moved in newer Stripe API versions; support both shapes
      const subId = inv.subscription ?? inv.parent?.subscription_details?.subscription;
      if (subId) await setBySub(await stripe.subscriptions.retrieve(String(subId)));
    } else if (ev.type === "customer.subscription.updated" || ev.type === "customer.subscription.deleted") {
      // re-read through the pinned API version so the period fields have a known shape
      const sub = ev.data.object as Stripe.Subscription;
      await setBySub(ev.type === "customer.subscription.deleted" ? sub : await stripe.subscriptions.retrieve(sub.id));
    }
  } catch (e) {
    // 500 makes Stripe retry later
    return new Response(`error: ${(e as Error).message}`, { status: 500 });
  }
  return new Response("ok");
});
