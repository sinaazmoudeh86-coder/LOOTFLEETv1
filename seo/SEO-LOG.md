# Loot Fleet SEO log

Owner: Claude (lead SEO, daily routine). Newest entries at the bottom.

## Strategy (2026-12-21)
- Head terms ("unblocked games" ~5M US searches/month, "space games", "crazygames") are owned by game portals
  (CrazyGames, Poki, Coolmath). We win on long-tail, genre and comparison pages, plus distribution (portal
  listings, itch.io, app stores) that also earns backlinks.
- Every page: one primary keyword in title, H1, first paragraph, URL; honest copy that matches the game; FAQ schema;
  internal links via the "More ways to play" nav and the site-wide footer.
- Not targeting "unblocked" wording: we do not encourage getting around school/work filters.

## AI search checklist (added 2026-12-25, from Sina's 10-card AEO guide)
Run these as part of the daily routine; the Monday run does the weekly ones.
- Crawler access: robots.txt names OAI-SearchBot, ChatGPT-User, PerplexityBot, Claude-SearchBot and friends with
  `Allow: /` (built by site_build.py). Firewall: Vercel's Bot Protection / "AI bots" managed rule must stay OFF
  (check Vercel > Firewall when a run has Chrome). Test: a fetch of /robots.txt and a landing page must return 200.
- Raw HTML: every indexable page must carry its main text in the HTML the server sends. All marketing pages are
  static. /game is a JS app, so build_game.py injects a <noscript> description + VideoGame JSON-LD.
- Answer first: the first sentence of a page names the game and answers the page's question; facts go in tables
  (homepage "At a glance").
- Schema: WebSite, Organization (logo, sameAs Facebook + itch.io), VideoGame, FAQPage, BreadcrumbList, Article.
  Only mark up what is visible.
- Questions: seo/QUESTIONS.md is the player-question sheet. Weekly (Mondays): check citations, log them there,
  and give each "missing" question a page if the game honestly fits it.
- Off-site mentions (biggest gap): portals and lists that AI answers cite. itch.io is live; CrazyGames
  submissions reopen Jan 10. Earn listings honestly; no paid or planted mentions.
- Tracking: GA4 > Traffic acquisition, "AI Assistant" channel (needs Chrome). Bing Webmaster Tools (AI Performance
  report) needs Sina to add the site once (sign-in). IndexNow: .github/workflows/indexnow.yml pings changed sitemap
  URLs after each deploy; key file /864c3f99146c10af0e1f86b24f60bd3d.txt.

## Keyword map
| Page | Primary keyword | Secondary |
|---|---|---|
| / | free 3D space shooter game | play online, no download |
| /game | play loot fleet | space shooter online |
| /space-shooter-game | space shooter game | free, online, 3D |
| /spaceship-games | spaceship games | fly and upgrade ships |
| /space-survivors | space survivors | survivors-like |
| /idle-space-game | idle space game | offline income |
| /galaxy-conquest-game | galaxy conquest game | territory, turf war |
| /games-like-vampire-survivors | games like vampire survivors | survivors-like, browser |
| /bullet-heaven-games | bullet heaven games | bullet heaven online |
| /roguelite-games | space roguelite game (since 12-28) | roguelite games, browser roguelite |
| /shoot-em-up-games | shoot em up games | shmup online |
| /free-space-games | free space games | online, no download |
| /browser-games-no-download | browser games no download | free browser game |
| /chromebook-games | chromebook games | runs in Chrome |
| /spaceship-upgrade-game | spaceship upgrade game | ship upgrades, loot |
| /auto-shooter-game | auto shooter game | auto-firing weapons |
| /mobile-space-shooter | mobile space shooter | play on phone, touch controls |
| /top-down-space-shooter | top down space shooter | top-down shooter 3D, browser |
| /space-rpg-game | space RPG game (since 12-31) | free space RPG, space action RPG browser |
| /3d-browser-game | 3D browser game (since 2027-01-01) | WebGL game, three.js game, 3D game no download |
| /pc-games (hub) + 19 more in tools/pc_lands.py | pc games, free pc games, online games, free online games, free games, free to play games, shooting / action / arcade / multiplayer / single player / low end pc / laptop / bored / indie / sci-fi / html5 / cross platform / casual / pvp games (since 2027-01-01) | one page per term, each with its own angle |

## Baseline (2026-12-21)
- GA4 (property 571157020), last 28 days: 18 sessions, 100% Direct, 0 Organic.
- Search Console: property verified 2026-12-20, sitemap read OK; performance data still processing.

## Log
- 2026-12-21: Added 7 landing pages (Vampire Survivors-like, bullet heaven, roguelite, shoot em up, free space games,
  no-download browser game, Chromebook). Site-wide footer links. Sitemap 11 → 18 URLs, resubmitted. Build tools moved
  into the repo (tools/, src/) so the daily routine can ship changes.
