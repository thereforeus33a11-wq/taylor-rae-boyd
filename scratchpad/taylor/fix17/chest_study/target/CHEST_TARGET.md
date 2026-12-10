# CHEST_TARGET (fix17, revision 2): one measured chest from the originals

All numbers are px in each view's own v14 frame: front 1696x2528 (HH 331) and herleft 1664x2496 (HH 334). Both equal "@333" within 1 px.
- `target.json` is the machine-readable copy. `tools/geom17.py` is the single source: it holds the geometry and `checks()`, and both this file (`tools/make_md.py`) and the JSON (`tools/make_json.py`) are generated from it.
- `evidence_sheet.png` shows your originals, ours now, the target lines, and a rough painted preview of the target and every option.
- `overlays/` holds the target lines over our front and herleft art, clothed and bare, at 1x and 2x.
- Revision 1 is kept in `prev/`.

## Originals used

Five independent drawings, measured at HH 333:

| Tag | Original | View |
|---|---|---|
| A | 58a6821a | sitting, 3/4 |
| B | 6df88b20 main panel | bike, 3/4 |
| S | 7570699c (= the 6df88b20 top strip) | the only frontal bust |
| TR | 9a2d88df top-right panel (= 0d02bfb4, pixel-identical) | standing, about 18 deg; measured levelled |
| R | 12798f63 | low camera; used as the lower limit |

- af7a4a11 and 2ce65b02 are renders and were not used. Feedback markups were not used as truth. cb07da2d was never opened.
- Rules kept: the nipple positions (front (709,579) / (891,579); herleft (667,576), apex x 663); K5 / G2 = B as the default; PALE_R; the RULES_V15 soft tan ramp as the default; DECISIONS L5 Q1 (MED under the shirt); the G7 logo box.

## What changed from revision 1

- **Hem top N+14.5** (was 17), following the frontal S (13-14.6, two scans). The nipple bump now sits 5 px above the hem (S 3.7-4.5; rev 1 7.5). Exposed underside 37.5 px = 0.586 NF (originals 0.51-0.71).
- **Lateral end** of the under-curve 53.3 px lateral of the nipple (was 48); chord 0.639 NS.
- **Hem and tan line run to the outline ink** (front x 635.5 / 964.5; profile x 834, under the arm ink).
- **Tan options:** rev-1 option O (PALE_R strip in both images) is withdrawn. New options C (crisp edge, MED strip) and C+ (crisp edge, light strip in the clothed image only). Q1 now says the colour changes too.
- **Lune shading is relative to the tan map** (no absolute TAN mid tone any more).
- **Front breast top and profile upper-pole change both stop 38 px above the nipple**, below the collar trim.
- **Bare lateral outline kept at x >= 655**; its crossing with v14's line is stated.
- **Side view rebuilt.** P3 (stomach line back 14 px, nipple kept) is the default; P2 (bust 12 px forward) the alternative; P1 is now "no silhouette change" and is marked not recommended. The 27 px depth is re-derived from the three-quarter study's projection advice and labelled an estimate; depths read off the turned 9a2d88df silhouette are withdrawn.
- **Profile crease closes on the hem bottom** at the front's lateral-end height; **profile hem front edge 1 px outside the skin**; herleft print x0.90, 6 px back.
- **Lead amendments proposed** for G1 (rigid chest field, crop-hem row) and RULES 4.5 (restore source and box).
- **Q3** restated with the real ball offsets; **Q4** (faint shirt shading) added. A rough painted preview of every option is on the evidence sheet.

## 0. Shared bust (the same 3D bust in every view, nipple-relative)

| | dy from nipple | Evidence (@333) |
|---|---|---|
| Breast top (soft, no ink) | -38 | low confidence (N-30..N-48); front soft top and the end of the profile upper-pole change |
| Hem top (front at the nipple column; profile front edge) | **+14.5** | S 13-14.6 (frontal), A 10, B 19, TR 20-23, R 24 |
| Hem bottom | **+26.5** (band **12**) | band 11.4-12.3 in all panels |
| Fold / lowest point (NF) | **+64** | S 51, R 58, B 62, TR 71-78, A 77; mean 64.6 |
| Exposed at the nipple column | **37.5** (0.586 NF, 3.12 bands) | 0.51-0.71 NF |
| Crease meets the hem bottom (front lateral end; profile crease end) | **+38.2** both | mismatch 0 |
| Profile apex to fold | 27 px back | estimate, see 2b |

