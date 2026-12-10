#!/bin/sh
# Live sight unit tests (LIVE_SIGHT_SPEC §13, §14).
#   *.test.mjs     node --test, against the gaze.js test double; then a second pass against rig2's
#                  real js/rig2/gaze.js whenever that file exists (it is only read, never edited)
#   test_*.py      python (pytest when it is installed, plain unittest otherwise)
#   *.browser.mjs  each run with node (they drive Chromium themselves)
# A kind with no files is skipped. Exit status is non-zero if anything failed.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
REAL_GAZE="$ROOT/../rig2_build/js/rig2/gaze.js"
cd "$ROOT" || exit 2
fail=0

mjs=""
for f in "$HERE"/*.test.mjs; do [ -e "$f" ] && mjs="$mjs $f"; done
if [ -n "$mjs" ]; then
  echo "== node tests (gaze: test double)"
  # shellcheck disable=SC2086
  LIVESIGHT_GAZE=double node --test $mjs || fail=1
  if [ -f "$REAL_GAZE" ]; then
    echo "== node tests again (gaze: rig2_build/js/rig2/gaze.js)"
    # shellcheck disable=SC2086
    LIVESIGHT_GAZE=real node --test $mjs || fail=1
  else
    echo "== rig2 gaze.js not there yet: only the double was used"
  fi
else
  echo "== no *.test.mjs files"
fi

py=""
for f in "$HERE"/test_*.py; do [ -e "$f" ] && py="$py $f"; done
if [ -n "$py" ]; then
  echo "== python tests"
  if python3 -c 'import pytest' 2>/dev/null; then
    # shellcheck disable=SC2086
    python3 -m pytest -q $py || fail=1
  else
    python3 -m unittest discover -s "$HERE" -p 'test_*.py' || fail=1
  fi
else
  echo "== no test_*.py files"
fi

br=0
for f in "$HERE"/*.browser.mjs; do
  [ -e "$f" ] || continue
  br=1
  echo "== browser: $(basename "$f")"
  node "$f" || fail=1
done
[ "$br" = 0 ] && echo "== no *.browser.mjs files"

if [ "$fail" = 0 ]; then echo "== live sight unit tests: all green"; else echo "== live sight unit tests: FAILED"; fi
exit $fail
