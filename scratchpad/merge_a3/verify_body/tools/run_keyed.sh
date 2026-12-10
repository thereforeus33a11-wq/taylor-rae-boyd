#!/bin/sh
# Runs the merged copy's look/dress server tests and e2e with a dummy key file in the copy, removed on exit.
M=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live
V=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/verify_body
trap 'rm -f /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live/venice_key.txt' EXIT INT TERM
printf 'dummy' > /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live/venice_key.txt
cd "$M" || exit 2
export TZ=America/Chicago TAYLOR_LIVE2="$V/live2" PYTHONPYCACHEPREFIX="$V/live2/pycache" TAYLOR_NO_RUNNER=1
unset VENICE_API_KEY
echo "== test_server.py (all classes, incl. TestAppearance)"
python3 -B tests/unit/life/test_server.py > "$V/logs/test_server.log" 2>&1; echo "test_server exit $?"
echo "== e2e look + safety + upgrade (browser-side mock brain; server brain URL pointed at a closed local port)"
TAYLOR_TEST_VENICE_URL=http://127.0.0.1:9 node --test --test-concurrency=1 tests/e2e/look.e2e.mjs tests/e2e/safety.e2e.mjs tests/e2e/upgrade.e2e.mjs > "$V/logs/e2e_look_safety_upgrade.log" 2>&1; echo "e2e exit $?"