G1 later shifts the art (front +11, profile +14.5). With the rigid field proposed in section 4 every chest point moves by the same amount and these offsets hold in both views.

## 1. FRONT

Nipples (709,579) her right and (891,579) her left; mid x 800; her left mirrors her right (x -> 1600 - x).

### 1a. Hem (crop-top band)

- **Top edge rule:**
  - y **593.5** level from x 709 to 772 and from 828 to 891 (straight over both breasts);
  - centre V-dip 3 px at x 800, shaped 3*(1-|x-800|/28)^1.5;
  - lateral fall with d = px lateral of the nipple column: 0.0044 d^2 (d <= 40), 7.04 + 0.35 (d - 40) beyond; 4 @30, 7 @40, 14 @60, 18.8 at the outline ink (x 635.5 / 964.5).
- **Top points (her right; her left mirrors):** (635.5,612.26) (640,610.69) (650,607.19) (659,604.04) (669,600.54) (679,597.46) (689,595.26) (699,593.94) (709,593.5) (740,593.5) (772,593.5) (786,594.56) (800,596.5).
- **Bottom points:** the top + 12 everywhere: hem bottom 605.5 at the nipple column, 608.5 at the centre.
- **Band build:** top ink 1.5-2 px (80,0,34); red fill (198,40,34); bottom ink 2 px (53,6,3).
- **What changes against v14** (v14 measured at x 709: top ink 599, red 601-609, bottom 613):
  - at the nipple column the top moves up only 5.5 px (599 -> 593.5);
  - the big change is at the sides: v14's top edge is 612 at x 680, 621 at x 665 and 631 at x 650; the target's is 597.2, 601.9 and 607.2 (15, 19 and 24 px higher), and it ends at 612.3 on the outline ink (x 635.5);
  - band 14-15 -> 12; centre dip 7 -> 3. v14's hem is highest at x 750 (top ink 594, red 596), 41 px medial of the nipple.
- **Evidence:** the straight bridge with a 2-4 px centre dip comes from S and TR. A arches about +25 over the near breast and B has a step; both come from the camera turn. The fall (7 within 40 px) comes from the 3q study (7-10) and S (3.5-5 per 30 px).
- **Shirt:** white (236,234,235); side wedges (161-167,164-167,179-182) along the lateral outline. Form shading over the breast is option F (1g).

### 1b. Under-curve (visible lower outline = the crease), her right

- **Lowest point** (715, 643.3): 6 px medial of the nipple (A, B, S 0-8).
- **Lateral end** (655.7, 617.2) on the hem bottom: 53.3 px lateral of the nipple, dy 38.2.
- **Medial end** (772, 605.5): the curve **closes up into the hem bottom ink**, as in all 5 originals (v14 stops 18 px short).
- **Visible points:** (655.7,617.2) (659.5,621.8) (663.8,626.4) (668.6,630.6) (673.9,634.1) (679.8,636.9) (685.7,638.9) (691.5,640.5) (697.9,641.8) (704.3,642.6) (710.7,643.1) (717.1,643.3) (723.5,642.5) (729.4,641.1) (735.3,639.1) (741.1,636.3) (746.5,633.1) (751.8,629.3) (756.6,625.2) (760.9,620.8) (765.2,615.7) (768.7,610.7) (772,605.5).
- **Construction:** NF units, origin at the lowest point; medial du 0..0.8 with v 1.005, 0.998, 0.978, 0.945, 0.9, 0.84, 0.765, 0.672, 0.552; lateral du 0.1..1.1 with v 0.999, 0.99, 0.975, 0.953, 0.923, 0.883, 0.825, 0.74, 0.63, 0.5, 0.37; uniform Catmull-Rom. Consensus U of A, B, S, TR and R (`study_other_angles/work/compare.json`).
- **Shape checks:** chord 116.3 (0.639 NS); nipple at 0.542 along the chord from the medial end; flat bottom 27.9 % of the chord; depth / half-chord 0.552; medial rise 56.7 deg, lateral rise 49 deg; 46 px lateral of the lowest point the curve is still 18.4 below the hem bottom (S 11-13 and then hidden); gap 56 at the hem (S 52-58.5, B 52, TR 54), 69.4 at 10 px below, 87.5 at 20 px below.
- **Her left:** the mirror; lateral end (944.3,617.2), medial end (828,605.5), lowest point (885,643.3).
- **Ink:** dark red-brown (42-76,7-21,2-6), R samples (45,6,0); 1 px at the lateral end, 2.5-3 px lower-lateral and lower-medial, 1-1.5 px where it climbs into the hem; **one lost section** x 737.4-753.4 her right and x 846.6-862.6 her left.

