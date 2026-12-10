#!/bin/sh
# LIFE+SENSES unit tests: life clock (in a forced phone zone), bus/governor, probe, and the server.
# Scratch data goes under LIVE2/testdata (never live/data). No network, no real key.
cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app
for f in js/life.js js/senses.js js/eyes.js js/ears.js; do node --check "$f"; done
# byte-code goes to LIVE2, never next to serve.py
LIVE2="${TAYLOR_LIVE2:-/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2}"
PYTHONPYCACHEPREFIX="$LIVE2/pycache" python3 -m py_compile serve.py
TZ=Pacific/Auckland node --test tests/unit/life/life.test.mjs tests/unit/life/governor.test.mjs tests/unit/life/probe.test.mjs tests/unit/life/affect.test.mjs
TZ=America/New_York node --test tests/unit/life/life.test.mjs tests/unit/life/affect.test.mjs
python3 -B tests/unit/life/test_server.py
# kill switches in real Chromium (fake camera/mic), when Playwright is there
if node -e "require.resolve('playwright')" >/dev/null 2>&1; then node --test tests/unit/life/killswitch.browser.mjs; fi
