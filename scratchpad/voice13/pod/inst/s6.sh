#!/bin/sh
# Stage 6: gate 1 on every packed voice (3 seeds), phonemes (phone rules) + forced alignment + timing files, manipulation check.
cd /workspace/taylor/voice13; L=logs; H="sh inst/run13.sh help -I"
$H tools/s6prep.py > $L/s6prep.log 2>&1; cat $L/s6prep.log
TAG=all $H tools/g1_13.py > $L/g1.log 2>&1 &
/root/tl/piper-env/bin/python -I tools/phon13.py res/phon_in.json res/phon.json > $L/phon.log 2>&1; tail -n 1 $L/phon.log
PHON=res/phon.json CHKOUT=res/align_check.json $H tools/align13.py jobs/align.json > $L/align.log 2>&1; tail -n 2 $L/align.log
python3 - <<'PY'
import json, glob, os
# audio path into each timing file (for manip13), and the full-montage / halves combined files (0.6 s gaps, as packed)
ck = json.load(open('res/align_check.json')) if os.path.exists('res/align_check.json') else {'pass': False}
q = 'checked' if ck.get('pass') else 'rough'
for tf in glob.glob('timing/*/*.phon.json'):
    T = json.load(open(tf)); T['quality'] = q
    json.dump(T, open(tf, 'w'), ensure_ascii=False, indent=1)
for v in sorted(os.listdir('timing')):
    if v in ('D_P_bank', 'P_flat') or not os.path.exists(f'timing/{v}/l9.phon.json'): continue
    for name, rng in (('montage_all10', range(10)), ('half_1to5', range(5)), ('half_6to10', range(5, 10))):
        off = 0.0; ph = []; wd = []; lines = []
        for i in rng:
            T = json.load(open(f'timing/{v}/l{i}.phon.json'))
            for p in T['phonemes']: ph.append(dict(p, t0=round(p['t0'] + off, 4), t1=round(p['t1'] + off, 4), line=i))
            for w in T['words']: wd.append(dict(w, t0=round(w['t0'] + off, 4), t1=round(w['t1'] + off, 4), line=i))
            lines.append({'line': i, 'file': T['audio']['file'], 'offset_s': round(off, 4), 'duration_s': T['audio']['duration_s'], 'text': T['text']})
            off += T['audio']['duration_s'] + 0.6
        json.dump({'format': 'taylor-phon-1', 'source': 'aligned', 'combined': True, 'audio': {'file': f'{name}.wav', 'gap_s': 0.6},
                   'quality': q, 'lines': lines, 'phonemes': ph, 'words': wd}, open(f'timing/{v}/{name}.phon.json', 'w'), ensure_ascii=False, indent=1)
print('combined timing written')
PY
for d in P G B; do $H tools/manip13.py res/manip13_$d.json "P_flat=timing/P_flat/l*.phon.json" "D_P_bank=timing/D_P_bank/b*.phon.json" \
  "C3_$d=timing/C3_$d/l*.phon.json" "C4_$d=timing/C4_$d/l*.phon.json" "C5_$d=timing/C5_$d/l*.phon.json" "C7_$d=timing/C7_$d/l*.phon.json" \
  "C1_$d=timing/C1_$d/l*.phon.json" "C2_$d=timing/C2_$d/l*.phon.json" "C6_$d=timing/C6_$d/l*.phon.json"; done > $L/manip.log 2>&1; grep -c DONE $L/manip.log
wait; tail -n 1 $L/g1.log
echo "S6-DONE $(date -u +%T)"
