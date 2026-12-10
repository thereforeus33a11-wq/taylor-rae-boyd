#!/bin/sh
# RIG2 (his real articulation, the pure core packages R0-R4): every test in tests/unit/rig2, by glob, so a package adds
# its tests there without editing this runner: *.test.mjs (node --test) and *.browser.mjs (Chromium, when Playwright
# is there). No network, no key, no app server. Joins tests/run.sh at R6, after install (ARTICULATION_SPEC §7.1).
#   sh tests/run_rig2.sh          (RIG2_SEED=n replays the random property runs from another seed)
set -e
cd "$(dirname "$0")/.."
for f in js/rig2/*.js; do node --check "$f"; done
set -- tests/unit/rig2/*.test.mjs
if [ -e "$1" ]; then node --test "$@"; fi
set -- tests/unit/rig2/*.browser.mjs
if [ -e "$1" ]; then
  if node -e "require.resolve('playwright')" >/dev/null 2>&1 || [ -d /opt/node-tools/node_modules/playwright ]; then
    node --test --test-concurrency=1 "$@"
  else
    echo "playwright not installed: skipped $*"
  fi
fi
