#!/bin/sh
# S0 early (so the S0 content control is judged while the pod renders): flatten, measure, meter, pick + pack S0_P only.
# The same commands run again in s4/s5 for every voice; S0's packed set is fixed here if the re-pick gives the same takes.
cd /workspace/taylor/voice13; L=logs; H="sh inst/run13.sh help -I"
python3 - <<'PY'
import json, sys
sys.path.insert(0, 'tools'); L10 = json.load(open('lines10_him.json'))['lines']
for d in 'GPB':
    json.dump({f'l{i}_t{k}': {'say': L10[i], 'line': i, 'take': k} for i in range(10) for k in range(10)}, open(f'build/C3/{d}/takes/meta.json', 'w'), indent=1)
print('C3 meta extended to t0-t9')
PY
$H tools/flat13.py takes/S0_P takes/S0_P_k060 > $L/flat_s0.log 2>&1; tail -n 1 $L/flat_s0.log
TAG=m0 $H tools/measure13.py takes/S0_P takes/S0_P_k060 > $L/measure_0.log 2>&1; tail -n 1 $L/measure_0.log
ls takes/S0_P/l*_t*.wav takes/S0_P_k060/l*_t*.wav > res/list_s0.txt; sh inst/meter13.sh s0 res/list_s0.txt 24 > $L/meter_s0.log 2>&1; cat $L/meter_s0.log
python3 - <<'PY'
import json, glob
ex = []
for f in glob.glob('res/meter/s0_*.jsonl'):
    for l in open(f):
        if not l.strip(): continue
        j = json.loads(l); d = j.get('dnn') or {}
        if (d.get('dnn_p_child_max') or 0) > 0.30 or (d.get('dnn_age_years') or 99) < 18: ex.append(j['file'].replace('/workspace/taylor/voice13/', ''))
json.dump(sorted(ex), open('res/meter_exclude.json', 'w'), indent=1); print('S0 takes over the youth bar:', ex)
PY
$H tools/pick13.py S0_P=takes/S0_P:takes/S0_P_k060 --pack > $L/pick_s0.log 2>&1; grep PICK $L/pick_s0.log | cut -c1-300
ls build/S0_P/*.wav | sed 's#^#/workspace/taylor/voice13/#' > res/list_pack_s0.txt; sh inst/meter13.sh packs0 res/list_pack_s0.txt 13 > $L/meter_packs0.log 2>&1; $H tools/msum13.py packs0
tar czf res/s0pack.tgz build/S0_P res/pick_S0_P.json; echo "S0EARLY-DONE $(date -u +%T)"
