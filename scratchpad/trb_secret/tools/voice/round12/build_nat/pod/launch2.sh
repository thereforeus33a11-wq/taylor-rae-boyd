#!/bin/sh
cd /workspace/taylor/voice12/build_nat
nohup sh scripts/stage2.sh s_P.log screen:P2_r0 screen:P_r0 screen:P2_r6 screen:P_r6 > /dev/null 2>&1 &
nohup sh scripts/stage2.sh r_x0.log takes:G_r0 takes:B_r0 > /dev/null 2>&1 &
nohup sh scripts/stage2.sh r_x6.log takes:G_r6 takes:B_r6 > /dev/null 2>&1 &
echo LAUNCH2 $(date -u +%T)
