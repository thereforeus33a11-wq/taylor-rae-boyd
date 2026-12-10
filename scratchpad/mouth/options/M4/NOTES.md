# M4 taunting: lips just parted in a cocky smirk, upper teeth tips only

Front view only. Base: the closed-fly front (1664 x 2496). Output: `front.png` (same size). `mouth_3x.png`: base (left) and M4 (right), mouth at 3x.

Only the mouth changed. Eyes, brows, nose, septum ring, moles, freckles, hair, face shape, chin, makeup, body, outfit (fly closed), pose and background are the base's own pixels. Lip colours are his dusty rose (no lipstick). Smirk on his left (image right), his bare side; his right corner levelled, never dropped.

## Method
Pixel and vector repaint only. No image-model edits were made, so nothing was spent ($0.00).

1. Both vampire bites were cut out with their pale halo (round patch, about 11 x 11 px) and the spots filled from the skin around them.
2. The lip pixels were warped into the new shape. Each new pixel takes its colour from the matching place on the base lips (same distance along the mouth, same depth into the lip), so his real cel shading, the pale rim above the upper lip and the soft shadow under the lower lip move with the lips. The warp fades to nothing a few px past the lips.
3. The lip line was repainted where the plan asks for it, as an anti-aliased stroke in his measured line colours (core #3A0303, soft edge #975455).
4. The bites were pasted back whole, moved by whole pixels only (never resampled), so they stay crisp round studs.
5. The result was laid over the base inside a small rounded mouth mask (x 806-879, y 445-481), and the base's own pixels were put back everywhere outside it.

## Geometry (image px; "up" = toward the top of the image)
| Part | Value |
|---|---|
| Upper lip line | (819.5, 461) -> (830, 459) -> (841, 456.5) -> (852, 456) -> (858, 455) -> (862, 453.8) -> (865, 452.5) |
| His right corner | (819.5, 461): level |
| His left corner | (865, 452.5): up 6 px, out 3 px |
| Opening | lips apart only between x 828 and 856, 3 px at the centre, closing smoothly toward both corners, so the corner strokes stay as they are |
| Teeth | tips of the upper teeth, a band up to 1.7 px tall over x 834-850 (#EEE3E6, with a #CDB7BA row under the lip); no gaps, no lower teeth, no tongue |
| Inside | dark maroon (#4A1214) under the teeth, only where the lips are more than about 1.4 px apart |
| Lower lip | dropped by the opening; its bottom edge stays at about y 468 in the centre, so the chin does not move; highlight at 50% |
| Smirk crease | (867, 451.5) -> (868, 454.5), #C98A86 at 50% |
| Bites | his right moved down 1 px to (823.2, 472.8) with the lower lip; his left moved +2, -3 px to (858.8, 466.0) |
| Blush | unchanged |

## Checks
| Check | Result |
|---|---|
| Pixels changed outside the allowed area | 0 |
| Changed area in the mouth | x 815-872, y 447-477 |
| Chin and jaw outline | 0 of 4176 px changed |
| Width corner to corner | 45.5 px (base 42, cap 47) |
| His right corner vs the level line | +0.56 px (positive = above; never below) |
| His left corner vs the level line | +4.28 px above (base: 1.4 below) |
| Upper lip median | #C37372 (dE 1.0 vs base) |
| Lower lip median | #D88B8B (dE 1.07 vs base) |
| Skin round the mouth | dE 0.0 vs base |
| Bites | 2 round studs; cores 6x5, 5x5 px; skin gap under the lower lip 3, 7 px |
| Line core | at most 2 px per column |
| Teeth pixels | 13 (x 836-848, y 458-459) |

Seen at 1x, 3x on the mouth, 2x on the face and full-body thumbnail next to the base: no seams, halos or smudges found. The only planned asymmetry is the smirk side.

## Honest read
- Reads as a cocky "come on, then": mouth half open mid-taunt with one corner up.
- The teeth band is the brightest new thing on the face. At 1x it reads as teeth in a parted smirk, not as a white gap; it was kept to 1.7 px tall over 17 px (the plan allowed 2 px over 19).
- Parted lips at rest can also read as "about to speak". The lifted corner is what carries the taunt.

## Spend
$0.00 (no image-model calls). Logged in `mouth/spend.jsonl`.

## Rebuild
`mouth/tools/build.py` (geometry in `mouth/tools/options.py`, drawing helpers in `mouth/tools/mouthlib.py`). Check numbers: `checks.json`.
