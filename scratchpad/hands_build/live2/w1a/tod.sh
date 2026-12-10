#!/bin/sh
# time-of-day proof: test_hands.py and upgrade.e2e under a night zone and a day zone
W=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/work/app
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/live2
cd "$W"
export TAYLOR_LIVE2="$L" PYTHONPYCACHEPREFIX="$L/pycache" TAYLOR_NO_RUNNER=1
for z in "$NIGHT" "$DAY"; do
  echo "=== TZ=$z local $(TZ=$z date '+%H:%M') (UTC $(date -u +%H:%M))"
  PATH="$W/tests/stubs/bin:$PATH" TAYLOR_STUB_DIR="$L/testdata/stubs" TZ=$z python3 -B tests/unit/alive/test_hands.py 2>&1 | tail -3
  TZ=$z node --test --test-concurrency=1 tests/e2e/upgrade.e2e.mjs 2>&1 | grep -E "^(not )?ok|^# (pass|fail)|error:"
done
