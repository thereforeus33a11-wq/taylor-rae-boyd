# Near-front originals: Taylor's chest (study group "Near-front originals")

Scope: 58a6821a (re-uploads bb4be775 and c59e6b45 are byte-identical, same md5) and 6df88b20.
6df88b20 holds two usable views:
- **B**, the main bike panel;
- **S**, the top strip above it (y 0-128), a chest close-up and the most frontal view of the three.

Not used: renders af7a4a11 and 2ce65b02. Of the markups, only 8f87779f was used, for context. cb07da2d was never opened.

All coordinates are raw pixels of the upload (x right, y down). "@333" means the value scaled to our front's head height (1 HH = 333 px).

## 0. What makes them hers, and what ours gets wrong

Measured, worst first:

1. **Each breast is a closed, round ball under the hem.**
   - In every original, the *medial* end of each under-curve climbs up to the hem's lower edge:
     - A: (711,543);
     - B: (609,541) and the far breast (566,543);
     - S: (770,71) and (706,66).
   - Skin of the sternum shows between the two medial ends: 52-56 px @333 in B and S, and 30 px in A, where the yaw compresses it.
   - In our v16, both medial ends stop about 27 px below the hem, at (752,645) and (846,644). The two lower poles therefore read as one band, and no gap reads. Only our *lateral* ends climb to the hem, which is the reverse of the originals.
   - See `sheet_undercurve_profiles_perNS.png`.
2. **The hem rides higher on the breast.**
   - The hem's top ink is 10-19 px @333 below the nipple centre: A 10, S 15, B 19. Ours is 26 px (v16) and 21 px (v14).
   - The nipple bump's lower edge sits 0-8 px above the hem: the bumps sit *on* the hem.
3. **In the frontal view the hem is a straight bridge.**
   - In S, levelled for the 3° roll, the hem is about level at both nipples, with only a 2-4 px dip @333 at the centre. It falls only lateral to the nipples.
   - Ours draws one arch per breast, with an 8 px centre dip.
   - A and B arch over the near breast because they are 3/4 views (and in B her arm is raised). Do not copy that into a front view.
4. **The breast form shows through the taut shirt.**
   - The near breast's medial contour runs as a crisp curve from 19-27 px @333 above the nipple line, down into the hem and on into the under-curve.
   - A narrow grey-lavender crescent, (161-162,165-167,179-182), lies on its shadow side. It is 18-30 px wide @333.
   - Our v16 shirt is flat white. The rejected "slab" was the wrong shape, but the originals do show form: a crescent per breast, not a slab.
5. **The lower pole is drawn differently.** In the originals:
   - the under-curve is a thin (about 1.5-3 px), dark red-brown (42-76,7-21,2-6), tapered line that is lost in one place;
   - a 5-8 px core shadow lies just above it;
   - the deepest point is 5-8 px @333 *medial* of the nipple;
   - the bottom is round: the flat part is 25-27 % of the chord in A and S.

   Ours:
   - neutral black ink (18,11,9);
   - a 10 px dark band above the ink;
   - a flat bottom over about 63 % of the curve, at or lateral of the nipple.
6. **Perky.** The nipple sits at 0.76-0.77 of the breast height above the fold in A and B. Ours is 0.62. The breast top here is a low-confidence reading (§3).
7. **Size is not the main problem.**
   - The near-breast chord in A is 131 px @333; ours is 132.
   - Nipple to fold is 55-77 @333; ours is 71.
   - NS/HH is 0.50-0.57; ours is 0.55.

   The originals read "fuller and rounder" because of points 1, 4, 5 and 6, not because they are wider.

The lead's notes (a)-(c), checked:
- (a) Correct that the hem crosses just under the nipples and the bumps sit just above it.
  - "Ours shows only a thin sliver" is only partly true. Our exposed height (32 @333) is inside the B/S range (28-32). It is A, reclined and seen from below, that shows 55.
  - What ours lacks is the closed round shape and the higher hem. By the ellipse model, ours exposes 23 % of the breast area; A exposes 56 % and B 36 % (low confidence).
- (b) Confirmed: clearly separate, with a gap under the hem, and a straight bridge in the frontal view.
- (c) Confirmed: the shirt is taut with no folds, and the barbells show as bumps right at the hem (§5).

