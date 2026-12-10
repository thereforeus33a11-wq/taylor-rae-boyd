#!/bin/sh
# AGING (his real aging, AGING_SPEC): every test in tests/unit/aging, by glob, so a later package adds its tests here
# without editing this runner: *.test.mjs (node --test) and test_*.py (python3). Node and Python only, a fake clock and
# a fake Date header, no network, no key, no app server. Joins the app's tests/run.sh with AG4.
#   sh tests/unit/aging/run.sh      (AGING_SEED=n replays the random runs from another seed; AGING_RUNS=n sets T1's count)
set -e
cd "$(dirname "$0")/../../.."
for f in js/aging/*.js tests/unit/aging/*.mjs tests/unit/aging/lib/*.mjs; do node --check "$f"; done
python3 -c "import json,sys; [json.load(open(p)) for p in sys.argv[1:]]" js/aging/*.json
set -- tests/unit/aging/*.test.mjs
if [ -e "$1" ]; then node --test "$@"; fi
# the calendar again with the phone in other zones (P is ms only; N and the birthday follow the Texas date)
for z in Pacific/Auckland Asia/Kolkata America/Chicago; do
  TZ=$z node --test tests/unit/aging/agemath.test.mjs >/dev/null
done
echo "aging: agemath again under 3 phone zones ok"
for t in tests/unit/aging/test_*.py; do python3 -B "$t"; done
