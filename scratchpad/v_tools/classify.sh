#!/bin/bash
# classify each file: T = taylor differs from base, A = alive3 differs from base
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
B=$S/alive3/base/live
T=/home/user/kyoko-agent/taylor/live
M=$S/merge_a3/live
A=$S/alive3/live
h() {
  if [ -e "$1" ]; then sha256sum "$1" | cut -c1-12; else echo "------------"; fi
}
sort -u $S/v_m.txt $S/v_b.txt $S/v_a.txt $S/v_t.txt | while read f; do
  b=$(h "$B/$f"); t=$(h "$T/$f"); a=$(h "$A/$f"); m=$(h "$M/$f")
  if [ "$b" = "$t" ] && [ "$b" = "$a" ] && [ "$b" = "$m" ]; then continue; fi
  tb=.; [ "$t" = "$b" ] || tb=T
  ab=.; [ "$a" = "$b" ] || ab=A
  if [ "$m" = "$t" ] && [ "$m" = "$a" ]; then mm="m=t=a"
  elif [ "$m" = "$t" ]; then mm="m=t"
  elif [ "$m" = "$a" ]; then mm="m=a"
  else mm="m=new"; fi
  echo "$tb$ab $mm $f"
done
