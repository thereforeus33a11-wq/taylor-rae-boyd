# R4: Taunting grin (refs 05, 02, toned down)

Lips a little open, the upper teeth showing with two small soft canines, corners up. Mid-taunt.

- **File:** `front.png` (1664 x 2496), the closed-fly front with only the mouth area changed. The head is not levelled.
- **Compare:** `mouth_4x.png` (current mouth left, this option right, 4x).

## What changed in this pass (all reviewer fixes applied)
1. **Dark interior cut** to about 1 px, only over x 836-850; elsewhere the lower lip closes up to the teeth. The interior is #6A3438 (not near-black) fading through #7A3436 and a 50% #975455 edge into the lower lip, so the teeth no longer sit in a dark slit or an outlined strip.
2. **Teeth band 3-4 px** in the middle (x 832-852); 23 columns reach 3 px.
3. **Canines** are now soft points 3 px wide and about 3 px tall hanging from the band, #E8DCE0 with a soft #D9C6C9 edge, **no dark side strokes**.
4. **Lower lip pulled up**: bottom at y 471.6 at the centre (was 473); pixel rows past 471 hold no lip colour.
5. **His right corner tapered**: the dark core starts later (u 0.08) and is thinned (x0.78) over x 808-822, so it ends in a 1 px taper instead of a 4 px dark run.
6. Bites unchanged: (811.2, 472.8) and (870.8, 467.0).

## Method (unchanged from the first pass)
Painted by hand, **no image-model calls, $0.** His old lips and bites are lifted out and refilled with matching skin; his own lip pixels are remapped into the new shapes (his colours, no lipstick); teeth, interior, line, hooks and creases are painted as vectors at 8x and averaged down; the ball studs are cut with their halos and moved by whole pixels; everything is composited inside the mouth mask and his original pixels are pasted back everywhere outside it. Geometry and tuning: `tools/tune.json` (key `R4`, `geo` overrides the plan), built by `tools/build3.py`.

## Checks (this pass)
- Changed pixels 1854, all inside x 805-880, y 447-478. Jaw and chin outline pixels changed: **0**. Pixels changed under the ring above y 446: **0**.
- Width 69 px by lip colour (plan 70). Corner height above the level line: his right 3.48, his left 7.52.
- Top of the upper lip under the ring: y 451 (limit at least 449.3). Bottom of the lower lip: y 471 (limit at most 472).
- Lip cores: upper #C57473 vs his #C37372 (dE 1.07), lower #D98A8A vs #D88B8B (dE 1.47); skin above the lip dE 1.0.
- Teeth: no channel above 237 (brightest tooth pixel 236); no outline round any tooth; no tile divisions.
- Looked at: 1x, 2x face, 4x and 6-18x on the mouth, and the full-body and head thumbnails next to the current front (`work/lineup.jpg`). No seams, halos, smudges or ghost of the old lips.
- Previous version kept as `front_prefix.png` (with `mouth_4x_prefix.png`, `NOTES_prefix.md`, `build_info_prefix.json`).
- **Spend:** $0.
