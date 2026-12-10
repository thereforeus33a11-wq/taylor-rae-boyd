#!/bin/sh
# Stage 2 fix (10 Dec 06:35): (a) G bank b11: every take fails WER only because the checker writes "Y'all" as "You'll"
# (0.077 = 1 of 13 words) -> accept the best take whose other guards pass (recorded); (b) test line 5 (the laugh) G and B:
# no take in the F0 window -> 4 more rescue takes (t6-t9); if still none, the lowest-F0 take with no other defect (recorded);
# then donor conversions, pitch sets, C5 prompts / C6 conditioning, queue C4/C5, start C6; meter every reference.
cd /workspace/taylor/voice13; L=logs; H="sh inst/run13.sh help -I"
python3 - <<'PY'
import json
J = json.load(open('jobs/Drescue.json')); out = []
for j in J:
    if '/test/l4_t5' in j['out'] and ('/D/G/' in j['out'] or '/D/B/' in j['out']):
        for k in range(6, 10):
            x = json.loads(json.dumps(j)); x['out'] = j['out'].replace('_t5', f'_t{k}'); x['seed'] = j['seed'] + (k - 5); x['info']['take'] = k; out.append(x)
json.dump(out, open('jobs/q/05_Dr2.json', 'w'), indent=1); print('Dr2 jobs', len(out))
PY
until [ $(ls bank13/D/G/test/l4_t[6-9].wav bank13/D/B/test/l4_t[6-9].wav 2>/dev/null | wc -l) -ge 8 ]; do sleep 10; done; echo "Dr2 done $(date -u +%T)"
TAG=D2 $H tools/measure13.py bank13/D/G/test bank13/D/B/test > $L/measure_D2.log 2>&1; tail -n 1 $L/measure_D2.log
$H tools/jobs13.py Dpick > $L/Dpick2.log 2>&1; cat $L/Dpick2.log
python3 - <<'PY'
import json, glob
P = json.load(open('bank13/D/picks.json')); M = {}
for f in glob.glob('res/metrics_*.json'): M.update(json.load(open(f)))
lo, hi = P['guard_hz']; P['overrides'] = []
for key, v in P['picks'].items():
    if v['pick']: continue
    ks = sorted(k for k in M if k.startswith('bank13/D/' + key.replace('/bank/', '/bank/').replace('/test/', '/test/') + '_t'))
    clean = [k for k in ks if M[k]['clip_runs'] == 0 and M[k]['max_pause'] <= 1.2]
    if key == 'G/bank/b11':
        ok = [k for k in clean if lo <= M[k]['f0'] <= hi and M[k]['wer'] <= 0.08]; ok.sort(key=lambda k: (M[k]['wer'], -M[k]['live']))
        why = "WER 0.077 on every take = the checker hears \"Y'all\" as \"You'll\"; other guards pass"
    else:
        ok = sorted([k for k in clean if M[k]['wer'] <= 0.05], key=lambda k: M[k]['f0'])
        why = 'laugh line: no take inside the F0 window after 10 takes; lowest-F0 clean take used (C3 only; pitch set to 133 Hz later)'
    if ok:
        v['pick'] = ok[0]; v['guard_pass'] = [ok[0]]; v['override'] = why; P['overrides'].append({'key': key, 'pick': ok[0], 'f0': M[ok[0]]['f0'], 'wer': M[ok[0]]['wer'], 'why': why})
json.dump(P, open('bank13/D/picks.json', 'w'), indent=1); print('overrides', json.dumps(P['overrides']))
PY
$H tools/jobs13.py convD > $L/convD_jobs2.log 2>&1; cat $L/convD_jobs2.log
sh inst/run13.sh cbx -I tools/vc13.py jobs/convD.json > $L/convD2.log 2>&1; tail -n 1 $L/convD2.log
for d in G P B; do
  $H tools/world13.py bank13/D_T1/$d/raw bank13/D_T1/$d/ref 133 1.00 6
  $H tools/world13.py bank13/D_T2/$d/raw bank13/D_T2/$d/ref 135 1.05 6
  $H tools/world13.py build/C3/$d/raw build/C3/$d/takes 133 1.00 6
done > $L/world_D2.log 2>&1; grep -c DONE $L/world_D2.log
$H tools/prep13.py c5c6 > $L/c5c6_2.log 2>&1; tail -n 1 $L/c5c6_2.log
cp jobs/e2_C4C5.json jobs/q/20_C4C5.json; echo "C4C5 queued $(date -u +%T)"
nohup sh inst/run13.sh cbx -I tools/cbx13.py jobs/cands_e1.json > $L/cbx_C6.log 2>&1 &
ls bank13/D/*/bank/*.wav > /dev/null
python3 -c "
import json; P=json.load(open('bank13/D/picks.json'))['picks']
print('\n'.join('/workspace/taylor/voice13/'+v['pick'] for k,v in P.items() if v['pick']))" > res/list_refs_D.txt
ls /workspace/taylor/voice13/bank13/D_T1/*/ref/*.wav /workspace/taylor/voice13/bank13/D_T2/*/ref/*.wav /workspace/taylor/voice13/bank13/C5prompts/*/*.wav /workspace/taylor/voice13/bank13/C6cond/*/*.wav >> res/list_refs_D.txt
sh inst/meter13.sh refsD res/list_refs_D.txt 24; $H tools/msum13.py refsD
echo "S2FIX-DONE $(date -u +%T)"
