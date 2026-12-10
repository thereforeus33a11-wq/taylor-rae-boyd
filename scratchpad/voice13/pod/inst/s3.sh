#!/bin/sh
# Stage 3: C6 (engine 1) renders; vocal-tract measures after C4's P takes; D_T1m bank; C7 jobs into the queue.
cd /workspace/taylor/voice13; L=logs; H="sh inst/run13.sh help -I"
until grep -q S2-READY $L/s2.log; do sleep 15; done
nohup sh inst/run13.sh cbx -I tools/cbx13.py jobs/cands_e1.json > $L/cbx_C6.log 2>&1 &
until [ $(ls takes/C4_P/l*_t*.wav 2>/dev/null | wc -l) -ge 30 ]; do sleep 15; done; echo "C4 P done $(date -u +%T)"
$H tools/prep13.py dF "her=bank13/her/seg/*.wav" "p227=sources/p227/sents/*.wav" "p294=sources/p294/sents/*.wav" \
   "p345=/workspace/taylor/voice10/partner/sents/p345_*.wav" "P_flat=/workspace/taylor/voice12/build_gruff/P_flat/l[0-9].wav" \
   "C4_P=takes/C4_P/l*_t0.wav" "D_P_bank=bank13/D/P/bank/b*_t0.wav" > $L/dF.log 2>&1; tail -n 8 $L/dF.log
F=$(python3 -c "
import json; R=json.load(open('res/acoustics13_dF.json'))
a,b,c=R['p227']['dF_hz'],R['p294']['dF_hz'],R['C4_P']['dF_hz']
mid=(a+b)/2; t=mid+0.10*(a-mid); f=t/c; fc=min(1.10,max(0.90,f))
json.dump({'dF_p227':a,'dF_p294':b,'dF_mid':round(mid,1),'dF_target':round(t,1),'dF_C4_base':c,'formant_scale_raw':round(f,4),'formant_scale':round(fc,4),'clamped':fc!=f},open('res/T1m.json','w'),indent=1)
print(round(fc,4))")
echo "T1m formant $F"; cat res/T1m.json
for d in G P B; do $H tools/world13.py bank13/D_T1/$d/raw bank13/D_T1m/$d/ref 145 $F 6; done > $L/world_T1m.log 2>&1; grep -c DONE $L/world_T1m.log
python3 -c "
import json; j=json.load(open('jobs/cands_e2.json'))
a=[x for x in j if x['info']['variant']=='C7']; json.dump(a,open('jobs/q/30_C7.json','w')); print('C7 jobs', len(a))"
echo "S3-DONE $(date -u +%T)"