### 1c. Exposed underboob region and its shading

- Each lune covers **3091 px^2**, 95.8 px wide at half depth (polygon `front.exposed_underboob`). v14 2783; frontal originals about 2000-2327; 3/4 originals 4156-5585.
- **Base colour = the tan map** of the chosen Q1 option. Under the default soft ramp at the nipple column (e and colour):

  | Below the hem bottom | +0 | +9 | +19 | +38 (fold) |
  |---|---|---|---|---|
  | e | 0.627 | 0.7 | 0.78 | 0.894 |
  | colour | (235, 173, 151) | (233, 170, 148) | (231, 167, 145) | (229, 164, 140) |

  The lower breast never becomes full TAN (RULES 2.2).
- **Shading multiplies the base** (it never sets an absolute colour):
  - **core shadow** 5-8 px just above the crease, up to 50 % toward the local shade tone (about x(0.90,0.86,0.83) at the peak);
  - **lit oval** centred at (713,623.6), 37x14 (her left mirrored), x(1.03,1.11,1.14) at the centre; half strength under the soft default;
  - optional **light line** 1-2 px just under the crease, x(1.02,1.05,1.07) (S reaches x(1.06,1.16,1.24)).
- No specular spots, no airbrush, no dark band, no cast shadow on the ribs in the front view.

### 1d. Bare outline (her right; her left mirrors it)

- **Lateral line:** (655.7,617.2) (655.2,612.7) (655,607.2) (655.3,601.2) (656.2,595.2) (657.5,589.2) (659.6,583.2) (662.2,577.2) (665.4,571.2) (669.3,565.2) (673.9,559.7) (679.2,554.7) (685.2,550.2) (691.7,546.7). Ink up to y 582; above that a soft form edge only. Minimum x 655.
- **Against v14's breast line** (ink centre x 652 / 655 / 656 / 658 / 661 at y 566 / 578 / 590 / 602 / 614): the new line is 17 px medial at y 566, 7 at y 578, 1 at y 590, crosses it near y 592 and is 3-6 px lateral at y 602-614. It stays at least 15 px from the torso side ink (x 634-641), so the two contours never crowd. **Erase** v14's junction ink running into the armpit (x 641-653, y 550-566).
- **Medial line:** (772,605.5) (773.4,600) (774,594) (773.8,588) (772.6,582) (770.4,576) (767,570) (762.6,564.5) (757,559) (750.5,554). Ink up to y 592 (new; v14 has no inner line).
- Soft breast top y 541 (N-38). Bare width 119 px (0.654 NS); height top to fold 102; nipple at 0.627 of the height above the fold.
- In the clothed view the same lines exist under the shirt but are not drawn.

### 1e. Tan (bare art; the pattern follows the clothed shirt)

- **50 % tan line** = hem bottom + w: w 9 on the breasts, thinning smoothly (cosine) to 4 at x 800 between x 770 and 830; it follows the hem fall and runs to the outline ink. y 614.5 at the nipple columns, 612.5 at the centre.
- **MED** (239,181,161): everything the clothed shirt covers. **TAN** (227,160,136): below the line, and the neckline V (RULES w -13, unchanged).
- **Default (RULES_V15 crop row, G3 b):** soft S-ramp, e = 0.4 + 0.6 / (1 + exp(-(d - w) / (80/4.4))); no visible edge.
- **Option C:** a crisp 2 px edge at the same line; the strip above it is MED (DECISIONS L5 Q1) in both images.
- **Option C+:** crisp edge AND the strip painted (246,201,180), as light as the originals' strip (243-252,191-214,162-187), **in the clothed image only**; the bare image keeps MED so the strip is never lighter than the skin the shirt covers. This changes the colour, not only the edge.
- All five originals show a crisp light strip; the user's earlier picks (MED under the shirt, soft T-shirt lines) give the default. This is Q1.

