// Loot Fleet daily report email v2.0
// GET ?map=<date>[&p=<token>]: live galaxy ownership map as a PNG (your systems in gold when p is given).
// POST (cron, x-feed-key): builds today's report and sends it to every registered pilot who has not unsubscribed.
//   body {dry:true} renders without sending; {to:"email"} sends one test copy.
// GET ?u=<token>: one-click unsubscribe. GET ?preview=1 with x-feed-key: returns the HTML.
// Sending uses Resend (RESEND_API_KEY). Without a key it runs as a dry run and reports what it would send.
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';
const KEY = Deno.env.get(['FEED', 'KEY'].join('_')) ?? '';
const RESEND = Deno.env.get(['RESEND', 'API', 'KEY'].join('_')) ?? '';
const FROM = Deno.env.get('EMAIL_FROM') ?? 'Loot Fleet <report@lootfleet.com>';
const SITE = 'https://lootfleet.com', FN = 'https://emldvvlaanyivpmxyylr.supabase.co/functions/v1/daily-email-v2';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get(['SUPABASE', 'SERVICE', 'ROLE', 'KEY'].join('_'))!, { auth: { persistSession: false } });
const RTN: [number, string, string][] = [[3300,'Eternal','#ffffff'],[2900,'Ascendant','#ff5ad8'],[2550,'Quasar','#5affd0'],[2250,'Eclipse','#ff3d5e'],[2000,'Nova','#fff06a'],[1800,'Singularity','#ff9a3d'],[1600,'Void','#b46bff'],[1425,'Diamond','#7af7ff'],[1275,'Platinum','#5affd0'],[1150,'Gold','#ffc94a'],[1050,'Silver','#d4dceb'],[0,'Bronze','#d08a5a']];
const rank = (r: number) => RTN.find(x => r >= x[0])!;
const SHIPN: Record<string, string> = {razor:'Razor',wisp:'Wisp',viper:'Viper',mantis:'Mantis',talon:'Talon',specter:'Specter',shard:'Shard',reaper:'Reaper',onyx:'Onyx',tempest:'Tempest',revenant:'Revenant',sabre:'Sabre',bastion:'Bastion',warlock:'Warlock',hive:'Hive',slipstream:'Slipstream',nemesis:'Nemesis',eclipse:'Eclipse',sovereign:'Sovereign',leviathan:'Leviathan',vesper:'Vesper'};
const esc = (s: unknown) => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
const num = (n: number) => Math.round(n || 0).toLocaleString('en-US');

