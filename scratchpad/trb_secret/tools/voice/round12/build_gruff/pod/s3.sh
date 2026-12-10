#!/bin/sh
# build_gruff stage 3: full renders (10 lines x 3 takes) of the G, B and P notes from MX8's refs (a130), one process each.
cd /workspace/taylor/voice12
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
L=build_gruff/logs
for NK in G B P; do
  ROOT=full TAKES=3 sh inst/run12.sh vox -I build_gruff/scripts/grender.py a130:$NK > $L/full_a130_$NK.log 2>&1 &
done
wait
echo "S3-DONE $(date -u +%T)"
