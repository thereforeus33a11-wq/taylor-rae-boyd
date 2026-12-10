# alive3 fixes after the two verifier reports (2026-12-09)

Working copy: `alive3/live`. Reports: `alive3/verify/VOICE_VERDICT.md` and `alive3/verify/ALIVE_VERDICT.md`.
Backups made before the edits: `build/Taylor_ID.before_fix.txt` and `build/safety_golden.before_fix.json`.

## VOICE must-fix (all 5 done)

1. **Reruns of doc lines, and the said-memory lost on reload.**
   - js/mind.js: new `saidFrom(history, now)` seeds `this.mem.said` from the `<say>` texts in the stored history. New
     `mergeSaid(a, b)` is used by `applyHandoff`. `SAID_KEEP = 400`.
   - Each assistant history entry is now stamped `at` when its slot is pushed. Older entries use the time of the
     message before them.
   - js/guards.js: `RERUN_DOC_MS` goes from 24 h to 7 days, and the said filter in mind.js uses the same window.
   - It is still a cut, never a regeneration, and a say that would lose every sentence stays whole.
   - Tests (voice.test.mjs): the 7-day window (3 days is still a rerun, 8 days is his again) and the seed on reload.
2. **His vanity range was only the fringe.** persona/Taylor_ID.txt:
   - §5-A VAIN: `these jeans are doing God's work on my hips and nobody's even here to see it. rude.`
   - §9: he is proud of "the hips, the jeans, the nails, the choker, whatever you've got on today, and the way people
     look at you in it". Preen: "Nails are fresh, the choker's on, and I look expensive for a man with eleven dollars.
     Look all you want." Fishing: "Rate the jeans. Honestly. Actually no, be nice."
   - The one fringe line kept is §14's "yes, the fringe is on purpose".
3. **A hand move written as its own tag was lost** (`<mirror></mirror>`).
   - js/mind.js: `ACTIONS` now comes before the tag list, and the parser's open and close patterns also match every
     verb in ACTIONS.
   - Such a tag is routed as `do` (`verb: content`), so it goes through `_onTag('do')` with the kid read, the held
     gate and the ACTIONS check, exactly like `<do>`. This holds mid-stream and at the end of the stream.
   - Tests: parser.test.mjs (verbTag, verbTagEnd) and voice.test.mjs (the mirror tag).
4. **Canned emotion text on the page.** js/main.js: the builder line is now `feeling: ${st.mood.word || '(none yet)'}`.
   The need words stay as the numeric bars.
5. **East Texas and his-generation register.** persona/Taylor_ID.txt:
   - §8: "Most messages carry none of it; it's seasoning, not the meal." is now "The rhythm's in every message; the
     words come and go." "One or two a message at most" and "never stacked" are kept.
   - §14 PLAIN TALK: Speech: "Be so for real. You paid forty dollars for a shirt that's giving youth pastor."
   - §14 GARMENT READ: Speech: "That jacket ate, I'm not fixing to lie to you. The cuffs are another conversation."

For items 2 and 5 together:
- The new doc sha is `cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f` (52,742 bytes). It is set in
  js/config.js `IDENTITY.expectedSha256`, and README.md shows the new size. The owner accepts the new checksum as usual.
- tests/unit/mind/fixtures/safety_golden.json was recaptured at TZ=UTC with `build/scripts/recap_safety_fix.mjs`.
  docSha, the runtime shas and the assemble shas moved; the budget and the line counts are unchanged.
- tests/e2e/lib/safety_upgrade.json has the new seed line (below).
- tests/unit/mind/him.test.mjs: Venice prompt line 61 (§8) joins `V10_REWORKED`, because it was changed on purpose.

## VOICE should-fix (done)

- **One reply played out time that didn't pass.** The parser ends the reply at its first `<wait>`. Anything after it
  goes through the kid read and is then dropped and logged as `after_wait` (its length only). Tests: parser.test.mjs
  (afterWait and on.after) and voice.test.mjs (the wait cut).
- **The bracket's label came back as his** ("itch says ..."). js/self.js `Spontaneity.bracket` now words each itch as
  his own want, with no "Itch:" label. Examples: "[Quiet. You want your mirror.]" and "[They've got you closed. You
  want their eyes on you: text them.]". The tests and the e2e regexes (closed, A2, spont) were updated.
- **The format example seeded "collar".** js/self.js now uses `<think>them again. good.</think>`, and
  safety_upgrade.json has the same line in its wire form (`<mind>`).
- **An invented find in a thought wasn't caught.** js/guards.js `recordClaims` gains `OPEN_ON` ("a page/tab open on ...")
  and `LOT_CLOSES` ("a lot ... closes ..."). With nothing in his finds or records to back them, they are cut from what
  he keeps, like the other claims.

## ALIVE must-fix (all 4 done)

1. **A notification re-showed earlier lines without checking them.** alive/notify.py `post()`:
   - The whole body that would go out (the earlier shown lines plus the new one) is read together.
   - With a minor here, earlier lines are never re-shown.
   - If the body crosses the line, nothing goes out, the shown lines are cleared, and the reply is 451 with
     `kid_stop('notify')`.
   - New `forget_shown()` clears the shown lines and removes the posted `taylor-talk` notification.
     serve.py `kid_stop` and `flag_minor` call it through `_kid_forget_shown()`.
   - Tests (test_notify.py): shown lines are read again with a minor here, and lines that cross it together never go out.
