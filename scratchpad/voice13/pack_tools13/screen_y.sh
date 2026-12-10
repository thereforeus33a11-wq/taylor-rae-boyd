#!/bin/sh
# screen_y.sh CAP : youth/judge screen of the unjudged gruff and blend deliveries (plan_y.json). Pre-checks: balance - CAP >= 25,
# round-13 logged spend (builder + JUDGE13 + this) + CAP <= 3.90. Balance before/after logged to judge/balance.log.
V=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13; J=$V/judge; Y=$V/screen13b; cd /tmp
B=$(python3 -I $J/tools/balance13.py "before_screen_y" | python3 -c "import json,sys;print(json.load(sys.stdin)['usd'])")
SP=$(python3 -c "import json,os
t=0
for f in ('$J/venice_out.json.spend.log','$V/judge13/venice_x.json.spend.log','$Y/venice_y.json.spend.log'):
    if os.path.exists(f): t+=sum(json.loads(l)['usd'] for l in open(f) if l.strip())
print(t)")
python3 -c "import sys; b,c,s=$B,$1,$SP; ok=(b-c>=25) and (s+c<=3.90+1e-9); print('precheck balance',b,'cap',c,'round spent',round(s,4),'ok',ok); sys.exit(0 if ok else 3)" || exit 3
BUDGET_USD=$1 THREADS=6 python3 -I $J/tools/judge13_venice.py $Y/plan_y.json $Y/venice_y.json > $Y/logs_venice_y.txt 2>&1; echo "judge exit $?"
tail -n 2 $Y/logs_venice_y.txt; python3 -I $J/tools/balance13.py "after_screen_y"
