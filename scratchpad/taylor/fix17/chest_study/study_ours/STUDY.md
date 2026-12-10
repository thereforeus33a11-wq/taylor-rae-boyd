# Our art measured the same way (fix17 chest study, group "Our art measured the same way")

Scope: our front v14 (clothed, bare), the rejected v16 chest (clothed_v16chest_shade0, bare_v16chest), herleft v14, herright v14a and back v14 (silhouette only). Every quantity is the one the originals studies measured (study_near_front: 58a6821a = A, 6df88b20 main = B, 6df88b20 top strip = S; study_three_quarter: 9a2d88df panel = 3qA, 7570699c = 3qB), normalised the same way, so the numbers can be read side by side. Original values quoted here come from those two studies' measurements.json. I re-checked one claim myself: 0d02bfb4 is a pixel-identical crop of the 9a2d88df page (page = 0d02 + (1374, 0), mean difference 1.9 grey levels), so it is the same drawing as 3qA.

Not used: renders af7a4a11 and 2ce65b02. Markup 8f87779f was opened once, only to see what the user circled. cb07da2d was never opened.

All paths are under `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/`. "@333" = value x 333/HH. Our front HH is 331, so @333 is raw x 1.006; our side HH is 334, so @333 is raw x 0.997. Within 1 px, raw = @333 for ours.

## 0. Summary for the lead

**Our vertical levels are mostly inside the originals' ranges. What does not match is shape and style.**

**Inside the ranges at the same scale (or v14 at the edge):**
- nipple to fold: v14 66, v16 71 (originals 51-78);
- exposed height at the nipple column: 32 (originals 26-55);
- exposed lune area: v14 2783 px² (frontal originals 1905-2327, 3/4 originals 4156-5585);
- deepest point under the nipple;
- nipple spacing: NS/HH 0.55 (originals 0.50-0.57);
- NS against chest width: 0.56 (originals 0.55-0.60).

So the amount of underboob is **not** the main problem. The lead's note "(a) ours shows only a thin sliver" is true visually, but not by area. It reads as a sliver because of points 1-3 below.

**What is outside the originals, worst first** (sheets 3 and 4 show it at one scale):

1. **The lunes do not close.**
   - In every original, each under-curve's medial end climbs into the hem (0 px gap). That makes each breast a closed round ball, with an inverted-U of sternum skin between the two.
   - Our medial ends stop below the hem: v14 by 14 px, v16 by 21 px.
   - Our medial rise is shallow: 27° (v14) and 22° (v16), against 36-59° in every original except B (23°, the smallest and shallowest).
   - Result: v14 reads as two shallow swooshes trailing toward the middle, v16 as two flat dishes. Neither reads as two separate globes.
2. **The hem arches over each breast instead of bridging.**
   - v14: the peak is 23-58 px medial of the nipple, the hem falls 19 px within 40 px lateral of the nipple, and the centre dip is 7.
   - v16: the peak is at the nipple, the fall is 13 and the dip is 8.
   - Frontal originals: a straight bridge, falling 7-10 (3q) or about 5-7 (S) within 40 px, with a 2-4 (S, 3qB) to 9 (3qA) dip.
   - Our falling hem cuts each lune laterally. The lateral end sits 38-39 px from the nipple; the originals reach 41 (3qB, end under hair) to 62-63 (A, 3qA).
   - The arch hugs each breast like a bra edge. The originals' straight hem says "taut shirt stretched between two projecting breasts".
3. **No breast form shows through the shirt.**
   - Ours is flat white (240,236,237) from the neckline to the hem: no medial contour, no grey-lavender crescent, no form shadow, no K5 bumps.
   - The originals show:
     - each breast's medial contour plus a crescent (161,165,179), 19-27 px above the nipple (A, B, 3qA);
     - the far breast's round form shadow and silhouette (3qA);
     - three barbell bumps per breast sitting on the hem.
   - Without these, our clothed bust reads flat.
