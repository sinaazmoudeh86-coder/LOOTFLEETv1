// =============================================================================
//  discord-feed-v2 · Loot Fleet 1.5 live feed → Discord
// -----------------------------------------------------------------------------
//  What changed from v1 (discord-feed):
//   · Events are written by database triggers the instant they happen
//     (feed_v2_events), so there is no snapshot diffing, no 1000-row cursor
//     gaps and no "it posted old stuff" storms. The function only drains a queue.
//   · An event is marked posted ONLY after Discord accepts it. A failed post is
//     retried next tick instead of being lost or double-posted.
//   · Anything older than NEWS_MAX is quietly retired, never announced late.
//   · Bursts are merged per pilot ("Nova took 4 systems") and capped at 10 embeds
//     per message, with the rest folded into one summary line.
//   · Two digests ride the same tick: a 6-hour Galaxy Sitrep and a Daily Report.
//
//  Schedule: pg_cron every minute (see supabase/discord-feed-v2.sql).
//  Secrets:  DISCORD_WEBHOOK_URL (shared with v1), FEED_KEY (shared with v1).
// =============================================================================
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';

const VER = '1.5.1';
const WEBHOOK = Deno.env.get('DISCORD_WEBHOOK_URL') ?? '';
const FEED_KEY = Deno.env.get('FEED_KEY') ?? '';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });

const SITE = 'https://lootfleet.com';
const PLAY = `${SITE}/game`;
const NEWS_MAX = 2 * 60 * 60 * 1000;      // never announce anything older than 2 hours
const SITREP_MS = 6 * 60 * 60 * 1000;
const MAX_EMBEDS = 10;
const LEVEL_MARKS = [10, 20, 30, 40, 50, 75, 100, 150, 200, 300, 500];

const RAR = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary', 'Mythic', 'Relic', 'Exotic', 'Ascendant', 'Cosmic'];
const RCOL = [0x9aa4b2, 0x5dff8a, 0x3dafff, 0xb46bff, 0xffb13d, 0xff4fd8, 0xe8ff5a, 0x3dffe0, 0xfff1a8, 0xff3d6e];
const SHIPS = ['razor', 'wisp', 'viper', 'mantis', 'talon', 'specter', 'shard', 'reaper', 'onyx', 'tempest', 'revenant', 'sabre', 'bastion', 'warlock', 'hive', 'slipstream', 'nemesis', 'eclipse', 'sovereign', 'leviathan', 'vesper'];
const SHIP_NAME = (k: string) => k ? k.charAt(0).toUpperCase() + k.slice(1) : 'Razor';
const SHIP_IMG = (k: unknown) => (typeof k === 'string' && /^[a-z]{2,16}$/.test(k) && SHIPS.includes(k)) ? `${SITE}/img/ship-${k}.webp` : undefined;
const WORLD: Record<string, string> = { verge: 'Neon Verge', ember: 'Ember Reach', glass: 'Glass Moon', rift: 'Violet Rift', static: 'Static Field', crimson: 'Crimson Nebula', spire: 'Void Spire', core: 'The Core', frost: 'Frost Shelf', coral: 'Coral Drift', rust: 'Rust Belt', forge: 'Sunken Forge', azure: 'Azure Tempest', obsidian: 'Obsidian Wastes', prism: 'Prism Nebula', eclipse: 'Eclipse Gate', maelstrom: 'Ion Maelstrom', singularity: 'The Singularity' };
const worldName = (id: string) => WORLD[id] ?? id.replace(/(^|[-_])(\w)/g, (_, a, b) => (a ? ' ' : '') + b.toUpperCase());

const COLOR: Record<string, number> = {
  capture: 0xff2e63, steal: 0xff2e63, conquer: 0x3df0ff, singularity: 0xb46bff, tier: 0xe8ff5a,
  level: 0x5d8bff, loot: 0xff4fd8, ship: 0x7dff6a, new_pilot: 0x8a93a8, throne: 0xffd23d, digest: 0x3df0ff, sitrep: 0xff7af5,
};
const PRIO: Record<string, number> = { singularity: 100, throne: 95, steal: 90, loot: 80, tier: 75, conquer: 60, capture: 50, ship: 45, level: 40, new_pilot: 10 };

