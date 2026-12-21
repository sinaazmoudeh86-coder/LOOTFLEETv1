// Loot Fleet v2 · Apple in-app purchase → pro_v2.apple_until (trigger combines into pro_until)
// Two callers:
//   1. The iOS app (POST {jws:[...]} with the player's Supabase session in Authorization) after a
//      purchase, a restore, or on launch. Each JWS is a StoreKit 2 signed transaction.
//   2. App Store Server Notifications V2 (POST {signedPayload}) for renewals, expiry and refunds.
// Every JWS is checked against Apple's certificate chain (leaf → intermediate → Apple Root CA G3)
// before anything is trusted. Deploy with Verify JWT OFF; the app path checks the session itself.
import * as x509 from "https://esm.sh/@peculiar/x509@1.12.3";
import { createClient } from "https://esm.sh/@supabase/supabase-js@2.45.4";

x509.cryptoProvider.set(crypto);
const BUNDLE = "com.lootfleet.game";
const PRODUCTS = new Set(["com.lootfleet.pro_monthly_v2", "com.lootfleet.pro_monthly"]);
const ROOT_URL = "https://www.apple.com/certificateauthority/AppleRootCA-G3.cer";
const OID_LEAF = "1.2.840.113635.100.6.11.1";
const OID_INTER = "1.2.840.113635.100.6.2.1";
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { ...CORS, "content-type": "application/json" } });

let rootDer: Uint8Array | null = null;
async function appleRoot(): Promise<Uint8Array> {
  if (rootDer) return rootDer;
  const r = await fetch(ROOT_URL);
  if (!r.ok) throw new Error("could not load Apple root certificate");
  rootDer = new Uint8Array(await r.arrayBuffer());
  return rootDer;
}
const b64u = (s: string) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/").padEnd(Math.ceil(s.length / 4) * 4, "=")), (c) => c.charCodeAt(0));
const b64 = (s: string) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const same = (a: Uint8Array, b: Uint8Array) => a.length === b.length && a.every((v, i) => v === b[i]);

// Verify an Apple-signed JWS and return its payload, or throw.
async function verifyJws(jws: string): Promise<any> {
  const parts = String(jws).split(".");
  if (parts.length !== 3) throw new Error("malformed jws");
  const header = JSON.parse(new TextDecoder().decode(b64u(parts[0])));
  if (header.alg !== "ES256" || !Array.isArray(header.x5c) || header.x5c.length !== 3) throw new Error("unexpected jws header");
  const [leafDer, interDer, rootChainDer] = header.x5c.map(b64);
  if (!same(rootChainDer, await appleRoot())) throw new Error("chain does not end in Apple Root CA G3");
  const leaf = new x509.X509Certificate(leafDer), inter = new x509.X509Certificate(interDer), root = new x509.X509Certificate(rootChainDer);
  if (!leaf.getExtension(OID_LEAF) || !inter.getExtension(OID_INTER)) throw new Error("missing Apple certificate markers");
  if (!(await inter.verify({ publicKey: await root.publicKey.export(), signatureOnly: true }))) throw new Error("intermediate not signed by root");
  if (!(await leaf.verify({ publicKey: await inter.publicKey.export(), signatureOnly: true }))) throw new Error("leaf not signed by intermediate");
  const key = await leaf.publicKey.export({ name: "ECDSA", namedCurve: "P-256" }, ["verify"]);
  const ok = await crypto.subtle.verify({ name: "ECDSA", hash: "SHA-256" }, key, b64u(parts[2]), new TextEncoder().encode(parts[0] + "." + parts[1]));
  if (!ok) throw new Error("bad jws signature");
  return JSON.parse(new TextDecoder().decode(b64u(parts[1])));
}

// A verified transaction → when Pro from Apple ends (ms) and which subscription it belongs to.
function entitlement(tx: any) {
  if (tx.bundleId !== BUNDLE) throw new Error("wrong bundle");
  if (!PRODUCTS.has(tx.productId)) throw new Error("unknown product");
  const end = tx.revocationDate ? Number(tx.revocationDate) : Number(tx.expiresDate || 0);
  return { origTx: String(tx.originalTransactionId), until: new Date(end).toISOString(), product: tx.productId, account: tx.appAccountToken ? String(tx.appAccountToken).toLowerCase() : null, end };
}

async function fromApp(req: Request, body: any) {
  const token = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: u, error: ue } = await db.auth.getUser(token);
  if (ue || !u?.user) return json({ error: "sign in first" }, 401);
  const uid = u.user.id;
  const list: string[] = Array.isArray(body.jws) ? body.jws.slice(0, 20) : [];
  let best: ReturnType<typeof entitlement> | null = null;
  for (const j of list) {
    try {
      const e = entitlement(await verifyJws(j));
      if (!best || e.end > best.end) best = e;
    } catch (_) { /* skip anything that does not verify */ }
  }
  if (!best) return json({ ok: true, apple_until: null });
  // one Apple subscription unlocks one Loot Fleet account
  const { data: other } = await db.from("pro_v2").select("user_id").eq("apple_orig_tx", best.origTx).neq("user_id", uid).maybeSingle();
  if (other) return json({ error: "This App Store subscription is already linked to another Loot Fleet account." }, 409);
  const { error } = await db.from("pro_v2").upsert({ user_id: uid, apple_until: best.until, apple_orig_tx: best.origTx, apple_product: best.product, updated_at: new Date().toISOString() });
  if (error) throw error;
  const { data: row } = await db.from("pro_v2").select("pro_until").eq("user_id", uid).maybeSingle();
  return json({ ok: true, apple_until: best.until, pro_until: row?.pro_until ?? null });
}

async function fromApple(body: any) {
  const note = await verifyJws(body.signedPayload);
  const info = note?.data?.signedTransactionInfo;
  if (!info) return json({ ok: true, skipped: note?.notificationType ?? "no transaction" });
  if (note.data.bundleId && note.data.bundleId !== BUNDLE) return json({ ok: true, skipped: "other bundle" });
  const e = entitlement(await verifyJws(info));
  const now = new Date().toISOString();
  const { data: rows, error } = await db.from("pro_v2").update({ apple_until: e.until, apple_product: e.product, updated_at: now }).eq("apple_orig_tx", e.origTx).select("user_id");
  if (error) throw error;
  if (!rows?.length && e.account && /^[0-9a-f-]{36}$/.test(e.account)) {
    const { data: usr } = await db.auth.admin.getUserById(e.account);
    if (usr?.user) {
      const { error: ie } = await db.from("pro_v2").upsert({ user_id: e.account, apple_until: e.until, apple_orig_tx: e.origTx, apple_product: e.product, updated_at: now });
      if (ie) throw ie;
    }
  }
  return json({ ok: true, type: note.notificationType });
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  let body: any;
  try { body = await req.json(); } catch { return json({ error: "bad json" }, 400); }
  try {
    if (body && typeof body.signedPayload === "string") return await fromApple(body);
    return await fromApp(req, body || {});
  } catch (e) {
    // 500 makes Apple retry its notification later
    return json({ error: (e as Error).message }, 500);
  }
});
