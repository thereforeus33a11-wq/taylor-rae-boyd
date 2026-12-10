# BUILD_A: mind depth, Part A (mechanics), built on lane MIND1

Lane: `scratchpad/hands_build/lanes/MIND1/app` (not merged). Spec: `mind_depth/SPEC_DEPTH.md` Part A with review fixes
R1-R24, from `design_mechanics.md`. Part B (doc edits, voicecheck, eyes) is not in this build.

What it does, in one line: how he feels is now a state kept with his life. Things that happen to him move it, it fades
on each family's own clock, it reaches every turn as one `[In you: …]` line, it steers what code decides (his own
moments, when he speaks first, whom he reaches for, what he pokes around in, how much he follows up), and the page
takes back what the runner did. No code writes words into his thought or his mouth. IN YOU is input, like the camera.

Files changed (all inside `own.txt`): js/feel.js, js/life.js, js/mind.js, js/people.js, js/self.js;
tests/unit/mind/{appetite,feel}.test.mjs and run.sh; tests/unit/life/life.test.mjs and run.sh. New tests:
tests/unit/life/affect.test.mjs, tests/unit/mind/{feltstate,pull,why}.test.mjs, tests/e2e/mind_feltstate.e2e.mjs.
Not touched: runner/runner.mjs and runner/shims.mjs (the runner already builds `new Life(store.data.life)` and runs
the same Mind, so it needed no change), guards.js, eyes.js, alive/senses.py, persona/Taylor_ID.txt.

Diff size against W: feel.js +100/-1, life.js +277/-24, mind.js +142/-26, people.js +16/-0, self.js +121/-35.

---

## A0. Take-back (the page keeps what the runner did)

- **`Life.adopt(state, now)`** (life.js): the constructor's clean-up (`static Life.clean`), written into the same
  `this.s` object. Bad numbers go back to rest, unknown families are dropped, the feel word is cut to 40 characters
  and its about to 80. A feel with no word or no time is dropped.
- **`Mind.rehydrate`** (mind.js): calls `life.adopt(store.data.life)` right after `store.load()`, then sets
  `store.data.life = life.s`. Before this, the page's next tick saved its own stale life over the runner's. The free
  probe (`probe_takeback.mjs`) showed lust 90 and attention 20 written back over the runner's 50/80.
- **`Mind.applyHandoff`**: the handoff mood goes through `life.ownFeel(…, { lust: false })`, but only when its
  `feltAt` (or `at`) is newer than the saved `life.s.feel.at` and not in the future. A kid-list word is never taken.
- Tests: feltstate #9 (the probe as a test: the same object, the store saves it, a tick keeps 50/80, IN YOU shows
  `put out (left on read)`), feltstate #10 (older is ignored, newer wins, no heat from a carried feel, a future time is
  refused), affect #4 (adopt in place, junk dropped), and e2e `mind_feltstate` (below).

## A1. feel.js: every word has a family

- `FAMILIES` (9): hot, edge, sulk, low, glow, spark, want, uneasy, curious. `FAM_WORDS` gives every `WORDS` key a
  family. Flat or physical words (hungry, tired, sleepy, wiped, achy, hungover, meh) go to low; bored goes to curious;
  chill, calm, fine, okay and lazy go to glow; bratty and sassy go to edge. `FACE_FAMILY` covers bare face words.
- New words: pissy, miffed, ticked, "ticked off", hangry, impatient (annoyed face); shady, snide (smug).
- Negation (`NEGATOR_RE`: not, ain't, isn't, never, hardly, "no longer", within 2 words). A negated glow or spark
  becomes sulk at scale 0.6 ("not happy"). Any other negated word has no family ("not mad" moves nothing).
- `affectOf(raw)` returns `{ family, scale, negated }`; `familyOf(raw)`.
- `feelOf` keeps its return shape. A negated glow/spark gives face pout and valence -0.3; other negations give neutral.
- "hungry" is out of `WANTING_RE`.
- Tests: feel.test.mjs +3 (negation; the hot and edge words; hungry is low, every key has a family, the word count
  matches the listed keys). 11/11.

## A2. life.js: the felt state