- 2026-12-21 (daily routine run, 13:10):
  - Data: NOT AVAILABLE. The run had no Chrome, so no Search Console or GA4. Organic clicks/impressions/top queries
    unknown; the baseline above is still the latest real data. First Monday 7-day trend is still owed.
  - Shipped: every internal link now uses the clean canonical URL (`/guides`, not `guides.html`). `cleanUrls` in
    vercel.json redirects `.html` URLs, so all nav, footer, "More ways to play" and Play links went through a redirect
    and disagreed with our canonicals and sitemap. Fixed once in `clean_links()` in tools/site_build.py; keep writing
    `x.html` in the source, the build converts it. No copy, title or URL changes, so no sitemap resubmission needed.
  - Not verified: live 200s (lootfleet.com is blocked by the cloud run's network settings).
  - Note: GA4 `cta_click` `link_url` values change from `game.html` to `/game` from today.
  - Watch: Pages report, "Page with redirect" should shrink and the 12 landing pages should move to indexed.
  - Next: (1) /guides title is only "Player guide · Loot Fleet"; it is the longest page (~2,500 words), retitle it and
    add breadcrumb schema; (2) sitemap lastmod is stamped with today's date on every build, make it change only when a
    page changes; (3) hero video weight on the homepage (media/gameplay-720.mp4 is 3.6 MB), check mobile speed.
- 2026-12-21 (evening): Homepage pass. H1 now leads with the primary keyword ("Free 3D space shooter game") above the
  tagline. Hero video no longer autoplays on page load: it starts after `load`, and never on Save-Data / 2G (LCP is the
  poster image). iOS app is live, so App Store links in the hero micro-copy and a new FAQ (tracked as cta_click
  where=appstore / appstore-faq). Three new FAQs (iPhone/Android app, Chromebook, "what kind of game") in HTML and
  FAQPage schema. VideoGame schema gets sameAs → App Store; added VideoObject for the hero video. Meta description
  mentions iPhone (159 chars).
- 2026-12-21 (evening) GA4: last 28 days still 18 sessions, 100% Direct, 0 key events. Marked key events:
  cta_click (site → game), tutorial_complete (activation), signup_from_prompt (account), pro_checkout (revenue intent).
  From now on judge pages by key-event rate per landing page, not sessions alone.

## 2026-12-21 — Distribution
- itch.io page live: https://lootfleet.itch.io/loot-fleet (HTML5 portal build 1.6.7, free, AI disclosure filled). Added to VideoGame schema sameAs.
- CrazyGames developer account made; submissions reopen Jan 10.
- Daily outreach task created (log: seo/OUTREACH-LOG.md).

## 2026-12-22 (daily routine run, 13:11)
- Data: NOT AVAILABLE. No Chrome in this cloud run, so no Search Console or GA4. Latest real data is still the
  2026-12-21 baseline (GA4 28d: 18 sessions, 100% Direct, 0 Organic; GSC performance still processing).
  The Monday 7-day trend is still owed.
- Shipped:
  - /guides retitled "How to Play Loot Fleet: Ships, Weapons and Arena Guide" (was "Player guide · Loot Fleet");
    targets "how to play loot fleet" and "loot fleet ships/weapons/arena" brand queries. Added Article +
    BreadcrumbList JSON-LD (validated as JSON). URL, H1, description and copy unchanged.
  - Sitemap lastmod is now honest: it changes only when a page's HTML hash changes (tools/lastmod.json, seeded from
    each file's last git commit date). Before, every build stamped every URL with the build date, which teaches Google
    to ignore our lastmod.
- Watch: /guides CTR and queries once GSC has data; rich-result report for Breadcrumbs.
- Next: (1) hero video weight on mobile (media/gameplay-720.mp4 3.6 MB); (2) add visible breadcrumbs + BreadcrumbList
  to /support; (3) first real GSC pull as soon as a run has Chrome — then pick pages by impressions/CTR, not guesswork.

## 2026-12-23 (follow-up to the 12-22 run, Sina asked for more)
- Data: still NOT AVAILABLE (no Chrome in this cloud session).
- Shipped:
  - Hero video re-encoded (two-pass H.264, faststart, no audio track): mobile media/gameplay-720.mp4 3.58 → 2.23 MB
    (-38%), desktop media/gameplay.mp4 7.02 → 4.46 MB (-36%). SSIM vs old file ≈0.94; checked frames side by side, no
    visible difference behind the hero shade. Cache-bust ?v=3 → ?v=4. Poster (the LCP image) unchanged.
  - /support retitled "Loot Fleet Support: Saves, Sign-in, Pro and Billing Help" (was "Support · Loot Fleet").
    Added BreadcrumbList + FAQPage JSON-LD built from the page's own Q&A headings (`_faq_from()` in site_build.py,
    so the schema can't drift from the visible text). "Refunds" heading is now "Can I get a refund?".
  - Sitemap lastmod moved only for /, /support and /game (game.html changed in 1.8.x), as designed.
- Watch: homepage bandwidth/LCP on mobile; /support for "loot fleet login/save/pro" queries.
- Next: first real GSC/GA4 pull; visible breadcrumb trail on /guides and /support; image weight audit (img/*.webp).

## 2026-12-23 (daily routine run, 13:10)
- Data: NOT AVAILABLE. No Chrome in this cloud run (no browser tools at all), so no Search Console or GA4.
  Latest real data is still the 2026-12-21 baseline (GA4 28d: 18 sessions, 100% Direct, 0 Organic).
- Shipped (commit "SEO: /space-battle-game landing page, ..."):
  - New landing page /space-battle-game, title "Space Battle Game: Free 3D Fleet Battles Online · Loot Fleet".
    The SERP for "space battle game free online" is all game-portal pages (CrazyGames, itch.io, html5games), so a
    playable-game landing page fits intent. Copy checked against the game (21 ships, 19 weapons, 18 worlds, carrier
    fighter wings, shielded elites from threat 5, boss beam telegraphs, Arena with AI pilots — no multiplayer claim).
    Footer + "More ways to play" links; sitemap 18 → 19 URLs. NEEDS a sitemap resubmit in GSC next run with Chrome.
  - Visible breadcrumb trail ("Loot Fleet / Page") on /guides, /support and all 13 landing pages, matching the
    BreadcrumbList JSON-LD (`crumbs()` in site_build.py, `.crumbs` in site.css).
  - Mobile: landing pages pushed the H1 ~550px down behind the "More ways to play" chip list. Chips now sit below the
    article on ≤900px (CSS order), so H1 + Play button are above the fold. Desktop unchanged.
  - Homepage hero poster (LCP image) jpg → WebP q82: 181 → 103 KB (-43%). The jpg stays for og/schema use.
  - Footer change moved sitemap lastmod on every page that carries the footer (expected).
- Watch: /space-battle-game indexing + impressions for "space battle game"; landing-page engagement on mobile.
- Next: first real GSC/GA4 pull (sitemap resubmit owed); more query clusters the game honestly fits
  (e.g. "spaceship upgrade game", "space arena game"); img/shot-*.webp weight (galaxy 180 KB, galaxy-map 144 KB).

## 2026-12-24 — Facebook reels carousel (Sina's request)
- Homepage: new "Watch the fleet in action" section (#social) right after Features. Apple-style full-bleed card
  carousel (scroll-snap, starts on the page grid and runs off the right edge, arrow buttons, mouse drag, arrow keys),
  9:16 reel cards that open the post on Facebook, a Follow card at the end, and Follow / All reels buttons.
- Automatic updates: cards are built from tools/reel/log.json (the reel routine now saves img/fb/reel_N.webp
  thumbnails via compose.py and should log each post's "url"). On load the page also asks the new `fb-feed`
  Supabase edge function (deployed, verify_jwt off, read-only) for the Page's live posts and reels; that turns on once
  secrets FB_PAGE_ID + FB_PAGE_TOKEN are set. Until then it returns nothing and the built-in cards stay.
- Backlinks: Facebook link in the site-wide footer; facebook.com/lootfleet added to VideoGame + Organization sameAs.
- GA4: cta_click where=fb-follow / fb-reels / fb-card / fb-card-live / fb-follow-card / fb-footer.

## 2026-12-24 (daily routine run, 13:10)
- Data: NOT AVAILABLE. No Chrome in this cloud run (no browser tools), so no Search Console or GA4 pull, and the
  sitemap resubmit for /space-battle-game is still owed. Latest real data is still the 2026-12-21 baseline
  (GA4 28d: 18 sessions, 100% Direct, 0 Organic).
- Shipped (commit "SEO: honest Pro wording (titans), ..."):
  - Accuracy fix: home FAQ (HTML + FAQPage schema) and 6 landing pages said Pro "does not sell stronger ships" and
    "every ship is free". Titan-class ships (Aurelion, Nyxara, Omnarch) need months of Pro history, so that was not
    true. Now: "all 21 hangar ships are free; Pro never changes ship stats, so Arena fights stay even" (the game's
    own wording; titans are kept out of the Arena). /spaceship-games "pay for ships" FAQ names the titan exception
    and that the Vesper is earned, not bought. Guide's Pro list adds auto battle, second training bay and titans.
    Also fixed: "21 ships ... plus the Vesper" (was 22 by implication) and the 12-fighter swarm is the Sovereign.
  - /spaceship-games expanded: "All 21 ships in the hangar" roster with each ship's image, class and blurb (from
    SDEF in src/game.src.html; ROSTER in site_build.py must be kept in sync if ships change). Targets "spaceship
    games" plus ship-name/class long tail and image search. 2-column grid on phones.
  - Landing-page hero (LCP) images now have 800w copies + srcset/sizes, built by `_small()` in site_build.py:
    hangar 117→35 KB, galaxy-map 144→75 KB, arena 89→32 KB, combat 67→25 KB on DPR≤2 phones and 1x desktops.
  - URLs unchanged; lastmod moved on home, guides and the landing pages (content changed). No new URLs.
- Watch: /spaceship-games impressions and avg position once GSC data exists; mobile LCP on landing pages.
- Next: first real GSC/GA4 pull + sitemap resubmit (needs a run with Chrome: turn on "Require this computer" for
  this task); then pick pages by impressions/CTR. Candidate new page: a ship-class / carrier angle only if GSC shows
  queries for it (avoid "space arena game": "Space Arena" is another studio's game name).

## 2026-12-25 (daily routine run, 13:10)
- Data: NOT AVAILABLE. No Chrome in this cloud run (no browser tools), so no Search Console or GA4 pull, and the
  sitemap resubmit (now for /space-battle-game and /spaceship-upgrade-game) is still owed. Latest real data is still
  the 2026-12-21 baseline (GA4 28d: 18 sessions, 100% Direct, 0 Organic).
- Shipped (commit 401edeb on main, cherry-picked to v2-launch as 643e2bb; Vercel: success):
  - New landing page /spaceship-upgrade-game, title "Spaceship Upgrade Game: Build Your Ship in 3D, Free · Loot Fleet".
    SERP for "spaceship upgrade game free online browser" is all playable-game pages (itch.io, Playgama, portals), so
    a game landing page fits intent. Covers the three upgrade layers, all checked in src/game.src.html: level-up cards
    (19 weapons, levels to 5, mods, 10 masteries, 10 defensive systems from pilot level 7, ship systems, reroll),
    per-ship upgrades (UPG: hull plating, shield generator, weapon systems, fire control, engines, reactor, specialty,
    flight deck; cost rises per level; Best upgrade button), loot in ten tiers, 21 ships + copilot at pilot level 50.
    Extra: "Every way to upgrade" table + hangar figure. Footer, More-ways chips, sitemap 19 → 20 URLs, contextual
    links from /spaceship-games and /space-shooter-game.
  - Page speed: page() now gives every in-article `<figure>` screenshot an 800w copy + srcset (`fig_srcset`). Guide
    galaxy shot 181 → 55 KB on phones/1x screens; combat shot 67 → 25 KB.
  - Accuracy: /space-shooter-game, /space-survivors and /games-like-vampire-survivors said every weapon has a mastery card (and
    "three mods"). Only the ten newer weapons have one (XM in the source), and weapons have 2–3 mods. Fixed.
  - v2-launch is a separate, older line (game 2.8.x); SEO commits are cherry-picked there and the generated
    sitemap/lastmod are rebuilt on that branch.
- Watch: /spaceship-upgrade-game indexing; "spaceship upgrade game", "space shooter upgrades" queries.
- Next: GSC/GA4 pull + sitemap resubmit (needs a run with Chrome: turn on "Require this computer" for this task);
  candidate cluster "auto shooter game" (SERP is game pages; the game's weapons fire on their own) if it isn't
  cannibalised by /bullet-heaven-games; fb-card fallback images are full-size (needed for 9:16 cover crop at 2x).

## 2026-12-25 — AI search (AEO) pass (Sina shared a 10-card guide)
- Checked: robots.txt allowed every bot already; an AI fetcher got 200 on /robots.txt and /spaceship-upgrade-game
  (no firewall challenge). Marketing pages are static HTML. /game had no readable text without JavaScript.
- Shipped: robots.txt names the AI search, assistant and training crawlers explicitly (all allowed). /game gets a
  <noscript> description and VideoGame JSON-LD via build_game.py (no LF_BUILD bump: nothing changes for players).
  Homepage lead now starts "Loot Fleet is a free neon 3D space shooter..." and a new "At a glance" facts table sits
  above the FAQ. Organization sameAs adds lootfleet.itch.io. IndexNow key file + GitHub workflow.
  seo/QUESTIONS.md player-question sheet; AI search checklist added to the strategy section above.
- Not possible from the cloud run: GA4 AI Assistant channel, Vercel firewall setting, Bing Webmaster Tools,
  asking ChatGPT/Perplexity directly. Listed in the checklist for a run with Chrome.

## 2026-12-26 (daily routine run, 13:10)
- Data: NOT AVAILABLE. No Chrome in this cloud run (no browser tools), so no Search Console or GA4 pull. Sitemap
  resubmit is owed for /space-battle-game, /spaceship-upgrade-game and now /auto-shooter-game. Latest real data is
  still the 2026-12-21 baseline (GA4 28d: 18 sessions, 100% Direct, 0 Organic). lootfleet.com is blocked from the
  run's network, so live checks go through Vercel commit statuses.
- Shipped (commit 9b5ba3a on main, cherry-picked to v2-launch as 2fc938e; Vercel: success):
  - New landing page /auto-shooter-game, title "Auto Shooter Game: Free 3D Space Shooter Online · Loot Fleet".
    SERP for "auto shooter game free online browser" is playable-game pages (CrazyGames, itch.io), so a game page
    fits intent. Angle kept distinct from /bullet-heaven-games: controls and automation (no aim or fire button,
    WASD/arrows/drag, all 19 weapons target the nearest enemy, one skill on Space/round button, carrier wings,
    Idle Endless, Pro auto battle), all checked in src/game.src.html. Footer, More-ways chips, sitemap 20 → 21,
    contextual links from /bullet-heaven-games (FAQ) and /space-survivors. On v2-launch (game 2.8.1, no defensive
    systems, iPhone app only) the copy drops the defensive-systems clause and the Android app mention.
  - Homepage internal links: new "Play it as" row in the At a glance table linking 8 genre pages with descriptive
    anchors (before this, landing pages were only linked from the footer on the homepage).
  - Snippet hygiene: meta descriptions on 8 pages (home, guides, idle, galaxy conquest, roguelite, bullet heaven,
    Vampire Survivors, no-download) were 161–172 chars and got cut off in results; now 146–155. Titles shortened:
    "Games Like Vampire Survivors: Free 3D Space Game · Loot Fleet" (was 72 chars), "Bullet Heaven Game Online:
    Free 3D Space Shooter · Loot Fleet" (dropped the repeated "bullet heaven").
- Watch: /auto-shooter-game indexing and "auto shooter" queries; whether the trimmed snippets lift CTR once GSC has data.
- Next: GSC/GA4 pull + sitemap resubmit (needs a run with Chrome: turn on "Require this computer" for this task);
  then pick work by impressions/CTR. Monday 12-28 run owes the weekly AEO checks and a 7-day trend.

## 2026-12-27 (daily routine run, 13:10)
- Data: NOT AVAILABLE. No Chrome in this cloud run (no browser tools), so no Search Console or GA4 pull. Sitemap
  resubmit is owed for /space-battle-game, /spaceship-upgrade-game, /auto-shooter-game and now /mobile-space-shooter.
  Latest real data is still the 2026-12-21 baseline (GA4 28d: 18 sessions, 100% Direct, 0 Organic).
- Shipped (commit c5d2ad4 on main, Vercel: success; v2-launch eaa5999, adapted):
  - New landing page /mobile-space-shooter, title "Mobile Space Shooter: Play Free on Your Phone · Loot Fleet".
    "free space shooter iphone android" SERPs are all App Store listings (a web page can't win those), but "mobile
    space shooter ... browser phone" is playable-game pages (itch.io, FRVR), so the page targets the play-in-your-
    phone-browser angle and links both app stores. Facts checked in src/game.src.html: drag anywhere to steer,
    auto-firing weapons, skill on the round button bottom right, pinch to zoom, portrait and landscape layouts,
    sector lengths 1:30/2:30/3:30, galaxy income up to 12 h offline (GX.CAP_H). No "add to home screen" claim
    (no iOS web-app meta). Footer, More-ways chips, sitemap 21 → 22 URLs; linked from the homepage "Where to play"
    row (which now also links /chromebook-games) and the Vampire Survivors phone FAQ. Closes QUESTIONS.md #15.
  - /guides "Build ideas" section (#builds, in the TOC): five synergies built only from in-game descriptions —
    Void Vortex + Mortar/Cluster/Seeker splash; Cryo Pulse + Shatter mod (+12% per rank, applies to cryo-frozen/
    slowed only, so Ion Beam is NOT paired) + Absolute zero + Rail Lance; close-range Blades/Flak/Orbs/Siphon +
    Reactive Armor/Thorn Mantle; Napalm Trail (Firestorm) + Plasma Mines + Shock Ring; carrier fighter-wing mods.
    Guide title now "How to Play Loot Fleet: Builds, Ships, Weapons and Arena Guide". Targets "loot fleet best
    build" (QUESTIONS.md #13). On v2-launch the defensive-system, fighter-mod and build-order lines are dropped.
  - QUESTIONS.md: #13, #15, #16 now have pages.
- Watch: /mobile-space-shooter indexing and "mobile space shooter"/"space shooter on phone" queries; brand "build"
  queries hitting /guides#builds.
- Next: GSC/GA4 pull + sitemap resubmit (needs a run with Chrome: turn on "Require this computer" for this task).
  Monday 12-28 run owes the weekly AEO citation checks and a 7-day trend.

## 2026-12-28 (daily routine run, 13:10, Monday)
- Data: NOT AVAILABLE. No Chrome in this cloud run (no browser tools), so no Search Console or GA4 pull and no
  sitemap resubmit (owed for /space-battle-game, /spaceship-upgrade-game, /auto-shooter-game, /mobile-space-shooter).
  Latest real data is still the 2026-12-21 baseline (GA4 28d: 18 sessions, 100% Direct, 0 Organic).
  7-day trend: none measurable (no GSC/GA4 access all week).
- Weekly AEO check (WebSearch only): lootfleet.com did not show up for any player question, nor for "Loot Fleet space
  shooter game" or "lootfleet.com" itself; lootfleet.itch.io didn't either. Results are dominated by itch.io
  "games-like" and tag pages (space, roguelike, survivor-like) and single itch.io games. Logged in seo/QUESTIONS.md
  (new question #17, space roguelite). IndexNow is working (latest run: HTTP 200, 8 URLs), so Bing has been told.
- Shipped (commit d16f5da on main, Vercel: success; v2-launch cbd8ce3, adapted: no defensive systems, iPhone app only):
  - /roguelite-games retargeted to "space roguelite game" (more winnable than the portal-owned head term "roguelite
    games"; SERP is playable itch.io/Steam game pages, so a game page fits). Title "Space Roguelite Game: Free 3D Runs
    in Your Browser · Loot Fleet". Expanded from 4 thin paragraphs to 5 sections + 4 FAQs (~1,100 words): rerolls
    (1 per run, +1 with reactor level 5), world modifiers (Ember Reach spitters, Violet Rift brutes, Static Field
    elites ×2, Singularity gravity), meta progression + Campaign Tier 2, "a lost run still pays" (credits/XP for kills
    and time, picked-up parts kept, one revive per run), damage report with avg/peak DPS. All checked in the source.
  - /shoot-em-up-games expanded to 5 sections + 4 FAQs (~1,200 words): per-world enemies, shielded elites from
    threat 5, telegraphed boss beams, Endless gauntlet, Titan Breach daily event (wave 20, top 5 win a cache),
    4-minute five-pilot Arena, ship ladder; new FAQ "Is Loot Fleet a bullet hell?" linking /bullet-heaven-games.
    Contextual links to /auto-shooter-game and /spaceship-games.
  - Homepage reel cards rebuilt from tools/reel/log.json (reel 9 was logged but not yet built).
- Top 3 opportunities this week: (1) a Chrome run for the first real GSC/GA4 pull + sitemap resubmit (turn on
  "Require this computer" for this task); (2) itch.io page tags/description (space, roguelite, survivor-like,
  bullet heaven): itch.io tag pages own almost every SERP we target, so the itch listing is our fastest visibility
  (needs a browser); (3) CrazyGames submission when it reopens Jan 10, plus expanding the remaining thin older pages
  (/free-space-games, /chromebook-games, /browser-games-no-download, /idle-space-game).
- Watch: "space roguelite" and "shoot em up game online" impressions once GSC data exists; brand query "loot fleet"
  indexing in Bing/Google.

## 2026-12-28 (afternoon, first real Search Console + GA4 pull)
- Search Console (property https://lootfleet.com/, sinaazmoudeh86@gmail.com), Dec 20-26: 7 clicks, 231 impressions, CTR 3%, position 9.1.
  Pages: /chromebook-games 4 clicks / 18 impressions / pos 9.6 (22% CTR, our best page); / 3 / 131 / 7.4; /shoot-em-up-games 0 / 27 / 12.8;
  /free-space-games 0 / 22 / 12.8; /bullet-heaven-games 0 / 15 / 7.4; /space-shooter-game 0 / 10 / 15.2; /games-like-vampire-survivors 0 / 8 / 5.2.
  Queries: "cosmic online game i can choose my own loot drops" (94 impressions, a novel title: ignore, it drags the homepage CTR down);
  "shoot em up online" 9 at 13.6; "free space games" 2; "free space shooter games" 2.
- Indexing: 13 indexed, 6 discovered but not indexed (/game, /guides, /space-battle-game, /space-survivors, /spaceship-games, /support).
  Sitemap resubmitted (read today, 23 pages). Indexing requested for /spaceship-games, /space-survivors and /space-battle-game.
- GA4 Dec 21-27: 259 sessions (was 18 in the 28 days before Dec 21). Direct 198, Email 23, Organic Search 19, Organic Shopping 13, Social 2, AI Assistant 1.
  Organic Search is the best traffic we have: 89% engaged, 27 min average, 26% key-event rate (Direct 12%).
- Shipped: /chromebook-games expanded to 5 sections + 5 FAQs (title kept: it already wins clicks).
- Next, in order: /free-space-games and /shoot-em-up-games (page 2, close to page 1).

## 2026-12-28 (hourly run, 17:40 CST)
- Data: no Chrome in this cloud run; reused today's afternoon GSC/GA4 pull above (GSC updates daily). No sitemap resubmit (no new URLs).
- Shipped (main 2fedf18, Vercel: success; v2-launch 05112dc, adapted: iPhone app only, no fleet chat):
  /free-space-games expanded from 4 one-line sections + 3 FAQs to 5 sections + 5 FAQs (~900 words): auto-firing shooter,
  21-ship hangar + Vesper hero ship, 10 loot tiers (Common to Cosmic), 468-system galaxy war (6-hour capture shield, hourly
  income), modes by session length (sector, campaign, Endless, Titan Breach, Arena, Idle Endless). Contextual links to
  /space-shooter-game, /spaceship-games, /roguelite-games, /galaxy-conquest-game, /idle-space-game, /browser-games-no-download,
  /mobile-space-shooter. Title/meta kept (page is at pos 12.8 with 22 impressions: a ranking problem, not CTR).
  Homepage reel cards rebuilt (reel 10).
- Watch: /free-space-games position (12.8 baseline, Dec 20-26) and "free space games"/"free space shooter games" impressions.
- Next: /browser-games-no-download (still thin, and mentions defensive systems only on main), /idle-space-game, then /space-shooter-game (pos 15.2).

## 2026-12-28 (hourly run, 18:40 CST)
- Data: no Chrome in this cloud run; reused today's afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success). No sitemap resubmit (no new URLs).
- Shipped (main 5588a04, v2-launch 5c0e6d0, adapted: no defensive systems, iPhone app only, update reload "waits for the fight to end"):
  /browser-games-no-download expanded from 4 one-line sections + 3 FAQs to 5 sections + 5 FAQs (~1,200 words): guest play with training
  flight, WebGL + Auto/High/Low graphics + WebGL-off message, full game summary (Endless, Titan Breach, 468-system galaxy), guest vs cloud
  saves (Google/Apple/email, offline retry), self-updating build (60 s countdown, never cuts a fight). Links to /chromebook-games,
  /galaxy-conquest-game, /roguelite-games, /mobile-space-shooter, /auto-shooter-game. Title/meta kept (no GSC impressions yet for this page).
- Watch: this page appearing in GSC for "browser game no download" / "free browser games no download".
- Next: /idle-space-game (thin), then /space-shooter-game (pos 15.2).

## 2026-12-28 (hourly run, 19:40 CST)
- Data: no Chrome in this cloud run; reused today's afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success). No sitemap resubmit (no new URLs).
- Shipped (main 2de0532, v2-launch 330d0ac, adapted: no weapon priority/build order, no update auto-resume, iPhone app only):
  /idle-space-game expanded from 4 short sections + 3 FAQs to 5 sections + 5 FAQs (~1,000 words): Idle Endless (Idle button next to Launch,
  ~1/5 of active credits), tier picker (power colour vs your ship, est. credits/min) + weapon priority, idle rules (wave every 4 min, respawn
  backoff 1 s to 5 min, rewards halve at 1 h and stop at 3 h, one rare per 15 min, half rate in a hidden tab up to 2 h, keep-screen-awake),
  galaxy income (468 systems, up to 12 h offline, 24 h Pro), Pilot Academy real-time courses + daily supply/missions. Links to /space-shooter-game,
  /galaxy-conquest-game, /mobile-space-shooter. Title/meta kept (no GSC impressions yet).
- Watch: "idle space game" / "idle space shooter" impressions.
- Next: /space-shooter-game (pos 15.2, 10 impressions); then the remaining thin pages (check /space-battle-game, /spaceship-upgrade-game word counts).

## 2026-12-28 (hourly run, 20:40 CST)
- Data: no Chrome in this cloud run; reused today's afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success). No sitemap resubmit (no new URLs).
- Shipped (main 6803fc6, v2-launch 752fb7a; every new claim also checked in the v2-launch source, no changes needed):
  /space-shooter-game expanded from 4 sections + 3 FAQs (~520 words) to 6 sections + 5 FAQs (~960 words): controls (WASD/arrows/drag, Space or round
  button for the skill, sector = a few minutes), 18 worlds with their threats (Neon Verge to the Singularity, a boss per world), 8 ship skills (EMP Burst
  at start, 7 unlocked by first conquest: Overdrive/Ember Reach, Phase Dash/Glass Moon, Gravity Well/Violet Rift, Aegis Shell/Static Field, Orbital
  Lance/Crimson Nebula, Chrono Field/Void Spire, Nova Overload/The Core), Auto/High/Low graphics, modes (Campaign Tiers, Endless, Titan Breach, Arena).
  New FAQs: controls; how many levels (18 worlds x 3 sectors). Links to /auto-shooter-game, /chromebook-games, /mobile-space-shooter, /galaxy-conquest-game.
  Title/meta kept (pos 15.2, 10 impressions: ranking problem). Homepage reel cards rebuilt (reel 11).
- Watch: /space-shooter-game position vs 15.2 and "space shooter game" / "free space shooter" impressions.
- Next: remaining pages under ~550 words: /space-survivors (407), /galaxy-conquest-game (421), /bullet-heaven-games (425), /games-like-vampire-survivors (499), /space-battle-game (534).

## 2026-12-28 (hourly run, 21:40 CST)
- Data: no Chrome in this cloud run; reused today's afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success). No sitemap resubmit (no new URLs). Daily report already went with the 13:10 run, so no notification.
- Shipped (main f061cb0, v2-launch b75b1b9; every claim checked in both sources, no adaptation needed):
  /space-survivors (one of the 6 "discovered, not indexed" pages) expanded from 4 short sections + 3 FAQs (~410 words) to 5 sections + 5 FAQs (~1,060 words),
  angled at how the survivors-like build works so it doesn't cannibalise /games-like-vampire-survivors (comparison) or /bullet-heaven-games:
  four card types (weapon to level 5, mods x3, 10 masteries one per run, 16 ship systems, Field repair fallback), 3-7 weapon slots by ship + specialty
  mods (+1 level, offered more), RECOMMENDED tag, 1 reroll (+1 at reactor 5), Glass reactor risk card; deck growth (3 base weapons, sector-2 clears add
  7 systems, world conquests add 6 weapons, 10 by pilot level = 19); Arena picks while the match runs; 1/2/3 keys. FAQ links /games-like-vampire-survivors.
  Title/meta kept.
- Watch: /space-survivors moving from "discovered" to indexed; "survivors-like space game" / "space survivors" impressions.
- Next: /galaxy-conquest-game (421 words), /bullet-heaven-games (425), /games-like-vampire-survivors (499), /space-battle-game (534).

## 2026-12-28 (hourly run, 22:40 CST)
- Data: no Chrome in this cloud run; reused today's afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success on both). No sitemap resubmit (no new URLs). Daily report already sent at 13:10.
- Shipped (main 5304201, v2-launch f6b05e3, adapted: Capitol City sentence dropped, it doesn't exist on 2.8.x; all other claims checked in both sources):
  /galaxy-conquest-game expanded from 4 short sections + 3 FAQs (~420 words) to 5 sections + 5 FAQs (~950 words): the six AI factions by name, warp fee,
  10-minute regroup after a failed siege; system types (resource x1, combat x0.5, boss x1.5, natural citadel x12, one per ring 2-12) and rarity (x1.6/x2.2);
  Cluster/Compact/Dominion (4/10/20 touching systems), sealed borders, citadel ranks 1-5 (output up to x6, +10% siege defence per rank), Capitol City (main only);
  6 h shield, 24 h lockout after releasing, cap 8 +3 per conquered world up to 60 (+10 Pro); rings 1-8 by campaign Outposts, Deep Rim rings 9-12 (10 worlds +
  pilot level 14-26); 12 h offline income (24 h Pro). New FAQs: how sieges work, how many systems. AI factions do NOT raid players (GX.AI_RAIDS false), so the
  page doesn't claim they do. Links to /idle-space-game, /space-shooter-game, /spaceship-upgrade-game. Title/meta kept.
- Watch: "galaxy conquest game" / "space territory game" impressions once GSC shows this page.
- Next: /bullet-heaven-games (425 words, pos 7.4 with 15 impressions: page 1, so depth could win clicks), /games-like-vampire-survivors (499, pos 5.2), /space-battle-game (534).

## 2026-12-28 (hourly run, 23:40 CST)
- Data: no Chrome in this cloud run; reused today's afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success on both). No sitemap resubmit (no new URLs). Daily report already sent at 13:10.
- Shipped (main f048b95, v2-launch 6ffe31f; v2 keeps its own "Do I need an account?" answer (guest play), all other claims checked in both sources):
  /bullet-heaven-games expanded from 4 short sections + 3 FAQs (~425 words) to 6 sections + 5 FAQs (~1,200 words incl. chrome), angled at screen-filling
  fire so it doesn't cannibalise /space-survivors (card mechanics) or /auto-shooter-game (controls): all 19 weapons by real in-game name grouped by how they
  cover the field (old copy said "arc lasers / missiles split into clusters / rail gun", which aren't the in-game names); synergy examples (Void Vortex ->
  Rail Lance, Cryo Pulse -> Mortar Battery, mines/napalm kiting); live damage meter (DPS/peak/total) + end-of-run damage report; swarm growth and surges,
  enemy roles, elites (7x hull, part/heal drops, cyan shields), world modifiers; boss 4-attack cycle with telegraphs and below-half escalation; sector
  clocks 1:30/2:30/3:30, Endless best time, Titan Breach (19 waves, 3-min titan score, top 5 cache). New FAQs: bullet heaven vs bullet hell, how many weapons.
  Title/meta kept.
- Watch: /bullet-heaven-games CTR at pos ~7 (15 impr, 0 clicks); if still 0 clicks after ~7 days with more impressions, consider a title/meta test.
- Next: /games-like-vampire-survivors (499 words, pos 5.2), /space-battle-game (534).

## 2026-12-29 (hourly run, 00:40 CST)
- Data: no Chrome in this cloud run; reused the 12-28 afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success on both). No sitemap resubmit (no new URLs). No notification (daily report is due on the first run after 13:00).
- Shipped (main 98f8eb0, v2-launch 155c826, adapted: Absolute zero is "double damage to slowed enemies" on 2.8.x, no freeze):
  /games-like-vampire-survivors expanded from 4 short sections + 3 FAQs (~500 words) to 5 sections + 5 FAQs (~1,030 words incl. chrome), angled as a
  comparison so it doesn't cannibalise /space-survivors (card rules) or /bullet-heaven-games (arsenal): "what carries over, and what it is called here"
  (characters -> 21 ships with signature weapons and 3-7 slots; evolutions -> 10 masteries at weapon level 5, one per run, e.g. Rail Lance Overcharge,
  Twin singularity, Firestorm +25%; passives -> mods/ship systems; 1 reroll +1 at reactor 5; gold -> credits and ship upgrades); "what is different"
  (3D with zoom, 1:30/2:30/3:30 sectors + telegraphed boss, loot in 10 tiers kept on a lost run); meta game (campaign, Endless, Titan Breach, Arena,
  468-system galaxy with hourly income). Old copy named "arc lasers / rail guns / auto cannons" (not in-game names): fixed. New FAQs: weapon evolutions,
  run length. Title/meta kept (pos 5.2).
- Watch: /games-like-vampire-survivors clicks at pos ~5 (8 impr, 0 clicks Dec 20-26); "games like vampire survivors" / "vampire survivors in space" impressions.
- Next: /space-battle-game (534 words, discovered-not-indexed), then check /spaceship-games and /spaceship-upgrade-game word counts; new GSC pull on the next Chrome run.

## 2026-12-29 (hourly run, 01:40 CST)
- Data: no Chrome in this cloud run; reused the 12-28 afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success on both). No sitemap resubmit (no new URLs; lastmod updated). No notification (daily report is due on the first run after 13:00).
- Shipped (main 199b020, v2-launch 997d44d, adapted: no escort-ship lines (no copilot on 2.8.x), no "one fighter in three" escort, phone FAQ says iPhone app only):
  /space-battle-game (discovered-not-indexed) expanded from 4 short sections + 3 FAQs (~534 words) to 6 sections + 5 FAQs (~1,190 words incl. chrome),
  angled at the battle itself and PvP so it doesn't cannibalise /spaceship-games (hangar), /bullet-heaven-games (arsenal) or /galaxy-conquest-game (map rules):
  enemy roles, toughening hulls, surges, elites (7x hull, cyan shield from threat 5, faster from threat 7), sector clocks; boss cycle + below-half escalation;
  carriers by wing size (Hive 6, Slipstream 7 fast, Sovereign 12, Leviathan 8 + torpedoes/broadsides), wing tows parts, 1 in 3 fighters escorts; up to 7
  auto-firing weapons, 8 ship skills; escort ship from pilot level 50 (can't be shot down, lifts specialty damage); ranked Arena rules (score 10/level +
  30/kill, respawn, 12 ranks Bronze-Eternal, top-3 raises rating, never pauses, AI fill); sieges = guardian + copy of the owner's ship at the level/weapons
  it won with; campaign 18 worlds x 3 sectors to the Singularity, Endless, Titan Breach. Old copy's "arc lasers" (not an in-game name) fixed. New FAQs: can I
  battle other players, how long is a battle. Title/meta kept.
- Watch: /space-battle-game moving to indexed; "space battle game" / "space battle games online" impressions.
- Next: word counts for /spaceship-games, /spaceship-upgrade-game, /idle-space-game and the remaining pages; new GSC pull on the next Chrome run (indexing status of the expanded pages).

## 2026-12-29 (hourly run, 02:40 CST)
- Data: no Chrome in this cloud run; reused the 12-28 afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success on both). No sitemap resubmit (no new URLs; lastmod updated). No notification (daily report is due on the first run after 13:00).
- Shipped (main 94d2c09, v2-launch 01b08a3, adapted: no defensive systems, no build-order ranking, Cryo Pulse "slows to half speed" (no freeze on 2.8.x), iPhone app only):
  /auto-shooter-game expanded from 5 sections + 3 FAQs (~660 words) to 6 sections + 5 FAQs (~1,000 words incl. chrome), angled at controls and positioning
  so it doesn't cannibalise /bullet-heaven-games (arsenal) or /space-survivors (card rules): zoom buttons; deck growth (Seeker Pods/Arc Coil/Halo Orbs base,
  6 by world conquest, 10 by pilot level, + auto cannon = 19); new "Steer to suit your weapons" section (mines/napalm reward loops, flak/orbs/blades reward
  flying close, Rail Lance lines, Cryo + Void Vortex set up Mortar/Cluster, homing weapons self-target); skills (EMP Burst + 7 by conquest), damage meter
  (T hides it); Idle button next to Launch, auto battle (Pro), build order ranking (main). New FAQs: do I need to aim, can the game play itself. FAQ links to
  /bullet-heaven-games and /space-survivors. Title/meta kept (no GSC impressions yet). Note: "arc laser" IS the in-game system name (Arc Coil), not an error.
- Watch: "auto shooter game" / "auto shooter online" impressions once GSC shows this page.
- Next: /mobile-space-shooter (~680 words), /spaceship-upgrade-game (~720), /chromebook-games body is ~620 but already wins clicks (leave); new GSC pull on the next Chrome run.

## 2026-12-29 (hourly run, 03:40 CST)
- Data: no Chrome in this cloud run; reused the 12-28 afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (success on both). No sitemap resubmit (no new URLs; lastmod updated). No notification (daily report is due on the first run after 13:00).
- Shipped (main c4c5193, v2-launch bde3ec2, adapted: iPhone app only, no bottom-tab / level-up-cards-fit-without-scrolling layout claims (not on 2.8.x)):
  /mobile-space-shooter expanded from 5 sections + 4 FAQs (~680 words) to 7 sections + 6 FAQs (~1,090 words incl. chrome), angled at playing on a phone
  so it doesn't cannibalise /space-shooter-game or /idle-space-game: new "Settings that suit a phone" (graphics Auto lowers load on slow devices, Low = lower
  resolution + fewer enemies, High = full res, sound toggle; portrait layout with tabs along the bottom and every level-up card + Reroll on screen (main);
  Add to Home Screen opens from its own icon without the browser bar, via manifest display fullscreen); new "Alerts when your systems are under attack" (other
  pilots can take systems while you are away; alerts in Settings when signed in; apps + browsers with web notifications; Keep screen awake in idle setup).
  New FAQs: will it run on an older phone, can I get a notification when someone attacks my systems. Title/meta kept.
- Watch: "mobile space shooter" / "space shooter for phone" / "space shooter browser mobile" impressions once GSC shows this page.
- Next: /spaceship-upgrade-game (~720 words), then word counts for /spaceship-games, /roguelite-games, /shoot-em-up-games, /free-space-games; new GSC pull on the next Chrome run (indexing status of the expanded pages).

## 2026-12-29 (hourly run, 04:40 CST)
- Data: no Chrome in this cloud run; reused the 12-28 afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (main: success). No sitemap resubmit (no new URLs; lastmod updated). No notification (daily report is due on the first run after 13:00).
- Shipped (main ed49a42, v2-launch 748d2e0, adapted: iPhone app only; also removed the pre-existing defensive-systems section, the copilot section and the copilot table row from the v2 copy, since 2.8.x has neither):
  /spaceship-upgrade-game expanded from 5 sections + 3 FAQs (~720 words) to 6 sections + 5 FAQs (~1,070 words incl. chrome), angled at progression and
  economy so it doesn't cannibalise /spaceship-games (hangar roster) or /space-survivors (card rules): rerolls (1 per run, +1 at Reactor upgrade 5), stacking
  ship systems (Overclock +15% x8, Plating, Tractor beam, Split barrel); per-level effects of all 8 Fleet tracks (UPG in source), 10 levels each, Specialty
  extras at 5/10; new "Where to spend your credits" (cost x1.6 per level, bigger hulls cost more, Best value arrow, Best upgrade button, fleet power);
  loot: 5 part slots with their stat pools, 10 tiers by name, tier ceiling = world threat + 3 per Campaign Tier (T1 tops out at Mythic, Relic+ needs a higher
  tier, Cosmic several tiers up), Auto-equip, salvage weaker commons. New FAQs: how many upgrade levels, how do I get better loot. Title/meta kept.
- Watch: "spaceship upgrade game" / "space ship upgrade game" impressions once GSC shows this page.
- Next: word counts for /spaceship-games, /roguelite-games, /shoot-em-up-games (pos 12.8, 27 impr) and /free-space-games; new GSC pull on the next Chrome run (indexing status of the expanded pages).

## 2026-12-29 (hourly run, 05:40 CST)
- Data: no Chrome in this cloud run; reused the 12-28 afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (main 7e4cbe8: success). Sitemap not resubmitted in GSC (no Chrome); new URL is in sitemap.xml and the IndexNow workflow pings changed sitemap URLs on deploy. No notification (daily report is due on the first run after 13:00).
- Checked word counts: every landing page is now 800-1,250 words and /roguelite-games and /shoot-em-up-games were already expanded on 12-28, so more expansion is low value. Went for a new cluster instead.
- Research (WebSearch): "top down space shooter browser game free" SERP is almost all itch.io "games-like" pages, no strong dedicated game page, so winnable; "looter shooter" SERP is FPS-oriented (skipped).
- Shipped (main 7e4cbe8, v2-launch 8428978, adapted: iPhone app only): new page /top-down-space-shooter (5 sections + 5 FAQs, ~1,000 words), angled at the camera/perspective so it doesn't cannibalise /space-shooter-game (generic play online) or /auto-shooter-game (auto-fire): follow camera tilted ~31 degrees off straight down (CAMH + h*0.6 offset in source), Close/Normal/Wide setting, zoom by +/- buttons, wheel, keys, pinch, 0/tap to reset; off-screen edge markers for tank ships and Rare+ loot; gold-ringed elites, shields from threat 5; telegraphed boss circles/beams, 3 beams below half hull; 19 weapons, up to 7 at once; 18 worlds, 21 hulls. Title "Top-Down Space Shooter: Free 3D Game in Your Browser · Loot Fleet", meta 152 chars. Footer link on every page, "More ways to play" nav, sitemap (19 landing URLs). Keyword map row added.
- Watch: "top down space shooter" / "top-down shooter 3D" impressions once GSC indexes the page; submit the URL for indexing on the next Chrome run.
- Next: GSC pull on the next Chrome run (indexing of 12-28/29 pages, request indexing for /top-down-space-shooter); consider a link to the new page from /space-shooter-game body copy; daily report after 13:00.

## 2026-12-29 (hourly run, 06:40 CST)
- Data: no Chrome in this cloud run; reused the 12-28 afternoon GSC/GA4 pull. lootfleet.com blocked from this network, so deploy confirmed via Vercel status (main f35a42a and v2-launch 6b94a18: success). No sitemap resubmit (no new page URLs). No notification (daily report is due on the first run after 13:00).
- Research (WebSearch): "space loot game browser" SERP is scattered itch.io/Steam pages, but loot is already covered by /spaceship-upgrade-game and /guides#loadout, so a loot page would cannibalise: skipped. "spaceship shooting game online" SERP is portals (CrazyGames, Playgama); /space-shooter-game already covers it.
- Shipped (main f35a42a, v2-launch 6b94a18):
  - New /llms.txt (llmstxt.org format) for AI assistants and AI search, generated in site_build.py from the homepage "At a glance" table and each landing page's own title/description, so it can't drift from the visible pages. Supports the weekly AI-citation check (seo/QUESTIONS.md). tools/README.md updated.
  - Contextual body links to /top-down-space-shooter (it only had footer/nav links) from /space-shooter-game ("the top-down camera and zoom"), /auto-shooter-game ("top-down space shooter" page covers the camera settings) and /games-like-vampire-survivors ("top-down view"). No titles/metas touched.
  - v2-launch only: removed "10 defensive systems" from the homepage glance table (2.8.x has no defensive systems; it would also have leaked into v2's llms.txt).
- Watch: /llms.txt fetches in Vercel logs/GA can't be seen here; AI-citation check on Monday. /top-down-space-shooter indexing.
- Next: GSC pull on the next Chrome run (request indexing for /top-down-space-shooter; indexing of the 12-28/29 expanded pages); daily report after 13:00. Content expansion is largely done (all landing pages 800-1,250 words); next gains should come from GSC data (CTR fixes once impressions accrue) rather than more pages.

## 2026-12-29 (hourly run, 07:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); technical audit of all generated pages is clean (titles 26-66 chars, metas 145-161, canonicals, JSON-LD parses, homepage carousel images sized by CSS aspect-ratio so no CLS); deploys of main 5319b40 and v2-launch healthy. With 19 landing pages, all 800-1,250 words, another page or expansion now would be filler; waiting for GSC data (indexing + CTR) before the next change. Daily report due on the first run after 13:00 CST.

## 2026-12-29 (hourly run, 08:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); nothing honest left that is not filler (content, internal links, llms.txt, IndexNow already done). Main deploy da2a656 healthy. Daily report due on the first run after 13:00 CST.

## 2026-12-29 (hourly run, 09:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only non-SEO commits since 08:40 (Android 2.0.10 release notes). Nothing honest left that is not filler; waiting for GSC data. Daily report due on the first run after 13:00 CST.

## 2026-12-29 (hourly run, 10:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 09:40, main deploy 58b5bc2 checked. Nothing honest left that is not filler; waiting for GSC data. Daily report due on the first run after 13:00 CST.

## 2026-12-29 (hourly run, 11:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 10:40, main deploy 38d18bb healthy. Nothing honest left that is not filler; waiting for GSC data. Daily report due on the first run after 13:00 CST.

## 2026-12-29 (hourly run, 12:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only a non-SEO commit since 11:40 (reel log), main deploy d3efb6b healthy. Nothing honest left that is not filler; waiting for GSC data. Daily report due on the first run after 13:00 CST (the 13:40 run).

## 2026-12-29 (hourly run, 13:40 CST, daily report)
- No change shipped. No Chrome (no new GSC/GA4 data; latest pull is the 12-28 afternoon one: GSC Dec 20-26 7 clicks / 231 impressions / pos 9.1; GA4 Dec 21-27 19 organic sessions vs 0 at the 12-21 baseline). Main deploy 5ffbf1a healthy (Vercel success). Nothing honest left that is not filler. Daily report sent (covers the last 24 h: 13 landing-page expansions, new /top-down-space-shooter, llms.txt).
- Next: a Chrome run for a fresh GSC pull, request indexing for /top-down-space-shooter and the 6 "discovered, not indexed" pages, resubmit sitemap.

## 2026-12-29 (hourly run, 14:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only a non-SEO commit since 13:40 (outreach log), main deploy 782f771 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 15:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 14:40, main deploy 11e36de healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 16:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 15:40, main deploy ad8b064 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 17:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only a non-SEO commit since 16:40 (reel log), main deploy 80cc286 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 18:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only the 17:40 log commit since then, main deploy 6642e48 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 19:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 18:40, main deploy d3ffdbd healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 20:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only a non-SEO commit since 19:40 (reel log), main deploy 729b275 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 21:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 20:40 besides its log, main deploy 7f4087e healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 22:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 21:40 besides its log, main deploy f555d27 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-29 (hourly run, 23:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 22:40 besides its log, main deploy 014ff6b healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 00:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 23:40 besides its log, main deploy 9ef8aa7 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 01:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 00:40 besides its log, main deploy 2e44380 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 02:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 01:40 besides its log, main deploy 5cb6d7a healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 03:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 02:40 besides its log, main deploy 30d2956 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 04:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only non-SEO commits since 03:40 (game 2.21.4, server, Android release log), main deploy 339dbdf healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 05:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 04:40 besides its log, main deploy 52efaeb healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 06:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 05:40 besides its log, main deploy be48cd6 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 07:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 06:40 besides its log, main deploy 7b096a5 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 08:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 07:40 besides its log, main deploy 3837efa healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 09:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only non-SEO commits since 08:40 (Android/iOS 2.0.11 release log, Play What's New), main deploy d7e1680 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 10:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 09:40 besides its log, main deploy 15f794e healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 11:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); no commits since 10:40 besides its log, main deploy 4b382c0 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 12:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data); only non-SEO commit since 11:40 (reel log), main deploy 0eeb1e1 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Next daily report due on first run after 13:00 CST.

## 2026-12-30 (hourly run, 13:40 CST, daily report)
- No change shipped. No Chrome (no new GSC/GA4 data; latest pull is still 12-28: GSC Dec 20-26 7 clicks / 231 impressions / pos 9.1; GA4 Dec 21-27 19 organic sessions). Only non-SEO commits in the last 24 h; main deploy 113c95a healthy (Vercel success). Daily report sent (nothing shipped in 24 h; next steps need Chrome: GSC pull, indexing requests, sitemap resubmit; suggested turning on "Require this computer").

## 2026-12-30 (14:10 CST, live request from Sina: "go create tons of backlinks")
- Shipped /press (press kit: fact sheet, one-line/short/long descriptions, key features, 6 screenshots, gameplay video, logo, official links, copy-paste link line, contact). Footer link on every page, sitemap (priority 0.4), llms.txt, BreadcrumbList + WebPage JSON-LD. Main 0d43351 and v2-launch 03ba758 (no Android app, no defensive systems), both Vercel success. Purpose: a linkable asset so every pitch/listing in seo/OUTREACH-LOG.md can point reviewers and directories at one page.
- Not done on purpose: mass/automated links (profile, comment, forum-signature, link-exchange, PBN or paid links). They break Google's spam policies and this routine's limits, and risk a manual action on a new domain. Backlinks keep coming from the outreach queue (portals, directories, press emails), which needs a browser run or Sina to post.
- Next: resubmit sitemap in Search Console on the next Chrome run (new URL /press).

## 2026-12-30 (hourly run, 15:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; sitemap resubmit for /press still pending a Chrome run); only outreach-log commits since 14:10, main deploy d1744dd and v2-launch 03ba758 healthy (Vercel success). Nothing honest left that is not filler; waiting for a Chrome run for GSC data. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 16:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 15:40 besides its log, main deploy bf40223 healthy (Vercel success). Nothing honest left that is not filler. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 17:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); only reel/outreach log commits since 16:40, main deploy 67ee51d healthy (Vercel success). Nothing honest left that is not filler. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 18:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run). Since 17:40: game 2.22.0 (galaxy-map fleet position, warp fee x1.6 per jump; Sina already updated guides copy in site_build.py) and an outreach-log commit; main deploys 2bf4f55 and 1f65490 healthy (Vercel success). Nothing honest left that is not filler. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 19:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 18:40 besides its log, main deploy f6c545d healthy (Vercel success). Nothing honest left that is not filler. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 20:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); only a reel-log commit since 19:40, main deploy 92f8a6a healthy (Vercel success). Nothing honest left that is not filler. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 21:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 20:40 besides its log, main deploy aec408b healthy (Vercel success). Nothing honest left that is not filler. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 22:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 21:40 besides its log, main deploy 096dde7 healthy (Vercel success). Nothing honest left that is not filler. Daily report already sent at 13:40.

## 2026-12-30 (hourly run, 23:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 22:40 besides its log, main deploy d310987 healthy (Vercel success). Nothing honest left that is not filler. Daily report already sent at 13:40.

## 2026-12-31 (hourly run, 00:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 23:40 besides its log, main deploy 3a9fd90 healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 01:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 00:40 besides its log, main deploy 96bde68 healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 02:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 01:40 besides its log, main deploy 0e61890 healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 03:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 02:40 besides its log, main deploy 19c3181 healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 04:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 03:40 besides its log, main deploy 9923564 healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 05:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 04:40 besides its log, main deploy 7f73690 healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 06:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 05:40 besides its log, main deploy 71cbd18 healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 07:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 06:40 besides its log, main deploy e36e725 healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 08:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 07:40 besides its log, main deploy 84f4a1c healthy (Vercel success). Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (hourly run, 09:40 CST)
- No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run).
- Shipped: accuracy refresh for game 2.22.0 (fleet has a place on the galaxy map; warp fee ×1.6 per jump beyond reach; own touching systems free to cross). /galaxy-conquest-game "Take systems by force" section and the /free-space-games galaxy-war paragraph no longer say sieges must target a system next to your territory; they now describe the fleet-position pricing (body copy only, titles/meta untouched). Rebuild also picked up FB reel 17 on the homepage. Not cherry-picked to v2-launch: 2.8.x has no fleet position, so the claim doesn't hold there.
- Watch: /galaxy-conquest-game impressions/position for "galaxy conquest game" cluster after recrawl (lastmod 2026-12-31).

## 2026-12-31 (hourly run, 10:40 CST)
- No change shipped. No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run); no commits since 09:40 besides its own work, main deploy 0d567cd healthy (Vercel success). Spot-checked remaining galaxy copy (sealed regions, blocks, citadels) against game 2.22.0: still accurate. Nothing honest left that is not filler. Next daily report due on first run after 13:00 CST.

## 2026-12-31 (11:00 CST, live request from Sina: "do more", then "make a ton of back links")
- Shipped 8 new vetted link targets to seo/OUTREACH-LOG.md (items 45-52) with ready copy: Foundplay and Vibe1Up (free, no password, listings send players to lootfleet.com), iDev.Games, the Indie Insights streamer form (site goes in the YouTube description), GameSkinny review form, MobyGames (iPhone entry), three Reddit drafts for Sina. Left out: paid showcases, badge-for-link directories, SDK-only portals.
- Tried to set the public GitHub repo's website to https://lootfleet.com (it still says lootflee-tv1.vercel.app): refused by the cloud proxy. Sina to change it under "About".
- Bottleneck: the daily outreach task has no "Require this computer", so its cloud runs can't use Chrome or Gmail and only queue drafts; real submissions happened only in Sina's live Chrome session (12-30 evening).

## 2026-12-31 (12:02 CST, live follow-up from Sina: "do better")
- No Chrome (no new GSC/GA4 data; /press sitemap resubmit still pending a Chrome run).
- Audit: counted in-copy (non-nav, non-footer) internal links per landing page. Five pages had none or one: /shoot-em-up-games (0; pos 12.8, 27 impr, the biggest page-2 page), /space-battle-game (0; last seen "discovered, not indexed"), /free-space-games (0; pos 12.8), /games-like-vampire-survivors (1; pos 5.2), /browser-games-no-download (1).
- Shipped (main a3aab4c, v2-launch 5b16a3d): 11 contextual links with descriptive anchors. Homepage "Play it as" row adds shoot 'em up + space battle game, "no download" links /browser-games-no-download; /top-down-space-shooter FAQ and /bullet-heaven-games FAQ -> /shoot-em-up-games; /bullet-heaven-games FAQ -> /games-like-vampire-survivors; /spaceship-games carriers line and /shoot-em-up-games bosses section -> /space-battle-game; /browser-games-no-download and /chromebook-games -> /free-space-games; /chromebook-games -> /browser-games-no-download. No titles/metas touched. v2-launch: same, minus the chromebook -> /free-space-games link (sentence differs on 2.8.x). Vercel deploy success.
- Watch: /shoot-em-up-games and /free-space-games position vs 12.8; /space-battle-game indexing status on the next Chrome run.

## 2026-12-31 (13:20 CST, live request from Sina: "do more and better", then "more back links, more SEO, more Reddit")
- No Chrome (no new GSC/GA4 data; /press and now /space-rpg-game sitemap resubmit pending a Chrome run). The 12:40 scheduled run had stopped on the 45-minute guard.
- Shipped (main 2d72491, v2-launch 6634c06; Vercel deploy success):
  - New landing page /space-rpg-game ("space RPG game"; the apps are listed as "Idle Space RPG" on the App Store and "Space Shooter RPG" on Google Play, and no page targeted the term). Honest action-RPG angle: pilot levels unlock weapons and Deep Rim rings, ten loot tiers in five slots, 21 ships as classes with ten-level tracks, Pilot Academy, Campaign Tiers, missions and Tour of Duty, galaxy income; FAQ says plainly there is no dialogue or story quest line. ~1,080 words, title 63 chars, meta 157, WebPage + BreadcrumbList + FAQPage JSON-LD parse, sitemap + llms.txt + footer + More ways nav. In-copy links in: homepage "Play it as" row, /spaceship-upgrade-game loot section. Out: /roguelite-games, /spaceship-upgrade-game, /galaxy-conquest-game. Cannibalisation check: /spaceship-upgrade-game owns "upgrade", /idle-space-game owns "idle"; this page owns the RPG/progression intent.
  - Homepage VideoGame schema: genre adds "Action RPG"; sameAs adds the Google Play listing (main only).
  - v2-launch port: same page minus defensive systems, copilot and Android claims (not in 2.8.1); no Google Play sameAs. (Its commit message still names the Google Play change; the change itself is not there.)
  - QUESTIONS.md #18 and keyword map row added.
- Off-site: OUTREACH-LOG items 53-57 (r/survivorslikes post + comparison scorecard, AIGameShare, awesome-ai-games PR, Backloggd via IGDB, a 4-week Reddit posting calendar for Sina's own account). Declined: a bot account posting about Loot Fleet on Reddit (against Reddit rules and this routine's no-spam limit; risks a domain ban).
- WebSearch brand check: "Loot Fleet space shooter lootfleet.com" still returns no lootfleet.com result. Biggest lever is still off-site mentions plus Bing Webmaster Tools (Sina adds the site once).
- Watch: /space-rpg-game indexing (request indexing on the next Chrome run) and "space rpg game" / "free space rpg" impressions.
- Daily report still due: the next scheduled run after 13:00 CST sends it.

## 2026-12-31 (13:55 CST, live follow-up from Sina: "do better")
- No Chrome (no new GSC/GA4 data).
- Technical audit of every generated page (script): titles, metas, single H1, canonical in sitemap, JSON-LD parses, internal links resolve, images exist, alt text, og:image. All indexable pages clean; only gaps were missing width/height on the homepage reel cards and press-kit screenshots.
- Lighthouse (mobile, local copy of the site): SEO 100 and accessibility 100 on every page tested (guides 96: one ship-colour label below contrast). Weak spot was LCP: homepage 3.3 s, landing pages 2.6 s (Google's "good" is ≤ 2.5 s).
- Shipped (main 62be1a6, v2-launch cd550b2):
  - Header/footer logo now img/logo-68.webp (3 KB) instead of logo.webp (82 KB, a 560 px image shown at 34 px) on every page. logo.webp stays for the game and reel tools.
  - Hero poster re-encoded 1920 px/101 KB -> 1600 px/56 KB (visually identical behind the hero shade), cache-bust ?v=5, preloaded with fetchpriority=high on the homepage only.
  - Explicit width/height on reel-card and press images (from the files at build time, _PILdim).
  - Result: landing pages LCP 2.6 -> 2.3 s, homepage 3.3 -> 2.9 s, homepage performance 89 -> 95. Tried inlining site.css: only 0.2 s more and it loses caching, not shipped. Turning off the hero video autoplay changed nothing (LCP is the poster, not the video).
- Next speed idea if CrUX shows a problem: a phone-sized poster (the <video> poster can't take srcset, so it needs a CSS/picture swap) and trimming the 64 KB homepage HTML.

## 2026-12-31 (15:30 CST, live request from Sina: "make seo content on ai game dev on the site")
- Shipped /ai-game-development ("How a developer who can't code made a 3D game with AI"): Sina's story from the repo history (first upload 2026-06-08, 600+ commits, 100+ numbered releases in December), the build loop and stack (single-file three.js game, Supabase, Vercel, Capacitor, GitHub Actions), the AI agents that run SEO/videos/outreach/releases, what went wrong, a 10-step "make your own game with AI" guide, Discord CTA, FAQ. Article + BreadcrumbList + FAQPage JSON-LD, sitemap (0.6), llms.txt line, footer link "Made with AI" on every page.
- Targets the "AI game development" / "make a game with AI without coding" cluster; it's also the link target for the Show HN / Indie Hackers / DEV drafts, so it should earn backlinks.
- Not cherry-picked to v2-launch (older 2.8.x line; the story's numbers are about the current game). Next Chrome run: resubmit sitemap.xml in Search Console and request indexing for /ai-game-development.
- Watch: impressions for "ai game development", "make a game with ai", "ai made game" after recrawl. Keep the numbers on the page current (commits, releases) when they change a lot.

## 2026-12-31 (16:30 CST, live request from Sina: "lean heavily into video game guides and how to build games with Claude, with examples of what we did")
- Shipped a guide series, data in tools/claude_guides.py, rendered by site_build.py: hub /build-games-with-claude plus 5 guides: /claude-survivors-like-guide (core loop), /claude-game-balance-guide, /claude-mobile-game-guide (phones, Capacitor, app stores), /claude-game-backend-guide (accounts, saves, anti-cheat, online features), /claude-game-prompts (real requests and results, six rules).
- Each guide has 4 sections, a table of 6-8 real Loot Fleet releases (version, date, the request in plain words, what shipped), next-guide link, FAQ, Article + Breadcrumb + FAQPage JSON-LD, and a not-affiliated-with-Anthropic note. Sitemap, llms.txt, footer link "Build games with Claude"; /ai-game-development links to the hub.
- Targets: "build a game with Claude", "Claude game development", "Claude prompts for game dev", "make a survivors-like", "game balance", "browser game to app store". Watch impressions after recrawl; resubmit sitemap in Search Console on the next Chrome run.
- Keep examples true: only shipped releases, never concept features. Add a new row when a release makes a good example.

## 2027-01-01 (hourly run, 10:45 CST; includes the morning run's data, whose push was refused)
- Data (pulled by the morning run in Chrome; later runs today reuse it). Search Console, 28 days to Dec 30: 9 clicks, 411 impressions, average position 10.3. Last 7 days: 6 clicks, 328 impressions. /chromebook-games has the most clicks (4); homepage 186 impressions at 1.6% CTR; /free-space-games 52 impressions at position 14.9, no clicks. Sitemap resubmitted Jan 1, all 33 URLs read; 18 pages indexed, including /space-rpg-game and /build-games-with-claude. GA4 28 days: 30 organic search sessions, 83% engaged, 6 sessions from AI assistants.
- Catch-up DONE (the morning run's lost work, redone): /free-space-games gets a new section "A plugin-free follow-up to the old Flash space games" and two FAQs ("Is Loot Fleet a Flash game?", "Is it a freeware space game?") for the "space flash games" and "freeware space games" searches. Honest framing: not Flash, built on HTML5/WebGL (three.js), no plugin or emulator; free to play in the browser rather than a freeware download, Pro optional. Title and meta description (159 chars) unchanged, JSON-LD parses (FAQPage now 7 questions), sitemap lastmod 2027-01-01. No new URL, so no sitemap resubmit needed.
- Watch: /free-space-games position vs 14.9 and impressions for "space flash games" / "freeware space games". Don't touch this page's title/meta before 2027-01-08.

## 2027-01-01 (hourly run, 10:40 CST; ran in parallel with the 10:45 entry above)
- Data (Chrome, own pull; matches the entry above). GSC last 7 days (Dec 24-30): 6 clicks / 328 impressions / CTR 1.8% / position 10.8. 28 days: 9 / 411 / 2.2% / 10.3. Top queries, 28 days: "cosmic online game: i can choose my own loot drops" (two spellings, 134 impressions, position 8, homepage; it is the title of a web novel, not a game search, so nothing to target), "shoot em up online" 9 impressions at 13.6, "free space shooter games" 4 at 43, "space games for chromebook" 2 at 6.0. Pages, 7 days: /chromebook-games 3 clicks / 34 / 6.2; / 1 / 130 / 8.1; /bullet-heaven-games 1 / 40 / 6.8; /spaceship-upgrade-game 1 / 16 / 7.2; /free-space-games 0 / 44 / 15.7; /shoot-em-up-games 0 / 29 / 18.0 (was 12.8); /space-shooter-game 0 / 10 / 28.9; /space-battle-game now gets impressions (4, position 31.8).
- Indexing: 18 indexed; not indexed 3 (1 page with redirect; "discovered, not indexed" is only /game and /support). URL inspection says /space-rpg-game, /ai-game-development and /build-games-with-claude are on Google. Sitemap read Jan 1, 33 URLs, success. No indexing problem.
- GA4 Dec 25-31: 248 sessions; Organic Search 28 (82% engaged; 19 in the Dec 21-27 pull), Direct 155, Organic Shopping 32, Email 26, AI Assistant 5. Landing pages: /game 113, / 73, /guides 13, /chromebook-games 4.
- Shipped (main 575e40c, Vercel success, checked live):
  - Pilots (game 2.27-2.28, released today) were nowhere on the site. Guide: new "Pilots" section (#pilots, in the page menu): Pilot Boxes (free daily, weekly missions, level 5, 1M credits), three kinds of bonus (8 stat, 17 weapon, 6 ship class), ten rarities with the real numbers, odds, trade-in costs, portrait shown to other players. Fleet tab text now says five pages and "Ships" instead of "My ships" (renamed in 2.28.1).
  - /space-rpg-game: new section "31 pilots to collect" (links to guides#pilots); pilots added to "What carries over". Body only, title/meta untouched (page is from 12-31).
  - /chromebook-games: heading "What you play" is now "A space game for your Chromebook" with a matching first sentence, because "space games for chromebook" / "space games school chromebook" are what bring this page its clicks. Title/meta untouched.
  - A Flash FAQ I had drafted for /browser-games-no-download was dropped before pushing: the 10:45 run put that intent on /free-space-games.
- v2-launch: nothing ported. 2.8.x has no pilots, and its Chromebook page has no "What you play" section.
- Note: two scheduled runs overlapped this hour (this one and session ...BvkgUj5XQQKZBkGxy). The 45-minute guard can't catch a run that starts before the other one logs; if it keeps happening, one of the two tasks should be switched off.
- Watch: /chromebook-games position (6.2) and the chromebook space queries; /shoot-em-up-games slipping (18.0 last 7 days; leave its title alone, it was expanded 12-28 and linked 12-31, so wait for the recrawl before more edits). Keep pilot numbers in the guide in step with the game (PLV, PLTR, PLO in src/game.src.html).
- Daily report: due on the first run after 13:00 CST.

## 2027-01-01 (hourly run, 11:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (see the 10:40 entry). Only game 2.28.2 (no player-facing content) since the two 10:40/10:45 runs; checked the site's numbers against the source (19 weapons, 21 ships, 18 worlds, 720 systems, 15 rings) and the 2.25-2.26 ship rebuild: copy still accurate. The pages with page-2 positions were all edited in the last four days, so more edits before a recrawl would be churn. Main deploy bd35b9e healthy (Vercel success). Daily report due on the first run after 13:00 CST.

## 2027-01-01 (hourly run, 11:50 CST; ran in parallel with the 11:40 entry above)
- Data: reused today's GSC/GA4 pull (10:40 entry). No Chrome work needed (no new or changed URLs).
- Shipped (main 7b05e63, Vercel success; lootfleet.com is blocked from the run's network, so no live 200 check). Body copy only, no titles/metas touched:
  - Controller support was undocumented anywhere on the site, though the game has it (inputVecRaw in src/game.src.html: left stick steers, button 0 fires the ship skill, button 9 / Start pauses). Guide #controls gets a "Game controller" line; /space-shooter-game gets a sixth FAQ, "Can I play this space shooter with a controller?". Honest limit stated: upgrade cards and menus still need keyboard, mouse or touch. No dedicated "controller support" landing page: support is flight-only, so a page would overclaim.
  - /spaceship-upgrade-game (position 7.2): new section "Put a pilot in the seat" (31 pilots, three kinds of bonus, ten rarities, +2% to +30% and +6% to +90%, Pilot Boxes, trade-ins, links to guides#pilots), a Pilots row in the "Every way to upgrade" table, and pilots in the "carry over" FAQ. Numbers checked against PLV/PLTR/PLO.
- v2-launch 478ba78: controller copy only (2.8.x has the same gamepad code, no pilots).
- Watch: /space-shooter-game position (28.9 last 7 days) and any "controller" / "gamepad" queries; /spaceship-upgrade-game vs 7.2. If the gamepad ever learns to pick upgrade cards, update both texts (and a controller page becomes honest).
- Note: two scheduled runs overlapped again this hour (the 11:40 "no change" entry is the other one).
- Daily report: due on the first run after 13:00 CST.

## 2027-01-01 (hourly run, 12:40 CST)
- Data: reused today's GSC/GA4 pull (10:40 entry). No Chrome work needed (no new or changed URLs).
- Shipped (body copy only, no titles/metas touched): the fact lists still stopped at game 2.26. "31 pilots to collect" (PLP in src/game.src.html has 31) added to the Content row of the homepage "At a glance" table, the press-kit fact sheet and feature list, and so llms.txt (built from the table). Sitemap lastmod for / and /press moved to 2027-01-01.
- v2-launch: nothing ported (2.8.x has no pilots).
- Left alone: the page-2 pages (/free-space-games, /shoot-em-up-games, /space-shooter-game) were all edited in the last four days; wait for the recrawl. The /game noscript list (tools/build_game.py) does not name pilots yet; add it with the next game build rather than rebuilding game.html for copy alone.
- Daily report: due on the first run after 13:00 CST.

## 2027-01-01 (hourly run, 12:55 CST; ran in parallel with the 12:40 entry above)
- Data: reused today's GSC/GA4 pull (10:40 entry). Chrome used only to resubmit sitemap.xml in Search Console after the deploy (account sinaazmoudeh86@gmail.com checked; "Sitemap submitted successfully", 34 URLs once read). Vercel deploy success for the site commit; lootfleet.com is blocked from the run's network, so no live 200 check.
- Shipped (main 98cd160): new landing page /3d-browser-game, primary "3D browser game", secondary "WebGL game" / "three.js game". No page owned the technology angle: /browser-games-no-download owns "no download", / owns "3D space shooter". WebSearch: the "3D browser games" head SERP is portals and itch.io tag pages (long shot), but "three.js space shooter/game" results are single indie projects, which a one-game page can join.
  - Seven sections, six FAQs, ~1,050 words, title 67 chars, meta 147; WebPage + BreadcrumbList + FAQPage JSON-LD parse; sitemap (34 URLs), llms.txt, footer and "More ways to play" on every page. In-copy links in: /browser-games-no-download ("Real 3D in a browser tab") and /space-shooter-game ("A real 3D space shooter"), body only.
  - Every claim checked in src/game.src.html: three.js WebGLRenderer with a perspective follow camera (Close/Normal/Wide), fog, bloom (UnrealBloomPass); 21 hangar ships as glTF models, ships/lo.bin low-detail pack first and full models swapped in; Graphics Auto steps quality down from measured frame rate (GFX.tick), Low = lower resolution and fewer enemies (GFX.cap); WebGL context loss pauses, saves and resumes (GLX); galaxy map pans, zooms and turns; guest play. No frame-rate or device promises.
- v2-launch (862e9b1): same page without the low-detail pack and context-recovery text (neither is in 2.8.1) and with "iPhone app" only.
- Watch: indexing of /3d-browser-game; impressions for "3d browser game", "webgl game(s)", "three.js game". Don't touch its title/meta before 2027-01-08. Keep the Graphics text in step with GFX if the settings change.
- Note: two scheduled runs overlapped for the third hour running (the 12:40 entry is the other one; it pushed while this run was building, and the rebase was clean after a rebuild). One of the two tasks should be switched off.
- Daily report: due on the first run after 13:00 CST.

## 2027-01-01 (13:30 CST, live request from Sina: "a landing page for each of the top 20 PC gaming search terms, CTA to register, and a ship offer with a 2-minute countdown")
- Shipped 20 landing pages for broad PC / general gaming searches, data in tools/pc_lands.py, rendered by site_build.py (pc_land_html): /pc-games (hub, lists the rest), /free-pc-games, /online-games, /free-online-games, /free-games, /free-to-play-games, /shooting-games, /action-games, /arcade-games, /multiplayer-games, /single-player-games, /low-end-pc-games, /laptop-games, /games-to-play-when-bored, /indie-games, /sci-fi-games, /html5-games, /cross-platform-games, /casual-games, /pvp-games.
  - Terms chosen by judgement (no keyword-volume tool in this run): the biggest generic PC/gaming searches the game honestly fits. Left out because the game does not fit: FPS, co-op, 2 player, offline, Steam, "free download", strategy, .io games.
  - Each page: own angle, 4 sections + 4 FAQs (~400 words; hub ~1,100), title <= 70, meta < 160, WebPage + BreadcrumbList (under /pc-games) + FAQPage JSON-LD, sitemap (0.7), llms.txt. Footer links the hub only ("PC game"); the group links to itself through its side menu, and in-copy links go to the existing genre pages. Sitemap now 54 URLs.
  - Sign-up first: the main button is "Create free account" (game.html#signup, data-su=pc-<slug>), "Play first, no account" second, then the Google/Apple/Email row. GA4: cta_click where=pc-<slug>-signup-top|end, signup_from_site where=pc-<slug>.
  - Honesty fixes made while writing: no "no pay-to-win" claim anywhere (the Black Market sells three ships for money; /free-to-play-games and /pvp-games say so, and that Titans are kept out of the Arena); /multiplayer-games says there is no co-op and that AI pilots fill Arena seats; /single-player-games does not promise offline play; /low-end-pc-games promises no frame rate.
- Ship offer (site + game 2.29.4): a corner card on the homepage and every landing page, never a full-screen pop-up (Google penalises those on phones). It appears after 7 s or half a screen of scrolling, counts down 2:00, and offers the Viper corvette (79,500 credits, pilot level 3) for creating an account. The deadline is real: it is stored per device (lf2-offer-end), survives reloads, and once it passes the offer is gone there for 30 days. A sign-up started before it ends writes lf2-offer; the game (enterUser) adds the Viper to an account made within the hour and shows "Welcome gift". Signed-in pilots never see the card. Events: offer_show, offer_close, offer_expired, cta_click where=offer-claim, offer_ship (in game). To change the ship: OFFER_SHIP/_OFFER_V in site_build.py and the 'viper' check in enterUser.
- Not ported to v2-launch: the offer needs the 2.29.4 game code, and several pages name features 2.8.x lacks.
- Risks to watch: 20 broad pages about one game can read as doorway pages if they stay thin, and the head terms are owned by portals, so expect long-tail impressions first. Check in 2 weeks: indexed count for the group, impressions per page; merge or expand the ones with nothing. Watch sign_up and offer_ship vs offer_show in GA4 for the offer's conversion rate. Don't touch these titles/metas before 2027-01-08.
- Deployed (main 2758582, Vercel success; /pc-games checked live in Chrome). sitemap.xml resubmitted in Search Console, 54 URLs discovered.

## 2027-01-01 (hourly run, 13:40 CST, daily report)
- Data: reused today's GSC/GA4 pull (10:40 entry). No Chrome work needed (no new or changed URLs).
- Audit (script over all 34 sitemap pages: title and meta length, canonical, JSON-LD parses). Clean except /claude-game-backend-guide (meta 161 characters; title is 71). The homepage's new video carousel (shipped 13:28 by the site work) carries 10 VideoObject entries that parse and have name, description, thumbnailUrl, uploadDate and embedUrl.
- Shipped (main 5244065, Vercel success; lootfleet.com is blocked from the run's network, so no live 200 check). Body copy only, no titles touched:
  - Guide #pilots: new "crew bay" point for game 2.29.0 (Pilot tab opens on pilot, ship and copilot side by side, ships in live 3D that can be dragged, other players' crews on their profile from the rankings; checked against crewBay/myBay/rkProfile in src/game.src.html).
  - /game noscript list (tools/build_game.py) now names the 31 pilots, the item the 12:40 run left for the next game build. game.html rebuilt at 2.29.3, no LF_BUILD bump, version.json unchanged.
  - /claude-game-backend-guide meta description 161 -> 155 characters (length fix only, same meaning; title left alone until 2027-01-07).
- v2-launch: nothing ported (2.8.x has no pilots, crew bay or guide series).
- Daily report: push notification requested by this run at about 13:50 CST (numbers vs the 12-28 pull and the baseline, the last 24 hours of work, what is next). Later runs today should not send another.
- Watch: same as the entries above. Fresh GSC/GA4 pull due on tomorrow's first Chrome run; check /3d-browser-game indexing then.

## 2027-01-01 (hourly run, 14:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. Audit script over all 54 sitemap pages, including the 20 PC pages from 13:30 (title and meta length, canonical, one h1, JSON-LD parses, no duplicate titles or metas, inbound links): clean except /terms meta (166 characters) and the known 71-character title on /claude-game-backend-guide (leave until 2027-01-07). Homepage hero video checked after commit 9c0568c: preload="none", poster preloaded, so no page-speed cost. Every ranking page and all new pages were edited or created in the last four days, so more edits now would be churn. Main deploy fa00a03 healthy (Vercel success).

## 2027-01-01 (hourly run, 15:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. No commits on main since the 14:40 entry, so its audit of all 54 pages still stands; every ranking page and every new page was edited or created in the last four days, so further edits before a recrawl would be churn. Main deploy 5bfff21 healthy (Vercel success). Next useful step: tomorrow's fresh GSC/GA4 pull (check /3d-browser-game and the 20 PC pages for indexing).

## 2027-01-01 (hourly run, 16:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. No commits on main since the 15:40 entry, so the 14:40 audit of all 54 pages still stands and nothing new is worth editing before a recrawl. Main deploy f3dd2cf healthy (Vercel success). Next useful step unchanged: tomorrow's fresh GSC/GA4 pull (indexing of /3d-browser-game and the 20 PC pages).

## 2027-01-01 (hourly run, 17:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. Only commit on main since the 16:40 entry is a reel log (7a1272b, no site pages touched), so the 14:40 audit of all 54 pages still stands and further edits before a recrawl would be churn. Main deploy 7a1272b healthy (Vercel success). Next useful step unchanged: tomorrow's fresh GSC/GA4 pull (indexing of /3d-browser-game and the 20 PC pages).

## 2027-01-01 (hourly run, 18:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. Only commit on main since the 17:40 entry is a reel log (72071ba, no site pages touched), so the 14:40 audit of all 54 pages still stands and further edits before a recrawl would be churn. Main deploy 72071ba healthy (Vercel success). Next useful step unchanged: tomorrow's fresh GSC/GA4 pull (indexing of /3d-browser-game and the 20 PC pages).

## 2027-01-01 (hourly run, 19:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. No commits on main since the 18:40 entry, so the 14:40 audit of all 54 pages still stands and further edits before a recrawl would be churn. Main deploy 8157d6e healthy (Vercel success). Next useful step unchanged: tomorrow's fresh GSC/GA4 pull (indexing of /3d-browser-game and the 20 PC pages).

## 2027-01-01 (hourly run, 20:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. Only commit on main since the 19:40 entry is a reel log (039dd4e, no site pages touched), so the 14:40 audit of all 54 pages still stands and further edits before a recrawl would be churn. Main deploy 039dd4e healthy (Vercel success). Next useful step unchanged: tomorrow's fresh GSC/GA4 pull (indexing of /3d-browser-game and the 20 PC pages).

## 2027-01-01 (hourly run, 21:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. Only commit on main since the 20:40 entry is a reel log (f5aadc8, no site pages touched), so the 14:40 audit of all 54 pages still stands and further edits before a recrawl would be churn. Main deploy f5aadc8 healthy (Vercel success). Next useful step unchanged: tomorrow's fresh GSC/GA4 pull (indexing of /3d-browser-game and the 20 PC pages).

## 2027-01-01 (hourly run, 22:40 CST)
- Data: reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. No Chrome work needed (no new or changed URLs).
- Shipped (accuracy fix, body copy only, no titles or metas touched): game 2.29.6 (45cbbc5) folded the Titans page into the Shipyard, so the guide's #ships text was wrong. It now says the Fleet tab has four pages (Ships, Pilots, Shipyard with the Titans as its last section, Market); checked against the Fleet tab code and titanRows in src/game.src.html. The rebuild also refreshed the homepage video carousel and its VideoObject data with reel_22 (already in the reel data). Sitemap dates unchanged (/, /guides already 2027-01-01). JSON-LD on both pages parses.
- v2-launch: nothing ported (its guide has no Fleet-pages text).
- Watch: unchanged. Next useful step: tomorrow's fresh GSC/GA4 pull (indexing of /3d-browser-game and the 20 PC pages).

## 2027-01-01 (hourly run, 23:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (10:40 entry); daily report already sent at 13:50. No commits on main since the 22:40 entry, so the 14:40 audit of all 54 pages plus the 22:40 guide fix still stand, and further edits before a recrawl would be churn. Main deploy b3ffe5c healthy (Vercel success). Next useful step unchanged: the first run of 2027-01-02 with Chrome takes a fresh GSC/GA4 pull (indexing of /3d-browser-game and the 20 PC pages).

## 2027-01-02 (hourly run, 00:40 CST; today's data pull)
- Data (Chrome, fresh pull; later runs today reuse it). GSC last 7 days (Dec 25-31): 6 clicks / 313 impressions / CTR 1.9% / position 11.2. 28 days: 10 / 444 / 2.3% / 10.2 (yesterday 9 / 411 / 10.3). Pages, 7 days: / 2 clicks / 122 / 8.1; /chromebook-games 2 / 29 / 6.7; /bullet-heaven-games 1 / 35 / 6.5; /spaceship-upgrade-game 1 / 22 / 7.0 (impressions up from 16); /free-space-games 0 / 42 / 16.4; /shoot-em-up-games 0 / 26 / 19.3; /space-shooter-game 0 / 9 / 32.0; /games-like-vampire-survivors 0 / 7 / 10.1; /spaceship-games 0 / 7 / 11.9; /galaxy-conquest-game 0 / 5 / 15.2. 30 pages with impressions. Queries, 7 days (33): the web-novel title (two spellings, 93 impressions, 1 click), "shoot em up online" 9 at 13.6, "free space shooter games" 4 at 43, "space flash games" 2 at 28 (the query the 01-01 Flash section on /free-space-games is for; data predates that edit), "free spaceship games" 2 at 35, "space battle game" 2 at 25, "shoot em up games online" 1 at 3.0, "space games for chromebook" 1 at 1.0.
- Indexing: 18 indexed, 3 not indexed (1 page with redirect, 2 discovered but not indexed), same as yesterday; no new problem. The report has not yet caught up with /3d-browser-game or the 20 PC pages. Sitemap: read Jan 1, success, 54 pages discovered.
- GA4, 28 days to Jan 1: 463 sessions; Organic Search 38 (84% engaged; 30 in yesterday's pull), Direct 334, Organic Shopping 41, Email 35, AI Assistant 6, Referral 1. Landing pages: /game 198, / 130, /guides 26, /space-survivors 7, /chromebook-games 4, /galaxy-conquest-game 4.
- No change shipped. Every page with impressions was edited in the last five days and the data above still predates most of those edits, so another edit now would be churn, not improvement. Known leftover: /terms meta is 166 characters (legal page, no search value; not worth a deploy alone, fold into the next site build). Main deploy 35344cf healthy (Vercel success).
- Watch: /shoot-em-up-games (19.3, still sliding; first candidate for a title/meta test once its 12-28 expansion has been recrawled, not before 01-04); /free-space-games (16.4) after the Flash section; indexing of /3d-browser-game and the PC group.
- Daily report: due on the first run after 13:00 CST today.

## 2027-01-02 (hourly run, 01:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since that entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy c9da243 healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 02:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 01:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy 586dcea healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 03:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 02:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy bf704af healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 04:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 03:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy cd0cf16 healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 05:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 04:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy dafd0d6 healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 06:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 05:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy 3de26f8 healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 07:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 06:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy 087a88e healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 08:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 07:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy a02c477 healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 09:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). Only commits on main since the 08:40 entry are app release notes and the release log (d8a02ff, a1239c0; no site pages touched), so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy a1239c0 healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 10:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 09:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy 1e3ac07 healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 11:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). No commits on main since the 10:40 entry, so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy 5a9f428 healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST.

## 2027-01-02 (hourly run, 12:40 CST)
- No change shipped. Reused today's GSC/GA4 pull (00:40 entry). Only commit on main since the 11:40 entry is the reel log (99f014d; no site pages touched), so the 14:40 audit of all 54 pages and the 22:40 guide fix still stand; every page with impressions was edited in the last five days and the data predates most of those edits, so further edits before a recrawl would be churn. Main deploy 99f014d healthy (Vercel success). Next: /shoot-em-up-games title/meta test not before 01-04; daily report on the first run after 13:00 CST (this run started at 12:40, so the next one sends it).
