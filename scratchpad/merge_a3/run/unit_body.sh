#!/bin/sh
# BODY unit tests: the wall, the snap, touch math, mirror/features/beats (Node, stub rig), the body calls, MD5, the
# atlas packer, then the real rig in Chromium (screenshots into LIVE2/body_shots, pointer-to-frame latency, and the
# layered body with the stand-in set) when Playwright is there.
# Static files only (python3 -m http.server on 127.0.0.1); no app server, no key, no network.
set +e
trap 'echo "!! FAILED rc=$? ($0 line $LINENO): $BASH_COMMAND"' ERR
cd "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live"
LIVE2="${TAYLOR_LIVE2:-/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2}"
export PYTHONDONTWRITEBYTECODE=1
for f in js/body.js js/rig.js js/md5.js js/appearance.js js/wardrobe.js js/bodies/api.js js/bodies/body2d.js js/bodies/presence.js \
  tests/unit/body/body.test.mjs tests/unit/body/rigship.test.mjs tests/unit/body/rig.browser.mjs \
  tests/unit/body/api.test.mjs tests/unit/body/md5.test.mjs tests/unit/body/layers.browser.mjs tests/unit/body/testonly_fixture.mjs; do node --check "$f"; done
python3 -c "import json; json.load(open('rig/rig.json'))"
# the rig that ships is his (subject taylor-him) and every file it names is there; its layers, when it has them, add up
node --test tests/unit/body/rigship.test.mjs
node --test tests/unit/body/body.test.mjs
# the same tests with other dice (the body is full of jitter)
for s in 1 2 3 4 5 6 7 8; do BODY_SEED=$s node --test tests/unit/body/body.test.mjs >/dev/null; done
echo "body unit tests: 8 extra seeds ok"
# one body at a time behind the body calls; MD5 as rig.js checks files; the packer round trip
node --test tests/unit/body/api.test.mjs tests/unit/body/md5.test.mjs
python3 -B tests/unit/body/test_atlas.py
if node -e "require.resolve('playwright')" >/dev/null 2>&1 || [ -d /opt/node-tools/node_modules/playwright ]; then
  node --test tests/unit/body/rig.browser.mjs
  # the layered path with the stand-in set (built into LIVE2/layers_testonly), then the packer's own check of that set
  node --test tests/unit/body/layers.browser.mjs
  python3 -B tools/atlas.py check --rig "$LIVE2/layers_testonly/rig.json" --parts "$LIVE2/layers_testonly/parts"
else
  echo "playwright not installed: skipped tests/unit/body/rig.browser.mjs and tests/unit/body/layers.browser.mjs"
fi
