#!/bin/sh
# pull one packed variant (24 kHz line files, montage, halves, pick.json) from the pod into build_gruff/<id>/
B=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/build_gruff
POD=$(cat /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/POD.txt)
cd /tmp
for v in "$@"; do
  mkdir -p $B/$v
  for f in l0 l1 l2 l3 l4 l5 l6 l7 l8 l9 montage_all10 half_1to5 half_6to10; do
    python3 -I /home/user/kyoko-agent/taylor/voice_pod/podio.py down $POD /workspace/taylor/voice12/build_gruff/$v/$f.wav $B/$v/$f.wav | grep -v "chunks," | grep -c OK | sed "s/^/$v $f ok=/"
  done
  python3 -I /home/user/kyoko-agent/taylor/voice_pod/podio.py down $POD /workspace/taylor/voice12/build_gruff/$v/pick.json $B/$v/pick.json | grep -c OK | sed "s/^/$v pick.json ok=/"
done
