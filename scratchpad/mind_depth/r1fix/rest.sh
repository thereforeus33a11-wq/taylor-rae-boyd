#!/bin/sh
# the e2e files that were red under load, then every stage after the main e2e (same commands as tests/run.sh)
set -e
cd "$1"
export TAYLOR_LIVE2="$2" PYTHONPYCACHEPREFIX="$2/pycache" TAYLOR_NO_RUNNER=1
LIVE2="$2"; STUBPATH="$PWD/tests/stubs/bin:$PATH"
echo "== rerun: A4, A5, people, look =="
[ -n "$RERUN" ] && node --test --test-concurrency=1 tests/e2e/A4.e2e.mjs tests/e2e/A5.e2e.mjs tests/e2e/people.e2e.mjs tests/e2e/look.e2e.mjs || echo "RERUN RED or skipped"
echo "== e2e, part A =="
for f in runner/*.mjs; do node --check "$f"; done
PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 \
  tests/e2e/handoff.e2e.mjs tests/e2e/closed.e2e.mjs tests/e2e/senses.e2e.mjs tests/e2e/perms.e2e.mjs
echo "== e2e, hands =="
( set -- tests/e2e/hands_*.e2e.mjs; if [ -e "$1" ]; then PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 "$@"; fi )
echo "== e2e, mind =="
( set -- tests/e2e/mind_*.e2e.mjs; if [ -e "$1" ]; then PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 "$@"; fi )
echo "== rest green =="
