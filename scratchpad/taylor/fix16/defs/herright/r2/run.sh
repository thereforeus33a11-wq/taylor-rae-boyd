#!/bin/bash
# round 2: strokes + soft shade maps -> render -> gate (standard and --core-check), both images, into r2/out
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
TOOLS=$T/fix16/defs/tools; H=$T/fix16/defs/herright; O=$H/r2/out
mkdir -p $O; cd /tmp
python3 $H/r2/gen.py herright || exit 1
for k in bare clothed; do
  python3 $TOOLS/defline.py --base $T/fix14/herright/${k}_v14.png --strokes $H/${k}_strokes.json --out $O/${k}_defs --view herright --kind $k --quiet || exit 1
  python3 $TOOLS/gate.py --base $T/fix14/herright/${k}_v14.png --prefix $O/${k}_defs --view herright > $O/${k}_gate.txt 2>&1
  python3 $TOOLS/gate.py --base $T/fix14/herright/${k}_v14.png --prefix $O/${k}_defs --view herright --core-check --g-min-alpha 0.1 --out $O/${k}_gatecc > $O/${k}_gatecc.txt 2>&1
  echo "== $k"; grep -E "PASS|FAIL" $O/${k}_gate.txt | tail -3; grep -E "^ *(\[|G2|RESULT)|PASS|FAIL" $O/${k}_gatecc.txt | tail -2
done
