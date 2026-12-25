# Loot Fleet reels

Makes vertical 1080x1920 gameplay Reels from the real game, then posts them.

1. `python3 tools/build_game.py` (so game.html is current)
2. `python3 tools/reel/capture.py /tmp/reelN --ship razor --tier 3 --secs 12 --warm 1.5 --scene horde --weap arc:5,missile:4,cluster:3,flak:3`
   (about 2 s per frame on a 2-core box: 12 s of video ≈ 12-14 min; run it in the background)
3. `python3 tools/reel/compose.py /tmp/reelN /home/claude/lootfleetv1/reel_N.mp4 --hook "..." --kicker "..."`
   Default encode is ~3.2 Mbps (~6 MB); `--hq` ~8 Mbps (~12 MB) is sharpest. Only if Facebook/the upload tool rejects the file for size, re-compose with `--small` (old ~3 MB cap, visibly blocky) and note it in PLAYBOOK. Keep the mp4 under /home/claude (not /tmp) for uploading.
4. Post on Facebook as the LootFleet.com page: facebook.com/reels/create → upload to the hidden file input → caption → Next → Post.
   compose.py also writes the homepage thumbnail `img/fb/reel_N.webp` (540x960, ~40 KB).
5. After posting, copy the reel's link (Share → Copy link, or the reel's address, e.g. https://www.facebook.com/reel/123…)
   and append to log.json with `"url"` and `"thumb": "img/fb/reel_N.webp"` next to the hook/kicker/ship.
6. `python3 tools/site_build.py` (the homepage "Watch the fleet in action" carousel is built from log.json, newest
   first), then commit log.json, plan.json, img/fb/reel_N.webp and the rebuilt index.html. Never commit mp4s.

Homepage carousel: built from log.json at build time; on top of that, the page asks the `fb-feed` Supabase edge
function for the Page's live posts and reels and shows them first. That part turns on when the edge function has the
secrets FB_PAGE_ID and FB_PAGE_TOKEN (a long-lived Page token with pages_read_engagement); until then it returns
nothing and the built-in cards stay.

plan.json holds the scene rotation.
