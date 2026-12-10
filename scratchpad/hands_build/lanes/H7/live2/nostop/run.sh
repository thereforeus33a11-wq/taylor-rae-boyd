#!/bin/sh
# Every check for Taylor live, in order: the unit suites of each part, then the browser tests with a pretend brain.
# The hands parts (tests/unit/hands/, tests/e2e/hands_*.e2e.mjs) are picked up by glob: a new file there runs with no
# edit here. Every other suite lists its files by name (tests/unit/hands/runners.test.mjs fails on a file no runner runs).
#   sh tests/run.sh           unit + e2e (no network, no key; scratch data under LIVE2/testdata, never live/data)
#   sh tests/run.sh --live    also the live smokes against the real brain (his upgrade, Free will, Safety, relationships from zero; costs Venice credits;
#                             a9_head.mjs is manual)
set +e
cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H7/app
LIVE2="${TAYLOR_LIVE2:-/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/live2}"
export TAYLOR_LIVE2="$LIVE2"
export PYTHONPYCACHEPREFIX="$LIVE2/pycache"
mkdir -p "$LIVE2/testdata" "$LIVE2/shots"
# (A1) the tests that came before his closed life never start a runner (a page's claim would wait 3 s for one); the new
# e2e files below turn it on for their own serve.py
export TAYLOR_NO_RUNNER=1

echo "== unit: mind (assembly, parser, trace checks, speech pass, scheduler, records) =="
sh /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H7/live2/nostop/unit_mind_run.sh
echo "== unit: life + senses (clock, governor, probe, server, kill switches in Chromium) =="
sh /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H7/live2/nostop/unit_life_run.sh
echo "== unit: alive (the owner's settings on the server, the fit-check glance) =="
python3 -B tests/unit/alive/test_settings.py
python3 -B tests/unit/alive/test_glance.py
echo "== unit: alive, part A (one mind at a time, the runner's supervision, spend, texts and replies, senses, hands, permissions, quiet hours) =="
# the stub Termux:API commands come first on PATH for these only: every other test keeps the phone with no Termux
STUBPATH="$PWD/tests/stubs/bin:$PATH"
for t in test_quiet test_lease test_supervisor test_spend test_notify test_reply test_senses test_hands test_perms; do
  PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" python3 -B "tests/unit/alive/$t.py"
done
echo "== unit: hands (his hands on his own phone: every file in tests/unit/hands, by glob) =="
PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" sh /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H7/live2/nostop/unit_hands_run.sh
echo "== unit: body (touch, mirror, features, the retired wall/snap machinery, rig in Chromium) =="
sh /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H7/live2/nostop/unit_body_run.sh
echo "== unit: look (what he has on, his dress action, the server's copy) =="
sh /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H7/live2/nostop/unit_look_run.sh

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
