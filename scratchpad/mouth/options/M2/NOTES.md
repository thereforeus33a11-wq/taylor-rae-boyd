# M2 stuck-up: lips pressed flat and bored, one tight hook

Front view only. Base: the closed-fly front (1664 x 2496). Output: `front.png` (same size). `mouth_3x.png`: base (left) and M2 (right), mouth at 3x.

Only the mouth changed (plus the nose blush, see below). Eyes, brows, nose, septum ring, moles, freckles, hair, face shape, chin, makeup, body, outfit (fly closed), pose and background are the base's own pixels. Lip colours are his dusty rose (no lipstick). Smirk on his left (image right), his bare side; his right corner levelled, never dropped.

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
| Lip line | (820.5, 461.4) -> (830, 460.2) -> (841, 459) -> (852, 457.9) -> (858, 457.2) -> (861.5, 455.8) -> (864, 453.5) |
| His right corner | (820.5, 461.4): tucked in 0.5 px, on the level line |
| His left corner | (864, 453.5): up 5 px, out 2 px, a short tight 6 px hook |
| Line | level with the face up to x 858, no bow; the lighter centre gap darkened to #8A4446 so it reads as one pressed seam; hook stroke darkened |
| Upper lip | thinned to about 92% (about 6 px) |
| Lower lip | flattened to about 58% (about 6.5 px) |
| Highlight | kept only as a 1 px strip at 60%; below it, flat lip colour |
| Dimple | 1 px pressed tuck at (866, 453.5)-(866.5, 455), #C98A86 at 60% |
| Bites | his right stays; his left moved +1, -1 px to (857.8, 468.0) (one px less than the plan's -2, to keep 3 px of skin under the lip) |
| Nose blush (this option only) | lowered across the nose with one smooth field: the blurred redness of freckle-free skin above his plain chin skin is pulled down by 60% inside a soft ellipse on the nose (centre (842, 412), radii 24 x 25 px, 18 px soft fall-off, 10 px fade to zero at the edge of the box x 786-900, y 366-447). Freckles move with the skin under them, so they get no halos. The septum ring's own pixels are left alone, and the white stud fades out by its saturation. Nose redness (R-G, smoothed) went from about 70 to about 50. The change stops at x 802 and x 882, so the cheek flush is untouched. |

## Checks
| Check | Result |
|---|---|
| Pixels changed outside the allowed area | 0 |
| Changed area in the mouth | x 817-871, y 447-477 |
| Chin and jaw outline | 0 of 4176 px changed |
| Width corner to corner | 43.5 px (base 42, cap 47) |
| His right corner vs the level line | +0.05 px (positive = above; never below) |
| His left corner vs the level line | +3.38 px above (base: 1.4 below) |
| Upper lip median | #C47372 (dE 1.0 vs base) |
| Lower lip median | #D88989 (dE 2.53 vs base) |
| Skin round the mouth | dE 0.0 vs base |
| Bites | 2 round studs; cores 6x5, 5x5 px; skin gap under the lower lip 3, 7 px |
| Line core | at most 2 px per column |
| Teeth pixels | 0 |

Seen at 1x, 3x on the mouth, 2x on the face and full-body thumbnail next to the base: no seams, halos or smudges found. The only planned asymmetry is the smirk side.

## Honest read
- It reads as a flat, unimpressed, pressed mouth with a small hook at his left corner. Of the four it is the quietest: at 1x the hook is small, so the read leans "bored / above you" more than "smirk".
- With the nose blush lowered, the face reads cooler and less flustered. The cheeks keep their full flush, so the face is now less pink in the middle than at the sides; on purpose, and smooth.
- A tiny freckle-sized red speck inside the left arm of the septum ring is easier to see now that the pink round it is lighter. It is in the base too; it is not new.
- The lower lip is much thinner than the base. That is the "pressed" look the plan asked for, but it changes his resting lips the most.

## Spend
$0.00 (no image-model calls). Logged in `mouth/spend.jsonl`.

## Rebuild
`mouth/tools/build.py` (geometry in `mouth/tools/options.py`, drawing helpers in `mouth/tools/mouthlib.py`). Check numbers: `checks.json`.
