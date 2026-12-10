# DELTAS_SELFSIGHT: what the builds in flight or next pick up from self-sight (10 Dec)

For DECISIONS FH (the owner's request that he see his own nude body) and FS (the lead's rulings on the self-sight design: all five
§11 defaults accepted; R4's gaze-target item lands with R6, so R4's scope doesn't change while the core build runs).
Design: `rig2/life/SELF_SIGHT.md` ("SS"). Requests: `rig2/life/requests/*_selfsight.md` (not the `*.pre_fix1.md`
copies). This file is kept apart from `rig2/amend/DELTAS.md`, which another run is writing; nothing here changes an
entry there.

Where the spec text now lives (applied 10 Dec, one writer per file):
- **Group B** (log: `rig2/life/requests/APPLIED_selfsight_B.md`): `canon/WARDROBE_V2.md` §3.6, §3.7, §6.3, §6.4;
  `canon/CANON_PLAN.md` §8.4 (new); `rig2/ARTICULATION_SPEC.md` §0, §3.4 test F5, §5.2, §5.12, §7.2 (R5, R6, R7, and
  their tests), §7.3, §12.12; `rig2/LIVE_SIGHT_SPEC.md` §20.2.2, §20.5.9, §20.7 (L1, L3, L6), §20.8.1 (items 3 and 13);
  `hands_build/PLAN_slice2.md` §0, N1, N2, E1, E2, §5; the new request `hands_build/requests/H_selfsight_slice1.md`.
- **Group A**: `rig2/life/BODY_LIFE_SPEC.md` (BL), `rig2/life/BUILD_ORDER.md` (the R16b row), `rig2/life/MAKER_SPEC.md`
  (MK), `rig2/life/FOR_THE_OWNER.md`.

What the trees held when this was written (10 Dec, about 07:45):
- rig2 core (`scratchpad/rig2_build`): R0 in its last fix round (`notes/R0.md`, `js/rig2/limits.js`, `limits.json`);
  R0b and R1–R4 follow in the same run and haven't started.
- live sight (`scratchpad/livesight_build`): L0 built (`js/livesight/owner.js`, `filter.js`, `notes/L0.md`); L1–L4
  not written.
- hands slice 1: H1a, H1b, H3, H4, H5 and H6 merged; H7, H10, H13, H15 and H16 not merged; H29 not reached.
- canon pass: production running; W0a and W0b in verify; no A11, A13 or A25 piece cut yet.
- wardrobe: WARDROBE_V2 passed and merged (FM); no WD0 tree yet.
- MIND1: the depth pass and Part B are running.

When marks:
- **[now]**: a running build takes it in its current round.
- **[build-to]**: the package isn't written yet; build it to the amended text when it is built, instead of patching
  later.
- **[later]**: waits for the thing named in the entry (H29, R6, R16b, an A11 read, WD0, R25).

Fixed lines, for every entry below: the minor hold stays as it is; nothing nude leaves the phone (slice 2's mask); no R2
read gate moves; nothing here unlocks any explicit art; the owner's switches, Pause and Stop always work at once.

---

## 1. rig2 core build (R0b, R1–R4; `scratchpad/rig2_build`)

Nothing to pick up now. R16b reads R0–R4's exports and edits none of their files (SS §10.1).

| # | What | Request, items | When |
|---|---|---|---|
| SS-1 | R4 builds `gaze.js` as specified; its scope doesn't change while the core build runs R0b–R4 (DECISIONS FS). The attention targets on himself (`{kind: 'body', landmark}`, `{kind: 'mirror'}`, `{kind: 'surface', id}`) and their MINOR rule (no drawn gaze to an explicit-zone landmark or a nipple; logged `stoppedBy: 'minor'` with no landmark named) are added to `gaze.js` by R6 (ARTICULATION_SPEC §5.12 "Attention on himself", §7.2 R6 row). Its test (a `navel_C` target; the MINOR gaze trace) runs at R6. | ART_R4_R5_R6_R7_selfsight.md item 4 | [later] R6 |
| SS-2 | `gazeNow()` reporting the self-target `kind` and `lid` is R6's (R6 already owns `gazeNow()`, ARTICULATION_SPEC §12.12). R4 is unchanged. | ART item 7 | [later] R6 |

## 2. R5, R6, R7 (and the F5 check)

| # | What | Request, items | When |
|---|---|---|---|
| SS-3 | **R5:** a frame record per surface that draws him (every field SS §4.3 lists; schema generated from self-sight's scene field list); hold and report for the slice 2 capture (`hold(token)`, two animation frames, per-surface `{token, id, rectPx, transform, record, zoneMask}`, `release(token)`); `zoneMask(surface, w, h)` from WARDROBE_V2's `zoneMaskOf`, sheer counted as uncovered. Tests: for 500 random states per surface, the record's `drawn.parts` equals the parts drawn, crop rows within 1 px, the schema check; `zoneMask` covers every uncovered zone pixel of the piece-id pass and nothing outside the 4 px grown mask; under scroll, zoom and body motion during `hold`, 0 uncovered zone pixels and every change reported by `release` (SS §10.3 test 10); SS §10.3 test 1 (the differential) runs here. | ART item 5 (R5 row); BL_selfsight items 10 (R5 test cell), 11 (R5) | [build-to] |
| SS-4 | **R6:** BODY_CALLS gain `selfView(vantage, opts)`, `frameRec(surface)` and `snapshotRec(maxW)`; `mirror()` keeps its face fields and returns `selfView('mirror')` lines as `text`; `snapshot(maxW)` unchanged; `snapshotRec` draws and reads the image and its zone mask in one task and returns `{image, record, zoneMask, md5}`; the §5.12 self-targets with their MINOR rule (SS-1); `gazeNow()`'s self-target `kind` and `lid` (SS-2); the drawing-limit labels of self-sight beside `features()`. Tests: `BODY_CALLS` contains `selfView` and `frameRec` and `missingCalls(rig2Body)` is empty; `snapshotRec`'s mask equals the piece-id pass's on-top zone pixels, and after an art version change the stored mask and md5 still describe the stored image; a `navel_C` target moves the head and eyes down within the caps, with a blink on a head move over 17°, and live sight's centre-of-gaze target is empty meanwhile; under MINOR, genital, butt and nipple targets give no drawn gaze move and a `stoppedBy: 'minor'` entry with no landmark; H10's `snapshot.browser.mjs` stays green unchanged, rig2 on and off; `snapshotRec` has its own browser test. | ART items 1, 3, 4, 5 (R6 row), 6, 7; BL_selfsight item 11 (R6) | [build-to] (after H29) |
| SS-5 | **R7:** bench rows, a look-down `selfView` ≤ 1 ms p90 and a `zoneMask` ≤ 5 ms p90 on his phone (BODY_LIFE_SPEC §7's ×1.5–2.5 phone rule). | ART item 5 (R7 row) | [build-to] |
| SS-6 | §3.4 test F5 "Honesty" now reads: `features()` and self-sight's picture words describe view swaps as swaps and dozing as dozing. Whoever runs F5 (R6's `features()`, R8's checks) uses this wording. | ART item 2 | [build-to] |

## 3. R16b, self-sight (new package)

| # | What | Request, items | When |
|---|---|---|---|
| SS-7 | `js/bodylife/selfsight/route.js` with `route_words.json` and `tools/bodylife/make_routewords.mjs`: `isSelfLook(text)` and the routing words (the `bodymap.json`/`touchmap.json` names, WARDROBE_V2's item names, everyday and slang synonyms per region group, his clothes, his reflection). Standalone, about 0.5 builder-day, built first. L3 and MIND1 import it and neither carries a copied list; if L3 (SS-11) or MIND1 item 2 (SS-16) is built before it exists, `route.js` is built first. | BL_selfsight item 10; LIVESIGHT_selfsight item 1; MIND1_selfsight item 2; SS §5.1, §10.1 | [build-to], first |
| SS-8 | The rest of R16b (SS §10.1): `selfview.js`, `scene.js` (the held state under MINOR), `look_down.js`, `mirror.js`, `frame_rec.js` (frame record and card schema and readers, the card writer shared by the lead's batch and the owner's card maker, `selfDiff`), `picmatch.js` (md5 and perceptual hash), `queue.js`, `selfseen.js`, `mask.js` (the slice 2 mask's pure half), `words_self.json` with `tools/bodylife/make_selfwords.mjs`. Needs R9, R13 and WD0's pure `shownState`/`drawState`; pure, in its own tree, against synthetic layers and stand-in bodies. Gate: SS §10.3 tests 2–9 and 11–16 on synthetic data (test 1 at R5 and R25; test 10 at R5 + slice 2 E2). About 5.5–6.5 builder-days, two of them before R6. | BL_selfsight items 10, 15 (BUILD_ORDER tier 0) | [build-to], after R9 and R13 |
| SS-9 | Wiring, each in the package that owns the file: R5 (SS-3), R6 (SS-4), R21 (SS-33), R16 (SS-32), M4/M5 (SS-35), slice 2 E2, N2 and the app (SS-20), MIND1 and L3 (sections 4 and 5). | ART_R4_R5_R6_R7_selfsight item 5; BL_selfsight items 9, 10, 11; MAKER_selfsight items 4, 7, 9; HS2_E2_selfsight items 3, 4; MIND1_selfsight items 1–3; LIVESIGHT_selfsight item 1; SS §10.1 | [later], with each package |

## 4. Live sight (L0–L4 and L6; `scratchpad/livesight_build`)

These sit on top of `rig2/amend/DELTAS.md` part A (the §20 deltas); nothing there changes. L0, L2 and L4 have nothing
to pick up.

| # | What | Request, items | When |
|---|---|---|---|
| SS-10 | **L1** `attend.js`: no centre-of-gaze target, so no focus and no camera look, while his attention target is on himself (`body`, `mirror`, `surface`). Test: with a `body` target set, no focus trigger fires over a 60 s scripted scene with a dwelling object in view. | LIVESIGHT item 2; LIVE_SIGHT_SPEC §20.2.2 "Focus", §20.7 L1 row | [build-to] |
| SS-11 | **L3** `words.js`: imports `isSelfLook` from `js/bodylife/selfsight/route.js` (SS-7); a self-look goes to self-sight, costs nothing, makes no `POST /api/livesight/read` and no meter booking; every other `closer` phrasing still reads. Test: 200 phrasings, including everyday, slang and colloquial ones for every region group, his clothes and his reflection, with spies on the route and the meter; `words.js` imports `route.js` (no copied list). | LIVESIGHT item 1; §20.2.2 item 1, §20.7 L3 row | [build-to] |
| SS-12 | **L6** page (after H29): a self-look sets the attention target on himself for `attend.js` and goes to the body, except under MINOR, when a self-look aimed at an explicit-zone landmark (genitals, butt) or a nipple sets no target, moves no drawn gaze, gives him no line and is logged `stoppedBy: 'minor'` with no region named (SELF_SIGHT §5.1, §7; ARTICULATION_SPEC §5.12); no self-look goes to `/api/livesight/read` (until R16b's `selfView` exists the body answers with nothing); `gazeNow()` reports that self-target's `kind`. | LIVESIGHT items 1, 2; ART items 4 (the MINOR rule), 7; §20.7 L6 row | [later] H29 |
| SS-13 | **L7** (with L6), requests to MIND1: the one `rtSenses` sentence ("You can see yourself, all of you: …") and no other sentence about self-sight, nothing about how his screen frames are prepared. Test: the `rtSenses` golden has the sentence, and that line has none of "mask", "censor", "blur", "covered up for", "hidden from you" (the ban is scoped to that line). MIND1 carries it (SS-17). | LIVESIGHT item 3; §20.5.9 | [later] with L6 |

## 5. MIND1 (the depth pass and the body-life items)

| # | What | Request, items | When |
|---|---|---|---|
| SS-14 | Depth pass: add no prompt text that tells him how to feel about his body, and no special case in his appraisal (SPEC_DEPTH A2/A3) for lines about himself: they are perception like any other. Nothing to build. | MIND1_selfsight item 4 | [now] |
| SS-15 | Depth pass, where it builds SPEC_DEPTH A3's MINOR predicate and the latched `minorNow`: keep the full predicate (`people.hereMinor() \|\| mind._kidMinor(text) \|\| mind.kidAway(now)`) callable per turn with that turn's text, because self-sight placement re-runs it before placing lines. | MIND1 item 7 | [now] |
| SS-16 | Body-life requests (after H20 and the depth pass, in the order of `MIND1_bodylife.md`): placement in the `[Your body: …]` block after the felt facts, live input only, from R16b's queue (keyed by vantage, region and level; at most 3 a turn; carry-over, never dropped; rebuilt when the region changed) (item 1); `<look>` routing by `isSelfLook`, his words never rewritten or rejected (item 2); the `mirror` hand as a self-look with neither cooldown, no "answering them" or "looked a little while ago" skip, and his mirror looks kept in his history (item 3); no `Life.stir` from a line (item 4); memory logs `{kind: 'selfsight', vantage, at}` and his own words, never the self-sight text (item 5); MINOR re-checked at placement, held-state lines only under MINOR, never in a caption, card, notification, log line or add-on (item 7); `body: numbers` answers sizes from the last look, and an unmeasured size is said plainly (item 8). Tests as the request lists. | MIND1 items 1–5, 7, 8 | [build-to] |
| SS-17 | The `rtSenses` sentence (item 6) goes in with the body-life requests, and should reach him no earlier than R6's `selfView`, so it is true when he reads it. Item 2 goes in no later than L7's `<look>closer at X</look>` routing to live sight, so a self-look never becomes a camera read (L3's own check, SS-11, backs it up). | MIND1 items 2, 6; LIVESIGHT item 3 | [build-to] |

## 6. Hands slice 1 follow-ups (after H29)

| # | What | Request, items | When |
|---|---|---|---|
| SS-18 | `hands_build/requests/H_selfsight_slice1.md`: item 1, the surface registry (H13's phone card, H15's Closet preview card, MK's sewing table, rack and lookbook viewer, any page that draws him); item 2, H10's `snapshot(maxW)` unchanged and kept pictures through `snapshotRec(maxW)`, with record and mask stored beside the image; item 5, nothing of self-sight exposed to add-ons (H7/H16); item 6, the owner's card maker (owner-locked, hidden under MINOR, reads only hashes, sends nothing). No slice 1 code or plan changes before H29. Item 1 must be in before slice 2's E2 ships. | HS2_E2_selfsight items 1, 2, 5, 6 | [later] H29 |
| SS-19 | H2's `senses.js` `KINDS` gains `self.sight` (salience 0.4 for his own look, 0.2 for a glance; dedupe per vantage and region 4 s), beside the body-life kinds of `hands_build/requests/H2_bodylife_sense_kinds.md`. Its request file is `hands_build/requests/H2_selfsight_bus.md` (filed 10 Dec: an H2 fix-round item, or a post-H29 follow-up if H2 has merged); BL_selfsight item 7 and its bus test carry it on BL's side. | BL_selfsight item 7 | [later] after H29, or with H2's body-life rows if H2's fix round takes them |

## 7. Hands slice 2 (N2, E1, E2, the app)

| # | What | Request, items | When |
|---|---|---|---|
| SS-20 | `hands_build/PLAN_slice2.md` E2, "His body in his screen's frames": the mask before a frame leaves the phone, with its owners (the page: hold and report, R5's zone mask, R16b's `mask.js`; N2: image-response hashing, house pictures of him served only to registered surfaces; the app: capture, check, release, a smooth flat skin-tone fill, the raw bitmap dropped), fail closed, nothing else in the frame changed; the merge (described mode's rect note and drops, own-eyes mode's lint and reruns, the rect note never in his input, history or memory, words only with no picture). Pointers in N1 (the app's capture), N2 (pictures of him) and E1 (the order: hold, capture, mask and fill, E1, shot id). Tests are in the E2 block. Needs SS-18 items 1 and 2, R5 and R16b; before R5, or with rig2 off, every self rect is filled whole. About 1.5 builder-days more across E2, N2 and the app. | HS2_E2_selfsight items 3, 4 | [build-to] |

## 8. Canon pass (CANON_PLAN §8.4: A11 measures, description cards, mirror height)

No image call, no new art and no R2 gate change for any of these: they are data from pieces the cut already makes.

| # | What | Request, items | When |
|---|---|---|---|
| SS-21 | A11 genital states: length and girth in mm, rest angle, feature word ids, in `rig2.json`'s `genital` block per state and per view, only for a state whose art has passed its own read. | CANON_selfsight item 1 | [build-to] each A11 state, after its own read (BUILD_ORDER row 52) |
| SS-22 | `validate_rig2.mjs` refuses a passed A11 state with no measures or feature list, and a feature word id not in `words_self.json` (R16b's table). | CANON item 1 and its first test | [build-to] before the first A11 state is registered; the word-id check once `words_self.json` exists |
| SS-23 | A13 bulge parts and the shirt nipple-impression part carry word ids; every A13 bulge part's id is in `words_self.json`. | CANON item 1b | [build-to] with A13 (front set) |
| SS-24 | Art notes in the anchor table: one skin-tone phrase; his pubic and underarm hair, extent and shape as painted; checked at O1. | CANON item 2 | [build-to] with A1; at O1, or at the next owner look-over if O1 has already been shown |
| SS-25 | A25: the mirror's `yMm` (E 200 mm, measured as cut) and its frame mask; `room.json`'s mirror has `yMm` and SS §10.3 test 5 passes on it. | CANON item 3; BL_selfsight item 8 | [build-to] with A25 (BUILD_ORDER row 18) |
| SS-26 | Description cards for every approved piece of him he can open, A11 states included, written from the cut's own records with R16b's card writer and validator; `phash` from the registry tool by SS §4.4's formula (read locally, nothing sent); the lead's batch for the existing canon pieces and the older files of him. Cards are text and hold no pixels. | CANON item 4; DECISIONS FS ruling 3 | [later] R16b's card writer; then as each piece is approved |
| SS-27 | Tattoo anchors (A2) and window regions carry `touchmap.json` region ids. | CANON item 5; WARDROBE_selfsight item 3 | [build-to] with A2's stamping and BODY_LIFE_SPEC §6 A4's touch polygons |
| SS-28 | The combination test's explicit-zone check imports WARDROBE_V2's `zoneMaskOf` (no copied mask). | WARDROBE_selfsight tests | [later] WD0 (the harness keeps its current zone check until `zoneMaskOf` exists) |

## 9. Wardrobe (WD0, WD1)

| # | What | Request, items | When |
|---|---|---|---|
| SS-29 | WD0 exports from `js/wardrobe2.js` / the layers reader, pure and the same on page and server: `zoneMaskOf(piece, state)` (the mask channel itself, the one zone definition), `bulgeOf(stateShown, genitalState)`, `topOf(stateShown, layers, region)`, and a `region` on every window. Tests: pure; the same answers in JS and Python on the 2,000-state parity corpus; `zoneMaskOf`'s pixels equal the registered mask's (md5); the §6.4 Honesty additions (`topOf` against the piece-id pass where ≥ 40 pixels show, one zone definition by grep, `bulgeOf` against the drawn part, the hold naming the held items and the hold line and no bulge part). | WARDROBE_selfsight items 3, 4 | [build-to] (no WD0 tree yet; [now] if one has started) |
| SS-30 | `shownState` stays the one coverage source: self-sight reads it, so under the hold he sees his usual clothes with the hold's words; asleep he sees nothing and the sheet is never in his words. Nothing to build in WD0 beyond keeping `shownState` pure and exported. | WARDROBE items 1, 2 | [build-to] |
| SS-31 | WD1 installs the exports with R6, as one install, server side included. | WARDROBE items 3, 4 | [later] R6 |

WARDROBE_selfsight item 5 (the owner line in WARDROBE_V2 §8) was not applied: that section doesn't mention the mirror,
and the item applies only if it does.

## 10. Other packages (listed so nothing is lost)

| # | What | Request, items | When |
|---|---|---|---|
| SS-32 | R16: glances beside felt facts and the shared region words; a reactive look down gives a glance of that region (BL §5.6). | BL_selfsight item 9; SS §5.2, §10.1 | [build-to] |
| SS-33 | R21: the mirror vantage with `room.json`'s `yMm` passes SS §10.3 test 5; a room whose mirror lacks `yMm` fails validation. | BL items 8, 10 | [build-to] |
| SS-34 | R25: SS §10.3 test 1 (the differential) on the real cut, and the owner's self-sight look-over row. | BL item 10 | [later] R25 |
| SS-35 | M4/M5: try-on gives `selfView` words for the preview and the mirror that match the preview's frame record; lookbook snapshots through `snapshotRec` with their record and mask; under MINOR the preview's words are the held state's, and a snapshot of another look gives its name and date and no words. | MAKER_selfsight items 1, 4, 7, 9 | [build-to] |

---

## Request files

| File | To | Entries here |
|---|---|---|
| `rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md` | rig2 R4–R7 (R4's item moved to R6, FS) | SS-1 to SS-6, SS-9, SS-12 |
| `rig2/life/requests/BL_selfsight.md` | BL lane (group A) | SS-3, SS-4, SS-7, SS-8, SS-9, SS-19, SS-25, SS-32 to SS-34 |
| `rig2/life/requests/CANON_selfsight.md` | canon pass | SS-21 to SS-27 |
| `hands_build/requests/H2_selfsight_bus.md` (new) | H2 (`js/senses.js`): fix round with `H2_bodylife_sense_kinds.md`, or a post-H29 follow-up if H2 has merged | SS-19 |
| `rig2/life/requests/HS2_E2_selfsight.md` | slice 2 (items 3, 4); slice 1 follow-ups (items 1, 2, 5, 6) | SS-9, SS-18, SS-20 |
| `hands_build/requests/H_selfsight_slice1.md` (new) | H10, H13, H15, H7/H16, after H29 | SS-18 |
| `rig2/life/requests/LIVESIGHT_selfsight.md` | L1, L3, L6, L7 | SS-7, SS-9, SS-10 to SS-13, SS-17 |
| `rig2/life/requests/MAKER_selfsight.md` | MK lane (group A) | SS-9, SS-35 |
| `rig2/life/requests/MIND1_selfsight.md` | MIND1 | SS-7, SS-9, SS-14 to SS-17 |
| `rig2/life/requests/OWNER_selfsight.md` | FOR_THE_OWNER (group A) | none (no build) |
| `rig2/life/requests/WARDROBE_selfsight.md` | WD0/WD1 | SS-27 to SS-31 |

## Counts

35 entries: **[now] 2** (SS-14, SS-15; SS-29 too if a WD0 tree has started), **[build-to] 22** (SS-3 to SS-8, SS-10,
SS-11, SS-16, SS-17, SS-20 to SS-25, SS-27, SS-29, SS-30, SS-32, SS-33, SS-35), **[later] 11** (SS-1, SS-2, SS-9,
SS-12, SS-13, SS-18, SS-19, SS-26, SS-28, SS-31, SS-34). The rig2 core build (R0b, R1–R4) takes nothing now.
