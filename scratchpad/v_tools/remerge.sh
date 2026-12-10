#!/bin/bash
# independent 3-way merge of each file both sides changed, compared with the merged tree
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
B=$S/alive3/base/live
T=/home/user/kyoko-agent/taylor/live
M=$S/merge_a3/live
A=$S/alive3/live
OUT=$S/v_remerge
mkdir -p "$OUT"
grep -E '^(TA|\.A|T\.) m=new ' $S/v_status.txt | awk '{print $3}' | while read f; do
  safe=$(echo "$f" | sed 's#^\./##; s#/#__#g')
  cp "$T/$f" "$OUT/$safe.ours"
  cp "$B/$f" "$OUT/$safe.base"
  cp "$A/$f" "$OUT/$safe.theirs"
  git merge-file -p -L taylor -L base -L alive3 "$OUT/$safe.ours" "$OUT/$safe.base" "$OUT/$safe.theirs" > "$OUT/$safe.expected"
  rc=$?
  if cmp -s "$OUT/$safe.expected" "$M/$f"; then same=SAME; else same=DIFFERS; fi
  nd=$(diff "$OUT/$safe.expected" "$M/$f" | grep -c '^[<>]')
  echo "$f conflicts=$rc merged_vs_auto=$same difflines=$nd"
done
