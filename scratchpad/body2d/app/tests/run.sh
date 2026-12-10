#!/bin/sh
# Every check for Taylor live, in order: the unit suites of each part, then the browser tests with a pretend brain.
#   sh tests/run.sh           unit + e2e (no network, no key; scratch data under LIVE2/testdata, never live/data)
#   sh tests/run.sh --live    also the live smokes against the real brain (his upgrade, Free will, Safety, relationships from zero; costs Venice credits;
#                             a9_head.mjs is manual)
set -e
cd "$(dirname "$0")/.."
LIVE2="${TAYLOR_LIVE2:-/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2}"
export TAYLOR_LIVE2="$LIVE2"
export PYTHONPYCACHEPREFIX="$LIVE2/pycache"
mkdir -p "$LIVE2/testdata" "$LIVE2/shots"

echo "== unit: mind (assembly, parser, trace checks, speech pass, scheduler, records) =="
sh tests/unit/mind/run.sh
echo "== unit: life + senses (clock, governor, probe, server, kill switches in Chromium) =="
sh tests/unit/life/run.sh
echo "== unit: body (touch, mirror, features, the retired wall/snap machinery, rig in Chromium) =="
sh tests/unit/body/run.sh
echo "== unit: look (what he has on, his dress action, the server's copy) =="
sh tests/unit/look/run.sh

echo "== e2e (Chromium at 412x870, mocked brain) =="
for f in js/*.js; do node --check "$f"; done
node --test --test-concurrency=1 tests/e2e/setup.e2e.mjs tests/e2e/identity.e2e.mjs tests/e2e/A2.e2e.mjs \
  tests/e2e/A3.e2e.mjs tests/e2e/A4.e2e.mjs tests/e2e/A5.e2e.mjs tests/e2e/retired.e2e.mjs tests/e2e/spont.e2e.mjs \
  tests/e2e/clean.e2e.mjs tests/e2e/views.e2e.mjs tests/e2e/review.e2e.mjs tests/e2e/upgrade.e2e.mjs \
  tests/e2e/freewill.e2e.mjs tests/e2e/safety.e2e.mjs tests/e2e/people.e2e.mjs tests/e2e/look.e2e.mjs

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