// ---------- galaxy map PNG ----------
const GR = 12, PAL = ['#3df0ff', '#ff5ad8', '#7dff6a', '#ff9a3d', '#b46bff', '#ff3d5e', '#5affd0', '#fff06a'];
const hex = (h: string) => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
async function territory() {
  const { data } = await db.from('territory_v2').select('tile_id,owner_id,owner_name,citadel_lv').limit(5000);
  const T = (data || []).filter((r: any) => r.owner_id);
  const m = new Map<string, { name: string; n: number }>();
  for (const r of T) { const o = m.get(r.owner_id) || { name: r.owner_name || 'Pilot', n: 0 }; o.n++; m.set(r.owner_id, o); }
  const owners = [...m].sort((a, b) => b[1].n - a[1].n).map(([id, o], i) => ({ id, ...o, col: i < PAL.length ? PAL[i] : '#8a80b8' }));
  return { T, owners, total: (() => { let n = 0; for (let q = -GR; q <= GR; q++) for (let r = -GR; r <= GR; r++) { const k = Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r)); if (k >= 1 && k <= GR) n++; } return n; })() };
}
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc(b: Uint8Array) { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
function chunk(type: string, data: Uint8Array) { const o = new Uint8Array(12 + data.length), v = new DataView(o.buffer); v.setUint32(0, data.length); for (let i = 0; i < 4; i++) o[4 + i] = type.charCodeAt(i); o.set(data, 8); v.setUint32(8 + data.length, crc(o.subarray(4, 8 + data.length))); return o; }
async function png(w: number, h: number, rgb: Uint8Array) {
  const raw = new Uint8Array((w * 3 + 1) * h); for (let y = 0; y < h; y++) { raw[y * (w * 3 + 1)] = 0; raw.set(rgb.subarray(y * w * 3, (y + 1) * w * 3), y * (w * 3 + 1) + 1); }
  const z = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream('deflate'))).arrayBuffer());
  const ih = new Uint8Array(13), v = new DataView(ih.buffer); v.setUint32(0, w); v.setUint32(4, h); ih[8] = 8; ih[9] = 2;
  const parts = [new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', z), chunk('IEND', new Uint8Array(0))];
  const out = new Uint8Array(parts.reduce((a, b) => a + b.length, 0)); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } return out;
}
async function mapPng(meId: string | null) {
  const { T, owners } = await territory(), oc = new Map(owners.map(o => [o.id, o.col]));
  const own = new Map<string, { c: number[]; cit: boolean; me: boolean }>();
  for (const r of T) { const me = !!meId && r.owner_id === meId; own.set(r.tile_id, { c: hex(me ? '#ffc94a' : oc.get(r.owner_id) || '#8a80b8'), cit: (r.citadel_lv || 0) > 0, me }); }
  const W = 1040, H = 920, S = 23.4, cx = W / 2, cy = H / 2, s3 = Math.sqrt(3), img = new Uint8Array(W * H * 3);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const bg = [7, 5, 15];
  for (let i = 0; i < W * H; i++) { img[i * 3] = bg[0]; img[i * 3 + 1] = bg[1]; img[i * 3 + 2] = bg[2]; }
  for (let i = 0; i < 900; i++) { const x = (rnd() * W) | 0, y = (rnd() * H) | 0, b = 60 + rnd() * 150; const k = (y * W + x) * 3; img[k] = img[k + 1] = b; img[k + 2] = Math.min(255, b + 30); }
  const SS = [[.25, .25], [.75, .25], [.25, .75], [.75, .75]];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let ar = 0, ag = 0, ab = 0, hit = 0;
    for (const [ox, oy] of SS) {
      const px = (x + ox - cx) / S, py = (y + oy - cy) / S;
      const fq = (s3 / 3 * px - py / 3), fr = (2 / 3 * py); const fs = -fq - fr;
      let q = Math.round(fq), r = Math.round(fr), z = Math.round(fs); const dq = Math.abs(q - fq), dr = Math.abs(r - fr), dz = Math.abs(z - fs);
      if (dq > dr && dq > dz) q = -r - z; else if (dr > dz) r = -q - z;
      const ring = Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r)); if (ring > GR) continue;
      const lq = fq - q, lr = fr - r, ls = -lq - lr, m = Math.max(Math.abs(lq - lr), Math.abs(lr - ls), Math.abs(ls - lq));
      let c: number[];
      if (ring === 0) { const g = Math.max(0, 1 - m); c = [Math.round(255 * (.5 + .5 * g)), Math.round(180 + 60 * g), 255]; }
      else { const t = own.get(q + ',' + r);
        if (t) { const edge = m > (t.me ? .8 : .86); c = edge ? t.c : t.c.map(v => Math.round(v * (t.me ? .55 : .38) + 10)); if (t.cit && m < .28) c = [255, 255, 255]; }
        else { const deep = ring > 8; c = m > .9 ? (deep ? [70, 34, 62] : [44, 38, 86]) : (deep ? [24, 12, 26] : [18, 14, 40]); } }
      ar += c[0]; ag += c[1]; ab += c[2]; hit++;
    }
    if (!hit) continue; const k = (y * W + x) * 3, f = hit / 4;
    img[k] = Math.round(ar / 4 + img[k] * (1 - f)); img[k + 1] = Math.round(ag / 4 + img[k + 1] * (1 - f)); img[k + 2] = Math.round(ab / 4 + img[k + 2] * (1 - f));
  }
  return await png(W, H, img);
}

const today = () => new Date(Date.now() - 6 * 3600e3).toISOString().slice(0, 10); // Central-time date