## 1. Panels, crops, pose and normalisers

| | A 58a6821a | B 6df88b20 main | S 6df88b20 top strip |
|---|---|---|---|
| Chest crop (sheets) | x560-960 y430-620 (3x) | x470-760 y455-580 (4x) | x590-965 y0-130 (3x) |
| Pose | Seated, leaning back on her left arm, right hand on head | Riding upright | Chest close-up, nearly frontal |
| Yaw | ~10-20° to image-left (her right) | ~10-20° to image-left | ~0 (hem dip midway between the nipples) |
| Roll of chest | 1-7°, her left up (hem ends 1.2°, shoulders ~7°). Torso twisted: neck V → navel 18°, navel → fly 28° | Centre line 0.6° (neck V (581,476) → navel (584,755)). Shoulders 7.6° and hem 3-9°: her left arm lifts the near breast | ~3°, image right lower |
| Camera | Slightly below, chest reclined → lower pole enlarged, upper slope shortened | Slightly below | Slightly below |
| Near breast | Her left (image right) | Her left (image right) | Both; her right (image left) mostly hidden by hair |
| HH | **335** (335-350) | **275** (269-280) | **380 est.** (350-400) |
| NS (projected) | 170 (0.51 HH) | 138 (0.50 HH) | 216 ± 6 (left nipple x estimated) |

How HH was read (G1 rules). See `sheet_HH_axes.png`.
- **A:**
  - Crown (571,70) and chin (735,362), measured along the head axis (eye midpoint → chin, 29° off vertical; the head is rolled 28° and bowed in 3/4) = 335.
  - Eye-to-chin is 147 px, which gives 350 at G1's eye level of 0.58 HH.
