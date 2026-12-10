# Applied: self-sight requests, group A (rig2/life only)

10 Dec 2026. One writer for these files in this run. Design: `rig2/life/SELF_SIGHT.md` (SS). Rulings: DECISIONS FS.
Copies made before the first edit of each file: `BODY_LIFE_SPEC.pre_selfsight2.md`, `BUILD_ORDER.pre_selfsight2.md`,
`MAKER_SPEC.pre_selfsight2.md`, `FOR_THE_OWNER.pre_selfsight2.md`, `requests/MIND1_selfsight.pre_selfsight2.md`.
Everything outside the edits below is byte-identical to those copies (checked with diff).

Outcome words: **applied**; **reanchored** (the anchor used is named); **not applied** (the reason is given).

| Request | Item | Target, section | Outcome |
|---|---|---|---|
| BL_selfsight | 1 | BL §0 "Sensing" | applied: new sub-bullet after the "Touch anywhere on him" bullet, written on one line like its neighbours |
| BL_selfsight | 1b | BL §1.3 step 3 | **not applied: the item's own condition isn't met.** BL never takes looks from his narration. Step 3's "looks" are `<look>` tags in his mind's queue, §4.2.2 compiles `<move>` only, and BL has no narration parsing at all ("narrat" appears nowhere in BL). The live `mind.js` also handles `look` only as a tag. Appending the sentence would describe a narration path that nothing builds. If the lead wants narrated looks taken, the sentence goes in as written. |
| BL_selfsight | 2 | BL §1.5, "Nothing nude is ever sent to Venice." bullet | applied: last two sentences replaced; the anchor matched exactly |
| BL_selfsight | 2b | BL §1.5 MINOR, "his own hands don't touch…" sub-bullet | applied: text appended. To keep the list's punctuation, "stays his;" now ends with a full stop and the sub-bullet's closing ";" follows the appended "(SELF_SIGHT §8.1)" |
| BL_selfsight | 3 | BL §3.2 table | applied: "Sight of himself" row after "Sight" |
| BL_selfsight | 4 | BL §3.8 "Sight" | applied: both sentences replaced; the anchor matched exactly |
| BL_selfsight | 5 | BL §3.11 `sense` list | applied: `selfsight` after `sight` |
| BL_selfsight | 6 | BL §3.16.3 code block, and after the Rules list | applied. The line is inside a fenced code block, so it is written without the request's backticks: `[<self-sight line>]    ← 0–3 lines a turn …`, with its arrow lined up with the felt-fact line's. The Rules sentence is its own paragraph after the list, before "**Examples:**" |
| BL_selfsight | 7 | BL §3.16.4 bus table | applied: `self.sight` row at the end of the table |
| BL_selfsight | 8 | BL §4.8 mirror bullet, and the `room.json` example | applied: sentence replaced. `"yMm": 200` added to the mirror entry after `"h": 1700`. The gloss "(its bottom edge's height, E; the canon A25 cut measures it)" isn't in the JSON, because JSON has no comments; SS §2.2 and §4.2 define the field |
| BL_selfsight | 9 | BL §5.6 table, "Pinch; tug a strap or hem" row | applied: appended to its right cell |
| BL_selfsight | 10 (R16b row) | BL §8.1 table | applied: R16b row after R16 |
| BL_selfsight | 10 (R5's test cell) | BL §8.2, R5 bullet | **reanchored.** BL has no R5 test cell: §8.1 lists R9–R25 only, and no earlier BL copy ever had an R5 row. Anchor used: BL §8.2's "**R5 (renderer):**" bullet, where the text is appended after item 11's R5 addition. R5's actual test row is in ART §7.2, which the ART request covers (outside this run) |
| BL_selfsight | 10 (R21's test cell) | BL §8.1, R21 row | applied. The request's done-test also mentions "a room whose mirror lacks `yMm` fails validation", but that wording isn't in the item's text, so it wasn't added |
| BL_selfsight | 10 (R25's test cell) | BL §8.1, R25 row | applied |
| BL_selfsight | 11 | BL §8.2, R6 BODY_CALLS line and R5 bullet | applied: `selfView(vantage, opts)`, `frameRec(surface)`, `snapshotRec(maxW)` (`snapshot(maxW)` unchanged) at the end of the BODY_CALLS line; the R5 text appended after "md5 locks", joined with "; " |
| BL_selfsight | 12 | BL §8.3 "Live sight" and "Hands build" | applied: both sentences replaced; both anchors matched exactly |
| BL_selfsight | 13 | BL §8.4 requests table | applied: "All lanes (self-sight)" row at the end of the table |
| BL_selfsight | 14 | BL §13 item 12 | applied: appended |
| BL_selfsight | 15 (tier 0) | BUILD_ORDER §2 tier 0 | applied as row **10b**, after row 10 (R12 pure parts). It isn't renumbered, because rows 19–20 and 58 are cited by number elsewhere (BL §8.4, BUILD_ORDER L4, this request). Its cells come from BL's R16b row and SS §10.1: d4–10; builder-days "about 5.5–6.5 in all (SELF_SIGHT §10.1), 2–3 of them before R6"; notes on `route.js` first, the wiring and the split gate. The §4 totals are unchanged because the item doesn't ask for that |
| BL_selfsight | 15 (tier 3) | BUILD_ORDER row 30 (R6) | applied: `selfView`, `frameRec` added to its BODY_CALLS list (the item names only these two; BL §8.2 also carries `snapshotRec`) |
| BL_selfsight | 15 (tier 5) | BUILD_ORDER row 58 | applied: the item cell now reads "His eyes on his own screen, with SELF_SIGHT §6's mask and merge"; its Needs cell is unchanged |
| MAKER_selfsight | 1 | MK §1 item 1 | applied: the sentence's full stop moved after the addition ("…name and date only and gives no self-view words (SELF_SIGHT §7).") |
| MAKER_selfsight | 2 | MK §1 item 6 | applied: the sentence replaced; only the replaced lines are rewrapped |
| MAKER_selfsight | 3 | MK §2.4 row O5 | applied |
| MAKER_selfsight | 4 | MK §3.7 "Try on" bullet | applied: appended as a new sentence |
| MAKER_selfsight | 5 | MK §3.7 "His eyes on it (slice 2)" bullet | applied: the whole bullet replaced; the FL anchor matched exactly (it was lines 397–399) |
| MAKER_selfsight | 6 | MK §3.16 step 3 | applied as written. **Conflict for the lead:** step 3 starts "Try on over his bandeau", and the bandeau covers his chest and nipple bars (WV2: "the bandeau and the tee off before the nipple bars change"). So "sees the mesh over his bare chest with his nipple bars through it" disagrees with the step's own setup. The step wasn't changed further. One possible fix is "Try on with his bandeau off", or else the inserted words could change |
| MAKER_selfsight | 7 | MK §4.3 lookbook bullet | applied |
| MAKER_selfsight | 8 | MK §4.1, after the "Doodles" bullet | applied |
| MAKER_selfsight | 9 | MK §6.2 M4 and M5 | applied: each appended after its last clause, joined with "; ", and each bullet's full stop moved to the end |
| MAKER_selfsight | 10 | MK §7 "HS2 E1 / E2" row | applied: right cell replaced. It ends with a full stop as quoted, although the table's other cells have none |
| MAKER_selfsight | 11 | MK §8 item 5 | applied: the FL anchor matched exactly (it was lines 762–765) |
| OWNER_selfsight | 1 | FOR_THE_OWNER (e), row Q15 | applied: the anchor matched exactly (it was line 127) |
| OWNER_selfsight | 2 | FOR_THE_OWNER (b), after "It reacts where you can see it." | applied: one paragraph, on one line like the file's other paragraphs |
| OWNER_selfsight | 3 | FOR_THE_OWNER (a), "His tools and stuff", the lookbook line | applied: the line's full stop moved after the parenthesis |
| MIND1_selfsight | check | the request file itself (no code) | **corrected in 3 places** (copy `MIND1_selfsight.pre_selfsight2.md`). (1) Item 2 said `route.js` "ships before R16b"; it now says it ships first, on its own, in R16b's first day, matching BL's R16b row and SS §10.1, which put `route.js` inside R16b. (2) Item 3 now says the voice check stays as the guard against reading a bracket back (DECISIONS FS ruling 2, SS §11.2); it had named only the wall rule as staying. (3) Item 8 gains a MINOR guard: under MINOR the `body:` hand gives no size of his genitals, butt or nipples and no SS §3.7 row from any look. As written, it could answer a size from an adult look made before MINOR began, against SS §3.7 and §7. A matching test was added. Items 1, 4, 5, 6 and 7 agree with SS §7 and §8.1–§8.3 and with BL §1.5 and §3.16.3 as applied. Nothing in MIND1 concerns narrated looks, which fits item 1b not being applied |

**Left as they are (not in any request; for the lead):**
- MK §2.4 O5's "Uses" cell still names `body.snapshot()` (H10), while §4.3 now uses `snapshotRec()`.
- BUILD_ORDER §4 totals don't include R16b's 5.5–6.5 builder-days.
- BUILD_ORDER row 58's Needs cell still says "HS2 request from MK §7"; MK §7's HS2 row now points to `HS2_E2_selfsight.md`, so it still resolves.

**Text checks from the requests:** BL contains neither "only under MAKER_SPEC's rule" nor "the body region is masked",
and cites SELF_SIGHT in §1.5, §3.8, §4.8 and §8.3. MK contains none of the five retired phrases; it cites SELF_SIGHT in §1 item 6,
§3.7, §4.3 and §8 item 5, and names `snapshotRec` in §4.3. FOR_THE_OWNER contains none of "when covered", "always
masked" or "his privates", and its Q15 row reads "answered by you (10 Dec)" and names the description card.

## Fix round 1 (after the independent check)

10 Dec 2026. Same five files, same one writer. Every target file already had its `.pre_selfsight2.md` copy, so no copy
was made or replaced. A word-level diff against the files as they stood before this round shows only the edits below.
Items 2, 3 and 8 settle the three points listed above under "Left as they are".

| # | Item (check) | Target, section | What was done |
|---|---|---|---|
| 1 | MUST: worked example (E) step 3 contradicted itself | MK §3.16 step 3 | **Option (a):** "Try on over his bandeau:" now reads "Bandeau off, he tries it on:". The inserted words ("sees the mesh over his bare chest with his nipple bars through it …") stay as the request wrote them, and now match SS §4.5's example ("black mesh over your bare chest, your nipples and bars through it"). MK §3.7's "in whatever else he has on" holds, since the bandeau is off before the try-on. Option (b) was not taken: it needed new words that SS doesn't have, and its suggested "his navel ring through it" would be wrong, because step 2 puts the hem 40 mm above his navel, so the ring shows below the hem, not through the mesh. Step 5 (`dress: off tee, on mesh top`) is a later act and is unchanged |
| 2 | SHOULD: O5's Uses cell | MK §2.4 row O5 | applied: "rack page; `body.snapshotRec()` (ART §7.3; H10's `snapshot()` unchanged)" |
| 3 | SHOULD: totals leave out R16b | BUILD_ORDER §4 | A separate row after "Body life R9–R25", so that row keeps its figure: "Self-sight R16b (not in the row above) \| about 5.5–6.5 (SELF_SIGHT §10.1); its wiring adds about 1 to R5, 0.5 each to R6, R21 and M4/M5, 1.5 to slice 2 and 0.5 for the owner's card maker page (a slice 1 follow-up), on top of those rows". The critical-path sentence is unchanged, because R16b is off the ★ path (SS §10.1) |
| 4 | SHOULD: `yMm` never defined | BL §4.8 mirror bullet; BL §8.1 R21 | applied: "`yMm` in `room.json` is its bottom edge's height (E; the canon A25 cut measures it)." at the end of the mirror bullet; R21's test cell gains "a room whose mirror lacks `yMm` fails validation;" before "the mirror vantage passes…" |
| 5 | SHOULD: R5 bullet's test text had no verb | BL §8.2 R5 | applied as given: "…(SELF_SIGHT §4.3, §6.1); its tests add SELF_SIGHT §10.3 test 1 (the self-sight differential) and the frame record, hold and `zoneMask` parts of test 10 (ART §7.2's R5 row carries them too)." (the ART request's R5 tests name test 1 and test 10) |
| 6 | SHOULD: module map had no self-sight row | BL §1.7 | applied: the row as given, after R16's `proprio.js` row and before R17's `plans.js`. The data-files row gains `selfseen.json`, written bare like that row's other names (all of them are in `data/body/`), and "what he last saw of himself (SELF_SIGHT §3.10)" in its Job cell. Its Pkg cell (R12–R22) already spans R16b |
| 7 | SHOULD: §1.5 "Nothing nude" left out the fail-closed rule | BL §1.5; FOR_THE_OWNER (b) | applied: the sentence as given, appended to the bullet. The fixed line keeps its meaning: it only gains SS §6.1's fail-closed rule. FOR_THE_OWNER (b) "He sees himself" gains "(a picture of him the app can't map exactly is covered whole)" after "before a picture leaves the phone". "of him" was added to the suggested words so the clause can't be read as covering every picture (garment-only frames pass as they are) |
| 8 | SHOULD: row 58's Needs cell | BUILD_ORDER row 58 | applied: Needs reads "E2; `rig2/life/requests/HS2_E2_selfsight.md` (MK §7)"; the item cell keeps "(slice 2 E2)": "His eyes on his own screen (slice 2 E2), with SELF_SIGHT §6's mask and merge" |
| 9 | SHOULD: no request carries `self.sight` to H2 | BL §8.4, "Filed 10 Dec" paragraph | applied: a sentence at the end of the paragraph says the `self.sight` kind (§3.16.4: 0.4 his own look, 0.2 a glance; dedupe per vantage and region 4 s) goes to H2's owner as a follow-up to `H2_bodylife_sense_kinds.md`, which predates self-sight, or as a post-H29 follow-up if H2 has merged, and that it is a lead item until a filed request carries it. **For the lead:** no filed request carries it yet. H2's requests live in `S/hands_build/requests/`, outside this run's tree, so none was written here |
| 10 | SHOULD, nit 1: two forms of `stoppedBy` in one sub-bullet | BL §1.5 MINOR | The inserted gaze clause now reads `stoppedBy: minor`, the form BL uses in the same sub-bullet's first clause (fixed-line text, left as it is), in §4.2.4's outcome list, in §8.1's R24 cell and in §13. SS and MIND1 write the same value as `'minor'`. The BL request's done-test quotes `'minor'`; it is met in substance, since §1.5 names the gaze rule under MINOR and its log |
| 11 | SHOULD, nit 2: a full stop in one table cell | MK §7 "HS2 E1 / E2" row | applied: the right cell's final full stop removed, like the table's other cells |
| 12 | SHOULD, nit 3: a short rewrapped line | `requests/MIND1_selfsight.md` item 2 | applied: item 2 reflowed from "first day, BL §8.1; SS §5.1; its" to the end of the item, with no word changed. A quoted phrase and "SS §5.1" each stay on one line, and no line is longer than the file's longest line was before |

**MIND1 check, again.** MIND1_selfsight.md was re-read against SS §5.1, §7 and §8.1–§8.3, and against BL as it reads
after this round (§1.5's gaze rule and minor stamp, §3.16.3's placement and cap, R16b's `route.js` first day). It
agrees with both. Its `stoppedBy: 'minor'` is the same value as BL's bare `minor` (item 10). Nothing else changed in
it. Its copy `MIND1_selfsight.pre_selfsight2.md` already existed and was not re-made.