const esc = (s: unknown) => String(s ?? 'A pilot').replace(/[*_~`|>@#\\]/g, '').slice(0, 24) || 'A pilot';
const fmt = (n: number) => n >= 1e9 ? (n / 1e9).toFixed(1) + 'B' : n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e3 ? (n / 1e3).toFixed(1) + 'K' : String(Math.round(n));
const tile = (id: string) => { const [q, r] = String(id).split(',').map(Number); const ring = Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r)); return `System ${id} · ring ${ring}`; };

type Ev = { id: number; kind: string; user_id: string | null; name: string | null; data: any; created_at: string };
type Embed = Record<string, unknown> & { _p: number };

function embedFor(k: string, who: string, d: any, evs: Ev[]): Embed | null {
  const foot = { text: 'Loot Fleet · lootfleet.com' };
  const base = (title: string, desc: string, ship?: string, extra: Record<string, unknown> = {}) =>
    ({ _p: PRIO[k] ?? 0, color: COLOR[k] ?? 0x3df0ff, title, description: desc, url: PLAY, footer: foot, timestamp: evs[evs.length - 1].created_at, ...(SHIP_IMG(ship) ? { thumbnail: { url: SHIP_IMG(ship) } } : {}), ...extra });
  switch (k) {
    case 'steal': {
      const n = evs.length, from = [...new Set(evs.map(e => esc(e.data.prev_name)))];
      return base(`⚔ TURF WAR · ${who} takes ${n > 1 ? n + ' systems' : 'a system'}`,
        `**${who}** beat ${from.slice(0, 3).map(f => `**${f}**`).join(', ')}${from.length > 3 ? ' and others' : ''}'s flagship and seized ${n > 1 ? n + ' systems' : tile(evs[0].data.tile)}.\n-# Holding ${d.held} system${d.held == 1 ? '' : 's'} · 6h shield up · fleet power ${fmt(+d.power || 0)}`, d.ship);
    }
    case 'capture': {
      const n = evs.length;
      // routine single expansions stay out of the channel
      const first = evs.some(e => e.data.held === 1);
      const mile = [10, 25, 50, 70].find(m => evs.some(e => e.data.held === m));
      if (!first && !mile && n < 3) return null;
      const t = first ? `⬡ FIRST FOOTHOLD · ${who}` : mile ? `⬡ ${mile} SYSTEMS · ${who}` : `⬡ EXPANSION · ${who} claims ${n} systems`;
      return base(t, first ? `**${who}** planted a flag on the galaxy map: ${tile(evs[0].data.tile)}.` : `**${who}** now holds **${d.held}** systems in the live galaxy.`, d.ship);
    }
    case 'conquer': {
      const worlds = evs.map(e => worldName(e.data.world));
      return base(`✦ WORLD CONQUERED · ${worlds.join(', ')}`, `**${who}** cleared every sector of ${worlds.map(w => `**${w}**`).join(', ')}.\n-# ${d.count} of 18 worlds conquered`, d.ship);
    }
    case 'singularity':
      return base(`◉ THE SINGULARITY FALLS · ${who}`, `**${who}** crossed the event horizon and conquered the black hole at the heart of the galaxy${d.tier > 1 ? ` on **Campaign Tier ${d.tier}**` : ''}. The Vesper hero ship is theirs.`, 'vesper');
    case 'tier': return base(`▲ CAMPAIGN TIER ${d.tier} · ${who}`, `**${who}** unlocked **Tier ${d.tier}**: tougher worlds and deeper loot.`, d.ship);
    case 'loot': return { ...base(`◆ ${RAR[d.rar].toUpperCase()} LOOT · ${who}`, `**${who}** pulled their first **${RAR[d.rar]}** part${d.rar >= 8 ? '. Almost nobody has seen one of these.' : '.'}\n-# Tier ${d.rar + 1} of 10`, d.ship), color: RCOL[d.rar] ?? 0xff4fd8 };
    case 'ship': {
      const ships: string[] = evs.flatMap(e => e.data.ships || []).filter((s: string) => SHIPS.indexOf(s) >= 10);
      if (!ships.length) return null;                                      // only capital ships make the news
      const top = ships.sort((a, b) => SHIPS.indexOf(b) - SHIPS.indexOf(a))[0];
      return base(`⛭ NEW CAPITAL SHIP · ${who}`, `**${who}** commissioned the **${SHIP_NAME(top)}**.\n-# Hangar: ${d.count} of 21 ships`, top);
    }
    case 'level': {
      const from = Math.min(...evs.map(e => e.data.from)), to = Math.max(...evs.map(e => e.data.to));
      const mark = [...LEVEL_MARKS].reverse().find(m => from < m && to >= m);
      return mark ? base(`★ PILOT LEVEL ${mark} · ${who}`, `**${who}** reached pilot level **${to}**.`, d.ship) : null;
    }
    case 'new_pilot': return null;                                         // counted in the digest instead of one post each
  }
  return null;
}

