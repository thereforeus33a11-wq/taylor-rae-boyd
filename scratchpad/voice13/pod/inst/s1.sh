#!/bin/sh
# Stage 1: sources (VCTK members by range request), her dataset segments, source meter clips.
cd /workspace/taylor/voice13; L=logs; R="sh inst/run13.sh"
w() { n=0; until grep -q INSTALL-DONE $L/inst_$1.log 2>/dev/null; do n=$((n+1)); [ $n -gt 180 ] && { echo "TIMEOUT $1"; return 1; }; sleep 10; done; echo "$1 installed $(date -u +%T)"; }
w dl && $R dl -I tools/vctk_fetch.py meta sources/vctk_meta > $L/src_meta.log 2>&1 && \
  $R dl -I tools/vctk_fetch.py spk sources/vctk p227:all p294:all p311:40 p318:40 > $L/src_fetch.log 2>&1; tail -n 2 $L/src_fetch.log
w help && $R help -I tools/src13_prep.py > $L/src_prep.log 2>&1; tail -n 6 $L/src_prep.log
$R help -I tools/her13.py > $L/her13.log 2>&1; tail -n 3 $L/her13.log
echo "S1-DONE $(date -u +%T)"
