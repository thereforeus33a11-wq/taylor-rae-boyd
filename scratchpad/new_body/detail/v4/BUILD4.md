# BUILD4: round-4 fixes (T7_E1 / T7_E2 -> T8_E1 / T8_E2)

All of this was painted in code with numpy, OpenCV, PIL and skimage. No image model and no Venice calls were used, so it cost $0.00. The owner's reference folders were not opened.

Everything was written under `detail/v4/` only:
- `T8_E1.png`, `T8_E2.png`: 1936x2903 RGB. Their PNG chunks are **IHDR, IDAT and IEND only**.
- `work/build4.py`: the build. It is deterministic and runs with `python3 build4.py [E1 E2]`.
- `work/verify4.py` writes `work/verify4.json`.
- `work/build4_log.json` is the build log.
- `work/meas5.py` measures the freckles and `work/meas6.py` the flush.
- `work/crops4.py` writes the crops.
- `crops/` holds 25 before/after crops. Naming: `T7` = round 3 E1, `T7b` = round 3 E2, `T8` = this round's E1, `T8b` = this round's E2. Crops at 2x and above use nearest neighbour.

v3 modules are only imported read-only, with `sys.dont_write_bytecode` set, so nothing was written into v3.

Fixes 1-6 and 8 run identically on E1 and E2. Fix 7 runs on E2 only. T8_E1 and T8_E2 differ only where T7_E1 and T7_E2 already differed (the eye boxes), plus the fix-7 box. 0 px differ anywhere else.

## Fixes

### 1. Contour halos: T5 ink restored
- **Region:** body contours from y 500 down, on the arms, hands, belly and neck. The face, eye boxes, tattoos, navel metal and the two elbow-tick boxes are excluded.
- **Ink core:** every pixel with T5 L* < 60.
- **Band:** pixels within 2.5 px of the core, touched only where T7 differs from T5. Outline and background pixels were never changed in T7, so they cannot be touched.
- **How each pixel is rebuilt:** ink coverage `a` comes from T5's lightness against the local T5 skin. The new value is `T5 + (1 - a) * (local T7 skin - local T5 skin)`:
  - full ink is exactly T5;
  - an anti-aliased pixel takes the new skin colour only in proportion to how much skin it holds.
- **Local skin estimate:** a normalised blur of nearby skin-interior pixels, sigma 3, falling back to sigma 9. Where there is no skin nearby, the pixel becomes T5 exactly. This matters at fingertips and next to the nails.
- **Pixels touched:** 25,039, of which 13,178 are L* < 60 cores.
- **Result:** pixels with T5 grey < 60 that are lightened by more than 8 levels below y 500:

  | Area | T7 | T8 |
  |---|---|---|
  | Whole body | 2,718 | **0** |
  | Image-left forearm box | 257 | 0 |
  | Image-right hand/forearm box | 441 | 0 |
  | Image-left hand box | 248 | 0 |

- **Example:** the column at x 560 across the forearm, y 1096-1099, was (217,175,166), (198,155,146), (140,93,89), (104,58,58). It is now (148,120,110), (100,75,65), (57,35,27), (38,20,13). T5 is (144,114,106), (98,72,63), (57,35,27), (38,20,13). The pale sliver is gone.
- **Crops:** `fix1_forearmL_4x/8x`, `fix1_handL_2x`, `fix1_handR_2x/4x`.

### 2. Elbow crease ticks (both crooks)
- **Removed:** the round-3 red-brown multiply crease (`#b8705f` at 0.36). It was divided back out exactly from its own stroke alpha.
- **Redrawn:** as an `over` in **#502726 at 0.22**, 1.5 px, blurred 0.85 px, with taper 2.8 so both ends fade to a hairline. It sits on the same Bezier and the same segments. T5's own crook tick and the soft wedge are kept.
- **Pixels touched:** 194.
- **Change in strength:** the darkest core pixel is about 5 L* lighter than in T7 (5.2 on the image-left, 5.4 on the image-right).
- **Crops:** `fix2_crookL_6x`, `fix2_crookR_6x`, `fix2_crooks_2x`.

### 3. Neck and sternum tendon strokes
- **Removed:** both round-3 red multiply strokes (`#b8705f` at 0.30), divided back out exactly.
- **Replaced:** by a soft brown shade along the same paths: multiply `#c99a86` at 0.15, 2.6 px, blurred 1.3 px, with taper 1.8 and the same breaks. It now reads as a shade, not a stroke.
- **Kept:** the notch wedge and the side shade.
- **Pixels touched:** 627. The darkest stroke pixel gained up to 7 L*.
- **Crops:** `fix3_neck_3x`, `fix3_neck_6x`.

