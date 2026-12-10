#!/bin/sh
# build_nat stage 1 (restart with thread limits: the pod's CPU quota is ~27 cores shared with another job).
# 3 render procs x 4 CPU threads: P register screen; G_r0 then B_r0; G_r6 then B_r6.
cd /workspace/taylor/voice12; R="sh inst/run12.sh"; L=build_nat/logs; mkdir -p $L
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
nohup $R vox -I build_nat/scripts/bn_render.py screen P2_r0,P_r0,P2_r6,P_r6 1,4,8 2 > $L/s_P.log 2>&1 &
nohup $R vox -I build_nat/scripts/bn_render.py takes G_r0,B_r0 0-9 3 > $L/r_x0.log 2>&1 &
nohup $R vox -I build_nat/scripts/bn_render.py takes G_r6,B_r6 0-9 3 > $L/r_x6.log 2>&1 &
echo "STAGE1B-LAUNCHED $(date -u +%T)"
