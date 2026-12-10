#!/bin/sh
# 'lo' G variant: G_r6 takes, melody keep 0.7, light WORLD shift toward 135 Hz for takes above 140 Hz (cap -3 st).
cd /workspace/taylor/voice12; R="sh inst/run12.sh"; L=build_nat/logs; B=/workspace/taylor/voice12/build_nat/p24/takes/G_r6_lo
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NPROC=8
AUTO_HI=140 AUTO_TARGET=135 P24TAG=_lo $R help -I build_nat/scripts/bn_post.py prep takes G_r6 1.0,0.7 auto > $L/prep_takes_G_r6_lo.log 2>&1
$R help -I build_nat/scripts/bn_post.py measure takes_G_r6_lo $B/raw $B/k070 > $L/meas_takes_G_r6_lo.log 2>&1
sh build_nat/scripts/stage4.sh nGl takes_G_r6_lo $B/k070
