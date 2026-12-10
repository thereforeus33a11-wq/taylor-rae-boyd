#!/bin/sh
# voice12 PREP chain: waits for each install, then the smoke tests and the recipe checks (all output under voice12).
cd /workspace/taylor/voice12
L=logs; R="sh inst/run12.sh"
w() { n=0; until grep -q INSTALL-DONE $L/inst_$1.log 2>/dev/null; do n=$((n+1)); [ $n -gt 120 ] && { echo "TIMEOUT $1"; return 1; }; sleep 10; done; echo "$1 installed $(date -u +%T)"; }
w help && $R help -I tools/recipes12.py > $L/recipes12.log 2>&1; tail -n 4 $L/recipes12.log
w vox && $R vox -I tools/smoke_vox12.py > $L/smoke_vox12.log 2>&1; grep -E "REPRO|DONE|Error" $L/smoke_vox12.log | tail -n 6
w cbx && $R cbx -I tools/repro_cbx12.py v9r_026 > $L/repro_cbx12.log 2>&1; grep -E "REPRO|Error" $L/repro_cbx12.log | tail -n 3
$R help -I tools/smoke_help12.py > $L/smoke_help12.log 2>&1; grep -E "DONE|Error" $L/smoke_help12.log | tail -n 3
$R help -I tools/repro_ref12.py v9r_026 > $L/repro_ref12.log 2>&1; grep -E "REPRO|Error" $L/repro_ref12.log | tail -n 3
$R help -I tools/sv12.py refs_t50_a145f102=/workspace/taylor/voice11/build_mix/refs/t50_a145f102/v9r_*.wav refs_t50_a145=/workspace/taylor/voice11/build_mix/refs/t50_a145/v9r_*.wav \
   pack_MX6=/workspace/taylor/voice11/build_mix/pack/MX6/l[0-9].wav > $L/sv12_mx6.log 2>&1; grep -E "^SV|SV-DONE|Error" $L/sv12_mx6.log
echo "SMOKE12-DONE $(date -u +%T)"
