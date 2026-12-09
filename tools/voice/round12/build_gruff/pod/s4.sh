#!/bin/sh
# build_gruff stage 4: (a) full renders of G, B, P from the shelved MX8 refs (a130s6), one process each;
# (b) measure the full a130 takes when their renders end; (c) measure the flattening screen (keep 0.5/0.6/0.7).
cd /workspace/taylor/voice12
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
L=build_gruff/logs; R="sh inst/run12.sh"
for NK in G B P; do
  ROOT=full TAKES=3 $R vox -I build_gruff/scripts/grender.py a130s6:$NK > $L/full_a130s6_$NK.log 2>&1 &
done
( n=0; until grep -q S3-DONE $L/s3.out 2>/dev/null; do n=$((n+1)); [ $n -gt 120 ] && exit 1; sleep 5; done
  TAG=f_a130 $R help -I build_gruff/scripts/gmeasure.py full/a130_G full/a130_B full/a130_P > $L/meas_full_a130.log 2>&1 ) &
TAG=sflat $R help -I build_gruff/scripts/gmeasure.py screen/a130_G_k050 screen/a130_G_k060 screen/a130_G_k070 screen/a130_B_k050 screen/a130_B_k060 screen/a130_B_k070 screen/a130_P_k050 screen/a130_P_k060 screen/a130_P_k070 > $L/meas_sflat.log 2>&1 &
wait
echo "S4-DONE $(date -u +%T)"
