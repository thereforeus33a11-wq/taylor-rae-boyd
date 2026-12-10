#!/bin/sh
# The merged app's full suite: every section run (set +e, failures printed), TZ=America/Chicago, the dummy key in a trap.
W="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live"
K="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live/venice_key.txt"
if [ -e "$K" ]; then echo "key file already there; refusing"; exit 2; fi
trap 'rm -f "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live/venice_key.txt"' EXIT INT TERM
printf 'dummy' > "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live/venice_key.txt"
cd "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live" && TAYLOR_LIVE2="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live2" TZ=America/Chicago bash "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/run/top.sh"
rc=$?
rm -f "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live/venice_key.txt"
[ -e "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live/venice_key.txt" ] && echo "WARNING key still present" || echo "key file removed"
exit $rc
