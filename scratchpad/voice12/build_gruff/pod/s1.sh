#!/bin/sh
# build_gruff stage 1: shelved refs, then the 3-line delivery screen (3 ref sets x 6 notes x lines 1,4,8 x 2 takes),
# one render process per ref set in parallel on the GPU.
cd /workspace/taylor/voice12
L=build_gruff/logs; mkdir -p $L
R="sh inst/run12.sh"
$R help -I build_gruff/scripts/gmk_refs.py > $L/refs.log 2>&1; tail -n 1 $L/refs.log
for RS in a130 a130s6 t50s6; do
  ROOT=screen LINES=1,4,8 TAKES=2 $R vox -I build_gruff/scripts/grender.py $RS:G $RS:GS $RS:B $RS:BS $RS:P $RS:PL > $L/screen_$RS.log 2>&1 &
done
wait
echo "S1-DONE $(date -u +%T)"
