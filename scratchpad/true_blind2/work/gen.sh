#!/bin/bash
# usage: gen.sh NAME MODEL OUT [extra]   (prompt $W/NAME.txt, neg $W/neg.txt)
set -e
SP=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
V=$SP/venice_help/turnaround/tools/vimg.py; L=$SP/true_blind2/spend.jsonl; W=$SP/true_blind2/work
COST=${COST:-0.01}
BAL=$(python3 $V status | python3 -c "import json,sys;print(json.load(sys.stdin)['last_balance'])")
SPENT=$(python3 -c "
import json,os
p='$L'; print(sum(json.loads(l).get('cost',0) for l in open(p) if json.loads(l).get('ok')) if os.path.exists(p) else 0)")
python3 -c "import sys; b=$BAL; s=$SPENT; c=$COST; sys.exit(0 if (b-c>=25 and s+c<=1.20) else 1)" || { echo "GUARD STOP bal=$BAL spent=$SPENT"; exit 2; }
EXTRA=${4:-'{"width":832,"height":1248,"steps":30,"cfg_scale":6,"hide_watermark":true}'}
OUTJ=$(python3 $V gen --model $2 --prompt-file $W/$1.txt --neg-file $W/${NEG:-neg}.txt --out $3 --extra "$EXTRA" --note "true_blind2 decoy $1")
echo "$OUTJ"
echo "$OUTJ" | grep '^{' | python3 -c "import json,sys; r=json.loads(sys.stdin.readline()); r['decoy']='$1'; print(json.dumps(r))" >> $L
