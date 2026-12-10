#!/bin/sh
# extra screen render process: the P notes first (the other processes skip takes that already exist)
cd /workspace/taylor/voice12
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
ROOT=screen LINES=1,4,8 TAKES=2 sh inst/run12.sh vox -I build_gruff/scripts/grender.py t50s6:P t50s6:PL a130s6:P a130s6:PL a130:P a130:PL > build_gruff/logs/screen_P.log 2>&1
echo "S1C-DONE $(date -u +%T)"
