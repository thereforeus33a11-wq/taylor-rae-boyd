# R3: Bitchy sneer-smirk (ref 09, a touch of 06)

The upper lip lifted off the teeth on his left in one smooth arch, with one small pointed canine; his right half closed. Now a sneer-smirk rather than a wince.

- **File:** `front.png` (1664 x 2496), the closed-fly front with only the mouth area changed. The head is not levelled.
- **Compare:** `mouth_4x.png` (current mouth left, this option right, 4x).

## What changed in this pass (all reviewer fixes applied)
1. **Hump flattened**: the top of the upper lip now stays at y 449-450 over x 852-877 (it rose to 446.3 before). Only the lip line (the lower edge) lifts, so the lip arches as a band over the teeth instead of bulging.
2. **Arch smoothed** into one continuous curve from x 840 to x 873 (no step at x 846-852). The opening is 4.4 px at x 858 and 4.5 at x 864.
3. **One small pointed canine** at about (866, 458): 5 px wide at its root, 2.5 px past the teeth, soft off-white #EAE0E3 with a soft #D9C6C9 edge and no dark strokes.
4. **Teeth graded** from #CBBCC1 at x 852 to #EDE4E7 at x 863-866, with a faint broken hairline at 30% over x 850-862, so it is not one block.
5. **His right corner lifted 2 px** to v +2: CR (813, 460.2). The pressed pinch is lighter (60%, 85% width), so that half reads as a closed smirk, not a pinch.
6. Bites unchanged: (818.2, 471.8) and (871.8, 466.0).
- Reviewer note kept: even fixed, this is best as an expression-sheet variant (annoyed or bitchy), not the everyday display mouth.

## Method (unchanged from the first pass)
Painted by hand, **no image-model calls, $0.** His old lips and bites are lifted out and refilled with matching skin; his own lip pixels are remapped into the new shapes (his colours, no lipstick); teeth, interior, line, hooks and creases are painted as vectors at 8x and averaged down; the ball studs are cut with their halos and moved by whole pixels; everything is composited inside the mouth mask and his original pixels are pasted back everywhere outside it. Geometry and tuning: `tools/tune.json` (key `R3`, `geo` overrides the plan), built by `tools/build3.py`.

## Checks (this pass)
- Changed pixels 1615, all inside x 812-880, y 447-478. Jaw and chin outline pixels changed: **0**. Pixels changed under the ring above y 446: **0**.
- Width 63 px by lip colour (plan 64). Corner height above the level line: his right 2.04, his left 6.52.
- Top of the upper lip under the ring: y 451 (limit at least 449.3). Bottom of the lower lip: y 470 (limit at most 472).
- Lip cores: upper #C47372 vs his #C37372 (dE 1.0), lower #D88989 vs #D88B8B (dE 1.62); skin above the lip dE 0.0.
- Teeth: no channel above 237 (brightest tooth pixel 236); no outline round any tooth; no tile divisions.
- Looked at: 1x, 2x face, 4x and 6-18x on the mouth, and the full-body and head thumbnails next to the current front (`work/lineup.jpg`). No seams, halos, smudges or ghost of the old lips.
- Previous version kept as `front_prefix.png` (with `mouth_4x_prefix.png`, `NOTES_prefix.md`, `build_info_prefix.json`).
- **Spend:** $0.
