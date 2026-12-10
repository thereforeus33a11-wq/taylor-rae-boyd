# M3 bitchy sneer: closed smirk, upper lip lifted on one side, one canine glint

Front view only. Base: the closed-fly front (1664 x 2496). Output: `front.png` (same size). `mouth_3x.png`: base (left) and M3 (right), mouth at 3x.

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
| Lip line | (820, 461) -> (830, 459.6) -> (841, 458.3) -> (848, 457.4) -> (852, 455.5) -> (856, 455.3) -> (860, 455.2) -> (864, 454) |
| His right corner | (820, 461): level |
| His left corner | (864, 454): up 4.5 px, out 2 px |
| Sneer | the line steps up 2 px at x 848-852 and runs raised to the corner; the upper lip keeps its thickness, so its top lifts with it on his left |
| Canine | one sliver 3 x 2 px at x 852-855, y 456-457: top row #D9C6C9, bottom row #ECE0E4, 1 px #975455 edge below |
| Lower lip | full as in the base, a touch thinner on the smirk side; highlight kept at 60% (45% next to the canine) |
| Smirk crease | (866, 453) -> (866.6, 454.5) -> (867, 456), #C98A86 at 50% |
| Bites | his right stays; his left moved +1, -2 px to (857.8, 467.0) |
| Blush | unchanged |

## Checks
| Check | Result |
|---|---|
| Pixels changed outside the allowed area | 0 |
| Changed area in the mouth | x 817-871, y 447-477 |
| Chin and jaw outline | 0 of 4176 px changed |
| Width corner to corner | 44.0 px (base 42, cap 47) |
| His right corner vs the level line | +0.50 px (positive = above; never below) |
| His left corner vs the level line | +2.88 px above (base: 1.4 below) |
| Upper lip median | #C37372 (dE 0.0 vs base) |
| Lower lip median | #D98C8B (dE 1.41 vs base) |
| Skin round the mouth | dE 0.0 vs base |
| Bites | 2 round studs; cores 6x5, 5x5 px; skin gap under the lower lip 3, 6 px |
| Line core | at most 2 px per column |
| Teeth pixels | 2 (x 853-854, y 457-457) |

Seen at 1x, 3x on the mouth, 2x on the face and full-body thumbnail next to the base: no seams, halos or smudges found. The only planned asymmetry is the smirk side.

## Honest read
- Reads as a one-sided lip curl with a fang glint: bitchy and a bit feral.
- The lower lip is still the fullest of the four (as planned), so a little of the old pout is still there under the sneer. Dimming the highlight helps but does not remove it.
- At 1x the canine is a small bright fleck. It reads as a tooth glint, not as a gap, but at a glance it could also read as a lip highlight.

## Spend
$0.00 (no image-model calls). Logged in `mouth/spend.jsonl`.

## Rebuild
`mouth/tools/build.py` (geometry in `mouth/tools/options.py`, drawing helpers in `mouth/tools/mouthlib.py`). Check numbers: `checks.json`.
