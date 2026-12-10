#!/bin/bash
cd "$(dirname "$0")"
export RATIO=1:1 RES=2K
G=../gen5.py
for pair in x_smile:1 x_grin:1 x_angry:1 x_annoyed:0 x_sad:1 x_shy:1 x_smug:0 x_surprised:1 x_think:0 x_worried:1 x_pout:0; do
  t=${pair%%:*}; k=${pair##*:}
  python3 $G gen2 c_${t#x_} p2/closed.txt gen/${t}__seedream-v5-5-edit__${k}.png seedream-v5-5-edit:2 > gen2/log_c_${t#x_}.txt 2>&1 &
done
python3 $G gen2 v_E2 p2/v_E2.txt head1200.png seedream-v5-5-edit:3 > gen2/log_v_E2.txt 2>&1 &
wait
echo done
