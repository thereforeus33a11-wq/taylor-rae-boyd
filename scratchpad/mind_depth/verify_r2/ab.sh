#!/bin/sh
for t in tests/e2e/A4.e2e.mjs tests/e2e/people.e2e.mjs tests/e2e/safety.e2e.mjs; do
  for tree in app wcopy; do
    echo "=== $tree $t $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)"
    mkdir -p /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_depth/verify_r2/ab_$tree/testdata /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_depth/verify_r2/ab_$tree/shots
    (cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_depth/verify_r2/$tree && TAYLOR_NO_RUNNER=1 TAYLOR_LIVE2=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_depth/verify_r2/ab_$tree PYTHONPYCACHEPREFIX=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_depth/verify_r2/ab_$tree/pycache node --test --test-concurrency=1 $t 2>&1 | grep -E "^not ok|^# (pass|fail)")
  done
done
echo DONE
