#!/bin/sh
# HANDS unit tests (slice 1, his hands on his own phone): every file in this folder, by glob, so a package adds its tests
# here without editing a runner: *.test.mjs (node --test), test_*.py (python3 -B), *.browser.mjs (Chromium, when
# Playwright is there). tests/run.sh runs this with the stub Termux:API commands first on PATH. No network, no key.
set +e
cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H7/app
LIVE2="${TAYLOR_LIVE2:-/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/live2}"
export PYTHONPYCACHEPREFIX="${PYTHONPYCACHEPREFIX:-$LIVE2/pycache}"
node --check js/hands_words.js
python3 -m py_compile hands/*.py
set -- tests/unit/hands/*.test.mjs
if [ -e "$1" ]; then node --test "$@"; fi
for f in tests/unit/hands/test_*.py; do
  if [ -e "$f" ]; then python3 -B "$f"; fi
done
set -- tests/unit/hands/*.browser.mjs
if [ -e "$1" ]; then
  if node -e "require.resolve('playwright')" >/dev/null 2>&1 || [ -d /opt/node-tools/node_modules/playwright ]; then
    node --test --test-concurrency=1 "$@"
  else
    echo "playwright not installed: skipped $*"
  fi
fi
