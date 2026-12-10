#!/usr/bin/env bash
# waitall.sh <pod> <name...>: waits until every inst_<name>.log has INSTALL-DONE (or its script is gone). Prints status.
P=$1; shift; cd /home/user/kyoko-agent/taylor/voice_pod
while true; do
  out=$(python3 podio.py exec $P "cd /workspace/taylor/voice7/logs; for n in $*; do if grep -q 'INSTALL-DONE\|CUDA128-DONE' inst_\$n.log 2>/dev/null; then echo \"\$n DONE\"; elif pgrep -f \"inst_\$n.sh\" >/dev/null; then echo \"\$n RUNNING\"; else echo \"\$n DEAD\"; fi; done; df -h / | tail -n 1" 25 2>&1)
  echo "$(date -u +%H:%M:%S) $(echo "$out" | tr '\n' ' ')"
  echo "$out" | grep -q RUNNING || break
  sleep 60
done
