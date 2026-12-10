#!/bin/sh
# voice12 restart smoke chain: waits for the vox and help installs, then one style-note render, one flattening pass,
# one Whisper and one ECAPA call (smoke2_vox12.py, smoke2_help12.py). Output under voice12/smoke2.
cd /workspace/taylor/voice12
L=logs; R="sh inst/run12.sh"
w() { n=0; until grep -q INSTALL-DONE $L/inst_$1.log 2>/dev/null; do n=$((n+1)); [ $n -gt 120 ] && { echo "TIMEOUT $1"; return 1; }; sleep 10; done; echo "$1 installed $(date -u +%T)"; }
w vox && $R vox -I tools/smoke2_vox12.py > $L/smoke2_vox12.log 2>&1; grep -E "^VOX|DONE|Error" $L/smoke2_vox12.log | tail -n 4
w help && $R help -I tools/smoke2_help12.py > $L/smoke2_help12.log 2>&1; grep -E "^FLAT|^WER|^SPK|DONE|Error" $L/smoke2_help12.log | tail -n 6
echo "SMOKE2-12-DONE $(date -u +%T)"
