#!/bin/sh
# batch13.sh TAG CUM_BUDGET BATCH_CAP  : pre-checks (balance - cap >= 25; round spend + cap <= 3.90), balance before/after, judge run.
J=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/judge; cd /tmp
B=$(python3 -I $J/tools/balance13.py "before_$1" | python3 -c "import json,sys;print(json.load(sys.stdin)['usd'])")
SP=$(python3 -c "import json,os;f='$J/venice_out.json.spend.log';print(sum(json.loads(l)['usd'] for l in open(f) if l.strip()) if os.path.exists(f) else 0)")
python3 -c "import sys; b,c,s=$B,$3,$SP; ok=(b-c>=25) and (s+c<=3.90+1e-9); print('precheck balance',b,'cap',c,'spent',round(s,4),'ok',ok); sys.exit(0 if ok else 3)" || exit 3
BUDGET_USD=$2 THREADS=6 python3 -I $J/tools/judge13_venice.py $J/plan_$1.json $J/venice_out.json > $J/logs_venice_$1.txt 2>&1; echo "judge exit $?"
tail -n 2 $J/logs_venice_$1.txt; python3 -I $J/tools/balance13.py "after_$1"