### 1f. K5 and logo

- **Clothed (G2 = B, default):** nipple bumps (709,579) and (891,579), 22x19; ball bumps (686,579), (732,579), (868,579), (914,579), 12x10. Bump bottom to hem top: nipple 5, medial ball 9.5, lateral ball 11.8 (S: 3.7-4.5, 4 and 0).
- **Q3 alternative (follow the curve, S):** her right balls (686,588) and (732,581), her left (868,581) and (914,588): outer ball 9 px lower so its bump touches the hem (2.8 px), inner 2 px lower (7.5 px). In S the outer ball is 9-11 @333 lower, the inner about 2; TR 5-6, R 4.
- **Bare:** balls (698,579), (720,579), (880,579), (902,579); 4 px balls on a 1.5 px bar.
- Bump ink #140B0E, shadow #A9BACB (RULES_V15). Logo after G7: x 866-928, y 521-564, above the bumps as in A, B, S and TR.

### 1g. Shirt form shading (option F, Q4)

- Default **off**: S shows plain white over the bust.
- Option: a faint grey crescent following the bare outline under the shirt, from about 20 px above the nipple into the hem, at most 38 % of (163,166,181); never a slab. A, B and TR show 18-30 px wide crescents starting 19-27 px above the nipple.

## 2. HERLEFT profile (faces image-left). Herright = mirror, u = 1663 - x

Nipple (667,576); bare apex x 663. There is no true-profile original: the heights come from section 0, the depth is an estimate (2b).

### 2a. Side options (the bust must stick out past the stomach, as in every original)

| Option | What changes | Bust leads stomach, bare / clothed knob | Nipple x |
|---|---|---|---|
| **P3 (default)** | stomach contour back 14 px from y 645 to 960, cosine ease back to v14 by y 1060 (waistband 1074 unchanged); navel notch and K2 piercing move with it | **11 / 15** | kept |
| P2 | whole bust 12 px forward; torso = v14 | 9 / 13 | 663 -> 651 (breaks the rule) |
| P1 (not recommended) | no silhouette change below the hem; v14 lower pole and torso; fold on the v14 line (674,640) | -3 / 1 | kept |

- v14 today: the stomach (x 660, y 700-800) is 3 px **ahead** of the bare apex; the clothed shirt flares to x 653.
- **P3 stomach contour** (bare; clothed below the hem is the same): (690,641) (685,665) (681,685) (677,705) (675,725) (674,745) (675,765) (676,785) (676,805) (677,825) (678,845) (679,865) (680,885) (679,905) (678,925) (675,945) (673.9,965) (673,985) (672.1,1005) (670.8,1025) (670.8,1045) (672,1065) (672,1070).
- P3 is a torso-silhouette edit in the clothed and bare herleft and herright: it needs the lead's sign-off and the fix16 outline strokes rewritten (section 4).

### 2b. Lower pole and fold (P3 and P2)

- **Points:** (663.4,584) (663.8,586) (664.8,591) (665.9,596) (667.3,601) (668.9,606) (671,611) (673.3,616) (676,621) (679,626) (682.5,631) (685.6,635) (688.2,638) (690,640); from the apex (663,576).
- **Fold** (690,640): 27 px behind the apex at dy +64. Under P3 this is v14's under-bust line + 14; 20 px below the fold the ribs sit 23 px behind the apex.
- **Depth is an estimate.** The three-quarter study predicts a true-profile projection of 43-70 (advice 50-57). Chord method (breast top at s 50 to the fold): P3/P2 50, P1/v14 43. Rev-1 x-offsets from the turned 9a2d88df silhouette are withdrawn.
- **Crease round the side (P3):** (690,640) (695.9,639.7) (701.7,639.3) (707.5,638.6) (713.4,637.6) (719.2,636.3) (725.1,634.6) (730.9,632.5) (736.8,629.6) (742.6,625.5) (748.5,620.2) (754.3,614.2). It is the front lune's lateral branch seen from the side and ends **on the hem bottom** at dy 38.2, the same as the front's lateral end. P1 crease: same heights from (674,640).
- Exposed lower-pole region: 2066 px^2 (P3); 2225 (P1).