async function post(payload: Record<string, unknown>): Promise<boolean> {
  for (let attempt = 0; attempt < 3; attempt++) {
    const r = await fetch(WEBHOOK + (WEBHOOK.includes('?') ? '&' : '?') + 'wait=true', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username: 'Loot Fleet', avatar_url: `${SITE}/icon-192.png`, allowed_mentions: { parse: [] }, ...payload }) });
    if (r.ok) return true;
    if (r.status === 429) { const j = await r.json().catch(() => ({})); await new Promise(res => setTimeout(res, Math.min(5000, ((j as any).retry_after ?? 1) * 1000))); continue; }
    console.error('discord', r.status, await r.text().catch(() => ''));
    return false;
  }
  return false;
}

async function getState(k: string) { const { data } = await db.from('feed_v2_state').select('v').eq('k', k).maybeSingle(); return data?.v ?? null; }
async function setState(k: string, v: unknown) { await db.from('feed_v2_state').upsert({ k, v, updated_at: new Date().toISOString() }); }

function ladder(rows: any[], val: (r: any) => string) {
  return rows.length ? rows.map((r, i) => `\`${i + 1}\` **${esc(r.name)}** · ${val(r)}`).join('\n') : '_No pilots yet. Be the first._';
}

Deno.serve(async (req) => {
  if (!FEED_KEY || req.headers.get('x-feed-key') !== FEED_KEY) return new Response('forbidden', { status: 403 });
  if (!WEBHOOK) return json({ ok: false, ver: VER, error: 'DISCORD_WEBHOOK_URL not set' }, 500);
  const now = Date.now();
  const body = await req.json().catch(() => ({}));

  // ---- first run: announce, retire the backlog --------------------------------------
  if (!(await getState('boot'))) {
    await db.from('feed_v2_events').update({ posted_at: new Date().toISOString() }).is('posted_at', null);
    const ok = await post({ embeds: [{ color: 0x3df0ff, title: '⚡ LOOT FLEET 1.5 · LIVE FEED ONLINE', url: PLAY,
      description: 'This channel now reports the new Loot Fleet as it happens: turf-war captures, conquered worlds, the Singularity, rare loot, capital ships and pilot milestones, plus a galaxy sitrep every 6 hours and a daily report.\n\n**[Play free at lootfleet.com](' + PLAY + ')**', footer: { text: 'feed v' + VER } }] });
    if (ok) await setState('boot', { at: new Date().toISOString(), ver: VER });
    return json({ ok, ver: VER, boot: true });
  }

  // ---- drain the queue -----------------------------------------------------------------
  const { data: rows, error } = await db.from('feed_v2_events').select('id,kind,user_id,name,data,created_at').is('posted_at', null).order('id').limit(200);
  if (error) return json({ ok: false, ver: VER, error: error.message }, 500);
  const fresh: Ev[] = [], stale: number[] = [];
  for (const e of rows ?? []) (now - Date.parse(e.created_at) > NEWS_MAX ? stale : fresh).push(e as any);
  if (stale.length) await db.from('feed_v2_events').update({ posted_at: new Date().toISOString() }).in('id', stale);

  // group by pilot + kind (captures from another pilot are "steals")
  const groups = new Map<string, Ev[]>();
  for (const e of fresh) {
    const k = e.kind === 'capture' && e.data?.prev_id && e.data.prev_id !== e.user_id ? 'steal' : e.kind;
    const key = k + '|' + (e.user_id ?? e.id);
    (groups.get(key) ?? groups.set(key, []).get(key)!).push(e);
  }
  const embeds: Embed[] = [];
  for (const [key, evs] of groups) {
    const k = key.split('|')[0], last = evs[evs.length - 1];
    const e = embedFor(k, esc(last.name), last.data ?? {}, evs);
    if (e) embeds.push(e);
  }

  // throne: rank #1 by fleet power changes hands
  const { data: top } = await db.from('lb_v2').select('user_id,name,power,ship').order('power', { ascending: false }).limit(2);
  if (top && top[0]) {
    const was = await getState('throne');
    if (!was) await setState('throne', { uid: top[0].user_id });
    else if (was.uid !== top[0].user_id && top[0].power > 0) {
      embeds.push({ _p: PRIO.throne, color: COLOR.throne, title: `♛ NEW #1 · ${esc(top[0].name)}`, url: PLAY, description: `**${esc(top[0].name)}** is now the most powerful pilot in Loot Fleet at **${fmt(top[0].power)}** fleet power${top[1] ? `, ahead of **${esc(top[1].name)}**` : ''}.`, footer: { text: 'Loot Fleet · lootfleet.com' }, ...(SHIP_IMG(top[0].ship) ? { thumbnail: { url: SHIP_IMG(top[0].ship)! } } : {}) });
      await setState('throne', { uid: top[0].user_id });
    }
  }

  embeds.sort((a, b) => b._p - a._p);
  const shown = embeds.slice(0, MAX_EMBEDS).map(({ _p, ...e }) => e);
  const extra = embeds.length - shown.length;
  let ok = true;
  if (shown.length) ok = await post({ content: extra > 0 ? `-# …and ${extra} more moves across the galaxy` : undefined, embeds: shown });
  if (ok && fresh.length) await db.from('feed_v2_events').update({ posted_at: new Date().toISOString() }).in('id', fresh.map(e => e.id));

  // ---- galaxy sitrep every 6 hours --------------------------------------------------
  const sit = await getState('sitrep');
  if (ok && (body.force === 'sitrep' || !sit || now - Date.parse(sit.at) >= SITREP_MS)) {
    const { data: s } = await db.rpc('feed_v2_stats', { p_hours: 6 });
    if (s && (s.pilots > 0 || body.force)) {
      ok = await post({ embeds: [{ color: COLOR.sitrep, title: '🛰 GALAXY SITREP', url: PLAY, footer: { text: 'Next sitrep in 6 hours · lootfleet.com' }, timestamp: new Date().toISOString(),
        fields: [
          { name: 'Territory leaders', value: ladder(s.top_land, r => `${r.held} systems`), inline: true },
          { name: 'Fleet power', value: ladder(s.top_power, r => fmt(r.power)), inline: true },
          { name: 'Last 6 hours', value: `**${s.captures}** systems changed hands (${s.steals} taken from pilots)\n**${s.conquests}** worlds conquered\n**${s.held_total}** systems held by pilots\n**${s.shields_down_1h}** shields drop within the hour` },
        ] }] });
    }
    if (ok) await setState('sitrep', { at: new Date().toISOString() });
  }

  // ---- daily report once a day, after 00:05 US Central --------------------------------
  const ct = new Date(now - 6 * 3600 * 1000), day = ct.toISOString().slice(0, 10);
  const daily = await getState('daily');
  if (ok && (body.force === 'daily' || ((!daily || daily.day !== day) && (ct.getUTCHours() > 0 || ct.getUTCMinutes() >= 5)))) {
    const { data: s } = await db.rpc('feed_v2_stats', { p_hours: 24 });
    if (s && (s.pilots > 0 || body.force)) {
      ok = await post({ embeds: [{ color: COLOR.digest, title: `📜 DAILY REPORT · ${day}`, url: PLAY, footer: { text: 'Loot Fleet · lootfleet.com' }, timestamp: new Date().toISOString(),
        description: `**${s.new_accounts}** new pilot${s.new_accounts == 1 ? '' : 's'} joined · **${s.captures}** systems changed hands · **${s.conquests}** worlds conquered`,
        fields: [
          { name: '♛ Fleet power', value: ladder(s.top_power, r => `${fmt(r.power)} · ${SHIP_NAME(r.ship)}`), inline: true },
          { name: '⬡ Territory', value: ladder(s.top_land, r => `${r.held} systems`), inline: true },
          { name: '★ Top pilots', value: ladder(s.top_lvl, r => `level ${r.lvl}`) },
        ] }] });
    }
    if (ok) await setState('daily', { day });
  }

  // housekeeping: keep 30 days of events for the stats
  if (Math.random() < 0.02) await db.from('feed_v2_events').delete().lt('created_at', new Date(now - 30 * 864e5).toISOString());
  return json({ ok, ver: VER, events: fresh.length, posted: shown.length, retired: stale.length });
});

function json(o: unknown, status = 200) { return new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json' } }); }
