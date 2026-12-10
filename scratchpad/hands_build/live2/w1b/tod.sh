#!/bin/sh
HB=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build
cd $HB/work/app
export TAYLOR_LIVE2=$HB/live2 PYTHONPYCACHEPREFIX=$HB/live2/pycache TAYLOR_NO_RUNNER=1
STUBPATH="$PWD/tests/stubs/bin:$PATH"
for Z in Europe/Paris Etc/GMT-12; do
  echo "##### TZ=$Z local now: $(TZ=$Z date '+%Y-%m-%d %H:%M %Z') (UTC $(date -u +%H:%M))"
  for t in test_hands test_spend; do
    echo "--- $t.py"; TZ=$Z PATH="$STUBPATH" TAYLOR_STUB_DIR="$TAYLOR_LIVE2/testdata/stubs" python3 -B tests/unit/alive/$t.py 2>&1 | tail -4; 
  done
  echo "--- upgrade.e2e.mjs"; TZ=$Z node --test --test-concurrency=1 tests/e2e/upgrade.e2e.mjs 2>&1 | grep -E '^(not )?ok|^# (tests|pass|fail|skip|cancelled)' 
  echo "     (ended UTC $(date -u +%H:%M), TZ local $(TZ=$Z date +%H:%M))"
done
echo "##### TZ=UTC freewill.test.mjs (the mind/run.sh line) $(date -u +%H:%M)"
TZ=UTC node --test tests/unit/mind/freewill.test.mjs 2>&1 | grep -E '^# (tests|pass|fail|skip|cancelled)|^not ok|runtime block'
echo "##### TZ=UTC freewill+safety+people (the whole line)"
TZ=UTC node --test tests/unit/mind/freewill.test.mjs tests/unit/mind/safety.test.mjs tests/unit/mind/people.test.mjs 2>&1 | grep -E '^# (tests|pass|fail|skip|cancelled)|^not ok'
echo DONE
