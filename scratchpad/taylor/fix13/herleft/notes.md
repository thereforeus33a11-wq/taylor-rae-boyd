# herleft v13: notes

Outputs, all 1664x2496 RGB with geometry unchanged (crown ~97, soles ~2399):
- clothed_v13.png
- bare_v13.png
- compare_clothed_v12_v13.png
- compare_bare_v12_v13.png

The compare images put the full v12 and v13 images side by side at 0.5x. Each also has four zoom strips: shoulder/chest, hip/buttock, hand and feet.

## How it was made
1. **Base for the bare body.**
   - A nude base was generated with seedream-v5-pro-edit from the v12 image (stageG).
   - It was aligned to v12 with ECC plus DIS optical flow, limited to ±4 px (stageW), so no proportions moved.
   - Its colours were matched to v12's skin in two passes (Gm, then Gm2) and then warped (Gw).
   - Local repairs on the base:
     - fix_breast / fix_breast2: one clean breast contour, refit as a cubic.
     - fix_misc: removed a lavender streak on the pelvis.
2. **Skin layers.**
   - Clothed skin (Kc): v12 after its fixes, with the hip, the tan bands and the hand taken from the base.
   - Bare skin (Kb): Kc with everything under the garments, plus both feet, taken from the base.
   - Pale skin uses a shading-preserving map, pale = tan·PA + PB, so the cel shading carries into the pale areas.
3. **Freckles (spec §8).** One procedural field (freckles.py, seed 20261204) is multiplied into both images, so they line up exactly.
   - The field is a log ratio against the reference skin colour. It applies at full strength on pale skin and at half strength on tan skin. Dots stay at least 2-3 px from the ink lines.
   - On the buttock, density is a soft 2D bump centred on the cheek (x≈982, y≈1163), with a long fall-off upward and a shorter one toward the fold. There is also a low base density over the whole cheek, which fades out at the gluteal fold.
   - Dots are clumped with Poisson placement and lognormal sizes from 1 to 3.5 px. Three tones are used: the darkest for the biggest dots and lighter ones for the small dots.
   - A light dusting is added on the shoulder and the back of the upper arm.
   - Result: 41 dots, 31 of them on the buttock, spread over the whole cheek from the waistband down to the fold. v12 instead had a dense, blotchy cluster only on the lower cheek, with a hard polygon edge.
   - In the clothed image, the dots under the shorts are hidden by the garment, but they are in the same places as in the bare image.
4. **Tan bands (bands.py).**
   - Waist band: 19 px.
   - Leg band: 18 px at the front, widening to about 44 px into the pale crescent at the back of the buttock.
   - Sleeve band: an even 12.5 px under a fitted sleeve edge.
   - Underbust band: 9 px, cut where the arm overlaps so it does not leak along the arm front.
5. **Glove tan, hand and fingers.** The bare hand comes from the base. It is pale from the wrist to just past the knuckles and tan on the fingers. Fingertips were taken from the base too, so there is no ghost or doubled finger.
6. **Pubic tuft (tuft.py).** 44 soft, cream-coloured strands grow from just inside the lower-belly contour and turn toward the midline. Each sticks out at most 5 px, and there are no hatching strokes.
7. **Feet (feet.py).**
   - The sole tan line follows the fitted top of the footbed:
     - ~9 px above it along the outer edge
     - a thin rim under the toes
     - rising up the back of the heel
   - The pale sole is slightly pinker than the other pale skin.
   - The bare feet come whole from the base, which gives one clean far foot. They carry Y-strap marks, where the strap crosses bare skin, and tan toes.
   - The clothed band was rebuilt from a smooth tan reference, while the ink of the sole line and the toe creases is kept as drawn. This replaces v12's dithered band, which had stair-stepped edges.
8. **Clothes (compose.py + garmfix.py).**
   - The v12 clothes layer is composited over Kc. The flip-flops are left to Kc, which already carries v12's flip-flop drawing exactly.
   - Repairs:
     - shorts front contour redrawn
     - seam to the right of the glove repaired
     - gap to the left of the cuff filled
     - glove corner inked
     - stray shirt-hem corner cut
9. **Clean-up (final.py + post.py).**
   - The background is flood-cleaned from the border. This removes the grey/white halos and specks outside the outlines, and the edge pixels are re-antialiased.
   - Specks found in the 3x sweeps were cleaned:
     - a stray line across the back of the thigh
     - specks on the bare chest and next to the thumb
     - a white flash at the strap tip
     - a light chip in the glove corner
     - a smudge on the thigh below the pinky
     - a dark dash on the shorts seam
10. **Sweeps.** Two full sweeps at 3x, in 270 px tiles, covering both images. Sweep 2 also had 6x zooms of the feet, glove and shorts front.

## Changes in sweep 2
- Removed the footbed "de-stair" step. Shifting the clothes layer had made the top line of the footbed thick, with hard edges and steps. It had also put a black blob and a comb-shaped jag on the far footbed. v12's own line is smoother.
- Stopped re-compositing the flip-flops over Kc. This removes dark partial-alpha fringe specks along the strap edges.
- Rebuilt the clothed sole band so it is even, with no leftover pale dots near the footbed line. The rim band at the back of the heel is protected.
- Bare: the strap mark and the sole band no longer stack where they meet, so there is no extra-pale patch.

## Design choices to check against the other views
- **Hip tan zone.** v12 had a flat, ~100 px pale zone on the side of the hip. v13 uses a narrow leg band that widens toward the back into the buttock crescent, like real shorts tan lines. herright needs the same layout or the two side views will disagree.
- **Bare feet.** The base's far toe sits up to ~10 px from the clothed far toe, so the far foot in the bare image is drawn slightly differently from the clothed one.
- **Sole band.** Shown as a thin rim under the toes, so it barely peeks out above the footbed in the clothed image. It is wider along the outer edge and climbs ~26 px up the back of the heel.

## Uncertainties and items left as they are
- **Neck.** No collar or neck tan band was added, and the rim at the neck front is unchanged.
- **Under-jaw black wedge (790-830, 390-430).** Kept: herright has the same black under-jaw shadow. If it should become a dark skin or hair tone, change both side views together.
- **Front thigh and shin lines.** These read as doubled, but they are the far leg showing in front. Kept on purpose.
- **Shorts waistband corner (665-672, 1078-1086).** A small nub, kept because it belongs to the waistband drawing.
- **Shoulder freckles.** Deliberately faint (0.62 alpha).
- **Glove left edge (836-848, 1165-1215).** Slightly jagged at 3x. Hard to see at 1x.
- **Clothed heel rim (948-958, 2320-2345).** Kept as drawn in v12, so it is a little uneven at 6x.
- **Bare finger outlines.** They come from the base and are thinner and browner than v12's black lines.
