# Loot Fleet: outreach log

One section per run. Status words: DONE, DRAFT, AWAITING APPROVAL, APPROVED by Sina (with exact text), BLOCKED (captcha/password), SKIPPED.
Rules: no "unblocked" keywords, no secrets in this file. Since 2026-12-23 Sina gave standing approval ("keep going forward without my approval"): runs may post, publish, submit and send outreach emails themselves. They still never accept exclusivity, contracts or payments, never type passwords or solve CAPTCHAs, and email each contact only once. Reddit is still drafted for Sina to post. Referrer checks use GA4 property 571157020 only.

## Coverage so far
| Place | Status | Link |
|---|---|---|
| itch.io | DONE (live, 2026-12-21) | https://lootfleet.itch.io/loot-fleet |
| CrazyGames | Account made; submissions reopen 2027-01-10 | - |
| Poki | SKIPPED (7-year web exclusivity) | - |
| Newgrounds | AWAITING APPROVAL (2026-12-22) | - |
| Game Jolt | DRAFT copy ready; account not made yet (2026-12-22) | - |
| Hacker News (Show HN) | AWAITING APPROVAL (2026-12-22) | - |
| IndieDB | DRAFT copy ready; account not made (2026-12-23) | - |
| AlternativeTo | AWAITING APPROVAL (2026-12-23) | - |
| Lemmy c/indiegamedev | AWAITING APPROVAL (2026-12-23) | - |
| Mastodon #ScreenshotSaturday | AWAITING APPROVAL (2026-12-23) | - |
| Armor Games (email pitch) | APPROVED by Sina 2026-12-23; not sent yet (needs Gmail/browser) | - |
| Reddit r/WebGames | APPROVED by Sina 2026-12-23; Sina posts himself | - |
| itch.io Community: Devlogs board | APPROVED by Sina 2026-12-23; not posted yet (needs browser) | - |
| Y8 | DRAFT: terms not verified, no account (2026-12-23 run 2) | - |

---

## 2026-12-22 (run 1)

Setup: created this log. Built the portal zip (`python3 tools/build_portal.py itch` → `dist/lootfleet-itch.zip`, 1.64 MB, `index.html` at the zip root, so it also works for Newgrounds and Game Jolt).

