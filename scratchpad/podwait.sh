#!/usr/bin/env bash
# podwait.sh <pod> <log> <done-marker> <process pattern>: waits until the marker is in the log (exit 0)
# or the process is gone without it (exit 1). Prints the log tail either way.
P=$1; LOG=$2; MARK=$3; PAT=$4
cd /home/user/kyoko-agent/taylor/voice_pod
while true; do
  out=$(python3 podio.py exec $P "grep -q '$MARK' $LOG && echo __DONE__; pgrep -f '$PAT' >/dev/null && echo __ALIVE__; tail -c 1500 $LOG" 25 2>&1)
  if echo "$out" | grep -q __DONE__; then echo "$out" | tail -15; exit 0; fi
  if ! echo "$out" | grep -q __ALIVE__ && ! echo "$out" | grep -q 'HTTP\|Error.*urlopen'; then echo "STOPPED WITHOUT $MARK"; echo "$out" | tail -30; exit 1; fi
  sleep 60
done
