#!/bin/sh
# Put one mp4 on the reel-media branch (overwritten every time) and print its public address.
#   tools/reel/publish_media.sh path/to/reel_N.mp4
set -e
f=$(realpath "$1"); n=$(basename "$f"); remote=$(git -C "$(dirname "$0")" remote get-url origin)
t=$(mktemp -d); cd "$t"; git init -q -b reel-media
printf '{"git":{"deploymentEnabled":false}}\n' > vercel.json
printf 'Video files for the Facebook Page. Posted by the fb-post function. History is overwritten on purpose.\n' > README.md
cp "$f" .; git add -A
git -c user.name="Loot Fleet" -c user.email="game@lootfleet.com" commit -qm "Reel media: $n"
git push -qf "$remote" reel-media 2>/dev/null
echo "https://raw.githubusercontent.com/sinaazmoudeh86-coder/LOOTFLEETv1/reel-media/$n"
