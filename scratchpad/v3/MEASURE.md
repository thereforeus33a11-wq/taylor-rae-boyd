# Display set v3: head level, straight ahead, piercings, front chest (measurements)

Images measured (read only): `fly_closed/final/clothed_front.png` (md5 f1824978...) and `fly_closed/final/clothed_back.png` (md5 98c11659..., the same file the piercing back test used).
Raw numbers: `v3/measure.json`; intermediate files in `v3/raw/`; scripts in `v3/tools/` (`landmarks.py`, `face_outline.py`, `jaw_axis.py`, `neck.py`, `head_silhouette.py`, `tee_front.py`, `consolidate.py`). Line overlays: `v3/look_head_lines.png`, `v3/look_back_lines.png`.
Pixels: 1664 x 2496, x right, y down. Roll sign: **+ = image-right side higher** (his left side higher, so the head is rolled toward his right shoulder). Spend for this step: $0 (no image-model calls).

---

## 1. Front head roll

| Measure | Points used | Roll (deg) |
|---|---|---|
| Pupil line, iris-circle centres (fit to the iris rim) | his R (775.9, 375.5) r 14.0; his L (898.7, 363.4) r 12.6 | **5.59** |
| Pupil line, dark-pupil centroids | (775.5, 379.1), (899.5, 364.0); lids clip the tops, biased | 6.95 (not used) |
| Eye corners, outer | (738, 378.5), (933, 358.5) | **5.86** |
| Eye corners, inner | (802.5, 380.0), (869, 373.5) | **5.58** |
| Eye-opening midpoints | (770.3, 379.3), (901, 366) | **5.79** |
| Brow pair (his R fragment centroid vs his L brow over the mirrored span) | (774.3, 333.4), (900.5, 320.7) | **5.75** |
| Lobe hoops | #9 (732, 449), #7 (960, 429) | **5.01** |
| Vampire bites | (823.2, 471.8), (856.8, 469.0) | **4.83** |
| Mouth corners | (819, 461), (862, 458) | 3.99 (drawn flatter; mouth is being redesigned elsewhere) |
| Face oval: mirror-symmetry axis of the jaw V, y 440-500 / 455-500 | rms 1.2 / 1.1 px (good fit) | **5.2 / 5.5** |
| Face oval: upper cheek outline, y 404-440 | rms 2.4 px (poor fit; the cheeks are drawn nearly upright) | -0.6 (not used) |
| Free ellipse fit to the partial outline | unstable on a partial arc | 13.8 (rejected) |
| Nose-mouth-chin line (nose glint, septum, lip centre, bites, chin tip) | line fit | 5.13 |

**Best value: 5.6 deg** (median of the rigid head features; range 5.2-5.9). The old sheet's 6 deg / 13-14 px holds (iris centres differ by 12.0 px over 122.9 px).
Brow shapes alone can't give the roll: his left brow rises 18.0 deg on its inner part and its tail runs -2.2; the right brow shows only a fragment (-11.6, sloping down toward the nose).

## 2. Turn (yaw)

Reference: the jaw-V mirror axis, x(y) = 843.5 + 0.0928 (y - 450).

| Feature | Offset from that axis (px, + = image-right) |
|---|---|
| Eye midpoint (iris centres) | +1.3 |
| Nose glint (834.4, 413.6) | -5.7 |
| Septum ring centre (838.1, 430.5) | -3.6 |
| Lip centroid (841.1, 459.1) | -3.2 |
| Bites midpoint | -5.4 |
| Chin tip (843, 501) | -5.2 |

- The nose, septum, mouth, bites and chin sit on one line parallel to the roll, 3-6 px (mean 4.6) left of the jaw axis and 6-7 px left of the eye midpoint. The outline itself isn't turned, so this is a drawing offset, but it reads as a turn.
- Cheek half-widths at y 412: 100 from the axis on both sides (99.9 image-left, 102.1 image-right). Measured from the nose glint they are 94 and 108, so the image-right cheek looks wider.
- Ears: his right ear (image-left) is partly hidden by hair (visible about y 380-460), with its outer edge at x 685-688, about 155 px from the axis. His left ear (image-right) is fully visible (top (984, 339), outer edge about x 993-1003), about 166 px from the axis. The 11 px spread agrees in direction, but hair makes its size unreliable.
- **Estimate: about 2.5 deg (1.5-3.5) toward his right (image-left), 4-6 px at the nose/mouth.**

