#!/bin/sh
# wait until a pod-side shell test succeeds (polls every 20 s, max $2 seconds)
HERE="$(cd "$(dirname "$0")" && pwd)"
max=${2:-900}; t=0
until sh "$HERE/pexec.sh" "$1" >/dev/null 2>&1; do t=$((t+20)); [ $t -gt $max ] && { echo TIMEOUT; exit 1; }; sleep 20; done; echo OK $(date -u +%T)
