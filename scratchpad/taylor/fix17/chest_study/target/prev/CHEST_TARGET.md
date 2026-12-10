# CHEST_TARGET (fix17): one measured chest from the originals

All numbers are px in each view's own v14 frame: front 1696x2528 (HH 331) and herleft 1664x2496 (HH 334). Both equal "@333" within 1 px. The machine-readable copy is `target.json`, generated from `tools/geom17.py`, which is the single source and also runs every check quoted below. The overlays are in `overlays/` and the sheet is `evidence_sheet.png`.

## Originals used

Five independent drawings, measured at HH 333:

| Tag | Original | View |
|---|---|---|
| A | 58a6821a | sitting, 3/4 |
| B | 6df88b20 main panel | bike, 3/4 |
| S | 7570699c (= the 6df88b20 top strip) | most frontal |
| TR | 9a2d88df top-right panel (= 0d02bfb4, pixel-identical) | standing, about 18 deg; measured levelled |
| R | 12798f63 | low camera; used as the lower limit |

- af7a4a11 and 2ce65b02 are renders and were not used.
- Feedback markups were not used as truth.
- cb07da2d was never opened.

The rules kept are:
- the nipple positions;
- K5 / G2 = B;
- PALE_R (248,197,181) / (212,156,138);
- the RULES_V15 tan logic as the default;
- the G7 logo box.

## 0. Shared bust (the same 3D bust in every view, nipple-relative)

| | dy from nipple | Evidence (@333) |
|---|---|---|
| Breast top (soft, no ink) | -36 | low confidence; set by the outline |
| Hem top (front, at nipple column) | **+17** | S 14-15, B 19, TR 20-23, A 10, R 24. As a fraction of NF it is 0.266; 4 of the 5 originals give 0.28-0.30 |
| Hem bottom | **+29** (band **12**) | all panels 11.4-12.3 |
| Fold / lowest point (NF) | **+64** | S 51, B 62, R 58, TR 71-78, A 77; mean 64.6 |
| Exposed underboob at nipple column | **35** (0.55 NF, 2.9 bands) | 0.45-0.60 NF in the originals |
| Profile: apex to fold | 27 px back | 3qA far silhouette scaled to NF 64 (26-27) |

G1 later shifts the art: front +11, profile +14.5, plus a x0.95 field below the profile apex. Place every element by these nipple offsets after G1 and do not fight it. If the field is applied literally, the profile NF becomes 61 against the front's 64 (about 3 px short).

## 1. FRONT

Nipples are at (709,579) her right and (891,579) her left. Mid x 800. Her left mirrors her right: x -> 1600 - x.

### 1a. Hem (crop-top band): replaces the v14 arch-over-each-breast hem

- **Top edge rule:**
  - y **596** level from x 709 to 772 and from 828 to 891, i.e. straight over both breasts.
  - Centre V-dip: 3 px at x 800, shaped 3*(1-|x-800|/28)^1.5.
  - Lateral fall, with d = px lateral of the nipple column:
    - 0.0044 d^2 for d <= 40;
    - 7.04 + 0.35 (d - 40) beyond that;
    - that is 4 @30, 7 @40, 14 @60, and 17.2 at the torso side (x 640 / 960).
- **Top control points:** (640,613.2) (650,609.7) (659,606.5) (669,603.0) (679,600.0) (689,597.8) (699,596.4) (709,596) (740,596) (772,596) (786,597.1) (800,599) (814,597.1) (828,596) (860,596) (891,596) (901,596.4) (911,597.8) (921,600) (931,603) (941,606.5) (950,609.7) (960,613.2).
- **Bottom control points:** the top + 12 everywhere: (640,625.2) ... (709,608) ... (772,608) (800,611) (828,608) ... (891,608) ... (960,625.2).
- **Band build:**
  - top ink 1.5-2 px (80,0,34);
  - red fill (198,40,34);
  - bottom ink 2 px (53,6,3).
- **Evidence:**
  - The straight bridge with a 2-4 px centre dip comes from S/7570699c and TR. A, B and R also run level across the nipple line.
  - None of the five originals shows the v14 arch over each breast.
  - The fall (7 within 40 px) comes from the 3q study (7-10) and S (3.5-5 per 30 px).
- **Shirt shading:**
  - The shirt is white (236,234,235).
  - The side wedges are (161-167,164-167,179-182) and follow the lateral outline.
  - The optional tension streak is (157,164,191).
  - There is **no** medial crescent and no dark slab in the front view. The frontal original has none; the crescent appears only in the 3/4 views.