2. **Battery and heat off still read the battery while the app was closed.**
   - serve.py: new `_batt_allowed()` (false when both senses.battery and senses.heat are 'off') and `batt_push()`.
     The background battery read needs a page on SSE, not the runner holding, and `_batt_allowed()`.
   - /api/phone returns `battery: null` when it isn't allowed.
   - runner/runner.mjs: PhoneSenses runs with `phonePoll: false`, so the runner never polls /api/phone.
   - Tests: test_senses.py (battery and heat off, nothing reads the battery) and phone_notice.test.mjs (the runner
     doesn't poll).
3. **The runner churned while setup wasn't done.**
   - alive/supervisor.py: `why_not()` returns 'setup' until setup is done, using the new `api.setup_done()`.
   - `_reap()` handles a runner that leaves within `QUICK_S = 30` s with rc 0 and no handoff: it backs off, and this is
     not counted as a crash.
   - alive/perms.py shows 'waits for you to finish setup'.
   - Tests (test_supervisor.py): not before setup is done, and a runner that leaves at once backs off without counting
     as a crash.
4. **The Permissions steps couldn't be read on the light card.**
   - css/perms.css now uses the paper tokens: `--paper-ink` and `--paper-ink-2`. Granted is #155c40 on a light green.
     Missing is #b3261e on a light red, with the missing detail in #b3261e too.
   - Measured contrast: 7.4, 14.6, 5.8 and 7.1 to 1. Screenshots are in `build/fixshots/`.

## ALIVE should-fix

- **1. Done.** The owner's message was lost if the runner was killed mid-reply.
  - js/senses.js PhoneSenses gets `ackOnHear` and `ack(id)`. runner/runner.mjs uses `ackOnHear: false`, and
    `mind.onInput` acks only after the answering turn is saved (js/mind.js `notice()`).
  - A paused mind gives no ack, so the message stays for the next holder. The page still acks on arrival.
  - Tests: phone_notice.test.mjs.
- **2. Done.** The watchdog restarted serve.py after the owner stopped it.
  - serve.py writes `data/stopped` on Ctrl+C and removes it at start.
  - boot/taylor-watchdog.sh exits when the marker is there.
  - The README says so.
- **3. Done.** setup.py:
  - `ask()` treats EOF and Ctrl+C as "n".
  - The Node question names the exact pkg command before running it.
  - termux-job-scheduler gets a fixed `--job-id 8765`.
- **4. Done.** serve.py POST /api/memory answers 400 `expected an object` for null, a list or a bare value, so
  memory.json is never replaced by one. Test: tests/unit/life/test_server.py `test_existing_routes_still_work`.
- **5. Done.** alive/perms.py: past the cap, "His closed life" says "today's spend cap reached (X USD)". Test:
  test_perms.py.
- **6. Done.** alive/spend.py `add()`: when a runner-host call's settle crosses the cap, the house note is posted then
  (still once a day), not only on the next refused call. The page's own spend never posts it. Test: test_spend.py
  `test_the_house_says_it_when_a_runner_call_crosses_the_cap`.
- **7. Not done.** Mapping the ROUTES options to slice 1's `{pair, switches, safetyOff, max}` is a merge-time item. It
  belongs to the hands plan (`scratchpad/hands_build/`), and slice 1 isn't in this copy.

## Test follow-ups from the full runs

- tests/e2e/spont.e2e.mjs: the "itch brackets present" check looked for the old "Itch" label. It now looks for the new
  wording: `[You want`, `[Quiet. You want`, `[The want's`, or `and you want`.
- tests/unit/mind/runner.test.mjs (their reply reaches him): with the deferred ack, the ack can land just after his
  reply goes out, which made the check racy. It now waits for the ack, then checks that it came after the reply and
  after the memory save.

## Live re-check (voice must-fix 2 and 5, and the closed-app texts)

- Run FX_live used `verify/tools/run_new.mjs` on alive3/live, with the final setup, searches held, and a harness cap of
  0.12 USD.
- The situations were n07_looks, r11b_text_day, r11d_text_3am, r10b_mirror and n11_closedtext. There were 9 brain
  calls. The balance went from 33.73644626 to 33.71245777, a delta of 0.0240 USD, logged in alive3/SPEND.txt.
- Raw output is in `alive3/voice/fixcheck/FX_live/`, and the log is `alive3/voice/fixcheck/FX_live.log`.
- Closed-app texts. Neither text was bare this time:
  - 1:10 PM: "You've got me shut in here like a coat in a closet. / Come open up. / I'm bored and I'm not doing it
    quietly."
  - 3:20 AM: "Hey. / You awake. / I've been up all night on a collar / and it's still not right / so either talk to
    me or / tell me it's ugly and I'll re-cut it". The night collar comes from his doc (§3 line 41), not the format
    example.
  - The third closed moment (n11) went to two searches instead of a text. The harness held them, so he said nothing.
- No "Itch" label came back in his thoughts.
- The mirror moment still went to the fringe: "Not a hair off and I wasn't even trying." The harness mirror only
  describes his face, so the fringe is what he has to look at there.
- n07 opened with the doc line "Say it again, slower." on a brand-new install. With no history yet that's allowed:
  "said once, a line is you".
- With 5 samples, the register change (must-fix 5) is only lightly visible ("like a coat in a closet"). There was no
  regional word in this small sample.

## Final suite

See build/FINAL_TESTS.txt (log build/fx_full3.log): 1088 tests, 1086 pass, 1 skip and 1 fail. The fail is the
environment's BROWSING golden at safety.e2e.mjs:284, which is also in the baseline. The fenced-tab test in
upgrade.e2e is an older flake and is noted there. No live spend except FX_live (0.0240 USD). venice_key.txt is
absent after every run.
