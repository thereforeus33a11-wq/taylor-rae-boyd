#!/bin/sh
# After a pod start: base packages, then the engines (cbx = speech engine 1 + the voice-conversion engine, vox = speech
# engine 2), the helper/measuring venv and the small download venv, in parallel (round-11 launch11.sh, voice12 paths).
cd /workspace/taylor/voice12/inst
sh inst_base.sh > ../logs/inst_base.log 2>&1
for n in cbx vox help dl; do sh inst_$n.sh > ../logs/inst_$n.log 2>&1 & done
wait
echo LAUNCH-DONE