### 2c. Upper pole (bare)

- v14's outer ink edge minus a fullness gain, only from s 8 to s 38 above the nipple (the shared breast top), so the change stays below the collar trim (which meets the contour at s 42-56). The nipple itself (s -8..8) is v14's.

  | s above the nipple | 8 | 10 | 15 | 20 | 25 | 30 | 35 | 38 |
  |---|---|---|---|---|---|---|---|---|
  | px fuller than v14 (outer edge) | 1.5 | 3 | 4.6 | 5.2 | 4.8 | 3.6 | 1.6 | 0 |

- **Points (top to nipple):** (707,538) (700.4,541) (695.2,544) (689.2,547) (684.4,550) (680,553) (675.9,557) (672.4,561) (669,566) (666.5,568).
- Low confidence: the turned TR is fuller still, but it is a turned view.

### 2d. Hem, shirt and print

- **Hem front edge** (663.7,590.5) (666.78,602.5): 1 px outside the bare skin; the corners sit 0.7-3.8 px behind the bare apex and 4.7-7.8 behind the knob tip.
- **Hem top:** (663.7,590.5) (675,590.69) (690,591.55) (705,593.1) (720,595.33) (735,598.22) (750,601.31) (765,604.4) (780,607.48) (795,609.46) (810,609.91) (825,610.36) (834,610.63). Depth z behind the front edge maps to the front's lateral distance d by z = 1.7 d, so the profile hem falls exactly as the front hem (20.1 px by x 834). It ends at x 834, under the arm's front outline (ink 835-838).
- **Hem bottom:** the top + 12, from (666.78,602.5) to (834,622.63).
- **Clothed contour:** above the knob the bare upper pole + 1 px; knob tip x 659 (K5); below the knob (661.5,586.5) (662.6,588.5) (663.7,590.5); below the hem the bare lower pole. The shirt **tucks under the tip** (v14 flared forward to x 653).
- **Print** (RULES bbox x 678-753, y 546-589): scale x0.90 about its top-left and move 6 px back, to about x 684-750, y 546-585, so it clears the knob, the near-ball bump and the new hem top (590.5-593 there).

### 2e. Tan and K5 (profile)

- **Tan 50 % line** = hem bottom + 9: (666.8,611.5) (705,614.1) (735,619.2) (765,625.4) (795,630.5) (825,631.4) (834,631.6). Same rule and options as the front.
- **K5 clothed:** knob centre y 576, height 21, tip x 659; near-ball bump (668,577) 12x10 (Q3 alternative (668,585)). **Bare:** near ball (667,577), d 4.

### 2f. Herright

- Mirror the herleft target (u = 1663 - x): nipple (996,576); fold (973,640); hem front edge (999.3,590.5); P3 stomach contour mirrored.
- herright v14a is not an exact mirror today: it is forward of the mirrored herleft by 9 px at y 560, 9 px at y 565, 5 px at y 595, 5 px at y 600, 6 px at y 605, 7 px at y 610, 7 px at y 615, 7 px at y 620, 7 px at y 625, 6 px at y 630, 5 px at y 635. The build in section 4 (RULES 4.5 amendment) removes this by construction.

## 3. BACK

- No original shows her chest from behind. The widest bare front outline is x 655 / 945, inside the torso sides (634-641 / 959-966), and the arms and hair hide the bust-level torso sides in the back view.
- **No change to the back.** P3 changes only the side-view stomach contour.

## 4. Amendments proposed to the lead (RULES_V15, G1_DECISION and the fix16 curves are not changed here)

1. **G1 chest field (herleft, mirrored for herright).**
   - Problem: G1 runs on the merged base, chest included. Its literal field (PCHIP 451->451, 575.5->590, 614->626, 888->888) squeezes the profile bust: hem top dy 13.9, hem bottom 24.9, band 11, NF 60 against the front's 64, exposed 35.2.
   - Proposed: PCHIP knots 451->451, 530->544.5, 540->554.5, 650->664.5, 660->674.5, 888->888. This is exactly +14.5 over y 540-650 (max deviation 0 px), so the bust keeps 14.5 / 26.5 / 64.
   - **Crop-hem row:** G1's row is 537 +/- 8 below the crown, which is v14 front's own value, not measured on the originals. The target puts the crop hem bottom at 530.5 below the crown (front centre) and 528 (profile), so the profile would fail by 1 px. Proposed row: about **529 +/- 8** (hem bottom at N+25..30, as in the originals).
