#!/bin/sh
# wait until a pod-side shell test succeeds (polls every 20 s, max $2 seconds)
max=${2:-900}; t=0
until sh /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/build_gruff/pexec.sh "$1" >/dev/null 2>&1; do t=$((t+20)); [ $t -gt $max ] && { echo TIMEOUT; exit 1; }; sleep 20; done; echo OK $(date -u +%T)