4. **In profile the bust barely projects.**
   - Against the top-fold chord, projection is 44-46 px, the bottom of the originals' predicted range of 43-70.
   - But the torso just below the fold is only 10-11 px behind the apex, and the belly (x 661) is 1-2 px **in front of** the nipple apex (x 662-663).
   - The upper slope is a long shallow ramp from the clavicle, 54-57° from vertical (3qA far silhouette: 34°).
   - The lower pole is near-vertical, tucking only 9-14 px from the hem bottom to the fold (3qA: 21-26 @333, a full convex curve).
   - The clothed hem tip flares 8-9 px **in front of** the bare apex. In 3qA the hem end sits 6-9 px **behind** the apex line.
   - Result: our profile bust is a wedge on a flat front, not a round globe. This is the "fuller, rounder, perky" the lead saw.
5. **Under-curve ink and shading.** The originals use:
   - a 1.5-3 px dark red-brown line (42-76,7-21,2-6), tapered and lost in one place;
   - a 5-8 px core shadow above the line;
   - a lit area in the upper middle of the lune (239,177,151) / (231,176,150).

   Ours:

   | | Line | Core band | Lit area |
   |---|---|---|---|
   | v14 clothed | the right hue, but 1 px, uniform and faint at the bottom (L 55-85) | 6 px | none |
   | v16 and both bare fronts | neutral black (18,11,9), 2 px, constant weight | 13 px (v16) | none |

   v16's 13 px band reads as a heavy horizontal stripe.
6. **Bare front shape.**
   - The lateral outline drops almost vertically: 8 px inward over the 45 px from y 575 to 620.
   - It then turns into a flat bottom within 20 px, so the lower-lateral corner is squared.
   - The flat bottom is 35 % (v14) and 50 % (v16) of the chord, against 25-27 % in A and S.
   - The medial side is uninked.
   - Result: a "cup/box" shape, not the originals' round U with a steep medial side.
7. **Context.**
   - The logo sits 15-23 px too low: its bottom is 4-8 px *below* her left nipple, against originals where it ends above the nipple bump.
   - The hem band is 1-3 px thick: 13-14, against 11-12.
   - Our shoulders are 1.46 HH, against 1.20-1.24 HH in the originals (low-medium confidence). The broad frame makes the same bust read smaller.

**v14 against v16:** v16 is further from the originals than v14 on almost every shape number:
- hem top 26 (v14 20; originals 10-23);
- medial end 21 px under the hem (v14 14);
- flat bottom 61 % (v14 43 %);
- chord 89 (v14 105);
- greyer pale strip (229,188,158) (v14 (246,207,175); originals (243-252,191-214,162-187));
- black ink.

v14's levels are a better start. Its shape, hem path, shirt and profile are what need to change.

The lead's notes (a)-(c), checked on ours:
- (a) Partly. Our exposed height at the nipple column (32) and our area are in range. Our hem top is 20 px under the nipple (v14), at the edge of the originals' 10-23 and above A's 10. The lune is cut laterally by the falling hem and medially by the open end. That is why it reads as a sliver.
- (b) Confirmed as differences: ours are not clearly separate (open medial ends), and our hem hugs each breast. "Fuller" is about projection, closure and shirt form, not width. The lune chord is 105 against 100-131.
- (c) Confirmed: our shirt shows no tension or form, and we have no bumps.

## 1. Files, frames, normalisers, method

| view | file | frame | HH | other normalisers |
|---|---|---|---|---|
| front v14 | fix14/front/clothed_v14.png, bare_v14.png | 1696x2528, mirror-symmetric chest about x 800 (her right = image left) | 331 (crown 79, chin 410 ± 4; my 4x check of the chin skin 405-410) | see below |
| front v16 | fix16/chest/clothed_v16chest_shade0.png, bare_v16chest.png | same frame | 331 | same |
| herleft v14 | fix14/herleft/clothed_v14.png, bare_v14.png | 1664x2496, faces image-left | 334 (crown 89, chin 423-424, own 4x check) | - |
| herright v14a | fix14/herright/clothed_v14a.png, bare_v14a.png | measured after mirroring, u = 1663 - x | 334 | - |
| back v14 | fix14/back/clothed_v14.png, bare_v14.png | 1664x2496 | - | silhouette only |

