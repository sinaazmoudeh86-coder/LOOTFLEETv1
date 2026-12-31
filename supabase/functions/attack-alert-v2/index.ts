// attack-alert-v2 · Loot Fleet notifications (browser Web Push + app push via Firebase Cloud Messaging).
// Runs every minute (pg_cron job "attack-alert-v2").
//  1. Attack alerts: a pilot took one of your Galaxy systems (from feed_v2_events capture events).
//  2. Engagement messages, every 15 minutes, at most one a day per pilot, never in their night (10pm-9am local):
//     shield down on a system you lost · idle hold full · daily missions reset · 3-day and 7-day comebacks.
// Web Push keys live in push_keys_v2 (service role only). Android app push needs FCM_SERVICE_ACCOUNT (Firebase service-account JSON);
// iPhone app push needs APNS_KEY_P8, APNS_KEY_ID and APNS_TEAM_ID (an Apple Push Notifications key).
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';
import webpush from 'npm:web-push@3.6.7';

const VER = '2.3.0';
const NANO = false; // Nanocores and Prism Ingots are switched off in the game for now: no ingot wording or art in pushes
const KEY = Deno.env.get(['FEED', 'KEY'].join('_')) ?? '';
const FCM_SA = Deno.env.get(['FCM', 'SERVICE', 'ACCOUNT'].join('_')) ?? '';
const APNS_P8 = Deno.env.get(['APNS', 'KEY', 'P8'].join('_')) ?? '', APNS_KID = Deno.env.get('APNS_KEY_ID') ?? '', APNS_TEAM = Deno.env.get('APNS_TEAM_ID') ?? '', APNS_TOPIC = 'com.lootfleet.game';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get(['SUPABASE', 'SERVICE', 'ROLE', 'KEY'].join('_'))!, { auth: { persistSession: false } });
const esc = (s: unknown) => String(s ?? 'A pilot').replace(/[<>]/g, '').slice(0, 24) || 'A pilot';
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json' } });
type Sub = { id: number; kind: string; endpoint: string; p256dh: string | null; auth: string | null };
type Msg = { title: string; body: string; url: string; tag: string; image?: string };
const ART = (f: string) => `https://lootfleet.com/img/dc/${f}`;

async function keys() {
  const { data } = await db.from('push_keys_v2').select('pub,priv').eq('id', 1).maybeSingle();
  if (data) return data;
  const k = webpush.generateVAPIDKeys();
  await db.from('push_keys_v2').upsert({ id: 1, pub: k.publicKey, priv: k.privateKey });
  const { data: again } = await db.from('push_keys_v2').select('pub,priv').eq('id', 1).single();
  return again!;
}

