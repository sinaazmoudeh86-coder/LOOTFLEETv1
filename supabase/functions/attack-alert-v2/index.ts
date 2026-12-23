// attack-alert-v2 · Loot Fleet: tell a pilot when another pilot takes one of their Galaxy systems.
// Runs every minute (pg_cron). Reads fresh 'capture' events from feed_v2_events where a pilot lost a system,
// sends a Web Push to every browser that pilot subscribed (push_subs_v2), and marks each event alerted_at.
// VAPID keys are created on first run and kept in push_keys_v2 (service role only); the client reads the public key via push_pubkey_v2().
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';
import webpush from 'npm:web-push@3.6.7';

const VER = '1.0.0';
const KEY = Deno.env.get(['FEED', 'KEY'].join('_')) ?? '';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get(['SUPABASE', 'SERVICE', 'ROLE', 'KEY'].join('_'))!, { auth: { persistSession: false } });
const esc = (s: unknown) => String(s ?? 'A pilot').replace(/[<>]/g, '').slice(0, 24) || 'A pilot';
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json' } });

async function keys() {
  const { data } = await db.from('push_keys_v2').select('pub,priv').eq('id', 1).maybeSingle();
  if (data) return data;
  const k = webpush.generateVAPIDKeys();
  await db.from('push_keys_v2').upsert({ id: 1, pub: k.publicKey, priv: k.privateKey });
  const { data: again } = await db.from('push_keys_v2').select('pub,priv').eq('id', 1).single();
  return again!;
}

Deno.serve(async (req) => {
  if (!KEY || req.headers.get('x-feed-key') !== KEY) return new Response('forbidden', { status: 403 });
  const k = await keys();
  webpush.setVapidDetails('mailto:support@lootfleet.com', k.pub, k.priv);
  const since = new Date(Date.now() - 2 * 3600e3).toISOString();
  const { data: evs, error } = await db.from('feed_v2_events').select('id,user_id,name,data,created_at')
    .eq('kind', 'capture').is('alerted_at', null).gt('created_at', since).not('data->>prev_id', 'is', null).order('id').limit(50);
  if (error) return json({ ok: false, ver: VER, error: error.message }, 500);
  let sent = 0, gone = 0;
  for (const e of evs ?? []) {
    const victim = e.data?.prev_id;
    if (victim && victim !== e.user_id) {
      const { data: subs } = await db.from('push_subs_v2').select('id,endpoint,p256dh,auth').eq('user_id', victim);
      const tile = String(e.data.tile ?? '');
      const msg = JSON.stringify({
        title: `⚔ ${esc(e.name)} took System ${tile}`,
        body: `Your system in the Loot Fleet galaxy was captured. Warp back and take it back when its shield drops.`,
        url: `/game?sys=${encodeURIComponent(tile)}`, tag: `loss-${tile}`,
      });
      for (const s of subs ?? []) {
        try {
          const d = webpush.generateRequestDetails({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, msg, { TTL: 6 * 3600, urgency: 'high' });
          const r = await fetch(d.endpoint, { method: d.method, headers: d.headers as Record<string, string>, body: d.body });
          if (r.status === 404 || r.status === 410) { await db.from('push_subs_v2').delete().eq('id', s.id); gone++; }
          else if (r.ok) sent++;
          else console.error('push', r.status, (await r.text().catch(() => '')).slice(0, 200));
        } catch (err) { console.error('push err', String(err).slice(0, 200)); }
      }
    }
    await db.from('feed_v2_events').update({ alerted_at: new Date().toISOString() }).eq('id', e.id);
  }
  return json({ ok: true, ver: VER, events: (evs ?? []).length, sent, gone });
});