Front normalisers:
- **NS:** nipples (709,579) and (891,579) give 182 = 0.55 HH.
- **Shoulder width (SW):** 483 px, outer arm contour at y 500 (x 559 and 1042), 56 px under the shoulder top. It is 486-490 at y 510-530; the arms angle out below y 540. That is 1.46 HH. The clothed sleeves give the same numbers.
- **Chest width at the nipple row:** torso contour outer edges at y 580 (x 638 and 962) = 324 = 0.98 HH.
- **Rib width at the fold:** y 650 (x 632 and 968) = 336 = 1.02 HH.

Methods (scripts in `tools/`):
- **Hem** (`measure_front.py`):
  - per column, the red run (R>95, R>2.5G, B<75) between y 590 and 668, which also catches the shadowed hem; the logo ends at 587;
  - then walk out over ink (luma<150) for the outer top and bottom edges;
  - band = bottom edge minus top edge, the originals study's convention (A 515/527 → 12).
- **Under-curve** (`measure_all.py`):
  - per column, the darkest pixel between hem bottom + 2 and y 675 (bare: 625-675); ink if luma < 125;
  - followed out from the nipple column until the ink stops;
  - lateral end = the first column where the curve leaves the hem bottom by ≥ 3 px;
  - flat bottom = columns within 2 px of the lowest y;
  - medial rise = angle over the last 10 px of ink;
  - depth/half-chord uses the chord between the two ink ends.
- **Profiles** (`side_profile.py`, `measure_side.py`): per row, the first pixel with luma < 90 from the left (the front contour). The breast top is soft; 530 is used (range 500-535; §8).
- **Colours:** box medians (boxes in the scripts).
- **Exposed lune area** (`lune_area.py`):
  - the area between the hem-bottom line and the under-curve, at @333;
  - originals: from the other studies' traced curves, with the hem taken as level at its nipple-column value;
  - ours: from our true hem path.
- **Ellipse model:** as in the near-front study.

Reading error: ±1 px on inked edges (traced), ±2-3 px on soft landmarks, ±10 px on the soft breast tops.

## 2. Front: size

Her right breast; her left mirrors it exactly. Mirror check: medial ends 824/846/841/843 = 1600 − her-right values.

| px (= @333 within 1 px) | v14 clothed | v16 clothed | v14 bare | v16 bare | originals @333 |
|---|---|---|---|---|---|
| NS / HH | 182 / 0.55 | same | same | same | 0.50-0.57 (A, B, S projected); 3qB 0.53; 3qA 0.64 (upper bound) |
| Visible lune chord (lateral end at the hem → medial ink end) | **105** (671 → 776) = 0.32 HH = 0.58 NS = 0.31 rib | **89** (670 → 759) = 0.27 HH = 0.49 NS | - | - | A 131, 3qA 125, 3qB 102 (lateral end under hair), B ≥ 80, S ≥ 96 |
| Nipple → lateral end | 38 | 39 | 55 (outline at the nipple row, x 654) | 55 | A 62, 3qA 63 (turned), 3qB 41 (± 7) |
| Nipple → medial end | 67 | 50 | 45 (black stroke ends at 754; faint brown tail to 776 = 67) | 48 | 50-70 (B 50, S 69, A 70); 3qB 61 |
| Bare mound width (outline at the nipple row → medial landmark) | - | - | 100 (ink) / 122 (tail) / ~132 (shading edge, fix16 MEASURE) | 103 | not visible in any original |
| Breast top (soft, no ink) | - | - | 525-545 (luma dips to 200 at y 520 and rises to 211 by y 560; ≤ 11 levels) | 535 (fix16 target) | crescent tip 19-27 above the nipple (near-front, low conf) |
| Breast height, top → fold | - | - | 100-120 (110 used) = 0.33 HH | 115 = 0.35 HH | A 99, B 82 (low conf); 3qA far 104 (low conf) |
| Nipple → fold | **66** = 0.20 HH = 0.36 NS | **71** = 0.21 HH = 0.39 NS | 66 | 71 | 55-77 (near-front); 51-78 (3q) |
| Chest width at the nipple row | 324 = 0.98 HH | | | | B 0.84, A ~0.90, 3qB 0.98 |
| Rib width at the fold | 336 = 1.02 HH | | | | B 0.80, A ~0.89 |
| Shoulder width | 483 = 1.46 HH | | | | B 1.21-1.24 (yaw), 3qB 1.20 (puffed sleeves, low conf) |

