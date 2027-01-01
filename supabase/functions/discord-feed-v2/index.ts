// discord-feed-v2 · Loot Fleet live feed -> Discord (see supabase/discord-feed-v2.sql)
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.45.4';

const VER = '2.2.0';
const GIPHY = Deno.env.get(['GIPHY', 'API', 'KEY'].join('_')) ?? '';
const MAX_BATTLES = 3;
const NANO = false; // Nanocores are switched off in the game for now: their feed events are retired without a post
const WEBHOOK = Deno.env.get('DISCORD_WEBHOOK_URL') ?? '';
const FEED_KEY = Deno.env.get(['FEED', 'KEY'].join('_')) ?? '';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get(['SUPABASE', 'SERVICE', 'ROLE', 'KEY'].join('_'))!, { auth: { persistSession: false } });

const SITE = 'https://lootfleet.com';
const PLAY = `${SITE}/game`;
const NEWS_MAX = 2 * 60 * 60 * 1000;      // never announce anything older than 2 hours
const SITREP_MS = 6 * 60 * 60 * 1000;
const MAX_EMBEDS = 10;
const LEVEL_MARKS = [10, 20, 30, 40, 50, 75, 100, 150, 200, 300, 500];

const RAR = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary', 'Mythic', 'Relic', 'Exotic', 'Ascendant', 'Cosmic'];
const RCOL = [0x9aa4b2, 0x5dff8a, 0x3dafff, 0xb46bff, 0xffb13d, 0xff4fd8, 0xe8ff5a, 0x3dffe0, 0xfff1a8, 0xff3d6e];
const TITANS = ['aurelion', 'nyxara', 'omnarch'], TITAN_NM: Record<string, string> = { aurelion: 'Aurelion', nyxara: 'Nyxara', omnarch: 'Omnarch' };
const RANKS = ['Bronze', 'Silver', 'Gold', 'Platinum', 'Diamond', 'Void', 'Singularity', 'Nova', 'Eclipse', 'Quasar', 'Ascendant', 'Eternal'];
const RANKC = [0xd08a5a, 0xd4dceb, 0xffc94a, 0x5affd0, 0x7af7ff, 0xb46bff, 0xff9a3d, 0xfff06a, 0xff3d5e, 0x5affd0, 0xff5ad8, 0xffffff];
const ART = (f: string) => `${SITE}/img/dc/${f}`;
const SHIPS = ['razor', 'wisp', 'viper', 'mantis', 'talon', 'specter', 'shard', 'reaper', 'onyx', 'tempest', 'revenant', 'sabre', 'bastion', 'warlock', 'hive', 'slipstream', 'nemesis', 'eclipse', 'sovereign', 'leviathan', 'vesper'];
const SHIP_NAME = (k: string) => k ? k.charAt(0).toUpperCase() + k.slice(1) : 'Razor';
const SHIP_IMG = (k: unknown) => (typeof k === 'string' && /^[a-z]{2,16}$/.test(k) && SHIPS.includes(k)) ? `${SITE}/img/ship-${k}.webp` : undefined;
const WORLD: Record<string, string> = { verge: 'Neon Verge', ember: 'Ember Reach', glass: 'Glass Moon', rift: 'Violet Rift', static: 'Static Field', crimson: 'Crimson Nebula', spire: 'Void Spire', core: 'The Core', frost: 'Frost Shelf', coral: 'Coral Drift', rust: 'Rust Belt', forge: 'Sunken Forge', azure: 'Azure Tempest', obsidian: 'Obsidian Wastes', prism: 'Prism Nebula', eclipse: 'Eclipse Gate', maelstrom: 'Ion Maelstrom', singularity: 'The Singularity' };
const worldName = (id: string) => WORLD[id] ?? id.replace(/(^|[-_])(\w)/g, (_, a, b) => (a ? ' ' : '') + b.toUpperCase());

const COLOR: Record<string, number> = {
  capture: 0xff2e63, steal: 0xff2e63, conquer: 0x3df0ff, singularity: 0xb46bff, tier: 0xe8ff5a,
  level: 0x5d8bff, loot: 0xff4fd8, ship: 0x7dff6a, new_pilot: 0x8a93a8, throne: 0xffd23d, digest: 0x3df0ff, sitrep: 0xff7af5,
  arena_rank: 0x5affd0, nano: 0xff4fd8, god_roll: 0xfff06a, wealth: 0xffc94a, titan_order: 0xffd36a, titan_launch: 0xffd36a, breach_lead: 0xff3d5e, breach_results: 0xff9a3d,
  cap_found: 0xffb35c, cap_ready: 0x4f78ff, cap_assault: 0xff2a3a, cap_repelled: 0x4f78ff, cap_taken: 0xff1f3a, cap_timer: 0xff9a2a, cap_retaken: 0x4f78ff, cap_destroyed: 0x8a1020, cap_parts: 0x7f9dff, cap_launch: 0xe0dacd, cap_forge: 0xffb35c, cap_open: 0xff2a3a, zone_open: 0xffb347, zone_launch: 0xff6ae0, pilot: 0x3dffd8,
};
const PRIO: Record<string, number> = { zone_launch: 125, cap_launch: 120, cap_open: 113, cap_forge: 107, zone_open: 106, cap_taken: 118, cap_destroyed: 117, cap_retaken: 116, cap_timer: 114, cap_assault: 112, cap_repelled: 111, cap_ready: 110, cap_found: 109, cap_parts: 108, breach_results: 99, pilot: 82, titan_launch: 98, breach_lead: 97, titan_order: 92, wealth: 70, arena_rank: 72, nano: 65, god_roll: 62, singularity: 100, throne: 95, steal: 90, loot: 80, tier: 75, conquer: 60, capture: 50, ship: 45, level: 40, new_pilot: 10 };

