#!/bin/sh
# MIND unit tests: the identity doc assembly, the §8.1 thinking pass, the speech pass, the wall, prefill, Drift,
# Budget, Spontaneity, Records, Store, the tag parser and the Mind on a scripted brain; him (the same person as the
# Venice mind, nothing of the earlier Taylor), the standard-spelling pass, the two guards (their business stays off
# the web; no invented past), the owner's Free will switch (every hard line proven with it on), the owner's Safety
# switch (all on: byte for byte the text from before it; each check off does only what its row says) and the fixed
# line (js/kidguard.js: no switch; proven with every Safety item off). No network, no key.
set -e
cd "$(dirname "$0")/../../.."
for f in js/config.js js/self.js js/store.js js/guards.js js/mind.js js/safety.js js/kidguard.js js/kidguard_words.js js/people.js js/notaname_words.js; do node --check "$f"; done
node --test tests/unit/mind/parser.test.mjs tests/unit/mind/trace.test.mjs tests/unit/mind/assemble.test.mjs \
  tests/unit/mind/speech.test.mjs tests/unit/mind/classes.test.mjs tests/unit/mind/mind.test.mjs tests/unit/mind/review.test.mjs \
  tests/unit/mind/him.test.mjs tests/unit/mind/respell.test.mjs tests/unit/mind/guards.test.mjs \
  tests/unit/mind/freewill.test.mjs tests/unit/mind/kidguard.test.mjs tests/unit/mind/human.test.mjs
# the Safety golden copies and the standing words (standing_cases.json, the same answers serve.py gives) were taken at UTC
TZ=UTC node --test tests/unit/mind/safety.test.mjs tests/unit/mind/people.test.mjs
# the same day-dependent pieces in two other phone zones
TZ=Pacific/Auckland node --test tests/unit/mind/assemble.test.mjs tests/unit/mind/classes.test.mjs tests/unit/mind/him.test.mjs tests/unit/mind/guards.test.mjs tests/unit/mind/people.test.mjs
TZ=America/New_York node --test tests/unit/mind/assemble.test.mjs tests/unit/mind/mind.test.mjs tests/unit/mind/safety.test.mjs