Ratios against the other normalisers:
- NS / chest width: 0.56 (originals 0.55-0.60).
- NS / shoulder: 0.38 (originals 0.41-0.44).
- Chord / rib width at the fold: 0.31 (3qB chord / torso width 0.31).

## 3. Front: shape

| | v14 clothed | v16 clothed | v14 bare | v16 bare | originals |
|---|---|---|---|---|---|
| Lowest point (fold) | y 645, x 699-719 | y 650, x 701-735 | y 645, x 702-721 | y 650, x 701-735 | - |
| Deepest point vs nipple (medial +) | 0 | +9 | +2.5 | +9 | +5-8 (near-front); 3qB directly under (−5/+8) |
| Flat bottom (within 2 px) / chord | **43 %** | **61 %** | 35 % | 50 % | A 25-27 %, S 25-27 %, B ~54 % |
| Depth below chord / half chord | 0.30 | 0.26 | (bare chord not comparable) | | 0.38-0.63 |
| Lowest point along the chord from the medial end | 64 % | 46 % | | | A 49-51 %, 3qA 63 % (turned), 3qB 55 % |
| Medial rise angle, last 10 px | **27°** | **22°** | 17° | 22° | 36-59° (A 57, S 36, 3q 43-59); B 23° |
| Lateral rise angle, first 10 px | 42° | 42° | near-vertical side, about 80° | about 82° | 3qA near 45-56° |
| Medial end vs the hem bottom above it | **14 px below** | **21 px below** | (no hem) | | **0 in every panel** |
| Gap between the medial ends | 48 | 82 | 92 (black ends) | 86 | B 52, S 56, 3qA 54, 3qB 58; A 30 (yaw) |
| Medial end from the midline | 24 | 41 | 46 | 43 | 26-29 (3q); about 26-28 (B, S) |
| Exposed lune area, px² @333 | 2783 (2785 with a level hem) | 2387 (2647 level) | - | - | S 1905, 3qB 2007, B 2327, 3qA 4156, A 5585 |
| Lune width at half its depth | 88 | 80 | | | S 72, B 80, 3qB 86, 3qA 106, A 114 |

Further shape readings:
- **Perkiness** (front, soft top, low confidence): the nipple sits at 0.60 (v14) and 0.62 (v16) of the top-fold height, so the upper-pole fraction is 0.38-0.40. Originals: 0.67 (3qA far silhouette, 0.62-0.71) and 0.76-0.77 (near-front crescent tip, low confidence).
- **Round vs teardrop:** v14's lune is a shallow asymmetric swoosh, deepest under the nipple, with a long low medial run. v16's is a flat dish with short upturned ends. The bare fronts are squared U's: vertical lateral side, flat bottom, uninked medial side. The originals are round U's with a steep medial side.
- **Pointing:** our nipples sit 55 px medial of the bare lateral outline and the mounds are symmetric, so there is no outward pointing. The originals point mildly outward (nipple 4 px lateral of the chord centre in A; at 59 % of the chord from the medial end in 3qB). Low weight.
- **Projection:** not judgeable from the front; see §8.

## 4. Front: crop top

Values are at the nipple column x 709.

