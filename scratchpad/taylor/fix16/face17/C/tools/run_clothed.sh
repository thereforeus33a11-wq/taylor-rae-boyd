#!/bin/bash
# candidate C pipeline for one kind (stages s4b..s6); s1-s4a run separately
set -e
K=${1:-clothed}
cd "$(dirname "$0")/.."
python3 tools/s4b_face.py $K work/s4a_$K.png
python3 ../tools/freckles.py place --base work/s4b_$K.png --labels work/s1_${K}_labels.png --bank ../work/frk/v14bank --out work/s4c_$K --layout v14map --reg ../maps/registration_r1.json --clear-old --contrast 0.65 --tint 0.6 --max-area 12 --protect work/s4a_${K}_eyehull.png | tail -1
python3 ../tools/freckles.py place --base work/s4c_${K}_result.png --labels work/s1_${K}_labels.png --bank ../work/frk/v14bank --out work/s4d_$K --layout targets --targets work/r1_targets.json --contrast 0.65 --tint 0.6 --max-area 12 --min-gap 2 --flat-tol 14 --protect work/s4a_${K}_eyehull.png | tail -1
python3 tools/s5_hair.py $K work/s4d_${K}_result.png work/s5_$K.png
python3 tools/s6_visor.py $K
python3 tools/s7_chin_neck.py $K work/s6_$K.png work/s7_$K.png