### 4. Greenish smudge on the image-left cheek (from T5)
- **Order:** the fix runs on the freckle-free base, before the freckles are put back (see fix 5).
- **Method:** in the box x 880-916, y 358-388 (eye-builder box excluded), every skin pixel whose a* or b* falls below the surrounding ring's median (a* 20.8, b* 15.7) is pulled to it. L* is unchanged, the weight is smoothed by 1 px, and pixels with L* ≤ 62 are skipped.
- **Pixels touched:** 357.
- **Result:** in x 890-905, y 365-378, mean a* went from 18.5 to 20.5 and minimum a* from 11.6 to 16.5. Both green lows (about x 892 and x 907, y 376-380) are gone.
- **Crop:** `fix4_cheek_8x`, which shows T5 | T7 | T8.

### 5. Face freckles
- **Layer recovered:** round 3's freckle alpha and colour layer was re-rendered by running `s_face.face_stage` with a fresh seeded generator. That gives the same 47 dots, with the same shapes and places.
- **Base rebuilt:** the unfreckled base was recovered by inverting the composite.
- **Freckles put back:**
  - colour moved 80% toward terracotta: `#de877d` for the lighter dots, `#bd6763` for the darker ones;
  - opacity `1 - (1 - a)^1.5`, which adds about 10-15 points at typical dot alpha (for example 0.40 → 0.54);
  - the normal-blend share raised from 0.30 to 0.55 so the hue reads.
- **Unchanged:** the dots are as uneven as before, and the shadow-side dots stay relatively lighter.
- **Pixels touched:** 1,094.
- **Measured at the dot centres against a ring around each dot, T7 → T8:**

  | Measure | T7 | T8 |
  |---|---|---|
  | Mean ΔE | 6.2 | 7.6 |
  | Lit-cheek ΔE | 7.9 | 9.6 |
  | Shadow-cheek ΔE | 4.0 | 4.8 |
  | Hue | 42° | 38° (more terracotta) |

- **Crops:** `fix5_face_3x`, `fix5_portrait_1x`.

### 6. Body flush
- **Method:** an extra soft-disc `over` in `#f08a80` at the round-3 disc positions:
  - elbow points 0.17;
  - crooks 0.10;
  - knuckles 0.17;
  - fingertips 0.24.
- **Shapes:** feathered discs, with the knuckle and fingertip discs slightly larger (7x6 and 6x6).
- **Limits:** skin only, at L* > 55, so ink and creases are untouched. Nothing was added on the flat back of the hand. The cheek and nose flush were not touched.
- **Pixels touched:** 6,986.
- **Measured increase over T7** (mean over the disc cores):

  | Disc | Δa* | ΔL* |
  |---|---|---|
  | Elbows | +3.05 | −2.2 |
  | Crooks | +1.9 | −0.6 |
  | Fingertips | +2.4 | −1.7 |
  | Knuckles | +1.4 | −2.1 |

  For comparison, round 3's own lift was about +1. At 2x the elbows read as a soft warm pink and the tips are pinker. The knuckles stay subtle because they sit between creases.
- **Crops:** `fix6_elbowL/R_2x`, `fix6_handL/R_2x`.

### 7. E2 only: lash flick on his right eye
- **Smudge removed:** the smudgy flick at x 884-888, y 333-337 was rebuilt. Lid skin is interpolated across rows 333-335, and the lid top is redrawn as one clean anti-aliased edge from (882, 335.2) to (892.5, 336.9) in the lid's own ink.
- **New flick:** a clean thin dark stroke from the lid top at (888.8, 336.6) up-left to (885.7, 333.2), tapering from about 1.4 px to about 0.35 px. This matches the shape of E1's flick, one lid-step lower.
- **Pixels touched:** 33, all inside x 882-892, y 332-338.
- **Untouched:** the hair strand at x < 882, the rest of the eye, and the eye geometry.
- **Crops:** `fix7_flickE2_8x` (E2 T7 | E2 T8 | E1 T8 for reference), `fix7_flickE2_14x`, `fix7_eyesE2_4x`.