async function gather() {
  const since = new Date(Date.now() - 24 * 3600e3).toISOString(), d = today();
  const [{ data: ev }, { data: lb }, { data: news }, { data: snap }] = await Promise.all([
    db.from('feed_v2_events').select('kind,name,data,created_at').gte('created_at', since).order('id', { ascending: false }).limit(800),
    db.from('lb_v2').select('user_id,name,power,lvl,ship,arena').order('power', { ascending: false }).limit(200),
    db.from('news_v2').select('title,body,tag,at').gte('at', new Date(Date.now() - 26 * 3600e3).toISOString()).order('at', { ascending: false }).limit(6),
    db.from('lb_snap_v2').select('user_id,rk,arena').eq('day', new Date(Date.now() - 30 * 3600e3).toISOString().slice(0, 10)),
  ]);
  const E = ev || [], L = lb || [], prev = new Map((snap || []).map((r: any) => [r.user_id, r]));
  const cnt = (k: string) => E.filter((e: any) => e.kind === k).length;
  const by = (k: string) => { const m = new Map<string, number>(); for (const e of E) if (e.kind === k) m.set(e.name, (m.get(e.name) || 0) + 1); return [...m].sort((a, b) => b[1] - a[1]); };
  const caps = by('capture'), lv = by('level'), conq = by('conquer');
  const stories: string[] = [];
  if (caps[0]) stories.push(`<b>${esc(caps[0][0])}</b> captured <b>${caps[0][1]}</b> galaxy system${caps[0][1] > 1 ? 's' : ''}${caps[1] ? (caps[1][1] === caps[0][1] ? `, tied with ${esc(caps[1][0])}` : `, with ${esc(caps[1][0])} close behind (${caps[1][1]})`) : ''}.`);
  if (conq[0]) stories.push(`<b>${esc(conq[0][0])}</b> conquered <b>${conq[0][1]}</b> world${conq[0][1] > 1 ? 's' : ''} in the campaign.`);
  if (lv[0]) stories.push(`<b>${esc(lv[0][0])}</b> climbed <b>${lv[0][1]}</b> pilot level${lv[0][1] > 1 ? 's' : ''}.`);
  for (const e of E) { if (stories.length >= 5) break; if (e.kind === 'singularity') stories.push(`<b>${esc(e.name)}</b> broke through the Singularity${(e.data as any)?.tier ? ` on Tier ${esc((e.data as any).tier)}` : ''}.`); else if (e.kind === 'loot' && ((e.data as any)?.rar ?? 0) >= 5) stories.push(`<b>${esc(e.name)}</b> pulled a ${['','','','','','Mythic','Relic','Exotic','Ascendant','Cosmic'][(e.data as any).rar] || 'rare'} part.`); else if (e.kind === 'tier') stories.push(`<b>${esc(e.name)}</b> pushed into campaign Tier ${esc((e.data as any)?.tier ?? (e.data as any)?.to ?? '')}.`); }
  const np = cnt('new_pilot');
  const top = L.slice(0, 5).map((r: any, i: number) => { const p = prev.get(r.user_id) as any, mv = p?.rk ? p.rk - (i + 1) : 0; return { ...r, i: i + 1, mv }; });
  const arena = L.filter((r: any) => r.arena != null).sort((a: any, b: any) => b.arena - a.arena).slice(0, 3);
  const terr = await territory();
  return { terr, d, stats: { caps: cnt('capture'), conq: cnt('conquer'), lv: cnt('level'), np, loot: cnt('loot'), ships: cnt('ship') }, stories, top, arena, news: news || [], L };
}

