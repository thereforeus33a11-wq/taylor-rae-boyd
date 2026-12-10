#!/usr/bin/env bash
# Self-test of the outline tools on two v14 regions (writes only into this folder).
#   1. front bare, her right ankle/shin outer edge (image-left), x 582..640, y 2060..2366 (down to the little toe, where the old band ends)
#   2. back bare, right heel bottom, x 880..1065, y 2285..2425 (with two small inward pushes, P4)
# For each: reink -> gate -> detect (before and after) -> 4x before/after crops (crops4x.py).
# Also: curves-JSON round trip (must be pixel-identical) and a chained clean.py fix with an accumulated change mask.
set -euo pipefail
SCR=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
T=$SCR/fix16/outline/tools
ST=$T/selftest
FRONT=$SCR/fix14/front/bare_v14.png
BACK=$SCR/fix14/back/bare_v14.png
cd "$T"

echo "== 1. front-bare ankle"
python3 reink.py --base "$FRONT" --out "$ST" --name ankle --box 582 2060 640 2366 --pick 612,2230 --smooth 80
python3 gate.py --base "$FRONT" --result "$ST/ankle_result.png" --change "$ST/ankle_change.png" \
    --view front --kind bare --out "$ST" --name ankle || echo "ankle gate FAIL"
python3 detect.py "$FRONT" --out "$ST" --name ankle_before --roi 560 2040 665 2365 --no-blotch --top 20 >/dev/null
python3 detect.py "$ST/ankle_result.png" --out "$ST" --name ankle_after --roi 560 2040 665 2365 --no-blotch --top 20 >/dev/null

echo "== 2. back-bare heel"
python3 reink.py --base "$BACK" --out "$ST" --name heel --box 880 2285 1065 2425 --pick 975,2405 --smooth 40 \
    --push 901,2355,-6,30 --push 1047,2360,-7,30
python3 gate.py --base "$BACK" --result "$ST/heel_result.png" --change "$ST/heel_change.png" \
    --view back --kind bare --out "$ST" --name heel || echo "heel gate FAIL"
python3 detect.py "$BACK" --out "$ST" --name heel_before --roi 860 2240 1085 2440 --no-blotch --top 20 >/dev/null
python3 detect.py "$ST/heel_result.png" --out "$ST" --name heel_after --roi 860 2240 1085 2440 --no-blotch --top 20 >/dev/null

echo "== 3. JSON round trip (unedited curves JSON must reproduce the result exactly)"
cp "$ST/heel_curves.json" "$ST/heel_rt.json"
python3 reink.py --base "$BACK" --out "$ST" --name heel_rt --from-json "$ST/heel_rt.json"
python3 "$ST/crops4x.py" --compare "$ST/heel_result.png" "$ST/heel_rt_result.png"

echo "== 4. chained fix on the same view: clean the purple-grey smear on the front hip of the ankle result,"
echo "      accumulate the change masks, and gate the chain against the untouched v14 base"
python3 clean.py --base "$ST/ankle_result.png" --out "$ST" --name chain_hip --box 690 935 775 1005 \
    --protect "$T/masks/protect_front_bare.png" --accumulate "$ST/ankle_change.png"
python3 gate.py --base "$FRONT" --result "$ST/chain_hip_result.png" --change "$ST/chain_hip_change.png" \
    --view front --kind bare --out "$ST" --name chain || echo "chain gate FAIL"

echo "== 5. 4x crops"
python3 "$ST/crops4x.py" --base "$FRONT" --result "$ST/ankle_result.png" --out "$ST/ankle_4x_top.png" --box 580 2040 640 2210
python3 "$ST/crops4x.py" --base "$FRONT" --result "$ST/ankle_result.png" --out "$ST/ankle_4x_bottom.png" --box 578 2210 640 2372
python3 "$ST/crops4x.py" --base "$BACK" --result "$ST/heel_result.png" --out "$ST/heel_4x.png" --box 880 2300 1068 2428
# 8x at the cut ends (seams) and at the heel's left junction / stripe end
python3 "$ST/crops4x.py" --base "$FRONT" --result "$ST/ankle_result.png" --out "$ST/ankle_8x_seam_top.png" --box 580 2035 640 2090 --scale 8
python3 "$ST/crops4x.py" --base "$FRONT" --result "$ST/ankle_result.png" --out "$ST/ankle_8x_seam_bottom.png" --box 575 2320 635 2380 --scale 8
python3 "$ST/crops4x.py" --base "$BACK" --result "$ST/heel_result.png" --out "$ST/heel_8x_seam_left.png" --box 896 2270 952 2340 --scale 8
python3 "$ST/crops4x.py" --base "$BACK" --result "$ST/heel_result.png" --out "$ST/heel_8x_seam_right.png" --box 1000 2262 1066 2330 --scale 8
echo "done: see $ST/*_gate.txt and $ST/*_4x*.png"
