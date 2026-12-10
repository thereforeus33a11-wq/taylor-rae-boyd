#!/bin/sh
# build_gruff stage 5 (refs chosen: a130s6 = MX8 refs shelved +6 dB before rendering).
# (1) rescue takes t3-t5 for lines whose best take failed a check or left the 120-165 Hz window: G 4,7; B 4; P 0,1,4
# (2) melody flattening keep 0.6 (mode all) of every a130s6 take, (3) measure the new takes and the flattened takes.
cd /workspace/taylor/voice12
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
L=build_gruff/logs; R="sh inst/run12.sh"
ROOT=full LINES=4,7 TAKES=6 $R vox -I build_gruff/scripts/grender.py a130s6:G > $L/rescue_G.log 2>&1 &
ROOT=full LINES=4 TAKES=6 $R vox -I build_gruff/scripts/grender.py a130s6:B > $L/rescue_B.log 2>&1 &
ROOT=full LINES=0,1,4 TAKES=6 $R vox -I build_gruff/scripts/grender.py a130s6:P > $L/rescue_P.log 2>&1 &
OMP_NUM_THREADS=1 $R help -I build_gruff/scripts/gflat.py 0.6 full/a130s6_G full/a130s6_B full/a130s6_P > $L/flat_full1.log 2>&1
wait
OMP_NUM_THREADS=1 $R help -I build_gruff/scripts/gflat.py 0.6 full/a130s6_G full/a130s6_B full/a130s6_P > $L/flat_full2.log 2>&1
for NK in G B P; do
  TAG=r_$NK $R help -I build_gruff/scripts/gmeasure.py full/a130s6_$NK full/a130s6_${NK}_k060 > $L/meas_r_$NK.log 2>&1 &
done
wait
echo "S5-DONE $(date -u +%T)"
