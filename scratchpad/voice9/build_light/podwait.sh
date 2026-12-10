#!/bin/sh
# podwait.sh LOG PATTERN MAXMIN: poll a pod log until PATTERN (grep -E) appears; print its tail.
LOG=$1; PAT=$2; MAX=${3:-30}; n=0
while [ $n -lt $((MAX*2)) ]; do
  out=$(cd /tmp && timeout 60 python3 /home/user/kyoko-agent/taylor/voice_pod/podio.py exec mcqzj38h4ilxc9 "tail -c 3000 $LOG" 2>/dev/null)
  if echo "$out" | grep -qE "$PAT"; then echo "$out" | tail -40; exit 0; fi
  n=$((n+1)); sleep 30
done
echo "TIMEOUT"; echo "$out" | tail -20
