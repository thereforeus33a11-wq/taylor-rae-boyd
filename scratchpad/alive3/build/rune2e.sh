#!/bin/sh
# Runs the given part A e2e files with the dummy key and the stub Termux:API set on PATH; removes the key in a trap.
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live
K="$L/venice_key.txt"
trap 'rm -f "$K"' EXIT INT TERM
if [ -e "$K" ]; then echo "key file already there; refusing"; exit 2; fi
printf 'dummy' > "$K"
LIVE2=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/build/live2
cd "$L" && TAYLOR_LIVE2=$LIVE2 PYTHONPYCACHEPREFIX=$LIVE2/pycache TAYLOR_NO_RUNNER=1 TZ=America/Chicago PATH="$L/tests/stubs/bin:$PATH" \
  TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 "$@"
rc=$?
rm -f "$K"
[ -e "$K" ] && echo "WARNING key still present" || echo "key file removed"
exit $rc
