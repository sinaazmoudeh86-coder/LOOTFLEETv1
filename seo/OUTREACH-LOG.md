# Loot Fleet: outreach log

One section per run. Status words: DONE, DRAFT, AWAITING APPROVAL, APPROVED by Sina (with exact text), BLOCKED (captcha/password), SKIPPED.
Rules: no "unblocked" keywords, no posting/emailing without Sina's approval, no secrets in this file. Referrer checks use GA4 property 571157020 only.

## Coverage so far
| Place | Status | Link |
|---|---|---|
| itch.io | DONE (live, 2026-12-21) | https://lootfleet.itch.io/loot-fleet |
| CrazyGames | Account made; submissions reopen 2027-01-10 | - |
| Poki | SKIPPED (7-year web exclusivity) | - |
| Newgrounds | AWAITING APPROVAL (2026-12-22) | - |
| Game Jolt | DRAFT copy ready; account not made yet (2026-12-22) | - |
| Hacker News (Show HN) | AWAITING APPROVAL (2026-12-22) | - |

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
