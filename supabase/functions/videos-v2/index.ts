// videos-v2 · public, read-only list of Loot Fleet's newest videos for the homepage carousel: Facebook reels and YouTube Shorts in one list.
// GET -> { videos: [{ title, at, fb, yt, img, mp4 }] }, newest first. The same video on both sites is one entry.
// Facebook: the Page token that fb-post keeps in fb_token_v2 (read on the server only, never returned). YouTube: the channel's public feed.
// Cached 10 minutes. If one source fails, its last good answer is used. Deploy with verify_jwt = false.
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
const CH = 'UCIgPL813PPPPZBeBJgFLAXg', TTL = 10 * 60e3, ALLOW = /^https:\/\/(www\.)?lootfleet\.com$|^http:\/\/localhost(:\d+)?$/;
type V = { title: string; at: string; fb?: string; yt?: string; img?: string; mp4?: string };
let cache: { at: number; body: string } | null = null, lastFb: V[] = [], lastYt: V[] = [], note: string[] = [];
const dec = (s: string) => s.replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
// the first line or sentence, without hashtags
const head = (s: string) => { let t = (s || '').split('\n').map(x => x.trim()).find(Boolean) || ''; t = t.replace(/#[\p{L}\p{N}_]+/gu, '').replace(/\s*[|·]\s*Loot Fleet.*$/i, '').replace(/\s+/g, ' ').trim(); return t.length > 90 ? t.slice(0, 89).trimEnd() + '…' : t; };
const key = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 22);
async function fb(): Promise<V[]> {
  const { data } = await db.from('fb_token_v2').select('page_id,token').eq('id', 1).maybeSingle();
  if (!data) throw new Error('not connected');
  const r = await fetch(`https://graph.facebook.com/v21.0/${data.page_id}/video_reels?fields=id,permalink_url,description,picture,created_time,source,status&limit=20&access_token=${encodeURIComponent(data.token)}`);
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error('graph ' + (j?.error?.code ?? r.status));
  return (j.data || []).filter((x: any) => x.permalink_url && (!x.status?.video_status || x.status.video_status === 'ready' || x.status.video_status === 'published')).map((x: any) => ({
    title: head(x.description), at: new Date(x.created_time).toISOString(), fb: x.permalink_url.startsWith('http') ? x.permalink_url : 'https://www.facebook.com' + x.permalink_url, img: x.picture || undefined, mp4: x.source || undefined }));
}
async function yt(): Promise<V[]> {
  const r = await fetch(`https://www.youtube.com/feeds/videos.xml?channel_id=${CH}`);
  if (!r.ok) throw new Error('youtube ' + r.status);
  const x = await r.text();
  return [...x.matchAll(/<entry>([\s\S]*?)<\/entry>/g)].map(m => { const g = (re: RegExp) => (m[1].match(re) || [])[1] || ''; const id = g(/<yt:videoId>([\w-]{11})</);
    return { title: head(dec(g(/<title>([^<]*)</))), at: new Date(g(/<published>([^<]+)</)).toISOString(), yt: id, img: `https://i.ytimg.com/vi/${id}/oardefault.jpg` }; }).filter(v => v.yt);
}
async function build() {
  note = [];
  const [a, b] = await Promise.allSettled([fb(), yt()]);
  if (a.status === 'fulfilled') lastFb = a.value; else note.push('fb: ' + String(a.reason?.message).slice(0, 60));
  if (b.status === 'fulfilled') lastYt = b.value; else note.push('yt: ' + String(b.reason?.message).slice(0, 60));
  const out: V[] = lastFb.map(v => ({ ...v }));
  for (const v of lastYt) { const k = key(v.title), t = Date.parse(v.at), same = out.find(o => !o.yt && k && key(o.title) === k) || out.find(o => !o.yt && k.length > 9 && (key(o.title).startsWith(k.slice(0, 12)) || k.startsWith(key(o.title).slice(0, 12))) && Math.abs(Date.parse(o.at) - t) < 7 * 864e5);
    if (same) { same.yt = v.yt; same.img = same.img || v.img; } else out.push({ ...v }); }
  return JSON.stringify({ videos: out.filter(v => v.title).sort((p, q) => q.at.localeCompare(p.at)).slice(0, 24), ...(note.length ? { note } : {}) });
}
Deno.serve(async req => {
  const o = req.headers.get('origin') || '', h = { 'Access-Control-Allow-Origin': ALLOW.test(o) ? o : 'https://lootfleet.com', 'Access-Control-Allow-Methods': 'GET, OPTIONS', Vary: 'Origin', 'Content-Type': 'application/json' };
  if (req.method === 'OPTIONS') return new Response(null, { headers: h });
  if (req.method !== 'GET') return new Response('{}', { status: 405, headers: h });
  try { if (!cache || Date.now() - cache.at > TTL) cache = { at: Date.now(), body: await build() }; return new Response(cache.body, { headers: { ...h, 'Cache-Control': 'public, max-age=120, s-maxage=600' } }); }
  catch { return new Response('{"videos":[]}', { headers: { ...h, 'Cache-Control': 'public, max-age=60' } }); }
});