### 1b. Under-curve (visible lower outline = the crease), her right

- **Lowest point:** (715.5, 643.3), which is 6 px medial of the nipple. A, B and S put it 0-8 px medial.
- **Lateral end:** (660.9, 617.9), where the curve meets the hem bottom.
- **Medial end:** (772, 608). The curve **closes up into the hem bottom ink**, as in all 5 originals. In v14 it stops short.
- **Thinned visible points:** (660.9,617.9) (665.9,622) (671.3,626.2) (676.6,629.9) (681.9,633.4) (687.3,636.3) (693.7,639.2) (700.1,641.2) (706.5,642.6) (712.9,643.3) (719.3,643.2) (725.7,642.4) (732.1,641) (738.5,639.2) (744.9,636.7) (750.2,633.7) (755.5,629.8) (760.3,625.1) (764.6,619.6) (768.7,613.6) (772,608).
- **Construction:**
  - Units are NF, with the origin at the lowest point.
  - Medial branch: du = 0, .1 ... .8 with v = 1.005, 1.0, .985, .96, .93, .885, .82, .73, .60.
  - Lateral branch: du = .1 ... 1.0 with v = .998, .98, .952, .912, .86, .795, .725, .645, .56, .47.
  - The interpolation is uniform Catmull-Rom.
  - This is the consensus U of A, B, S, TR and R (`study_other_angles/work/compare.json`).
- **Shape checks against the originals:**
  - chord 111 (0.61 NS);
  - nipple at 0.567 along the chord from the medial end;
  - flat bottom 27 % of the chord;
  - depth / half-chord 0.546;
  - medial rise 58.5 deg, lateral rise 39 deg;
  - inter-breast gap 56 at the hem (S 52-58.5, B 52, TR 54), 68 at 10 px below and 85 at 20 px below.
- **Her left:** the mirror. Lateral end (939.1,617.9), medial end (828,608), lowest point (884.5,643.3).
- **Ink:**
  - Colour (42-76, 7-21, 2-6); R samples (45,6,0). It is dark red-brown, not black.
  - Width tapers from 1 px at the lateral end, to 2.5-3 px lower-lateral and lower-medial, to 1-1.5 px where it climbs into the hem.
  - **One lost section** of about 16 px: x 737-753 her right and x 847-863 her left.

### 1c. Exposed underboob region (between the hem bottom and the under-curve)

- Each lune covers **2735 px^2** and measures 90 px wide at half depth. The polygon is `front.exposed_underboob` in the JSON.
- Comparison values: v14 2783; frontal originals 1905-2327; the 3/4 originals are larger (4156-5585) because of the turn. The target keeps about the v14 size but reshapes it.
- **Shading:**
  - Mid tone is TAN lit (227,160,136); the originals give (226-230,153-164,126-137).
  - **Lit oval** centred at (713.5,627), size 37x14 (her left: mirror), colour (231-239,176-177,150-151).
  - **Core shadow** 5-8 px wide just above the crease line, colour (195-215,122-150,91-128).
  - An optional 1-2 px light line just under the crease, colour (241-243,182-185,162-164).
  - Sternum skin is (215-231,157-168,130-142).
  - No specular spots, no airbrush, no dark band. There is no cast shadow on the ribs in the front view (that appears in the 3/4 views only).

### 1d. Bare outline (her right; her left mirrors it)

- **Lateral line:** (660.9,617.9) (656.5,614) (653,609.5) (650.8,603.5) (649.8,597) (649.8,590) (650.6,583) (652.3,576) (655,569) (658.6,562.5) (663,556.5) (668,551) (673.5,546.5).
  - Ink runs up to y 566. Above that it is a soft form edge only.
  - The widest point is x 650, still inside the torso side at x 638.
- **Medial line:** (772,608) (773.4,602) (774,596) (773.8,590) (772.6,584) (770.4,578) (767,572) (762.6,566.5).
  - Ink runs up to y 594. It is new: v14 has no inner line.
- The soft breast top is at about y 543.
- Bare width is 124 px. Breast height from top to fold is 100 px, with the nipple at 0.64 of the height above the fold.
- In the clothed view the same lines exist under the shirt but are not drawn.

### 1e. Tan regions (bare art; the pattern follows the clothed shirt)

- **50 % tan line** = hem bottom + w:
  - w = 9 px on the breasts;
  - w thins smoothly (cosine) to 4 px at x 800, between x 770 and 830;
  - it follows the hem fall laterally.
