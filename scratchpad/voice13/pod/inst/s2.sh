#!/bin/sh
# Stage 2: donor pick -> donor conversions -> pitch/shelf sets -> C5 prompts / C6 conditioning -> C3/C4/C5/C6 renders.
cd /workspace/taylor/voice13; L=logs; H="sh inst/run13.sh help -I"
until [ $(ls bank13/D/*/bank/*.wav bank13/D/*/test/*.wav 2>/dev/null | wc -l) -ge 198 ]; do sleep 15; done; echo "D takes done $(date -u +%T)"
TAG=D $H tools/measure13.py bank13/D/G/bank bank13/D/P/bank bank13/D/B/bank bank13/D/G/test bank13/D/P/test bank13/D/B/test > $L/measure_D.log 2>&1; tail -n 1 $L/measure_D.log
$H tools/jobs13.py Drescue > $L/Dpick.log 2>&1; cat $L/Dpick.log
if [ $(python3 -c "import json;print(len(json.load(open('jobs/Drescue.json'))))") -gt 0 ]; then
  sh inst/run13.sh vox -I tools/render13.py jobs/Drescue.json > $L/Drescue.log 2>&1
  TAG=D $H tools/measure13.py bank13/D/G/bank bank13/D/P/bank bank13/D/B/bank bank13/D/G/test bank13/D/P/test bank13/D/B/test >> $L/measure_D.log 2>&1
  $H tools/jobs13.py Dpick >> $L/Dpick.log 2>&1; tail -n 1 $L/Dpick.log
fi
$H tools/jobs13.py convD > $L/convD_jobs.log 2>&1; cat $L/convD_jobs.log
sh inst/run13.sh cbx -I tools/vc13.py jobs/convD.json > $L/convD.log 2>&1; tail -n 1 $L/convD.log
for d in G P B; do
  $H tools/world13.py bank13/D_T1/$d/raw bank13/D_T1/$d/ref 133 1.00 6
  $H tools/world13.py bank13/D_T2/$d/raw bank13/D_T2/$d/ref 135 1.05 6
  $H tools/world13.py build/C3/$d/raw build/C3/$d/takes 133 1.00 6
done > $L/world_D.log 2>&1; grep -c DONE $L/world_D.log
$H tools/prep13.py c5c6 > $L/c5c6.log 2>&1; tail -n 1 $L/c5c6.log
python3 -c "
import json; j=json.load(open('jobs/cands_e2.json'))
a=[x for x in j if x['info']['variant'] in ('C4','C5')]; a.sort(key=lambda x: (x['info']['delivery']!='P', x['info']['variant'])); json.dump(a,open('jobs/q/20_C4C5.json','w')); print('C4C5 jobs', len(a))"
echo "S2-READY $(date -u +%T)"
