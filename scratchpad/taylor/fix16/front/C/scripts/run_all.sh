#!/bin/bash
# Rebuild artist C's result from v14 (no image model; v14 pixels only).
# Run from anywhere: bash fix16/front/C/scripts/run_all.sh
set -e
cd "$(dirname "$0")/.."
python3 scripts/s2_base.py          # feature-free base B0 + freckle dots
python3 scripts/s3_features.py      # feature layers (eye, brow, nose, mouth)
python3 scripts/s4_compose.py       # new face over the bare head
python3 scripts/s5_crown.py         # centre the crown -> work/bare_full.png
python3 scripts/s6_clothed.py       # visor + shadow -> work/clothed_full.png
cp work/bare_full.png bare_v16face.png
cp work/clothed_full.png clothed_v16face.png
python3 scripts/landmarks.py > /dev/null
for n in bare clothed; do
  python3 ../tools/qgate.py ${n}_v16face.png --json qgate_${n}.json
  python3 ../tools/straight.py ${n}_v16face.png --landmarks landmarks_${n}.json \
      --overlay guides_straight_${n}.png --json straight_${n}.json
  python3 ../tools/straight.py ${n}_v16face.png --json work/straight_auto_${n}.json \
      --overlay z/straight_auto_${n}.png > work/straight_auto_${n}.txt || true
done
python3 scripts/s7_compare.py
