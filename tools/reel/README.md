# Loot Fleet reels

Makes vertical 1080x1920 gameplay Reels from the real game, then posts them.

1. `python3 tools/build_game.py` (so game.html is current)
2. `python3 tools/reel/capture.py /tmp/reelN --ship razor --tier 3 --secs 12 --warm 1.5 --scene horde --weap arc:5,missile:4,cluster:3,flak:3`
   (about 2 s per frame on a 2-core box: 12 s of video ≈ 12-14 min; run it in the background)
3. `python3 tools/reel/compose.py /tmp/reelN /home/claude/lootfleetv1/reel_N.mp4 --hook "..." --kicker "..."`
   Output stays under ~3.6 MB so the browser upload tool accepts it. Keep the mp4 under /home/claude (not /tmp) for uploading.
4. Post on Facebook as the LootFleet.com page: facebook.com/reels/create → upload to the hidden file input → caption → Next → Post.
5. Append to log.json and commit (only log.json/plan.json; never commit mp4s).

plan.json holds the scene rotation.