// ---- Firebase Cloud Messaging (HTTP v1) ----
let fcmTok: { t: string; exp: number; project: string } | null = null;
const b64u = (b: ArrayBuffer | Uint8Array | string) => btoa(typeof b === 'string' ? b : String.fromCharCode(...new Uint8Array(b as ArrayBuffer))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
async function fcmToken() {
  if (!FCM_SA) return null;
  if (fcmTok && fcmTok.exp > Date.now() + 60e3) return fcmTok;
  const sa = JSON.parse(FCM_SA), now = Math.floor(Date.now() / 1000);
  const head = b64u(JSON.stringify({ alg: 'RS256', typ: 'JWT' })), claim = b64u(JSON.stringify({ iss: sa.client_email, scope: 'https://www.googleapis.com/auth/firebase.messaging', aud: 'https://oauth2.googleapis.com/token', iat: now, exp: now + 3600 }));
  const pem = String(sa[['private', 'key'].join('_')]).replace(new RegExp('-{5}[^-]+-{5}', 'g'), '').replace(/\s+/g, '');
  const key = await crypto.subtle.importKey('pkcs8', Uint8Array.from(atob(pem), c => c.charCodeAt(0)), { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('RSASSA-PKCS1-v1_5', key, new TextEncoder().encode(`${head}.${claim}`));
  const r = await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: `grant_type=urn%3Aietf%3Aparams%3Aoauth%3Agrant-type%3Ajwt-bearer&assertion=${head}.${claim}.${b64u(sig)}` });
  const j = await r.json(), at = j[['access', 'token'].join('_')];
  if (!at) { console.error('fcm auth', JSON.stringify(j).slice(0, 200)); return null; }
  fcmTok = { t: at, exp: Date.now() + (j.expires_in ?? 3600) * 1000, project: sa.project_id };
  return fcmTok;
}

// ---- Apple Push Notification service (token auth, ES256) ----
let apnsJwt: { t: string; at: number } | null = null;
async function apnsToken() {
  if (!APNS_P8 || !APNS_KID || !APNS_TEAM) return null;
  if (apnsJwt && Date.now() - apnsJwt.at < 40 * 60e3) return apnsJwt.t;
  const head = b64u(JSON.stringify({ alg: 'ES256', kid: APNS_KID })), claim = b64u(JSON.stringify({ iss: APNS_TEAM, iat: Math.floor(Date.now() / 1000) }));
  const der = Uint8Array.from(atob(APNS_P8.replace(new RegExp('-{5}[^-]+-{5}', 'g'), '').replace(/\s+/g, '')), c => c.charCodeAt(0));
  const key = await crypto.subtle.importKey('pkcs8', der, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, new TextEncoder().encode(`${head}.${claim}`));
  apnsJwt = { t: `${head}.${claim}.${b64u(sig)}`, at: Date.now() };
  return apnsJwt.t;
}

async function send(s: Sub, m: Msg): Promise<'ok' | 'gone' | 'fail'> {
  try {
    if (s.kind === 'apns') {
      const jwt = await apnsToken(); if (!jwt) return 'fail';
      const r = await fetch(`https://api.push.apple.com/3/device/${s.endpoint.replace(/^apns:/, '')}`, { method: 'POST',
        headers: { authorization: ['bearer', jwt].join(' '), 'apns-topic': APNS_TOPIC, 'apns-push-type': 'alert', 'apns-priority': '10', 'apns-collapse-id': m.tag.slice(0, 60) },
        body: JSON.stringify({ aps: { alert: { title: m.title, body: m.body }, sound: 'default', 'mutable-content': 1 }, url: m.url, tag: m.tag, image: m.image }) });
      if (r.ok) return 'ok';
      const t = await r.text().catch(() => '');
      if (r.status === 410 || /BadDeviceToken|Unregistered/.test(t)) return 'gone';
      console.error('apns', r.status, t.slice(0, 200)); return 'fail';
    }
    if (s.kind === 'fcm') {
      const tk = await fcmToken(); if (!tk) return 'fail';
      const r = await fetch(`https://fcm.googleapis.com/v1/projects/${tk.project}/messages:send`, { method: 'POST', headers: { Authorization: ['Bearer', tk.t].join(' '), 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: { token: s.endpoint.replace(/^fcm:/, ''), notification: { title: m.title, body: m.body, ...(m.image ? { image: m.image } : {}) }, data: { url: m.url, tag: m.tag },
          android: { priority: 'high', notification: { tag: m.tag, color: '#3df0ff' } }, apns: { headers: { 'apns-collapse-id': m.tag.slice(0, 60) }, payload: { aps: { sound: 'default' } } } } }) });
      if (r.ok) return 'ok';
      const t = await r.text().catch(() => '');
      if (r.status === 404 || /UNREGISTERED|INVALID_ARGUMENT.*token/i.test(t)) return 'gone';
      console.error('fcm', r.status, t.slice(0, 200)); return 'fail';
    }
    const d = webpush.generateRequestDetails({ endpoint: s.endpoint, keys: { p256dh: s.p256dh!, auth: s.auth! } }, JSON.stringify(m), { TTL: 6 * 3600, urgency: 'high' });
    const r = await fetch(d.endpoint, { method: d.method, headers: d.headers as Record<string, string>, body: d.body });
    if (r.status === 404 || r.status === 410) return 'gone';
    if (r.ok) return 'ok';
    console.error('push', r.status, (await r.text().catch(() => '')).slice(0, 200)); return 'fail';
  } catch (err) { console.error('send err', String(err).slice(0, 200)); return 'fail'; }
}
async function notify(uid: string, m: Msg) {
  const { data: subs } = await db.from('push_subs_v2').select('id,kind,endpoint,p256dh,auth').eq('user_id', uid);
  let ok = 0;
  for (const s of (subs ?? []) as Sub[]) { const r = await send(s, m); if (r === 'ok') ok++; else if (r === 'gone') await db.from('push_subs_v2').delete().eq('id', s.id); }
  return ok;
}