| | v14 | v16 | originals @333 |
|---|---|---|---|
| Hem top ink | 599 → **N + 20** = 0.060 HH = 0.11 NS | 605 → **N + 26** = 0.079 HH = 0.14 NS | 10-19 (A 10, S 15, B 19); 3q 15-23 |
| Hem bottom ink | 613 → N + 34 | 618 → N + 39 | A 22, S 27, B 30; 3q 25-35 |
| Band (bottom edge − top edge) | 14 (12-15 over x 690-800) | 13 (13-14) | 12 (11.9-12.3); 3q 11-12 |
| Red rows | 9-10, with 2 px ink on top and 3 on the bottom | 10 | 7-9 fill, 1.5-2 px ink each side |
| Hem top as a fraction of nipple → fold | **0.30** | **0.37** | 0.13-0.30; 3q 0.28-0.29 |
| Hem bottom as a fraction of nipple → fold | 0.52 | 0.55 | 3q 0.43-0.51 |
| Exposed (hem bottom → fold) | 32 = 0.097 HH = 0.18 NS | 32 | 28-55 (B 32, S 28, A 55); 3q 26-44 |
| Exposed fraction of nipple → fold | 0.48 | 0.45 | 0.51-0.71; 3q 0.51-0.63 |
| Exposed fraction of breast height | 0.29 (top 535-545) | 0.28 | A 0.53-0.55, B 0.39-0.40, 3qA 0.43 (all low conf) |
| Exposed area fraction, ellipse model | 0.24-0.28 | 0.23 | A 0.54-0.56, B 0.36-0.37 (low conf) |
| Hem peak | y 594 at x 732-767, **23-58 px medial of the nipple** | y 605 at x 702-733 (at the nipple to 24 medial) | flat over both breasts (S, 3qA, 3qB) |
| Centre dip below the peak | 7 | 8 | S 2-4, 3qB 4, 3qA 9 |
| Hem fall 30 / 40 px lateral of the nipple | 13 / **19** | 7 / **13** | S 3.5-5 per 30 px; 3q 7-10 within 40 |

Readings:
- **Hem path.** Ours is one arch per breast, an "M"/seagull shape, with a notch at the sternum and steep drops by the arms.
  - The frontal originals (S, 3qB) and the standing 3qA draw a near-straight bridge: flat across both breasts, with a small V at the sternum, falling only lateral to the nipples.
  - A and B arch over the near breast only, because they are 3/4 views (in B a raised arm lifts it).
- **Pale strip** (clothed v14): 8 rows (614-621) of (246,207,175) at the nipple column, crisp, with tan from 623.
  - Medially (x 760-790) there is no distinct pale strip, only light tan (220,179,147).
  - v16: 8 rows (619-626) of (229,188,158), too grey.
  - Originals: 7-10.5 rows at the nipple and 3.5-5 medially, in (243-252,191-214,162-187).
- **Shirt over the upper bust:**
  - flat white (240,236,237); no breast contour, crescent, form shadow or tension streak;
  - grey-lavender (167,164,180) appears only in the side wedges by the arms (x 640-665);
  - the sleeves are short with red cuff bands, as in the originals.
- **Neckline:** the V trim bottom at x 800 is y 542, 37 px above the nipple row = 0.11 HH. Originals: B 0.12, 3qB 0.17.
- **Logo:**
  - The DELIVERY letters reach y 583-587 (box x 845-913, y 540-587), so her left nipple (891,579) sits inside the logo and the logo bottom is 4-8 px below the nipple centre.
  - Originals: the logo bottom is at, or 0-5 px above, the near nipple-bump top, which is about 10-15 px above the nipple centre.
  - So our logo is about 15-23 px too low relative to the nipple (this is the known G7 move).

## 5. Nipple barbells (K5)

None in v14, v16 or the profiles (G2 = B is not applied yet).

Fit check against the originals (3 per breast; nipple bump 22-29 × 20, balls 10-15, centres ±23-25 @333; bump bottoms 0-12 px above the hem top):
- A 20 px nipple bump centred at y 579 ends at 589:
  - 10 px above the v14 hem top (inside the range);
  - 16 px above the v16 hem top (outside it).
- On her left breast the bumps would collide with the DELIVERY letters unless the logo moves up first (G7).

## 6. Skin and tan under the hem

Box medians, her right breast at the nipple column. Swatches are in `sheet5`.

| | v14 clothed | v16 clothed | herleft clothed | originals |
|---|---|---|---|---|
| Pale strip | (246,207,175) | (229,188,158), greyer | (236,198,168) | (243-252,191-214,162-187); PALE_R (248,197,181) chosen |
| Underboob mid tone | (233,162,139), TAN | (217,147,122) | (198,120,95): the side's whole exposed area is in shadow | tan (226-230,153-164,126-137); 3qA (209,151,124) |
| Lit area on the lune | **none** | **none** | none | A (239,177,151); 3qA oval (231,176,150), about 45 × 18 px |
| Core shadow above the crease | (185,115,92), 6 rows (638-643) | (196,122,95), **13 rows** (637-649) | (194,122,96) | (195-215,122-150,91-128), 5-8 px; 3qA (178,135,116) |
| Rib skin below the crease | (234,161,138) | (228,158,132), with a darker band (211,139,114) for 5 rows under the ink | - | 3qA (214,155,125), 3qB (228,167,144); S has a 1-2 px light line (242,184,163) under the crease |
| Sternum skin below the hem | (224,153,126) | same | - | 3qA (215,157,130), 3qB (231,168,142) |