- `life.s.fam`: per family `{ x, at }` (plus `about`, `who` and the stir window). `life.s.feel`:
  `{ word, family, strength, at, about, who, src: 'feel' | 'event' }`. Both are saved with his life.
- Lazy fading toward a base: hot 10 min / 0, edge 30 / 0, sulk 40 / 0, low 90 / 0, glow 45 / 0.25, spark 20 / 0.15,
  want 60 / 0, uneasy 30 / 0, curious 25 / 0 (`FEEL_HALF`, `FEEL_BASE`). `famNow`, `famDev` (under 0.1 counts as 0).
- `wakeUp` decays every family by 0.5^(hours asleep / 2) toward its base.
- `felt(now)`: each family as its distance from rest, the mood item (his own word while it's still 0.2 or more,
  otherwise the strongest family at 0.25 or more, with its event word: ticked, put out, catty, stung, smug, tickled,
  on edge, nosy, wanting), who the strongest stir is about, and the needs (lust, attention, boredom, whim, fatigue).
- `stir(f, amt, { about, who, now })`: x <- x + amt(1 - x), at most 0.6 of stirring per family per 10 minutes.
  With no fresh word of his own, the event's word becomes his feel (src 'event').
- `ownFeel(f, now, { lust, who })`: his word has the final say. His family is set to his strength, the opposite
  families are damped by half (glow/spark vs sulk/low; hot damps spark), and a want-family word adds lust +10 (once per
  reply). Echo guard: the same family, no stronger than now + 0.1, updates only the word, so the fade isn't restarted.
  When his word is the same family as what he feels and he gives no about, it keeps what it was about
  (`put out ("tone it down")`). Another feeling starts with no about.
- `feelings(now, { minor, withThem })` returns the IN YOU text (the builder view's; request H23).
- `forgetAbout(who)`: the owner's forget clears about and who (one person's, or all); the feeling stays.
- Tests: affect.test.mjs #2 (fading by family, glow rests at its base, felt 0 at rest), #5 (saturation: ten stirs in
  10 minutes keep sulk within 0.6), #6 (8 hours asleep leaves hot, sulk and edge under 0.1), and the echo-guard test.

## A3. Appraisal: `Life.hear(text, { kind, now, minor, who })`

- Aimed at him only (`AIMED`; a bare "pretty" before another word is an adverb, `PRETTY_ADVERB`):
  compliment glow +0.4 (`their compliment`); praise for what he did (`PRAISE_RE`) glow +0.5; an order to him
  (`MANAGE_RE`, at the start of the message or "you need to / should / gotta …") sulk +0.35 with the order quoted as
  the about; pity hot +0.4; an insult aimed at him hot +0.5.
- Adults only: flirting lust +8 and spark +0.2; sex talk lust +15 (a "fuck" not aimed at anyone, as in
  "fuck, this traffic", isn't sex talk); a mutual exchange lust -40; a no after his flirt lust -15 and the 6-hour
  gate, with no sulk and no temper. The old "flirted back -10" is gone.
- His own life (mind.js): left unanswered twice sulk +0.25, three times +0.4 (`left on read`); two failed searches
  within 10 minutes hot +0.3 (`the search dying`); a fashion find (search or read) spark +0.2 and curious +0.2; the
  mirror glow +0.3; them back after 30 minutes or more while attention is 60 or more edge +0.2 with no about.
- Minor = somebody here flagged under 18, an age under 18 in their words (`_kidMinor`), or the kid window
  (`Mind._minorNow`). With a minor, nothing of the wanting kind moves.
- `hear()` returns `out.kinds`; Mind logs `appraisal { kinds }` only, never their words.
- Tests: affect.test.mjs #1 (each row; flirt with minor true moves nothing; the no), and the false alarms that move
  nothing: "it's pretty cold out", "this meeting was so boring", "I'm gonna relax tonight", "I need you to look
  something up", "shut up that's amazing", "pretty bad day honestly", "fuck, this traffic", "the movie was stupid",
  "the storm is finally calming down". feltstate: own-life appraisals.

## A4. Heat with a set point

- `Life.lustSetPoint(now)`: 20 asleep; Texas hours [5,12) 25, [12,21) 35, [21,2) 55, otherwise 45; +10 when there's
  been no mutual exchange in 48 hours. Each tick: lust += (SP - lust)(1 - 0.5^(hours/3)).
- Tests: appetite.test.mjs lust test rewritten as set-point checks (27.5 by day and 37.5 at night after 3 h from 10;
  100 -> 60 -> 75; his-then-theirs 55; a swear alone stays 80; a no 65 with sulk and hot unchanged). affect #3.
- 48-hour simulation: lust over 50 in 16.3% of waking steps (W: 89.9%).

## A5. IN YOU

- `inYouText(felt, { minor })` (life.js; self.js wraps it as `inYouLine` -> `[In you: …]`). Items: the mood word
  (numbers stripped, at most 3 words, ", fading", and " (about)" when the about holds no time and fits 40 characters),
  then lust 85+ "wound up" / 65+ "wanting" (adults only), attention 88+ "starved for eyes" / 72+ "not looked at
  enough", boredom 85+ "bored stiff" / 66+ "bored", whim 75+ "restless", fatigue 15+ "talked out", irritation with
  whoever's here 0.5+ "with them: irritated". One of each (a need his mood word already says isn't said twice). At
  most 5 items and 140 characters. Nothing at rest.