const pickG = (a: string[]) => a[Math.floor(Math.random() * a.length)];
const esc = (s: unknown) => String(s ?? 'A pilot').replace(/[*_~`|>@#\\]/g, '').slice(0, 24) || 'A pilot';
const fmt = (n: number) => n >= 1e9 ? (n / 1e9).toFixed(1) + 'B' : n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e3 ? (n / 1e3).toFixed(1) + 'K' : String(Math.round(n));
// Capitol City: every event is its own post with the city's picture. @here only when a city falls, in its last six hours, and when an Imperion launches.
const CAP_PING = new Set(['cap_taken', 'cap_timer6', 'cap_timer1', 'cap_launch']);
const capPing = (e: Ev) => CAP_PING.has(e.kind === 'cap_timer' ? 'cap_timer' + e.data?.left : e.kind);
const tile = (id: string) => { const [q, r] = String(id).split(',').map(Number); const ring = Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r)); return `System ${id} · ${ring > 14 ? 'Deep Void, ' : ring > 12 ? 'Outer Reach, ' : ''}ring ${ring}`; };
const MAPURL = (t: unknown) => `${PLAY}?sys=${encodeURIComponent(String(t ?? ''))}`;
const CPT: Record<string, string> = { keel: 'Ancestral Keel', drive: 'Exodus Drive', core: 'Captive Star', plate: 'Ivory Bulwark', hangar: 'Vault Hangars', lens: 'Judgment Lens', bridge: 'Throne District', aegis: 'Aegis Emitters', crown: 'Crown of Six', seal: 'Sovereign Seal' };
const made = (m: any) => Object.entries(m ?? {}).map(([k, n]) => `${n}× ${CPT[k] ?? 'part'}`).join(', ');
const ZONE = [null, { n: 'Outer Reach', m: 4, c: 0xffb347, img: 'zone-outer.jpg' }, { n: 'Deep Void', m: 12, c: 0xff6ae0, img: 'zone-deep.jpg' }] as const;

const capAt = (d: any) => `**${esc(d.sys) || 'the outer rings'}** (${tile(d.tile)})`;
const ts = (x: unknown) => Math.floor((Date.parse(String(x)) || Date.now()) / 1000);
// the active pilot of every player: their face sits at the top of each post about them
let FACE: Record<string, string> = {};
const author = (uid: string | null, name: unknown) => { const [id, r] = String((uid && FACE[uid]) || '').split(':');
  return /^[a-z]{2,10}$/.test(id) && RAR[+r] ? { author: { name: `${esc(name)} · with ${RAR[+r]} ${id[0].toUpperCase()}${id.slice(1)}`, icon_url: `${SITE}/img/pilots/f/${id}.webp` } } : {}; };
type Ev = { id: number; kind: string; user_id: string | null; name: string | null; data: any; created_at: string };
type Embed = Record<string, unknown> & { _p: number };

function embedFor(k: string, who: string, d: any, evs: Ev[]): Embed | null {
  if (!NANO && (k === 'nano' || k === 'god_roll')) return null;
  const foot = { text: 'Loot Fleet · lootfleet.com' };
  const base = (title: string, desc: string, ship?: string, extra: Record<string, unknown> = {}) =>
    ({ _p: PRIO[k] ?? 0, color: COLOR[k] ?? 0x3df0ff, title, description: desc, url: PLAY, footer: foot, timestamp: evs[evs.length - 1].created_at, ...author(evs[0].user_id, evs[0].name), ...(SHIP_IMG(ship) ? { thumbnail: { url: SHIP_IMG(ship) } } : {}), ...extra });
  // everything a rival needs to know about a Capitol: parts, forge lines, what is at stake, who is next to it, and a link that opens the map on it
  const capFields = () => {
    const p = Math.max(0, Math.min(250, +d.parts || 0)), foe = (d.nb_foe ?? []) as string[], fil = p ? Math.max(1, Math.round(p / 12.5)) : 0;
    return [
      { name: `Imperion · ${p}/250 parts`, value: `\`${'█'.repeat(fil)}${'░'.repeat(20 - fil)}\` ${Math.floor(p / 2.5)}%`, inline: false },
      { name: 'In the forge', value: (d.lines ?? []).length ? (d.lines as any[]).map(l => `**${l.n}× ${CPT[l.comp] ?? 'part'}** · done <t:${ts(l.ready)}:R>`).join('\n') : 'Nothing right now', inline: true },
      { name: 'At stake', value: `**${fmt(+d.stake || 0)}** credits of parts\n+5M to the first pilot who breaks it`, inline: true },
      { name: 'Can it be attacked?', value: d.open ? '🔴 **Yes, right now.** No shield.' : d.shield ? `🛡 Shielded until <t:${ts(d.shield)}:t> (<t:${ts(d.shield)}:R>)` : 'Not yet', inline: false },
      { name: 'Way in', value: `${foe.length ? `**${foe.map(esc).join(', ')}** ${foe.length === 1 ? 'is' : 'are'} already next to it. ` : ''}${+d.nb_own >= 6 ? 'All 6 neighbors belong to the owner: break one first.' : `The owner holds ${+d.nb_own || 0} of the 6 systems around it: take one of the others and lay siege.`}`, inline: false },
      { name: 'Location', value: `[📍 **${esc(d.sys)}** · ring ${d.ring} · open it on the map](${MAPURL(d.tile)})`, inline: false },
    ]; };
  switch (k) {
    case 'cap_forge': return { ...base(d.open ? `🎯 GO ATTACK ${who.toUpperCase()}'S CAPITOL · A SUPER TITAN IS BEING BUILT` : `⚒ ${who} IS BUILDING A SUPER TITAN`, `**${who}** just started forging **${made(d.made)}** in ${capAt(d)}.${d.open ? `\n**The city has no shield. Stop it before the Imperion flies.**` : ''}`), url: MAPURL(d.tile), fields: capFields(), thumbnail: { url: `${SITE}/img/cap/${CPT[Object.keys(d.made ?? {})[0]] ? Object.keys(d.made)[0] : 'keel'}.webp` } };
    case 'cap_open': return { ...base(`🎯 SHIELD DOWN · ${who.toUpperCase()}'S CAPITOL CAN BE ATTACKED`, `The shield over **${who}**'s city in ${capAt(d)} just dropped.`), url: MAPURL(d.tile), fields: capFields(), thumbnail: { url: ART('cap-siege.jpg') } };
    case 'zone_open': { const z = ZONE[+d.zone === 2 ? 2 : 1]!;
      return { ...base(`${+d.zone === 2 ? '🟣' : '🟠'} ${who.toUpperCase()} CAN ENTER THE ${z.n.toUpperCase()}`, `**${who}** ${+d.zone === 2 ? `holds **${d.inner}** inner and **${d.outer}** Outer Reach systems` : `holds **${d.inner}** systems in the inner rings`}, so ${+d.zone === 2 ? 'ring 15 is' : 'rings 13 and 14 are'} open to them.\nEvery system there pays **×${z.m}**: up to **${(+d.max || 0).toLocaleString('en-US')} credits an hour** from one.`), color: z.c, image: { url: ART(z.img) } }; }
    case 'zone_launch': return { ...base('🌌 TWO NEW ZONES ARE OPEN: THE OUTER REACH AND THE DEEP VOID', `The galaxy just grew by **252 systems**, and they are the richest on the map.\n\n🟠 **Outer Reach** · rings 13 and 14 · **×4 credits** · up to **17,664 an hour** from one system\nHold 20 systems in the inner rings to get in.\n\n🟣 **Deep Void** · ring 15 · **×12 credits** · up to **58,212 an hour** from one system\nHold 20 inner systems and 10 in the Outer Reach.\n\nYou can only attack a system there that touches one of yours. **[Open the galaxy](${PLAY}?tab=gal)**`), image: { url: ART('zone-deep.jpg') } };
    case 'steal': {
      const n = evs.length, from = [...new Set(evs.map(e => esc(e.data.prev_name)))];
      return base(`⚔ TURF WAR · ${who} takes ${n > 1 ? n + ' systems' : 'a system'}`,
        `**${who}** beat ${from.slice(0, 3).map(f => `**${f}**`).join(', ')}${from.length > 3 ? ' and others' : ''}'s flagship and seized ${n > 1 ? n + ' systems' : tile(evs[0].data.tile)}.\n-# Holding ${d.held} system${d.held == 1 ? '' : 's'} · 6h shield up · fleet power ${fmt(+d.power || 0)}`, d.ship);
    }
    case 'capture': {
      const n = evs.length;
      // rich-zone claims are news: every one in the Deep Void, and the first few and then each tenth in the Outer Reach
      const zs = evs.filter(e => +e.data?.zone > 0 && (+e.data.zone === 2 || [1, 2, 3, 5].includes(+e.data.zout) || +e.data.zout % 10 === 0));
      if (zs.length) { const x = zs[zs.length - 1].data, z = ZONE[+x.zone === 2 ? 2 : 1]!;
        return { ...base(`💎 ${who} takes ${zs.length > 1 ? `${zs.length} systems` : esc(x.sysn)} in the ${z.n}`, `**${esc(x.sysn)}** · ring ${x.ring} pays **${(+x.rate).toLocaleString('en-US')} credits an hour** now and **${(+x.max).toLocaleString('en-US')}** with a full citadel.\n**${who}** holds **${x.zout}** Outer Reach and **${x.zdeep}** Deep Void systems.\n\nThe shield drops <t:${Math.floor(Date.parse(evs[evs.length - 1].created_at) / 1000) + 21600}:R>. [📍 Show it on the map](${MAPURL(x.tile)})`, d.ship), url: MAPURL(x.tile), color: z.c, image: { url: ART(z.img) } }; }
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
    case 'loot': { const r = Math.max(0, Math.min(9, +d.rar || 0)), odds = ['', '', '', '', '1 in 60', '1 in 420', '1 in 3,500', '1 in 26,000', '1 in 175,000', '1 in 1,000,000'][r];
      return { ...base(`◆ ${RAR[r].toUpperCase()} DROP · ${who}`, `**${who}** just pulled their first **${RAR[r]}** part.${r >= 8 ? ' Almost nobody in the galaxy has seen one.' : r >= 6 ? ' The whole server should be jealous.' : ''}\n-# Loot tier ${r + 1} of 10${odds ? ` · best-case odds ${odds}` : ''}`, undefined), color: RCOL[r] ?? 0xff4fd8, thumbnail: { url: ART(`loot-${r}.png`) }, ...(r >= 6 ? { image: { url: ART(`loot-${r}.png`) }, thumbnail: undefined } : {}) }; }
    case 'arena_rank': { const r = Math.max(0, Math.min(11, +d.rank || 0));
      return { ...base(`⬆ ARENA PROMOTION · ${who} reaches ${RANKS[r].toUpperCase()}`, `**${who}** climbed to **${RANKS[r]}** with an arena rating of **${d.rating}**.${r >= 3 ? ' From Platinum up the rival pilots get much sharper, and they level and draft upgrades mid-match.' : ''}\n-# Rank ${r + 1} of 12${r < 11 ? ` · next: ${RANKS[r + 1]}` : ' · the top of the ladder'}`), color: RANKC[r], thumbnail: { url: ART(`rank-${r}.png`) } }; }
    case 'nano': { const r = Math.max(0, Math.min(6, +d.rar || 0)), nm = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary', 'Mythic', 'Relic'][r];
      return { ...base(`⬢ ${nm.toUpperCase()} NANOCORE · ${who}`, `**${who}** cracked a Nano crate and found a **${nm} Nanocore**: +${[2, 4, 6, 9, 12, 16, 22][r]}% damage, hull and speed plus ${[0, 2, 3, 4, 5, 6, 7][r]} buff slots to roll.${r === 6 ? '\n**A Relic core.** The odds were 0.06%.' : ''}`), color: RCOL[r], thumbnail: { url: ART(`nano-${r}.png`) } }; }
    case 'pilot': { const r = Math.max(6, Math.min(9, +d.r || 6)), id = String(d.id ?? '').replace(/[^a-z]/g, ''), nm = id.charAt(0).toUpperCase() + id.slice(1);
      const odds = ['3 in 10,000', '1 in 250,000', '1 in 5 million', '1 in 100 million'][r - 6];
      return { ...base(`◆ ${RAR[r].toUpperCase()} PILOT · ${who}`, d.how === 'trade' ? `**${who}** traded their way up to **${RAR[r]} ${nm}**.` : `**${who}** opened a Pilot Box and **${RAR[r]} ${nm}** stepped out.\n-# A ${odds} box`), color: [0x3dffd8, 0xff7af5, 0xfff06a, 0xffffff][r - 6], thumbnail: { url: `${SITE}/img/pilots/${id}.webp` } }; }
    case 'god_roll': return { ...base(`✦ GOD ROLL · ${who}`, `**${who}** rolled a Nanocore buff line in the **top 5%** of its range.\n-# ${d.n} god roll${d.n == 1 ? '' : 's'} so far`), color: 0xfff06a, thumbnail: { url: ART('nano-6.png') } };
    case 'wealth': { const mk = +d.mark || 0;
      return { ...base(`💰 ${fmt(mk)} CREDITS · ${who}`, `**${who}** just crossed **${fmt(mk)}** credits in the bank.${mk >= 1e9 ? ' A billionaire commander.' : ''}`), color: 0xffc94a, thumbnail: { url: ART('wealth.png') } }; }
    case 'titan_order': { const k = TITANS.includes(d.ship) ? d.ship : 'aurelion', wk = { aurelion: 1, nyxara: 3, omnarch: 6 }[k as 'aurelion'], cost = { aurelion: '100M', nyxara: '175M', omnarch: '275M' }[k as 'aurelion'];
      return { ...base(`★ A TITAN IS BEING BUILT · ${TITAN_NM[k].toUpperCase()}`, `**${who}** paid **${cost} credits** and laid down the keel of the **${TITAN_NM[k]}**. It leaves the dry dock <t:${Math.floor(Date.parse(d.ready) / 1000)}:R>.\n-# Titan class · Pro only · ${wk} week${wk > 1 ? 's' : ''} to build`), color: 0xffd36a, image: { url: ART(`titan-${k}.jpg`) } }; }
    case 'titan_launch': { const k = (d.ships || []).find((x: string) => TITANS.includes(x)) || 'aurelion';
      return { ...base(`★★ TITAN LAUNCHED · ${TITAN_NM[k].toUpperCase()}`, `The **${TITAN_NM[k]}** has left the dry dock under **${who}**. A colossal ship with its own aura and titan skill is now flying in the galaxy.`), color: 0xffd36a, image: { url: ART(`titan-${k}.jpg`) } }; }
    case 'breach_lead': return { ...base(`🔥 NEW TITAN BREACH LEADER · ${who}`, `**${who}** hit Vorath for **${fmt(+d.score || 0)}** damage${+d.prev > 0 ? `, beating the old best of ${fmt(+d.prev)}` : ' and set the first score of the day'}. One run per day: can anyone top it before midnight Central?`, d.ship), color: 0xff3d5e, image: { url: ART('breach.jpg') } };
    case 'breach_results': { const t = (d.top || []) as any[], md = ['🥇', '🥈', '🥉', '4.', '5.'];
      return { _p: PRIO.breach_results, color: 0xff9a3d, title: `🏆 TITAN BREACH RESULTS · ${d.day}`, url: PLAY, footer: foot, timestamp: new Date().toISOString(), image: { url: ART('breach.jpg') },
        description: (t.map((r, i) => `${md[i]} **${esc(r.name)}** · ${fmt(+r.score)} damage · ${SHIP_NAME(r.ship)}`).join('\n') || '_No one reached the titan._') + `\n\n-# ${d.n} pilot${d.n == 1 ? '' : 's'} fought · ranked caches sent by Fleet Mail · a new breach is open now` }; }
    case 'cap_found': return { ...base(`🏗 A CAPITOL CITY RISES · ${who}`, `**${who}** paid **25M credits** and broke ground on a Capitol City in ${capAt(d)}. It is finished <t:${ts(d.ready)}:R> and cannot be attacked until then.\n-# A Capitol pays 100× the income and opens the Titan Forge.`), image: { url: ART('cap-build.jpg') } };
    case 'cap_ready': return { ...base(`🏛 A CAPITOL CITY STANDS · ${who}`, `The dome is up over ${capAt(d)}. **${who}**'s Capitol now earns **100×** and its Titan Forge is lit.\n**Any pilot who holds a neighboring system can lay siege to it.**`), image: { url: ART('cap-city.jpg') } };
    case 'cap_ring': return base(`⚠ THE RING IS BROKEN · ${esc(d.owner)}'s Capitol`, `**${who}** took a system right next to **${esc(d.owner)}**'s Capitol in ${esc(d.sys)}. A siege can start from there.`);
    case 'cap_assault': return { ...base(d.retake ? `🚨 ${who} STORMS THEIR OWN CAPITOL` : `🚨 CAPITOL UNDER SIEGE · ${esc(d.owner)}`, d.retake ? `**${who}** is fighting to win the city in ${capAt(d)} back from **${esc(d.holder)}**. Live now.` : `**${who}** is storming **${esc(d.owner)}**'s Capitol City in ${capAt(d)}. Six bastions, the dome, then the owner's flagship. Live now.`), image: { url: ART('cap-siege.jpg') } };
    case 'cap_repelled': { const st = ['', 'the bastions', 'the dome', 'the last stand'][Math.max(1, Math.min(3, +d.stage || 1))];
      return base(d.retake ? `🛡 ${esc(d.holder)} KEEPS THE CITY` : `🛡 THE CAPITOL HOLDS · ${esc(d.owner)}`, `**${who}** broke against ${st} at ${capAt(d)}. ${d.retake ? 'The clock is still running.' : 'They can try again in 4 hours.'}`); }
    case 'cap_taken': return { ...base(`🔥 A CAPITOL HAS FALLEN · ${esc(d.owner)}`, `**${who}** captured **${esc(d.owner)}**'s Capitol City in ${capAt(d)}.\n\n**${esc(d.owner)} must win it back <t:${ts(d.deadline)}:R>** (<t:${ts(d.deadline)}:f>) or the city and every super titan component in it are gone for good.\n-# City Breaker: ${who}`), image: { url: ART('cap-held.jpg') } };
    case 'cap_timer': return { ...base(`⏳ ${d.left} HOUR${d.left == 1 ? '' : 'S'} TO SAVE ${who.toUpperCase()}'S CAPITOL`, `**${esc(d.holder)}** still holds the city in ${capAt(d)}. It burns <t:${ts(d.deadline)}:R> unless **${who}** takes it back.`), image: { url: ART('cap-held.jpg') } };
    case 'cap_retaken': return { ...base(`⚔ THE CAPITOL IS FREE · ${who}`, `**${who}** broke **${esc(d.holder)}**'s occupation and won the city in ${capAt(d)} back. The dome is shielded for 24 hours.`), image: { url: ART('cap-city.jpg') } };
    case 'cap_destroyed': return { ...base(`💥 A CAPITOL IS DESTROYED · ${who}`, `Forty-eight hours, and no rescue. **${esc(d.holder)}** burned **${who}**'s Capitol City to the ground${+d.lost > 0 ? `, and **${+d.lost} super titan components** with it` : ''}. The system in ${capAt(d)} is theirs. **${who}** starts over.`), image: { url: ART('cap-held.jpg') } };
    case 'cap_parts': return { ...base(`⚒ SUPER TITAN ${d.parts}/250 · ${who}`, `**${who}** finished **${made(d.made) || 'more parts'}** for an **Imperion** in ${capAt(d)}.${d.open ? '\n**The city can be attacked right now.**' : ''}${+d.parts >= 175 ? ' If anyone wants to stop it, now is the time.' : ''}`), url: MAPURL(d.tile), ...(d.ring ? { fields: capFields() } : {}), thumbnail: { url: ART('imperion.jpg') } };
    case 'cap_launch': return { ...base(`👑 THE IMPERION HAS LAUNCHED · ${who.toUpperCase()}`, `Two hundred and fifty components. **Ten billion credits.** **${who}** commands ${+d.nth === 1 ? '**the first super titan in Loot Fleet history**' : `super titan number **${+d.nth || '?'}**`}: the **Imperion**, twice a Basilisk in size and in power.`), image: { url: ART('imperion.jpg') } };
    case 'ship': {
      const ships: string[] = evs.flatMap(e => e.data.ships || []).filter((s: string) => SHIPS.indexOf(s) >= 10);
      if (ships.some(s => TITANS.includes(s))) return null;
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

// ---------------------------------------------------------------- battle reports
// A pilot-vs-pilot capture gets its own post: a rendered map of where it happened, both pilots, the fight stats and a reaction GIF.
const SQ3 = Math.sqrt(3);
// tiny PNG encoder (RGB, zlib via CompressionStream): no native image library needed in the edge runtime
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
const crc32 = (b: Uint8Array) => { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
async function zlib(b: Uint8Array) { const cs = new CompressionStream('deflate'); const w = cs.writable.getWriter(); w.write(b); w.close(); return new Uint8Array(await new Response(cs.readable).arrayBuffer()); }
async function encodePNG(px: Uint8ClampedArray, W: number, H: number) {
  const raw = new Uint8Array(H * (W * 3 + 1));
  for (let y = 0; y < H; y++) { const o = y * (W * 3 + 1); raw[o] = 0; for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, j = o + 1 + x * 3; raw[j] = px[i]; raw[j + 1] = px[i + 1]; raw[j + 2] = px[i + 2]; } }
  const chunk = (type: string, data: Uint8Array) => { const out = new Uint8Array(12 + data.length), dv = new DataView(out.buffer); dv.setUint32(0, data.length); for (let i = 0; i < 4; i++) out[4 + i] = type.charCodeAt(i); out.set(data, 8); dv.setUint32(8 + data.length, crc32(out.subarray(4, 8 + data.length))); return out; };
  const ih = new Uint8Array(13), dv = new DataView(ih.buffer); dv.setUint32(0, W); dv.setUint32(4, H); ih[8] = 8; ih[9] = 2; ih[10] = 0; ih[11] = 0; ih[12] = 0;
  const parts = [new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', await zlib(raw)), chunk('IEND', new Uint8Array(0))];
  const out = new Uint8Array(parts.reduce((a, p) => a + p.length, 0)); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } return out;
}
const hexOf = (id: string) => { const [q, r] = String(id).split(',').map(Number); return { q, r, ring: Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r)) }; };
const hexCol = (h: string) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
function rng(seed: number) { let x = seed >>> 0 || 1; return () => ((x = (x * 1664525 + 1013904223) >>> 0) / 4294967296); }

async function battleMap(tileId: string, atk: string | null, def: string | null, rows: { tile_id: string; owner_id: string }[]): Promise<Uint8Array> {
  const W = 1040, H = 520, px = new Uint8ClampedArray(W * H * 4);
  const put = (x: number, y: number, c: number[], a: number) => { x |= 0; y |= 0; if (x < 0 || y < 0 || x >= W || y >= H || a <= 0) return; const i = (y * W + x) * 4, k = Math.min(1, a); px[i] = px[i] + (c[0] - px[i]) * k; px[i + 1] = px[i + 1] + (c[1] - px[i + 1]) * k; px[i + 2] = px[i + 2] + (c[2] - px[i + 2]) * k; px[i + 3] = 255; };
  const add = (x: number, y: number, c: number[], a: number) => { x |= 0; y |= 0; if (x < 0 || y < 0 || x >= W || y >= H || a <= 0) return; const i = (y * W + x) * 4; px[i] = Math.min(255, px[i] + c[0] * a); px[i + 1] = Math.min(255, px[i + 1] + c[1] * a); px[i + 2] = Math.min(255, px[i + 2] + c[2] * a); };
  // background: deep space gradient + stars
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, g = 1 - Math.hypot(x / W - .5, y / H - .5); px[i] = 5 + 8 * g; px[i + 1] = 3 + 4 * g; px[i + 2] = 14 + 22 * g; px[i + 3] = 255; }
  const rnd = rng(tileId.split('').reduce((a, c) => a * 31 + c.charCodeAt(0), 7));
  for (let i = 0; i < 520; i++) { const x = rnd() * W, y = rnd() * H, b = rnd(); add(x, y, [255, 255, 255], .25 + b * .6); if (b > .93) { add(x + 1, y, [180, 220, 255], .3); add(x - 1, y, [180, 220, 255], .3); add(x, y + 1, [180, 220, 255], .3); add(x, y - 1, [180, 220, 255], .3); } }
  const own = new Map(rows.map(r => [r.tile_id, r.owner_id]));
  const T = hexOf(tileId);
  const colorFor = (id: string) => { const o = own.get(id); if (id === tileId) return hexCol('#ffd23d'); if (!o) { const n = hexOf(id).ring; return hexCol(n > 14 ? '#a02a96' : n > 12 ? '#b8701c' : '#2a2448'); } if (o === atk) return hexCol('#3df0ff'); if (o === def) return hexCol('#ff2e63'); return hexCol('#b46bff'); };
  const inHex = (dx: number, dy: number, R: number) => { dx = Math.abs(dx); dy = Math.abs(dy); return dx <= R * SQ3 / 2 && dy <= R - dx / SQ3; };
  const hex = (cx: number, cy: number, R: number, c: number[], fillA: number, edge: number[], edgeA: number, ew: number, x0: number, x1: number) => {
    const bx = Math.ceil(R * SQ3 / 2) + 1, by = Math.ceil(R) + 1;
    for (let y = cy - by; y <= cy + by; y++) for (let x = Math.max(x0, cx - bx); x <= Math.min(x1, cx + bx); x++) { const dx = x - cx, dy = y - cy; if (!inHex(dx, dy, R)) continue; if (!inHex(dx, dy, R - ew)) put(x, y, edge, edgeA); else put(x, y, c, fillA); }
  };
  const glow = (cx: number, cy: number, rad: number, c: number[], a: number) => { for (let y = cy - rad; y <= cy + rad; y++) for (let x = cx - rad; x <= cx + rad; x++) { const d = Math.hypot(x - cx, y - cy) / rad; if (d < 1) add(x, y, c, a * (1 - d) * (1 - d)); } };
  const line = (x0: number, y0: number, x1: number, y1: number, w: number, c: number[], a: number) => { const L = Math.hypot(x1 - x0, y1 - y0) || 1; for (let t = 0; t <= L; t += .5) { const x = x0 + (x1 - x0) * t / L, y = y0 + (y1 - y0) * t / L; for (let oy = -w; oy <= w; oy++) for (let ox = -w; ox <= w; ox++) if (ox * ox + oy * oy <= w * w) put(x + ox, y + oy, c, a); } };
  const all: { id: string; q: number; r: number }[] = [];
  for (let q = -15; q <= 15; q++) for (let r = -15; r <= 15; r++) if (Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r)) <= 15) all.push({ id: `${q},${r}`, q, r });
  // left: the whole galaxy, the battle marked
  { const HS = 9.1, ox = 260, oy = 260;
    for (const t of all) { const x = ox + HS * SQ3 * (t.q + t.r / 2), y = oy + HS * 1.5 * t.r, c = colorFor(t.id), owned = own.has(t.id) || t.id === tileId; hex(Math.round(x), Math.round(y), HS - .8, c, owned ? .85 : .35, c, owned ? 1 : .55, 1.2, 0, 519); }
    const x = ox + HS * SQ3 * (T.q + T.r / 2), y = oy + HS * 1.5 * T.r;
    glow(Math.round(x), Math.round(y), 70, [255, 210, 61], .55);
    for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) line(x + a * 20, y + b * 20, x + a * 44, y + b * 44, 1, [255, 230, 140], .9);
  }
  // divider
  for (let y = 24; y < H - 24; y++) put(520, y, [61, 240, 255], .25);
  // right: zoomed neighbourhood, contested system centre stage
  { const HS = 40, ox = 780, oy = 260;
    for (const t of all) { const dq = t.q - T.q, dr = t.r - T.r; if (Math.max(Math.abs(dq), Math.abs(dr), Math.abs(dq + dr)) > 3) continue;
      const x = Math.round(ox + HS * SQ3 * (dq + dr / 2)), y = Math.round(oy + HS * 1.5 * dr), c = colorFor(t.id), owned = own.has(t.id);
      if (t.id === tileId) continue;
      hex(x, y, HS - 2, c, owned ? .55 : .22, c, owned ? 1 : .6, 2.5, 521, W - 1);
      if (owned) glow(x, y, 26, c, .25); }
    glow(ox, oy, 120, [255, 46, 99], .35); glow(ox, oy, 90, [255, 210, 61], .55);
    hex(ox, oy, HS + 4, hexCol('#3df0ff'), .55, hexCol('#ffffff'), 1, 4, 521, W - 1);
    // crossed swords
    const sw = (s: number) => { line(ox - 22 * s, oy - 22, ox + 22 * s, oy + 22, 2.4, [255, 255, 255], 1); line(ox + 14 * s, oy + 6, ox + 6 * s, oy + 14, 2.4, [255, 210, 61], 1); };
    sw(1); sw(-1);
  }
  return await encodePNG(px, W, H);
}

