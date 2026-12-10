#!/bin/bash
# The installed app's full suite (/home/user/kyoko-agent/taylor/live): every section run (set +e, failures printed),
# TZ=America/Chicago, the dummy key in a trap. Written only if no key file exists; removed by its explicit path.
if [ -e "/home/user/kyoko-agent/taylor/live/venice_key.txt" ]; then echo "key file already there; refusing (not read)"; exit 2; fi
trap 'rm -f "/home/user/kyoko-agent/taylor/live/venice_key.txt"' EXIT INT TERM
printf 'dummy' > "/home/user/kyoko-agent/taylor/live/venice_key.txt"
echo "dummy key written at $(date -u +%FT%TZ)"
cd "/home/user/kyoko-agent/taylor/live" && TAYLOR_LIVE2="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2_a3inst" TZ=America/Chicago bash "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/run_installed/top.sh"
rc=$?
rm -f "/home/user/kyoko-agent/taylor/live/venice_key.txt"
[ -e "/home/user/kyoko-agent/taylor/live/venice_key.txt" ] && echo "WARNING key still present" || echo "key file removed"
echo "suite done at $(date -u +%FT%TZ) rc=$rc"
exit $rc
