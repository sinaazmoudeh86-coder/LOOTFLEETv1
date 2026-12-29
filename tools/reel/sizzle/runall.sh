cd /home/claude/siz
F=$1
for x in horde:3.6 auto:2.6 cards:3.0 fleet:3.0 loot:2.4 copilot:2.6 galaxy:2.6 siege:3.4 boss:3.4; do s=${x%%:*}; d=${x##*:}; [ -e done_$F-$s ] && continue; python3 cap.py $F $s $d 2>&1 | grep -v setup | tail -3 && touch done_$F-$s; done; echo ALLDONE $F
