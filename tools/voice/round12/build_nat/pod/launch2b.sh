#!/bin/sh
cd /workspace/taylor/voice12/build_nat
nohup sh scripts/stage2.sh r_x0.log takes:G_r0 takes:B_r0 > /dev/null 2>&1 &
nohup sh scripts/stage2.sh r_x6.log takes:G_r6 takes:B_r6 > /dev/null 2>&1 &
echo LAUNCH2B $(date -u +%T)
