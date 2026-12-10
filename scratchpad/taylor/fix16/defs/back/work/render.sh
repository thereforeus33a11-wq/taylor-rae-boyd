#!/bin/bash
# Render both back images from the v14 bases with the shared defline.py, then gate them.
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
TOOLS=$T/fix16/defs/tools; B=$T/fix16/defs/back
set -e
for k in bare clothed; do
  python3 $TOOLS/defline.py --base $T/fix14/back/${k}_v14.png --strokes $B/${k}_strokes.json --out $B/out/back_${k}_defs --view back --kind $k --quiet
done
if [ "$1" == "gate" ]; then
  for k in bare clothed; do
    python3 $TOOLS/gate.py --base $T/fix14/back/${k}_v14.png --prefix $B/out/back_${k}_defs --view back --kind $k 2>&1 | grep -E "RESULT|FAIL|pass\]|INFO\] G" 
  done
fi