Browser: this run had no browser tools (cloud run, not linked to Sina's computer), so no accounts were made and Gmail was not touched. GA4 referrers: not checked this run (no GA4 access in this session).

### 1. Newgrounds — AWAITING APPROVAL
- Why: big HTML5 portal with its own player community and a "judgment" vote; accepts HTML5 zips with index.html at root (https://www.newgrounds.com/wiki/help-information/content-submission/games-and-movies).
- Important: Newgrounds has no draft state. A submission goes live immediately and enters public voting, so creating the listing *is* publishing. Needs Sina's go-ahead. Max 2 submissions/day.
- Plan once approved: sign up (Google/email rafeekiwins@gmail.com, username "lootfleet" if free) → Upload → Game → HTML5 zip `dist/lootfleet-itch.zip` → 1280×720, allow fullscreen, mobile friendly → icon from `portal-kit/cg-cover-800x800.jpg`, screenshots `portal-kit/shot-*.png`.
- Rating: Everyone/Teen-safe (sci-fi ship combat, no gore, no chat). Genre: Action - Shooter - Multi-directional. Tags: space, shooter, survivors-like, roguelite, neon, 3d, upgrade, boss.
- Exact listing text:

> **Title:** Loot Fleet
>
> **Short description:** Steer a neon starfighter through swarms. Your guns fire on their own; you pick the upgrades. Survive 2 minutes, then beat the boss.
>
> **Description:**
> Loot Fleet is a 3D survivors-like space shooter. You only steer. Your weapons aim and fire automatically while enemy swarms close in from every side.
>
> Each level-up gives you a choice of upgrade cards. Stack weapons, crits, shields and drones until whole waves melt. Survive the timer, beat the sector boss, and bring the loot home.
>
> - 21 ships, each with its own skill
> - 19 weapons and 10 loot tiers
> - 18-world campaign with bosses
> - Galaxy map to take from AI factions
> - Daily missions and an idle auto-farm
>
> Controls: WASD / arrow keys to move (or drag on touch), Space for your ship skill, Esc / P to pause.
>
> Saves stay in your browser. The full version with cloud saves is at https://lootfleet.com, and it's also on iPhone.
>
> Made by one developer. Feedback on balance and difficulty is very welcome in the comments.

### 2. Game Jolt — DRAFT (account not made)
- Why: indie portal with HTML5 hosting, a devlog feed and community channels; games can be kept unpublished while the page is built.
- Next run with a browser: sign in with Google (rafeekiwins@gmail.com), Add Game → keep it unpublished → upload `dist/lootfleet-itch.zip` as an HTML build (main file index.html, 1280×720), thumbnail `portal-kit/itch-cover-630x500.jpg`, header from `portal-kit/cg-cover-1920x1080.jpg`, screenshots `portal-kit/shot-*.png`. Maturity: "Teen-ish / mild sci-fi violence". Tags: #shooter #space #roguelite #survivors #neon #3d. Do not publish; mark AWAITING APPROVAL.
- Listing copy: same title/description as Newgrounds above, minus the last line.
- Launch devlog post (AWAITING APPROVAL once page exists):

> **Loot Fleet is on Game Jolt**
> A neon 3D survivors-like: you steer, your guns shoot themselves, and every level-up is a pick between upgrade cards. Runs are about 2 minutes plus a boss. 21 ships, 19 weapons, an 18-world campaign. It runs right here in the browser, no install. I'd love to hear which ship or build carried you, and where the difficulty felt off.

### 3. Hacker News, Show HN — AWAITING APPROVAL (Sina posts from his own HN account)
- Rules checked (https://news.ycombinator.com/showhn.html): must be playable without signups (it is: guest play works), made by the poster, who must be around to answer comments; title starts "Show HN"; never ask friends to upvote. Post on a weekday morning US time when Sina can reply for a few hours.
- Exact text:

> **Title:** Show HN: Loot Fleet – a 3D survivors-like space shooter that runs in the browser
>
> **URL:** https://lootfleet.com
>
> **Text:**
> I've been building Loot Fleet, a neon 3D space shooter in the Vampire Survivors style: you only steer, your weapons aim and fire on their own, and each level-up is a choice between upgrade cards. A run is about two minutes and ends with a boss.
>
> It runs in the browser with no signup (guest saves stay local; an optional account adds cloud saves), and there's an iPhone build from the same codebase.
>
> Some things I ran into that might interest people here: keeping hundreds of enemies, bullets and bloom at a steady frame rate on phones; iOS Safari flicker and stalls that I ended up fixing by skipping MSAA and capping the render resolution on mobile; and balancing 19 weapons so no single build trivialises the campaign.
>
> I'd really like feedback on performance on your device and on whether the first few minutes explain themselves.

(Sina: check the tech details are accurate in your own words before posting; HN readers will ask follow-ups.)

### Blocked on CAPTCHA/password
- None hit this run (no browser).

---

## 2026-12-23 (run 1, extra places at Sina's request: "more")

Still no browser in this session, so these are drafts only. Nothing posted or submitted.

### 4. IndieDB — DRAFT (account not made)
- Why: long-running indie profile site (news posts, image gallery, file hosting up to 8 GB) that ranks well in search and gives a backlink (https://www.indiedb.com/how-to). Games appear to go through staff "authorization" before showing publicly; HTML5 embedding is not confirmed, so the profile links out to play.
- Next run with a browser: sign up (rafeekiwins@gmail.com), Add Game → platforms Web + iOS, genre Shooter/Arcade, theme Sci-Fi, players Single, engine "Custom built". Images: `portal-kit/cg-cover-1920x1080.jpg` header, `portal-kit/shot-*.png` gallery. Links: https://lootfleet.com, App Store, itch.io. Stop before any "submit for authorization" button: AWAITING APPROVAL.
- Profile summary text:

> Loot Fleet is a neon 3D survivors-like space shooter you can play free in the browser or on iPhone. You steer; your weapons aim and fire on their own. Every level-up is a choice between upgrade cards, and every run ends with a sector boss.

- Description: same as the Newgrounds description (run 1, item 1), minus the comment-feedback line.

### 5. AlternativeTo — AWAITING APPROVAL (adding the app sends it to their review queue)
- Rules (https://alternativeto.net/faq): developers may add their own app via "Suggest new application"; it waits in an admin review queue, visible only to the submitter until approved; higher bar for web games; English only; **no links in the description**; don't use the profile to advertise. Paid priority review exists; do not pay.
- Fields: Name "Loot Fleet"; platforms Online/Web, iPhone; license Free (with in-app purchases); category Games; tags space-shooter, roguelite, survivors-like, bullet-heaven, browser-game, idle. Suggest as alternative to: Vampire Survivors, 20 Minutes Till Dawn, Brotato (only where genuinely similar). Website field: https://lootfleet.com.
- Exact description:

> Loot Fleet is a 3D space shooter in the survivors-like (bullet heaven) style. You only steer: your weapons aim and fire automatically while enemy swarms close in. Each level-up offers a choice of upgrade cards, so weapons, crits, shields and drones stack into a build. Runs last about two minutes and end with a boss fight.
>
> Includes 21 ships with their own skills, 19 weapons, 10 loot tiers, an 18-world campaign, a galaxy map to take from AI factions, daily missions and an idle auto-farm. Plays in the browser with no install or signup; also available on iPhone.

### 6. Lemmy, c/indiegamedev@lemmy.world — AWAITING APPROVAL (Sina posts himself)
- Rules (https://old.lemmy.sdf.org/c/indiegamedev@lemmy.world): "Sharing your work is encouraged, but don't treat this place as an ad space." Developer-focused, so lead with a dev lesson, not an ad. Small community (~57 readers); low effort, low risk. games@lemmy.world rules could not be read (bot block); skip it until checked.
- Exact post:

> **Title:** Fixing flicker and stalls on iOS Safari in my WebGL survivors-like
>
> **Body:**
> I'm making Loot Fleet, a neon 3D survivors-like space shooter that runs in the browser (and on iPhone from the same code). The latest update had a nasty problem: on iPhones and iPads the screen would flicker and sometimes stall for a second during big fights.
>
> What fixed it for me: skipping MSAA on phones and tablets and capping the render resolution there, while desktop keeps the sharper settings. Fights with hundreds of enemies, bullets and bloom now hold steady on the devices I tested.
>
> Has anyone else found a cleaner way to handle mobile WebGL limits than device detection? Happy to answer questions about the setup.
>
> If you want to see it running: https://lootfleet.com

(Sina: adjust the technical details to match what you actually did.)

### 7. Mastodon (#gamedev / #indiegames / #ScreenshotSaturday) — AWAITING APPROVAL (Sina posts from his own account)
- No account exists for Loot Fleet yet. Suggest Sina posts from a personal or game account on mastodon.gamedev.place (gamedev-focused instance). Attach `portal-kit/shot-boss.png` and `portal-kit/shot-combat.png` with alt text. Best on a Saturday for #ScreenshotSaturday.
- Exact post:

> A sector boss in Loot Fleet, my neon 3D survivors-like. You only steer; your guns fire on their own and every level-up is a pick between upgrade cards. Free in the browser: https://lootfleet.com
>
> #ScreenshotSaturday #gamedev #indiegames #webgl

- Alt text (boss shot): "A small glowing starfighter surrounded by a ring of neon enemy ships, facing a large boss vessel in the centre of a dark arena."
- Alt text (combat shot): "Top-down view of a neon ship firing tracer shots into a swarm of enemies, with an XP bar and timer at the top of the screen."
(Check the alt text matches the actual screenshots.)

---

## 2026-12-23 (run 2, scheduled 13:44 UTC)

No browser tools in this cloud run, so no accounts were made and Gmail was not touched. GA4 referrers (property 571157020): not checked; there's no GA4 access in this session. Game Jolt and IndieDB accounts are still waiting for a run with a browser.

### 8. Armor Games: SENT 2026-12-24 from rafeekiwins@gmail.com (approved text, unchanged). Watch for reply; ask terms before agreeing to anything.
- How it works (https://developers.armorgames.com/docs/introduction/overview): there's no self-serve upload. You email mygame@armorgames.com with the game and how to play it. HTML5 only. Their deals are paid branding (Armor Games logo and links in the game) or a "timed site exclusivity" deal. The page doesn't give amounts or how long exclusivity lasts.
- Watch out: don't accept exclusivity or "brand all future versions" terms that would conflict with lootfleet.com, the iPhone app or the CrazyGames plans. Ask for terms first.
- Exact email:

> **To:** mygame@armorgames.com
> **Subject:** Loot Fleet: a neon 3D survivors-like (HTML5) for Armor Games
>
> Hi Armor Games team,
>
> I'm Sina, the solo developer of Loot Fleet, a 3D space shooter in the survivors-like style. You only steer. Your weapons aim and fire on their own, each level-up is a pick between upgrade cards, and a run lasts about two minutes and ends with a sector boss.
>
> - Play it now (no signup): https://lootfleet.com
> - Portal build on itch.io: https://lootfleet.itch.io/loot-fleet
> - HTML5 zip with index.html at the root, about 1.7 MB, runs at 1280×720 and on mobile browsers
> - 21 ships, 19 weapons, 10 loot tiers, an 18-world campaign, a galaxy map and daily missions
>
> I'd be glad to put it on Armor Games. Could you tell me which options you'd consider (branding or non-exclusive hosting) and what the terms are? The game also lives on my own site and on iPhone, so I can't do long web exclusivity, but I'm happy to add your branding and links in the Armor Games build.
>
> Sorry, no pet photos on hand, but there are plenty of space cats in my head.
>
> Thanks for your time,
> Sina

### 9. Reddit r/WebGames: APPROVED by Sina (2026-12-23, exact text below). Sina posts it himself; the browser can't reach Reddit.
- Rules (read from a Redlib mirror of the wiki, https://axebps-redlib.hf.space/r/WebGames/wiki/index, so wording may differ from the live wiki): it must be playable in the browser with no download (ok). No more than one form of verification (ok, guest play works). The title must start with the game's name, with an optional [TAG] before it. Personal sites with only your own games can post at most once a week. The same game can't be reposted within 3 months. No referral links. itch.io is on their whitelist, but lootfleet.com may need mod approval.
- Link: https://lootfleet.com (or the itch.io page if a lootfleet.com post gets held). After posting, add flair [ARC] and control flair [KEYB]. Stick around to reply to comments.
- Exact title: `Loot Fleet - a neon 3D survivors-like space shooter: you steer, your guns fire themselves, pick upgrades, beat the boss`
- Exact first comment (posted by Sina right after the link):

> I'm the dev. Quick rundown: WASD or arrows to move (drag on mobile), Space for your ship's skill. Weapons fire automatically, so every level-up is about choosing the build. A run is about 2 minutes and ends with a boss. No signup needed; saves stay in your browser. I'd love to hear which ship or weapon combo carried you and where the difficulty felt off.

### 10. itch.io Community, Devlogs board: APPROVED by Sina (2026-12-23, exact text below). BLOCKED 2026-12-24: Windows Chrome not logged into itch (GitHub sign-in needs Sina's password). Post from the "lootfleet" itch account in the next run with a browser, with the two screenshots.
- Rules (https://itch.io/board/10021/devlogs): the board is for sharing progress, "not a place for advertising a completed product". No dumping links and leaving. Start a topic you intend to keep updating. Screenshots are required. Low-effort posts get removed. So this has to be a real ongoing devlog: one topic, updated with each patch.
- Attach `portal-kit/shot-combat.png` and `portal-kit/shot-hangar.png` inline.
- Exact topic:

> **Title:** Loot Fleet devlog: a neon 3D survivors-like running in the browser and on iPhone
>
> **Body:**
> Hi! I'm Sina, and I'm building Loot Fleet solo. It's a 3D space shooter where you only steer: weapons aim and fire on their own, and every level-up is a choice between upgrade cards. Runs are short (about 2 minutes plus a boss), and the meta side has 21 ships, 19 weapons, an 18-world campaign and a galaxy map you take from AI factions.
>
> [screenshot: combat]
>
> **What I'm working on now**
> - Keeping hundreds of enemies, bullets and bloom smooth on phones. On iOS Safari I had flicker and stalls in big fights, and the fix was dropping MSAA and capping render resolution on mobile.
> - Balancing weapons so no single build trivialises the campaign.
> - Getting it onto more web portals; it's playable here on itch: https://lootfleet.itch.io/loot-fleet
>
> [screenshot: hangar]
>
> I'll post an update here with each patch: what changed, what broke, and what I learned. Questions about the tech or design are welcome, and so is blunt feedback on the first few minutes.

(Sina: only approve if you're willing to add an update to this thread now and then; one-off posts get removed.)

### 11. Y8: DRAFT (terms not verified, no account)
- The old revshare page now redirects to https://developer.y8.com/. I couldn't read the upload, revenue share or exclusivity terms this run. Next run with a browser: read developer.y8.com, check for exclusivity and whether a link to lootfleet.com is allowed. If it's non-exclusive with a draft or unlisted upload, sign up with Google (rafeekiwins@gmail.com), upload `dist/lootfleet-itch.zip`, and use the Newgrounds description (run 1, item 1). Stop before "submit for review".

### Blocked on CAPTCHA/password
- None hit (no browser this run).

- 2026-12-23 follow-up: Sina replied "approved" to items 8-10. Not executed in this session (no Gmail or browser tools); the next browser run should send/post them unchanged.
