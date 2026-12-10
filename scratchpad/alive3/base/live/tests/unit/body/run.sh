#!/bin/sh
# BODY unit tests: the wall, the snap, touch math, mirror/features/beats (Node, stub rig), then the real rig in
# Chromium (screenshots into LIVE2/body_shots, pointer-to-frame latency) when Playwright is there.
# Static files only (python3 -m http.server on 127.0.0.1); no app server, no key, no network.
set -e
cd "$(dirname "$0")/../../.."
for f in js/body.js js/rig.js tests/unit/body/body.test.mjs tests/unit/body/rigship.test.mjs tests/unit/body/rig.browser.mjs; do node --check "$f"; done
python3 -c "import json; json.load(open('rig/rig.json'))"
# the rig that ships is his (subject taylor-him) and every file it names is there
node --test tests/unit/body/rigship.test.mjs
node --test tests/unit/body/body.test.mjs
# the same tests with other dice (the body is full of jitter)
for s in 1 2 3 4 5 6 7 8; do BODY_SEED=$s node --test tests/unit/body/body.test.mjs >/dev/null; done
echo "body unit tests: 8 extra seeds ok"
if node -e "require.resolve('playwright')" >/dev/null 2>&1 || [ -d /opt/node-tools/node_modules/playwright ]; then
  node --test tests/unit/body/rig.browser.mjs
else
  echo "playwright not installed: skipped tests/unit/body/rig.browser.mjs"
fi
