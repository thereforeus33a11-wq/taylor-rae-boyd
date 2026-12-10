# APPLIED_selfsight_B: group B's self-sight request items (10 Dec)

For DECISIONS FH and FS. Design `rig2/life/SELF_SIGHT.md`. Requests applied from `rig2/life/requests/*_selfsight.md`
(not the `*.pre_fix1.md` copies). Spec text only: no code, no build, no test run, no network or image call.

Copies made before the first edit (none existed): `canon/WARDROBE_V2.pre_selfsight2.md`,
`canon/CANON_PLAN.pre_selfsight2.md`, `rig2/ARTICULATION_SPEC.pre_selfsight2.md`,
`rig2/LIVE_SIGHT_SPEC.pre_selfsight2.md`, `hands_build/PLAN_slice2.pre_selfsight2.md`.
New files: `hands_build/requests/H_selfsight_slice1.md`, `rig2/amend/DELTAS_SELFSIGHT.md`, this log.
Not touched: `rig2/life/*.md` specs (group A), `AGING_SPEC.md`, `rig2/amend/DELTAS.md`, `rig2/amend/FOR_THE_OWNER.md`,
any slice 1 code or slice 1 plan. Everything outside the anchors below is byte-identical to the copies (checked by diff).

## Log (request file, item: target file and section: result)

