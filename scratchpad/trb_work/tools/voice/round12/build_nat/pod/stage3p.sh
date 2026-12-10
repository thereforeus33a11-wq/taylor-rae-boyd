#!/bin/sh
# P full render (P_r0 won the register screen): lines 0-9 x 3 takes in 2 procs, + takes 3-5 for the 'bright' lines 4 and 7
# (they jumped to her register in the screen); then 24 kHz prep (auto light shift) and measure.
cd /workspace/taylor/voice12; R="sh inst/run12.sh"; L=build_nat/logs; B=/workspace/taylor/voice12/build_nat/p24/takes/P_r0
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
( $R vox -I build_nat/scripts/bn_render.py takes P_r0 0-4 3; $R vox -I build_nat/scripts/bn_render.py takes P_r0 4 6 ) > $L/r_P1.log 2>&1 &
( $R vox -I build_nat/scripts/bn_render.py takes P_r0 5-9 3; $R vox -I build_nat/scripts/bn_render.py takes P_r0 7 6 ) > $L/r_P2.log 2>&1 &
wait
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NPROC=6
$R help -I build_nat/scripts/bn_post.py prep takes P_r0 1.0,0.7,0.6,0.5 auto > $L/prep_takes_P_r0.log 2>&1
$R help -I build_nat/scripts/bn_post.py measure takes_P_r0 $B/raw $B/k070 $B/k060 $B/k050 > $L/meas_takes_P_r0.log 2>&1
echo "STAGE2-DONE takes P_r0 $(date -u +%T)" >> $L/stage2.done
