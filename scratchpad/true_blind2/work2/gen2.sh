#!/bin/bash
# usage: gen2.sh NAME OUT [extra]  prompt $W/NAME.txt, neg $W/${NEG:-neg}.txt, model ${MODEL:-wai-Illustrious}
set -e
SP=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
V=$SP/venice_help/turnaround/tools/vimg.py; L=$SP/true_blind2/spend.jsonl; W=$SP/true_blind2/work2
MODEL=${MODEL:-wai-Illustrious}
BAL=$(python3 $V status | python3 -c "import json,sys;print(json.load(sys.stdin)['last_balance'])")
# job cap 1.20 measured on real balance: job started at 35.80054112 -> never go below 34.6005; plus floor 25
python3 -c "import sys; b=$BAL; sys.exit(0 if (b-0.04>=34.6006 and b-0.04>=25) else 1)" || { echo "GUARD STOP bal=$BAL"; exit 2; }
EXTRA=${3:-'{"width":1024,"height":1536,"steps":30,"cfg_scale":6,"hide_watermark":true}'}
OUTJ=$(python3 $V gen --model $MODEL --prompt-file $W/$1.txt --neg-file $W/${NEG:-neg}.txt --out $2 --extra "$EXTRA" --note "true_blind2 r2 decoy $1")
echo "$OUTJ"
echo "$OUTJ" | grep '^{' | python3 -c "import json,sys; r=json.loads(sys.stdin.readline()); r['decoy']='$1'; r['round']=2; print(json.dumps(r))" >> $L
