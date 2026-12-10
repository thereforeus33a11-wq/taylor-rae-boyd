#!/bin/sh
# waitpod.sh REMOTE_FILE MARKER [MAX_S]: poll the pod (exec only) until MARKER or a failure signature shows in REMOTE_FILE.
cd /home/user/kyoko-agent/taylor/voice_pod
F=$1; M=$2; MAX=${3:-1800}; t=0
until timeout 60 python3 podio.py exec 8qzmd1xtpmuebs "grep -qE '$M|Traceback|Error|Killed|TIMEOUT' $F" >/dev/null 2>&1; do
  sleep 20; t=$((t+20)); [ $t -gt $MAX ] && { echo "WAIT-TIMEOUT $F"; exit 1; }
done
timeout 60 python3 podio.py exec 8qzmd1xtpmuebs "tail -n 60 $F"
