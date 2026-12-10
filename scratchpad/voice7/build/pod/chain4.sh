#!/bin/sh
# push round 2: three-way blend ghcblend (refs, check, caps, renders, measure, screen)
P=/workspace/taylor/voice7/build/pod; L=/workspace/taylor/voice7/logs; R=/workspace/taylor/voice7/inst/run7.sh
export OMP_NUM_THREADS=12 MKL_NUM_THREADS=12
sh $R cbx $P/mkrefs_blend.py ghcblend > $L/b_blend4.log 2>&1 || exit 1
sh $R help $P/refcheck.py ghcblend@B3 > $L/b_refcheck4.log 2>&1 || exit 1
cp $P/chosen3.json /workspace/taylor/voice7/build/refs7/chosen.json
sh $R help $P/capref.py ghcblend@B3 > $L/b_cap4.log 2>&1 || exit 1
for t in cbx vox ming; do sh $R $t $P/render_$t.py ghcblend > $L/b_r4_$t.log 2>&1 & done; wait
MEASURE_ONLY=1 sh $R help $P/screen.py ghcblend > $L/b_meas4.log 2>&1
sh $R help $P/screen.py ctl_H,ctl_G,hmod,gmod,hmod2,gmod2,hcblend,mixmod,ghblend,gyblend2,ghcblend > $L/b_screen_final2.log 2>&1
echo CHAIN4-DONE
