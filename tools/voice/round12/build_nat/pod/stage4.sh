#!/bin/sh
# stage4.sh VID METRICS_NAME DIR : pick + pack, re-measure the 10 packed lines (ASR + speaker metrics on every line), gate 1.
cd /workspace/taylor/voice12; R="sh inst/run12.sh"; L=build_nat/logs
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NPROC=6
$R help -I build_nat/scripts/bn_pick.py $1 $2 $3 > $L/pick_$1.log 2>&1
GPU_LABELS=all $R help -I build_nat/scripts/bn_post.py measure pack_$1 /workspace/taylor/voice12/build_nat/pack/$1 > $L/meas_pack_$1.log 2>&1
$R help -I build_nat/scripts/sv12n.py nat_$1="/workspace/taylor/voice12/build_nat/pack/$1/l?.wav" > $L/sv_$1.log 2>&1
echo "STAGE4-DONE $1 $(date -u +%T)" >> $L/stage4.done
