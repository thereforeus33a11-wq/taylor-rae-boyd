# R2: Wide knowing smile (ref 01)

Wide, lips parted on a soft lens of clenched teeth, his left corner clearly the high one. No canines, two faint diagonal hints, dark corner wedges.

- **File:** `front.png` (1664 x 2496), the closed-fly front with only the mouth area changed. The head is not levelled.
- **Compare:** `mouth_4x.png` (current mouth left, this option right, 4x).

## What changed in this pass (all reviewer fixes applied)
1. **Teeth at most about 3 px tall**: the opening is now a lens, 3.6 px at the centre tapering to about 2 px near the ends (was 5.4). Measured: 6 columns reach 3 px, 1 column reaches 4 (24 columns reached 4-5 before).
2. **Teeth toned at the ends**: the #EDE4E7 peak is only over x 838-850; x 820-832 and x 856-864 fall through #D2C4C8 to #CBBCC1 at the ends. No channel above 237.
3. **His right corner dropped** from v +6 to **v +3**: CR (804, 460.2). His left stays at v +9, so it reads lopsided and smug instead of sweet. Width kept at 74 px.
4. **His right bite**: the lip moved down with the corner, so the bite stays at (809.2, 471.8), which keeps about 5 px of skin under the lip, the same gap as before. The left bite stays at (871.8, 466.0).
5. **His right corner line thinned** to about 1 px core plus its anti-alias over x 806-826 (width x0.72), and the dark notch in the right corner wedge lightened (wedge at 55%).
6. **Line over the teeth lightened**: across x 830-855 it is his #A85A5A mid-tone; only the corner strokes are #3D0000.
7. **Bite hairline** at 45%, broken, over x 834-856.
8. The faint his-right corner tick moved down with the corner and stays off (it read as a line, not a dimple).

## Method (unchanged from the first pass)
Painted by hand, **no image-model calls, $0.** His old lips and bites are lifted out and refilled with matching skin; his own lip pixels are remapped into the new shapes (his colours, no lipstick); teeth, interior, line, hooks and creases are painted as vectors at 8x and averaged down; the ball studs are cut with their halos and moved by whole pixels; everything is composited inside the mouth mask and his original pixels are pasted back everywhere outside it. Geometry and tuning: `tools/tune.json` (key `R2`, `geo` overrides the plan), built by `tools/build3.py`.

## Checks (this pass)
- Changed pixels 1865, all inside x 803-882, y 445-478. Jaw and chin outline pixels changed: **0**. Pixels changed under the ring above y 446: **0**.
- Width 73 px by lip colour (plan 74). Corner height above the level line: his right 2.99, his left 9.02.
- Top of the upper lip under the ring: y 451 (limit at least 449.3). Bottom of the lower lip: y 470 (limit at most 472).
- Lip cores: upper #C57473 vs his #C37372 (dE 1.07), lower #D9898A vs #D88B8B (dE 2.04); skin above the lip dE 0.0.
- Teeth: no channel above 237 (brightest tooth pixel 236); no outline round any tooth; no tile divisions.
- Looked at: 1x, 2x face, 4x and 6-18x on the mouth, and the full-body and head thumbnails next to the current front (`work/lineup.jpg`). No seams, halos, smudges or ghost of the old lips.
- Previous version kept as `front_prefix.png` (with `mouth_4x_prefix.png`, `NOTES_prefix.md`, `build_info_prefix.json`).
- **Spend:** $0.