- **B:**
  - Crown (540,76): the hair touches the upper panel edge at y 78-79, so ±4. Chin (537,347). That gives 271.
  - Check: nipple-to-navel is 245 px = 0.90 HH (G1), which gives 272.
  - Check: the hem band (10 px against A's 12) gives 279.
- **S:** no head.
  - Estimated from the hem band (14 against 12 px, giving 391) and from bump size and spacing (347-398).
  - Use S's per-NS numbers first.

Lengths are given raw, per HH, per NS and @333. Every number is in `measurements.json`.

Shoulder width can only be measured in B: outer deltoid to outer deltoid, 333 px = 1.21 HH (±10). In A, the right arm is raised behind her head.

Pose corrections:
- Vertical distances on a single breast are not affected by the roll (cos 7° = 0.993).
- The yaw compresses NS and the gap by 2-6 %, which is stated where it matters.
- A's recline was not corrected numerically, because it cannot be separated from the seated abdominal crunch. A's lower-pole numbers are treated as the upper end.

## 2. Size

| @333 px (raw) | A | B | S | Ours v16 |
|---|---|---|---|---|
| Near breast chord at the hem (medial end → lateral end) | **131** (132) | ≥ 80 (≥ 66; lateral end lost) | ≥ 96 (≥ 110; hidden by hair) | 132 |
| Far breast chord | 97 (98, foreshortened) | 75 (62) | - | - |
| Nipple → medial end | 70 (70) | 50 (41.5) | 69 (79) | 45 (ink end) |
| Nipple → lateral end | 62 (62) | ≥ 30 | ≥ 20 | 39 |
| Breast height, crescent tip → fold (low conf.) | 99 (100) = 0.30 HH | 82 (68) = 0.25 HH | - | 116 = 0.35 HH |
| Nipple → fold | 77 (77) = 0.23 HH = 0.45 NS | 62 (51.5) = 0.19 HH = 0.37 NS | 55 (63) = 0.17 HH = 0.29 NS | 71 = 0.21 HH = 0.39 NS |
| Chest width at the nipple line | ~300 = 0.90 HH | 278 = 0.84 HH | - | 325 = 0.98 HH |
| Rib cage at the fold | ~296 = 0.89 HH | 266 = 0.80 HH | - | 340 = 1.02 HH |

Other size readings:
- Breast width relative to NS: A near 0.78 (yaw widens the medial side); B ≥ 0.48; S ≥ 0.51. Unresolved; see §9.
- Projection cannot be judged from these panels. The far breast bulges 10-17 px raw past the rib line (A, B), which points to a small-to-moderate projection.
- Our torso may be 7-17 % wider than hers at the bust and fold (moderate-low confidence: arms and straps hide the torso sides). This is for the silhouette pass.

## 3. Shape

- **Round, not teardrop.** A short upper pole and a full, round lower pole. The under-curve is a U whose deepest point lies 5-6.5 px raw (5-8 @333) medial of the nipple:
  - A (775,582);
  - B (644,550);
  - S (844,102).
- **Medial closure.** The medial end rises steeply to meet the hem, at about 57° in A, 36° in S and 23° in B (B is small and shallow).
- **Lateral side.**
  - A: closes to the hem at (843,538).
  - B: the line fades out (x 668-676).
  - S: runs on up the side behind the hair.
- **Flat bottom:** 25-27 % of the chord in A and S, and about 54 % in B (only 27 px deep). Ours is about 63 %.
- **Perkiness** (low confidence: the breast top was taken at the crescent tip, the top of the medial contour seen on the shirt; the true top could be higher):
  - the nipple sits at 0.77 (A) and 0.76 (B) of the height above the fold;
  - the upper-pole fraction is 0.23-0.24;
  - ours: 0.62, and 0.38-0.40 (front target and side).
- **Pointing:** mildly outward.
  - In A the nipple sits 4 px lateral of the chord centre.
  - The far nipples sit 27-30 px inside the far silhouette (A, B).
- **Gap at the hem:** A 30 (lower bound, yaw), B 52, S 56 @333; per NS 0.18 / 0.31 / 0.30.
- **Crease depth:**
  - The crease is one ink line with a 5-8 px core shadow above it.
  - A cast shadow (184-191,110-117,82-89) falls on the ribs under the *far* breast only (A, B).
  - No deep groove is drawn.

## 4. Crop top

- **Hem vs nipple:**

  | | Nipple centre → hem top ink | Bump bottom → hem | Hem top as a fraction of nipple → fold |
  |---|---|---|---|
  | A | 10 raw = 0.030 HH = 0.06 NS | 0 px | 13 % |
  | B | 15.5 raw = 0.056 HH = 0.11 NS | 7 px | 30 % |
  | S | 17 raw = 0.045 HH = 0.08 NS | 5 px | 27 % |
  | Ours v16 | 26 = 0.078 HH = 0.14 NS | - | 37 % |

- **Exposed below the hem, at the nipple column:**

  | | Raw | @333 | Fraction of nipple → fold | Fraction of height (low conf.) | Area, ellipse model (low conf.) |
  |---|---|---|---|---|---|
  | A | 55 | 55 | 71 % | 55 % | 56 % |
  | B | 26.5 | 32 | 51 % | 39 % | 36 % |
  | S | 32 | 28 | 51 % | - | - |
  | Ours | - | 32 | 45 % | 28 % | 23 % |

- **Hem path:** see §0.3 and the `hem_path` entry in the JSON.
  - S: straight bridge, centre dip 2.5-5 px raw, falling 4-6 px per 30 px lateral of the nipples.
  - A: flat over the far breast, a V-kink at x 680-685, and an arch over the near breast that peaks at the nipple (+25 px).
  - B: two near-straight runs with a step at x ~575.
- **Band:** 12 px @333 including the ink, in all three panels (11.9 / 12.1 / 12.3). The red fill is 7-9 px, with about 1.5-2 px of dark maroon ink on each edge. Ours is 13.
- **Shirt on the upper bust:**
  - White and taut. No folds.
  - Medial contour plus crescent: A tip (742,478), B tip (630,483). The tips lie 19-27 px @333 above the nipple.
  - Grey-blue form shadow on the far breast's outer side, with bluish reflected light at the silhouette.
  - Grey side wedges.
  - One faint tension streak from the V toward the near breast (B only).
- **Logo:**
  - Entirely above the bumps. Its lower edge sits 0-5 px above the top of the near nipple bump.
  - Its left end is 0-20 px left of the near nipple (A about 0, B about 5, S about 20 raw).
  - In ours, the nipple sits inside the logo box, on the E of DELIVERY: this is the known G7 move.
- **Context:**
  - B: the bottom of the neckline V is only 34 px raw (0.12 HH) above the nipple line. A's is distorted by the pose.
  - Short white sleeves with red cuffs.

## 5. Nipple barbells (K5) on the shirt

- **Count:**
  - Near breast: 3 in every panel (ball, nipple, ball).
  - Far breast: 1 (A); 2 (B), with the nipple ambiguous; S left: 1 ball visible, the rest hidden by hair.
  - Consistent with K5: the curvature hides the far ones.
- **Raw sizes (w × h) and spacing:**

  | | Nipple bump | Balls | Ball centres from the nipple |
  |---|---|---|---|
  | A | 25 × 20 | 15 × 13 and 14 × 12 | −30 / +27 |
  | B | 19 × 17 | 12 × 8.5 and 9 × 10 | −20.5 / +15 |
  | S | 27.5 × 24 | 15.6 × 13.75 and 15 × 15 | −31 / +28 |

- **@333:**
  - nipple bump 23-25 × 20-21;
  - balls 11-15 × 10-13;
  - width ratio 1.6-2.1 (K5 says about 1.7);
  - spacing: medial ball 25-30, lateral ball 18-27, mean ±25. G2 has ±23 with a 22 × 19 nipple and 12 × 10 balls, slightly tight and small.
- **Level:** the balls sit level with the nipple within 0.5-4.5 px. S's outer ball sits 11 px lower, following the curve.
- **Bump bottoms:** 0-8.5 px @333 above the hem top.
- **How they are drawn:**
  - a thin, cool near-black ink arc (21-34,18-28,25-35) round the lower side, open toward the light (upper right);
  - a grey-lavender shadow (166-178,166-173,178-179) in the lower part;
  - a white top;
  - a thin white halo outside the ink.

## 6. Skin and tan under the hem

- **Pale strip, directly under the hem's bottom ink:**
  - The edge is crisp (1-3 px).
  - Width @333: 7-10.5 at the nipple column, and 3.5-5 medially (S: 12 raw at the nipple, 4-5 raw medially). This matches RULES_V15 (9 / 4).
  - Sometimes two-step: very pale, then light tan (B x 660, S x 849).
  - Colour (243-252,191-214,162-187): A (249,208,180), S (246,214,185), B (244,200,168). That is J0's PALE, a little yellower than the PALE_R (248,197,181) the user chose; use PALE_R.
- **Underboob below the strip is TAN**, the same as the ribs and abdomen:
  - typical (226-230,153-164,126-137);
  - lit (239,177,151) at the top of A's near breast.
- **Shading on the lower pole:**
  - core shadow, a 5-8 px band right above the crease: S (200-215,128-150,100-128), A medial (195,122,91), B far (187,106,78);
  - a 1-2 px light line just under the crease, (241-243,182-185,162-164) in S;
  - a cast shadow on the ribs under the far breast (184-191,110-117,82-89).
- **For comparison, ours v16:**
  - pale strip (230,189,160);
  - core band (196,122,95), 10 px wide;
  - ink (18,11,9).

## 7. Ink and shading style

- **Under-curve:**
  - Inked: 1-3 px raw FWHM, dark red-brown.
  - Thinner and lighter than the silhouette outline (2-5 px, near black).
  - Heaviest on the medial-lower and lateral-lower parts.
  - Lost in one place: A at the bottom (x 766-796, L 115-172), B at the lateral end, S-left at the medial end.
- **Crease:** no separate crease line. The under-curve ink is the crease.
- **Cel shadows:**
  - a medial-lower shadow on the near breast (A);
  - a lower shadow on the far breast;
  - the shirt crescents;
  - flat cel steps, no airbrush.
- **Highlights:** no specular spots on the breasts or the underboob. The glossy streaks are on the abdomen and ribs.
- **Sweat:**
  - drops on the abdomen (A, B);
  - S has one drop with a trail running down the sternum gap, at (705, 80-118).

## 8. Other cues that make them read as hers

- **High-set:** the nipple sits close above the hem.
  - In B the neckline V is only 0.12 HH above the nipple line.
  - B's crown → nipple is 1.58 HH, inflated because her head is tipped back. Nipple → navel is 0.89 HH, which is consistent with G1's 1.50 nipple.
- **Wide-set:** NS against chest width is 0.57-0.60 (ours 0.56). Each breast's medial edge sits about 30 px @333 off the midline, which is what opens the gap.
- **Shirt and logo:** the logo sits on the shirt above the near breast, and the barbell row lines the hem.

## 9. Contradictions and confidence

- **Exposure:** A 55 against B 32 and S 28 @333. A is reclined and seen from below. Use the B/S end for a front view, and keep the shape closed and round.
- **Hem path:** A and B arch over the near breast; S is straight. S is the frontal case.
- **Width relative to NS:** A 0.78 against lower bounds of 0.48-0.51 in B and S. fix16 MEASURE.md cites 0.82-0.90 from the standing pages (another study group). Not resolved by these panels.
- **Gap:** A 30 (yaw lower bound) against B 52 and S 56 @333.
- **Nipple → hem top:** A 10, S 15, B 19 @333 (in B, the arm lifts the near breast).
- **Upper pole:** the crescent-tip reading (0.23-0.24) against our side view (0.40). The tip may sit below the true top, and the low camera shortens the upper slope. Low confidence. Pass to the profile and standing groups.
- **fix16 MEASURE.md** gave the hem top as about 5 px under the nipple and the underside as about 61 % of nipple → fold. This study finds 10-19 px @333 and 51-71 %. Same direction; different landmark or scale.
- **K5:** the originals' ±25 (18-30) and 23-25 × 20-21 bumps against G2's ±23 and 22 × 19.

Confidence:
- **High:** hem band, bump count, size and spacing, bumps on the hem, medial closure and gap (B, S), colours, ink style.
- **Medium:** HH_A, HH_B, the nipple → hem distance, exposure, the straight bridge (one frontal panel, S).
- **Low:** breast top and upper pole, S's HH, torso width, projection.

## 10. Suggested front targets (our frame: HH 333, nipples (709,579) and (891,579), NS 182)

These are a proposal for the lead, derived from §§2-7. They are not applied.
- **Hem:**
  - top ink 589-598 (suggested 593), bottom about 605, band 12 px;
  - a straight bridge between the nipples, centre dip ≤ 4 px, falling only lateral to the nipples.
- **Fold at the nipple column:** 640-651. That gives an exposure of 35-46 px (57-64 % of nipple → fold).
- **Under-curve:**
  - a round U, deepest 5-8 px medial of each nipple;
  - each medial end climbs to the hem's bottom edge about 62-65 px medial of the nipple (x ~771-774 and ~826-829), leaving a 52-58 px sternum gap;
  - the lateral end about 65 px lateral of the nipple (A only);
  - thin red-brown tapered ink, lost in one place;
  - a 5-8 px core shadow above it and a 1-2 px light line below it.
- **Pale strip:** 9 px at the nipples, 4 px medially, crisp. The underboob is TAN.
- **Shirt:** each breast's medial contour shows through from about 20-27 px above the nipple line, with a narrow grey-lavender crescent. No slab.
- **K5:** nipple bump about 24 × 20, balls about 14 × 12 at ±25 (23-28), bump bottoms 0-8 px above the hem top.
- **Logo:** fully above the bumps (lower edge 0-5 px above the nipple-bump top), its left end at or a little left of her left nipple.

## 11. Files

All files are in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_near_front/`.

- `sheet_A_58a6821a.png`: A, 3x, with the hem, nipples, under-curves, crescent, dimensions and colour swatches.
- `sheet_B_6df88b20.png`: B, 4x, same content.
- `sheet_S_6df88b20_strip.png`: S, 3x, same content.
- `sheet_HH_axes.png`: crown, chin, head axis, eye line, torso axis, nipples and navel for A and B, and B's shoulders.
- `sheet_cmp_ours_vs_originals_HH333.png`: ours v16 and v14 against A, B and S at HH 333, aligned on the nipple, with level lines.
- `sheet_undercurve_profiles_perNS.png`: the under-curve shapes overlaid in NS units (A, B, S, ours v16).
- `measurements.json`: every number, with method, ranges, targets and contradictions.
- `tools/`: `data.py` (all landmarks), `compute.py`, `finalize.py` and the sheet scripts.
- `work/`: the gridded zooms used for the readings.
