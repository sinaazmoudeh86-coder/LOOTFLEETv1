# Building lootfleet.com

The repo root is the deployed site (Vercel project `lootflee-tv1`, pushes to `main` deploy automatically).

- Game source: `src/game.src.html` → `python3 tools/build_game.py` writes `game.html` and `version.json`.
  Bump `const LF_BUILD='x.y.z'` in the source for every game change: browsers on an older build get a
  60-second "update" countdown and reload themselves.
- Marketing site + landing pages + sitemap: `python3 tools/site_build.py` (needs Pillow) writes all
  `*.html`, `sitemap.xml`, `robots.txt` and `llms.txt` at the repo root. Landing pages live in the `LANDS` list.
  New landing pages also go in the footer `<nav aria-label="Footer">` line.
  Sitemap `<lastmod>` only moves when a page's HTML changes: hashes and dates live in `tools/lastmod.json`
  (commit it with the build).
- iOS/Android apps copy the repo-root `game.html` at build time (`app/scripts/build-www.mjs`).

Always build, check the output, then commit both the source and the generated files.
## Theme hooks
The engine reads optional `window.LF_THEME` hooks (data, sect, buildShip, enemies, bosses, scene, noArena, tracerLen/tracerW, enemyBright) so a themed sibling game can reuse it. With no theme loaded, Loot Fleet runs unchanged. Theme packs are kept outside this public repo.

## Patch pop-up (standing request from Sina, 2026-12-27)
Every game update that players can notice ships with a "What's new" pop-up. It opens once per pilot, right after the daily (Pro) pop-up is closed.
Edit `const PATCH` in `src/game.src.html`: new `id`, `ver`, `date`, the button in `go`, and the `slides`. Explain each new feature in one slide with a
picture or an infographic (reuse `pnStep`, `pnBar`, `.pnF`, `.pnSt`, `.pnT`, `.pnO`, `.pnL`), show the pilot's own progress where it helps, and end with a
"Changes" slide for prices, balance and fixes. Small fixes on the same day: keep the id and add them to that slide. Test: `t_patch.py`.