### 8. Flank shade toward warm peach
- **Coordinates:** the judge's x 1250-1290, y 1110-1140 is background in this image. The salmon shade they describe is the flank planes: image-right x ≈ 1100-1215 and image-left x ≈ 700-800, y 1040-1195. Both were treated.
- **Method:** the weight is the side-plane mask times the shade depth (T5 L* minus T7 L*). Chroma is reduced by up to 15%, with +1.2 L* at full weight. The hue is already about 41°, close to #dc9888's 38.5°, so it was left alone. Tattoos and metal are excluded.
- **Pixels touched:** 13,963.
- **Measured:**

  | Flank | L | Chroma |
  |---|---|---|
  | Right (x 1170-1205, y 1100-1140) | 54.6 → 54.7 | 26.3 → 22.6 |
  | Left (x 712-745) | 71.4 → 72.6 | 30.0 → 25.6 |

  The belly depth is kept.
- **Crops:** `fix8_belly_1x`, `fix8_flankR_3x`, `fix8_flankL_3x`.

## Protections (`work/verify4.json`, T8 vs T7)

| | E1 | E2 |
|---|---|---|
| Pixels changed | 45,653 | 45,686 |
| Bounding box of changes | x 153-1773, y 366-1436 | x 153-1773, y 333-1436 |
| Eye-builder boxes changed | 0 | 33, all inside the fix-7 box; 0 outside it |
| Grey outline | 0 | 0 |
| Background (unchanged-from-T5 dark pixels) | 0 | 0 |
| Clothes, hair and other dark objects (undilated) | 0 | 0 outside the fix-7 box |
| Tattoos | 0 | 0 |
| Navel metal | 0 | 0 |
| Below y 1470 | 0 | 0 |

- **Neutral/non-neutral class flips:** 756. Of these, 735 now match T5's class. They are the restored contour pixels, so this is not a silhouette change.
- **Pixels darker than grey 60 that disagree with T5:** 1,944 in T7, 304 in T8. The rest are the intended eye paint.

## Looked at
- 1x: the full figure (all three side by side), the portrait head, the belly and the upper-body strip.
- 2x: both hands, both elbows and the crooks.
- 3x: face freckles, neck and both flanks.
- 4x: forearm contour, the image-right hand, the belly/hem edge, the wrist/cuff edges, the image-right crook and the E2 eyes.
- 6x: both crook creases and the neck.
- 8x: forearm contour, cheek smudge and flick.
- 14x: flick.

## Notes and judgement calls
- **Neck shade:** at 1x it is now quite faint. Raise `NECK_OP` (0.15) in `build4.py` to bring it back.
- **Elbow creases:** they now sit close to T5's own crook tick. `TICK_OP` (0.22) controls them.
- **Flush:** the knuckle flush is the least visible of the four. The fingertip flush touches the nail-side contour only through anti-aliasing.
- **Fix 1 scope:** it also restored T5 ink along contours that the judge did not list, such as the arm/torso gap, the wrist/cuff edge and finger separations. It used the same rule everywhere, as asked: T5 L* < 60, skin side only.
- **Parameters:** all of them are in the `P` dict at the top of `build4.py`.

---

## Fix round 1 (judge's fix-6 items): flush moved onto skin

The only failure was fix 6. Fixes 1-5, 7 and 8 are unchanged, pixel for pixel.

- **Script:** `r5/build5.py` runs `work/build4.py` unchanged, except for `fix6`. Run it as `build5.py final E1 E2`.
- **Reproducibility check:** the rebuild with the round-4 disc list reproduces the round-4 T8_E1 exactly (0 px differ).
- **Previous images:** the round-4 images are kept as `r5/prev/T8_E1_round4.png` and `r5/prev/T8_E2_round4.png`.
- **Mask:** the skin-only mask is unchanged (skin, arm/hand masks, L* > 55).

### Image-right elbow
- **Move:** the disc moved from (1366,930) to (1331,932). The old centre was on the contour, with 5% skin in its 21x21 core. The new one is 100% skin.
- **Placement:** it sits about 17-18 px inside the outer contour. The image-left disc is 21 px inside. The new disc mirrors the left one's angle (-35 vs 35). It sits about 19 px above the crook tick, as the left does.
- **Opacity is 0.35, not 0.17.** The image-left elbow already carries round 3's disc, which adds +6.5 a* over T5 before round 4. The right elbow never had one, because round 3's centre was also off the arm. Matching "lift over T7" would therefore leave the right side visibly weaker; I tried this and saw it at 2x (`r5/crops/elbtry_2x.png`). So the right disc is calibrated to the left's total over T5.