const SHOTS = [['em-hero', 'Lance beams through a hive swarm'], ['em-act1', 'Dreadnought tank on a lava moon'], ['em-act2', 'Outpost Warden boss fight'], ['em-act3', 'Mortar storm in the gas giant']];
// The hero: the five newest features, a different one in the big slot each day. To feature something new, swap a row
// and put img/em-f-<pic>.jpg (1040x585) and img/em-f-<pic>-s.jpg (520x292) on the site.
// [picture, label, headline, one or two sentences, button, where it opens, colour, text on the button]
const FEATS: [string, string, string, string, string, string, string, string][] = [
  ['pilots', 'Pilots', '31 pilots want to fly with you', 'Open a free Pilot Box every day, pick one pilot and your ship gets their bonus everywhere. Cosmic is 1 in 100 million.', 'Open my free box →', 'tab=pilots', '#3df0ff', '#04121a'],
  ['ships', 'New ships', 'Bigger ships, all rebuilt', 'New hulls, neon trim and a fighter wing that goes after the boss. The Titans tower over everything.', 'See the fleet →', 'tab=fleet', '#c77dff', '#14041f'],
  ['zones', 'Deep Void', 'The richest systems on the map', 'The Deep Void pays ×12 and the Outer Reach pays ×4. The fights are the hardest in the galaxy.', 'Open the galaxy →', 'tab=gal', '#ff9a3d', '#1a0d00'],
  ['capitol', 'Capitol Cities', 'Build a city. Or take one.', 'A Capitol pays 100× and forges the Imperion super titan. Rivals can lay siege to it.', 'Find a Capitol →', 'tab=gal', '#8fb0ff', '#050a1f'],
  ['arena', 'Arena', 'Five pilots. One podium.', 'Four minutes, one sector, everyone for themselves. Win it and your pilot stands in the middle.', 'Find a match →', 'tab=arena', '#ffd34a', '#1a1000'],
];
const utm = (c: string) => `utm_source=email&utm_medium=daily&utm_campaign=${c}`;
function html(g: any, me: any, unsubUrl: string, pro = false) {
  const s = g.stats, gold = '#ffc94a', cy = '#3df0ff', pk = '#ff5ad8', F = 'Arial,Helvetica,sans-serif';
  const day = Math.floor(Date.parse(g.d) / 864e5), hi = day % SHOTS.length, side = [SHOTS[(hi + 1) % 4], SHOTS[(hi + 2) % 4]];
  const stat = (v: number, l: string) => `<td align="center" style="padding:12px 4px;width:25%"><div style="font:800 24px/1 ${F};color:#fff">${num(v)}</div><div style="font:700 10.5px/1.4 ${F};color:#9a93c0;letter-spacing:1px;text-transform:uppercase;margin-top:5px">${l}</div></td>`;
  const sec = (t: string, c = cy) => `<div style="font:800 12px/1 ${F};letter-spacing:2.5px;color:${c};text-transform:uppercase;margin:34px 0 12px">${t}</div>`;
  const pill = (r: number) => { const t = rank(r); return `<span style="display:inline-block;padding:2px 8px;border-radius:99px;border:1px solid ${t[2]};color:${t[2]};font:800 11px/1.4 ${F}">${t[1]} ${r}</span>`; };
  const mv = (m: number) => m > 0 ? `<span style="color:#7dff6a">▲${m}</span>` : m < 0 ? `<span style="color:#ff6a8a">▼${-m}</span>` : '<span style="color:#5d5880">•</span>';
  const btn = (t: string, href: string, bg = cy, fg = '#04121a') => `<a href="${href}" style="display:inline-block;padding:15px 32px;border-radius:14px;background:${bg};color:${fg};font:800 16px/1 ${F};text-decoration:none">${t}</a>`;
  const T = g.terr, mine = me ? T.T.filter((r: any) => r.owner_id === me.id).length : 0, held = T.T.length, free = T.total - held;
  const fi = ((day - 20455) % 5 + 5) % 5, lead = FEATS[fi], rest = [1, 2, 3, 4].map(i => FEATS[(fi + i) % 5]);
  const fUrl = (f: typeof lead) => `${SITE}/game?${f[5]}&${utm('feat_' + f[0])}`;
  const tile = (f: typeof lead, l: boolean) => `<td width="50%" style="width:50%;vertical-align:top;padding:0 ${l ? '5px 10px 0' : '0 10px 5px'}"><a href="${fUrl(f)}" style="display:block;text-decoration:none;background:#15102e;border:1px solid #2c2556;border-radius:14px"><img src="${SITE}/img/em-f-${f[0]}-s.jpg" width="246" alt="${esc(f[2])}" style="display:block;width:100%;height:auto;border:0;border-radius:13px 13px 0 0"><span style="display:block;padding:10px 12px 13px"><span style="display:block;font:800 11px/1.3 ${F};letter-spacing:1px;color:${f[6]};text-transform:uppercase">${f[1]}</span><span style="display:block;font:800 15px/1.3 ${F};color:#fff;margin-top:3px">${f[2]}</span></span></a></td>`;
  const hero = `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#15102e;background-image:linear-gradient(180deg,#1d1446,#100b26);border:1px solid ${lead[6]};border-radius:18px"><tr><td style="padding:0"><a href="${fUrl(lead)}"><img src="${SITE}/img/em-f-${lead[0]}.jpg" width="510" alt="${esc(lead[2])}" style="display:block;width:100%;height:auto;border:0;border-radius:17px 17px 0 0"></a></td></tr>
<tr><td style="padding:18px 20px 22px"><div style="font:800 12px/1 ${F};letter-spacing:2.5px;color:${lead[6]};text-transform:uppercase">New · ${lead[1]}</div><div style="font:800 27px/1.15 ${F};color:#fff;margin-top:8px">${lead[2]}</div><div style="font:15px/1.5 ${F};color:#c9c2ea;margin-top:8px">${lead[3]}</div><div style="margin-top:16px">${btn(lead[4], fUrl(lead), lead[6], lead[7])}</div></td></tr></table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:10px"><tr>${tile(rest[0], true)}${tile(rest[1], false)}</tr><tr>${tile(rest[2], true)}${tile(rest[3], false)}</tr></table>`;
  const headline = g.stories[0] || `${num(s.caps)} systems changed hands in the last 24 hours.`;
  const you = me ? (() => { const i = g.L.findIndex((r: any) => r.user_id === me.id), r = g.L[i]; if (!r) return `<div style="margin-top:16px;padding:14px 16px;border-radius:14px;background:#15102e;border:1px solid #2c2556;font:14px/1.5 ${F};color:#d8d3f0">You're not on the board yet. One run puts your fleet power in the rankings.</div>`; return `<div style="margin-top:16px;padding:14px 16px;border-radius:14px;background:#15102e;border:1px solid #2c2556;font:14px/1.55 ${F};color:#d8d3f0">You're <b style="color:${gold}">#${i + 1}</b> with <b>${num(r.power)}</b> fleet power${r.arena != null ? ` · ${pill(r.arena)}` : ''}. ${i > 0 ? `<b>${esc(g.L[i - 1].name)}</b> is only <b style="color:${gold}">${num(g.L[i - 1].power - r.power)}</b> ahead. One good run could flip it.` : 'You hold the top spot. Everyone is coming for it.'}</div>`; })() : '';
  const legend = T.owners.slice(0, 6).map((o: any) => `<tr><td style="padding:5px 0;width:18px"><div style="width:12px;height:12px;border-radius:3px;background:${me && o.id === me.id ? gold : o.col}"></div></td><td style="padding:5px 6px;font:700 13.5px/1.3 ${F};color:#e8e4ff">${esc(o.name)}${me && o.id === me.id ? ' <span style="color:' + gold + '">(you)</span>' : ''}</td><td align="right" style="padding:5px 0;font:800 13.5px/1.3 ${F};color:#fff">${o.n}</td></tr>`).join('');
  const perks: [string, string][] = [['2× XP', 'from every run'], ['1.5× credits', 'runs, sieges, arena'], ['+50% loot', 'more parts per wreck'], ['Fast forward 1.5×', 'battle speed'], ['Auto battle', 'your ship flies itself'], ['Titan class ships', 'Aurelion, Nyxara, Omnarch']];
  const proCard = pro ? '' : `
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:34px;border-radius:18px;background:#1a0f2e;background-image:linear-gradient(135deg,#2a1248 0%,#140b2a 55%,#0b1a2e 100%);border:1px solid #5a2d8a"><tr><td style="padding:0">
<a href="${SITE}/game?pro=1&${utm('pro')}"><img src="${SITE}/img/em-pro-ship.jpg" width="512" alt="Sovereign dreadnought" style="display:block;width:100%;max-width:512px;height:auto;border:0;border-radius:18px 18px 0 0;opacity:.95"></a></td></tr>
<tr><td style="padding:20px 22px 24px">
<div style="font:800 12px/1 ${F};letter-spacing:3px;color:${gold}">★ LOOT FLEET PRO</div>
<div style="font:800 26px/1.15 ${F};color:#fff;margin-top:8px">Fly twice as far every day.</div>
<div style="font:14px/1.55 ${F};color:#c9c2ea;margin-top:8px">Double XP, more credits, more loot, your ship flies itself, and Pro history unlocks the Titan class. Pro boosts never touch arena ship stats, so the arena stays fair.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:14px">${[0, 2, 4].map(i => `<tr>${[perks[i], perks[i + 1]].map(p => `<td style="padding:6px 6px 6px 0;width:50%;vertical-align:top"><div style="font:800 14px/1.3 ${F};color:#fff"><span style="color:${pk}">✦</span> ${p[0]}</div><div style="font:12px/1.4 ${F};color:#9a93c0;padding-left:16px">${p[1]}</div></td>`).join('')}</tr>`).join('')}</table>
<div style="margin-top:18px">${btn('★ Go Pro · $19.99/mo', `${SITE}/game?pro=1&${utm('pro')}`, gold, '#1a1000')}</div>
<div style="font:11.5px/1.5 ${F};color:#7d77a3;margin-top:8px">Cancel any time. Also available in the iPhone and Android apps.</div>
</td></tr></table>`;
  return `<!doctype html><html><head><meta name="viewport" content="width=device-width"><meta name="color-scheme" content="dark"><meta name="supported-color-schemes" content="dark"><title>Loot Fleet daily report</title></head>
<body style="margin:0;padding:0;background:#07050f"><div style="display:none;max-height:0;overflow:hidden">Five new things to fly today, the live galaxy map and last night's battles.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#07050f"><tr><td align="center" style="padding:22px 10px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background-color:#0e0a22;background-image:linear-gradient(180deg,#140d30,#0b0819);border:1px solid #2a2350;border-radius:20px">
<tr><td align="center" style="padding:22px 24px 4px"><a href="${SITE}/?${utm('report')}"><img src="${SITE}/img/logo-email.png" width="104" height="104" alt="Loot Fleet" style="display:block;border:0"></a>
<div style="font:800 11.5px/1 ${F};letter-spacing:3px;color:${gold};margin-top:6px">DAILY REPORT · ${new Date(g.d + 'T12:00:00Z').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }).toUpperCase()}</div></td></tr>
<tr><td style="padding:16px 24px 28px">
${hero}
${sec('While you were away')}
<div style="font:800 24px/1.2 ${F};color:#fff">${headline}</div>
<div style="font:14.5px/1.55 ${F};color:#b9b2dc;margin-top:8px">The galaxy moved while you were away. Your daily supply drop has reset and your idle income is waiting in the hangar.</div>
<div style="margin-top:16px">${btn('Fly now →', `${SITE}/game?${utm('hero')}`)}</div>
${sec('Today in space')}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#15102e;border-radius:14px"><tr>${stat(s.caps, 'Systems taken')}${stat(s.conq, 'Worlds won')}${stat(s.lv, 'Level ups')}${stat(s.np, 'New pilots')}</tr></table>
${g.stories.length > 1 ? `<ul style="margin:14px 0 0;padding-left:18px;font:14px/1.6 ${F};color:#d8d3f0">${g.stories.slice(1).map((x: string) => `<li style="margin:4px 0">${x}</li>`).join('')}</ul>` : ''}
${sec('Galaxy control', pk)}
<a href="${SITE}/game?tab=gal&${utm('map')}"><img src="${FN}?map=${g.d}${me ? '&p=' + me.p.token : ''}" width="512" alt="Live galaxy map: who owns which systems" style="display:block;width:100%;max-width:512px;height:auto;border:0;border-radius:14px;background:#07050f"></a>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:12px"><tr><td style="vertical-align:top;width:58%;padding-right:10px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">${legend}</table></td>
<td style="vertical-align:top;width:42%"><div style="background:#15102e;border-radius:12px;padding:12px;font:13px/1.5 ${F};color:#b9b2dc"><div style="font:800 22px/1 ${F};color:#fff">${num(free)}</div>systems still unclaimed of ${num(T.total)}${me ? `<div style="margin-top:8px;font:800 15px/1.2 ${F};color:${gold}">${mine ? `You hold ${mine}` : 'You hold none yet'}</div>` : ''}</div></td></tr></table>
<div style="font:13.5px/1.55 ${F};color:#b9b2dc;margin-top:10px">${mine ? 'Rivals can raid your systems while you sleep. Log in to collect their income and shore up your defenses.' : 'Every system you hold pays income around the clock. Claim one before someone else does.'}</div>
<div style="margin-top:14px">${btn(mine ? 'Defend my systems →' : 'Claim a system →', `${SITE}/game?tab=gal&${utm('map')}`, pk, '#1a0012')}</div>
${sec('Rankings', gold)}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font:14px/1.4 ${F};color:#e8e4ff">${g.top.map((r: any) => `<tr><td style="padding:9px 6px;border-bottom:1px solid #221c44;width:26px;color:${r.i === 1 ? gold : '#9a93c0'};font-weight:800">${r.i}</td><td style="padding:9px 6px;border-bottom:1px solid #221c44"><b>${esc(r.name)}</b> ${r.arena != null ? pill(r.arena) : ''}<div style="font-size:12px;color:#9a93c0">${esc(SHIPN[r.ship] || r.ship)} · Lv ${r.lvl}</div></td><td align="right" style="padding:9px 6px;border-bottom:1px solid #221c44;font-weight:800;color:${gold}">${num(r.power)} ${mv(r.mv)}</td></tr>`).join('')}</table>
${g.arena.length ? `<div style="margin-top:12px;font:13px/1.7 ${F};color:#9a93c0">Arena leaders: ${g.arena.map((r: any) => `<b style="color:#e8e4ff">${esc(r.name)}</b> ${pill(r.arena)}`).join(' &nbsp; ')}</div>` : ''}
${you}
<div style="margin-top:14px">${btn('Climb the ranks →', `${SITE}/game?tab=arena&${utm('ranks')}`, gold, '#1a1000')}</div>
${sec('Out on the front line')}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>${side.map(([f, a]) => `<td style="width:50%;padding:0 ${f === side[0][0] ? '5px 0 0' : '0 0 5px'};vertical-align:top"><a href="${SITE}/game?${utm('scene')}"><img src="${SITE}/img/${f}.jpg" width="251" alt="${esc(a)}" style="display:block;width:100%;height:auto;border:0;border-radius:12px"></a><div style="font:700 12.5px/1.4 ${F};color:#c9c2ea;margin-top:6px">${esc(a)}</div></td>`).join('')}</tr></table>
<div style="font:14px/1.55 ${F};color:#b9b2dc;margin-top:12px">Dreadnought tanks, gunship squadrons and bosses get tougher every campaign tier. Can your build survive Tier 5?</div>
${g.news.length ? `${sec('New in the game')}${g.news.map((n: any) => `<div style="padding:10px 0;border-bottom:1px solid #221c44"><div style="font:800 15px/1.4 ${F};color:#fff">${esc(n.title)}</div>${n.body ? `<div style="font:13.5px/1.5 ${F};color:#b9b2dc;margin-top:2px">${esc(n.body)}</div>` : ''}</div>`).join('')}<div style="font:12px/1.5 ${F};color:#7d77a3;margin-top:8px">Live now in the browser. The iPhone and Android apps update within a day or two.</div>` : ''}
${proCard}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:30px"><tr><td align="center"><div style="font:800 18px/1.3 ${F};color:#fff;margin-bottom:12px">Your fleet is fueled and waiting.</div>${btn('Launch Loot Fleet →', `${SITE}/game?${utm('footer')}`)}</td></tr></table>
</td></tr></table>
<div style="max-width:560px;font:11.5px/1.6 ${F};color:#6c6690;padding:16px 10px">You're getting this because you have a Loot Fleet account. <a href="${unsubUrl}" style="color:#9a93c0">Unsubscribe from daily reports</a> · <a href="${SITE}/privacy" style="color:#9a93c0">Privacy</a></div>
</td></tr></table></body></html>`;
}
const subject = (g: any) => {
  const s = g.stats, free = g.terr ? g.terr.total - g.terr.T.length : 0, topAr = Math.max(0, ...g.L.map((r: any) => r.arena || 0));
  const day = Math.floor(Date.parse(g.d) / 864e5);
  const pool: string[] = [
    `🚨 ${num(free)} star systems have no owner right now`,
    `Your hangar is piling up with uncollected credits`,
    `The rarest drop in Loot Fleet is 1 in a million 👀`,
    `💀 Dreadnought tanks don't go down easy`,
    `The galaxy map changed while you were asleep`,
    `Can your ship survive Tier 5? 💥`,
    `🎁 Your free supply drop is waiting`,
    `12 arena ranks. How far can you climb?`,
    `This build melts an entire swarm in seconds`,
    `⚔️ Rival pilots are carving up the galaxy`,
    `The last 10 ships take months to unlock. Start now.`,
    `🔥 Gunship squadrons just entered your sector`,
    `You're one run away from your next ship`,
    `What's hiding at the edge of the galaxy?`,
    `${num(s.caps)} systems changed hands in 24 hours ⚡`,
  ];
  if (topAr && topAr < 3300) pool.push(`Nobody has reached Eternal rank. Yet. 🏆`);
  if (g.news[0] && day % 3 === 0) return `🆕 ${g.news[0].title}`;
  return pool[day % pool.length];
};