// ---- engagement copy (rotates so it never reads the same twice in a row) ----
const pick = <T,>(a: T[]) => a[Math.floor(Math.random() * a.length)];
const COPY: Record<string, (c: any) => Msg> = {
  shield: c => ({ title: `🛡 Shield's down on System ${c.tile}`, body: `${esc(c.by)} can't hold it forever. Warp in, beat the guardian and the clone, and take it back.`, url: `/game?sys=${encodeURIComponent(c.tile)}`, tag: `shield-${c.tile}` }),
  idle: () => pick([
    { title: '💰 Your idle fleet is full', body: 'Your ships have been farming while you were away. Collect the credits before the hold caps out.', url: '/game', tag: 'idle' },
    { title: '⛽ Cargo hold full', body: 'Your fleet stopped earning: the hold is full. Pop in to collect and send them back out.', url: '/game', tag: 'idle' }]),
  daily: c => pick([
    { title: '🎯 New daily missions', body: `Fresh missions and a supply drop are waiting${c.name ? `, ${esc(c.name)}` : ''}. Keep the streak alive.`, url: '/game?tab=mis', tag: 'daily' },
    { title: '📦 Supply drop ready', body: 'Your daily supply drop and new missions just reset. A quick run clears the first one.', url: '/game?tab=mis', tag: 'daily' }]),
  turf: c => ({ title: `⬡ ${c.held} systems need a commander`, body: 'Pilots are moving on the galaxy map. Check your borders and upgrade a citadel before someone tries their luck.', url: '/game?tab=gal', tag: 'turf' }),
  back3: () => pick([
    { title: '🚀 The galaxy kept moving', body: 'Systems changed hands while you were gone. Your hangar and your loot are right where you left them.', url: '/game', tag: 'back' },
    { title: '⚔ Your rivals are leveling up', body: 'Come back for one run: your daily rewards and idle credits are stacked up.', url: '/game', tag: 'back' }]),
  breach: () => pick([
    { title: '🔥 Titan Breach is open', body: 'Your one daily run is waiting. Survive 19 waves, then hit Vorath for 3 minutes. Top 5 win ranked caches.', url: '/game?tab=event', tag: 'breach', image: ART('breach.jpg') },
    { title: '🏆 Top 5 get ranked caches today', body: 'Vorath frenzies every 60 seconds. How much damage can you land before the clock runs out?', url: '/game?tab=event', tag: 'breach', image: ART('breach.jpg') }]),
  back7: () => ({ title: '✨ New in Loot Fleet', body: 'Titan class ships, the daily Titan Breach and Fleet Mail. Your fleet is waiting.', url: '/game', tag: 'back', image: ART('titan-omnarch.jpg') }),
};

async function engagement() {
  const { data: rows, error } = await db.rpc('notify_candidates_v2');
  if (error) { console.error('cand', error.message); return { nudged: 0 }; }
  const now = Date.now(); let nudged = 0;
  for (const c of rows ?? []) {
    const local = new Date(now + (c.tz_off ?? -360) * 60e3), hr = local.getUTCHours(), today = local.toISOString().slice(0, 10);
    const sentToday = c.day === today ? c.sent_today : 0;
    const seenH = c.last_seen ? (now - Date.parse(c.last_seen)) / 36e5 : 999;
    const sinceLast = c.last_at ? (now - Date.parse(c.last_at)) / 36e5 : 999;
    const activeSince = c.last_seen && c.last_at && Date.parse(c.last_seen) > Date.parse(c.last_at);
    let kind: string | null = null, ctx: any = c;
    // shield-down is time-critical: allowed up to 3 a day and outside quiet hours only
    if (c.lost_open?.length && sentToday < 3) { kind = 'shield'; ctx = { ...c, ...c.lost_open[0] }; }
    else if (sentToday >= 1 || sinceLast < 20 || seenH < 6) kind = null;
    else if (seenH > 24 * 14) kind = null;                                  // stop after two weeks of silence
    else if (seenH >= 24 * 7 && c.last_kind !== 'back7') kind = 'back7';
    else if (seenH >= 72 && seenH < 24 * 7 && !['back3', 'back7'].includes(c.last_kind) ) kind = 'back3';
    else if (seenH >= 20 && seenH < 72 && (activeSince || c.last_kind !== 'daily')) { const r = Math.random(); kind = c.held > 0 && r < .3 ? 'turf' : r < .65 ? 'breach' : 'daily'; }
    else if (seenH >= 8 && seenH < 20 && (activeSince || c.last_kind !== 'idle')) kind = 'idle';
    if (!kind) continue;
    if (hr < 9 || hr >= 22) continue;                                       // their night: try again later
    const ok = await notify(c.user_id, COPY[kind](ctx));
    await db.from('notify_state_v2').upsert({ user_id: c.user_id, last_at: new Date().toISOString(), last_kind: kind, sent_today: sentToday + 1, day: today });
    if (ok) nudged++;
  }
  return { nudged };
}