- Resulting y: 617 at the nipple columns, 614.6 at the centre, 625.8 at x 664 / 936, 634.2 at x 640 / 960.
- **MED** (239,181,161) covers:
  - everything the clothed shirt covers: both breasts above the line;
  - the chest outside the neckline V.
- **TAN** (227,160,136) covers:
  - below the line: the lower breast, the sternum gap and the ribs;
  - the neckline V (RULES w -13, unchanged).
- **Default (RULES_V15):** soft S-ramp, R 80 (G3 b), MED above and TAN below, 50 % at the line.
- **Originals (option O, see Q1):** a crisp (1-3 px) strip of **PALE_R lit (248,197,181)** from the hem bottom to the line, then full TAN.
  - Pixels in the strip measure (243-252,191-214,162-187).
  - The position (w 9 / 4) is the same in both versions. Only the edge differs.

### 1f. K5 (G2 = B unchanged; positions re-checked against the new hem)

- **Clothed:**
  - nipple bumps at (709,579) and (891,579), 22x19;
  - ball bumps at (686,579), (732,579), (868,579) and (914,579), 12x10.
  - The nipple bump bottom sits 7.5 px above the new hem top; the ball bump bottom sits 14.3 px above it.
  - Originals: spacing +/-23-25, nipple bump 22-25 x 20-21, balls 10-15 wide, bump bottoms 0-12 px above the hem. The bumps agree with G2.
- **Bare:** balls at (698,579), (720,579), (880,579) and (902,579); 4 px balls on a 1.5 px bar.
- **Ink:**
  - bump ink arc (21-34,18-28,25-35), RULES #140B0E;
  - bump shadow (155-178,160-173,177-179), RULES #A9BACB.
- Logo after G7: bbox x 866-928, y 521-564. It sits above the bumps, as in A, B, S and TR.

## 2. HERLEFT profile (faces image-left). Herright = mirror, u = 1663 - x

The nipple is at (667,576) and the bare apex is at x 663.

There is no true-profile original, so the profile is built from the shared heights (section 0) plus the 3qA (9a2d88df) far silhouette.

### 2a. Lower pole (bare outline from the apex down to the fold)

- **Points:** (663,576) (663.2,581) (663.8,586) (664.8,591) (665.9,596) (667.3,601) (668.6,605) (671,611) (673.3,616) (676,621) (679,626) (682.5,631) (685.6,635) (688.2,638) (690,640).
- **Fold** at (690,640): 27 px behind the apex, at dy +64.
- **Ribs below the fold (P1):** (690,641) (689,650) (687,660) (684.5,670) (681,680) (677,690) (673,700) (669.5,710) (666,720) (663,730) (661.5,740) (661,750).
- **Crease running round the side:** (690,640.5) (700,640.2) (712,639) (724,636.6) (736,633) (746,629) (754,625) (760,621.5) (763.5,619.3).
- **Evidence:** the 3qA far silhouette scaled to NF 64 (hem end +5, fold 26-27 behind the apex).
- **Compared with v14:** v14 is a near-straight drop with the fold 10 px ahead of the ribs. The target sits 24 px ahead of the ribs at 20 px below the fold.

### 2b. Upper pole (bare)

- Expressed as dx behind the apex at s px above the nipple:

  | s | 0 | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | dx | 0 | .8 | 3.5 | 8 | 13.5 | 20 | 27.5 | 36 | 45.5 | 56.5 | 68.5 | 80 | 89 |
  | v14 dx | 0 | 2 | 10 | 15 | 21 | 27 | 34 | 42 | 54 | 64 | 73 | 80 | 89 |

- The target joins v14 at s 55 and is 6-8.5 px fuller over s 10-45. The slope from the apex to s 40 is 48.7 deg, against 53.5 deg in v14.
- **Low confidence:** 3qA is fuller still (+9 at s 25, +24 at s 41), but it is a turned view. Matching it would mean moving the upper chest.

### 2c. Hem and shirt

- **Hem top:** (665.5,593) (675,593.4) (690,594.4) (705,595.8) (720,597.8) (735,600.2) (750,602.8) (765,605.4) (780,607.8) (795,609.8) (810,611.4) (825,612.4) (840,613).
  - It drops 20 px by x 840, matching the front fall.
  - Front dy: +17 at the top, +29 at the bottom (band 12).