async function recipients() {
  const out: { id: string; email: string }[] = [];
  for (let page = 1; page < 50; page++) { const { data, error } = await db.auth.admin.listUsers({ page, perPage: 1000 }); if (error) throw error; for (const u of data.users) if (u.email && /^[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(u.email.trim()) && !/privaterelay\.appleid\.com$|@(gnail|gmial|gmai|gamil|gmal|hotmial|yahooo)\.|\.(con|cmo|comm)$|@(acc\.gg|test\.|example\.)|^(fake|test)@/i.test(u.email.trim())) out.push({ id: u.id, email: u.email }); if (data.users.length < 1000) break; }
  const { data: pf } = await db.from('email_prefs_v2').select('user_id,unsub,token,last_sent');
  const P = new Map((pf || []).map((p: any) => [p.user_id, p]));
  const miss = out.filter(u => !P.has(u.id)).map(u => ({ user_id: u.id }));
  if (miss.length) { const { data: ins } = await db.from('email_prefs_v2').upsert(miss, { onConflict: 'user_id' }).select('user_id,unsub,token,last_sent'); for (const p of ins || []) P.set(p.user_id, p); }
  return out.map(u => ({ ...u, p: P.get(u.id) as any })).filter(u => u.p && !u.p.unsub);
}

Deno.serve(async (req) => {
  const url = new URL(req.url);
  const tok = url.searchParams.get('u');
  if (tok) { await db.from('email_prefs_v2').update({ unsub: true, updated_at: new Date().toISOString() }).eq('token', tok);
    return new Response(`<!doctype html><meta name="viewport" content="width=device-width"><body style="background:#07050f;color:#e8e4ff;font:16px Arial;text-align:center;padding:60px 20px"><h2>You're unsubscribed</h2><p>No more daily reports. You can turn them back on any time in the game's Settings.</p><p><a style="color:#3df0ff" href="${SITE}/game">Back to Loot Fleet</a></p>`, { headers: { 'content-type': 'text/html; charset=utf-8' } }); }
  const mp = url.searchParams.get('map');
  if (mp) { let meId: string | null = null; const pt = url.searchParams.get('p'); if (pt && /^[0-9a-f-]{36}$/i.test(pt)) { const { data } = await db.from('email_prefs_v2').select('user_id').eq('token', pt).maybeSingle(); meId = data?.user_id || null; }
    return new Response(await mapPng(meId), { headers: { 'content-type': 'image/png', 'cache-control': 'public, max-age=1800' } }); }
  if (!KEY || req.headers.get('x-feed-key') !== KEY) return new Response('forbidden', { status: 403 });
  const g = await gather();
  if (url.searchParams.get('preview')) return new Response(html(g, null, '#', url.searchParams.get('pro') === '1'), { headers: { 'content-type': 'text/html; charset=utf-8' } });
  const body = await req.json().catch(() => ({}));
  // snapshot today's ranks so tomorrow's email can show movers
  await db.from('lb_snap_v2').upsert(g.L.map((r: any, i: number) => ({ day: g.d, user_id: r.user_id, power: r.power, arena: r.arena, rk: i + 1 })), { onConflict: 'day,user_id' });
  let rs = await recipients();
  const PRO = new Set<string>();
  for (let i = 0; i < rs.length; i += 500) { const { data: pr } = await db.rpc('lb_pro_v2', { ids: rs.slice(i, i + 500).map(r => r.id) }); for (const x of (pr || []) as any[]) PRO.add(typeof x === 'string' ? x : (x.user_id ?? x.lb_pro_v2)); }
  if (body.to) rs = rs.filter(r => r.email.toLowerCase() === String(body.to).toLowerCase()).slice(0, 1);
  else rs = rs.filter(r => r.p.last_sent !== g.d);
  if (body.dry || !RESEND) return Response.json({ dry: true, provider: !!RESEND, would_send: rs.length, subject: subject(g), stories: g.stories.length, news: g.news.length });
  let sent = 0, fail = 0;
  for (let i = 0; i < rs.length; i += 90) {
    const chunk = rs.slice(i, i + 90);
    const batch = chunk.map(r => { const un = `${FN}?u=${r.p.token}`; return { from: FROM, to: [r.email], subject: subject(g), html: html(g, r, un, PRO.has(r.id)), headers: { 'List-Unsubscribe': `<${un}>`, 'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click' } }; });
    const res = await fetch('https://api.resend.com/emails/batch', { method: 'POST', headers: { Authorization: `Bearer ${RESEND}`, 'Content-Type': 'application/json' }, body: JSON.stringify(batch) });
    if (res.ok) { sent += chunk.length; if (!body.to) await db.from('email_prefs_v2').update({ last_sent: g.d }).in('user_id', chunk.map(r => r.id)); }
    else { fail += chunk.length; console.error('resend', res.status, (await res.text()).slice(0, 300)); }
  }
  return Response.json({ sent, fail, subject: subject(g) });
});