async function gif(q: string): Promise<string | null> {
  if (!GIPHY) return null;
  try {
    const u = new URL('https://api.giphy.com/v1/gifs/search'); u.searchParams.set(['api', 'key'].join('_'), GIPHY); u.searchParams.set('q', q); u.searchParams.set('limit', '25'); u.searchParams.set('rating', 'pg'); u.searchParams.set('lang', 'en');
    const r = await fetch(u);
    if (!r.ok) return null;
    const j = await r.json(); const d = (j.data ?? []).filter((g: any) => g?.images?.downsized?.url);
    if (!d.length) return null;
    return d[Math.floor(Math.random() * d.length)].images.downsized.url;
  } catch { return null; }
}
const TAUNT = ['mic drop', 'get rekt', 'you shall not pass', 'this is fine fire', 'rage quit', 'it is mine', 'victory dance', 'surprised pikachu', 'outplayed', 'bye felicia', 'oh no no no', 'sweep the leg'];
const TAUNT_LINE = ['Somebody check on {d}.', '{d} logged in to find a new neighbour.', '{a} sends their regards.', 'GG, {d}. Mostly G for {a}.', '{d}\'s clone has been returned to sender.', 'Real estate in ring {r} just got spicy.', 'The galaxy remembers, {d}.'];

async function battlePost(e: Ev, rows: { tile_id: string; owner_id: string }[]): Promise<boolean> {
  const d = e.data ?? {}, b = d.build ?? {}, f = b.f ?? {}, a = esc(e.name), df = esc(d.prev_name), T = hexOf(d.tile);
  const dur = (s: number) => s >= 60 ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}` : `${s}s`;
  const held = (since: string) => { if (!since) return null; const h = (Date.now() - Date.parse(since)) / 36e5; return h < 1 ? `${Math.max(1, Math.round(h * 60))} min` : h < 48 ? `${Math.round(h)} h` : `${Math.round(h / 24)} days`; };
  const png = await battleMap(d.tile, e.user_id, d.prev_id, rows).catch(err => { console.error('map', err); return null; });
  const fn = `battle-${e.id}.png`, line = TAUNT_LINE[Math.floor(Math.random() * TAUNT_LINE.length)].replace('{a}', a).replace(/\{d\}/g, df).replace('{r}', String(T.ring));
  const weap = Object.entries(b.weap ?? {}).map(([k, v]) => `${k} ${v}`).slice(0, 5).join(' · ');
  const main: Record<string, unknown> = {
    color: 0xff2e63, title: `⚔ TURF WAR · ${a} takes system ${d.tile} from ${df}`, url: PLAY,
    description: `**${a}** warped into ring ${T.ring}, broke **${df}**'s guardian and shot down the clone of their **${SHIP_NAME(d.prev_ship)}**${d.prev_lvl ? ` (level ${d.prev_lvl})` : ''}. The system is theirs, shielded for 6 hours.\n\n*${line}*`,
    fields: [
      { name: '🟦 Attacker', value: `**${a}**\n${SHIP_NAME(d.ship)} · ⚡ ${fmt(+d.power || 0)}\n${b.lvl ? `Level ${b.lvl} in the fight` : ''}${weap ? `\n-# ${weap}` : ''}`, inline: true },
      { name: '🟥 Defender', value: `**${df}**\n${SHIP_NAME(d.prev_ship)} · ⚡ ${fmt(+d.prev_power || 0)}\n${d.prev_lvl ? `Clone level ${d.prev_lvl}` : 'Clone flew'}${held(d.prev_since) ? `\n-# Held it ${held(d.prev_since)}` : ''}`, inline: true },
      { name: '⬡ The system', value: `**${d.tile}** · ring ${T.ring}${f.w ? `\n+${fmt(f.w)} credits/hour` : ''}\n6h shield up`, inline: true },
      { name: 'Battle', value: [f.t ? `⏱ ${dur(f.t)}` : null, f.k ? `💥 ${f.k} ships down` : null, f.cl ? `👾 clone Lv ${f.cl} destroyed` : null].filter(Boolean).join(' · ') || 'Siege won', inline: false },
      ...(+d.zone > 0 ? [{ name: `💎 ${ZONE[+d.zone === 2 ? 2 : 1]!.n}`, value: `**${esc(d.sysn)}** pays up to **${(+d.max || 0).toLocaleString('en-US')} credits an hour** with a full citadel`, inline: false }] : []),
      { name: 'Score', value: `**${a}** now holds **${d.held}** system${d.held == 1 ? '' : 's'} · **${df}** has **${d.prev_held ?? '?'}** left`, inline: false },
    ],
    footer: { text: 'Loot Fleet galaxy · gold = contested · cyan = attacker · red = defender · purple = other pilots' },
    timestamp: e.created_at,
    ...(SHIP_IMG(d.ship) ? { thumbnail: { url: SHIP_IMG(d.ship) } } : {}),
    ...(png ? { image: { url: `attachment://${fn}` } } : {}),
  };
  const embeds: Record<string, unknown>[] = [main];
  const g = await gif(TAUNT[Math.floor(Math.random() * TAUNT.length)]);
  if (g) embeds.push({ color: 0xff2e63, image: { url: g }, footer: { text: 'Powered by GIPHY' } });
  const payload = { content: `## ⚔ ${a} vs ${df}`, embeds };
  if (!png) return post(payload);
  return postFiles(payload, [{ name: fn, data: png }]);
}