- With a minor: no want-family mood word, no about, no heat items, and every item is passed through `WANTING_RE` and
  `kidSexual`.
- `Mind._event`: the turn's input (what the restate check reads) is worked out first, then `_inYou(now, live)` is
  spliced in at line 1, right after the head. Never in history, never in the system message.
- Tests (feltstate): #1 Finding 0 (system messages byte-identical; only line 1 of their message differs:
  `[In you: annoyed]` vs `[In you: horny · wound up · starved for eyes · bored stiff]`; all earlier messages equal),
  #2 minor (flag on record, an age in their words, the kid window), #3 never in history, #4 never their words
  ("bored stiff and now taxes." is not a restatement; no regeneration), #5 nothing at rest, #6 format property over
  500 random states (half with a minor): the pattern, 5 items, 140 characters, no numbers or time words, nothing of
  the wanting kind with a minor.

## A6. Only the kept attempt counts

- `_onTag('feel')` only shows (`_showFeel`: face, body valence, voice pace) and keeps the body on `att.feels`.
- `turn()`'s `finally`: `_commitFeels(att)` for the final attempt only, and only when it wasn't regenerated, timed out,
  kid-dropped, or in the kid window. `_commitFeels` calls `_commitFeel` per feel (`life.ownFeel`; wanting lust at
  most once per reply) and sets the mood word for the builder view and the handoff (`mood.feltAt`).
- `_act('feel')` (outside a turn: handoff, tests) is `_showFeel` + `_commitFeel`.
- Tests: feltstate #7 (a regenerated attempt's "furious" moves nothing; the kept "curious" counts), #8 (two wanting
  words in one reply: +10 once; the same word next turn is an echo: the fade's clock and the heat stay).

## A7. Steering

- `Spontaneity.weigh`: the binary mood block and the 2-hour cliff are replaced by the smooth multipliers of mechanics
  §4.1 (exactly 1 at rest; a 0 stays 0). `_affect(c, now)`: the context's `affect`, else an old-shape `c.mood` read
  through its family at 0.5 and faded, else `life.felt`, else null. Sulking about whoever's here cuts reach and fish
  toward them again by (1 - 0.5k).
- `pullOf(r, now)` (people.js): reach, comment, fish, flirt and text pulls from his own marks (liking, interest,
  irritation as they stand) and his stance. Cut off or avoided: 0. Cool: x0.4 and no flirt. It replaces the bare
  stance multiply in `weigh`; the closed text goes by his marks on the owner (`P.get('owner')`).
- `schedule(now, { …, minor })`: the pace multiplier `_pace` (0.5-2; 1 with no felt state) before the clamps; his own
  `<wait>` still wins with Free will on. `due()` and `_setWait` pass the minor test.
- `_topic` is a lottery: his top three tastes together 0.45, his mood up to 0.5 (catty when hot or sulking, his look
  when pleased, the grown-men wanting kind when he wants and no minor, something odd when curious), the loudest need
  the rest; anything sharing a word with one of his hates is out.
