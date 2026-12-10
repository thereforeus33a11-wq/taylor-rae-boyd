# Detail pass, round 3 (polish): T7

## Files (all in new_body/detail/v3/)
- `T7_E1.png`, `T7_E2.png`: 1936x2903 RGB. Each is `cand_A3.png` with the v3 eye pixels of `eyes_E1.png` or `eyes_E2.png` put in. Chunks are IHDR, IDAT and IEND only, so there is no metadata.
- `detail_before_after.jpg` (2400x6175): T5 against T7_E1. It has the same rows as round 2's sheet (full figure, face, shoulder and arm, abdomen) plus a new row for the hand (image left).
- `eyes_options.jpg` (2400x3789): the same layout as round 2. The eyes are at 4x, labelled "Now", "E1 · more detail" and "E2 · more detail + his look". Below them are the three faces at portrait size: cand_A3 (T5 eyes), T7_E1 and T7_E2. All three use the same round-3 skin, so only the eyes differ.
- `round_compare.jpg` (2400x2397, for the lead only): T6_E1 (round 2) against T7_E1 (round 3), with face, abdomen and eye close-ups.
- Code: `T7work/compose7.py` and `T7work/sheets7.py`. Look crops are in `T7work/look/`.
- No sheet contains the owner's references or any crop of them, and they were not opened this round.

## How T7 was composed
- The v3 eye files are T5 plus eye paint, and they change nothing outside the eye boxes (his left x 962-1064, y 306-364; his right x 864-936, y 318-364).
- cand_A3 equals T5 inside its own protected eye boxes (`common.py` EYES: x 862-945, y 292-371 and x 952-1067, y 276-363): 0 px differ.
- T7 therefore takes E's pixel wherever E differs from T5, and cand_A3's pixel everywhere else. E's own feathering toward T5 comes with those pixels, and nothing is re-blended.
- Checks:
  - E1 changes 2,748 px and E2 changes 3,784 px. None overlap a pixel that cand_A3 changed.
  - T7 differs from cand_A3 in exactly those pixels. T7 equals E exactly wherever E changed.
- Box note: the eye builder's left box includes row y 364, which lies outside cand_A3's box. cand_A3 has 18 freckle and flush pixels there. E did not change any pixel in that row (E's changes stop at y 361), so those 18 pixels stay as cand_A3 drew them.

## Looked at
- Eye joins at 4x (Lanczos) for both eyes in both variants, at 8x nearest under his left eye, and the face at 1x and 2x.
  - The freckle band and the cheek flush begin below the lower lash line, with no seam, step or halo where the eye paint ends.
  - Right eye: a faint greenish dab under the eye is T5's own (present in T5).
- All three sheets were checked by eye.
  - T7_E1 reads as the same painting as T5 at full figure: same outline, pose, clothes, metal and tattoos.
  - Round 3 against round 2: the eyes are softer and darker and sit in the face, with no big white catchlight block. The freckles are finer and more clustered. The abdomen is deeper, with flank planes, a centre groove and a deeper navel.

## What changed from round 2
**Skin and body (cand_A3, painted in code, 0 USD).**
- Face freckles: reshaped into irregular 2-5 dot clusters on the bridge and inner cheeks. They are lighter on the shadowed cheek.
- Arm freckles: sparse, fading by mid upper arm.
- Abdomen: deeper, with flank planes turning away and a pinched waist rolling out to the hips. Also a rounded lower belly, a short centre groove, and a deeper navel with a contact shadow under the ring.
- Hip creases: soft, tapered red-brown lines that run under the hip tattoos, which stay on top. cand_A's grey dashes are gone.
- Neck: curved, tapered tendon strokes and a soft notch replace the straight red strokes.
- Arms: the elbow dash is re-inked, the forearm cel steps are crisp again, and the elbow crooks are clean.
- Fix round 2 (881 px):
  - wrist creases and knuckle arcs are now warm red-brown folds instead of grey scratches;
  - the coral tick on the tattoo edge at x 761-764, y 1149 is gone.

**Eyes (v3, painted in code on T5's own drawing, 0 USD).**
- T5's lid stroke, closing strokes and shaded sclera are kept and worked over; round 2 had rebuilt them.
- The iris is softened and darkened to T5's values.
- One small soft catchlight replaces the big white block.
- The lash clumps are uneven and wedge-based.
- All four round-2 defects are fixed: the left eye outer tail, the right eye band and strand, the left lower line, and the right lower edge.
- E2 lowers both upper lids about 2.5-3 px over the iris, for his bored, half-lidded look. It adds a needle wing and a rose-mauve lid wash.
- Fix round 1 filled a 6 px pale notch under E2's right-eye lash flick.

## Checkers' final verdicts
- **Skin (cand_A3): pass, no must-fix.** The protection checks are clean:
  - eye boxes 0 px against T5;
  - background, grey outline and everything below y 1470 unchanged;
  - 0 silhouette flips.
- **Eyes (eyes_E1/E2 v3): pass, no must-fix.** Gaze, iris size and E1 lids all hold within ±1 px of T5. There is no seam or straight edge, and 0 px change outside the eye boxes.

## Still open (non-blocking)
- **Skin:**
  - The image-left wrist crease (about x 325-345, y 1245-1260) misses its own numeric target slightly: max dL 8.1 against 8, core R-B 62 against 65. It looks right.
  - The flank shade (about #e0a997) reads salmon-warm at portrait size. It is inside the spec range. If the owner wants it less pink, lower `SH` and `k` in `s_belly.py`.
  - The cream glint at about x 1033-1040, y 1144 was carried over from cand_A, and the spec allows it.
- **Eyes:**
  - The E2 right-eye lash flick is fainter and greyer than E1's. It shows as a smudge only at 10x and above.
  - The left-eye lash tips look a little sharp at 8x and are fine at 4x and below.
  - The E2 wing ends about 1.5 px before the sideburn, so it is only about 2 px longer than T5's tip, not the 5 px in the spec.
- **Compose:** one cheek freckle under his left eye (x 991-994, y 364-366) has its top cut flat at y 363, where cand_A3's skin pass stopped at its eye box.
  - Row 364 is at about -26 L against T5, and row 363 is 0.
  - At 4x and 8x it reads as a soft round dot, so I left it.
  - Fix if wanted: feather about 25% of row 364's change into row 363 at x 992-994.
- **Owner's pick:** the owner still picks E1 or E2.

## Spend
- `spend.jsonl` holds 11 calls, 0.864 USD in all (eyes 0.482, cand_A 0.141, untagged 0.241). The last entry is at 00:37:55Z, before any v3 file.
- **Round 3: 0.00 USD.** Skin, eyes, composing and sheets were all painted or done in code, and no image model got any input.
- Lowest balance logged: 28.92 USD, above the 25 USD floor.