- **Hem bottom:** the top + 12, running from (669.6,605) to (840,625).
- **Hem front edge:** (665.5,593) to (669.6,605).
  - The corners sit 2.5-6.6 px behind the bare apex and 6.5-10.6 px behind the knob tip. 3qA gives 5-7.5.
- The shirt **tucks under the tip; it does not flare forward** as in v14. The hem bottom is 20.4 px ahead of the fold over the 35 px of exposed skin.
- **Clothed contour:**
  - above the knob: the bare upper pole + 1 px;
  - below the knob: (662.5,587) (664,590) (665.5,593);
  - below the hem: the bare lower pole from y 605.
- Exposed lower-pole region: 2080 px^2 (polygon `herleft.exposed_lower_pole_polygon`).

### 2d. Tan and K5 (profile)

- **Tan 50 % line** = hem bottom + 9, running from (669.6,614) through (750,623.8) to (840,634). MED is above it and TAN below; same rule as the front.
- **K5 clothed:**
  - nipple knob centre y 576, height 21, tip at x 659;
  - near-ball bump at (668,577), 12x10.
- **K5 bare:** near ball at (667,577), d 4.

### 2e. Herright

Mirror the herleft target (u = 1663 - x):
- nipple (996,576);
- fold (973,640);
- hem top from (997.5,593) to (823,613).

herright v14a is **not** an exact mirror today: its nipple is 6 px higher and its lower pole 4-5 px forward. Rebuild it from herleft (RULES 4.5).

## 3. BACK (silhouette note)

- No original shows her chest from behind. The back panels of 05b4bed0, 9a2d88df and f0e82b9e show the butt and legs.
- At the target size the bare breast stays inside the torso outline in the front view: widest x 650 / 950 against the torso sides at 638 / 962.
- The arms and hair hide the bust-level torso sides in the back view.
- **No change to the back.** Re-check only if a later silhouette pass narrows the torso by more than about 12 px per side.

## 4. Uncertainties

1. **Breast top and upper pole are low confidence.** The originals crop or hide them: hair, straps, the shirt.
2. **Hem height spread.** The originals range from N+10 to N+24 (A to R). +17 is the mean and is slightly high relative to NF (0.266 against 0.28-0.30).
3. **The profile is inferred,** not measured. No true side view exists, and 3qA is turned about 18 deg.
4. **G1 field interaction.** x0.95 below the profile apex would make the profile NF 61 against the front's 64. Place by nipple offsets after G1.
5. **Torso width.** Our torso reads 0.98 HH, against 0.84-0.90 in the originals. That makes the same bust read about 7-17 % smaller. This belongs to the silhouette pass, not the chest.
6. **Different measure.** The fix16 "breast width 0.82-0.90 NS" figure measures something different from this target's lune and chord (chord 0.61 NS, bare width 124 px = 0.68 NS).
7. **Line weights and colours** come from 5 drawings with JPEG noise. Ranges are given rather than single values.

## 5. Contradictions and decisions for the user

1. **Q1, the crop-hem tan edge.**
   - All 5 originals show a **crisp PALE strip** (about 9 px) under the hem, then full TAN.
   - RULES_V15 (from the user's L5 Q5 pick of "soft T-shirt lines", plus G3 b) uses a **soft MED to TAN ramp, R 80**.
   - The position agrees in both. Default kept: soft. The user decides crisp or soft.
2. **Q2, side-view projection.**
   - In ours, the belly (x 661) is 2 px *in front of* the nipple apex (663). In the originals the bust clearly projects past the belly.
   - Options:
     - **P1:** leave it. Chest only; this is the default.
     - **P2:** move the whole profile bust 12 px forward. This breaks the "keep nipple x" rule: the apex moves 663 to 651. It is the grey dashed line in the herleft overlays.
     - **P3:** pull the belly back 10-15 px in the silhouette pass.
3. **Q3, K5 ball height.**
   - S, TR and R draw the side balls 2-6 px lower than the nipple bump, following the curve.
   - G2 says level. Kept level. The user decides level or 3 px lower.

## Files

- `CHEST_TARGET.md` (this file) and `target.json`.
- `evidence_sheet.png` (2300x2204). Rows:
  1. your originals;
  2. ours now;
  3. the target over ours.
- `overlays/overlay_{front,herleft}_{clothed,bare}_{1x,2x}.png`.
- `tools/geom17.py` (geometry + `checks()`), `draw17.py`, `make_overlays.py`, `make_evidence.py`, `make_json.py`.
