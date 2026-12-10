set -e
cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_depth/g2_app
LIVE2=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_depth/g2_live2
export TAYLOR_LIVE2="$LIVE2" PYTHONPYCACHEPREFIX="$LIVE2/pycache" TAYLOR_NO_RUNNER=1
STUBPATH="$PWD/tests/stubs/bin:$PATH"
echo "== e2e rerun: review.e2e.mjs (the #49 eyes on/off race) =="
node --test --test-concurrency=1 tests/e2e/review.e2e.mjs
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
echo "== e2e, mind: how he feels through the runner and back (every tests/e2e/mind_*.e2e.mjs, by glob) =="
(
  set -- tests/e2e/mind_*.e2e.mjs
  if [ -e "$1" ]; then PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 "$@"; fi
)

echo "== tail green =="