- `_followCap(now)` (mind.js): the house's follow-up number (2, 3 with Free will), +1 when delighted (spark 0.4+) or,
  adults only, wanting (want 0.4+), -2 when sulking (sulk 0.35+); never under 0 (1 with Free will).
- The closed-text bracket is one fixed line, `TEXT_BRACKET` (no order, no clock); why he'd text is in IN YOU.
- `_spontCtx` carries `affect`, and `minor` (the same `_minorNow` test: a flag on record, an age in their last words,
  the kid window). [Corrected in fix round 1, see BUILD_B.md] W did set `c.minor` (`minor: this._kidMinor()`, a flag
  on record), so a flag on record already kept the wanting-kind topics out in W. What W missed was a minor age in their
  last words. The lane first added the new key ahead of W's old one in the same literal, so the old one won and the age
  still didn't reach `_topic`, `_pace` or `weigh`; fix round 1 deleted the old key, and that gap is now closed.
- Tests: appetite.test.mjs (M19 rewritten as direction checks; topic lottery; tastes and hates; strength scales; the
  closed text by `pullOf` and mood; schedule pace), pull.test.mjs (5: the table, caps and floors, irritation's
  half-life, cut/avoid 0 for every key, cool, read-only), feltstate `_followCap` and the minor-in-context test (a flag on record: 0 wanting-kind topics in 200 picks; as an
  adult with the same state, 200 of 200). R23: `tools/fixed_blocks.mjs` proves
  the M20, flirt-minor and text-fires blocks in appetite.test.mjs byte-identical to W's.

## A8. Tastes with his reasons

- `Records.pref(kind, text, w, now, why)` keeps `why` (80 characters); `me: like: X | why` passes it; a later `me`
  without one keeps the old reason. TASTES LATELY shows `X (why)`.
- Tests: why.test.mjs (3): stored and shown; with no reason the line equals W's byte for byte (literal taken from W
  with `tools/tastes_cmp.mjs`: IDENTICAL); a reply's `<do>me: …</do>` stores both.

## A9. Morning words

