#!/bin/bash
# fetch_G.sh <option> [keys...]: download the pod's redraws (2x) + tile plan + example workflow into trial_G/work/out/<option>
set -u
OPT=$1; shift
KEYS=${*:-c1_face c2_ears_choker c3_hand_cuff c4_belt_navel_hem c5_boot_jeanshem}
G=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_G
P=/home/user/kyoko-agent/taylor/voice_pod/podio.py
POD=k21ecz1u9w8oh1
mkdir -p $G/work/out/$OPT
cd /tmp
for k in $KEYS; do
  python3 -I $P down $POD /root/art/clean_G/out/$OPT/${k}_redraw2x.png $G/work/out/$OPT/${k}_redraw2x.png 2>&1 | tail -1 &
done
python3 -I $P down $POD /root/art/clean_G/out/${OPT}_tiles.json $G/work/out/${OPT}_tiles.json 2>&1 | tail -1 &
python3 -I $P down $POD /root/art/clean_G/out/${OPT}_workflow_example.json $G/code/${OPT}_workflow_example.json 2>&1 | tail -1 &
wait
