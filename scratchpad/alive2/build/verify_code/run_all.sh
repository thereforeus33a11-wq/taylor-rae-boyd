#!/bin/sh
# Adversarial verify of alive2 A+B+C (+ soft-chest avatar). Runs on a COPY of live. No network, no key, no spend.
#   sh run_all.sh [tree] [pre-PhaseA tree]
# Each failing case is a finding (see the verify report); passing cases are the promises that held.
V=$(cd "$(dirname "$0")" && pwd)
T=${1:-/dev/shm/vc/live}
OLD=${2:-/dev/shm/vc/bA/live}
L2=${TAYLOR_LIVE2:-/dev/shm/vc/l2p}
mkdir -p "$V/logs" "$L2"
cd /dev/shm
LIVE=$T node --test "$V/minor_probe.test.mjs" > "$V/logs/minor_probe.log" 2>&1
TZ=UTC LIVE=$T node --test "$V/alloff_mind.test.mjs" > "$V/logs/alloff_mind.log" 2>&1
TZ=UTC LIVE=$T node --test "$V/design_text.test.mjs" > "$V/logs/design_text.log" 2>&1
LIVE=$T node --test "$V/privacy_probe.test.mjs" > "$V/logs/privacy_probe.log" 2>&1
TZ=America/Chicago node "$V/runtime_diff.mjs" "$OLD" "$T" > "$V/logs/runtime_diff.log" 2>&1
LIVE=$T TAYLOR_LIVE2=$L2 PYTHONDONTWRITEBYTECODE=1 python3 -B "$V/server_probe.py" > "$V/logs/server_probe.log" 2>&1
sh "$V/avatar_check.sh" "$T" > "$V/logs/avatar_check.log" 2>&1
python3 -I "$V/doc_check.py" "$T" "$OLD" > "$V/logs/doc_check.log" 2>&1
for f in minor_probe alloff_mind design_text privacy_probe; do printf '%-16s ' $f; grep -E '^# (pass|fail) ' "$V/logs/$f.log" | tr '\n' ' '; echo; done
printf '%-16s ' server_probe; tail -1 "$V/logs/server_probe.log"
printf '%-16s ' avatar; grep -c '^ok' "$V/logs/avatar_check.log" | sed 's/$/ ok/'
printf '%-16s ' doc_check; grep -c '^FAIL' "$V/logs/doc_check.log" | sed 's/$/ FAIL/'