- `DAYPART_WORDS.morning` (and self.js's fallback) is 'slow and short'. life.test.mjs's pin updated.

## A10. Persistence and forget

- The felt state is in `life.s`, so it is saved and loaded with his life (affect #4: a JSON round trip 6 hours later
  fades exactly the same). `Mind._forgotten`: forget one person clears what his feel was about when it was about them;
  forget a person or everything clears every about and `mood.about`; the feeling stays (feltstate forget test).
- e2e `tests/e2e/mind_feltstate.e2e.mjs`: the runner hears "ok tone it down a little" from his notification; its own
  brain call carries `[In you: put out ("tone it down")]` at line 1 (not in the system message); memory.json has it at
  once and no `[In you:` in history; the runner SIGKILLed loses none of it; the page takes his saved life in place
  (`store.data.life === life.s`), its own save keeps it, and the page's next brain call carries the same line.
  Passed by hand (1/1, about 12 s). tests/run.sh doesn't run it until H0 adds the glob (request filed).

---

## Test evidence

Unit, on the lane after every change (no network, no key):

| Suite | Result |
|---|---|
| tests/unit/mind/run.sh (all blocks) | 352, 67, 21, 13, 18, 125, 111, 84 pass; 0 fail |
| tests/unit/life/run.sh | life/governor/probe/affect (Auckland) 60 pass; life+affect (New York) 29 pass; test_server.py 111 OK; killswitch browser 3 pass |
| new: affect.test.mjs | 10/10 in both zones |
| new: feltstate.test.mjs | 14/14 (and under Pacific/Auckland) |
| new: pull.test.mjs / why.test.mjs | 5/5, 3/3 |
| e2e mind_feltstate.e2e.mjs | 1/1 |

Fixed lines (Gate G1 part): sha256 of the fixed files equals W's, byte for byte, unedited: kidguard.test.mjs
6ecfe070…, safety.test.mjs 33624d2e…, freewill.test.mjs 5c02018b…, fixtures/safety_golden.json 2aa7ea21…,
fixtures/freewill_golden.json 5f526cd7…, fixtures/kidguard_vectors.json 275e46b5…, fixtures/minor_vectors.json
9efac7e2…, runner.test.mjs c34d17f2…; and js/kidguard.js, js/kidguard_words.js, js/safety.js are untouched. The
Free will and Safety goldens and KidGuard pass unchanged (TZ=UTC block: 125 pass). fixed_blocks: "OK: 3 fixed block(s)
byte-identical".

Full suite: (filled in with Part B) the Part A run never finished. On the lane, `sh tests/run.sh` stops at
tests/unit/hands/runners.test.mjs because tests/e2e/mind_feltstate.e2e.mjs isn't run by any runner until H0 adds the
mind e2e glob (MIND1_H0_mind_e2e_glob.md); every unit section before it was green. The whole suite with Parts A and B
and the requested values applied is in BUILD_B.md (G1, G2(a), G2(b)).

## Free checks (no brain calls, no spend)

- **Finding-0 control, dry** (`tools/finding0_dry.mjs <root>`, results in `finding0_dry_W.json` and
  `finding0_dry_lane.json`): CTLa (annoyed 0.9, lust 10, attention 20, boredom 10, whim 10) vs CTLb (horny 0.9,
  lust 95, attention 90, boredom 90, whim 90) through each tree's own scripted-brain harness.
  W: the whole request byte-identical (the audit's Finding 0 reproduced). Lane: system messages identical, one line
  differs, line 1: `[In you: annoyed]` vs `[In you: horny · wound up · not looked at enough · bored · restless]`
  (hearing them takes 8 off attention and 15 off boredom first, hence the bands). The fixed 19:30 clock isn't faked
  here; both arms run in the same minute.
- **48-hour simulation** (`sim_life.mjs <root>`, results in `sim_life_lane.json`, `sim_life_W.json`):
  - lust over 50 in 16.3% of waking steps (bar 35%; W 89.9%): PASS
  - text weight 0 toward a cut-off owner (0.495 when open): PASS
  - no single taste over 60% of 200 picks (top 28%): PASS
  - IN YOU present in 52.8% of turns (bar 30-70%): PASS
  - no mood above 0.2 after a 9-hour night unless re-felt (both mornings 0): PASS
  - reach share falls 2x from `put out` to `smug`: **near miss at equal strength**. With sulk 0.6 vs glow 0.6 the
    share ratio is 1.995. From his own word through `life.felt`: 1.60 at strength 0.5, 2.13 at 0.7, 3.04 at 0.9.
    The multipliers are exactly mechanics §4.1's; I didn't retune them to pass a band. If the lead wants 2x at every
    strength, the item to revisit is the reach row of §4.1 (e.g. sulk's 0.7 -> 0.8, or glow's 0.6 -> 0.7).
  - The simulation's own choices: asleep 22:00-07:00 Texas, the app open about 40% of waking hours, somebody speaks in
    about one 5-minute step in six, he does something of his own about once an hour. Without his own doings the needs
    run to 100 and IN YOU shows in 96% of turns, so that share depends on how busy he is.

## Requests filed (hands_build/requests/)

- `MIND1_H0_mind_e2e_glob.md`: tests/run.sh runs `tests/e2e/mind_*.e2e.mjs` by glob, guarded like the hands glob.
- `MIND1_H23_builder_mind.md`: main.js builder view shows `life.feelings()` and the `felt()` numbers (read-only).
- The other §D requests (H2 doc patch, rightnow docSha, H10 mirror labels, H29 install note, owner choices) belong to
  Part B and step 14; not filed here.

## Notes for the merge (not merged)

- Shared signature changes: `Life.hear` gains `minor` and `who` (backward compatible); `_onTag`'s feel branch defers
  the commit to `_commitFeels`; `Spontaneity.schedule` takes `minor`; `Records.pref` takes `why`.
- `life.test.mjs` bans the substring "WORK" in life.js, hence `PRAISE_RE`. The respell test scans string literals for
  dialect, so none are in string literals.
- Rules kept: nothing in the fixed lines moved; nothing of the wanting kind with a minor; no warnings or disclaimers
  added for adults; no code writes into his thought or his mouth (IN YOU is bracketed input like the camera, and repairs
  still only cut); no model named; no goal, plan or to-do field added; no venice_key.txt opened; no paid call.
