#!/bin/bash
# Independent gate re-run on the delivered v16defs files (cross-view step). Outputs only into fix16/defs/xview/gate/.
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
D=$T/fix16/defs; G=$D/xview/gate; TOOLS=$D/tools
cd /tmp
for k in bare clothed; do
  # front: same extra protect / allow-ink as front/work/render.sh
  python3 $TOOLS/gate.py --base $T/fix14/front/${k}_v14.png --composite $D/front/${k}_v16defs.png --layer $D/front/${k}_defs_layer.png \
     --ink $D/front/out/front_${k}_defs_ink.png --change $D/front/${k}_defs_mask.png --view front --kind $k \
     --protect $D/front/masks/protect_strand_L.png --allow-ink $D/front/masks/allow_${k}.png --core-check --out $G/front_${k} > $G/front_${k}.txt 2>&1
  python3 $TOOLS/gate.py --base $T/fix14/back/${k}_v14.png --composite $D/back/${k}_v16defs.png --layer $D/back/${k}_defs_layer.png \
     --ink $D/back/out/back_${k}_defs_ink.png --change $D/back/${k}_defs_mask.png --view back --kind $k --out $G/back_${k} > $G/back_${k}.txt 2>&1
  python3 $TOOLS/gate.py --base $T/fix14/back/${k}_v14.png --composite $D/back/${k}_v16defs.png --layer $D/back/${k}_defs_layer.png \
     --ink $D/back/out/back_${k}_defs_ink.png --change $D/back/${k}_defs_mask.png --view back --kind $k --core-check --g-min-alpha 0.1 --out $G/back_${k}_cc > $G/back_${k}_cc.txt 2>&1
  # herleft: dark layer only (the light layer lightens by design; checked separately)
  python3 $TOOLS/gate.py --base $T/fix14/herleft/${k}_v14.png --composite $G/herleft_${k}_darkonly_composite.png --layer $D/herleft/${k}_defs_layer.png \
     --ink $D/herleft/r2/out/r2_${k}_defs_ink.png --change $D/herleft/${k}_defs_dark_mask.png --view herleft --kind $k --out $G/herleft_${k} > $G/herleft_${k}.txt 2>&1
  python3 $TOOLS/gate.py --base $T/fix14/herleft/${k}_v14.png --composite $G/herleft_${k}_darkonly_composite.png --layer $D/herleft/${k}_defs_layer.png \
     --ink $D/herleft/r2/out/r2_${k}_defs_ink.png --change $D/herleft/${k}_defs_dark_mask.png --view herleft --kind $k --core-check --g-min-alpha 0.1 --out $G/herleft_${k}_cc > $G/herleft_${k}_cc.txt 2>&1
  python3 $TOOLS/gate.py --base $T/fix14/herright/${k}_v14.png --composite $D/herright/${k}_v16defs.png --layer $D/herright/${k}_defs_layer.png \
     --ink $D/herright/r2/out/${k}_defs_ink.png --change $D/herright/${k}_defs_mask.png --view herright --kind $k --out $G/herright_${k} > $G/herright_${k}.txt 2>&1
  python3 $TOOLS/gate.py --base $T/fix14/herright/${k}_v14.png --composite $D/herright/${k}_v16defs.png --layer $D/herright/${k}_defs_layer.png \
     --ink $D/herright/r2/out/${k}_defs_ink.png --change $D/herright/${k}_defs_mask.png --view herright --kind $k --core-check --g-min-alpha 0.1 --out $G/herright_${k}_cc > $G/herright_${k}_cc.txt 2>&1
done
for f in $G/*.txt; do echo "== $(basename $f)"; grep -E "RESULT" $f; done
