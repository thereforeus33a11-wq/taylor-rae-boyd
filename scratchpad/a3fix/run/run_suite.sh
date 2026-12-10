#!/bin/sh
# a3fix: the full suite (TAYLOR_LIVE2 and TMPDIR on /dev/shm: the root disk is full): every section run (set +e, failures printed), TZ=America/Chicago, the dummy key in a trap.
W="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live"
K="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt"
if [ -e "$K" ]; then echo "key file already there; refusing"; exit 2; fi
trap 'rm -f "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt"' EXIT INT TERM
printf 'dummy' > "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt"
cd "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live" && TAYLOR_LIVE2="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live2" TMPDIR=/dev/shm/a3fix_tmp TZ=America/Chicago bash "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/run/top.sh"
rc=$?
rm -f "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt"
[ -e "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live/venice_key.txt" ] && echo "WARNING key still present" || echo "key file removed"
exit $rc
