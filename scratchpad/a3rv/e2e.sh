#!/bin/sh
K="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt"
if [ -e "$K" ]; then echo "key file already there; refusing"; exit 2; fi
trap 'rm -f "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt"' EXIT INT TERM
printf 'dummy' > "$K"
L2="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live2"
cd "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live" && env -u VENICE_API_KEY TAYLOR_LIVE2="$L2" PYTHONPYCACHEPREFIX="$L2/pycache" TAYLOR_NO_RUNNER=1 TMPDIR=/dev/shm/a3fix_tmp TZ=America/Chicago node --test --test-concurrency=1 "$@"
rc=$?
rm -f "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt"
[ -e "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt" ] && echo "WARNING key still present" || echo "key file removed"
exit $rc
