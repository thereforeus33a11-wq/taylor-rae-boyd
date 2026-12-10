#!/bin/sh
# run a shell command on the round-13 pod (podio exec, 25 s cap)
cd /tmp && python3 -I /home/user/kyoko-agent/taylor/voice_pod/podio.py exec "$(cat /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/POD.txt)" "$1"