The full RGB column from the hem down is in `measurements.json` → `traces`.

- Ours v14 runs: pale strip, light tan, darker core band, a 1 px line, rib tan.
- The originals run: pale strip, mid tan, a **lit blob**, a core-shadow gradient, a 2-3 px line, then either a light line or a warm halo below it.

The missing lit blob is one reason our lower pole reads flat.

## 7. Ink and shading style for the bust

- **Under-curve ink:**

  | | Width (FWHM) | Colour | Character |
  |---|---|---|---|
  | v14 clothed | 1 px | red-brown: (85,45,33) at the bottom, (47,9,0) darkest at x 736, (83,40,25) medially | uniform, faint along the bottom (L 55-85) |
  | v14 bare (lateral and bottom) | 2 px | neutral black (18,11,9) | constant weight; a separate faint brown tail runs x 760-776 |
  | v16 (both) | 2 px | neutral black (18,11,9) | constant weight |
  | herleft fold line | 2-3 px | (48,14,9), red-brown | the closest to the originals |
  | originals | 1.5-3 px | dark red-brown (42-76,7-21,2-6) | tapered: heaviest medial-lower and lateral-lower, thinner and lighter than the silhouette, lost in one place |

- **Crease line:** ours is a single line like the originals; there is no separate crease line in either.
- **Medial contour:** inked in the originals (A 1.5-3 px, 3qB 1-2 px). It is the line that makes each globe read as separate. Ours has none on the clothed shirt or the bare medial side.
- **Silhouette ink:** ours is 3 px neutral black on the torso and the bare lateral breast outline. Originals: 2-5 px near-black, and 5-7 px on 3qA's far breast.
- **Cel shapes:** ours is a horizontal core band per breast plus flat tan. The originals have a medial-lower cel shadow, a lit upper middle, and shirt crescents and form shadows.
- **Highlights and sweat:** none in ours. The originals have glossy streaks on the ribs and abdomen and sweat drops (abdomen; a trail down the sternum gap in S and 3qB). These are situational: context only for a turnaround.

## 8. Profiles (herleft v14, herright v14a mirrored)

Crop x 600-830, y 470-790; HH 334.

