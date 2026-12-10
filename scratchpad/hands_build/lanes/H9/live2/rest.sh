#!/bin/sh
# Every check for Taylor live, in order: the unit suites of each part, then the browser tests with a pretend brain.
# The hands parts (tests/unit/hands/, tests/e2e/hands_*.e2e.mjs) are picked up by glob: a new file there runs with no
# edit here. Every other suite lists its files by name (tests/unit/hands/runners.test.mjs fails on a file no runner runs).
#   sh tests/run.sh           unit + e2e (no network, no key; scratch data under LIVE2/testdata, never live/data)
#   sh tests/run.sh --live    also the live smokes against the real brain (his upgrade, Free will, Safety, relationships from zero; costs Venice credits;
#                             a9_head.mjs is manual)
set -e
cd '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H9/app'
LIVE2="${TAYLOR_LIVE2:-/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/live2}"
export TAYLOR_LIVE2="$LIVE2"
export PYTHONPYCACHEPREFIX="$LIVE2/pycache"
mkdir -p "$LIVE2/testdata" "$LIVE2/shots"
# (A1) the tests that came before his closed life never start a runner (a page's claim would wait 3 s for one); the new
# e2e files below turn it on for their own serve.py
export TAYLOR_NO_RUNNER=1
STUBPATH="$PWD/tests/stubs/bin:$PATH"
echo "== unit: hands (his hands on his own phone: every file in tests/unit/hands, by glob) =="
(
  export PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs"
  node --check js/hands_words.js
  python3 -m py_compile hands/*.py
  set -- tests/unit/hands/*.test.mjs
  if [ -e "$1" ]; then node --test "$@"; fi
  for f in tests/unit/hands/test_*.py; do
    if [ "$f" = tests/unit/hands/test_mount.py ]; then echo "(test_mount.py: the patched copy the request files)"; python3 -B /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H9/live2/mountcheck/test_mount_patched.py; continue; fi
    python3 -B "$f"
  done
  set -- tests/unit/hands/*.browser.mjs
  if [ -e "$1" ]; then node --test --test-concurrency=1 "$@"; fi
)
echo "== unit: body (touch, mirror, features, the retired wall/snap machinery, rig in Chromium) =="
sh tests/unit/body/run.sh
echo "== unit: look (what he has on, his dress action, the server's copy) =="
sh tests/unit/look/run.sh

echo "== e2e (Chromium at 412x870, mocked brain) =="
for f in js/*.js; do node --check "$f"; done
node --test --test-concurrency=1 tests/e2e/setup.e2e.mjs tests/e2e/identity.e2e.mjs tests/e2e/A2.e2e.mjs \
  tests/e2e/A3.e2e.mjs tests/e2e/A4.e2e.mjs tests/e2e/A5.e2e.mjs tests/e2e/retired.e2e.mjs tests/e2e/spont.e2e.mjs \
  tests/e2e/clean.e2e.mjs tests/e2e/views.e2e.mjs tests/e2e/review.e2e.mjs tests/e2e/upgrade.e2e.mjs \
  tests/e2e/freewill.e2e.mjs tests/e2e/safety.e2e.mjs tests/e2e/people.e2e.mjs tests/e2e/look.e2e.mjs tests/e2e/settings_model.e2e.mjs
echo "== e2e, part A: his life with the app closed (the runner, the handoff, the phone senses, the Permissions page) =="
for f in runner/*.mjs; do node --check "$f"; done
PATH="$PWD/tests/stubs/bin:$PATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 \
  tests/e2e/handoff.e2e.mjs tests/e2e/closed.e2e.mjs tests/e2e/senses.e2e.mjs tests/e2e/perms.e2e.mjs
echo "== e2e, hands: his hands on his own phone (every tests/e2e/hands_*.e2e.mjs, by glob) =="
# (in a subshell: set -- here must not take the place of this script's own --live)
(
  set -- tests/e2e/hands_*.e2e.mjs
  if [ -e "$1" ]; then PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 "$@"; fi
)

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
