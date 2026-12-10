#!/bin/sh
# reruns: upgrade.e2e x3 on the byte copy, and the offline-normalized safety.e2e on the second private copy.
# dummy keys in traps (explicit paths), TZ=America/Chicago, own LIVE2s.
K1=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live/venice_key.txt
K2=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk_bt/live/venice_key.txt
trap 'rm -f /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live/venice_key.txt /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk_bt/live/venice_key.txt; for k in /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live/venice_key.txt /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk_bt/live/venice_key.txt; do if [ -e "$k" ]; then echo "WARNING key still present $k"; else echo "key file removed $k"; fi; done' EXIT INT TERM
if [ -e "$K1" ] || [ -e "$K2" ]; then echo "key file already there; refusing"; trap - EXIT; exit 2; fi
printf 'dummy' > "$K1"
printf 'dummy' > "$K2"
export TZ=America/Chicago
export TAYLOR_NO_RUNNER=1
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
echo "######## safety.e2e (offline-normalized copy)"
mkdir -p "$S/v_a3chk_bt/live2/testdata" "$S/v_a3chk_bt/live2/shots"
(cd "$S/v_a3chk_bt/live" && TAYLOR_LIVE2="$S/v_a3chk_bt/live2" PYTHONPYCACHEPREFIX="$S/v_a3chk_bt/live2/pycache" node --test --test-concurrency=1 tests/e2e/safety.e2e.mjs)
echo "######## RESULT rc=$? :: safety offline-normalized"
for i in 1 2 3; do
  echo "######## upgrade.e2e run $i"
  (cd "$S/v_a3chk/live" && TAYLOR_LIVE2="$S/v_a3chk/live2" PYTHONPYCACHEPREFIX="$S/v_a3chk/live2/pycache" node --test --test-concurrency=1 tests/e2e/upgrade.e2e.mjs)
  echo "######## RESULT rc=$? :: upgrade run $i"
done
echo "ALL MORE DONE"
