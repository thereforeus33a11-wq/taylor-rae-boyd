#!/bin/bash
# render + gate both images
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
TOOLS=$T/fix16/defs/tools; H=$T/fix16/defs/herright
python3 $H/work/gen.py > /dev/null || exit 1
for k in bare clothed; do
  python3 $TOOLS/defline.py --base $T/fix14/herright/${k}_v14.png --strokes $H/${k}_strokes.json --out $H/out/${k}_defs --view herright --kind $k --quiet || exit 1
  python3 $TOOLS/gate.py --base $T/fix14/herright/${k}_v14.png --prefix $H/out/${k}_defs --view herright 2>&1 | tail -25
done
