#!/bin/sh
# Stage 4: every candidate take measured (words, pitch, proxies) and metered; takes over the youth bar excluded; rescue takes for
# failing lines; pick + pack; meter on packs; gate 1 (3 seeds); phonemes + alignment + timing files; manipulation measures.
cd /workspace/taylor/voice13; L=logs; H="sh inst/run13.sh help -I"
VARS="S0_P"; for c in C1 C2 C3 C4 C5 C6 C7; do for d in G P B; do VARS="$VARS ${c}_$d"; done; done
dir_of() { case $1 in C3_*) echo build/C3/${1#C3_}/takes;; *) echo takes/$1;; esac; }
# wait for every render (C3 takes come from conversion: complete when s2 world ran)
# 600 = 19 rendered voices x 30 + the 30 flattened S0 takes made early by s0early.sh
until [ $(ls takes/*/l*_t[012].wav 2>/dev/null | wc -l) -ge 600 ] && grep -q S3-DONE $L/s3.log && grep -q CBX13-DONE $L/cbx_C6.log; do sleep 20; done
echo "renders done $(date -u +%T)"
$H tools/flat13.py takes/S0_P takes/S0_P_k060 > $L/flat.log 2>&1
D1=""; D2=""; D3=""; n=0
for v in $VARS S0_P_k060; do d=$(dir_of $v); case $((n % 3)) in 0) D1="$D1 $d";; 1) D2="$D2 $d";; 2) D3="$D3 $d";; esac; n=$((n+1)); done
TAG=m1 $H tools/measure13.py $D1 > $L/measure_1.log 2>&1 &
TAG=m2 $H tools/measure13.py $D2 > $L/measure_2.log 2>&1 &
TAG=m3 $H tools/measure13.py $D3 > $L/measure_3.log 2>&1 &
for v in $VARS; do ls $(dir_of $v)/l*_t*.wav; done > res/list_takes.txt
sh inst/meter13.sh takes res/list_takes.txt 48 > $L/meter_takes.log 2>&1
wait; echo "measured + metered $(date -u +%T)"; cat $L/meter_takes.log
python3 - <<'PY'
import json, glob
ex = []
for f in glob.glob('res/meter/takes_*.jsonl'):
    for l in open(f):
        if not l.strip(): continue
        j = json.loads(l); d = j.get('dnn') or {}
        if (d.get('dnn_p_child_max') or 0) > 0.30 or (d.get('dnn_age_years') or 99) < 18:
            ex.append(j['file'].replace('/workspace/taylor/voice13/', ''))
json.dump(sorted(ex), open('res/meter_exclude.json', 'w'), indent=1); print('takes over the youth bar:', len(ex), ex[:20])
PY
P=""; for v in $VARS; do [ $v = S0_P ] && P="$P S0_P=takes/S0_P:takes/S0_P_k060" || P="$P $v=$(dir_of $v)"; done
$H tools/pick13.py $P > $L/pick1.log 2>&1; grep PICK $L/pick1.log | cut -c1-220
sh inst/s5.sh && sh inst/s6.sh
echo "S4-PICK1 $(date -u +%T)"
