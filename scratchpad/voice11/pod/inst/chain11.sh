#!/bin/sh
# voice11 PREP chain (after mk_inst11.sh and launch11.sh were started): waits for each install, then
#  - VCTK metadata from the primary source + 3 mic2 sentences for each of 6 adult American candidates (dl venv, -I)
#  - her 69 clips: low register / fry / husky measures (help venv, -I); the same on the candidates' clips
#  - smoke tests (both speech engines, the voice-conversion engine, helper), A re-render check, integrity check
cd /workspace/taylor/voice11
mkdir -p prep dl
L=logs
w() { n=0; until grep -q INSTALL-DONE $L/inst_$1.log 2>/dev/null; do n=$((n+1)); [ $n -gt 180 ] && { echo "TIMEOUT $1"; return 1; }; sleep 10; done; echo "$1 installed $(date -u +%T)"; }
{ w dl && mkdir -p dl/vctk_meta dl/vctk_cand && \
  sh inst/run11.sh dl -I tools/vctk_fetch.py meta /workspace/taylor/voice11/dl/vctk_meta > $L/vctk_meta.log 2>&1 && \
  sh inst/run11.sh dl -I tools/vctk_fetch.py spk /workspace/taylor/voice11/dl/vctk_cand p310:3:mic2 p301:3:mic2 p294:3:mic2 p318:3:mic2 p362:3:mic2 p330:3:mic2 > $L/vctk_cand.log 2>&1; \
  echo "vctk fetch end $(date -u +%T)"; } &
w help && sh inst/run11.sh help -I tools/husky.py prep/her69_husky.json "/workspace/taylor/voice9/data/wavs/*.wav" > $L/husky_her.log 2>&1; echo "husky her end $(date -u +%T)"
wait
sh inst/run11.sh help -I tools/husky.py prep/partner2_screen.json "dl/vctk_cand/wav48_silence_trimmed/p*/p*_mic2.flac" > $L/husky_cand.log 2>&1; echo "husky cand end $(date -u +%T)"
w cbx; w vox
sh inst/smoke11.sh; echo "smoke end $(date -u +%T)"
sh inst/run11.sh vox -I tools/rerender_a.py > $L/rerender_a.log 2>&1; echo "rerender end $(date -u +%T)"
sh inst/run11.sh help -I tools/check11.py > $L/check11.log 2>&1
echo "CHAIN11-DONE $(date -u +%T)"
