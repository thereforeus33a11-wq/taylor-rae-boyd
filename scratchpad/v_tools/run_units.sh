#!/bin/sh
# independent check of the merged tree (a byte copy of merge_a3/live): unit suites mind, life, alive, runner.
# dummy key in a trap, TZ=America/Chicago, own LIVE2. Every section runs (no set -e).
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live
trap 'rm -f /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live/venice_key.txt; if [ -e /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live/venice_key.txt ]; then echo "WARNING key still present"; else echo "key file removed"; fi' EXIT INT TERM
if [ -e "$L/venice_key.txt" ]; then echo "key file already there; refusing"; trap - EXIT; exit 2; fi
printf 'dummy' > "$L/venice_key.txt"
export TZ=America/Chicago
export TAYLOR_LIVE2=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/v_a3chk/live2
export PYTHONPYCACHEPREFIX="$TAYLOR_LIVE2/pycache"
export TAYLOR_NO_RUNNER=1
mkdir -p "$TAYLOR_LIVE2/testdata" "$TAYLOR_LIVE2/shots"
cd "$L" || exit 3
sec() { echo; echo "######## $*"; }
res() { echo "######## RESULT rc=$1 :: $2"; }
run() { d="$1"; shift; sec "$d"; "$@"; r=$?; res $r "$d"; }

for f in js/config.js js/self.js js/store.js js/guards.js js/mind.js js/safety.js js/kidguard.js js/kidguard_words.js js/people.js js/notaname_words.js js/feel.js js/wiretag.js js/brains.js runner/runner.mjs runner/shims.mjs js/perms.js js/life.js js/senses.js js/eyes.js js/ears.js js/main.js js/look.js js/appearance.js; do node --check "$f" || echo "SYNTAX FAIL $f"; done
python3 -m py_compile serve.py && echo "serve.py compiles"

for t in parser trace assemble speech classes mind review him respell guards freewill kidguard human wiretag feel voice voice_fixtures appetite quiet runner phone_notice; do
  run "mind/$t (TZ=America/Chicago)" node --test tests/unit/mind/$t.test.mjs
done
run "mind/safety+people TZ=UTC" env TZ=UTC node --test tests/unit/mind/safety.test.mjs tests/unit/mind/people.test.mjs
run "mind Auckland" env TZ=Pacific/Auckland node --test tests/unit/mind/assemble.test.mjs tests/unit/mind/classes.test.mjs tests/unit/mind/him.test.mjs tests/unit/mind/guards.test.mjs tests/unit/mind/people.test.mjs
run "mind New_York" env TZ=America/New_York node --test tests/unit/mind/assemble.test.mjs tests/unit/mind/mind.test.mjs tests/unit/mind/safety.test.mjs

run "life Auckland" env TZ=Pacific/Auckland node --test tests/unit/life/life.test.mjs tests/unit/life/governor.test.mjs tests/unit/life/probe.test.mjs
run "life New_York" env TZ=America/New_York node --test tests/unit/life/life.test.mjs
run "life test_server.py" python3 -B tests/unit/life/test_server.py
run "life killswitch browser" node --test tests/unit/life/killswitch.browser.mjs

run "alive test_settings" python3 -B tests/unit/alive/test_settings.py
run "alive test_glance" python3 -B tests/unit/alive/test_glance.py
STUBPATH="$PWD/tests/stubs/bin:$PATH"
for t in test_quiet test_lease test_supervisor test_spend test_notify test_reply test_senses test_hands test_perms; do
  run "alive $t" env PATH="$STUBPATH" TAYLOR_STUB_DIR="$TAYLOR_LIVE2/testdata/stubs" python3 -B "tests/unit/alive/$t.py"
done
run "look unit" sh tests/unit/look/run.sh
echo "ALL UNIT SECTIONS DONE"
