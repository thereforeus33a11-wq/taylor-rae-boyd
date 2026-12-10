#!/bin/sh
# Full suite on the patched fresh copy of base: every section run (set +e), TZ=America/Chicago, dummy key in a trap.
A=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3
L="$A/applytest/live"
K="$L/venice_key.txt"
trap 'rm -f "$K"' EXIT INT TERM
if [ -e "$K" ] || [ -e "$A/live/venice_key.txt" ]; then echo "key file already there; refusing"; exit 2; fi
printf 'dummy' > "$K"
mkdir -p "$A/applytest/live2"
cd "$L" && sed -e 's/^set -e$/set +e/' -e "s#^cd \"\$(dirname \"\$0\")/..\"#cd \"$L\"#" tests/run.sh > "$A/applytest/run_nosete.sh"
grep -n '^set\|^cd ' "$A/applytest/run_nosete.sh"
TAYLOR_LIVE2="$A/applytest/live2" TZ=America/Chicago sh "$A/applytest/run_nosete.sh"
rc=$?
rm -f "$K"
[ -e "$K" ] && echo "WARNING key still present" || echo "key file removed"
[ -e "$A/live/venice_key.txt" ] && echo "WARNING work copy key present" || echo "work copy key absent"
exit $rc
