# Chest study: other originals (from below, bike, lying)

This is the fix17 chest study for the group "Other originals". It used only the user's originals as truth:
- The renders af7a4a11 and 2ce65b02 were not used.
- No feedback markup was needed.
- cb07da2d was never opened.

All coordinates are raw pixels of the named upload (x right, y down). "@333" means rescaled to our front's scale (1 HH = 333 px). "NF" is the nipple-to-fold distance: from the nipple-bump centre to the under-curve ink, in the nipple's column. "Band" is the hem band, measured from outer ink to outer ink.

Folder: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_other_angles/`

## 0. Summary for the lead

1. **This group contains only one new drawing.** It is R = 12798f63. Every other chest panel in the group is a copy of a drawing that another group already measured. This was checked by registration (normalised cross-correlation, NCC) and by md5 (§1, `sheet_P_provenance_and_HH_check.png`).
   - **33a7fbe2** contains three copies:
     - the rub panel is R (scale 0.5225, NCC 0.88);
     - the shrug panel is 7570699c (0.5205, 0.956), which is also the near-front group's "S": 6df88b20's top strip is 7570699c at y+667, NCC 0.997;
     - the bike panel is 6df88b20 (0.522, 0.955).
   - **f0e82b9e's sitting panel** is 58a6821a (NCC 0.95). It is a smoothed upscale, about 1.55x: the bump ink arcs are gone and the edges have colour fringes. Use 58a6821a for any ink or bump detail.
   - **05b4bed0's top-right panel** is 0d02bfb4 = the 9a2d88df top-right panel (0.649, NCC 0.964). It is smoothed and has a different face.
   - **No usable bust:** f0e82b9e's scream panel (the bust is behind the lettering), and every other panel in these pages.
   - Across all the originals there are **5 independent chest drawings**: A 58a6821a, B 6df88b20, S 7570699c, TR 9a2d88df, and R 12798f63.
2. **The HH for S is now measured, not estimated.**
   - On the 33a7fbe2 page, the shrug panel's head measures 215 px from crown to chin, or 208 px from eye to chin ÷ 0.42.
   - In 7570699c / S pixels that is **400-414**, which agrees with the three-quarter group's 410.
   - The near-front study used 380. Its S values @333 are therefore about 7 % too large. Corrected @333:
     - nipple → hem top 13.8;
     - nipple → hem bottom 25.2;
     - band 11.4;
     - NF 51.2;
     - exposed 26.0;
     - gap 51.9;
     - NS 175 (0.53 HH);
     - nipple bump 22.3 × 19.5;
     - balls 12.7;
     - ball offsets −25.2 / +22.7.
3. **R: the lower bust seen from a low camera, with both hands on her belly.** This is the only arms-down drawing. Measured in R's hem frame:
   - **The hem is a straight diagonal bridge.** It curves down only lateral of the nipple, where it wraps to the side. There is no arch over the breast and no visible centre dip.
   - **Medial closure is confirmed.** The near breast's under-curve climbs into the hem's bottom ink medially, 2 px below it. The two medial ends are 130 px apart, with tan sternum skin between them. The far breast shows only a thin, straight medial-lower sliver.
   - **The U is the same shape as in the other four drawings.** In NF units the curves agree within about 0.1 NF (`sheet_C`).
     - The flat bottom is 24 % of the chord; A and S have 25-27 %.
     - The nipple sits 0.61 of the way along the chord from the medial end; S has 0.60, A 0.53, TR 0.49.
     - The lateral end is open: the line fades out 14 px under the hem.
   - **The hem sits LOWER on the breast than in every other drawing:**

     | | R | other drawings |
     |---|---|---|
     | Hem top, as a fraction of NF | 0.42 | 0.13-0.30 |
     | Exposed, as a fraction of NF | 0.41 | 0.51-0.71 |
     | Shirt between nipple and hem | 2.44 bands | 0.83-1.93 bands |
     | Bump bottoms above the hem top | 1.3-2.0 bands | 0-1.0 bands |

     In band units R still exposes 2.37 bands below the hem, which is exactly what the frontal B and S show (2.37-2.64).
   - **The gap is the widest:** 1.56 ball spacings, against 1.10-1.24 in the other drawings. At R's estimated scale that is 79 @333 (range 69-94), against 52-59.
   - **The K5 bumps look the same as elsewhere:**
     - three in a row parallel to the hem;
     - nipple bump 20 @333, balls 13-14.5 × 9-10, spacing −26 / +24.6 @333;
     - the balls sit 7 px below the nipple centre;
     - same drawing: ink arc on the lower right, blue-grey fill, white halo.
   - **Tan:**
     - A crisp pale strip (247,209,184), 10.5 px perpendicular (0.64 band), runs directly under the hem.
     - The underboob is tan and fully in shadow: (213,147,124) under the strip, (190,116,86) in the core.
     - Below the fold the ribs are lit tan (226,154,127), with no cast shadow.
     - In R the pale band also crosses the sternum gap at 7-12 px wide. The other studies found it narrows to 1-5 px there.
   - **Ink:**
     - The under-curve is dark red-brown (45,6,0), tapered from 1 px to 3 px and back to 2 px, and it is **lost** for about 20 px medial of the nipple.
     - Contours are 3-4 px wide.
     - There is no separate crease line and no specular spot on the breast.
   - **A sweat drop sits on the midline below the hem,** with a trail up toward the hem. S and TR have the same motif, so it appears in 3 of the 5 drawings.
4. **Verdict on the lead's points:**
   - **(a) Mostly confirmed:**
     - A full, round lower pole is visible below a high hem in 4 of the 5 drawings.
     - R hangs the hem about one band lower, and its bumps sit 1.3-2.0 bands above the hem instead of on it. Treat R as the lower bound for a relaxed-arm pose, not as the design.
   - **(b) Confirmed:** round, separate, a straight bridge, sternum skin between the breasts. "Fuller" means a round, closed U, not more width: R's visible chord is ≥ 108 @333 (94-129), which is not wider than ours.
   - **(c) Confirmed:** the shirt is taut. R adds two long blue-grey tension streaks running from the bump row toward the side, parallel to the hem. The bumps show through as three crescents.

## 1. Sources, provenance and the HH check

| Panel in this group | What it is | Evidence | Use |
|---|---|---|---|
| 12798f63 = 24536e9f = c3531d4f | **R**, independent | md5 identical | measured here |
| 33a7fbe2 top-left (page and 4 re-uploads, same md5) | R at 0.5225 | NCC 0.882 (template page x40-420 y40-420) | not used (low resolution) |
| 33a7fbe2 middle (shrug) | 7570699c at 0.5205 | NCC 0.956 (page x300-520 y450-742) | HH check only (§1.1) |
| 6df88b20 top strip (y 0-128) | 7570699c at y + 667 | NCC 0.997 at scale 1 | it *is* S; S = 7570699c |
| 33a7fbe2 bike | 6df88b20 main at 0.522 | NCC 0.955 (page x230-420 y780-960) | not used |
| f0e82b9e bottom (sitting), and 3e750ecf 51a623d1 9be6ed5d (same md5) | 58a6821a: 58a = 0.6435·f0e + (−1, −1566) | NCC 0.951 (58a x560-960 y430-620) | not used. Smoothed upscale; see `work/A_vs_f0e_bumps.png` |
| f0e82b9e middle-left (scream) | bust hidden behind the lettering and hair | visual (crop x0-1230 y1800-2500) | no chest |
| f0e82b9e top-left, top-right, middle-right | butt, belly, crotch | visual | no chest |
| 05b4bed0 top-right | 0d02bfb4 at 0.649 (= 9a2d88df top-right) | NCC 0.964 (05b4 x1100-1400 y400-620) | not used: smoothed, different face. Measured by the three-quarter group as "A" |
| 05b4bed0 other panels | bike and foot, butt, eye | visual | no chest |

Method: `tools/register.py` resizes the larger image over a range of scales (INTER_AREA) and runs `cv2.matchTemplate` (TM_CCOEFF_NORMED) with a template cut from the smaller image. The scale was searched coarse (0.01) and then fine (0.0005-0.001).

### 1.1 HH of S / 7570699c, from the 33a7fbe2 shrug panel

All points are page pixels, read on 6-8x grid crops (`work/p3_crown6x.png`, `work/p3_chin8x.png`):

| Landmark | Value | How it was read |
|---|---|---|
| Crown | (420, 371) | outer edge of the hair outline over the skull, no ahoge (G1 definition) |
| Chin | (408, 586) | centre of the chin ink |
| Irises | (375.2, 496.9) and (448.4, 500.8) | centroids of the cyan pixels |
| Eye level | 0.595 of crown → chin | G1: 0.58 |
| HH, crown → chin | 215.3 | |
| HH, eye → chin ÷ 0.42 | 207.6 | |
| HH in 7570699c px | **399-414 (mean 405)** | ÷ 0.5205; the three-quarter group measured 410 directly |

- Shoulder width, outer sleeve to outer sleeve at page y ~645: 257 page px = 494 in 7570699c px. The three-quarter group has 493. These are puffed sleeves in a shrug, so confidence is low.
- The corrected S table is in §0.2 and in `measurements.json → HH_check_S_7570699c.S_corrected`.

## 2. R = 12798f63: measurements

Sheets:
- `sheet_R1_12798f63_bust_annotated.png`: bust crop x150-630, y0-152, at 3x, raw and annotated.
- `sheet_R2_12798f63_context_colours.png`: the whole panel and the colour swatches.

### 2.1 View and frame

- **Roll.**
  - The hem reference is **−17°**: the bump row reads −16.7° and the medial hem −16 to −19.5°.
  - The R hem frame uses u along −17° (medial = +) and v perpendicular (down = +).
  - The torso midline (the linea alba line (500,110) → (545,240), extended to (470,22) at the hem; ±15 px) runs about 10° off vertical.
- **Yaw: 15-25° toward image right.** Her left side is turned away. The navel (563,455) is 85 px from the far flank (x ~650) but 470 px from the near flank (x ~95). Her right breast (image left) is the near one.
- **Camera: low, about 25-30° below the bust.**
  - The band compared with the ball spacing is 16.4/83.6 = 0.196, against 0.22-0.24 in the frontal panels. That is a vertical foreshortening of about 0.875.
  - The nipple sits 2.4 bands above the hem.
  - The view direction is not certain: the shorts' waistband dips toward the fly, which could suggest a view from above. A low camera fits the bust better. This does not change any ratio given in band or NF units.
- **Not measurable in R:** head, second nipple, shoulders. The panel top cuts 9 px above the nipple bump, so the upper pole, breast height, projection and NS are not visible.

### 2.2 Normalisers

The "HH-equivalent" scale for R was estimated five ways. It is **550 (range 460-630); low confidence.**

| Estimate | Reasoning | HH |
|---|---|---|
| K5 ball spacing | ±41.8 px here, against the originals' mean ±24.4 @333 (range 21.5-28.3) | 570 |
| Hem band, corrected | 16.4/0.875 against 11.75 @333 | 513 |
| Hem band, uncorrected | | 465 |
| Nipple bump width | 33 px against 22-29 @333 | 379-500 |
| Ball width | 22.5 px against 10-15 @333 | 500-750 |
| Nipple → navel | 516 px against 0.90-0.94 HH (G1, with the lateral offset) | 549-573 |

Because of that uncertainty, every value is also given per band (16.4 px) and per NF (95.4 px). These units do not depend on the HH guess.

### 2.3 Size

All values: raw px | @333 (range) | per NF. Measured in the hem frame on the trace data: `work/R_hemtrace.json`, `tools/R_data.py`, `tools/compare.py`.

| Measure | raw px | @333 (range) | per NF | Method |
|---|---|---|---|---|
| Nipple → fold (NF) | 95.4 | 57.8 (50-69) | 1.00 | perpendicular from the bump centre (276,26) to the under-curve ink in the nipple's u column |
| Visible near chord | 177.7 | 108 (94-129) | 1.86 | lateral end (236,129) to medial end (392,44). A **lower bound**: the lateral end is open |
| Depth of the lune below its chord | 22.9 | 13.9 (12-17) | 0.24 | |
| Lowest point lateral of the nipple | 14.7 | 8.9 | 0.15 | lowest point at (290,122) |
| Gap, medial end to medial end | 130.5 | 79 (69-94) | 1.37 | (392,44) to (519,14); far medial end ±4 |
| Near medial end from the midline | 81 | 49 | | midline ±15 px |
| Far medial end from the midline | 49 | 30 | | midline ±15 px; foreshortened by the yaw |
| Nipple from the midline | 187 | 113 | | inflated by the yaw: the near side turns toward the camera |

- **Breast height, upper pole, projection, rib-cage width, NS:** not measurable in R.
- **Size compared with the other drawings:**
  - NF: 58 here, against near-front 55-77 and three-quarter 51-78 @333 (S corrected to 51).
  - Chord: ≥ 108 here, against A 131, S 102 and TR 125.
  - R gives no sign that her breasts are wider than ours.

### 2.4 Shape

- **A round U lune** under a straight hem. `sheet_C_cross_panel_undercurves_and_ratios.png` overlays R, A, B, S and TR in NF units: the five curves agree within about 0.1 NF.
- **Flat bottom:** the stretch within 2 px of the lowest point is 0.24 of the chord. Near-front A and S have 25-27 %.
- **Medial side.** It leaves the hem 2 px below the bottom ink, at 31° below the hem reference (the last 6 trace points). The three-quarter group found 43-59° and the near-front group 23-57°.
- **Lateral side.** It is open: the ink thins to 1 px and fades out at (236,129), 14 px below the hem's bottom ink. The shaded lens closes the shape. A closes to the hem; B fades out; S runs up behind the hair. So **lateral closure is not a constant of her design.**
- **Pointing.** The nipple sits at 0.61 of the chord from the medial end, slightly lateral of centre. S (frontal) has 0.60, so the breasts point slightly outward.
- **Far breast.** Only a thin, straight ink line shows, from (521,20) to (587,40), running 34° off the hem. Its medial end, (519,14), meets the pale strip under the hem, and its lateral end meets the far contour. The far nipple and upper part are out of frame.
- **Gap shape.** Between the medial ends, tan sternum skin shows under the bridging hem. The gap opens downward as an inverted U, the same as in TR and S.

### 2.5 Crop top

- **Hem position in the nipple's column** (perpendicular to the hem reference):

  | | raw px | @333 | bands | per NF |
  |---|---|---|---|---|
  | Hem top ink below the nipple | 40.0 | 24.2 (21-29) | 2.44 | 0.42 |
  | Hem bottom ink below the nipple | 56.5 | 34.2 (30-41) | 3.45 | 0.59 |
  | **Exposed**, hem bottom ink → fold ink | **38.9** | 23.6 (21-28) | **2.37** | **0.41** |

- **Exposed area fraction:** not judgeable, because the upper outline is hidden.
- **Hem path.** The top ink was auto-traced in every column from x 200 to x 520 (`tools/hemtrace.py`). Its local slope:

  | x range | Where | Slope |
  |---|---|---|
  | 400-470 | sternum | −16° |
  | 330-400 | medial of the nipple | −19.5° |
  | 260-330 | over the nipple | −24° |
  | 200-260 | lateral | −33° |

  - Relative to the sternum line, the hem is 8 px lower at the nipple column (x 290) and 17 px lower at x 250. A straight bridge that wraps downward toward the side, with no arch over the breast.
  - The bottom ink is straight within 2 px across x 440-520, so there is no visible centre dip. The far side is out of frame past x 525.
- **Band:**
  - 16.4 px perpendicular; 19 px vertical (median, range 16-26).
  - Top ink: 2 px, purple-maroon (80,0,34).
  - Red fill: 11-12 px, (198,40,34).
  - Bottom ink: 3-4 px, (53,6,3).
- **Shirt.**
  - Taut, white (236,234,235).
  - Two long, thin blue-grey tension streaks (157,164,191) run from the bump row down and lateral, parallel to the hem.
  - A lavender-grey shadow (212,217,227) lies on the lateral side.
  - No folds, no sag.
  - The upper bust, neckline and sleeves are out of frame.

### 2.6 Nipple barbells (K5)

Read on `work/p1_bumps10x.png`, bounding boxes ±1 px:

| | Centre | Size w × h (px) | @333 |
|---|---|---|---|
| Nipple bump | (276, 26) | 33 × 33 | 20 × 20 (17-24) |
| Lateral ball | (237, 45) | 24 × 15 | 14.5 × 9 |
| Medial ball | (317, 21) | 21 × 16 | 12.7 × 9.7 |

- **Count:** three on the near breast, in a row parallel to the hem (−16.7°). The far breast's bumps are out of frame.
- **Width ratio** nipple : ball = 1.47. K5 says about 1.7; near-front found 1.6-2.1.
- **Ball offsets** along u: −42.9 / +40.7 px = −26 / +24.6 @333. This matches G2's ±23 and the originals' ±23-25.
- **Ball height:** the balls sit 6.8-7.2 px below the nipple centre, following the curve. The three-quarter group found 3-11 px.
- **Bump bottoms above the hem top:**

  | | raw px | bands | @333 |
  |---|---|---|---|
  | Nipple bump | 25.6 | 1.56 | 15.5 |
  | Lateral ball | 32.8 | 2.0 | 19.9 |
  | Medial ball | 22.0 | 1.34 | 13.3 |

  In the other drawings the bumps sit 0-15 px above the hem (0-1.0 band). **In R the bumps are not on the hem.**
- **How they are drawn:**
  - a circle with a near-black ink arc (12,5,14) on the lower right, open toward the upper-left light;
  - a blue-grey shadow fill (155,160,177);
  - a white top and a thin white halo.

  This is the same as B, S and A.

### 2.7 Skin and tan

Box medians; the boxes are in `measurements.json` and on sheet R2.

- **Pale strip.**
  - It lies directly under the hem's bottom ink and has a crisp edge.
  - Colour: (247,209,184) at the nipple column and (242,200,175) medially.
  - Width (perpendicular), from the luminance profiles (`L ≥ 195`):
    - 10.5 px at the nipple column (0.64 band, 6.4 @333);
    - 11-12 px at x 340;
    - pinches to about 5 px at the lens's medial tip (x 360).
  - **In the sternum gap** it continues as a straight pale band, (243-246,202-206,176-180), 7-12 px wide. At x 400-470 that band runs 3-7 px *below* the hem, with a warm mid-tan strip (221-233,163-171,120-124) and a 1-2 px yellow rim between them (`work/p1_gap8x.png`). This is low confidence: it may be a sheen streak.
- **Underboob: tan, and fully in shadow.**
  - Under the strip: (213,147,124).
  - Core: (190,116,86).
  - Lighter medial tip: (224,173,140).
  - Far breast's lower pole: (202,131,105).
- **Below the fold:** lit tan ribs (226,154,127). No cast shadow under the near breast.
- **Sternum gap:** tan (225,157,130).
- **Abdomen:** lit (230,167,144).
- **Sweat:** a drop on the midline at (465,103-118), about 60-75 px below the hem, with a faint trail up toward the hem.

### 2.8 Ink and shading

- **Under-curve ink.** Dark red-brown, darkest (45,6,0). Measured as the run of pixels with L < 80 in each column, it is tapered:

  | x | Width |
  |---|---|
  | 260 (lateral end) | 1 px |
  | 290 | 3 px |
  | 300 | 2 px |
  | 360 | 3 px |
  | 370-380 | 2 px |
  | 390 | fading into the hem |

  - **Lost line** at x 318-338 (L 127-137, no ink), 45-60 px medial of the nipple.
  - @333 that is 0.6-1.8 px.
- **Contours** (for example the arm, x 592-602): 3-4 px, near black.
- **Crease:** no separate crease line. The under-curve ink is the crease.
- **Cel shading:** the lens has one flat shadow tone plus the pale strip. There is no airbrush, and no specular spot on the breast. The glossy streaks are on the abdomen.

## 3. Cross-panel comparison (5 independent drawings)

Dimensionless, computed by `tools/compare.py` from:
- this study's R data;
- `study_near_front/tools/data.py` (A, B);
- `study_three_quarter/work/landmarks.json` (S = 7570699c, TR near breast).

| ratio | R | A | B | S | TR near |
|---|---|---|---|---|---|
| Hem top / NF | **0.42** | 0.13 | 0.30 | 0.29 | 0.30 |
| Exposed / NF | **0.41** | 0.71 | 0.51 | 0.51 | 0.54 |
| Exposed / band | 2.37 | 4.54 | 2.64 | 2.37 | 3.45 |
| Nipple → hem top / band | **2.44** | 0.83 | 1.55 | 1.33 | 1.93 |
| Lowest point offset / NF (+ = medial) | −0.15 | +0.12 | +0.13 | +0.09 | −0.21 |
| Nipple along chord from medial end | 0.61 | 0.53 | n/a | 0.60 | 0.49 |
| Depth below chord / half chord | 0.26 (open lateral end) | 0.63 | n/a | 0.40 | 0.51 |
| Gap / ball-to-ball spacing | **1.56** | 0.53 (yaw, lower bound) | 1.21 | 1.24 | 1.10 |
| Bump bottom → hem top / band | **1.56** | 0.00 | 0.70 | 0.30-0.44 | 0.83-1.03 |

Notes on the table:
- **Lowest point.** The frontal drawings (A, B, S) put it slightly *medial* of the nipple, by 0.09-0.13 NF. R and TR shift it lateral, because the near breast is turned toward the camera.
- **Chord-based ratios:** B's lateral end is lost, so it has no chord values.

## 4. Contradictions and confidence

1. **Hem height (R against the rest).**
   - R's hem sits about 1 band lower on the breast, and its bumps sit 1.3-2.0 bands above the hem. In A, B, S and TR they sit 0-1.0 band above it.
   - The perspective does not explain this. A low camera would *increase* the exposed fraction of NF, because the fold sits furthest back.
   - Possible causes:
     - R is the only drawing with both arms down and no shrug, so the shirt hangs lower;
     - ordinary panel-to-panel drift.
   - Exposed depth in band units is the same as in B and S.
   - **Use B/S/TR (hem top at 0.29-0.30 NF) for the turnaround, and R as the lower limit.**
2. **Gap width.** R has 1.56 ball spacings (79 @333, range 69-94); the others have 1.10-1.24 (52-59 @333). The yaw should *narrow* R's gap, not widen it. Treat R as an upper bound; use S (frontal, 52) for the front.
3. **Lateral closure.** R and B are open, A is closed, and S is hidden. Medial closure is constant across all five; lateral closure is not.
4. **Pale band across the sternum.** R has 7-12 px; the near-front group found 3.5-5 @333 and the three-quarter group 1-3 px. Low confidence for R (it may be a sheen streak; low camera).
5. **Underboob value.** R's lens is in full shadow (190,116,86). The frontal drawings are mid tan, with a 5-8 px core band only. R's tone comes from its view; for a front, follow the frontal drawings.
6. **S scale.** The near-front study used HH 380 for S. The measured value is 405-410. Rescale S @333 by 0.927 (§0.2).
7. **f0e82b9e and 05b4bed0 are smoothed copies.** Their ink and bump detail differ from the crisp originals (58a6821a, 0d02bfb4). They are not independent evidence and should not be used for style.
8. **Two groups measured the same drawing differently.** S and the three-quarter group's B are both 7570699c, and their readings of its gap differ: 63.9 raw (near-front) against 72 raw (three-quarter), which is 52 against 58.5 @333 at HH 410. The other readings agree: hem top 17 against 18, NF 63 against 63, exposed 32 against 32. Use a gap of 52-59 @333 for the front.

| Item | Confidence |
|---|---|
| Provenance: registration and md5 | high |
| S HH (two independent readings agree within 2 %) | high |
| R hem trace, band, pale strip, bump positions and sizes, under-curve trace, colours, ink widths | high |
| R ratios in band and NF units | high |
| R view angles | medium |
| R values @333 (HH-equivalent 550, range 460-630) | low |
| R midline (±15 px), and the gap split between near and far | medium |
| Upper pole, projection and NS from R | not available |

## 5. What this adds for the front (proposal; not applied)

- **Keep the U that all five drawings share.** In NF units: lowest point at 1.0 NF, slightly medial of the nipple in a front view. The medial end climbs into the hem bottom ink about 0.8-1.2 NF medial of the nipple. The lateral end reaches about −0.8 NF; it may stay open.
- **Hem top at about 0.3 NF below the nipple** (B/S/TR). Never lower than R's 0.42. A straight bridge, falling only lateral of the nipple.
- **Bumps:** three per breast in a row parallel to the hem, about ±25 @333, with the balls slightly lower than the nipple. Their bottoms sit 0-1 band above the hem; R allows up to 1.5.
- **Pale strip** directly under the hem, about 0.6 band wide on the breast. The underboob is tan. The under-curve is a thin red-brown line, tapered, with one lost section medial of the nipple.
- **Optional:** a sweat drop on the midline just below the hem (3 of 5 drawings).

## 6. Files

All in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_other_angles/`:

