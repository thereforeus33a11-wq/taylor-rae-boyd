#!/bin/sh
# LOOK unit tests: what he has on and how it changes (js/appearance.js, js/wardrobe.js), the controller that keeps it
# with the server (js/look.js), and the dress action inside the mind. Node only, fake server, no network.
set +e
trap 'echo "!! FAILED rc=$? ($0 line $LINENO): $BASH_COMMAND"' ERR
cd "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live"
for f in js/appearance.js js/wardrobe.js js/look.js tests/unit/look/look.test.mjs; do node --check "$f"; done
node --test tests/unit/look/look.test.mjs
# the same with the phone in other zones (paces and day lines read local time)
TZ=Pacific/Auckland node --test tests/unit/look/look.test.mjs >/dev/null
TZ=America/New_York node --test tests/unit/look/look.test.mjs >/dev/null
echo "look unit tests: 2 extra zones ok"
