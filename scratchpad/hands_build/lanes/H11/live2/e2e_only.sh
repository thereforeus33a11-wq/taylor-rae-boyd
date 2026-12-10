cd "$1"
LIVE2="${TAYLOR_LIVE2:-/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/live2}"
export TAYLOR_LIVE2="$LIVE2"
export PYTHONPYCACHEPREFIX="$LIVE2/pycache"
mkdir -p "$LIVE2/testdata" "$LIVE2/shots"
# (A1) the tests that came before his closed life never start a runner (a page's claim would wait 3 s for one); the new
# e2e files below turn it on for their own serve.py
export TAYLOR_NO_RUNNER=1
STUBPATH="$PWD/tests/stubs/bin:$PATH"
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

echo "== all green (e2e) =="
