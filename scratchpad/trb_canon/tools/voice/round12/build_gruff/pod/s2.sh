#!/bin/sh
# build_gruff stage 2: measure the screen takes, one measuring process per ref set, each starting when its renders end.
cd /workspace/taylor/voice12
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
L=build_gruff/logs; R="sh inst/run12.sh"
for RS in a130 a130s6 t50s6; do
  ( n=0; until grep -q GRENDER-DONE $L/screen_$RS.log 2>/dev/null; do n=$((n+1)); [ $n -gt 180 ] && exit 1; sleep 5; done
    TAG=s_$RS $R help -I build_gruff/scripts/gmeasure.py screen/${RS}_G screen/${RS}_GS screen/${RS}_B screen/${RS}_BS screen/${RS}_P screen/${RS}_PL > $L/meas_screen_$RS.log 2>&1 ) &
done
wait
echo "S2-DONE $(date -u +%T)"
