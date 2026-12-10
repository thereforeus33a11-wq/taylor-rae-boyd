# Request to the body-life lane (BODY_LIFE_SPEC.md): he sees his own body

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
Apply after the rulings run (wa7iasigx) has finished its edits to BL, so there is one writer. Anchor texts are quoted as
they stood on 10 Dec; if that run reworded one, apply the change to the sentence that now says the same thing.

## Changes

1. **§0 "Sensing", after the touch bullet, add a bullet:**
   > - Sight of himself: looking down at himself, in his mirror, on any screen and in any picture of him, all of him,
   >   nude included, in plain words built on the phone from his exact body state (SELF_SIGHT.md).

2. **§1.5, the bullet "Nothing nude is ever sent to Venice.", replace its last two sentences**
   "His mirror is words (ART's `mirror()`), never a picture. A frame of his body on his own screen reaches his eyes
   there (slice 2) only under MAKER_SPEC's rule: when opaque layers cover his explicit zone (WV2 EZ 3), otherwise the
   body region is masked."
   **with:**
   > His sight of himself (the mirror included) is words built on the phone (SELF_SIGHT §2), never a picture. A frame of
   > his own screen that shows him reaches his eyes there (slice 2) with only the uncovered explicit-zone pixels (WV2's
   > zone set; sheer counts as uncovered) filled before it leaves the phone, and his self-view words for that picture
   > merged into the same turn (SELF_SIGHT §6).

3. **§3.2 table, add a row after "Sight":**
   > | **Sight of himself** | his body record, the drawn state and frame records (SELF_SIGHT §2) | per look, on the phone | the same from the record (he can look at himself while the app is closed) | as open | per look |

4. **§3.8 "Sight", replace** "His drawn gaze already follows the one attention target (ART §12.12). The mirror (§4.8)
   gives him an honest view of himself in words through ART's `mirror()` body call; no picture of him is made for it."
   **with:**
   > His drawn gaze already follows the one attention target (ART §12.12). When the target is on himself (down at
   > himself, the mirror, a picture or screen of him), `selfView` (SELF_SIGHT) gives him what he sees, all of him, in
   > words; no picture of him is made for it.

5. **§3.11, the `sense` list:** add `selfsight` after `sight`.

6. **§3.16.3 "The turn block", after the felt-fact line of the code block, add:**
   > `[<self-sight line>]`  ← 0–3 lines (SELF_SIGHT §8.2), after the felt facts, live input only

   and after the Rules list add: "Self-sight lines follow SELF_SIGHT §3.1 and §8.2; they carry no feelings and no stir."

7. **§3.16.4 bus table, add a row:**
   > | `self.sight` | 0.4 his own look; 0.2 a glance | dedupe per vantage and region 4 s; his own look's result raises its turn as a closer look's does |

8. **§4.8, the mirror bullet, replace** "Through ART's `mirror()` body call (words, never a picture) he can describe
   what the mirror shows." **with:**
   > What he sees in it is `selfView('mirror')` (SELF_SIGHT §4.2): head to toe as far as the frame shows by plane-mirror
   > geometry, flipped, nude included; words, never a picture.

   **And in the `room.json` example,** the mirror gains `"yMm": 200` (its bottom edge's height, E; the canon A25 cut
   measures it).

9. **§5.6 table, row "Pinch; tug a strap or hem", append** to its right cell: "; a look down gives him a glance of it
   (SELF_SIGHT §5.2)".

10. **§8.1, add a package row after R16:**
    > | **R16b** | Self-sight: `selfView`, scenes, look-down and mirror geometry, frame records and cards, `selfDiff`, last-seen store, the slice 2 mask's pure half, word tables | `js/bodylife/selfsight/*`, `tools/bodylife/make_selfwords.mjs` | R9, R13, WD0's pure `shownState`/`drawState`; canon A4 for real regions | now (pure, own tree, after R9/R13); wired with R5, R6, R21, M4/M5, HS2 E2 | SELF_SIGHT §10.3 tests 1–14 |

    **R21's test cell, append:** "; the mirror vantage passes SELF_SIGHT §10.3 test 5 with `room.json`'s `yMm`".
    **R25's test cell, append:** "; SELF_SIGHT §10.3 differential test 1 on the real cut, and the owner's self-sight
    look-over row".

11. **§8.2 R6, the BODY_CALLS line, append** `selfView(vantage, opts)`, `frameRec(surface)`.
    **R5, append:** "a frame record per surface that draws him and the explicit-zone mask draw (SELF_SIGHT §4.3, §6.1)".

12. **§8.3 "Live sight", replace** "His mirror view uses `body.mirror()`." **with:** "His sight of himself uses
    `body.selfView()` (SELF_SIGHT); a `<look>` that names himself routes there, every other `<look>` to live sight
    (SELF_SIGHT §5.1)."
    **"Hands build", replace** "Slice 2's private display and his eyes on his screen are untouched: the drawn phone prop
    shows a glow, not his screen." **with:** "Slice 2's private display is untouched (the drawn phone prop shows a glow,
    not his screen); his eyes on it mask and merge frames that show him (SELF_SIGHT §6)."

13. **§8.4 requests table, add rows:**
    > | All lanes (self-sight) | `rig2/life/requests/*_selfsight.md` (SELF_SIGHT §9) |

14. **§13 item 12, append:** "Superseded by DECISIONS FH: SELF_SIGHT §6 masks only the uncovered explicit-zone pixels and
    merges the full self-view words."

15. **BUILD_ORDER** (the lead's doc): tier 0 gains R16b (about d4–10, 2–3 builder-days before R6); tier 3 R6 row notes
    `selfView`/`frameRec`; tier 5 row 58 reads "his eyes on his own screen, with SELF_SIGHT §6's mask and merge".

## Tests that show it's done

- A text check: BL no longer contains "only under MAKER_SPEC's rule" nor "the body region is masked", and contains
  "SELF_SIGHT" in §1.5, §3.8, §4.8 and §8.3.
- R16b's tests (SELF_SIGHT §10.3) are listed in §8.1 and run by the `tests/unit/bodylife/` glob.
- R21: a room whose mirror lacks `yMm` fails validation; with it, test 5 passes.
- The bus: `self.sight` is in `senses.js` KINDS with its salience (H2's test lists it).
