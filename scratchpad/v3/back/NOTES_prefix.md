# Back view v3a: head level, detailed piercings, rows matched to the front

Input: `fly_closed/final/clothed_back.png` (md5 98c11659…, left untouched).
Row reference: `v3/level/B/front.png` (md5 44109268…). The final front `v3/front/front_v3a.png` has the same rows (within 0.5 px).
Output: `back_v3a.png` (md5 d72dca9d…), 1664x2496 RGB. Tool: `v3/tools/back.py`. Re-running it reproduces the output byte for byte.

## 1. Head level
The back head was not level. It was rolled about 11 degrees (his left side low), the same tilt the front had, mirrored.
It also sat 33-42 px too high, and it was about 10% smaller than the front head.

Fix: one rotate, scale and shift of the head layer, done as a single resample at 2x and brought back down:
- 12.75 degrees counter-clockwise
- scale 1.106
- shift (-2.2, +47.3) px
- pivot (818, 466)

The angle, scale and shift were fitted to the levelled front: the five piercing rows, plus the ear spans mirrored in x.

Result:
- The lobe hoops now sit 5.0 px apart in height over 239 px. The front has 3.1 px over 229 px, so the remaining roll is about 0.4 deg.
- The free part of the long white strand now hangs plumb. Its centre stays at x 701 ±1 from y 478 to 508. Before, it leaned about 10 degrees at the ear.
- The crimson tip and curl keep their drawn shape. They moved with the shoulder.

Handled with care:
- **Nape:** bare-neck pixels and grey background halo stay with the neck, not the hair.
- **Neck:** above the choker it is repainted in its own skin tone, with a fresh hair cast shadow from the moved hair.
- **Hair edges:** soft shading that fades into the background now fades into the new background with no hard edge.
- **Ears:** the ears moved with the head.
- **Old head area:** refilled from a background plate matched to the surrounding mottle, with no seam.

## 2. Piercings (#5 to #9), locked recipe
All five pieces were redone with the locked back-view recipe. No paid calls; the cost was $0.

Per-item check: every item passed.

| Piece | Changed px | Metal max / min | Tube texture before → after (limit 13.5) | Halo px left (max 4) |
|---|---|---|---|---|
| #5 helix ball | 136 | 238 / 37 | n/a | 4 |
| #6 mid-helix hoop | 279 | 243 / 14 | 7.28 → 4.78 | 0 |
| #7 his-left lobe hoop | 712 | 245 / 17 | 5.79 → 8.75 | 2 |
| #8 his-right rim hoop | 221 | 247 / 11 | 5.02 → 4.90 | 0 |
| #9 his-right lobe hoop | 500 | 246 / 9 | 3.48 → 4.57 | 2 |

**0 px changed outside the piece boxes.**

**Helix ball colour:** it was silver and is now black, matching the front.
- It was re-made as a black stud at its levelled spot (650.5, 373.4), 9.6 px across.
- Core luma: 29.6, against 31.2 on the front ball.
- Glint: 255 at 11 o'clock, upper-left side brighter by 54.
- No halo (-5.9). Contact shadow: -51.8.

## 3. Rows against the front

Differences are back minus front, in px.

| Feature | Front row | Back before | Back after | Difference after |
|---|---|---|---|---|
| #5 helix ball | 375.8 | 335.0 | 373.4 | -2.4 |
| #6 helix hoop | 403.2 | 363.4 | 405.4 | +2.2 |
| #7 his-left lobe | 440.1 | 398.6 | 442.9 | +2.8 |
| #8 his-right rim | 397.9 | 364.7 | 396.3 | -1.6 |
| #9 his-right lobe | 436.9 | 401.0 | 437.8 | +0.9 |
| Crown, solid hair top | 82 | 77 | 85 | +3 |
| Choker top, centre | 519 | 468 | 518-519 | 0 to -1 |
| Choker bottom, centre | 539 | 489 | 539 | 0 |
| Choker, along the band (relative position 0.10-0.90) | n/a | n/a | n/a | top within 1 px, bottom within 1 px |

The choker used to arch up at the back, about 32 px above the front. It now sits on the same rows as the front's band, dip included. The neck under it moved down by 27 px at the ends and 50 px at the centre. The upper back blends back into the original by the shoulder blades.

None of these differences is above 3 px.

## Pixel safety
- 206,315 px changed, all inside the box (587..1072, 63..759).
- Outside the head, neck and shoulder area, the image is byte-identical to the input.
- The body, outfit, arms, hands, pose and background below y 760 are unchanged.

## Line quality
Work was done at 2x and brought back down. Edge strength (99th-percentile gradient) was compared with the base at 1x and at 4x:
- **Crown:** 236 against 269 at 1x. A 1.106 enlargement alone would give 243.
- **Nape:** 368 against 384.
- **His-left ear:** 497 against 518.
- **His-right ear:** 466 against 515.

At 4x the lines are within 3-10% of the base, with no ghosting, doubled strands or halos.

## Still open (not in this job's scope)
- The shoulders sit about 10-18 px higher than on the front.
- The back neck is wider than the front's: 109 px against 95.
- The back top's neckline is higher than the front's.
- With the head lowered to the front's rows, the nape hair now ends just above the choker, so less bare neck shows than before. That is where the front's rows put it.
