#!/bin/sh
# build_gruff stage 1 restart: the same screen renders with torch CPU threads capped (the pod's CPUs are shared with a
# sibling build; uncapped threads made every render CPU-bound). Existing takes are kept (grender skips them).
cd /workspace/taylor/voice12
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
L=build_gruff/logs
for RS in a130 a130s6 t50s6; do
  ROOT=screen LINES=1,4,8 TAKES=2 sh inst/run12.sh vox -I build_gruff/scripts/grender.py $RS:G $RS:GS $RS:B $RS:BS $RS:P $RS:PL > $L/screen_$RS.log 2>&1 &
done
wait
echo "S1B-DONE $(date -u +%T)"
