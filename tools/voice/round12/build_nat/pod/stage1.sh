#!/bin/sh
# build_nat stage 1: r6 refs, then full renders of G and B on both ref sets (4 procs) + P register screen (2 procs).
cd /workspace/taylor/voice12; R="sh inst/run12.sh"; L=build_nat/logs; mkdir -p $L
$R help -I build_nat/scripts/bn_refs.py > $L/refs.log 2>&1
for c in G_r0 G_r6 B_r0 B_r6; do nohup $R vox -I build_nat/scripts/bn_render.py takes $c 0-9 3 > $L/r_$c.log 2>&1 & done
nohup $R vox -I build_nat/scripts/bn_render.py screen P_r0,P2_r0 1,4,8 2 > $L/s_P_r0.log 2>&1 &
nohup $R vox -I build_nat/scripts/bn_render.py screen P_r6,P2_r6 1,4,8 2 > $L/s_P_r6.log 2>&1 &
echo "STAGE1-LAUNCHED $(date -u +%T)"
