#!/bin/sh
# Smoke tests, one short line each (his line 2), cloned from OUR generated clip only; VC target = the licensed partner clip.
cd /workspace/taylor/voice11
sh inst/run11.sh cbx -I tools/smoke_cbx.py /workspace/taylor/voice10/partner/clips/p345_c01.wav > logs/smoke_cbx.log 2>&1
sh inst/run11.sh vox -I tools/smoke_vox.py > logs/smoke_vox.log 2>&1
sh inst/run11.sh help -I tools/smoke_help.py > logs/smoke_help.log 2>&1
echo SMOKE11-DONE
