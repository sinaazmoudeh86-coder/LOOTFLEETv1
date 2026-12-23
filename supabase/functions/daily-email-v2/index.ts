// Loot Fleet daily report email v1.0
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
  return { d, stats: { caps: cnt('capture'), conq: cnt('conquer'), lv: cnt('level'), np, loot: cnt('loot'), ships: cnt('ship') }, stories, top, arena, news: news || [], L };
}

function html(g: any, me: any, unsubUrl: string) {
  const s = g.stats, gold = '#ffc94a', cy = '#3df0ff';
  const stat = (v: number, l: string) => `<td align="center" style="padding:10px 4px;width:25%"><div style="font:800 24px/1 Arial,sans-serif;color:#fff">${num(v)}</div><div style="font:600 11px/1.4 Arial,sans-serif;color:#9a93c0;letter-spacing:1px;text-transform:uppercase;margin-top:4px">${l}</div></td>`;
  const sec = (t: string) => `<div style="font:800 12px/1 Arial,sans-serif;letter-spacing:2px;color:${cy};text-transform:uppercase;margin:26px 0 10px">${t}</div>`;
  const pill = (r: number) => { const t = rank(r); return `<span style="display:inline-block;padding:2px 8px;border-radius:99px;border:1px solid ${t[2]};color:${t[2]};font:800 11px/1.4 Arial,sans-serif">${t[1]} ${r}</span>`; };
  const mv = (m: number) => m > 0 ? `<span style="color:#7dff6a">▲${m}</span>` : m < 0 ? `<span style="color:#ff6a8a">▼${-m}</span>` : '<span style="color:#5d5880">•</span>';
  const you = me ? (() => { const i = g.L.findIndex((r: any) => r.user_id === me.id), r = g.L[i]; if (!r) return ''; return `<div style="margin-top:18px;padding:14px 16px;border-radius:14px;background:#15102e;border:1px solid #2c2556;font:14px/1.5 Arial,sans-serif;color:#d8d3f0">You're <b style="color:${gold}">#${i + 1}</b> in fleet power with <b>${num(r.power)}</b>${r.arena != null ? ` · arena ${pill(r.arena)}` : ''}. ${i > 0 ? `<b>${esc(g.L[i - 1].name)}</b> is ${num(g.L[i - 1].power - r.power)} power ahead.` : 'Hold the top spot.'}</div>`; })() : '';
  return `<!doctype html><html><head><meta name="viewport" content="width=device-width"><meta name="color-scheme" content="dark"><title>Loot Fleet daily report</title></head>
<body style="margin:0;padding:0;background:#07050f"><div style="display:none;max-height:0;overflow:hidden">${esc(g.stories[0] ? g.stories[0].replace(/<[^>]+>/g, '') : 'Your daily report from the front line.')}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#07050f"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:linear-gradient(180deg,#120c2a,#0b0819);background-color:#0e0a22;border:1px solid #2a2350;border-radius:20px">
<tr><td align="center" style="padding:26px 24px 6px"><a href="${SITE}/?utm_source=email&utm_medium=daily&utm_campaign=report"><img src="${SITE}/img/logo-email.png" width="132" height="132" alt="Loot Fleet" style="display:block;border:0"></a>
<div style="font:800 12px/1 Arial,sans-serif;letter-spacing:3px;color:${gold};margin-top:8px">DAILY REPORT · ${new Date(g.d + 'T12:00:00Z').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }).toUpperCase()}</div></td></tr>
<tr><td style="padding:6px 24px 26px">
${sec('Today in space')}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#15102e;border-radius:14px"><tr>${stat(s.caps, 'Systems taken')}${stat(s.conq, 'Worlds won')}${stat(s.lv, 'Level ups')}${stat(s.np, 'New pilots')}</tr></table>
${g.stories.length ? `<ul style="margin:14px 0 0;padding-left:18px;font:14px/1.6 Arial,sans-serif;color:#d8d3f0">${g.stories.map((x: string) => `<li style="margin:4px 0">${x}</li>`).join('')}</ul>` : ''}
${sec('Rankings')}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font:14px/1.4 Arial,sans-serif;color:#e8e4ff">${g.top.map((r: any) => `<tr><td style="padding:8px 6px;border-bottom:1px solid #221c44;width:26px;color:${r.i === 1 ? gold : '#9a93c0'};font-weight:800">${r.i}</td><td style="padding:8px 6px;border-bottom:1px solid #221c44"><b>${esc(r.name)}</b> ${r.arena != null ? pill(r.arena) : ''}<div style="font-size:12px;color:#9a93c0">${esc(SHIPN[r.ship] || r.ship)} · Lv ${r.lvl}</div></td><td align="right" style="padding:8px 6px;border-bottom:1px solid #221c44;font-weight:800;color:${gold}">${num(r.power)} ${mv(r.mv)}</td></tr>`).join('')}</table>
${g.arena.length ? `<div style="margin-top:12px;font:13px/1.6 Arial,sans-serif;color:#9a93c0">Arena leaders: ${g.arena.map((r: any) => `<b style="color:#e8e4ff">${esc(r.name)}</b> ${pill(r.arena)}`).join(' &nbsp; ')}</div>` : ''}
${you}
${g.news.length ? `${sec('New in the game')}${g.news.map((n: any) => `<div style="padding:10px 0;border-bottom:1px solid #221c44"><div style="font:800 15px/1.4 Arial,sans-serif;color:#fff">${esc(n.title)}</div>${n.body ? `<div style="font:13.5px/1.5 Arial,sans-serif;color:#b9b2dc;margin-top:2px">${esc(n.body)}</div>` : ''}</div>`).join('')}<div style="font:12px/1.5 Arial,sans-serif;color:#7d77a3;margin-top:8px">Live now in the browser. The iPhone and Android apps update within a day or two.</div>` : ''}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:26px"><tr><td align="center"><a href="${SITE}/game?utm_source=email&utm_medium=daily&utm_campaign=report" style="display:inline-block;padding:15px 34px;border-radius:14px;background:${cy};color:#04121a;font:800 16px/1 Arial,sans-serif;text-decoration:none">Launch your fleet →</a></td></tr></table>
</td></tr></table>
<div style="max-width:560px;font:11.5px/1.6 Arial,sans-serif;color:#6c6690;padding:16px 10px">You're getting this because you have a Loot Fleet account. <a href="${unsubUrl}" style="color:#9a93c0">Unsubscribe from daily reports</a> · <a href="${SITE}/privacy" style="color:#9a93c0">Privacy</a></div>
</td></tr></table></body></html>`;
}
const subject = (g: any) => { const s = g.stats; return g.stories[0] ? `🚀 ${g.stories[0].replace(/<[^>]+>/g, '').replace(/\.$/, '')}` : `🚀 Loot Fleet daily: ${s.caps} systems taken, ${s.lv} level ups`; };

