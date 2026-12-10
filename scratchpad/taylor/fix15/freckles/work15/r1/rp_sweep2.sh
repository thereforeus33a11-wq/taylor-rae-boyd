#!/bin/bash
cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles
O=work15/r1/rp
run() { python3 check_repaint15.py --view $1 --clothed demo/in/$1_clothed.png --bare demo/in/$1_bare.png --out $O "${@:2}" > $O/log_$1_$(echo "${@:2}" | tr ' -' '__').txt 2>&1; }
(run herright; run back) &
(run herleft --method lab; run herleft) &
(run front --method lab; run front) &
(run herright --method lab; run herleft --med-e 0.65) &
wait
echo done