| | herleft | herright (mirrored) | originals (3q study, near-front) |
|---|---|---|---|
| Nipple (bare) | (667,576), tip x 663 | (667,570), tip x 664-665 | - |
| Crown → nipple | 1.458 HH | 1.440 HH | 1.50-1.54 (3qB, G1). G1 moves our profile bust +14.5 |
| Breast top (soft) → fold | 530 → (677,645): 115 = 0.34 HH | same | 3qA far 104 @333 (low conf) |
| Nipple → fold | 69 = 0.21 HH | 75 | 70-78 predicted; 51-78 (3q) |
| Upper-pole fraction / nipple height | 0.40 / 0.60 | 0.35 / 0.65 | 0.29-0.38 / 0.62-0.71 (3qA far silhouette); near-front 0.23-0.24 (low conf) |
| Upper slope from vertical | **54°**, near-straight ramp from about y 500 | **57°** | 34° (3qA far silhouette: 41 out over 60 down) |
| Projection, chord method (top-fold chord to apex) | 44 (max 45.3 at y 573) | 45 (46.2) | 43-70, mid 55 predicted |
| Projection beyond the torso just below the fold (x 673-675) | **10** | **11** | far breast bulges past the rib line in every 3/4 panel (near-front 10-17 raw, 3qA 24-32 raw at about 18°) |
| Projection beyond the belly line (x 661 at y 723-763) | **−2** (the belly is in front) | **−1** | not measured; the bust clearly passes the abdomen in 3qA |
| Lower-pole offsets from the apex, at 10 % steps apex → fold | 0, 2, 3, 3, 4, 5, 6, 7, 9, 11, 14 | 3, 6, 3, 1, 0, 0, 1, 2, 5, 8, 15 (apex is below the nipple) | full convex lower pole |
| Tuck from hem bottom to fold | 9 px over 34 | 14 over 32 | 21-26 @333 over about 40 (3qA: 25-32 raw over 49) |
| Hem top / bottom below the nipple, at the front | 20 / 35 | 26 / 43 | 13-23 / 26-35 |
| Hem band | 12-16 (13-14 at the front) | same | 11-12 |
| Hem slope backward | 0.28 px/px (about 16°) | same | band runs back and slightly down (3q) |
| Hem front end vs the bare apex | **9 px in front** (tip x 654, y 604-612) | **8 px in front** | **6-9 px behind** the apex line (3qA) |
| Shirt contour in front of the bare contour | 1-6 px above the nipple, 9-14 px from y 585 to 610: the shirt tents forward to the hem | 5-8 px below the nipple | taut, pulled under the apex |
| Exposed at the front (hem bottom → fold) | 34 = 0.49 of nipple → fold | 32 = 0.43 | 42-44 tall, 0.51-0.63 |
| Exposed fraction of breast height / ellipse area | 0.30 / 0.25 | 0.28 / 0.24 | 3qA far 0.43 (low conf) |
| Pale strip | 7-9 rows of (236,198,168) | 5-9 rows | 9-10 (3q band) |
| Fold ink | (48,14,9), 2-3 px | lighter at x 700 | dark red-brown 2-3 px |

Readings:
- Our profile bust is a **wedge**: a long straight ramp from the clavicle to the nipple, a near-vertical lower front, and a horizontal fold line drawn back across the side (x 677-751, y 641-647).
- The rib cage and belly below it are as far forward as the nipple.
- The originals' far-breast silhouette (3qA, overlaid apex-aligned at HH 333 in `sheet2`) is a **round globe**: steeper and fuller on top, a convex lower pole tucking back about 25 px, and the flank 20 px behind the apex.
- **herright is not the mirror of herleft:**
  - its nipple is 6 px higher;
  - its lower pole is 4-5 px further forward (x 662 against 666-668 at y 584-612);
  - its nipple is drawn larger and pinker;
  - its hem sits 26/43 below its nipple (herleft 20/35).

  The two profiles disagree with each other.

## 9. Back (silhouette only)

`sheet6`. At the nipple level (back y 572) and the fold level (back y 643), the torso sides are hidden by the hair curtain and the arms. The only contours at those levels are:
- the arm outlines (x 595-610 and 1067-1077);
- the armpit and arm-torso creases (x 645-687 and 1001-1029).

No breast silhouette shows from behind, so there is nothing to compare with the originals. A fuller bust at the originals' 43-70 px projection would still be hidden by the arms. No change is implied.

## 10. Side by side at one scale (sheet3): how ours looks different

Compared against 58a6821a, 6df88b20 (main and strip), 9a2d88df/0d02bfb4 and 7570699c, all at 1 HH = 333 and aligned on the nipple row.

1. **Separate globes against a joined band.**
   - Originals: two round U's hang from a straight hem, with a skin arch between them.
   - Ours v14: two swooshes whose inner ends sink toward the centre under the hem notch, so the lower poles read as one band.
   - Ours v16: two short flat dishes with a 13 px dark band, which reads as a "frown".
2. **The hem bridges, ours hugs.**
   - The originals' hem is a taut straight edge, so the breasts read as pushing it out.
   - Ours is a double arch that follows each breast, so it reads like a bra edge and hides the outer underside.
3. **Volume through the shirt.**
   - Originals: crescent shadows at the medial contours (A), the far breast's round form shadow and silhouette (0d02/9a2d88df), and three barbell bumps per breast on the hem line.
   - Ours: a flat white slab carrying the logo.
4. **Lower-pole lighting.** The originals have a lit middle, shadow gathered at the crease and a fine dark red-brown line. Ours is flat tan with a uniform band and a line that is either faint (v14) or heavy black (v16).
5. **Profile.**
   - Originals: a globe projecting past the rib line, with the shirt pulled under it.
   - Ours: a wedge flush with the belly, with the shirt flaring out at the hem.