## 3. Gaze

| Eye | Opening (corners) | Iris centre | Place along the opening | Offset toward the nose |
|---|---|---|---|---|
| His right (image-left) | 738 -> 802.5 | (775.9, 375.5) | 0.586 from the outer corner | 5.6 px (row 379: 24 px of white outside, 14 inside) |
| His left (image-right) | 933 -> 869 | (898.7, 363.4) | 0.524 from the outer corner | 1.6 px |

Each eye sits on average 3.6 px toward the nose: the slight convergence the sheet calls canon. The two eyes also share a shift of 2.0 px toward image-right (about 4 deg toward his left), which about cancels the 2.5 deg head turn. **He does look at the viewer.** The "not looking straight ahead" read comes from the roll and from the lower-face offset in section 2, not from the eyes.

## 4. Neck, choker, shoulders, pivot

- **Choker:** ends at x 800 and 898, centre 849. The top edge runs from 505.6 (image-left) to 504.0 (image-right), the bottom from 532.8 to 530.2, and it dips to 519/539 at the centre (dip vertex x 846.4). Slope 1.0-1.7 deg, so it is essentially level.
- **Neck:** the sides above the choker are at x 802-805 and 893-897 and are vertical within 0-2 deg; centre 849. **The neck is not tilted.**
- **Shoulders:** the tops are at y 552 (x 680-700) and 550-551 (x 960-1000), a 0.3 deg slope, so they are level.
- **Body midline:** x 840.5 at the shoulders, 837.5 at the waist, 836.5 at the soles.
- **Head against neck:** the chin and jaw axis are 4-6 px left of the neck centre. Because of the roll, the skull top centre is about 20 px left of the body midline.
- **Pivot: (846, 500),** the chin/neck junction on the jaw axis. The chin tip stays (843, 501) -> (842.9, 500.7).
  - The jaw meets the neck about 4 px higher on the image-left side ((805, 497) -> (805.5, 493.0)) and about 5 px lower on the image-right side ((893, 490) -> (893.7, 494.6)).
  - The neck strip under the jaw is only about 4 px at the chin and 8-13 px under the jaw sides, so a small neck-shadow patch is needed there.
- **After levelling:** the jaw axis is vertical through x 848.4, which is on the neck centre (849).

Front levelling transform: **5.58 deg clockwise on screen about (846, 500)**. The 2x3 affine (old -> new) is in measure.json.

## 5. What moves with the head, what doesn't

