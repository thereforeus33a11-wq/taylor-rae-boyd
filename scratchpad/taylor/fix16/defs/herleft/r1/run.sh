#!/bin/bash
# fix round 1: build strokes, render both kinds from the v14 bases, gate, copy finals
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
TOOLS=$T/fix16/defs/tools; H=$T/fix16/defs/herleft
python3 $H/work/build_strokes.py || exit 1
for k in bare clothed; do
  python3 $TOOLS/defline.py --base $T/fix14/herleft/${k}_v14.png --strokes $H/${k}_strokes.json --out $H/out/r1_${k}_defs --view herleft --kind $k --quiet || exit 1
  python3 $TOOLS/gate.py --base $T/fix14/herleft/${k}_v14.png --prefix $H/out/r1_${k}_defs --view herleft --kind $k --g-min-alpha 0.1 --core-check --out $H/out/r1_${k}_gate > $H/out/r1_${k}_gate.txt 2>&1
  echo "== $k: $(tail -1 $H/out/r1_${k}_gate.txt)"
done