- `STUDY.md`: this report.
- `measurements.json`: every number with its method, landmarks, colours, the cross-panel ratios, the corrected S table and the confirm/contradict verdicts.
- `sheet_R1_12798f63_bust_annotated.png`: R's bust at 3x, raw and annotated. It shows:
  - the hem top and bottom ink, the pale-strip end and the under-curves (the lost section dashed);
  - the bump boxes, the ends, the gap, the chord and the midline;
  - the nipple-column ladder.
- `sheet_R2_12798f63_context_colours.png`: the whole of R with the zoom box, midline, navel, flanks and nipple → navel line, plus 19 colour swatches with their boxes.
- `sheet_P_provenance_and_HH_check.png`: page thumbnails with every panel classified; the S HH check on 33a7fbe2 (crown, irises, chin, nipples); the 58a6821a against f0e82b9e bump comparison; the registration table.
- `sheet_C_cross_panel_undercurves_and_ratios.png`: the five under-curves overlaid in NF units with their hem bands, and the ratio table.
- `tools/`: `grid.py`, `register.py`, `hemtrace.py`, `col.py`, `sample.py`, `R_data.py` (all R landmarks), `compare.py`, `draw.py`, the sheet scripts and `make_json.py`.
- `work/`: the gridded zooms read for every number (`p1_*` for R, `p3_*` for the 33a7fbe2 shrug panel, `p7_*` for 05b4bed0), `R_hemtrace.json`, `R_colours.json`, `compare.json`, `A_vs_f0e_bumps.png`.
