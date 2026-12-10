#!/bin/sh
# tests/run.sh's own commands from life on, each section's status logged, not stopping at a failure
cd "$1"
LIVE2="$TAYLOR_LIVE2"
export PYTHONPYCACHEPREFIX="$LIVE2/pycache" TAYLOR_NO_RUNNER=1
mkdir -p "$LIVE2/testdata" "$LIVE2/shots"
STUBPATH="$PWD/tests/stubs/bin:$PATH"
s() { echo "== SECTION $1 =="; }
r() { echo "== RESULT $1 rc=$2 =="; }
s life; sh tests/unit/life/run.sh; r life $?
s alive; python3 -B tests/unit/alive/test_settings.py && python3 -B tests/unit/alive/test_glance.py; r alive $?
for t in test_quiet test_lease test_supervisor test_spend test_notify test_reply test_senses test_hands test_perms; do
  s $t; PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" python3 -B "tests/unit/alive/$t.py"; r $t $?
done
s hands; PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" sh tests/unit/hands/run.sh; r hands $?
s body; sh tests/unit/body/run.sh; r body $?
s look; sh tests/unit/look/run.sh; r look $?
s e2e1; for f in js/*.js; do node --check "$f"; done
node --test --test-concurrency=1 tests/e2e/setup.e2e.mjs tests/e2e/identity.e2e.mjs tests/e2e/A2.e2e.mjs \
  tests/e2e/A3.e2e.mjs tests/e2e/A4.e2e.mjs tests/e2e/A5.e2e.mjs tests/e2e/retired.e2e.mjs tests/e2e/spont.e2e.mjs \
  tests/e2e/clean.e2e.mjs tests/e2e/views.e2e.mjs tests/e2e/review.e2e.mjs tests/e2e/upgrade.e2e.mjs \
  tests/e2e/freewill.e2e.mjs tests/e2e/safety.e2e.mjs tests/e2e/people.e2e.mjs tests/e2e/look.e2e.mjs tests/e2e/settings_model.e2e.mjs; r e2e1 $?
s e2eA; for f in runner/*.mjs; do node --check "$f"; done
PATH="$PWD/tests/stubs/bin:$PATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 \
  tests/e2e/handoff.e2e.mjs tests/e2e/closed.e2e.mjs tests/e2e/senses.e2e.mjs tests/e2e/perms.e2e.mjs; r e2eA $?
s e2eH; ( set -- tests/e2e/hands_*.e2e.mjs; if [ -e "$1" ]; then PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 "$@"; fi ); r e2eH $?
echo "== DONE =="
