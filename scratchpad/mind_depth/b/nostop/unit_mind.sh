#!/bin/sh
# MIND unit tests: the identity doc assembly, the §8.1 thinking pass, the speech pass, the wall, prefill, Drift,
# Budget, Spontaneity, Records, Store, the tag parser and the Mind on a scripted brain; him (the same person as the
# Venice mind, nothing of the earlier Taylor), the standard-spelling pass, the two guards (their business stays off
# the web; no invented past), the owner's Free will switch (every hard line proven with it on), the owner's Safety
# switch (all on: byte for byte the text from before it; each check off does only what its row says) and the fixed
# line (js/kidguard.js: no switch; proven with every Safety item off); his voice (alive3 Part V). No network, no key.
cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app
for f in js/config.js js/self.js js/store.js js/guards.js js/mind.js js/safety.js js/kidguard.js js/kidguard_words.js js/people.js js/notaname_words.js js/feel.js js/wiretag.js js/brains.js js/voicecheck.js js/eyes.js; do node --check "$f"; done
node --test tests/unit/mind/parser.test.mjs tests/unit/mind/trace.test.mjs tests/unit/mind/assemble.test.mjs \
  tests/unit/mind/speech.test.mjs tests/unit/mind/classes.test.mjs tests/unit/mind/mind.test.mjs tests/unit/mind/review.test.mjs \
  tests/unit/mind/him.test.mjs tests/unit/mind/respell.test.mjs tests/unit/mind/guards.test.mjs \
  tests/unit/mind/kidguard.test.mjs tests/unit/mind/human.test.mjs
# alive3 Part V, his voice: the brains, the wire tag, <feel> in his word, the gates that cut, his appetites, and nothing
# planner-shaped in what teaches him
node --test tests/unit/mind/wiretag.test.mjs tests/unit/mind/feel.test.mjs tests/unit/mind/voice.test.mjs \
  tests/unit/mind/voice_fixtures.test.mjs tests/unit/mind/appetite.test.mjs
# (MIND1) how he feels reaches every turn (IN YOU), his pull toward each person, and his tastes with his reasons
node --test tests/unit/mind/feltstate.test.mjs tests/unit/mind/pull.test.mjs tests/unit/mind/why.test.mjs
TZ=Pacific/Auckland node --test tests/unit/mind/feltstate.test.mjs
# (MIND1 Part B) his voice: the voice check (cuts only, or the better of two whole attempts), what code shows him as
# labelled facts, his last own moment, the typed register on the page, his browse topics, the shape lines unchanged
node --test tests/unit/mind/voicecheck.test.mjs tests/unit/mind/keepbest.test.mjs tests/unit/mind/eyes_words.test.mjs \
  tests/unit/mind/history_heads.test.mjs tests/unit/mind/doing.test.mjs tests/unit/mind/itch_words.test.mjs \
  tests/unit/mind/labels.test.mjs tests/unit/mind/texting.test.mjs tests/unit/mind/topics.test.mjs tests/unit/mind/shape.test.mjs
# (MIND1 B1) his identity file teaches his voice: the examples' gates, headers and rule lines as before
node --test tests/unit/mind/doc_voice.test.mjs
TZ=UTC node --test tests/unit/mind/labels.test.mjs
# alive3 Part A, his life with the app closed: quiet hours the same as serve.py's, the runner (its Mind and the process),
# and what he feels through the phone as he's told it
for f in runner/runner.mjs runner/shims.mjs js/perms.js; do node --check "$f"; done
node --test tests/unit/mind/quiet.test.mjs tests/unit/mind/runner.test.mjs tests/unit/mind/phone_notice.test.mjs
# the Free will and Safety golden copies and the standing words (standing_cases.json, the same answers serve.py gives)
# were taken at UTC: run here at UTC, their hash checks run whatever the phone's zone
TZ=UTC node --test tests/unit/mind/freewill.test.mjs tests/unit/mind/safety.test.mjs tests/unit/mind/people.test.mjs
# the same day-dependent pieces in two other phone zones
TZ=Pacific/Auckland node --test tests/unit/mind/assemble.test.mjs tests/unit/mind/classes.test.mjs tests/unit/mind/him.test.mjs tests/unit/mind/guards.test.mjs tests/unit/mind/people.test.mjs
TZ=America/New_York node --test tests/unit/mind/assemble.test.mjs tests/unit/mind/mind.test.mjs tests/unit/mind/safety.test.mjs
