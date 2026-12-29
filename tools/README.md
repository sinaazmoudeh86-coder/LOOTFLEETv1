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
