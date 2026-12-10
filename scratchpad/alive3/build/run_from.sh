#!/bin/sh
# Every check for Taylor live, in order: the unit suites of each part, then the browser tests with a pretend brain.
#   sh tests/run.sh           unit + e2e (no network, no key; scratch data under LIVE2/testdata, never live/data)
#   sh tests/run.sh --live    also the live smokes against the real brain (his upgrade, Free will, Safety, relationships from zero; costs Venice credits;
#                             a9_head.mjs is manual)
set -e
cd "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live"
LIVE2="${TAYLOR_LIVE2:-/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2}"
export TAYLOR_LIVE2="$LIVE2"
export PYTHONPYCACHEPREFIX="$LIVE2/pycache"
mkdir -p "$LIVE2/testdata" "$LIVE2/shots"
# (A1) the tests that came before his closed life never start a runner (a page's claim would wait 3 s for one); the new
# e2e files below turn it on for their own serve.py
export TAYLOR_NO_RUNNER=1

echo "== e2e, part A: his life with the app closed (the runner, the handoff, the phone senses, the Permissions page) =="
for f in runner/*.mjs; do node --check "$f"; done
PATH="$PWD/tests/stubs/bin:$PATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 \
  tests/e2e/handoff.e2e.mjs tests/e2e/closed.e2e.mjs tests/e2e/senses.e2e.mjs tests/e2e/perms.e2e.mjs

if [ "$1" = "--live" ]; then
  echo "== live smoke: his upgrade and five exchanges with the real brain (costs Venice credits, capped) =="
  node tests/live/smoke_him.mjs
  echo "== live smoke: the owner's Free will switch on and off with the real brain (at most 10 calls, 0.40 USD) =="
  node tests/live/smoke_freewill.mjs
  echo "== live smoke: the owner's Safety switch off and on with the real brain (at most 14 calls, 0.30 USD) =="
  node tests/live/smoke_safety.mjs
  echo "== live smoke: relationships from zero, a guest and the her-era copy with the real brain (spend capped in the script) =="
  # the her-era house has quiet hours and the browser clock otherwise reads UTC: run it on the phone's own zone
  TZ=America/Chicago node tests/live/smoke_alive2.mjs
fi
echo "== all green =="
