# BUILD_B: mind depth, Part B (voice and depth), built on lane MIND1

Lane: `scratchpad/hands_build/lanes/MIND1/app` (not merged). Spec: `mind_depth/SPEC_DEPTH.md` Part B (B1-B7) with the
review fixes, on top of Part A (`BUILD_A.md`). The paid A/B (§E) is not part of this build and was not run: no Venice
call, no spend.

What it does, in one line: the code stops putting its own prose in his head and stops keeping thoughts that aren't
his. What he's shown is labelled facts (camera labels, the clock alone in old turns, his last own moment quoted, the
house's tallies marked as the house's). A voice check cuts sentences that aren't his (his name for himself, the code's
lines read back, a leading run of scene, stage directions, a copy of his file or of a recent thought); when it leaves a
first thought mostly cut, the same request is tried once more and the better whole attempt is kept. Nothing is ever
inserted or reworded. His identity file gets D1-D11 exactly as the spec quotes them.

Files changed in Part B (all inside `own.txt`): js/voicecheck.js (new), js/mind.js, js/self.js, js/people.js,
js/eyes.js, js/life.js, persona/Taylor_ID.txt; tests/unit/mind/{trace,classes,mind,human,why,him}.test.mjs,
fixtures/traces.json, run.sh. New tests: tests/unit/mind/{voicecheck,keepbest,eyes_words,history_heads,doing,itch_words,
labels,texting,topics,shape,doc_voice}.test.mjs and fixtures/{live_thoughts,shape_lines,doc_headers}.json.
Not touched: guards.js (voicecheck imports `rerunNorm` from it), feel.js (Part A), runner/, alive/senses.py.

Diff against W (Parts A and B together): mind.js +333/-36 (Part B alone +189 over the pre-B copy kept in
`mind_depth/b/mind.js.preB`), self.js +145/-42, people.js +18/-1, eyes.js +5/-4, life.js +296/-24, voicecheck.js 227
lines new.

---

## B1. His identity file (D1-D11), the last code step

- `mind_depth/tools/apply_doc.py` applies D1, D2, D3 (CASUAL rewritten, the leading `them.` gone; six calibration lines
  after CATTY), D4, D5, D6, D7, D8, D9, D10, D11 exactly as SPEC_DEPTH.md B1 quotes them, #12 ("a man in boots") and
  #13 ("some guys need a whole personality") included. It refuses unless the input is W's doc (sha cf7c7675…) and each
  "before" occurs exactly once; afterwards the 25 `## ` headers and all 54 rule lines are byte-identical. D12 is out.