async function recipients() {
  const out: { id: string; email: string }[] = [];
  for (let page = 1; page < 50; page++) { const { data, error } = await db.auth.admin.listUsers({ page, perPage: 1000 }); if (error) throw error; for (const u of data.users) if (u.email && !/privaterelay\.appleid\.com$/i.test(u.email)) out.push({ id: u.id, email: u.email }); if (data.users.length < 1000) break; }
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
  if (!KEY || req.headers.get('x-feed-key') !== KEY) return new Response('forbidden', { status: 403 });
  const g = await gather();
  if (url.searchParams.get('preview')) return new Response(html(g, null, '#'), { headers: { 'content-type': 'text/html; charset=utf-8' } });
  const body = await req.json().catch(() => ({}));
  // snapshot today's ranks so tomorrow's email can show movers
  await db.from('lb_snap_v2').upsert(g.L.map((r: any, i: number) => ({ day: g.d, user_id: r.user_id, power: r.power, arena: r.arena, rk: i + 1 })), { onConflict: 'day,user_id' });
  let rs = await recipients();
  if (body.to) rs = rs.filter(r => r.email.toLowerCase() === String(body.to).toLowerCase()).slice(0, 1);
  else rs = rs.filter(r => r.p.last_sent !== g.d);
  if (body.dry || !RESEND) return Response.json({ dry: true, provider: !!RESEND, would_send: rs.length, subject: subject(g), stories: g.stories.length, news: g.news.length });
  let sent = 0, fail = 0;
  for (let i = 0; i < rs.length; i += 90) {
    const chunk = rs.slice(i, i + 90);
    const batch = chunk.map(r => { const un = `${FN}?u=${r.p.token}`; return { from: FROM, to: [r.email], subject: subject(g), html: html(g, r, un), headers: { 'List-Unsubscribe': `<${un}>`, 'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click' } }; });
    const res = await fetch('https://api.resend.com/emails/batch', { method: 'POST', headers: { Authorization: `Bearer ${RESEND}`, 'Content-Type': 'application/json' }, body: JSON.stringify(batch) });
    if (res.ok) { sent += chunk.length; if (!body.to) await db.from('email_prefs_v2').update({ last_sent: g.d }).in('user_id', chunk.map(r => r.id)); }
    else { fail += chunk.length; console.error('resend', res.status, (await res.text()).slice(0, 300)); }
  }
  return Response.json({ sent, fail, subject: subject(g) });
});
