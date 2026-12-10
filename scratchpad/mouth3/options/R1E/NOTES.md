# R1E: Sly toothy smirk with smiling eyes (R1 + refs 01, 03, 06)

R1's mouth (this pass, with all its fixes) plus the eye change the references pair with a smirk: the cheeks push the lower lids up and the upper lids sit a little lower, so the eyes go heavy-lidded and knowing.

- **File:** `front.png` (1664 x 2496). The mouth is pixel-identical to `options/R1/front.png`. Only the two eye areas differ from R1. The head is not levelled.
- **Views:** `face_2x.png` (current | R1 | R1E at 2x), `eyes_5x.png` (R1 above, R1E below), `mouth_4x.png`.

## What changed (pixel work only, $0)
| | Upper lid lowered | Lower lid raised |
|---|---|---|
| His right eye (image left) | 2.5 px at the centre | 2.6 px at the centre |
| His left eye (image right, the smirk side) | 2.5 px at the centre | 3.0 px at the centre |

- Both shifts fade smoothly to 0 at the inner and outer corners (15 px ramps), so the wing, the corners and the eye shape stay his. The lower-lid curve ends up flatter, a slight crescent, as in ref 01.
- **How:** a vertical slide, painted at 4x and averaged down. The upper band (liner, lid edge, upper lashes, and the lid skin above it, fading out 7-18/20 px above the lid edge) slides down; the lower band (the lower lid line, its white rim, the lower lashes, and the cheek skin below, fading out 15 px below) slides up. The iris, pupil and eye white do **not** move or squash: the lids just cover a little more of them (the lower lid covers at most about 1 px of the iris bottom).
- His right eye's small catchlight, which sat right under the upper lid, was carried down with the lid so it keeps its place.
- **Kept:** iris colour and size, pupils, liner weight and wing, upper and lower lashes, eyeshadow colours, brows and brow piercing, both moles under his left eye (0 change), freckles, blush, hair. Freckles in the 15 px under each lower lid ride up with the cheek by up to the lift amount; nothing else moves.
- **Not added:** no under-eye crease and no cheek line (they would read as smile lines).
- Parameters: `tools/eyes_r1e.py` and `tools/eyes_r1e.json` (hand-measured upper-lid edges, since the top of his iris is as dark as the liner).

## Checks
- Changed against R1: 4,564 pixels, all inside x 739-931, y 340-409 (the two eye areas). Mouth rows (y 430-490): 0 changed.
- The edges of each changed area differ from R1 by at most 2 levels, so there is no seam.
- Looked at at 1x, 2x face, 5x and 6x on each eye, and as a head and full-body thumbnail next to the current front (`work/lineup.jpg`). No seams, smears, doubled lashes or squashed iris.
- **Spend:** $0. No image-model calls.