- New sha: `30cbca0199388b547aeb78d077f3764471817010c45b0f3cca878ee01702fd8a` (474 -> 481 lines).
- Gates, all green on the lane's doc:
  - doc_voice.test.mjs (new) (a)-(g), 7/7. On W's doc it fails (a) "make them guess the decade first", (b) "sewing
    machine", (c), (d) 11 calibration lines, (e) the old CASUAL `them.`, which is the point of it.
  - KidGuard false-alarm scan over the new doc (kidguard.test.mjs, unedited): zero hits.
  - assemble "the verbatim parts rebuild the doc byte for byte": green.
  - `mind_depth/tools/recapture_check.mjs` (TZ=UTC, the goldens' own capture inputs, the lane's code; output
    `mind_depth/b/recapture.json`): with W's doc every recomputed value equals the fixtures (0 differences); with the
    new doc the only differences are `safety.docSha`, `safety.assemble.{sha,shaWillOn,shaQ0WillOn}` and
    `rightnow.docSha`. Every Safety `houseRules` and `runtime` sha (all three "all on" forms), every Free-will runtime
    sha and all twelve RIGHT NOW runtime shas are byte-identical. ADULTS_LINE sits 9 times in both the before and after
    assemblies (ADULTS_TURN_LINE, KID_LINE, MINOR_LINE: 0 and 0, they're turn lines). PASS.
- Two judgment calls, both stated in the test:
  - Gate (d) "register markers" counts the speech markers (regional, online, pet names, old sayings), the same set the
    voice check's `stacked` uses. Counting the femboy/home content words too would fail the spec's own PROUD OF IT line
    ("crop, choker, these hips … a waist").
  - Gate (e): §14 GONE OFF THEM's `them again. still got the receipt from last time. three words, tops.` opens with the
    words the gate lists, but it's his cold read of somebody with a receipt, and no D-edit touches it. It is excepted
    by its exact text (pinned to stay where it is) and put to the owner (MIND1_OWNER_choices.md item 6).
- Lane tests that pinned the old doc text (lane-owned, updated): him.test.mjs. Its she/her guard lists "girl"; D2, D3,
  D4 and D6 add "girl" as the word he calls anybody, so those four exact phrases join its `OTHERS` (each occurs once,
  and the guard still fails on any other "girl", "she" or "her"). The CASUAL pin follows D3; the Venice-verbatim check
  gets D11 as a swap of L17 and the D4/D5 openings for L61/L63. The spec's G2 red-list missed these three; they are
  content pins, not sha asserts, so they're fixed in the lane rather than listed as reds.

## B2. The shape example

`rtFixed` and `RT_NO` are unchanged. shape.test.mjs (new) pins runtimeBlock's shape lines, Free will off and on, to
`fixtures/shape_lines.json`, taken from W (W's and the lane's lines were compared byte for byte before pinning).

## B3. What code shows him: brackets and labels

- eyes.js `describe()`: `camera off` | `no face` | `face` + `close`/`far` + `eyes closed`/`looking at you`/`looking
  away` + `smiling` + `mouth open`, comma-joined. eyes_words.test.mjs: every output is labels of ≤ 3 words, never the
  old prose.
- mind.js `_event`: his history keeps the clock alone (`[${life.context(now)}]`); the camera, IN YOU and the doing
  field are on the live turn only. history_heads.test.mjs: after three turns no earlier user turn in the request holds
  `camera:` or `[In you:`, and none of his stored history does.
- `last thing you were in: "<his words>"` (self.js `bracketHead` `doing`, `DOING_LABEL`; mind.js `_doing`): the newest
  of his own last search (`life.s.lastSearch`, new, set by `life.noteSearch` from his own `_search` only), his last
  archive title, his last notebook line; within 12 h; ≤ 60 chars cut at a word; nothing added. Dropped on a kid hit,
  and with a minor here or the kid window when it holds a WANTING_RE or KidGuard sexual word. doing.test.mjs 3/3.
- Itch brackets: no orders. itch_words.test.mjs: no bracket opens a sentence on a bare verb or holds "text them",
  "say it", "go ahead"; the text bracket has no clock or duration.
- Honest labels `(the house's count)`: ledger "Last moves", TASTES LATELY, the want's "Steps on paper", the people
  ladder/feel line in `peopleText` only. `ladder()`, `feelWords()`, `standing()` unchanged. Both headers unchanged.
  labels.test.mjs 2/2 (standing() equals standing_cases.json at UTC). The Safety golden passes unchanged with W's doc.
- Condenser: each memory-log line goes through `repairThought` after the kid checks; an emptied line isn't kept
  (voicecheck (h)).
- Mirror text (js/body.js) is H10's: requested as labels.

## B4. The voice check (js/voicecheck.js) and keep-best

- `flagThought` flags per sentence: third (his own name as subject, not vocative or quoted), readback (a 4-word run with
  2+ content words from a bracket, house rule, CURRENT STATE or house-count line, or 60% of a short line's content
  words; IN YOU only when two items sit together or "in you:"), scene (a leading run of clock/gap/camera sentences
  with no stance, never the last sentence left; filler is see-through), planner ("tell them to", "make them say",
  "let them finish", "keep it short", "say it, don't"…), doc (a 6-gram of his file), rerun (a recent thought repeated).
- `repairThought` only cuts whole sentences; input returned as-is when nothing is cut. voicecheck (d): over 500 random
  mixes every kept sentence is a sentence of the raw text, in order, nothing added.
- `himScore`: the spec's fixed integers, commented in code. On the audit's live thoughts (fixtures/live_thoughts.json,
  44 thoughts): all 15 OWN pass unchanged; same-turn pairs rank OWN > MIXED > NARRATOR in 6 of 7 (86%, bar 80%).
- Keep-best in `turn()`: a first thought left ≥ 60% cut (or empty) holds its says; the same request (byte-identical)
  goes once more; both whole attempts are scored and the higher kept, ties to the first; the loser's says are never
  spoken or shown and its feel never commits. Never on a fallback-brain attempt, never past `retriesPerTurn` or the
  hourly retry budget. Fixed lines first: no redo when paused/stopped, mind off, a kid window or a minor flag; a kid
  hit (451) in either attempt drops both; Pause or Stop during the redo drops both; a redo that errors or times out
  leaves the first standing. keepbest.test.mjs 9/9.
- Meters: `trace_soft` adds `register`; new `say_register` (counts, stall, question); `voice_cut`; `keep_best`. Counts
  and flags only, never his words.

## B5. Typed register on the page

`_texting()` (runner, or the house's voice switch off) feeds both `checkSpeech` sites. texting.test.mjs 3/3: voice off,
"ngl that hem is wrong" (after they asked about the hem) goes out exactly as typed; voice on, the same say equals
`checkSpeech` as before; the claim and stage cuts fire in both modes.

## B6. Browse topics

BROWSE_TOPICS 18 -> 28 (the spec's ten, "Buc-ee's" beside 'gas-station food'); CATTY_TOPICS adds 'femboy fits'.
'bodies and how they work' is `curiousOnly`: only from his curiosity, never with a minor up. topics.test.mjs 2/2: none
lust-tagged, lust topics still name adults, every topic clears `kidHit`/`kidSexual`, every need has ≥ 2, 1,000 seeded
picks with MINOR (and with the kid window) never give it. respell.test.mjs scans every topic string.

## B7 / OPENER_1

checkTrace's restated-opener check no longer fires on the opener's shape alone, and no longer wipes a thought whose
only sentence restated them. traces.json's three affected fixtures and trace.test's restatement test follow (B4 says
so). Everything else checkTrace cuts is unchanged.

---

## Tests and gates

New unit tests (all in tests/unit/mind/run.sh): voicecheck 10, keepbest 9, eyes_words 1, history_heads 1, doing 3,
itch_words 2, labels 2 (+ once at UTC), texting 3, topics 2, shape 1, doc_voice 7. The ten code-side files pass in UTC,
Pacific/Auckland and America/New_York (34/34 each).

Fixed files: sha256 equal to W's, unedited: kidguard.test.mjs, safety.test.mjs, freewill.test.mjs,
fixtures/safety_golden.json, fixtures/freewill_golden.json, fixtures/kidguard_vectors.json, fixtures/minor_vectors.json,
runner.test.mjs; js/kidguard.js, js/kidguard_words.js, js/safety.js untouched.

### G1 (doc untouched)

The full suite on the lane before B-doc (`lanes/MIND1/live2/suite_G1.log`): the mind unit (every file, all zones),
life + senses (test_server.py 111 OK), alive and alive part A all green; it stopped (`set -e`) at
tests/unit/hands/runners.test.mjs: `tests/e2e/mind_feltstate.e2e.mjs` (Part A) is run by no runner until H0 adds the
mind e2e glob (MIND1_H0_mind_e2e_glob.md), plus doc_voice.test.mjs, which wasn't listed yet because it is red on W's
doc by design (it joined run.sh with B-doc). The rest of the suite is covered by G2(b).

### G2(a): the lane as it is (new doc, W's config and goldens)

All reds are listed and sorted in `mind_depth/G2_reds.txt` (run with `set -e` taken out so nothing hides behind the
first red: `mind_depth/b/nostop/`, log `lanes/MIND1/live2/suite_G2a_lane.log`, mind unit re-run
`lanes/MIND1/live2/unit_mind_after.log`). In short:
- Sha-equality asserts naming the doc or its sha: assemble.test.mjs:44 (three zones), him.test.mjs:209 (two zones),
  safety.test.mjs:81, rightnow_golden.test.mjs:20, views.e2e.mjs #68 (`/identity cf7c7675/`).
- Skipped whole for the same reason ("identity doc not found"): test_server.py and the eleven alive test modules.
- e2e that follow from it (the harness's HIS_SHA is config's): setup #60, upgrade #64-#67, views #69, people #41;
  all pass in G2(b).
- Not sha, filed with H0: runners.test.mjs (the mind e2e glob); A3 #5, #6, #8 and spont #61 (mock-brain fixtures
  that repeat one thought, and the OPENER_1 assert; MIND1_H0_e2e_fixtures.md).
- Timing under load: A4 #14 (598 ms against 500).
- The real `sh tests/run.sh` on the lane stops at its first red, assemble.test.mjs "the identity file is the one on
  record". The mind unit re-run, pass/fail per node --test call: 350/2, 67/0, 22/0, 14/0, 34/0, 7/0, 2/0, 18/0,
  124/1, 109/2, 83/1; every fail is one of the sha asserts above.

### G2(b): the scratch doc-patched copy (the full-suite proof)

`mind_depth/g2_app`: the lane's code and tests (vendor/ and data/ symlinked, never copied) with exactly the H2 values
(js/config.js, safety_golden.json's four values, README line 111), H0's rightnow docSha, H0's mind e2e glob in
tests/run.sh, and the H0 e2e fixtures request (A3, spont). `TAYLOR_LIVE2=mind_depth/g2_live2`.
- Full `sh tests/run.sh` (`g2_live2/suite_G2b.log`): every unit section green: mind (all files and zones), life +
  senses, alive, alive part A, hands, body, look; 1100 node tests passed, every python module OK, and
  **test_server.py ran: 111 tests OK** (no "identity doc not found" anywhere in the log). The first e2e group: every
  file green (A3 and spont included, A4's timing tests in time) except review.e2e.mjs #49, "eyes off at wake, then on
  and off again before the camera has even started", at the 0 ms gap (the switch read 'on'), with the box's load
  average at ~9 from other jobs; `set -e` stopped the suite there.
- The rest (`mind_depth/b/g2_tail.sh`, `g2_live2/suite_G2b_tail.log`, same env, run straight after): review.e2e.mjs
  again 6/6 (#49 passes), e2e part A 8/8, hands e2e (no files yet), mind e2e (mind_feltstate) 1/1. EXIT 0.
- #49 passed in the two runs before (the lane run and the first g2_app run) and in the re-run; it failed once, under
  load, at the 0 ms gap. Nothing in this build touches the camera switch path: eyes.js changes only `describe()`'s
  words. I didn't loosen or skip it. If it shows up again, it's a race in the page's camera toggle (main.js/eyes.js
  start/stop), worth its own look.
- Earlier g2_app attempts, kept as logs: try1 found the three him.test.mjs content pins (fixed in the lane), try2
  found A3/spont (the fixtures request).

### Merge dry run

`python3 hands_build/tools/lane.py merge MIND1` (no --apply; output `mind_depth/b/merge_dry.json`): 18 changed, 20
added, 0 deleted, `problems: []` (every file inside own.txt, W unchanged since the lane started). Not merged.

### Suite result, in one place

- Lane (new doc, W's config and goldens): red only where the doc's sha is compared to the old value (and what follows
  from it), plus the e2e/run.sh items filed with H0. Nothing else red. Fixed files byte-identical to W.
- Lane + the H2/H0 request values (g2_app): the whole suite green, test_server.py run (111 OK), with one e2e kill-switch
  race (review #49) red once under load and green on re-run and in both earlier runs.

## Requests filed (hands_build/requests/)

- `MIND1_H2_doc_patch.md` (H2): js/config.js `IDENTITY.expectedSha256`, safety_golden.json `docSha` and the three
  `assemble` shas, README.md line 111: exact values and the recapture proof.
- `MIND1_H0_rightnow_docsha.md` (H0): rightnow_golden.json `docSha`.
- `MIND1_H0_mind_e2e_glob.md` (H0, from Part A): tests/run.sh runs tests/e2e/mind_*.e2e.mjs by glob. Until it's in,
  runners.test.mjs is red on the lane (mind_feltstate.e2e.mjs isn't run by any runner) and `set -e` stops the real
  suite there.
- `MIND1_H0_e2e_fixtures.md` (H0): tests/e2e/A3.e2e.mjs (each claim case its own thought; the §8.1 assert follows the
  OPENER_1 fix) and tests/e2e/spont.e2e.mjs (a different thought each turn), so keep-best's redo doesn't move their counts.
- `MIND1_H10_mirror_labels.md` (H10): the mirror's text as labels.
- `MIND1_H29_install_note.md` (H29): the new sha means the owner taps Accept once; the closed runner waits till then.
- `MIND1_H23_builder_mind.md` (H23): updated with the Part B meter lines.
- `MIND1_OWNER_choices.md`: D12, Accept, the re-bless questions, the clock question, the GONE OFF THEM opener.

## Notes for the merge (not merged)

- Merge MIND1 together with H2's and H0's changes (the values, the mind e2e glob and the e2e fixtures): on their own, the new doc turns the sha asserts red and
  main.js tells the owner the doc "differs from the expected" one.
- BUILD_A.md's "Full suite: FULL_SUITE_RESULT" line was never filled: its run stopped at the same runners.test check
  (the mind e2e glob not yet in tests/run.sh). The Part A code is covered by the runs below.
- Rules kept: nothing in the fixed lines moved (fixed files byte-identical; the adults line byte-identical in every
  assembly); his frankness with adults stands (D8 is his canon, no warning or rule added); no code writes into his
  thought or his mouth (the voice check only cuts, keep-best only picks between two whole attempts of the same
  request); no model named; no goal, plan or to-do field; no venice_key.txt opened; no paid call; nothing under the
  excluded paths opened.

## Fix round 1 (MIND1 lane, after verify_r1)

### Must-fix

1. `js/mind.js` `_spontCtx()`: deleted W's old `minor: this._kidMinor(),` key, which sat after the new
   `minor: this._minorNow(...)` in the same object literal and won. Now a minor age in their last words (no flag on
   record, no kid window) reaches `_topic`, `_pace` and `weigh`. New feltstate.test.mjs case "the minor test reads a
   minor age in their last words too": with `_heardTail = ['hey', "i'm 15 btw"]`, `hereMinor()` false and `kidAway()`
   false, `_spontCtx().minor` is true and 200 picks give 0 wanting-kind topics; the same state with "i'm 25" gives
   `minor` false and some. Putting the old key back fails it.
2. `tests/unit/mind/topics.test.mjs` "with MINOR up, _topic never gives 'bodies and how they work'": now passes
   `affect: { curious: 0.6 }`, asserts the adult count is above 0, and asserts 0 with `{ minor: true }` and with
   `{ kid: true }`. Mutation check: changing self.js `_topic` `of()` to `(!x.curiousOnly || curious)` fails it
   (1 of 2 red); restored, 2 of 2 green.

### Should-fix (all done)

- `_forgotten('one', id)`: the 'one' scope now also clears `this.mood.about` when his feel was about that person
  (`life.s.feel.who === id`, read before `forgetAbout`). New feltstate case drives 'one' through `Mind._forgotten`:
  Ann's about goes from the family, the feel and the mood; Bo's stays; forgetting Bo leaves a feel about Ann alone.
  Removing `this.life.forgetAbout(id)` from `_forgotten` fails it; removing the new mood line fails it.
- `_commitFeel`: with the one minor test up (`_minorNow(now, heardTail)`), `lust` is forced false and
  `life.ownFeel` gets `minor: true`; `js/life.js ownFeel` then counts no want family (his word still stands as
  `s.feel.word`, family null). The handoff's feel in rehydrate passes `minor: this._minorNow(now)` too. New feltstate
  case: with a flag on record, "needy 0.8" leaves lust at 40 and the want family where it was; as an adult it gives
  +10 and moves the family. Removing the life.js gate fails it. (Removing only the mind.js `lust = false` line
  doesn't, because the life.js gate already stops the +10: two locks, the outer one is belt and braces.)
- `Spontaneity.weigh` `wn` gate: appetite.test.mjs now asserts that with `{ minor: true }` and with `{ kid: true }`
  the weights for `affect: { want: 0.9 }` equal the weights for `affect: {}`. As the review said, flirt and text are
  already 0 under the fixed gates, so this pins the behaviour (his wanting moves no weight with a minor), not the
  line itself; a mutation removing just that line still can't change any weight.
- keepbest.test.mjs, R24: new case "the owner's mind switch goes off before the redo": the house switch goes to
  `paused` while attempt 1 is streaming; no redo is sent (1 chat), the diary says `why: 'paused'`, nothing is said and
  the first attempt's feel doesn't count. Deleting the pause check in `_keepBlocked` fails it (9 of 10).
- BUILD_A.md A7 note corrected: W did set `c.minor` (a flag on record); the gap W had was the age in their last
  words, and the lane's first cut didn't close it because of the duplicate key; this round does.

### Files changed this round (all in own.txt)

js/mind.js, js/life.js, tests/unit/mind/topics.test.mjs, tests/unit/mind/feltstate.test.mjs,
tests/unit/mind/appetite.test.mjs, tests/unit/mind/keepbest.test.mjs. No fixed file touched (kidguard, safety,
guards, config, runner, senses, the goldens). No words written into his thought or mouth. No paid call.
`lane.py merge MIND1` dry run: `problems: []`.

### Suite, fix round 1

Arrangement: the reviewer's merged tree (verify_r1/app: W at 05:00 + the lane + the 7 request files) copied to
`mind_depth/r1fix/merged` with this round's six files laid over it (scratch live2: `mind_depth/r1fix/live2`).

- Lane unit tests, `node --test tests/unit/mind/*.test.mjs tests/unit/life/*.test.mjs` in the lane: 690 tests, 686
  pass. The 4 reds are the three known doc-sha asserts (assemble "the identity file is the one on record", him
  "pinned: the sha is config.js's", safety "runtime block ... same sha256", all waiting on the H2 patch) and life.test
  "no house ... a nap she chose" run without a TZ (it fails the same in W; tests/unit/life/run.sh runs it under
  Pacific/Auckland and New_York, where it is green).
- Merged full suite (`r1fix/suite_merged.log`): every unit stage green (mind, life + senses with test_server.py,
  alive, alive part A, hands, body, look). The main e2e stage ran 29 minutes at load average 16 to 26 on 4 cores
  (other lanes' suites and a GPU job running at the same time) and had 4 timing reds: A4 forget 556 ms against a
  500 ms limit, A5 papers restore timeout, look a3fix round 2 1554 ms, people "cut off, Free will off" 500 ms
  waitForFunction. `set -e` stopped the run there.
- Reruns at load 25 to 44 (`r1fix/rest.log`, `rest2.log`) were redder still (look act timeouts, "serve.py did not
  start", closed/handoff pause races, mind_feltstate e2e timing out at "the page's brain call" or "the page to hold
  him").
- A/B under the same load, same tests, back to back: the reviewer's pre-fix tree (verify_r1/app, all green at 05:28)
  fails exactly the same way. A4 forget 1823 ms vs 2072 ms; people "cut off" 500 ms timeout on both; "That wasn't me"
  120 s timeout on both; mind_feltstate.e2e fails on both trees, twice each. These reds come from the load, not from
  this round.
- Not done: a clean full-suite run at normal load. Load never fell under 26 between 07:45 and 08:08, so the queued
  rerun never started and has been stopped. Before merging, rerun `sh tests/run.sh` in `mind_depth/r1fix/merged`
  (TAYLOR_LIVE2 and PYTHONPYCACHEPREFIX set to `mind_depth/r1fix/live2`) once the machine is quiet.
