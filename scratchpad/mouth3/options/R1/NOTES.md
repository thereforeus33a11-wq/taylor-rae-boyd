# R1: Sly toothy smirk (refs 03, 06, 08)

Lips closed on his right half and parted on his left (smirk) half over soft clenched teeth, one small canine on the smirk side. His left corner pulled up and out; his right corner just above level.

- **File:** `front.png` (1664 x 2496), the closed-fly front with only the mouth area changed. The head is not levelled.
- **Compare:** `mouth_4x.png` (current mouth left, this option right, 4x).

## What changed in this pass (all reviewer fixes applied)
1. **Teeth capped** at #EDE4E7: no channel above 237 anywhere in the teeth.
2. **Smirk-side upper lip thickened** to about 2.4-4.4 px over x 866-874 (top raised to 446.75-448.6), so the tip tapers as lip, not as a lone dark hook; the corner hook was softened a touch.
3. **Teeth taller on the smirk half**: the opening was dropped about 1 px over x 848-866 (now 4.3 px at x 851, 5.4 at x 858, 5.2 at x 864). The teeth read 4 px tall over 8 columns (none before), so they still show at thumbnail size. The soft #CBBCC1 ends are kept.
4. **His right lower lip slimmed** about 1 px at x 815-841 (bottom 464.3 / 467.3 / 469.4 / 470.6 at x 817 / 825 / 833 / 841).
5. **His right corner lifted 1 px**: CR (810, 460.6), v +1.95.
6. **Closed-half lip line given a gentle downward belly** (461.0 / 461.2 / 460.7 at x 817 / 824 / 831), so it reads as a smirk curve, not a straight slash.
7. Bites left where they were: (815.2, 471.8) and (872.8, 466.0), about 6 px of skin under the lip on each side.
- Not done here: the smiling eyes, which are a separate option, `options/R1E/`.

## Method (unchanged from the first pass)
Painted by hand, **no image-model calls, $0.** His old lips and bites are lifted out and refilled with matching skin; his own lip pixels are remapped into the new shapes (his colours, no lipstick); teeth, interior, line, hooks and creases are painted as vectors at 8x and averaged down; the ball studs are cut with their halos and moved by whole pixels; everything is composited inside the mouth mask and his original pixels are pasted back everywhere outside it. Geometry and tuning: `tools/tune.json` (key `R1`, `geo` overrides the plan), built by `tools/build3.py`.

## Checks (this pass)
- Changed pixels 1750, all inside x 809-882, y 445-478. Jaw and chin outline pixels changed: **0**. Pixels changed under the ring above y 446: **0**.
- Width 67 px by lip colour (plan 68). Corner height above the level line: his right 1.95, his left 8.92.
- Top of the upper lip under the ring: y 451 (limit at least 449.3). Bottom of the lower lip: y 470 (limit at most 472).
- Lip cores: upper #C47372 vs his #C37372 (dE 1.0), lower #D88989 vs #D88B8B (dE 1.62); skin above the lip dE 1.07.
- Teeth: no channel above 237 (brightest tooth pixel 236); no outline round any tooth; no tile divisions.
- Looked at: 1x, 2x face, 4x and 6-18x on the mouth, and the full-body and head thumbnails next to the current front (`work/lineup.jpg`). No seams, halos, smudges or ghost of the old lips.
- Previous version kept as `front_prefix.png` (with `mouth_4x_prefix.png`, `NOTES_prefix.md`, `build_info_prefix.json`).
- **Spend:** $0.
