#!/bin/sh
# waitpod.sh '<pod shell cmd>' '<grep -E pattern>' [max_s]: poll the pod every 15 s until the cmd output matches; print it.
P=$(cat /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/POD.txt)
MAX=${3:-900}; t=0
until out=$(cd /home/user/kyoko-agent/taylor/voice_pod && python3 -I podio.py exec $P "$1" 2>&1) && echo "$out" | grep -Eq "$2"; do
  t=$((t+15)); [ $t -gt $MAX ] && { echo "WAIT-TIMEOUT"; echo "$out" | tail -20; exit 1; }; sleep 15
done
echo "$out"
