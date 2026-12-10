#!/bin/bash
# render + gate both front images (fix round 2). usage: render.sh [strokes_dir] [outdir]
# The chest protect is automatic now (fix16/chest/mask_v16chest.png exists); the head/neck protect is
# automatic (fix16/front/measure/allowed_mask.png); the hair-strand protect is passed here.
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
TOOLS=$T/fix16/defs/tools
F=$T/fix16/defs/front
SD=${1:-$F}
OUT=${2:-$F/out}
mkdir -p $OUT
for k in bare clothed; do
  python3 $TOOLS/defline.py --base $T/fix14/front/${k}_v14.png --strokes $SD/${k}_strokes.json --out $OUT/front_${k}_defs \
     --view front --kind $k --protect $F/masks/protect_strand_L.png --quiet
  python3 $TOOLS/gate.py --base $T/fix14/front/${k}_v14.png --prefix $OUT/front_${k}_defs --view front --kind $k \
     --protect $F/masks/protect_strand_L.png --allow-ink $F/masks/allow_${k}.png --core-check
done
