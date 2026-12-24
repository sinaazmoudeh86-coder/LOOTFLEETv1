// =============================================================================
//  fb-feed — public, read-only feed of the Loot Fleet Facebook Page's latest
//  posts and reels, for the homepage carousel (lootfleet.com #social).
// -----------------------------------------------------------------------------
//  GET → { configured, page, posts: [{ url, text, img, at, kind }] }, newest first.
//
//  ENV (Edge Function secrets; until both are set it returns configured:false
//  and the homepage keeps showing the cards baked in at build time):
//    FB_PAGE_ID     — numeric Page id (or the page username "lootfleet")
//    FB_PAGE_TOKEN  — a long-lived Page access token with pages_read_engagement
//                     (Meta for Developers → your app → Graph API Explorer →
//                      Page token → exchange for a long-lived token)
//
//  Deploy with verify_jwt = false: the browser calls it without a login.
//  Responses are cached (in memory for 15 min, and by the CDN via s-maxage),
//  so page views never fan out into Graph API calls.
// =============================================================================
const GRAPH = "https://graph.facebook.com/v21.0";
const PAGE_URL = "https://www.facebook.com/lootfleet";
const TTL_MS = 15 * 60 * 1000;
const ALLOW = new Set(["https://lootfleet.com", "https://www.lootfleet.com"]);

let cache: { at: number; body: string } | null = null;

const cors = (origin: string | null) => ({
  "Access-Control-Allow-Origin": origin && (ALLOW.has(origin) || /^http:\/\/localhost(:\d+)?$/.test(origin)) ? origin : "https://lootfleet.com",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "content-type",
  "Vary": "Origin",
});

async function graph(path: string, token: string) {
  const sep = path.includes("?") ? "&" : "?";
  const r = await fetch(`${GRAPH}/${path}${sep}access_token=${encodeURIComponent(token)}`);
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error(j?.error?.message || `Graph HTTP ${r.status}`);
  return j.data ?? [];
}

const abs = (u: string) => (!u ? "" : u.startsWith("http") ? u : "https://www.facebook.com" + (u.startsWith("/") ? u : "/" + u));
const clip = (s: string, n = 140) => { s = (s || "").replace(/\s+/g, " ").trim(); return s.length > n ? s.slice(0, n - 1).trimEnd() + "…" : s; };

async function build(): Promise<string> {
  const id = Deno.env.get("FB_PAGE_ID") || "";
  const token = Deno.env.get("FB_PAGE_TOKEN") || "";
  if (!id || !token) return JSON.stringify({ configured: false, page: PAGE_URL, posts: [] });
  const [posts, reels] = await Promise.all([
    graph(`${id}/posts?fields=permalink_url,message,full_picture,created_time&limit=12`, token).catch(() => []),
    graph(`${id}/video_reels?fields=permalink_url,description,picture,created_time&limit=12`, token).catch(() => []),
  ]);
  const seen = new Set<string>();
  const out: any[] = [];
  for (const r of reels) out.push({ url: abs(r.permalink_url), text: clip(r.description), img: r.picture || "", at: r.created_time, kind: "reel" });
  for (const p of posts) out.push({ url: abs(p.permalink_url), text: clip(p.message), img: p.full_picture || "", at: p.created_time, kind: "post" });
  const list = out
    .filter((p) => p.url && p.img && !seen.has(p.url) && seen.add(p.url))
    .sort((a, b) => String(b.at).localeCompare(String(a.at)))
    .slice(0, 12);
  return JSON.stringify({ configured: true, page: PAGE_URL, posts: list });
}

Deno.serve(async (req) => {
  const h = cors(req.headers.get("origin"));
  if (req.method === "OPTIONS") return new Response(null, { headers: h });
  if (req.method !== "GET") return new Response("Method not allowed", { status: 405, headers: h });
  try {
    if (!cache || Date.now() - cache.at > TTL_MS) cache = { at: Date.now(), body: await build() };
    return new Response(cache.body, {
      headers: { ...h, "Content-Type": "application/json", "Cache-Control": "public, max-age=300, s-maxage=900" },
    });
  } catch (e) {
    // Never break the homepage: an error just means "no live posts right now".
    return new Response(JSON.stringify({ configured: true, page: PAGE_URL, posts: [], error: String((e as Error).message).slice(0, 200) }), {
      headers: { ...h, "Content-Type": "application/json", "Cache-Control": "public, max-age=60" },
    });
  }
});
