#!/bin/sh
# One or more e2e files on alive3/live with the dummy key written and removed in a trap: sh runone.sh tests/e2e/x.e2e.mjs ...
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live
B=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/build
K="$L/venice_key.txt"
trap 'rm -f "$K"' EXIT INT TERM
if [ -e "$K" ]; then echo "key file already there; refusing"; exit 2; fi
printf 'dummy' > "$K"
cd "$L" && TAYLOR_NO_RUNNER=1 TAYLOR_LIVE2=$B/live2 PYTHONPYCACHEPREFIX=$B/live2/pycache TZ=America/Chicago node --test --test-concurrency=1 "$@"
rc=$?
rm -f "$K"
[ -e "$K" ] && echo "WARNING key still present" || echo "key file removed"
exit $rc
