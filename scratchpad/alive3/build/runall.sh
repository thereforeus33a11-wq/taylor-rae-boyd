#!/bin/sh
# The full suite with every section run (set +e), the dummy key written and removed in a trap.
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live
K="$L/venice_key.txt"
trap 'rm -f "$K"' EXIT INT TERM
if [ -e "$K" ]; then echo "key file already there; refusing"; exit 2; fi
printf 'dummy' > "$K"
cd "$L" && TAYLOR_LIVE2=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/build/live2 TZ=America/Chicago sh /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/build/run_all_nosete.sh
rc=$?
rm -f "$K"
[ -e "$K" ] && echo "WARNING key still present" || echo "key file removed"
exit $rc
