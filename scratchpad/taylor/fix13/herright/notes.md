# herright v13: notes

**View:** HERRIGHT. A strict 90-degree profile facing image-right that shows her right side and mirrors her-left v13.

**Outputs** (folder: /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herright/):

- clothed_v13.png: 1664x2496.
- bare_v13.png: 1664x2496.
- compare_clothed_v12_v13.png and compare_bare_v12_v13.png. Each shows the full figure side by side plus zoom strips of the head, chest, hips, knee and feet.

## Approach: mirror, don't rescale

The task asked for one uniform scale about the sole plus a shift. I tried that first (geo.py: s = (2402-89)/(2385.5-111)). It fixes the height, but v12 also differs from her-left in other ways:

- leg widths and leg overlap (the far leg shows as a 30-40 px strip);
- butt shape;
- shorts height;
- face placement;
- arm position (the arm hangs 30 px further forward, which uncovers the stray diagonal at the lower back).

So I built her-right from the mirror image of her-left v13, clothed and bare (identical geometry). The mirror applies the same transform to both images, and it gives the following, all matching her-left exactly:

| Measure | v13 (both views) |
|---|---|
| ahoge tip | y 21 |
| crown | y 89 |
| clothed bottom | y 2403 |
| bare sole | y 2387 |

What mirroring gets wrong for a her-right view was then fixed:

1. **Face lock (s2_lock.py).** The thick face lock lies across the near cheek, so it moves to this side. Source: a generated lock (gen/lock), ECC-registered and masked into the clothed image. The bare uses the same pixels, ramped in over y 222-258 so the lock grows out of the bangs where the visor used to be.
2. **Knee (s3_knee_logo.py).** The band-aid belongs on HER LEFT knee, which is the far, hidden knee here. The near knee is repaired from a seedream knee crop, the same in both images.
3. **Chest logo.** Removed: there is no logo on the near chest.
4. **Near hand (s5-s7).** A new solid hand (generated, colour-fitted, registered) replaces the mirrored ghost fingers. The glove tan is preserved in the bare: pale from the wrist to the base knuckles, tan fingers.
5. **Pupils and star.** These are not mirrored artefacts (the eye is symmetric). Aqua eyes with the white four-point star are kept, with no fang.

## Freckles (user request, spec 8)

**Research summary.** Freckles (ephelides) are genetic (MC1R) and sun-driven, and they ignore clothing edges. They are:

- small (under 3 mm), light-to-mid brown, irregular;
- clumped with gaps, never a grid or a hard-edged band;
- densest on sun-exposed skin, and sparser and fainter on covered skin.

A tan line changes the tone under the freckles, not where they are.

**What was wrong in v12:** a stencilled band of dots exactly under the old rear hem, and none on the rest of the buttock.

**What v13 does (freckles.py):**

- **Removal.** The old dots are taken out of both images (s1_unfreckle.py, normalised-convolution fill).
- **One procedural field** (`w/frk_LR.npy`) is multiplied onto both images, so the clothed and bare share the same dots. In the clothed image the shorts simply hide part of the field.
- **Buttock extent.** The field covers the whole buttock with a soft elliptical boundary (centre 742,1150; radii 122x168). No edge follows a hem or tan line.
- **Density.** Densest over the lower outer curve (peak at 706,1214), thinning up toward the top of the buttock and toward the cleft. It fades on the hip side (x 830-875) and stops before the gluteal fold (y 1262-1294).
- **Placement.** Clumped inhomogeneous Poisson with lognormal sizes (median about 1.4 px, max 3.5).
- **Counts.**
  - Densest 50x50 window: 9 dots (spec 6-10).
  - Visible bands: upper buttock 7, middle 16, lower 11.
  - The hand covers the centre of the buttock in this view.
- **Strength.** Full on pale skin, 0.5 on tan, kept 3 px or more off outlines.
- **Colours.** Cores #5E4438-#73513F; faint dots #876A59-#9D7865.
- **Shoulders.** A light dusting (7 dots, 62% strength, 1.8 px or smaller) on the shoulder cap and the back of the upper arm, placed with its own seed.
- **Elsewhere.** None on the belly, chest, fronts of the arms, forearms, thighs or shins. The face freckles are unchanged.

## Covered skin keeps its form (spec 8b)

The pale areas were flat beige. Seedream re-shaded crops of the hips (box 620,940,1010,1330) and chest (box 640,430,1010,800); both are in gen/form.

s8_form.py transfers only their luminance ratio onto the pale skin:

- the ratio is smoothed (sigma 3.5, extended with sigma 7) and clamped to 0.80-1.08;
- it is gated by the pale map and the skin mask;
- it fades to 0 within 5-15 px of outlines, so the rim light and the crisp tan-line edges stay;
- per-channel exponents (0.62, 1.0, 1.28) make the shadows warmer and peachier.

The same modulation is applied to the clothed image's visible pale skin. Results:

- **Hips:** a highlight on the hip, a groin-crease shadow, and a core shadow along the rear of the buttock.
- **Chest:** the under-breast and side shading.

## Other fixes (s9_finish.py)

- **Pubic tuft.** The bare keeps her-left's soft cream strand tuft (no ink, no block). Seven new fine cream wisps (#E4D0AA core, #C4A886 edge) peek above the waistband at the belly contour in the clothed image (spec 7c profile). The same layer is used in the bare.
- **Shorts.** The broken white sliver on the shorts' rear edge is removed (650-725, 985-1060).
- **Upper arm.** The red dotted stitch remnant on the bare upper arm is removed (722-772, 552-585).
- **Hand.** The grey rim strip inside the bare hand's back edge, where it overlaps the hip, is now hand skin (720-745, 1070-1170).
- **Hair and arm.** The doubled line between the hair and the arm's back outline is now a single arm outline, with the hair beside it (698-728, 585-725).
- **Heel.** Dark specks on the pale heel band are removed (690-760, 2300-2370).
- **Background.** The background is flattened (bg_clean). The navel piercing (silver ball and red gem) is protected from the flood.
- **Tans kept.** The Y-strap flip-flop marks on both bare feet, the pale sole band and the glove tan are all kept. The background is plain light grey and the skin is dry.

## Remaining / open questions

- **Far-leg sliver.** A thin far-leg strip shows in front of the near knee and shin (895-935, 1560-1820). It is inherited from her-left's leg overlap and was kept for parity. At zoom it can read as a doubled front contour.
- **Hair/arm boundary.** A small dark tick remains where the hair line starts (712-718, 586-596), and a slightly heavy merge where the two lines meet (700-712, 700-715).
- **Bare tuft.** The tuft wedge between the groin crease and the belly contour (950-1000, 1060-1180) has a faint whitish haze inherited from her-left's tuft layer.
- **Bare shoulder.** The shoulder outline (705-760, 450-560) is a little softer than the other ink lines, the same as in her-left.
- **Model re-shade boxes.** The form transfer only covers the two boxes above. The pale crescent below the hand and the pale glove area keep their existing shading.
