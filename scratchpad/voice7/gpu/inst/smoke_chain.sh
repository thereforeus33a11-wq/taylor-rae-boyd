#!/bin/sh
# Runs the four Python-API smoke tests one after another (each in its own venv), then prints SMOKE-CHAIN-DONE.
I=/workspace/taylor/voice7/inst
for e in vox cbx ming help; do echo "=== $e $(date -u +%T)"; sh $I/run7.sh $e $I/smoke_$e.py > /workspace/taylor/voice7/logs/smoke_$e.log 2>&1; echo "exit $?"; done
echo SMOKE-CHAIN-DONE