2. **RULES 4.5 (herright clothed chest restore).**
   - Problem: the restore box (x 895-1015, y 520-600; 610 after G1) is filled from the frozen herright v14a. That would undo every clothed change here (knob, tuck, hem front corner, upper pole), and the box would cut the new hem, which spans y 590.5-617 inside the box (605-632 after G1).
   - Proposed: restore from the **new herleft clothed chest with the print painted out, mirrored** (u = 1663 - x); box x 895-1015, y 520-635 in the post-G1 frame.
3. **P3 outline strokes** (only if the user picks P3, the default): rewrite in `fix16/outline/herleft/bare_curves.json` and `clothed_curves.json` the strokes `bellyF` (y 611-877), `bellyF2` (893-1053), `lowBreastB` (568-674), `nippleB` (542-617), `chestB` (479-579) and the `underbust` hand stroke (690,643.4)->(674,641.2), to the 2b/2c/2a curves; herright mirrored. This is a torso-silhouette change and needs the lead's sign-off.
4. **Herleft print** x0.90 and 6 px back (2d); herright follows through item 2.

## 5. Uncertainties

1. **Breast top and upper pole are low confidence.** The originals crop or hide them; N-38 is set, not measured.
2. **Hem height spread.** The originals range from N+10 to N+24. Revision 2 follows the frontal S (14.5), not the mean (17).
3. **The profile depth is an estimate.** No true side view exists; 27 px comes from the three-quarter study's projection advice (2b).
4. **Perkiness.** The nipple sits at 0.63 of the bare breast height; the A and B crescent tips suggest about 0.76. Not changed; the evidence conflicts.
5. **Torso width.** S measures 0.976 HH at fold level, ours about 1.02 (about 4 % wider). This is small and is not used to explain the bust.
6. **The painted preview is rough.** It is a judging aid, not production art (`tools/mock17.py`).
7. **Line weights and colours** come from 5 JPEG drawings; ranges are given rather than single values.

## 6. Questions for the user

1. **Q1, the tan edge under the crop top.** Your drawings show a crisp, light strip (about 9 px) under the hem, then tan. Our rule (your earlier picks: medium tan under the T-shirt, soft T-shirt lines) fades softly. Choose: **S** = keep the soft fade (default); **C** = crisp edge, strip in the medium tan; **C+** = crisp edge and the strip painted as light as in your drawings, in the clothed picture only (a different colour, not just a different edge).
2. **Q2, the side view.** In our side view the stomach sticks out as far as the nipple; in your drawings the bust clearly sticks out past it. **P3** (recommended) pulls the stomach line back 14 px and keeps the nipple; **P2** moves the whole bust 12 px forward; **P1** leaves it, which still does not look like your drawings.
3. **Q3, the two small bumps beside each nipple bump.** Keep them level (the rule you approved), or let them follow the curve as in your front-on drawing (inner one about 2 px lower, outer one 9 px lower so it touches the hem)?
4. **Q4, shading on the shirt.** Your sitting, bike and standing drawings show a light grey shadow on the shirt following each breast; the front-on drawing is plain white. Add a faint version, or keep the shirt plain white (default)?

## Files

- `CHEST_TARGET.md` (this file) and `target.json`.
- `evidence_sheet.png` (2360x3890). Rows: 1 your originals; 2 ours now; 3 target lines over ours; 4 rough paint of the target next to your front drawings; 5 the front options (C, C+, Q3, Q4) and v14; 6 your standing drawing and the side options P3, P3 bare, P2, P1. Then the legend, what changes in plain words, and the questions.
- `overlays/overlay_{front,herleft}_{clothed,bare}_{1x,2x}.png`.
- `tools/geom17.py` (geometry + `checks()`), `mock17.py` (rough paint), `draw17.py`, `make_overlays.py`, `make_evidence.py`, `make_json.py`, `make_md.py`.
- `prev/`: revision 1 (MD, JSON, sheet, overlays, tools).
