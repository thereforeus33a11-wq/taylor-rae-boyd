#!/bin/sh
# verifier's full run: dummy key in a trap, TZ=America/Chicago, own scratch LIVE2; set -e removed so every section runs
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live
V=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/verify
K="$L/venice_key.txt"
trap 'rm -f "$K"; [ -e "$K" ] && echo "WARNING key still present" || echo "key file removed"' EXIT INT TERM
if [ -e "$K" ]; then echo "key file already there; refusing"; trap - EXIT; exit 2; fi
printf 'dummy' > "$K"
MODE="$1"
if [ "$MODE" = "nosete" ]; then
  sed -e 's/^set -e$/set +e/' -e "s|^cd \"\$(dirname \"\$0\")/..\"|cd \"$L\"|" "$L/tests/run.sh" > "$V/run_nosete.sh"
  cd "$L" && TAYLOR_LIVE2=$V/live2 TZ=America/Chicago sh "$V/run_nosete.sh"
else
  cd "$L" && TAYLOR_LIVE2=$V/live2 TZ=America/Chicago sh tests/run.sh
fi
echo "exit=$?"
