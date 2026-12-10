#!/bin/bash
# render + gate both front images (fix round 1). usage: render.sh [outdir]
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
TOOLS=$T/fix16/defs/tools
F=$T/fix16/defs/front
OUT=${1:-$F/out}
mkdir -p $OUT
for k in bare clothed; do
  python3 $TOOLS/defline.py --base $T/fix14/front/${k}_v14.png --strokes $F/${k}_strokes.json --out $OUT/front_${k}_defs \
     --view front --kind $k --protect $T/fix16/chest/measure/allowed_mask.png --protect $F/masks/protect_strand_L.png
  python3 $TOOLS/gate.py --base $T/fix14/front/${k}_v14.png --prefix $OUT/front_${k}_defs --view front --kind $k \
     --protect $T/fix16/chest/measure/allowed_mask.png --protect $F/masks/protect_strand_L.png \
     --allow-ink $F/masks/allow_${k}.png
done
