#!/bin/sh
# PLAN13 11.6: the one pre-registered gate-1 fix (formant +0.03) on every voice that failed gate 1, re-check on 3 new seeds, meter.
cd /workspace/taylor/voice13; L=logs; H="sh inst/run13.sh help -I"
FX="C2_P C3_G C3_P C4_P C4_B C5_G C5_P C5_B C6_G C6_P C6_B C7_G C7_P"
$H tools/fix103.py $FX > $L/fix103.log 2>&1; grep -c FIX103 $L/fix103.log
CANDS=res/cands_fix.json SEEDS=1334,1335,1336 TAG=fix $H tools/g1_13.py > $L/g1fix.log 2>&1; grep "pass" $L/g1fix.log | grep -v "^ctl" | cut -c1-260
ls build/*_f103/*.wav | sed 's#^#/workspace/taylor/voice13/#' > res/list_fix.txt; sh inst/meter13.sh packfix res/list_fix.txt 32 > $L/meter_fix.log 2>&1; $H tools/msum13.py packfix
echo "G1FIX-DONE $(date -u +%T)"
