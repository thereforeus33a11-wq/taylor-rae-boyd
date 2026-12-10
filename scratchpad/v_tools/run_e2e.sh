#!/bin/sh
# independent check of the merged tree (byte copy of merge_a3/live): e2e part A, then the main e2e list.
# dummy key in a trap, TZ=America/Chicago, own LIVE2. Every file runs.
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live
trap 'rm -f /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live/venice_key.txt; if [ -e /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live/venice_key.txt ]; then echo "WARNING key still present"; else echo "key file removed"; fi' EXIT INT TERM
if [ -e "$L/venice_key.txt" ]; then echo "key file already there; refusing"; trap - EXIT; exit 2; fi
printf 'dummy' > "$L/venice_key.txt"
export TZ=America/Chicago
export TAYLOR_LIVE2=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live2
export PYTHONPYCACHEPREFIX="$TAYLOR_LIVE2/pycache"
export TAYLOR_NO_RUNNER=1
mkdir -p "$TAYLOR_LIVE2/testdata" "$TAYLOR_LIVE2/shots"
cd "$L" || exit 3
sec() { echo; echo "######## $*"; }
res() { echo "######## RESULT rc=$1 :: $2"; }
for f in runner/*.mjs; do node --check "$f" || echo "SYNTAX FAIL $f"; done
for t in handoff closed senses perms; do
  sec "e2e A $t"
  PATH="$PWD/tests/stubs/bin:$PATH" TAYLOR_STUB_DIR="$TAYLOR_LIVE2/testdata/stubs" node --test --test-concurrency=1 tests/e2e/$t.e2e.mjs
  res $? "e2e A $t"
done
if [ "$1" = "main" ]; then
  for t in setup identity A2 A3 A4 A5 retired spont clean views review upgrade freewill safety people look settings_model; do
    sec "e2e $t"
    node --test --test-concurrency=1 tests/e2e/$t.e2e.mjs
    res $? "e2e $t"
  done
fi
echo "ALL E2E SECTIONS DONE"
