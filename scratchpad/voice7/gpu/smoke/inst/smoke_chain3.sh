#!/bin/sh
# Third pass: Ming with the short prompt, then the helper tests (WER and speaker similarity over every output).
I=/workspace/taylor/voice7/inst; L=/workspace/taylor/voice7/logs
for e in ming help; do echo "=== $e $(date -u +%T)"; sh $I/run7.sh $e $I/smoke_$e.py > $L/smoke_$e.log 2>&1; echo "exit $?"; done
echo SMOKE-CHAIN3-DONE