async function postFiles(payload: Record<string, unknown>, files: { name: string; data: Uint8Array }[]): Promise<boolean> {
  for (let attempt = 0; attempt < 3; attempt++) {
    const fd = new FormData();
    fd.append('payload_json', JSON.stringify({ username: 'Loot Fleet', avatar_url: `${SITE}/icon-192.png`, allowed_mentions: { parse: [] }, attachments: files.map((f, i) => ({ id: i, filename: f.name })), ...payload }));
    files.forEach((f, i) => fd.append(`files[${i}]`, new Blob([f.data], { type: 'image/png' }), f.name));
    const r = await fetch(WEBHOOK + (WEBHOOK.includes('?') ? '&' : '?') + 'wait=true', { method: 'POST', body: fd });
    if (r.ok) return true;
    if (r.status === 429) { const j = await r.json().catch(() => ({})); await new Promise(res => setTimeout(res, Math.min(5000, ((j as any).retry_after ?? 1) * 1000))); continue; }
    console.error('discord files', r.status, await r.text().catch(() => ''));
    return false;
  }
  return false;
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

const rankIdx = (r: number) => r >= 3300 ? 11 : r >= 2900 ? 10 : r >= 2550 ? 9 : r >= 2250 ? 8 : r >= 2000 ? 7 : r >= 1800 ? 6 : r >= 1600 ? 5 : r >= 1425 ? 4 : r >= 1275 ? 3 : r >= 1150 ? 2 : r >= 1050 ? 1 : 0;
async function arenaTop() { const { data } = await db.from('lb_v2').select('name,arena').gt('arena', 0).order('arena', { ascending: false }).limit(5); return data ?? []; }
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
  try { FACE = (await db.rpc('pl_faces_v2')).data ?? {}; } catch { FACE = {}; }
  const { data: rows, error } = await db.from('feed_v2_events').select('id,kind,user_id,name,data,created_at').is('posted_at', null).order('id').limit(200);
  if (error) return json({ ok: false, ver: VER, error: error.message }, 500);
  const fresh: Ev[] = [], stale: number[] = [];
  for (const e of rows ?? []) (now - Date.parse(e.created_at) > NEWS_MAX ? stale : fresh).push(e as any);
  if (stale.length) await db.from('feed_v2_events').update({ posted_at: new Date().toISOString() }).in('id', stale);

  // pilot-vs-pilot battles: one full report each (up to MAX_BATTLES a tick; any extra fold into the summary below)
  const battles = fresh.filter(e => e.kind === 'capture' && e.data?.prev_id && e.data.prev_id !== e.user_id).slice(0, MAX_BATTLES);
  const done = new Set<number>();
  if (battles.length) {
    const { data: terr } = await db.from('territory_v2').select('tile_id,owner_id');
    for (const e of battles) { if (await battlePost(e, terr ?? [])) { done.add(e.id); await db.from('feed_v2_events').update({ posted_at: new Date().toISOString() }).eq('id', e.id); } }
  }
  // Capitol City events are never folded together and each goes out as its own message, so the clock and the picture belong to one city
  let capTerr: any[] | null = null;
  for (const e of fresh.filter(e => e.kind.startsWith('cap_') || e.kind.startsWith('zone_')).slice(0, 6)) {
    const em = embedFor(e.kind, esc(e.name), e.data ?? {}, [e]);
    if (em) { const { _p, ...x } = em; const ping = capPing(e);
      // forge and shield news carries a live map with the city marked: gold = the city, red = its owner's systems, purple = other pilots
      if (['cap_forge', 'cap_open', 'cap_parts'].includes(e.kind) && /^-?\d+,-?\d+$/.test(String(e.data?.tile))) {
        capTerr ??= (await db.from('territory_v2').select('tile_id,owner_id')).data ?? [];
        const png = await battleMap(e.data.tile, null, e.user_id, capTerr).catch(err => { console.error('capmap', err); return null; });
        if (png && await postFiles({ embeds: [{ ...x, image: { url: 'attachment://capitol.png' }, footer: { text: 'gold = the Capitol · red = its owner · purple = other pilots' } }] }, [{ name: 'capitol.png', data: png }])) { done.add(e.id); await db.from('feed_v2_events').update({ posted_at: new Date().toISOString() }).eq('id', e.id); continue; }
      } if (!await post({ ...(ping ? { content: '@here', allowed_mentions: { parse: ['everyone'] } } : {}), embeds: [x] })) continue; }
    done.add(e.id); await db.from('feed_v2_events').update({ posted_at: new Date().toISOString() }).eq('id', e.id);
  }
  // group by pilot + kind (captures from another pilot are "steals")
  const groups = new Map<string, Ev[]>();
  for (const e of fresh) {
    if (done.has(e.id)) continue;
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
      { const g = await gif('new king crown'); if (g) embeds.push({ _p: PRIO.throne - 1, color: COLOR.throne, image: { url: g }, footer: { text: 'Powered by GIPHY' } }); }
      embeds.push({ _p: PRIO.throne, color: COLOR.throne, title: `♛ NEW #1 · ${esc(top[0].name)}`, url: PLAY, ...author(top[0].user_id, top[0].name), description: `**${esc(top[0].name)}** is now the most powerful pilot in Loot Fleet at **${fmt(top[0].power)}** fleet power${top[1] ? `, ahead of **${esc(top[1].name)}**` : ''}.`, footer: { text: 'Loot Fleet · lootfleet.com' }, ...(SHIP_IMG(top[0].ship) ? { thumbnail: { url: SHIP_IMG(top[0].ship)! } } : {}) });
      await setState('throne', { uid: top[0].user_id });
    }
  }

  if (embeds.some(e => e.title && /TITAN LAUNCHED|RELIC NANOCORE|COSMIC DROP|ASCENDANT DROP|ETERNAL/.test(String(e.title)))) { const g = await gif(pickG(['epic space battle', 'mind blown', 'legendary'])); if (g) embeds.push({ _p: 0, color: 0xffd36a, image: { url: g }, footer: { text: 'Powered by GIPHY' } }); }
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
          { name: '★ Top pilots', value: ladder(s.top_lvl, r => `level ${r.lvl}`), inline: true },
          { name: '⚔ Arena', value: ladder(await arenaTop(), r => `${RANKS[rankIdx(r.arena)]} · ${r.arena}`), inline: true },
          { name: '🔥 Titan Breach', value: 'One run a day. Survive 19 waves, then hit Vorath for 3 minutes. **Top 5 win ranked caches.** [Fly it now](' + PLAY + '?tab=event)' },
        ], thumbnail: { url: ART('rank-11.png') } }] });
    }
    if (ok) await setState('daily', { day });
  }

  // housekeeping: keep 30 days of events for the stats
  if (Math.random() < 0.02) await db.from('feed_v2_events').delete().lt('created_at', new Date(now - 30 * 864e5).toISOString());
  return json({ ok, ver: VER, events: fresh.length, posted: shown.length, battles: done.size, retired: stale.length });
});

function json(o: unknown, status = 200) { return new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json' } }); }

