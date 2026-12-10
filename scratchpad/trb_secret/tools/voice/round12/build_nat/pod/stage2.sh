#!/bin/sh
# stage2.sh LOG SUB:COND [SUB:COND ...] : for each COND in turn, wait for 'RENDER-DONE ... COND' or for all its takes in LOG's
# render, then 24 kHz prep (raw, k070, k060, k050) and measure (NPROC CPU workers, 1 thread each).
cd /workspace/taylor/voice12; R="sh inst/run12.sh"; L=build_nat/logs; LOG=$1; shift
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NPROC=${NPROC:-6}
for sc in "$@"; do
  S=${sc%%:*}; C=${sc#*:}; B=/workspace/taylor/voice12/build_nat/p24/$S/$C
  if [ "$S" = takes ]; then N=30; else N=6; fi
  until [ $(ls build_nat/$S/$C/l*_t*.wav 2>/dev/null | wc -l) -ge $N ] || grep -q "RENDER-DONE" $L/$LOG; do sleep 5; done
  $R help -I build_nat/scripts/bn_post.py prep $S $C 1.0,0.7,0.6,0.5 auto > $L/prep_${S}_$C.log 2>&1
  $R help -I build_nat/scripts/bn_post.py measure ${S}_$C $B/raw $B/k070 $B/k060 $B/k050 > $L/meas_${S}_$C.log 2>&1
  echo "STAGE2-DONE $S $C $(date -u +%T)" >> $L/stage2.done
done