- WARDROBE_selfsight.md, item 1: canon/WARDROBE_V2.md §3.6: applied (new bullet straight after the `drawState` bullet).
- WARDROBE_selfsight.md, item 2: canon/WARDROBE_V2.md §3.7 asleep bullet, last paragraph ("The sheet is drawing, not wardrobe: …"): applied (appended to that line).
- WARDROBE_selfsight.md, item 3: canon/WARDROBE_V2.md §6.3, after the `floor.soles` bullet: applied (the request's wrapped lines joined to the file's one-line-per-bullet style; words unchanged).
- WARDROBE_selfsight.md, item 4: canon/WARDROBE_V2.md §6.4 "Honesty" bullet: applied (appended).
- WARDROBE_selfsight.md, item 5: canon/WARDROBE_V2.md §8 "For the owner": not applied: the item applies only if §8 mentions the mirror, and it doesn't.
- CANON_selfsight.md, item 1: canon/CANON_PLAN.md §8.4 (new) item 1: reanchored: the request names no section, and CANON_PLAN has no A11/A13/A25 rows (BODY_LIFE_SPEC §6's art rows aren't in it yet), so all items went into a new §8.4 "To self-sight" under §8 Hand-offs, after §8.3's file layout. Its lead-in carries the request's limits (no image call, no new art, no excluded file, no R2 gate change; A11 measures only from art that passed its read) and says that A11/A13/A25 are BODY_LIFE_SPEC's numbers while A1/A2 are this plan's.
- CANON_selfsight.md, item 1b: canon/CANON_PLAN.md §8.4 item 1b: reanchored (as item 1).
- CANON_selfsight.md, item 2: canon/CANON_PLAN.md §8.4 item 2: reanchored (as item 1).
- CANON_selfsight.md, item 3: canon/CANON_PLAN.md §8.4 item 3: reanchored (as item 1).
- CANON_selfsight.md, item 4: canon/CANON_PLAN.md §8.4 item 4: reanchored (as item 1); words unchanged, including the lead's batch.
- CANON_selfsight.md, item 5: canon/CANON_PLAN.md §8.4 item 5: reanchored (as item 1); ", now WV2 §6.3" added after "WV2 request item 3" so the pointer resolves.
- CANON_selfsight.md, tests: canon/CANON_PLAN.md §8.4 "Acceptance": added (the request's four tests, so the new deliverables carry their checks as the plan's other deliverables do).
- ART_R4_R5_R6_R7_selfsight.md, item 1: rig2/ARTICULATION_SPEC.md §0 "Honest drawing labels": applied (replacement).
- ART_R4_R5_R6_R7_selfsight.md, item 2: rig2/ARTICULATION_SPEC.md §3.4 test list, group F item 5 "Honesty": applied (replacement; §4.10 has no Honesty item, so §3.4's is the one).
- ART_R4_R5_R6_R7_selfsight.md, item 3: rig2/ARTICULATION_SPEC.md §5.2, after the `features()` bullet: applied.
- ART_R4_R5_R6_R7_selfsight.md, item 4: rig2/ARTICULATION_SPEC.md §5.12, after the "One attention target, shared with what he sees" paragraph: reanchored per DECISIONS FS: added as its own paragraph headed "Attention on himself" and marked "lands with R6" (R4 builds `gaze.js` without these kinds, so R4's scope doesn't change while the core build runs R0b–R4; R6 adds them, MINOR rule included); the §7.2 R6 row names it too; "BL" written as BODY_LIFE_SPEC (ART doesn't define BL).
- ART_R4_R5_R6_R7_selfsight.md, item 5: rig2/ARTICULATION_SPEC.md §7.2, R5, R6 and R7 rows: applied (appended to each row's "What" cell, with `; `); R6's cell also gets "the attention targets on himself of §5.12, with their MINOR rule, added to `gaze.js` (DECISIONS FS: with R6, not R4)"; in R5's cell "WV2" and "MK" are written as WARDROBE_V2 and MAKER_SPEC, and "R2 clamps" as "the adult-read (R2 read) clamps", because in ART "R2" is the skeleton package.
- ART_R4_R5_R6_R7_selfsight.md, item 6: rig2/ARTICULATION_SPEC.md §7.3, "At R6" bullet, after the `snapshot(maxW)` sentence: applied.
- ART_R4_R5_R6_R7_selfsight.md, item 7: rig2/ARTICULATION_SPEC.md §12.12, the bullet "The body calls `gazeNow()` and `cameraSwitch()` belong to R6": applied (appended; `gazeNow()` is R6's, so R4 is unchanged).
- LIVESIGHT_selfsight.md, item 1: rig2/LIVE_SIGHT_SPEC.md §20.2.2 item 1 "He decides": applied (appended to the item's line).
- LIVESIGHT_selfsight.md, item 2: rig2/LIVE_SIGHT_SPEC.md §20.2.2 item 3 "Focus": applied, placed right after the centre-of-gaze sentence; "ART §5.12" written as "ARTICULATION_SPEC §5.12", the file's own usage.
- LIVESIGHT_selfsight.md, item 3: rig2/LIVE_SIGHT_SPEC.md §20.5.9 list: applied as a new bullet after "When you look closer, …", with the request's note kept beside it (the only self-sight sentence; nothing on how his screen frames are prepared).
- LIVESIGHT_selfsight.md, rows L1, L3, L6 (named in the request's title and this run's brief; no item gives row text): rig2/LIVE_SIGHT_SPEC.md §20.7: reanchored: appended to each row's "Changes" cell, worded from items 1 and 2 and ART item 7 (L1: no focus while the target is on himself; L3: `words.js` imports `route.js`, no read and no meter booking for self-looks; L6: a self-look sets the attention target on himself and goes to the body, and `gazeNow()` reports its `kind`).
- HS2_E2_selfsight.md, item 1: hands_build/requests/H_selfsight_slice1.md item 1 (new file): applied verbatim (slice 1, after H29, per FS).
- HS2_E2_selfsight.md, item 2: hands_build/requests/H_selfsight_slice1.md item 2: applied verbatim.
- HS2_E2_selfsight.md, item 3: hands_build/PLAN_slice2.md E2, new bullet "His body in his screen's frames" ("Mask before a frame leaves the phone", sub-bullets verbatim): reanchored (the plan has no anchor text; E2 is the path the item names), with pointers added in N1 (the app's capture), N2 (pictures of him, the request layer) and E1 (the order: hold, capture, mask and fill, E1, shot id); "WV2 `zoneMaskOf`" written as "WARDROBE_V2's `zoneMaskOf`"; SS defined in the block's lead-in.
- HS2_E2_selfsight.md, item 4: hands_build/PLAN_slice2.md E2, same block, "Merge" (verbatim): reanchored (as item 3).
- HS2_E2_selfsight.md, item 5: hands_build/requests/H_selfsight_slice1.md item 5: applied verbatim.
- HS2_E2_selfsight.md, item 6: hands_build/requests/H_selfsight_slice1.md item 6: applied verbatim.
- HS2_E2_selfsight.md, tests: split by slice: the slice 2 tests into PLAN_slice2 E2's "Tests" (with "MK §1 item 1" written as "MAKER_SPEC §1 item 1"); the slice 1 tests (H10's `snapshot.browser.mjs`, the add-on API scan, the card maker hidden under MINOR) into H_selfsight_slice1.md, with a pointer to the two slice 2 tests that exercise items 1 and 2.
- Brief item 6: rig2/amend/DELTAS_SELFSIGHT.md: written (new). 35 entries over the rig2 core build, R5/R6/R7, R16b, live sight L0–L4 and L6 (plus L7), MIND1, hands slice 1 follow-ups after H29, hands slice 2, the canon pass, WD0/WD1, and other packages; each tagged [now], [build-to] or [later] and naming its request file and items.

## Notes for the lead

- The R4 test in the ART request ("R4/R6: a `navel_C` target …") now runs at R6 only (FS).
- WARDROBE item 5 stays open: if WARDROBE_V2 §8 ever gains a mirror line, add "He sees all of himself, in his mirror and anywhere else (SELF_SIGHT)." there.
- CANON_PLAN's §3.2 still has no rows for BODY_LIFE_SPEC §6's art (A1–A6, A13, A15–A18, A25; BUILD_ORDER lead item L1); §8.4 refers to A11, A13 and A25 by those numbers until the rows are added.
- `self.sight` in H2's `KINDS` (BL_selfsight item 7) has no hands request file of its own; DELTAS_SELFSIGHT SS-19 points it at H2's body-life rows.

## Fix round 1 (after the independent check, 10 Dec)

Copies: the five spec targets already had `.pre_selfsight2.md` copies, so none was re-made. The two files this apply
created had none, so each was copied before its first edit: `rig2/amend/DELTAS_SELFSIGHT.pre_selfsight2.md` and
`hands_build/requests/H_selfsight_slice1.pre_selfsight2.md` (both hold the round-0 text; the one in
`hands_build/requests/` is a backup, not a request, and can go once the lead accepts this round). Every change below is
an exact, single-occurrence replacement; all other text is byte-identical. Still not touched: `rig2/life/*.md` specs,
`AGING_SPEC.md`, `rig2/amend/DELTAS.md`, `rig2/amend/FOR_THE_OWNER.md`, `canon/CANON_PLAN.md` (no item for it), any
slice 1 code or slice 1 plan.

- MUST, rig2/LIVE_SIGHT_SPEC.md §20.7, L6 row, "Changes" cell: fixed. After "goes to the body," it now says "except
  under MINOR, when a self-look aimed at an explicit-zone landmark (genitals, butt) or a nipple sets no target, moves no
  drawn gaze and is logged `stoppedBy: 'minor'` with no region named (SELF_SIGHT §5.1, §7; ARTICULATION_SPEC §5.12)".
  So the sentence still reads cleanly, the words after it (", not to `/api/livesight/read`") now read "; no self-look
  goes to `/api/livesight/read`". That makes it plain that no self-look, under MINOR or not, makes a camera read.
- MUST, rig2/amend/DELTAS_SELFSIGHT.md SS-12: fixed with the same words and the same join. Its "Request, items" cell
  now names ART items 4 (the MINOR rule) and 7, not only item 7.
- SHOULD (a), the LIVESIGHT tests: added to rig2/LIVE_SIGHT_SPEC.md §20.8.1. In item 3 "Focus (L1)", "`<look>closer</look>`
  always reads" now adds "(a `<look>closer at …</look>` whose words name himself is a self-look, not a read: item 13)",
  and the L1 test is a new bullet: a `body` target, a 60 s scripted scene with a dwelling object in view, no focus
  trigger. A new item 13 "Self-looks" holds the L3 test (200 phrasings, spies on the route and the meter, no
  `POST /api/livesight/read` and no meter booking for self-phrasings, every other `closer` still reads), the check that
  `words.js` imports `isSelfLook` from `route.js` (no copied list), and the L7 `rtSenses` golden with its ban scoped to
  that line.
- SHOULD (b), the WARDROBE tests: added to canon/WARDROBE_V2.md §6.4, the "Parity" bullet. `zoneMaskOf`, `topOf`,
  `bulgeOf` and each window's `region` exist, are pure and agree in JS and Python on the 2,000-state corpus;
  `zoneMaskOf`'s pixels equal the registered mask's (md5); the combination test's explicit-zone check (§4.2) imports
  `zoneMaskOf` (no copied mask) once WD0 exports it.
- SHOULD (c), the ART tests: added to rig2/ARTICULATION_SPEC.md §7.2 as a new paragraph, "Tests for the self-sight
  additions", after the "Note on R6 (wardrobe v2 …)" paragraph. It lists R5 (the 500-state frame-record test, `zoneMask`
  coverage, the hold race of SELF_SIGHT §10.3 test 10, and test 1 run here); R6 (`BODY_CALLS` contains `selfView` and
  `frameRec`, and `missingCalls(rig2Body)` is empty; `snapshotRec`'s mask equality and the art-version check;
  `snapshotRec`'s own browser test; `snapshot.browser.mjs` unchanged); the `navel_C` and MINOR gaze test, at R6 only
  (DECISIONS FS); and R7's two bench rows. In §7.3, the H10 test line gains one sentence saying self-sight doesn't change
  `snapshot.browser.mjs` and `snapshotRec(maxW)` has its own browser test. These tests no longer live only in
  DELTAS_SELFSIGHT SS-3, SS-4, SS-10, SS-11, SS-13, SS-28 and SS-29.
- SHOULD, rig2/ARTICULATION_SPEC.md §7.2, R6 and R5 rows: fixed. In R6's files cell, `js/rig2/gaze.js` (R4's file: the
  self-target kinds of §5.12) is added after `tests/run.sh`. R6's "Needs" cell gains "R16b's module
  (`js/bodylife/selfsight/`) behind `selfView`, `frameRec` and `snapshotRec` (SELF_SIGHT §10.1: two R16b builder-days come
  before R6)". R5's "Needs" cell gains "WD0's `zoneMaskOf` (WARDROBE_V2 §6.3), which `zoneMask` draws from".
- SHOULD, rig2/ARTICULATION_SPEC.md §12.12: fixed. The `gazeNow()` sentence now ends "(SELF_SIGHT §5.4) (at R6, with
  §5.12 "Attention on himself"; R4 unchanged, DECISIONS FS)".
- SHOULD, terms ART doesn't define: fixed. In §7.2, R5's "parts with the A13 bulge part" now reads "parts with the
  BODY_LIFE_SPEC §6 A13 bulge part", and R7's "(×1.5–2.5 rule)" now reads "(BODY_LIFE_SPEC §7's ×1.5–2.5 phone rule)".
  DELTAS_SELFSIGHT SS-5 has the same R7 change. (SS-3 doesn't name A13.)
- SHOULD, rig2/LIVE_SIGHT_SPEC.md §20.5.9: fixed. The bullet now holds only the quoted sentence. The note now sits below
  the list as its own paragraph: "**Note to MIND1 (not sent to him, and not part of any line above):** the self-sight
  sentence is the only sentence about his sight of himself (SELF_SIGHT); nothing he's told says how frames of his
  screen are prepared (SELF_SIGHT §6.2)."
- SHOULD, hands_build/PLAN_slice2.md, the 1.5 days: added.
  - E2 heading: "(3 days, plus qualification; about 1.5 more for his body in his screen's frames, below)".
  - The E2 block's sentence adds "counted in E2's heading and in §5".
  - §5 "Rough time" has a new row: "E2 his body in his screen's frames (with N2's matching and the app's capture and
    fill; SELF_SIGHT §10.1) | 1.5".
  - The total is now "about 37.5 to 39.5 (34.5 if …)".
  - The end-to-end paragraph adds that the 1.5 days are split between the two lanes, so they add at most 1.5 days to
    the 18 to 22.
  - §0's "Time" row repeated §5's totals and would have been out of step, so it now reads "About 34.5 to 39.5 builder
    days, 1.5 of them for his body in his screen's frames (E2); about 18 to 22 days end to end with two lanes, at most
    1.5 more with that work (section 5)".
- SHOULD, DELTAS_SELFSIGHT SS-27: fixed. It now reads "with A2's stamping and BODY_LIFE_SPEC §6 A4's touch polygons"
  (A2 is CANON_PLAN's, as in section 8's heading).
- SHOULD, DELTAS_SELFSIGHT SS-9: fixed. Its "Request, items" cell now cites ART_R4_R5_R6_R7_selfsight item 5;
  BL_selfsight items 9, 10, 11; MAKER_selfsight items 4, 7, 9; HS2_E2_selfsight items 3, 4; MIND1_selfsight items 1–3;
  LIVESIGHT_selfsight item 1; and SS §10.1.
- SHOULD, "the owner: he": fixed in both places. hands_build/requests/H_selfsight_slice1.md ("From: the lead, for
  DECISIONS FH …") and DELTAS_SELFSIGHT's first line now say "(the owner's request that he see his own nude body)".
- Follow-on, DELTAS_SELFSIGHT "Where the spec text now lives": updated so it still matches where the text is. The
  ART entry is now "§7.2 (R5, R6, R7, and their tests)". The LIVE_SIGHT_SPEC entry adds "§20.8.1 (items 3 and 13)".
  The PLAN_slice2 entry adds "§0" and "§5".
