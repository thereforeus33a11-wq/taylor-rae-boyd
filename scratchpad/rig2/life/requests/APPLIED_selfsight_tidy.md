# Self-sight tidy: what was applied (DECISIONS FS follow-up)

10 Dec 2026. One writer. Source: `rig2/life/requests/SELFSIGHT_LEFTOVERS.md` and the lead's rulings for this tidy
(every leftover item applied as the checker wrote it; first option where an item offers options; optional items
applied; `stoppedBy: 'minor'` quoted everywhere; BL item 1b stays unapplied; the `self.sight` H2 request filed).
Spec and request text only. No code, no builds, no network.

## Copies made before the first edit

`rig2/life/BODY_LIFE_SPEC.pre_sstidy.md`, `rig2/life/BUILD_ORDER.pre_sstidy.md`, `rig2/life/MAKER_SPEC.pre_sstidy.md`,
`rig2/amend/DELTAS_SELFSIGHT.pre_sstidy.md`, `rig2/LIVE_SIGHT_SPEC.pre_sstidy.md`. None existed before, so none was
overwritten. A diff of each file against its copy shows only the edits below.

## Leftover items

| Item | Target, section | What was done |
|---|---|---|
| [A] R5 pointer | BL §8.2, "**R5 (renderer):**" bullet | First option: "(ART §7.2's R5 row carries them too)" replaced with "(also listed in `rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md`'s R5 tests and `rig2/amend/DELTAS_SELFSIGHT.md` SS-3)" |
| [A] no line for a stopped self-look | BL §1.5 MINOR, the sub-bullet "his own hands don't touch…" | "is not carried out, his drawn eyes don't move there, and it is logged …" now reads "is not carried out, his drawn eyes don't move there, he gets no line, and it is logged `stoppedBy: 'minor'` with no region named" (quoted per the lead's ruling below) |
| [A] which L3 | BUILD_ORDER §2 tier 0, row 10b (R16b), Notes cell | "so L3 and MIND1 can import it" now reads "so live sight's L3 (`words.js`) and MIND1 can import it" (LIVE_SIGHT_SPEC §14, the L3 package row: `js/livesight/words.js`) |
| [A] MK's fail-closed clause | MAKER_SPEC §1 item 6 | After "(SELF_SIGHT §6)" appended "; a picture of him with no usable mask is filled whole, and a frame that can't be masked isn't sent (SELF_SIGHT §6.1)". Lines reflowed inside the item; no other word changed. The fixed line keeps its meaning: it gains SS §6.1's fail-closed rule, which BL §1.5 and FOR_THE_OWNER (b) already carry |
| [A] same clause, §3.7 and §8 item 5 (first option: the same clause) | MK §3.7 "His eyes on it (slice 2)" bullet; MK §8 item 5 | The same clause appended after "(SELF_SIGHT §6)" in each, so neither "only" reads without the exception |
| [A] nit: cut-outs and rig2 off | BL §1.5 "Nothing nude is ever sent to Venice." bullet | "(WV2's zone mask; sheer counts as uncovered)" now reads "(WV2's zone mask; sheer and cut-outs count as uncovered)"; the fail-closed list "… a hold that fails, or before R5's `zoneMask`)" now reads "… a hold that fails, before R5's `zoneMask`, or with rig2 off)" (SS §6.1 items 4 and 6) |
| [A] nit: `snapshotRec` | BUILD_ORDER row 30 (R6) | BODY_CALLS list now ends "`selfView`, `frameRec`, `snapshotRec`", the same three as BL §8.2 R6 and SS §10.1 |
| [A not_fixed] `self.sight` to H2 | `hands_build/requests/H2_selfsight_bus.md` (new) | Filed. See "The H2 request" below |
| [A not_fixed] quoted form | BL; the BL request's done-test | Resolved by the lead's ruling below: BL now writes `stoppedBy: 'minor'`, so the done-test's literal search finds it |
| [B] 'Entries here' column | DELTAS_SELFSIGHT, "Request files" table | As written: ART row "SS-1 to SS-6, SS-9, SS-12"; BL row gains SS-9 (between SS-8 and SS-19); HS2_E2 row "SS-9, SS-18, SS-20"; LIVESIGHT row "SS-7, SS-9, SS-10 to SS-13, SS-17"; MAKER row "SS-9, SS-35"; MIND1 row "SS-7, SS-9, SS-14 to SS-17". Each was checked against the entries' Source cells (SS-9 cites ART 5, BL 9–11, MAKER 4, 7, 9, HS2 3–4, MIND1 1–3, LIVESIGHT 1; SS-12 cites ART 4, 7; SS-17 cites LIVESIGHT 3; SS-7 cites MIND1 2). An L6 or R6 builder reading the ART row now finds SS-12's MINOR rule |
| [B] optional: no line under MINOR | LIVE_SIGHT_SPEC §20.7, L6 row, Changes cell; DELTAS_SELFSIGHT SS-12 | Applied in both: "sets no target, moves no drawn gaze and is logged …" now reads "sets no target, moves no drawn gaze, gives him no line and is logged `stoppedBy: 'minor'` with no region named". This matches SS §5.1 ("he gets no line") and §7 ("no line comes"). L6 owns routing self-looks to the body, so once R16b exists an L6 builder won't forward a MINOR-stopped look to `selfView`, which would return a held-state line that SS says must not come. This was not a safety breach (the held state carries no explicit rows); it is parity |

## The lead's rulings

**`stoppedBy: 'minor'`, quoted everywhere.** BL had the only bare forms; all four are now quoted:
- §1.5 MINOR, hands clause: "(the outcome says `stoppedBy: 'minor'` in plain words: "[Not with a kid here.]")". This
  sub-bullet states the minor hold. Only the quoting of the log value changed. The rule, its outcome and its words for
  him are as they were.
- §1.5 MINOR, gaze clause (the leftover edit above).
- §8.1 R24 test cell: "(`stoppedBy: 'minor'`)".
- §13 review item 5: "(`stoppedBy: 'minor'`)".

Already quoted, so not changed: SELF_SIGHT (§5.1, §7, §10.3 test, review M14), `requests/MIND1_selfsight.md`,
ARTICULATION_SPEC (§5.12 and the R6 gaze test), `requests/ART_R4_R5_R6_R7_selfsight.md`, LIVE_SIGHT_SPEC §20.7 and
DELTAS_SELFSIGHT. Left as they are: BL §4.2.4's outcome record, `stoppedBy: null | range | … | minor`, which lists the
field's allowed values as a type, every one of them bare; and `requests/BL_selfsight.md` item 2b, whose anchor quotes BL
as it stood on 10 Dec (an anchor, not a log value). A text search for `stoppedBy: minor` in BL now finds nothing; for
`stoppedBy: 'minor'` it finds §1.5 (two), R24 and §13.

**BL item 1b stays unapplied.** Self-looks come only from `<look>` tags, because nothing compiles narrated looks: BL
§1.3 step 3's looks are `<look>` tags in his mind's queue, §4.2.2 compiles `<move>` only, and BL has no narration
parsing. BL §1.3 was not edited. SS §5.1's conditional bullet ("If BL's compiler takes looks from his narration …") stays
conditional and has no effect while that's so.

**The H2 request.** H2 is built (`hands_build/notes/H2.md`) and not merged: `hands_build/notes/merges.log` lists H3,
H4, H1a, H1b, H5 and H6 only. So `hands_build/requests/H2_selfsight_bus.md` is an H2 fix-round item (or a post-H29 follow-up if H2 has merged), taken with
`H2_bodylife_sense_kinds.md`, in that file's form. It names:
- the kind: `self.sight`, stream `body`, salience 0.4 for his own look and 0.2 for a glance, dedupe per vantage and
  region 4 s (BL §3.16.4, SS §8.4);
- its payload: vantage, `by`, level and minor stamp, with the region id only in `entities`. There are no words (no
  line, clause or picture name, and the event-words case returns no text) and, under MINOR, no region (`entities` is the
  vantage alone). A MINOR-stopped self-look posts no event;
- who emits it: R16b's line queue (`js/bodylife/selfsight/queue.js`), by BL §8.4's request route;
- who reads it: the bus's `attend`, then the mind's turn builder, which takes the lines from R16b's queue and re-checks
  MINOR at placement (MIND1_selfsight item 1);
- one test ("self.sight row" in `tests/unit/hands/senses_events.test.mjs`).

## For the lead (not edited: outside this tidy's rulings; closed by the fix below)

- BL §8.4's "Filed 10 Dec" paragraph still ends "until a filed request carries it, it is a lead item". DELTAS_SELFSIGHT
  SS-19 still says "There is no separate request file for this row", and its "Request files" table has no row for
  `hands_build/requests/H2_selfsight_bus.md`. Each could now name the new file.

## Fixed lines

Unchanged: the minor hold; nothing nude leaves the phone; no R2 gate moves and no art is unlocked; the owner's switches,
Pause and Stop work at once. The MK and BL edits add only SS §6.1's fail-closed rule, which already holds. The MINOR edits
add only "no line" for a stopped self-look, which narrows what he gets.

## Fix (confirm findings, 10 Dec)

Copies: `S/hands_build/requests/H2_selfsight_bus.pre_sstidy.md` made before its first edit. The BL, MAKER and
DELTAS_SELFSIGHT copies already existed from this tidy, so none was overwritten. Spec and request text only.

| Finding | Target, section | What was done |
|---|---|---|
| The three lead lines point the wrong way (now applied, so "For the lead" above is closed) | DELTAS_SELFSIGHT SS-19, Change cell | "There is no separate request file for this row: BL_selfsight item 7 and its bus test carry it." now reads "Its request file is `hands_build/requests/H2_selfsight_bus.md` (filed 10 Dec: an H2 fix-round item, or a post-H29 follow-up if H2 has merged); BL_selfsight item 7 and its bus test carry it on BL's side." |
| | DELTAS_SELFSIGHT, "Request files" table | New row after CANON's: `hands_build/requests/H2_selfsight_bus.md` (new), to "H2 (`js/senses.js`): fix round with `H2_bodylife_sense_kinds.md`, or a post-H29 follow-up if H2 has merged", entries "SS-19". BL's row keeps SS-19 (item 7 and its bus test) |
| | BL §8.4, "Filed 10 Dec" paragraph | "…if H2 has merged; until a filed request carries it, it is a lead item." now ends "…if H2 has merged; it is filed as `S/hands_build/requests/H2_selfsight_bus.md` (10 Dec)." (BL's own `S/` path form) |
| No fallback if H2 merges first | H2_selfsight_bus, Status | After "(…so it can't break H2's own tests)" added "; if H2 merges before a fix round takes it, it is a post-H29 follow-up, as that request is." Lines reflowed |
| | H2_selfsight_bus, "When it can land" | Now "in H2's fix round, with `H2_bodylife_sense_kinds.md`, or as a post-H29 follow-up if H2 has merged." The R16b/R6 timing sentence is unchanged (reflowed). This matches the leftover item, `H2_bodylife_sense_kinds.md` and SS-19 |
| Done-test assumes body-life rows | H2_selfsight_bus, test list, last bullet | "(`touch.poke`, `self.result` and the body-life rows behave exactly as before)" now reads "(`touch.poke` and `self.result` behave exactly as before, and the body-life rows, if present, as `H2_bodylife_sense_kinds.md` left them)" |
| Nit: §3.7 order and double §6.1 | MAKER_SPEC §3.7 "His eyes on it (slice 2)" bullet | The fail-closed clause now sits with the fill sentence, and §6.1 is cited once: "…from a held, reported state; a picture of him with no usable mask is filled whole, and a frame that can't be masked isn't sent (SELF_SIGHT §6.1). The self-view words for the preview are merged in, and nothing about his body is withheld from him (SELF_SIGHT §6)." No rule added or dropped. §1 item 6 and §8 item 5 were not changed |

Fixed lines unchanged: the minor hold; nothing nude leaves the phone; no R2 gate moves and no art is unlocked; the
owner's switches, Pause and Stop work at once. These edits only name a filed file, add the fallback route that
the sibling request already has, scope a test line, and reorder one MK bullet.
