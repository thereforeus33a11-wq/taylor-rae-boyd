#!/bin/sh
P=/workspace/taylor/voice7/build/pod; L=/workspace/taylor/voice7/logs; R=/workspace/taylor/voice7/inst/run7.sh; F=/workspace/taylor/voice7/build/res
export OMP_NUM_THREADS=12 MKL_NUM_THREADS=12
D="hmod2,gmod2,ghblend,ghcblend,mixmod"
sh $R help $P/qcut.py hmod@W2,gmod@W2,ghblend@B50,ghcblend@B3,mixmod@B3_L2 > $L/b_qcut.log 2>&1 || exit 1
sh $R help $P/mkfill.py cbx,vox $F/fill_a.json > $L/b_mkfill_a.log 2>&1
sh $R help $P/mkfill.py ming $F/fill_m0.json delete >> $L/b_mkfill_a.log 2>&1
sh $R cbx $P/fill.py cbx $F/fill_a.json > $L/b_fill_cbx.log 2>&1 &
sh $R vox $P/fill.py vox $F/fill_a.json > $L/b_fill_vox.log 2>&1 &
sh $R ming $P/render_ming.py $D > $L/b_rerender_ming.log 2>&1
for v in hmod2 gmod2 ghblend ghcblend mixmod; do MEASURE_ONLY=1 sh $R help $P/screen.py $v > $L/b_meas5_$v.log 2>&1 & done; wait
sh $R help $P/screen.py $D > $L/b_screen5.log 2>&1
sh $R help $P/mkfill.py ming $F/fill_m.json > $L/b_mkfill_m.log 2>&1
sh $R ming $P/fill.py ming $F/fill_m.json > $L/b_fill_ming.log 2>&1
for v in hmod2 gmod2 ghblend ghcblend mixmod; do MEASURE_ONLY=1 sh $R help $P/screen.py $v > $L/b_meas6_$v.log 2>&1 & done; wait
sh $R help $P/screen.py ctl_H,ctl_G,hmod,gmod,hmod2,gmod2,hcblend,mixmod,ghblend,gyblend2,ghcblend > $L/b_screen6.log 2>&1
echo CHAIN5-DONE
