# Chest study: three-quarter originals

This is the fix17 chest study for the group "Three-quarter originals". Only the user's originals were used as truth. The renders af7a4a11 and 2ce65b02 and the feedback markups were not used. 8f87779f was opened once, only to see what the user circled. cb07da2d was never opened.

All files are in `taylor/fix17/chest_study/study_three_quarter/` (full path: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_three_quarter/`).

## 0. Summary for the lead

1. **This group has only two independent drawings, not three.**
   - 0d02bfb4 is a pixel-identical crop of the 9a2d88df top-right panel. It sits at page x + 1374, and after alignment the mean difference is 1.8 grey levels, which is JPEG noise.
   - 05b4bed0 is a textless, smoothed, lower-resolution copy of the same drawing.
   - So the two sources are **A** (the 9a2d88df standing panel) and **B** (7570699c, the high-resolution copy of the 33a7fbe2 middle panel).
2. **A is only a gentle three-quarter view.**
   - The bust is turned about **18° (range 12-25°)** toward her right. Her right breast (image-left) is the far one. The head turns the other way.
   - She also leans 25° in the picture plane.
   - **B is a frontal bust** (turn 0 ± 4°), cut off by hair at the edges.
   - No panel in this group shows a true profile. The profile numbers below are estimates.
3. **Lead's point (a), the hem rides high: verified.**
   - The hem's top ink edge is 18-28 px below the nipple centre (0.044-0.069 HH).
   - Measured as a fraction of the nipple-to-crease distance, all three measurable breasts agree on **28-29 %**.
   - The barbell bumps sit 4-15 px above the hem.
   - Below the hem, **51-63 % of the nipple-to-crease distance** shows as a full round U.
4. **Lead's point (b): partly verified.**
   - Verified: the breasts are clearly separate, round and perky, and the hem is a straight bridge.
   - Not supported: "fuller" in width. Each visible breast is **narrower** than ours (lune chord 100-125 px at our scale, v14 133). The fullness is in the round lower pole and the projection.
   - The gap at the hem is **53-59 px at our scale; v14's is 20-28 px**.
5. **Lead's point (c): verified.** The shirt is taut and plain, with three separate bumps per breast just above the hem. G2 = B agrees with the measured sizes.
6. **v14's levels are not what is wrong.**
   - At our scale, v14 puts the hem top 21 px and the hem bottom 34 px below the nipple, the crease 66 px below and the exposed skin at 32 px. All four are inside or next to the originals' ranges.
   - The mismatch is elsewhere:
     - the medial extent (the gap);
     - mounds that are too wide;
     - the lune's shape and ink: a bold U with an inked, steep medial side in the originals, against a faint 1 px crease and no medial contour in v14;
     - the hem's fall at the sides: v14 drops 20 px within 40 px lateral of the nipple, the originals 7-10;
     - the missing bumps;
     - the flat shading.

## 1. Sources, frames and method

| id | what | used as |
|---|---|---|
| 9a2d88df (= 52eda1e5, c7f59bf5, d177380e, same md5) | page 2459x4322; standing panel top right | **A**, primary |
| 0d02bfb4 (1084x1644) | the same panel, pixel-identical (page = 0d02 + (1374, 0)) | not independent; not measured separately |
| 05b4bed0 | textless, smoothed copy of the same page | not independent |
| 7570699c (1584x831) | 33a7fbe2 middle panel at higher resolution | **B** |

**Frames.**
- **A** is measured in the **R25 frame**: the page rotated 25° counter-clockwise about page (1880, 800) (`PIL Image.rotate(25, center=(1880,800))`, then x' = 1880 + dx·cos25 + dy·sin25, y' = 800 − dx·sin25 + dy·cos25).
  - Why 25°: the nipple line reads 22°, the hem's outer ends 26.6°, and at 25° the hem's flat parts over both breasts read level (794-795).
  - `work/rotgrid.py` converts between the page and R25.
- **B** is measured in file pixels. Its bust tilt (2.3°, right side lower) is corrected only where noted.

**Normalisers.**
- **HH** (crown to chin, G1 landmark definitions):
  - A: 404 px, from crown (2093, 224) to chin (2025, 623) on the page, Euclidean. The projection on the head axis is 403.7.
  - B: 410 px, crown 72 and chin 482, re-checked on 3x crops; G1 had 73 and 483.
  - Eye-to-chin is 170 (A) and 165 (B), so the two heads are drawn within about 3 % of the same scale.
- **IN** (nipple to nipple):
  - A: 258, projected, between bump centres (1717, 765) and (1975, 752) in R25.
  - B: 219 ± 7. The right nipple is at x 849.4, measured. The left nipple is under hair; x 630 is inferred from the visible inner ball at 660 plus the right breast's 31 px ball spacing. The left lowest crease point at 638 agrees within 8 px.
- **Torso width:** B 400, which is 2 × (right edge 940 − midline 740) at y 750-770; the left edge is hidden. In A it is ≥ 340 only, because the near flank is behind the bag.
- **Shoulder width:** B 493 (outer sleeve to outer sleeve at y 580: puffed sleeves in a shrug, low confidence). Not measurable in A, where her right shoulder is inside the raised arm.
- "at 333" = rescaled to our front scale (1 HH = 333 px).

**Method.**
- **Landmarks** were read on grid crops at 2-8x, in `work/`.
- **Hem edges** were auto-traced per column (`work/trace.py`): the red run plus its dark outer ink. Results are in `work/trace_A.json` and `work/trace_B.json`.
- **Under-curves:**
  - Auto-traced where the ink is darker than L 75.
  - Filled in by hand on 4x crops where the ink is thin, and cross-checked against the column profiles in `work/profiles.txt`.
- **Colours** are box medians (`work/sample.py` → `work/colours.json`). A is sampled with a nearest-neighbour rotation so that no colours are interpolated.
- **Sheets** are made by `work/make_sheets.py` and `work/make_schematic.py`; the JSON by `work/make_json.py`.
- **Reading error:** ±2 px on inked landmarks and ±5-10 px where a point is hidden or uninked (stated per value).

## 2. Turn angle and view

### A: about 18° (range 12-25°)

The torso faces toward her right, and the head is turned toward her left. The in-plane lean is 25°.

| estimator | reading | result |
|---|---|---|
| Nipple offsets from the bust midline (1868) | far 151, near 108 → P·sin t = 21.5 px | 15-24°, if the nipple projects 0.13-0.21 HH in front of the sternum |
| Lowest crease points vs nipples | shifted 18-20 px toward the near side (in frontal B they sit under the nipples) | 12-18° |
| Navel between the waist flanks (R25 y 940: 1760 / 1995; linea alba ~1855) | navel off-centre toward the far side | ~15° |
| Barbell spacing, far/near = 19.5/31.5 | foreshortened far breast | 26-41°; not used: ±3 px reading error per gap, and the nipples' outward angle is unknown |
| V-neck tip | 34 px to her left of the bust midline | not used: B, whose bust is frontal, shows the same offset (40 px) |

- **Far / near check.** Her right breast (image-left) is far: its apex forms the silhouette and its bump row is foreshortened. Her left breast is near: it is seen almost face-on, with the nipple at 49 % of its lune chord.
- **Bust midline (R25 x 1868 ± 8)** comes from three cues: the centre of the gap between the under-curves, the hem's centre dip (1846-1858) and the sternum line (1865-1875).
- **Camera:** about chest height or a little below. The under-curve reads deeper than in B (exposed 0.13 HH against 0.08).

### B: the bust is frontal (0 ± 4°)

- The inner balls (660 / 818.6) are symmetric about 739.3.
- The lowest crease points (638 / 844) are symmetric about 741.
- The hem's dip apex is at 740.
- **Caveat:** the face centre (786), chin (788) and shoulder centre (~807) sit 46-67 px to her left of the bust midline. The upper torso may be turned or shifted while the bust is drawn frontal. Do not use the neckline or face to place the bust midline in these originals.
- **Camera:** the framing is centred on the head. The shallow lune (0.078 HH exposed) means the bust is seen from level or slightly above, or that the shrug lifts it. The two causes cannot be separated.

## 3. Measurements

Format: px / HH / IN, then [at 333]. A values are in R25 px, B values in file px.

### 3.1 Breast size

| measure | A near (her left) | A far (her right) | B right (her left) | method |
|---|---|---|---|---|
| Visible lune chord at the hem | 152 / 0.376 / 0.59 [125] | ~134 / 0.33 / 0.52 [111], low confidence | 125 ± 8 / 0.305 / 0.57 [102] | medial end to lateral end where the under-curve meets the hem bottom; a **lower bound** of breast width (the widest part is under the shirt) |
| Nipple to crease (lower pole) | 95 / 0.235 / 0.37 [78] | 86 / 0.213 / 0.33 [71] | 63 / 0.154 / 0.29 [51] | vertical, from the bump centre to the lowest crease ink |
| Breast height (bulge start to fold) | n/a | 126 ± 12 / 0.31 [104] | n/a | far silhouette only; the top is a soft bulge start at R25 y ~725; **low confidence** |
| Nipple offset from the bust midline | 108 (turned) | 151 (turned) | 110 / 0.268 / 0.50 [89]; 0.55 of the torso half-width | |
| Medial end from the midline | 32 / 0.079 [26] | ~33 (uninked) | 35 / 0.085 [28]; left side 37 | |
| Lateral end from the midline | 184 (projected, turned) | n/a | 160 ± 7 / 0.39 [130]; 0.80 of the torso half-width | |
| Projection (nipple in front of the chest) | | | | **0.13-0.21 HH [43-70]**, mid ~0.165 [55]; from the turn model, and from the far-silhouette protrusion of 24-32 px beyond the flank at ~18°; low-medium confidence |

B's ratios against its other normalisers:
- nipple spacing / torso width: 0.55;
- lune chord / torso width: 0.31;
- gap / torso width: 0.18;
- against the shoulder width (493): IN 0.44, chord 0.25, gap 0.15.

### 3.2 Shape

- **Round U lune, not a teardrop.**
  - Depth below the chord divided by half the chord: A near 0.51, B 0.38.
  - The lowest point lies 63 % (A) and 55 % (B) along the chord from the medial end.
  - In frontal B the lowest point sits **directly under the nipple** (−5 px; the left side +8). In A it is shifted 18-20 px by the turn.
- **Steep medial side.** For the first ~10 px below the hem, the medial contour drops at 43-50° below horizontal in A and 59° in B. It then sweeps into a round bottom.
  - The lateral side rises at 45-56° to meet the hem (A near). In B it is under hair.
- **Perky.**
  - The far silhouette puts the nipple at about 67 % of the height from the bottom (upper-pole fraction 0.33, range 0.29-0.38; low confidence).
  - The apex, the most projecting point, is at nipple level.
  - The upper slope is nearly straight: 41 px out over 60 px down, 34° from vertical in R25.
  - The lower pole is full and convex. It tucks back 25-32 px over the 49 px from the hem end to the fold.
- **Pointing.** In B the nipple is at 59 % of the chord from the medial end, slightly lateral of the lune's centre, so the breasts point slightly outward. In A's near breast it is at 49 %, because that breast faces the camera.
- **Gap.**
  - At the hem: **A 65 ± 10 px (0.16 HH, 0.25 IN) [54]; B 72 ± 6 (0.176 HH, 0.33 IN) [58.5]**.
  - Below the hem the gap opens fast:
    - B: 119 px apart 13 px below the hem, ~160 px at 23 px;
    - A: ~80 px at 15 px below, ~146 px at 35 px.
  - The space between the breasts is an inverted U, not a cleavage line.
- **Crease depth.** Below the crease ink there is no strong cast shadow, only a 2-3 px warm halo.
  - In B the rib skin below the crease is slightly *lighter* than the underside of the breast: #F1B198 against #E4A188.
  - So the depth reads from the ink line plus the core shadow above it.

### 3.3 Crop top

| measure | A near | A far | B right | method |
|---|---|---|---|---|
| Hem top below the nipple centre | 28 / 0.069 / 0.11 [23] | 24 / 0.059 [20] | 18 / 0.044 / 0.08 [15] | upper outer ink edge in the nipple's column |
| ... as a fraction of nipple-to-crease | 0.29 | 0.28 | 0.29 | **the most consistent number in the group** |
| Hem bottom below the nipple | 43 / 0.106 [35] | 37 / 0.092 [30] | 32 / 0.078 [26] | lower outer ink edge |
| ... as a fraction of nipple-to-crease | 0.45 | 0.43 | 0.51 | |
| Exposed below the hem (hem bottom ink to the top of the crease ink, at the lowest point) | 51 / 0.126 / 0.20 [42] | 54 / 0.134 [44] | 32 / 0.078 / 0.15 [26]; left side 30 | |
| ... as a fraction of nipple-to-crease | 0.54 | 0.63 | 0.51 | |
| ... as a fraction of breast height | n/a | 0.43 (0.39-0.47), low confidence | n/a | |
| Band thickness, outer ink to outer ink | 14-15 / 0.036 [12] | same | 13-14 / 0.033 [11] | red core 10-11 px |
| Centre V-dip of the hem | 11 / 0.027 [9] | | 5 / 0.012 [4], after the tilt correction | |

- **Exposed area fraction:** not judgeable. The breast's upper outline is hidden under the shirt in both panels.
- **Hem path.** The hem is a straight bridge across the bust:
  - flat over each breast (A 794-796; B 734 right and 726 left before the tilt correction);
  - a small V-dip at the sternum;
  - from there it falls toward the sides as it wraps the torso. Within 40 px [at 333] lateral of the nipple it falls 7-10 px; by the side seam it has fallen ~17 px [at 333]. A near: 795 → 816 over 60 px; B: 734 → 754 over 120 px.
  - It does **not** arch round each breast.
  - It is highest at or a little medial of the nipple column (A at the nipple; B 38-72 px medial of it).
- **Shirt over the upper bust.**
  - Taut, plain white, no drag lines or folds.
  - In A, a lavender-grey form shadow (#A8AEBC) lies on the far breast's upper-outer side, and a grey wedge lies on the near breast's medial side where the fabric bridges the gap.
  - In B, only grey side wedges.
  - At the far silhouette in A, the hem's end sits 6-9 px inside the apex line: the shirt is pulled under the apex a little, not hanging straight down from it.
- **Logo.** JIM'S DELIVERY sits on her LEFT breast's upper-lateral quadrant.
  - Its bottom edge is right at the top of the nipple bump: 3-4 px above it in B, touching in A.
  - Its medial edge is at the nipple x (A) or 22 px medial of it (B).
  - The logo sits above the bumps, not on top of the nipple. This is useful for the G7 logo move.
- **Neckline and sleeves.** The red-trimmed V-neck's tip is 0.17 HH above the nipple line (B: 632 against 706). Both panels draw it 34-40 px to her left of the bust midline. The sleeves are short and white with a red band.

### 3.4 Nipple barbells (K5)

- **Three separate bumps per breast** (ball, nipple, ball) wherever visible.
- **Nipple bump size:** A near 35 × 24 px [29 × 20]; B 27.5 × 25 [22 × 20]; A far 20 × 21 (foreshortened, on the silhouette).
- **Ball size:** A 12-14 [10-11.5]; B 15-15.6 [12-12.7].
- **Ball-centre offsets from the nipple:**
  - A near −29 / +30;
  - B −31 / +27, and the left inner ball at −30 from the inferred nipple;
  - A far −14 (on the silhouette, foreshortened) / +27;
  - at 333: about ±23-25.
- **The balls sit lower than the nipple centre:** A by 6-7 px, B by 3 and 11 px (the outer ball follows the curve of the breast).
- **Gaps between bumps:** 5-10 px; the bumps never touch.
- **Bump bottom to hem top:** A 12-15 px, B 4-6 px.
- **Rendering:**
  - A: ink arcs only (open brackets) on the white shirt.
  - B: an ink arc on one side and the bottom, a grey shadow fill lower right, a white highlight upper left and a thin white halo.
- **G2 = B** (nipple bumps 22 × 19, balls 12 × 10, ±23 at 333) matches B exactly and is inside A's range.

### 3.5 Skin and tan on the exposed underside

- **Tone.** The exposed underboob is in the same tan family as the abdomen, not pale.
  - Abdomen: A #D89E83; sternum gap: A #D79D82, B #E7A88E.
  - Underboob mid-tones: A #D1977C / #E7B096 (light blob); B #ECAD94 / #E4A188.
- **Pale band under the hem.** A 9-10 px very light band hugs the hem on each breast, and on B's torso side too, but is only 1-3 px across the sternum gap.
  - Colours: A near #F3DECA, A far #F6E4D4, B #F4CEB3 fading to (239, 181, 160).
  - It reads as a tan strip plus sheen. Its width matches RULES_V15's crop strip (9 px on the breasts, 4 between).
  - A's value is near the gloss-highlight value, so part of it is sheen.
- **Vertical tone sequence**, A near at R25 x 1975, from the hem down:
  1. hem ink 794-795;
  2. pale band 797-804;
  3. mid tone 805-815 (219, 162, 137);
  4. light blob 816-833 (233, 177, 151);
  5. core shadow darkening over 834-843 to (178, 135, 116);
  6. crease ink 844-846 (94, 61, 54);
  7. a 2 px warm halo;
  8. rib skin (214, 155, 125).
- **Vertical tone sequence**, B at x 820:
  1. hem ink 732-734;
  2. pale band 736-740;
  3. 741-745 (239, 181, 160);
  4. mid 746-763 (226, 164, 138);
  5. 1 px of light at 764;
  6. crease ink 765-766 (51, 4, 3);
  7. rib skin (228, 167, 144).
- **Crease shadow:** the ink plus a core-shadow gradient above it. No cast-shadow band below it.
- All swatches with their boxes: `sheet5_colours.png` and `measurements.json` → `metrics.5_skin_and_tan.colours`.

### 3.6 Ink and shading

- **Crease ink:**
  - A: dark brown, darkest (73, 37, 37), 2-4 px wide [1.6-3.3 at 333]. Three tapered strokes: medial side, bottom (thickest) and lateral, with short breaks between them.
  - B: near-black red-brown, darkest (42, 7, 6), 2 px, one continuous stroke tapering to 1 px at the medial end.
- **Medial contour:** inked in both (A 1.5-3 px, brown; B 1-2 px), steep where it leaves the hem. This line is what makes each breast read as a separate globe.
- **Far-breast silhouette (A):** a bold black outer contour, 5-7 px. Its medial under-curve is **not** inked; only a shading edge shows it.
- **Cel shading:**
  - the upper middle of the lune is lit, with a soft-edged light oval (A near #E7B096, about 45 × 18 px);
  - the medial and lower zone is darker (A #C88C71 / #CA9177);
  - a core-shadow gradient runs into the crease;
  - there is no hard cast shadow below the crease.
- **Highlights:** glossy cream streaks directly under the hem (A far breast #F6E4D4) and the pale band.
- **Sweat:** sweat trails start under the hem in the sternum gap and run down (A R25 x 1880-1890; B a drop at 705, 783).

### 3.7 What else makes them hers

- **Level.**
  - B: crown to nipple 1.54 HH; chin to nipple 0.55 HH; crown to hem bottom 1.62 HH; crown to crease 1.70 HH.
  - A: nipple to navel 0.92 HH along the torso. The G1 targets give 0.90, so this matches.
  - A: crown to nipple, Euclidean, is 1.45-1.46 HH, but A's head is tilted ~19° against the torso. Use B and G1 (1.50-1.54) for levels.
- **Spacing.** The nipples are wide-set at 0.55 of the torso half-width (B), the same as our front. The breasts themselves are **compact**, and their medial edges stop 0.08 HH from the midline. That leaves a clear gap and a visible strip of sternum skin under the bridging hem.
- **The bust sits to her right of the neckline** in both panels: 34-40 px from the V tip. This is a pose or drawing habit. For a straight front, centre the bust under the neck and keep the bust's own proportions.

## 4. What a true front and a true profile would show (at 333 px HH)

`sheet6_predicted_front_profile.png` is a schematic of these numbers. Mid values come first; ranges are in brackets.

**True front** (spacing from B, depth from A and B; medium confidence):
- **Placement:**
  - nipples ±89 from the midline;
  - the under-curves' medial ends ±26-29 on the hem bottom, so the **gap is 53-59**;
  - the lateral ends at about ±130;
  - the visible lune chord 100-125.
- **Hem:** top at the nipple +19 (15-23) and bottom at +30 (26-35); band 11-12; centre dip 4-9. It is flat over the breasts and falls 7-10 px within 40 px lateral of the nipple.
- **Crease:** lowest point under the nipple at +64 (51-78); exposed 26-43, about 50-55 % of nipple-to-crease. It is an inked U with a steep medial side.
- **Bumps:** the nipple bump 22-29 × 20 and the balls 10-13, with centres at ±23-25; the balls are 2-9 px lower. The bump bottoms sit 3-12 px above the hem top.
- **Logo:** its bottom at the top of her left nipple bump.

**True profile** (low-medium confidence; no profile original in this group):
- **Shape:** the apex is at the nipple, 1.50-1.54 HH below the crown. The upper slope starts about 33-50 above the nipple and is nearly straight.
- **Size:** the lower pole is 70-78 from the nipple to the fold, and the projection is 43-70 (mid 55).
- **Hem:** its top sits 13-23 below the apex. Its front end is 5-7 behind the apex line, and the band runs back and slightly down.
- **Below the hem:** the bare lower pole shows as a full convex curve 42-44 tall, tucking back to the fold.
- **Our her-left side** has a projection of 43, nipple-to-fold of 70 and the hem top at +24. All three are inside the ranges, but the projection is at the bottom of its range. A modest increase to about 50-57 would fit both panels.

## 5. Comparison with v14 (orientation only, not a target)

See `sheet4_common_scale_vs_v14.png`. All values are at 333, nipple-aligned.

| at 333 | A near | B right | v14 front |
|---|---|---|---|
| Nipple from the midline | 88 (turned) | 89 | 92 |
| Hem top / bottom below the nipple | 23 / 35 | 15 / 25 | 21 / 34 |
| Lowest crease below the nipple | 78 | 51 | 66 |
| Exposed | 43 | 26 | 32 (9 of it the cream strip) |
| Medial end from the midline (gap = 2x) | 26 | 28 | **10-26** |
| Lune chord | 125 (turned) | 102 | **133** |
| Hem fall within 40 px lateral of the nipple | 7 | 10 | **20** |
| Centre dip | 9 | 4 | 7 |
| Crease ink | 2-3 px bold U | 2 px bold U | **~1 px faint, no medial contour** |
| Bumps | 3 | 3 | **none** |

## 6. Contradictions and caveats

1. **Width relative to the head.** A's projected nipple spacing is 0.64 HH, and the true value is ≥ 0.64-0.67 after the turn. B's is 0.53 HH. A's lune chord is 0.38 HH against B's 0.30.
   - Both heads measure 404-410 px with the same eye-to-chin distance.
   - So the artist drew A's bust about 20 % wider relative to the head.
   - For a front, use B for spacing. A is an upper bound.
2. **Depth.** A shows 0.13 HH exposed and a lower pole of 0.21-0.24 HH; B shows 0.08 and 0.15. Camera height and B's shrug may explain part of the difference; the two cannot be separated. The hem-top fraction (0.28-0.29 of nipple-to-crease) agrees in all three breasts, so transfer the hem level as that fraction.
3. **The neckline and head are off the bust midline** in both panels, by 34-40 px (V tip) and 46-67 px (B's face and shoulders). The bust's own landmarks (balls, low points, hem dip) agree with each other within 2 px, so they define the midline.
4. **fix16 MEASURE.md** said each OG breast is 0.82-0.90 of the nipple spacing. In this group the visible lune chord is 0.57-0.59 of it. These are different measures: the full breast width is hidden under the shirt. The visible lune chord is what the reader sees.
5. **The barbell spacing ratio** suggests a 26-41° turn for A; every other cue gives 12-25°. The spacing is too noisy to use.
6. **Occlusion:**
   - In A, the near breast's lateral half above the hem and the near flank are hidden, and the far medial under-curve is uninked (±10 px).
   - In B, the left nipple, the outer ball and the left breast's lateral end are under hair. The right breast's lateral end (877-905) is under a hair strand (±7-8 px).
   - B's panel is cut at y ~805.

## 7. Confidence

| item | confidence |
|---|---|
| Hem levels, band, dip, lateral fall | **high** (auto-traced; consistent across three breasts) |
| Exposed depth, lower pole, lune shape | **high** within each panel; panel-to-panel spread is real (contradiction 2) |
| Gap, medial ends, midline | **high** in B, medium in A |
| Nipple spacing | medium (B's left nipple inferred; A turned) |
| Bumps | **high** in B and on A's near breast |
| Colours, ink | **high** (sampled) |
| Turn angle A | medium (12-25°) |
| Breast height, upper pole, projection, profile | **low-medium** |

## 8. Files

- `STUDY.md`: this report.
- `measurements.json`: every number, landmark polyline, normaliser, method, colour, prediction and contradiction.
- `sheet1_A_context.png`: the A panel as drawn and rotated, with the landmarks (HH, midline, V tip, navel), a top-down sketch of the turn, and the turn evidence.
- `sheet2_A_bust_annotated.png`: A's bust in R25, raw and annotated: hem edges, under-curves, far silhouette, bumps, midline, gap and measurement lines.
- `sheet3_7570699c_bust_annotated.png`: B's bust, raw and annotated, with the same layers.
- `sheet4_common_scale_vs_v14.png`: A near, B right and v14 at 333 px HH, nipple-aligned, with level lines and a table.
- `sheet5_colours.png`: the colour swatches, with RGB, hex and box.
- `sheet6_predicted_front_profile.png`: schematic of the predicted true front and true profile, with ranges.
- `work/`: the scripts (`grid.py`, `rotgrid.py`, `trace.py`, `sample.py`, `data.py`, `make_sheets.py`, `make_schematic.py`, `make_json.py`), the traces (`trace_A.json`, `trace_B.json`), `colours.json`, `profiles.txt`, `landmarks.json`, and the zoom crops read for every number.