| Elbow (21x21 core, vs T5) | Δa* | ΔL* | Pixels with a* > +5 |
|---|---|---|---|
| Left | +10.1 | −7.0 | 2,117 |
| Right | +9.7 | −6.6 | 2,105 |

  Measured against T7 (the judge's measure), the lift is +3.7 on the left and +9.6 on the right. That gap is the round-3 disc that only the left side has.

### Knuckles and fingertips: re-centred on the finger skin, off crease lines and ink
- **Knuckles:**
  - Left hand:
    - (252,1304) moved to (251,1298), off the crease.
    - (323,1339) was off the hand. It moved to (303,1334), on the pinky knuckle.
  - Right hand, each moved off the crease onto the knuckle bump:
    - (1612,1306) to (1612,1302);
    - (1652,1310) to (1652,1303);
    - (1692,1320) to (1692,1315);
    - (1722,1333) to (1721,1328).
- **Fingertips:**
  - Left hand:
    - (318,1394) was off the hand. It moved to (309,1390), on the pinky tip.
    - (163,1396) to (162,1394), so the disc lies fully on skin.
    - (272,1420) to (268,1417), so the disc lies fully on skin.
  - Right hand:
    - (1772,1354) was on the nail point. It moved to (1763,1348), on the index tip.
    - (1740,1386) to (1738,1381), so the disc lies fully on skin.
- **Coverage:** every knuckle and tip disc now has 100% skin in its core 7x7.
- **Why the old crease centres measured weak:** fix 1 put T5's colour back along the crease lines. That removed a pink halo that T7 had there, worth −5 to −7 a*. Discs centred on a crease therefore measured weak against T7.
- **Opacity:** set per disc so each one's total over T5 is about the same:
  - knuckles about +7 a*;
  - the pinky knuckle +4.6, because it is already the pinkest skin, at a* about 31;
  - tips about +5.

  Values:
  - (210,1306) and (292,1322) keep 0.17 (totals +11.6 and +7.9).
  - Tip (218,1425) keeps 0.24 (total +6.3).
  - Other knuckles: 0.30-0.38.
  - Other tips: 0.28-0.38.
- **Mean 7x7 lift over T7 (the judge's measure):**

  | | Range |
  |---|---|
  | Knuckles | +3.9 to +6.6 (the left pair kept at +4.0 and +3.2) |
  | Tips | +4.1 to +7.4 |

  The judge's weak right knuckles, now at their new centres:

  | Old centre | New centre | Lift before | Lift now |
  |---|---|---|---|
  | (1652,1310) | (1652,1303) | +0.3 | +6.6 |
  | (1692,1320) | (1692,1315) | +1.3 | +6.0 |
  | (1722,1333) | (1721,1328) | +1.4 | +6.5 |

  Measured at the old crease centres, these spots still read near 0 or negative. That is fix 1's restored crease, which is intended.

### Protections (new T8 vs round-4 T8, both variants)
- **Pixels changed:** 5,353. All of them are inside the old or new disc footprints, and all were skin in round-4 T8.
- **Where:**
  - Bounding box x 155-1772, y 901-1426.
  - Nothing above y 900 or below y 1470.
  - Eye boxes unchanged.
- **E1/E2:** they differ in exactly the same 3,399 px as before.
- **Ink:** no changed pixel has L* ≤ 55. 152 changed pixels have T5 L* between 52 and 60. They are the anti-aliased inner edge of the image-right arm contour, which the disc's feather reaches, just as it does on the left. Their L* moves between −1.8 and +2.7.
- **Contour halos:** T5-ink pixels more than 3 grey levels lighter than T5 below y 500 stay at 1, the same as round 4. At 8x there is no pale sliver along the right elbow contour (`r5/crops/elbR_8x.png`).

### Looked at (`r5/crops`)
- **1x:** `arms_1x` (both elbows now read as matching soft pink discs), `handL_1x`, `full_pair_small`.
- **2x:**
  - `elbows_pair_2x`: left mirrored next to right.
  - `elbows_2x`: round 4 vs now.
  - `handL_2x` and `handR_2x`: the right knuckles now show individual soft pink spots, and all tips are pinker.
- **4x:** `elbR_4x`, `knuR_4x`, `pinkyL_4x`.
- **8x:** `elbR_8x`, `tipR_8x`, `pinkyknu_8x`. All discs are soft, with no seams and no edges on the ink.
