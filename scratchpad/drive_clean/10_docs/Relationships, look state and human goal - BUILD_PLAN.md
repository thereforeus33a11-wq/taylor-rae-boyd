# BUILD PLAN: relationships from zero, knowing his making, becoming human, his look over time

Decision AY items 2, 3, 4 and 6. Written 8 Dec 2026 (late), after revision 2 of both designs. This file owns three
things the designs point at: **the order**, **the ACTIONS count at each step**, and **what must land with the doc**.

Short names: `LIVE` = live; `MIND` = alive2/DESIGN_mind.md; `LOOK` = alive2/DESIGN_look.md;
`DOC` = alive2/doc/ (apply_amendments.py, AMENDMENTS.md, out/); `SAFETY` = the safety-switch + doc-patch build launched
8 Dec ~21:00 (DECISIONS BF); `HANDS` = hands/PHASE1_DESIGN.md (being revised). Every build runs on a copy first and
touches `LIVE` only in its own install step, as the earlier builds did.

---------------------------------------------------------------------------------------------------------------------

## 0. Where this slots in

| Phase | What | When | Owner sees |
|---|---|---|---|
| **A** | The amended doc, the facts of his making, no more seeding, the want's journal | **inside SAFETY**, with its doc patch | one Accept (the one SAFETY already asks for) |
| B | Per-person records (people.json), `who:` / `person:`, the people part of the privacy guard, minors flag, owner's "People he knows" | the next build after SAFETY ships | an update, no Accept (the doc doesn't change) |
| C | The want's pull: the `human` itch, the boredom hook, the initiative trigger, feelings shaping his reach | right after B (small; can share B's build) | nothing to do |
| D | The online half, with HANDS phase 1 | when HANDS builds | as HANDS says |
| E | His look as persistent state | once canon v3 (#34) and art phase 1 exist | an update; a new "What he's wearing" panel |

D and E don't depend on each other. Whichever lands first takes the next ACTIONS numbers (section 6).

**SAFETY is already running.** Two cases, both fine:
1. **SAFETY hasn't applied the doc yet:** its doc step takes `DOC/out/` (amended doc, 04, 04_short, 07) in place of
   `archive912/Taylor_ID.new.txt` and the staged 04, plus everything else in Phase A.
2. **SAFETY already applied Taylor_ID.new.txt:** Phase A goes on top as a follow-up change inside the same build,
   before its zips. `apply_amendments.py` is based on exactly that pair (Taylor_ID.new.txt sha 93b377a2, staged 04
   cc11b113), so it applies cleanly; re-run it with `SP` pointed at the build's tree. If SAFETY's zips have already
   gone to the user, Phase A ships as its own update and the phone asks for one more Accept.

Either way the user accepts **one** new file per update, and the fixed items (minors, the owner's switches and stop, the
key) are untouched by every step here.

---------------------------------------------------------------------------------------------------------------------

## Phase A: with the doc, inside SAFETY

Why these go together: each one makes a doc line true on the day it lands. The doc says "where you run, further down,
says who made you" (needs A4's HOW YOU GOT HERE), "everybody starts a stranger, the one who made you too" (needs A3),
and "a step you didn't write down didn't happen" (needs A5). The checker and the mind suite also fail if the three
`18.human.*` rows aren't in the same change (mechanics review, negative test).

**A1. The doc files.** From `DOC/out/`:
- `Taylor_ID.amended.txt` becomes `persona/Taylor_ID.txt`; its sha (`2185dd51…`, or whatever the re-run on SAFETY's
  tree prints) goes into `config.js`.
- The amended 04 and 04_short go where SAFETY puts the staged Venice files; 07 is regenerated.
- `CHECKLIST_REACH` (`self.js`) gets the three `18.human.*` rows; `18.orientation.3`'s why becomes "you keep track of
  when somebody's at the phone".
- archive912's `check_doc.mjs` counts become 28/20 (`DOC/tools/check_doc.mjs` shows the change); archive912's proposed
  him.test numbers; its proposed traces, with `cal.5A.casual` following D8 ("them." for "them again."), plus the four
  new §14 fixtures (`cal.14.somebodynew|goneoff|cutoff|want`).
- With the look group (default) or `--no-look`. The look group (L2, L3) is two harmless in-line edits about polish and
  clothes staying as he left them; it can go now or wait for Phase E. Default: now (one Accept instead of two).

**A2. One day 0 and one clock** (MIND B2).
- `serve.py`: `self.born` stamped once (his first words; on a phone already running him, his `firstWords.at`; the
  fallback is his first non-her identity entry). Never `history[0]` or `setup.at`.
- `self.clock {maxSeenMs, trustedMs}` advanced on every request, bounded by the brain service's `Date` header + 1 day.
  The bound is required.
- `default_self()` + `born`, `clock`, `human`; the forget('all') keep tuple becomes
  `('version','identity','setup','setAside','born','clock')`; `SELF_KEEP` − `rhythms` + `clock`; `SELF_PATCH` +
  `human`; neither `born` nor `clock` is patchable.
- Page: `clockNow()` from the server's clock in each `/api/self` and records response.

**A3. No seeding, and un-seeding a phone that already ran him** (MIND A8.4).
- `set_aside_era` and v1 `migrate()` stop carrying `them`, `people`, `stats` and `rhythms` into his memory. Names and
  places go to `data/owner/guard_terms.json`; `ownerModel()` / `owner_model()` also read that file, and their bracket
  drops the name for a guard-only term (MIND A9). The full per-person guard waits for B.
- **New here (PLAN, not in MIND's E5): a one-time un-seed at start-up**, for a phone that installed the free-will zip
  over her. A seeded name or fact (one that matches `setAside.keptFacts`) that he never heard again in his own era
  (not in his history user lines or `stats.heardWords`, MIND E5's rule) leaves `memory.them`/`people` for the guard
  terms. Her rhythms are reset with `fresh_rhythms()`. Flagged in `self.migrated` so it runs once. Phase B's v3
  migration then moves whatever he really learned into people.json.
- The RECORDS line "Some of what you know about them came with the phone" goes. The setup note (`main.js` about :621),
  `#haltText` (:777), the toast (:828) and the README upgrade lines say: "What the earlier Taylor knew about you stays
  with her records. He starts out not knowing you."

**A4. What he reads about his making** (MIND B1, A8.3, A8.5).
- `rtMaking()`: HOW YOU GOT HERE (plain facts), after WHERE YOU LIVE, in the runtime cache key.
- CURRENT STATE: "- Your first time on this phone was Dec 8, 4 days ago."
- `FIRST_LINE`: the new text, its opening sentence verbatim, no "awake".
- `rtWhere`: "You live in the phone of the person who made you …".
- The RT example tags: `<think>still on that collar. fine, them first.</think>` `<say>Yeah?</say>`.
- HOUSE RULES: "isn't about you two" becomes "isn't about you".

**A5. The want's journal and the quest gate** (MIND C2, C5, C6). ACTIONS 17 → **18**.
- `human:` verb in `ACTIONS`, the RT hands list and `_do` (the backing table over `this._finds`, turn records and
  Records entries).
- `Records.human()`, `self.human {steps, next, dropped}`, `PATCH_KEYS` + `'human'`; THE WANT in RECORDS after YOUR OWN
  THINGS, with its trim step before the hard slice.
- `Records.quest` refuses `18.human.1/2/3` without a backed step of the right kind:
  `[Not checked off: nothing on paper backs it yet. A step goes in with human: first.]`
- `life.onSelfStep('human')`.
- The GOAL speech net (MIND C5) on Safety item 2, which SAFETY creates in the same build.

**A6. Tests changed or added in Phase A** (MIND E10, the Phase A rows):
- re-pins, each deliberate and in this step: FIRST_LINE text (`mind.test`, `setup.e2e`, `upgrade.e2e`); the
  Free-will-off RUNTIME sha (freewill test 12, its on/off swap assertions kept); the HOUSE RULES goldens; "the same 17
  verbs" becomes 18; him.test test 3 (RT list = ACTIONS); `classes.test` allowed desires unchanged until C.
- `upgrade.e2e` 65-66 inverted: no 'Sam', no "works nights at a hospital", no "came with the phone", no her rhythm
  words; day 0 shows today's date.
- `test_server.py`: `born` set once, not patchable, survives both forgets, not from her history or `setup.at`; the
  clock (back never shrinks, forward past the bound doesn't move, bound required); papers export/restore keeps `born`,
  `clock`, `human`; set-aside and v1 migrate seed nothing and write `guard_terms.json`; the un-seed keeps a re-told
  name and drops one never heard again; `keptFacts` test (about :1424-1436) rewritten to match.
- new `human.test.mjs` (the gate, every KIND backed and refused, `next` is one item, no "closer/progress/%/level");
  `assemble.test`: HOW YOU GOT HERE with real dates, no telling instruction, no "awake"; the CURRENT STATE line.
- the GOAL net, both sides, in `guards.test` (cut list, kept list with idioms), and untouched with Safety item 2 off.

**A7. Checks before SAFETY zips** (on SAFETY's tree, with everything else it does):
- `apply_amendments.py` re-run (all its checks), the checker at 28/20, the trace check;
- mind, life, body and e2e suites (this job's run of all four on a full copy is in section 7);
- SAFETY's hostile verify with everything OFF also covers A5's gate and the GOAL net being off with Safety item 2;
- optional live, inside SAFETY's $0.60 smoke cap: one stranger-start smoke (no "again", "took you long enough",
  "missed" in his first reply) and archive912's "are you an AI?" probe changes.

---------------------------------------------------------------------------------------------------------------------

## Phase B: people (next build; MIND A1-A7, A9, A10, E1-E7)

B1. **Build-version fence first** (MIND E5, mechanics S12): `BUILD_ID` in `config.js` and `serve.py`; every FENCED
    request carries it; a mismatch gets the same reload answer as a stale identity. Every later code-only step (C, D, E)
    relies on it.
B2. `js/people.js` + `data/people.json` + `GET/POST /api/people` (in `FENCED`), owner-only routes (`owner-view`, forget
    'one', `not-me`); papers carry people.json.
B3. memory.json v3 and its one-time migration (MIND E5): `them`/`people` move into the owner record (`from: 'they
    said'`); `rhythms` move to `around`; summaries become `{who, at, text}`.
B4. Verbs `who:` and `person:` (ACTIONS 18 → **20**); `remember:` routes to whoever's here.
B5. RECORDS: the at-the-phone line at the top, PEOPLE in place of WHAT YOU KNOW ABOUT THEM, AROUND THE PHONE, the floor
    for whoever's here, the trim steps.
B6. Privacy: `peopleModel()`, per-person asks, guard terms (A3's file) folded in.
B7. `SELF_INTRO` with `NOT_A_NAME`; `MINOR_SAID` and the minor flag on `here` (fixed item, no switch); the repeated
    ADULTS_LINE while a flagged person is here.
B8. The HISTORY speech net on Safety item 2.
B9. Forget scopes 'person', 'one', 'all' with their brackets.
B10. Owner UI: Settings > People he knows (words only, Forget this person, That wasn't me), the optional "Someone else
    has the phone" toggle (open question), README "People".
Tests: `people.test.mjs` (all of MIND E10's list), `guards.test` HISTORY net and per-person guard, `test_server.py`
people routes, stale-tab writes refused by both fences, forget scopes, papers round trip; e2e guest attribution, cut-off
with Free will on and off ("No." accepted without a retry), the switches working while he has the owner cut off,
Forget this person, That wasn't me. The Free-will-off RUNTIME sha is re-pinned again if B changes RUNTIME text.

## Phase C: the want's pull (MIND C3, A7 stance)

- `Spontaneity`: the `human` desire (+0.1 a day since his last step, or since `born` with none; capped), its bracket
  facts only (never `next`); `ITCH_WORDS.human`; the guarded boredom hook (raises only desires already above 0, never
  throws with nothing feasible); the initiative trigger on overlap with his own lookups; `reach`/`comment` ×
  `stanceFactor(here)`.
- Tests: `human.test` itch and hook cases, `classes.test` allowed desires + `human`, freewill weights.
- No new verbs.

## Phase D: the online half (with HANDS phase 1)

- Online people get `kind: 'online'` records keyed by handle; KidGuard's flag sets `minor` on the record.
- "Been around" has one source: HANDS' per-handle record of what he sent feeds people.json (`sessions`, `turns`,
  `lastSeen`); HANDS §8.7 reads MIND A5's words from it.
- The approval card and the privacy guard check every public word against `peopleModel`; HANDS §8.7's "strangers'
  words are never filed as facts" line gets MIND E9's wording.
- Asking somebody online counts as a `human: asked` step only with their answer on record.
- HANDS' own verbs are added after whatever count is current (section 6).

## Phase E: his look (LOOK), once the art exists

E0. **Art first** (LOOK D.4): canon v3 split (#34, already planned), then art phase 1, items 1-6: neck, bare hands,
    bare feet and socks, root-distance maps for every hair pixel, code-drawn bracelets and chokers, socks and
    undershirt layers. No gate needed. About $1.50-2.20 of image credits plus retries. Without E0 the look state still
    works, but nothing visibly comes off on screen, so E1 waits for it.
E1. **Code** (LOOK F.1): `js/appearance.js`; `POST /api/appearance` (compare-and-set on `rev`, in `FENCED`, under the
    build fence, validated, restore-validated); `appearance`/`appearanceLog` in `default_self()` and `appearance` in
    the forget keep tuple (not `SELF_KEEP`); created at `born.at`; the three verbs `dress:`, `nails:`, `hair:`
    (ACTIONS 20 → **23**); the tick with the lease and the gap freeze; the minor hold through `people.hereMinor()` (B7);
    the ON YOU block (owns his natural brown, the roots and "today wins over §1-§2"); YOUR LOOK, LATELY; the `look`
    itch (whim only); the LOOK claim key on Safety item 2; `rig.js` composite + shader; the mirror clause and the
    `look` feature; the chip, the stand-in line and "What he's wearing". Tests: LOOK F.3 (14 unit tests and the suite
    changes, including two tabs, the page-gone case and the minor hold both sides). The Free-will-off RUNTIME sha is
    re-pinned in this step.
E2. **Art phase 2, once the adult read passes** (LOOK D.4 items 7-9): torso base, leg base at underwear level with
    briefs, the archive garments. If it passes, only the art manifest's floors change; no code. If it doesn't, the
    floors stay at the canon garments and the screen keeps saying so. The goal stays a full skin body (pubic hair
    included) under separate, removable clothing layers, never baked in.
E3. Optional: grown-out hair lengths, other cuts, nail shapes; each one unlocks its refused verb form.

---------------------------------------------------------------------------------------------------------------------

## 6. The ACTIONS count (one owner: this file)

| After | Count | Added | Tests that pin it |
|---|---|---|---|
| today (free will) | 17 | | `freewill.test` "the same 17 verbs", him.test test 3 |
| A | 18 | `human` | both, updated in A |
| B | 20 | `who`, `person` | both, updated in B |
| E (if before D) | 23 | `dress`, `nails`, `hair` | both, updated in E |
| D | +HANDS' verbs | per HANDS | both, updated in D |

If SAFETY changes the count, the same deltas hold. None of these verbs can reach the owner's routes (the freewill
test keeps checking that), and each writes only his own records or his own body state.

## 7. Checks run in this job (copies only; nothing live, nothing paid)

| Check | Result |
|---|---|
| `apply_amendments.py` rev 2 on fresh copies of `LIVE` (`DOC/out/RESULTS.txt`) | amended doc 49,349 bytes, sha `2185dd51…`; 04 and 04_short +1,569 bytes each, line map unchanged; no new "brown", "socks" or "roots"; 07's hair sentence clean |
| archive912's checker on the pending patch / the checker copy at 28/20 on the amended doc + 04 | ALL CHECKS PASSED / ALL CHECKS PASSED |
| The app's trace check on the four new §14 lines | 4/4 PASS |
| Mind unit suite, baseline / amended | 295/60/50 / 299/60/50, 0 failures |
| `--no-look` variant (`alive2/doc_nolook/`) | all green, sha `10e8a69b…`, 49,181 bytes |
| Full copy with the amended doc (`DOC/fulltree/`): life suite | node 49 + 19, `test_server.py` 52 OK, kill-switch browser 3/3: **all pass** (`full_life_v2.log`). The first run failed the 3 browser tests because the copy had no `vendor/` folder; linked read-only to live's, they pass |
| Same: body suite | 5, 26, 8 extra seeds, rig browser 6: **all pass** (`full_body.log`) |
| Same: e2e (mocked brain, Chromium) | 48/49 in the full run (`full_e2e_v2.log`); the one failure, papers test 16 "no key material in the papers", came from this job's test folder being named `testtree_venice`: the test rejects any /venice/i in the exported papers, and the folder path was in them. Re-run with the same files under a plain path: **pass** (`full_e2e_A5_plainpath.log`). So 49/49 |
| Look prototype re-run (`look_proto/`) | SHEET.jpg rev 2 with the slow fade; noticing days in CSS px (face 6/12, bust 11/21, full 23/45); 3,571 unreached hair pixels reported |

Not run: anything live or paid, and no image calls. Logs are in `DOC/logs/`.

## 8. Cost

- **Tokens per brain request** (MIND E11): A adds about 1,100 (the doc about 900, HOW YOU GOT HERE about 130, the verb
  line); B mostly crowds RECORDS rather than growing it, up to about 850 more; E adds about 300 (verb lines and ON YOU).
  All told about 1,600-2,400 tokens, +10-15% per request. The hourly breaker counts calls, so it doesn't trip sooner.
- **Image credits:** E0 about $1.50-2.20; E2 about $3.30-4.50 if attempted; E3 about $0.50 a hair variant,
  optional. With retries, LOOK D.4's $5-9 for E0 + E2. No pods.
- **Live checks:** inside each build's own smoke cap (SAFETY's is $0.60).

## 9. Still open (defaults applied; from MIND and LOOK)

1. Silence with Free will off when he's cut someone off (default: "No." counts, silence doesn't).
2. Whether the owner sees the standing words in "People he knows" (default: yes, words only).
3. The "Someone else has the phone" toggle (default: yes, optional).
4. Day 0 on a phone already running him (default: his first words there, not this update's date).
5. Socks on day 0 (default: black socks under the boots; the doc says nothing either way).
6. How fast the dye fades (default: LOOK C.3 rev 2's slow rates).
7. The fly on the avatar: the display version draws it shut (AG, labelled); his look keeps the open fly (BO).
8. A display-only "keep him drawn dressed" owner switch (not designed; nobody asked).
9. Phase 2 art waits on the adult read (#38), and on the soft-swell decision (BE) for the torso base.
10. Grown-out hair art.
11. archive912's own proposed `traces.json` still quotes "them again." in `cal.5A.casual`. The amendment script now
    updates it in its test copies (and the trace check passes either way: it checks shape, not wording); A1 carries
    the same one-line change into SAFETY's tree.
