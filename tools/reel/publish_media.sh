#!/bin/sh
# Put reels on the reel-media branch and print their public addresses. The branch keeps the newest 12 files and no history.
#   tools/reel/publish_media.sh reel_N.mp4 [reel_N-small.mp4 ...]
set -e
here=$(cd "$(dirname "$0")" && pwd); remote=$(git -C "$here" remote get-url origin); t=$(mktemp -d); k=$(mktemp -d)
git clone -q --depth 1 -b reel-media "$remote" "$k/old" 2>/dev/null || mkdir -p "$k/old"
cd "$t"; git init -q -b reel-media
printf '{"git":{"deploymentEnabled":false}}\n' > vercel.json
printf 'Video files for Facebook Reels and YouTube Shorts. History is overwritten on purpose.\n' > README.md
cp "$k"/old/*.mp4 . 2>/dev/null || true
for f in "$@"; do case "$f" in /*) cp "$f" .;; *) cp "$OLDPWD/$f" .;; esac; done
ls *.mp4 | sort -V -r | tail -n +13 | xargs -r rm -f
git add -A; git -c user.name="Loot Fleet" -c user.email="game@lootfleet.com" commit -qm "Reel media"
git push -qf "$remote" reel-media 2>/dev/null
for f in "$@"; do echo "https://raw.githubusercontent.com/sinaazmoudeh86-coder/LOOTFLEETv1/reel-media/$(basename "$f")"; done