| Part | Rule | Where it lands (before -> after) |
|---|---|---|
| Face, eyes, brows, nose, mouth, freckles, moles, blush | rigid with the head | irises (775.9, 375.5) -> (788.3, 369.2) and (898.7, 363.4) -> (911.8, 369.2); nose glint -> (842.9, 412.9); lip centre -> (845.1, 458.8); moles -> (940.2, 399.7) and (940.0, 411.7); catchlight -> (785.6, 367.5) |
| Hair: crown, fringe, top, side wisps, crimson temple lock | rigid | crown spike (885, 71) -> (926.5, 76.8), **42 px right**; widest row (y 260) centre 841.5 -> 864.9, ends 621 -> 645 and 1062 -> 1084 |
| Nape tips behind the jaw (shadowed grey-mauve) | rigid (short hair) | his right (775, 512) -> (774, 505), 7 px up; his left (918, 494) -> (918, 501), 7 px down, so the two sides become about level, which the sheet expects |
| Ears and all ear pieces | rigid | see section 7 for every piece centre |
| Long white-crimson strand | top part rigid, free part re-hung plumb | see below |
| Choker, neck, throat lines, collarbones, mole at (802, 552) | stay | unchanged |
| Hair on the shoulder (only the strand's crimson tip, from about y 550) | stays on the skin | tip (965-968, 595-598) unchanged |

**Long strand now:** it starts at (954.5, 332) and runs down at x 951.5 (y 391), 946.5 (y 451) and 939.5 (y 501). It is crimson from y 515 (white down to the choker top) and lies on the shoulder from about y 550. Over y 340-550 it leans **-5.8 deg** (lower end toward the neck), so it isn't plumb even now. Rotating it with the head would make it -11.4 deg, so it must not rotate with the head.

**After levelling:**
- The visible top part (to about y 390) rotates with the head: (958, 340) -> (973.0, 351.6) and (952.5, 380) -> (963.7, 390.9).
- Below that it must hang plumb. A plumb line from the rotated point at x 964 would run over the levelled lobe hoop #7 (new centre (966.4, 440.4), spanning about x 959-973).
- **So hang it plumb at x 953 +- 2** from where it leaves the side hair (y about 355) down to the shoulder, with a gentle inward bend over y 355-400. At that x it:
  - crosses in front of the levelled cheek edge ((947, 404) -> (955.9, 414.3));
  - passes just inside the lobe hoop (inner edge about 959);
  - clears the levelled jaw by about 15 px at y 445 ((931, 436) -> (936.8, 444.6));
  - stays about 55 px outside the choker end (the sheet now says about 40; it still never touches the neck).
- Keep its 10-12 px width, the white -> crimson change at y 500-515, and the tip curl on the shoulder.
- The strip the strand leaves behind (about 12 x 120 px along the old path) must be refilled: the cheek and jaw outline, skin, ear front edge, nape tips and background.

## 6. Back view

| Measure | Roll (deg; + = image-right higher) |
|---|---|
| Lobe hoops: his left (image-left) (723, 376), his right (image-right) (940, 417) | **-10.7** |
| Ear tops (715, 295), (975, 351) | -12.2 |
| Mid-ear | -10.5 |
| Nape hair tips (by eye) | about -10 |

- In the back view his right is image-right, and his right ear is 41-56 px lower. **The head is rolled toward his right shoulder (the same sense as the front) by about 11 deg, twice the front.**
- **Head against neck:**
  - choker x 763-872, centre 817.5, slope -1.1 deg (level);
  - shoulder tops 536 (x 660) and 531 (x 990), 0.9 deg;
  - body midline 821-827;
  - the head centre (ear midpoint x 846; hair rows x 850-873) sits 30-45 px right of the neck because of the roll.
- **Back levelling:** **11.0 deg counter-clockwise on screen about (818, 466)** (the nape centre at the choker top).
  - Ear midpoint (846, 360) -> (825.3, 356.6), over the neck.
  - Lobe hoops -> (707.6, 395.8) and (928.4, 394.6).
  - The crown spike (845, 67) -> (768.4, 69.2): **77 px left**, so a large background area on the right of the hair has to be filled.
- **Back strand:** x 724 (y 399) to 720 (y 497), crimson from y 507, curling out to (700, 554) on the shoulder; lean -4.1 deg. After levelling, its emergence point under his left lobe hoop moves to about (711-719, 400-456). Hang it plumb at **x 712 +- 4** down to the shoulder, keeping its curl on the shoulder.
- **Consistency flag (not this job):** the back choker is at y 468-499 against 503-539 in the front (35-40 px higher), and the back shoulder tops are about 18 px higher than the front's.

## 7. Piercing recipe (locked, never applied to the shipped pictures)

**What it needs:**
1. The input image.
2. The kept model redraws of 4x canon crops: `piercing_detail/src_model/<tag>_<group>.png`, with `in_<group>.png` and the cached affine `warp_<tag>_<group>.json`. Groups:
   - mouth2 (758, 384)-(922, 512);
   - left2 (880, 280)-(1040, 460);
   - right2 (640, 360)-(800, 500);
   - navel2 (760, 930)-(916, 1040).
3. `tools/views/front.json` (groups, ROIs, guard boxes, stud centres and sizes).
4. `balls.py` for the 4 black beads: procedural studs at d 7.2 (bites) and 7.0 (brow balls), light (-0.50, -0.60, 0.62), glint at 10-11 o'clock, contact shadow lower-right.

For the front there is no model call and no spend.

**Is the shipped front still aligned with the recipe?** Yes for the head:
- the fly_closed front crops, x4 Lanczos, equal `in_mouth2`, `in_left2` and `in_right2` exactly (max diff 0);
- navel2 differs in 636 px at y >= 1010 (the closed waistband) and 0 px inside piece box 10.

So `make_view.py --cfg front.json --in <fly_closed front> --out <v3 path>` runs on the **unlevelled** front as is. The back (md5 98c11659) is the image `clothed_back_test.json` was tested on, so the back ears run the same way with `src_views/back/o1_ears.png`.

**On a levelled front it can't run as is.** The warps, ROIs, guard boxes and stud centres are canon coordinates, and every head piece moves (before -> after; the navel does not move):

| Piece | Before | After |
|---|---|---|
| 1 Septum | (838.4, 430.1) | (845.2, 429.7) |
| 2 Brow ball, top | (920.7, 312.6) | (938.6, 320.8) |
| 2 Brow ball, bottom | (920.7, 326.2) | (937.2, 334.3) |
| 3 Bite, his R | (823.7, 472.3) | (826.5, 470.3) |
| 4 Bite, his L | (857.2, 469.4) | (860.1, 470.6) |
| 5 Helix ball | (1001.4, 360.4) | (1014.2, 376.2) |
| 6 Mid-helix hoop | (996, 387) | (1006.3, 402.1) |
| 7 Lobe hoop, his L | (960, 429) | (966.4, 440.4) |
| 8 Rim hoop, his R | (693, 412) | (702.3, 397.5) |
| 9 Lobe hoop, his R | (732, 449) | (737.5, 438.2) |

**Route:**
1. Run the recipe on the unlevelled front and back first.
2. Level the head with the finished pieces riding in the head layer.
3. Re-stamp the four black beads procedurally at the new centres, so they stay crisp and keep the glint at 10-11 o'clock in picture space.

Alternative: compose the head rotation into each `warp_<tag>_<group>` and transform the ROIs and boxes, so the silver comes straight from the 8x model layer onto the levelled grid in one resample.

**Path cautions:**
- Pass `--in` and `--out` every time: the configs default to inputs in `turnaround/final/` (off limits) and outputs in `piercing_detail/`.
- `measure.py`, `transplant.py` and `check.py` sections A/B read `him/him_front_Apose.png` (an open-fly original). Use v3 copies with those reads removed, and never use `transplant.py` here.

## 8. Chest

**Sides (unchanged in fly_closed; 0 px differ from chest_swell in the chest boxes):**
- Bow perpendicular to the chord: **21.9 px** on his left (fullest at y 693, chord (768, 600)-(662, 835)) and **21.8 px** on his right (fullest at y 666, chord (890, 575)-(985, 812)).
- The flat canon was 9.4 and 8.1, so the swell adds about 13 px. The old bust was 72.
- The fullest point is at 0.38-0.40 of the tee height, which is front **y about 700-705**. It tucks to 7 px by 0.77 of the tee height, which is front y about 784, the pec line.

**Front tee now:**
- **Panel:** 67,362 px for x 690-1002 (86,410 with the sleeves).
- **Neckline:** y 585 at the strap peak (x 750-770), 618 at the midline, 633-655 over his left chest (x 870-990).
- **Hem:** y 831-842 at the centre, 873 at x 960.
- **Chest sides below the sleeves:** 697-983 (y 790), 698-978 (800), 707-972 (810), 709-969 (820).
- **Print:** box (729, 671)-(967, 790), 6,127 px, mean luma 93.
- **Fabric luma** (print masked; his R / mid / his L):

  | Rows | His R | Mid | His L |
  |---|---|---|---|
  | y 640-680 | 21.2 | 21.0 | 21.8 |
  | y 690-740 | 28.6 | 27.8 | 29.6 |
  | y 745-775 | 27.4 | 27.4 | 26.7 |
  | y 785-815 | 15.6 | 19.6 | 16.6 |

- The bright band at y 700-770 is mostly the plum haze of the print: it is as bright at the sternum (x 842: 29.8) as on the pecs (x 770: 35.3, x 915: 32.6).
- The actual pec cue is about +3-5 levels per lobe over the sternum plus a 4-level under-pec dip against the sternum. That is why the front reads flat and the user thinks the swell isn't there.

**How a slim, soft-chested man shows this in a thin black cotton tee (front, key light from above, a touch from image-left).** Targets for the build:
- **Light across each pec:** a soft lit plane on the upper-outer half of each pec, beside and under the letters, centred about (735, 700) and (955, 700), about 110 x 60 px. It is tilted to follow the pec line up to the armpit. Strength **+8 to +12 levels** over the current fabric (21-28 -> about 32-38), with soft cel edges. His right (image-left) is a touch brighter.
- **Soft shadow under each pec:** a crescent 10-14 px tall just below the existing pec line (y 784 at the sternum, 777 at 110 px out, 764 at 140 px out). Strength **-6 to -8 levels** (16-20 -> about 10-12). It lightens to about -3 at the sternum and fades out into the armpit drag folds. Nothing below y about 805: no under-bust, no cleavage.
- **Separation:**
  - a faint lighter rim (+3 to +4) just above the pec line;
  - a faint sternum valley, 20-30 px wide, -2 to -3 levels, y 690-780.
- **Print bends slightly:**
  - letter bottoms over each lobe drop 1.5-2.5 px (following the lower pec curve); the A at the sternum stays;
  - the lower ~20 px of the letters on the under-pec turn compress by about 1 px;
  - the print darkens about 8% in the shadow and brightens about 5% on the lit planes;
  - keep the print's grey and dry-brush texture; the largest move is 3 px (now 1.26).
- **Silhouette:** unchanged (at most 1-2 px out under the sleeves at y 700-760).
- **Never:** a nipple impression or any mark beyond this shading.

## 9. Plan for levelling (short)

**Front, all pixel work, $0 expected:**
1. **Piercings first.** Copy the piercing tools to `v3/tools/piercing/` and point outputs at v3. Run `make_view` with `front.json --in <fly_closed front>` (no model call), and check the stud metrics: glint 9.5-11.5 o'clock, contact negative, no halo.
2. **Split at 4x.**
   - Head layer: hair, face, ears, earrings and nape tips above the jaw/neck cut, plus the strand down to y about 390.
   - Fixed: the free strand below that, neck, choker, shoulders, tee and background.
3. **Rotate** the head layer 5.58 deg clockwise about (846, 500): Lanczos x4 up, cubic rotate, area down; the affine is in measure.json. Also try a one-step Lanczos4 rotate and keep the crisper one. Line-art 10-90% edge width at 4x may grow by at most 0.25 px; liner and line darkness within +3 levels.
4. **Fill.**
   - Background areas the head uncovers: up to about 42 px at the crown. Use a smooth plane fitted per channel to the nearby grey (#B2AFAF), plus matched mottle (sd about 1.9).
   - The jaw/neck junction: the neck shadow strip about 4 px longer on the image-left side and 5 px shorter on the image-right side.
   - The old strand path.
5. **Strand.** Re-hang plumb at x 953 +- 2, from the side hair (y about 355) to the shoulder. Keep the width, the white -> crimson change at y 500-515 and the tip curl on the shoulder. Build it by row-shifting its own pixels (each row keeps its colour) and fill what it uncovers.
6. **Re-stamp tiny crisp details** at their new spots: the four black beads (procedural), the pupil catchlight (785.6, 367.5) and the nose glint (842.9, 412.9). Then compare freckles and moles at 4x.
7. **Checks.**
   - Eye line 0 +- 0.4 deg; jaw axis vertical within 0.5 deg at x 848 +- 2; nape tips level within 4 px.
   - Strand lean 0 +- 0.5 deg from y 400 to 545.
   - Everything outside the head, strand and fill masks byte-identical.
   - No seams, halos, ghosts or doubled strands at 4x and 6x contrast.
   - A blind side-by-side: "upright, looking at me".
8. **Only if the side-by-side still reads turned:** a smooth local shift of +4 px (image-right) on the nose, septum and chin point, peaking at the nose, zero at the eyes and the outline. The mouth job should centre the new mouth on the levelled axis at x about 848. Its current corners land at (822.9, 458.6) and (866.0, 459.8), -1.6 deg, so the redesigned mouth should be level after the transform.

**Back:**
1. Run the ear pieces with `clothed_back_test.json --in <fly_closed back>`.
2. Rotate the head 11.0 deg counter-clockwise about (818, 466).
3. Fill the background (up to about 77 px at the crown, mostly on the right).
4. Re-hang the strand plumb at x 712 +- 4 under his left lobe hoop.
5. Run the same checks.

**Hair silhouette after levelling:** in the front, the hair's widest row centres at about 865, 25 px right of the body midline. That is how his hair is drawn over an upright skull (deep part on his left), so keep it. If a reviewer reads it as lopsided, the only safe fix is outside the face: a small graded shift of the crown spikes above y about 200. Never move the fringe against the eyes.
