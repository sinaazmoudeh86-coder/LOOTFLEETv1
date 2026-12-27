// fb-post: publishes queued Reels to the LootFleet.com Facebook Page.
// Work comes only from the private table fb_reels_v2 (filled with SQL), never
// from the request, so calling this URL can at most run what is already queued.
//   secrets: FB_APP_SECRET, FB_USER_TOKEN (short-lived; exchanged once for a
//   lasting Page token kept in the private table fb_token_v2)
//   POST {}               -> connect if needed, publish the oldest due reel
//   POST {"check": true}  -> connect if needed, report the state, publish nothing
import { createClient } from "npm:@supabase/supabase-js@2";
const V = "https://graph.facebook.com/v21.0";
const APP_ID = "2081147225900535";
const PAGE_USERNAME = "lootfleet";
const DAY_CAP = 24;
const MEDIA = /^https:\/\/(raw\.githubusercontent\.com\/sinaazmoudeh86-coder\/LOOTFLEETv1\/|(www\.)?lootfleet\.com\/)/i;
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const secrets: string[] = [];
const clean = (s: unknown) => {
  let t = String((s as Error)?.message ?? s);
  for (const k of secrets) if (k) t = t.split(k).join("[hidden]");
  return t.replace(/EAA[A-Za-z0-9]{20,}/g, "[hidden]").slice(0, 400);
};
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { "Content-Type": "application/json" } });
async function call(path: string, params: Record<string, string>, method = "GET") {
  const q = new URLSearchParams(params);
  const r = method === "GET" ? await fetch(`${V}/${path}?${q}`) : await fetch(`${V}/${path}`, { method, body: q });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error(`${path.split("/").pop()}: ${j?.error?.message || "HTTP " + r.status}`);
  return j;
}
async function pageToken(): Promise<{ id: string; token: string }> {
  const { data, error } = await db.from("fb_token_v2").select("page_id,token").eq("id", 1).maybeSingle();
  if (error) throw error;
  if (data) { secrets.push(data.token); return { id: data.page_id, token: data.token }; }
  const secret = Deno.env.get("FB_APP_SECRET")?.trim() || "", user = Deno.env.get("FB_USER_TOKEN")?.trim() || "";
  if (!secret || !user) throw new Error("not connected: missing " + [!secret && "FB_APP_SECRET", !user && "FB_USER_TOKEN"].filter(Boolean).join(" and "));
  secrets.push(secret, user);
  const long = await call("oauth/access_token", { grant_type: "fb_exchange_token", client_id: APP_ID, client_secret: secret, fb_exchange_token: user });
  secrets.push(long.access_token);
  const acc = await call("me/accounts", { fields: "id,name,username,access_token,tasks", limit: "100", access_token: long.access_token });
  const list = acc.data || [];
  const ours = (p: any) => (p?.username || "").toLowerCase() === PAGE_USERNAME || /^lootfleet(\.com)?$/i.test((p?.name || "").trim());
  let page = list.find(ours), direct = "";
  if (!page) {
    // a Page held by a business portfolio can be missing from me/accounts
    try { const p = await call(PAGE_USERNAME, { fields: "id,name,username,access_token", access_token: long.access_token }); if (ours(p) && p.access_token) page = p; else direct = "found but no token"; }
    catch (e) { direct = clean(e); }
  }
  if (!page) {
    const dbg = await call("debug_token", { input_token: long.access_token, access_token: `${APP_ID}|${secret}` }).catch(() => ({}));
    throw new Error(`the lootfleet Page is not in this token. Pages listed: ${list.length}. Permissions: ${(dbg?.data?.scopes || []).join(",") || "none"}. Direct lookup: ${direct}`);
  }
  secrets.push(page.access_token);
  const { error: e2 } = await db.from("fb_token_v2").insert({ id: 1, page_id: page.id, page_name: page.name, token: page.access_token });
  if (e2) throw e2;
  return { id: page.id, token: page.access_token };
}
Deno.serve(async (req) => {
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  const body = await req.json().catch(() => ({}));
  let page;
  try { page = await pageToken(); } catch (e) { return json({ connected: false, error: clean(e) }); }
  if (body?.check === true) {
    try { const p = await call(page.id, { fields: "name,username", access_token: page.token }); return json({ connected: true, page: p.name }); }
    catch (e) { return json({ connected: false, error: clean(e) }); }
  }
  const since = new Date(Date.now() - 864e5).toISOString();
  const { count } = await db.from("fb_reels_v2").select("id", { count: "exact", head: true }).gte("posted_at", since);
  if ((count ?? 0) >= DAY_CAP) return json({ posted: false, reason: "daily cap" });
  const { data: next } = await db.from("fb_reels_v2").select("*").eq("status", "queued").lte("due_at", new Date().toISOString()).order("due_at").limit(1).maybeSingle();
  if (!next) return json({ posted: false, reason: "nothing due" });
  // claim it: only one caller can move it out of 'queued'
  const { data: mine } = await db.from("fb_reels_v2").update({ status: "posting" }).eq("id", next.id).eq("status", "queued").select("id");
  if (!mine?.length) return json({ posted: false, reason: "already being posted" });
  let video = "";
  try {
    if (!MEDIA.test(next.video_url)) throw new Error("video address not allowed");
    const f = await fetch(next.video_url);
    if (!f.ok) throw new Error("video file: HTTP " + f.status);
    const bytes = new Uint8Array(await f.arrayBuffer());
    if (bytes.length < 50_000) throw new Error("video file too small: " + bytes.length);
    const st = await call(`${page.id}/video_reels`, { upload_phase: "start", access_token: page.token }, "POST");
    video = st.video_id;
    const up = await fetch(st.upload_url, { method: "POST", headers: { Authorization: "OAuth " + page.token, offset: "0", file_size: String(bytes.length) }, body: bytes });
    const uj = await up.json().catch(() => ({}));
    if (!up.ok || !uj.success) throw new Error("upload: " + JSON.stringify(uj).slice(0, 300));
    await call(`${page.id}/video_reels`, { upload_phase: "finish", video_id: video, video_state: "PUBLISHED", description: next.caption, access_token: page.token }, "POST");
    await db.from("fb_reels_v2").update({ status: "posted", posted_at: new Date().toISOString(), video_id: video, error: null }).eq("id", next.id);
    return json({ posted: true, id: next.id, video_id: video });
  } catch (e) {
    // never retried by itself: a failure after 'finish' could mean it did post
    await db.from("fb_reels_v2").update({ status: "failed", video_id: video || null, error: clean(e) }).eq("id", next.id);
    return json({ posted: false, id: next.id, error: clean(e) });
  }
});
