#!/bin/bash
# extra repaint stress rows (MED painted darker than the rulebook's e 0.4; herright lighter): demo/repaint/
FR=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles
cd $FR
O=$FR/demo/repaint
run() { v=$1; shift; python3 check_repaint15.py --view $v --clothed demo/in/${v}_clothed.png --bare demo/in/${v}_bare.png --out $O --hand-factor 1.4 "$@" > $O/log_${v}_$(echo "$@" | tr ' -/.' '____' | cut -c1-60).txt 2>&1; }
(run back --med-e 0.65) & (run herleft --med-e 0.65) & (run front --med-e 0.65) & (run herright --med-e 0.3) &
wait
for f in $O/log_*.txt; do tail -n 4 $f; done > $O/summary.txt
echo done
