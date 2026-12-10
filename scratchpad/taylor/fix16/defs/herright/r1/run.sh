#!/bin/bash
# round 1: clip masks -> strokes -> render -> gate, both images
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
TOOLS=$T/fix16/defs/tools; H=$T/fix16/defs/herright
cd /tmp
[ -f $H/clip/r1_skin_bare.png ] || python3 $H/r1/mkclip_r1.py || exit 1
python3 $H/r1/gen.py || exit 1
for k in bare clothed; do
  python3 $TOOLS/defline.py --base $T/fix14/herright/${k}_v14.png --strokes $H/${k}_strokes.json --out $H/out/${k}_defs --view herright --kind $k --quiet || exit 1
  python3 $TOOLS/gate.py --base $T/fix14/herright/${k}_v14.png --prefix $H/out/${k}_defs --view herright 2>&1 | tail -22
done
# deliverables
for k in bare clothed; do
  cp $H/out/${k}_defs_layer.png $H/${k}_defs_layer.png
  cp $H/out/${k}_defs_change.png $H/${k}_defs_mask.png
  cp $H/out/${k}_defs_composite.png $H/${k}_v16defs.png
done
