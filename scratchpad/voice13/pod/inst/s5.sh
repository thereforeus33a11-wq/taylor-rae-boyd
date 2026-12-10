#!/bin/sh
# Stage 5: rescue takes (t3-t5) for lines whose pick had a defect or left 120-165 Hz (not C3: conversion only); then measure,
# meter, re-pick and pack every voice; meter every packed file (montage, halves, lines) on the pod copy.
cd /workspace/taylor/voice13; L=logs; H="sh inst/run13.sh help -I"
VARS="S0_P"; for c in C1 C2 C3 C4 C5 C6 C7; do for d in G P B; do VARS="$VARS ${c}_$d"; done; done
dir_of() { case $1 in C3_*) echo build/C3/${1#C3_}/takes;; *) echo takes/$1;; esac; }
RV=""; for v in $VARS; do case $v in C3_*) ;; *) RV="$RV $v";; esac; done
$H tools/jobs13.py rescue $RV > $L/rescue_jobs.log 2>&1; cat $L/rescue_jobs.log
cp jobs/rescue_e2.json jobs/q/40_rescue.json; touch jobs/q/STOP
sh inst/run13.sh cbx -I tools/cbx13.py jobs/rescue_e1.json > $L/cbx_rescue.log 2>&1
python3 -c "
import json,os,time
J=json.load(open('jobs/rescue_e2.json'))
while not all(os.path.exists(j['out']) for j in J): time.sleep(15)
print('rescue renders done')"
$H tools/flat13.py takes/S0_P takes/S0_P_k060 >> $L/flat.log 2>&1
DIRS=""; for v in $VARS; do DIRS="$DIRS $(dir_of $v)"; done
TAG=m4 $H tools/measure13.py $DIRS takes/S0_P_k060 > $L/measure_4.log 2>&1; tail -n 1 $L/measure_4.log
python3 -c "
import json
J=json.load(open('jobs/rescue_e2.json'))+json.load(open('jobs/rescue_e1.json'))
open('res/list_rescue.txt','w').write(''.join(j['out']+'\n' for j in J))"
[ -s res/list_rescue.txt ] && sh inst/meter13.sh rescue res/list_rescue.txt 32 > $L/meter_rescue.log 2>&1
python3 - <<'PY'
import json, glob
ex = []
for f in glob.glob('res/meter/takes_*.jsonl') + glob.glob('res/meter/rescue_*.jsonl'):
    for l in open(f):
        if not l.strip(): continue
        j = json.loads(l); d = j.get('dnn') or {}
        if (d.get('dnn_p_child_max') or 0) > 0.30 or (d.get('dnn_age_years') or 99) < 18:
            ex.append(j['file'].replace('/workspace/taylor/voice13/', ''))
json.dump(sorted(set(ex)), open('res/meter_exclude.json', 'w'), indent=1); print('takes over the youth bar:', len(set(ex)))
PY
P=""; for v in $VARS; do [ $v = S0_P ] && P="$P S0_P=takes/S0_P:takes/S0_P_k060" || P="$P $v=$(dir_of $v)"; done
$H tools/pick13.py $P --pack > $L/pick2.log 2>&1; grep PICK $L/pick2.log | cut -c1-260
for v in $VARS; do ls build/$v/*.wav; done > res/list_packs.txt
sh inst/meter13.sh packs res/list_packs.txt 48 > $L/meter_packs.log 2>&1; cat $L/meter_packs.log
echo "S5-DONE $(date -u +%T)"