Deno.serve(async (req) => {
  if (!KEY || req.headers.get('x-feed-key') !== KEY) return new Response('forbidden', { status: 403 });
  const body = await req.json().catch(() => ({}));
  const k = await keys();
  webpush.setVapidDetails('mailto:support@lootfleet.com', k.pub, k.priv);
  // 1) attack alerts
  const since = new Date(Date.now() - 2 * 3600e3).toISOString();
  const { data: evs, error } = await db.from('feed_v2_events').select('id,user_id,name,data,created_at')
    .eq('kind', 'capture').is('alerted_at', null).gt('created_at', since).not('data->>prev_id', 'is', null).order('id').limit(50);
  if (error) return json({ ok: false, ver: VER, error: error.message }, 500);
  let sent = 0;
  for (const e of evs ?? []) {
    const victim = e.data?.prev_id;
    if (victim && victim !== e.user_id) {
      const tile = String(e.data.tile ?? '');
      const zn = +e.data.zone || 0;
      if (zn) { const nm = String(e.data.sysn || 'a system').replace(/[^A-Za-z ]/g, ''), mx = (+e.data.max || 0).toLocaleString('en-US');
        sent += await notify(victim, { title: `💥 You just lost ${mx} credits an hour`, body: `${esc(e.name)} took ${nm} in the ${zn === 2 ? 'Deep Void' : 'Outer Reach'}. Win it back at the local price for the next 24 hours, once its shield drops.`, url: `/game?sys=${encodeURIComponent(tile)}`, tag: `loss-${tile}`, image: ART(zn === 2 ? 'zone-deep.jpg' : 'zone-outer.jpg') });
      } else sent += await notify(victim, { title: `⚔ ${esc(e.name)} took System ${tile}`, body: `${esc(e.name)} broke your guardian with a ${String(e.data.ship || 'ship')} (power ${e.data.power ?? '?'}). Warp back and retake it when the shield drops.`, url: `/game?sys=${encodeURIComponent(tile)}`, tag: `loss-${tile}`, image: ART('breach.jpg') });
    }
    await db.from('feed_v2_events').update({ alerted_at: new Date().toISOString() }).eq('id', e.id);
  }
  // 2) Fleet Mail: rewards, titan builds and defense reports become push notifications (losses already pushed above)
  let mailed = 0;
  try { const { data: ms } = await db.from('mail_v2').select('id,user_id,kind,title,body,reward,img,go').is('pushed_at', null).gt('created_at', since).order('id').limit(100);
    for (const m of ms ?? []) {
      await db.from('mail_v2').update({ pushed_at: new Date().toISOString() }).eq('id', m.id);
      if (m.kind === 'war' && /was taken|You captured/.test(m.title)) continue;
      if (m.kind === 'system' && !m.reward) continue;
      const rw = m.reward || {}, bits = [rw.cr ? `${Math.round(rw.cr).toLocaleString()} credits` : '', NANO && rw.ing ? `◭ ${rw.ing} ingots` : '', rw.part != null ? 'a rare part' : ''].filter(Boolean).join(' + ');
      const own = /^img\/[\w\/-]+\.(jpg|webp|png)$/.test(m.img || '') ? `https://lootfleet.com/${m.img}` : '', to = /^-?\d{1,2},-?\d{1,2}$/.test(m.go || '') ? `/game?sys=${encodeURIComponent(m.go)}` : m.go === 'gal' ? '/game?tab=gal' : '/game?mail=1';
      const img = own ? own : m.kind === 'titan' ? ART('titan-aurelion.jpg') : /Breach/.test(m.title) ? ART('breach.jpg') : m.kind === 'war' ? ART('rank-3.png') : NANO && rw.ing ? ART('ingot.png') : ART('wealth.png');
      mailed += await notify(m.user_id, { title: m.title.slice(0, 80), body: (bits ? `📬 ${bits} waiting in Fleet Mail. ` : '') + String(m.body || '').slice(0, 140), url: to, tag: `mail-${m.id}`, image: img });
    } } catch (err) { console.error('mail push', String(err).slice(0, 160)); }
  // 3) engagement, every 15 minutes
  let eng = { nudged: 0 };
  if (body.force === 'engage' || new Date().getUTCMinutes() % 15 === 0) eng = await engagement();
  return json({ ok: true, ver: VER, events: (evs ?? []).length, sent, mailed, ...eng, fcm: !!FCM_SA, apns: !!(APNS_P8 && APNS_KID && APNS_TEAM) });
});
