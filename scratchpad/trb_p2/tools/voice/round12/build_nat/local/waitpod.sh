#!/bin/sh
# waitpod.sh '<pod shell cmd>' '<grep -E pattern>' [max_s]: poll the pod every 15 s until the cmd output matches; print it.
# Env: TAYLOR_POD_FILE (current pod id)
P=$(cat "${TAYLOR_POD_FILE:?set TAYLOR_POD_FILE}")
PODIO_DIR="$(cd "$(dirname "$0")/../../../pod" && pwd)"
MAX=${3:-900}; t=0
until out=$(cd "$PODIO_DIR" && python3 -I podio.py exec $P "$1" 2>&1) && echo "$out" | grep -Eq "$2"; do
  t=$((t+15)); [ $t -gt $MAX ] && { echo "WAIT-TIMEOUT"; echo "$out" | tail -20; exit 1; }; sleep 15
done
echo "$out"
