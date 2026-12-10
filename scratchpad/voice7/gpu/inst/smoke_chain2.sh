#!/bin/sh
# Second pass: Ming and helper smoke tests after the fixes, then ZONOS3 through the in-process reference generator.
I=/workspace/taylor/voice7/inst; L=/workspace/taylor/voice7/logs
for e in ming help; do echo "=== $e $(date -u +%T)"; sh $I/run7.sh $e $I/smoke_$e.py > $L/smoke_$e.log 2>&1; echo "exit $?"; done
echo "=== z3ref $(date -u +%T)"
. $I/env7.sh; export FLA_TILELANG=0 ZONOS3_USE_TRAINING_SONIC_EXPERTS=0
cd /root/tl/ZONOS3-Mini && .venv/bin/python $I/smoke_z3ref.py > $L/smoke_z3ref.log 2>&1; echo "exit $?"
echo SMOKE-CHAIN2-DONE