6. **Frame.**
   - Ours has broad shoulders (1.46 HH) and a straight torso as wide at the fold as at the bust (1.02 against 0.98 HH).
   - In 3qA and 3qB the rib cage visibly narrows under the bust. That contrast is part of why theirs read fuller.
   - Medium-low confidence: the originals' torso widths disagree with one another (0.84-0.98 HH).
7. **Size is similar.** NS (ours 182; the originals 167-213 at the same scale), the exposed height and the lune area are close. Ours do not read smaller because they are smaller; they read smaller because of 1-6.
8. **Logo:** ours sits low over the nipple. In the originals it sits above the bump row.

## 11. Contradictions and confidence

- **Exposed area:** the frontal originals show less underboob area than our v14 at the same scale (S 1905, 3qB 2007 against 2783 px²). The 3/4 standing/sitting panels show more (4156-5585). So "more underboob" is not a uniform target. Closure and a bridging hem are.
- **Hem top:** v14 (N+20) is at the edge of the originals' range. Near-front says 10-19 and 3q says 15-23, so the two originals studies disagree by about 4 px. v16 (N+26) is outside both.
- **Width:** the near-front and 3q chords (100-131) are lower bounds hidden by the hem and hair. fix16 MEASURE's "0.82-0.90 NS" is a different measure (full width under the shirt); our bare mound is 0.55-0.73 NS depending on the medial landmark.
- **Profiles:** there is no true-profile original. The 3qA far silhouette is at about 18° and the projection numbers are predictions (low-medium confidence). The herleft/herright disagreement is ours.
- **Shoulder width:** the originals' 1.20-1.24 HH comes from a yawed panel (B) and puffed sleeves in a shrug (3qB). Treat the 20 % gap as indicative.
- **Soft landmarks:** our front breast top (525-545) and the side top (500-535) are soft. All perkiness numbers are low confidence, on both sides of the comparison.
- **Our HH:** the front chin reads 405-410. That is ±1 % on per-HH numbers; it does not change any verdict.

Confidence:
- **High:** hem levels, hem path, band, under-curve traces, medial-end gaps, colours, ink widths and hues, the logo position, and the herleft/herright mismatch. All are traced or sampled.
- **Medium:** the exposed-area comparison (the originals' hems are assumed level across the lune) and the profile projection relative to the torso.
- **Low:** breast tops, perkiness, shoulder and torso width against the originals.

## 12. Files

All in `fix17/chest_study/study_ours/`:
- `sheet1_front_ours_annotated.png`: front v14 and v16, clothed and bare, at 2x (crop x 620-985, y 510-680). Traced hem edges, under-curves, ends, nipples, measurement lines and a summary table against the originals.
- `sheet2_side_ours_annotated.png`: herleft and herright (mirrored), clothed and bare, at 2x (crop x 600-830, y 470-790). Apex and belly lines, the top-fold chord and projection, hem levels, hem tip, the 3qA far-breast silhouette overlay and a table.
- `sheet3_compare_originals_vs_ours_HH333.png`: the same-scale comparison. Five original tiles and six of ours, all at HH 333 (shown at 1.5x), nipple rows aligned, our v14 levels as dotted guides, and each tile's own landmarks.
- `sheet4_undercurve_overlay_HH333.png`: all under-curves at @333 with the nipple at the origin, medial to the right, plus hem-bottom ticks and midlines.
- `sheet5_colours_ours_vs_originals.png`: colour swatches.
- `sheet6_back_silhouette_check.png`: the back at bust level.
- `measurements.json`: every number with its method, the traces, the colour columns and the comparison table with verdicts.
- `tools/`: `grid.py`, `measure_front.py`, `measure_all.py`, `side_profile.py`, `measure_side.py`, `lune_area.py`, `write_json.py` and the `sheet*.py` scripts.
- `work/`: the zooms read by eye and the intermediate JSON (`front_traces.json`, `computed_front.json`, `computed_side.json`, `side_profiles.json`, `lune_area.json`).
