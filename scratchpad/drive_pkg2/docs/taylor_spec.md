# Taylor: corrected design spec (v5, rebuilt from the original comic pages)

## Sources and conventions
**Ground truth (original comic art):**
- p1 = 9a2d88df (2459x4322)
- p2 = 33a7fbe2 (828x1455)
- p3 = f0e82b9e (2459x4322)
- The user's close-ups cut from those pages: 12798f63, e588cf40, 7570699c, 3401617f, dbcb6747, eb06e4b5, 682ff3a1, c59e6b45, 6df88b20 (bike, 1099x1501), e0ecdde0.

**Other files:**
- USER = af7a4a11 (1664x2496): a RENDER, not an original (the user, 2026-12-05: "it has deficiencies of its own. Not an original. Its a render of em."). The same family as upload 2ce65b02. Where it and the originals disagree, the originals win (DECISIONS R1).
- V3 = the rejected turnaround, /home/user/kyoko-agent/taylor/v3/*.png.

Coordinates are in each file's own pixels. SAW = measured or seen in the originals; INFER = my inference.

**Orientation:**
- Front view: image-left is HER RIGHT.
- Back view: HER LEFT is image-left.
- A profile facing IMAGE-LEFT shows HER LEFT side; a profile facing IMAGE-RIGHT shows HER RIGHT side.

**User decisions still in force:**
- Glowing aqua eyes with white sclera and a white four-point star.
- Band-aid on HER LEFT knee.
- Strict 90-degree side profiles.
- NO backpack.
- Dry skin, no sweat.
- Neutral standing pose; calm face with the mouth closed as a thin line (no fang).
- Plain light-grey background.
- Dark plum flip-flops.

**Where the originals differ from these decisions:**
- The originals never show a calm face with an aqua iris and white sclera. The calm panels (p2 middle, 7570699c) have fully cyan eyes; the panels with white sclera (682ff3a1, p3 inset) are distressed. The design combines the two.
- Sweat beads on the shirt and gloss streaks on the skin in the originals are dropped because of the dry-skin decision.

## 0. What was wrong (read first)

### V3, rejected: rebuild all four views
- **Figure too short, head too big.** The figure is 6.0-6.2 heads tall; the target is 7.1. The head is 0.167 of the height; the target is 0.141.
- **Legs too short.** Crotch to sole is 2.80 HH (0.47 of height); the target is 3.62 HH (0.51). The thigh is 25% too short and the shin 31% too short.
- **Shorts ride too high.** Navel to button is 0.42 HH; the target is about 0.6.
- **Bust too low, midriff too short.** The hem sits 0.86 HH below the chin; the target is 0.62. Hem to navel is 0.58 HH; the target is 0.81.
- **Too broad and boxy.** Shoulder width is 0.97 of hip width; the target is about 0.85.
- **Invented diagonal bikini-string stripes** run over the hips and the lower back. No such stripes exist; the real band hugs the waistband.
- **Invented pale ring under the cuffs** on the front and sides of the thighs. In the originals the fronts of the thighs are tan right up to the cuff.
- **Invented thigh freckles** on the front, side and back of the thighs. The originals have none there.
- **Body freckles wrong:** too orange (#9F5F46) and too even.
- **Face freckles wrong:** an orange spray (#AB5842-#B96550) in an even block.
- **Tuft drawn as about 8 inked flame petals.** It should be about 20-25 fine, wavy, unoutlined cream strands.
- **Back hem horizontal**, covering the buttocks. It should be a diagonal cheeky cut with a pale freckled crescent under it.
- **Sleeve tan band floats.** A tan gap separates it from the red band; it should touch the red band.
- **No underbust strip.**
- **Style lost:**
  - generic vector linework instead of tapered brush lines with brown interior lines;
  - eyes too big and too close together;
  - soft-glow iris;
  - generic nose with nostrils;
  - pink lips;
  - smooth hair sheets;
  - ahoge drawn as a closed loop in the side views;
  - visor drawn as a baseball-cap bill in profile;
  - maroon visor tabs sticking out in the back view.

### USER image af7a4a11 (a render, see DECISIONS R1): its faults against the originals
**Superseded (2026-12-05):** this section used to say "keep its proportions, face structure and style". The user has
since said it is a render with its own deficiencies. Keep from it only what the originals do not show; proportions are
settled by gate G1 (fix15/g1/G1_DECISION.md) from the originals.
1. (withdrawn: the user image is RIGHT that the waist tan band runs under the tuft; see 7a. Its real faults are the missing band on her left hip and the band colour being too bright.)
2. **Waist band too even.** It is 0.3-0.7 waistband-heights (wb) all along, like a ribbon, and the waistband is almost flat. In the originals the band is a wedge: about 0.2-0.4 wb near the centre and 1-1.5 wb at the hip silhouette, climbing as the waistband rises over each hip.
3. **Tuft too faint, sparse and peach** (#ECC1A3-#FFD5BC). The hair covers only about 1% of the tuft area; in the originals it is 9-14%, in cream #E4D0AA.
4. **Upper-thigh tan wrong.** Broad, flat, bright pale wedges about 1 wb wide sit along the inner leg openings, widest at the crotch (x 650-800, y 1137-1207). The originals show at most a thin sliver there (0.25-0.6 wb), widest at the inner point of the cuff and tapering to nothing at the crotch.
5. **No face freckles.** There is only diagonal blush hatching.
6. **Pose and expression:** floating with feet pointing down, eyes rolled up, mouth open, sweat drops, windblown hair, backpack straps.
7. **Sweat beads on the shirt** are drawn like studs.
8. **Gloves too dark.** About 60-100% of the back of each glove is maroon.
9. **Navel gem is round**; it should be oval.
10. **Front pockets** are drawn as full J-scoops (minor).
11. **Logo** is half hidden by the strap.

**What USER was judged to get right (each item must still match the originals; a render never wins against them):**
- height and leg length;
- face structure, eye shape and visor;
- hair palette, rim light and linework;
- sleeve tan bands touching the red bands;
- underbust strip;
- cuff shape with its angled inner point;
- (withdrawn: the "plain-tan gap" by the tuft is wrong; the strip is continuous under the tuft, see 7a)
- tuft position over the button;
- band-aid position and angle;
- no body freckles on the front.

## 1. Proportions
**SAW in USER:** 7.1 head-heights (HH) from crown to flat bare sole; head = 0.141 of height.

**INFER:** about 7.16 HH to the ground with a flip-flop sole of about 0.06 HH. No original shows her standing full length (p1 is cut at mid-thigh, the bike panel below the knee), so height and leg length come from USER. The torso landmarks in USER agree with the originals.

### Landmarks
Measured down from the crown, in HH and as a fraction of the crown-to-sole height:

| Landmark | HH | Fraction of height |
|---|---|---|
| Ahoge tip | 0.23 above the crown | |
| Eye line, head level | 0.53-0.55 | |
| Mouth | 0.86 | |
| Chin | 1.00 | 0.141 |
| Shoulder top | 1.20 | |
| V-neck point | 1.44 | |
| Crop-top hem at the centre | 1.62 | |
| Waist, narrowest | 2.25 | |
| Navel | 2.43 | 0.342 |
| Waistband top at the hip sides | 2.88 | |
| Waistband top at the centre front | 2.97 | |
| Button | 3.04 | 0.43 |
| Cuff at the outer thigh | 3.29 | |
| Crotch | 3.48 | 0.49 |
| Fingertips (arms hanging) | 3.84 (mid-thigh) | 0.54 |
| Knee (patella centre) | 4.92 | 0.693 |
| Widest calf | 5.62 | |
| Narrowest ankle | 6.50 | |
| Ankle bone (malleolus) | 6.74 | |
| Bare sole | 7.10 | 1.00 |

### Segments (HH)
- Chin to navel: 1.43
- Navel to button: 0.6 (originals 0.51-0.60; USER 0.62)
- Button to crotch: 0.43
- Crotch to knee: 1.44
- Knee to ankle bone: 1.82
- Ankle bone to sole: 0.36
- Legs (crotch to sole): 3.62 HH, about 0.51 of height
- Arm: upper arm 1.00, forearm 0.88, hand 0.72

### Front widths (HH)
- Visor, temple to temple: about 0.75
- Shoulders: about 1.28-1.35
- Waist: about 0.74-0.81
- Hips at the leg openings: about 1.50-1.56
- Each thigh at the crotch: about 0.69-0.72
- Knee: about 0.41-0.44
- Calf: about 0.44
- Ankle: about 0.23
- Shoulder:hip ratio: about 0.85-0.87, so the hips are clearly wider than the shoulders.

USER is about 8-12% broader than the originals (waist 0.81 against 0.69-0.73 HH; knee 0.44 against 0.35-0.39). Keep USER's widths as the maximum. A slight slimming is acceptable; widening is not.

### Pose for the turnaround
- Head level.
- Square-on front.
- Arms hanging about 8-10 degrees out from the body.
- Feet flat, ankle centres about 0.47 HH from the midline, so the feet are under the hips.

All four views share the same crown, chin, crotch, knee and ground heights.

**Canvas numbers (1664x2496):**
- 1 HH = 320 px.
- Crown y 110, chin 430, navel 887, button 1084, crotch 1223, knee 1684, ankle bone 2267, bare sole 2382, ground 2400.

## 2. Art style (what makes it this artist's style)
- **Linework:** near-black (#140B0E) outlines, tapered brush lines of varying weight, about 1.5-2% of the face width. Interior lines are thinner and dark brown (#3D1C13). (Evidence: p1 row y 1120, x 1555.)
- **Cel shading:** one midtone (#D69B81-#D89F84) and one shadow (#B76A4C-#B97C5F). Highlights are hard-edged pale peach (#E9B095). The shadow edge softens near the silhouettes.
- **Rim light:** inside every skin silhouette there is a blue-grey band (#9AA8B8; #CBD5DD on lit skin), then a warm band (#B47357), then the midtone. No glow outside the line. (Evidence: p1 row y 1120, x 1556-1576.)
- **Abs:** shown with soft shadow shapes plus a few short tapered brown strokes: a centre line, the oblique V-lines and the navel crease.
- USER already has this style. Keep it, and do not flatten it into vector art.

## 3. Head and face

### Face shape and features
- **Shape:** narrow face, pointed V chin. A solid black V cast shadow sits under the chin, about 7% of the face width thick. (Evidence: 682ff3a1 x 160-460, y 560-655; p2 at (405,580).)
- **Spacing:** each eye white is about 0.26 of the face width, and the gap between the inner corners is about 1 eye width (wide-set). Eye level to chin is 0.56-0.63 face widths. (Evidence: p2 middle 33a7fbe2, eyes x 352-390 and 428-468.)
- **Eye shape:** angular, a slanted parallelogram.
  - The upper lash band is heavy and nearly straight. Over the iris it is about 1.5% of the face width thick; at the outer corner it thickens to 8-10% and ends in a 2-3 spike wing.
  - There is a brown lid band (#874835) under a thin crease line.
  - A thin lower lid line runs along the outer half.
  - The inner corner is open.
  - (Evidence: 682ff3a1 x 420-600, y 330-410.)

### Eyes (the user's glowing state)
- Sclera white (#E8EEEF), with a cool grey shadow band (#A9ABB1) under the upper lid.
- The iris is a flat, saturated aqua (#1AE7D2), round to oval, with its top 20-35% under the lid. That top part is shaded dark teal, grading #004E39 to #00A48D to #1AE7D2.
- Thin dark-teal outline (#0C5344). No pupil.
- A crisp white four-point star (#F2F8F8) with concave sides sits in the centre, about 0.45-0.5 of the iris width.
- The lash line directly above the iris is tinted teal.
- No blurry halo.
- (Evidence: 682ff3a1 iris x 440-485, y 377-402; p3 inset column x 1950.)

### Brows, nose and mouth
- **Brows:** black, blade-like strokes, thick at the inner part and tapering outward, with a separate short dash beyond the outer end. Calm target: relaxed brows. (Evidence: 682ff3a1 x 440-560, y 313-348.)
- **Nose:** no nostrils. At body scale it is a tiny tip highlight (#F4AE97) plus at most a small side-plane shadow wedge.
- **Mouth (calm):** one thin, tapered dark line about 0.2 face widths long, with no lip colour.
- **No fang (user correction, Dec 4; overrides the earlier fang rule):** the closed mouth is one thin ink line with no tooth showing. The old originals show a tiny white fang at HER LEFT mouth corner (p2 middle (417,556); p1 (2036,558); c59e6b45 (718,312)); the user dropped it, because the smile teeth below replace it.
- **Teeth when she smiles (user, Dec 4; reference 6791624c):** normal upper teeth, but the two front teeth are slightly prominent (a little buck) with a small clear gap (diastema) between them. A bit "country". No fang: these smile teeth replace it. The neutral turnaround keeps the mouth closed, so this applies to expression sheets and smiling panels only.

### Face freckles (fix)
SAW: small, irregular, mixed-size dots in dark reddish-brown.
- Cores: #91422C-#9C5A4C at face scale, darkest #6E3831-#5F322C. Never orange, never black.
- Size: median diameter about 1% of the face width, largest about 1.6-1.9%.
- Placement: a band directly under each eye from the inner to the outer corner, densest right under the lower lid and thinning down to about nose-tip level. A sparse scatter of 6-8 dots crosses the nose bridge.
- Count: about 20-30 visible per cheek in p1, many more in the close-ups. Target: about 30-50 per cheek in clumps, not an even grid or block.
- They sit on top of the blush.
- (Evidence: p1 x 1950-2010, y 470-515 and x 2065-2145, y 475-535; 682ff3a1 cheeks x 185-300 and x 400-540; p3 x 1750-2300, y 4120-4300.)

### Blush
- Soft, airbrushed, terracotta-rose (centre #BD6F59), across both cheeks and the nose bridge, from under the eyes to about 0.25 face widths below them.
- The calm p1 face has no hatching; use at most very light hatching. (Evidence: p1 row y 500, x 2084-2156.)

### Hair
- **Colours:** base #EBD8B8, highlight #FAF8F1, khaki shadow #B1916F, deep shadow #755A41, icy-blue rim #CFDCE3.
- **Rendering:**
  - long, straight, broad ribbon locks with hard-edged khaki shadow shapes;
  - sharp white streaks along the lock edges;
  - thin tapered strand lines;
  - pointed tips and a few stray strands;
  - a white highlight band following the crown.
- **Length:** with no wind the hair hangs straight, and the tips reach the waist, between the lower ribs and the navel, no lower. (Evidence: p1 tips y about 1100 vs navel y 1090; c59e6b45 tips y 600-630 vs navel 715.)
  - USER's windblown hair is a pose artefact. In the back view the lower back must show between the hair tips and the waistband.
- **Face lock:** one thick lock (about 0.10-0.12 face widths wide) with a white highlight stripe runs from under the visor near the centre, past the nose bridge, across HER RIGHT cheek (image-left in the front view) to the jaw. Her left cheek has only thin strands. (Evidence: p1 from (2090,370) to (1940,560); 682ff3a1 from (430,240) to (180,620).)
- **Ahoge:** a single thin ribbon (about 2% of head height) that rises about 0.2 HH from the crown, arches over, and ends in a tapered free tip. Its sideways span is about 0.26 HH. It is an open hook, never a closed loop or curl.
  - The tip falls to HER LEFT: image-right in the front view, image-left in the back view. (Evidence: p1 apex (2138,145), tip (2220,235). p3 sitting has it on the other side, so the majority rule applies.)
  - V3 front was about 40% too big.

### Visor
- Headband-style, worn at the hairline and pushed back; the crown hair shows above it.
- From the front it is a curved two-tier strip split by ONE thin black seam 55-60% of the way down. Height 0.3-0.4 face widths; width 0.9-1.13 face widths.
- Colours: red #C82522. The shadow-side end (image-left in every panel) is maroon #79122C; the lit end is #D13E3E. A thin mauve rim (#A85D6C) runs along the bottom edge.
- It casts a crisp skin-shadow band (#B76A4C) on the forehead.
- In 3/4 views the lower tier tapers to a point at the temple.
- INFER for the profile: a SHORT brim that reaches about the brow ridge, never a cap bill.
- INFER for the back: the long hair covers the strap, so no red shows behind. (Evidence: 682ff3a1 column x 400 and x 200.)

## 4. Torso and top
- **Shirt:** white cropped ringer tee (#EEEEEE, shadow #A9BACB), loose fit. Short sleeves end at mid upper arm.
- **Red trims:** collar V, one sleeve band each, and the hem band. They are all the same width (about 0.035 head) and the same red (#B52E25).
- **Collar:** the V-point is about level with the top of the bust, about 1.44 HH below the crown.
- **Hem:** crosses the bust at about mid-height, so the lower curve of both small breasts is bare. Bare midriff.
- **Logo:** red (#B73028) bold hand-lettered capitals: JIM'S with the apostrophe, and DELIVERY directly below it at about 0.4 of the cap height of JIM'S, sharing its left edge.
  - It is on HER LEFT chest (image-right in the front view).
  - Its top-left corner sits just right of the V-point, level with it or slightly below.
  - It stays above the hem.
  - (Evidence: p1 bbox x 1985-2084, y 751-834, with the V at about (1955,705); 7570699c x 815-875, y 615-689.)
- **Sweat beads:** the circles over the bust (6df88b20 x 600-680, y 490-520) are sweat beads, not studs. Leave them out (dry).
- **Underbust tan strip:** a pale strip (#E8C3A8; #E0B08C in shade) directly under the red hem on the bare underside of each breast, 0.7-1 times the hem height, faint at the centre. Crisp edge, no ink. (Evidence: p1 x 1770, y 747-756; 7570699c x 820-920, y 736-766.)
- **Upper-arm tan bands:** a pale band (#F3D0B0) directly touching the bottom of each red sleeve band, 1-1.3 times its width, with a crisp edge, then tan (#E4A087). There is no tan gap between them. (Evidence: 7570699c line (1000,590)-(1060,720): red y 628-636, pale y 640-653, tan from 656.)
- **Navel piercing:**
  - A small silver ball (#A3A1A8) sits above the navel, separated from it by a small gap.
  - The navel is a teardrop shape, pointed at the top.
  - A red gem (#C4201D), oval and about 1.5:1 tall, sits in a thin silver bezel about 1.6 times the ball's width, flush in the lower part of the navel.
  - (Evidence: 12798f63 ball x 555-578, y 386-408; bezel x 545-580, y 432-482.)
- **Freckles:** none on the chest, belly or the fronts of the arms in any original. Shoulders and upper back get a light natural dusting (section 8).

## 5. Gloves
- Red fingerless gloves, identical on both hands.
- Lit planes are bright red (#B62E22-#CC2927); shaded planes are maroon (#7D1D2F), roughly half and half.
- The finger tubes end just past the base knuckles, and the thumb is bare from its first joint.
- A wide, separate, folded wrist cuff in the same red sits there, about 1/4 of the glove's length. (Evidence: 7570699c x 1150-1450, y 590-780; p1 x 1880-2080, y 1180-1330.)

## 6. Shorts
- **Denim:** slate/periwinkle (#61729D, shadow #4C5B7E, light #6C7DA2), flat cel shading, with a few fold lines.
- **Rise:** extremely low. The waistband top dips to its lowest point at the centre front, where a closed silver shank button (#B3ADB0) sits on a small tab at the top of the pubic mound. The band rises toward each hip bone. A short fly line runs from the button.
- **Belt loops:** at each front hip, at each side, and one at the centre back.
- **Front pockets:** only a short curved notch near each hip; no full J-scoop.
- **Back:** no back pockets in any original.
- **Cuffs:** the hem is turned up into a pale whitish-blue cuff (#C7D1E2, shade #8194B5).
  - Front: widest at the outer thigh. It narrows inward and ends in an angled point before the crotch; from there the leg opening rises diagonally to a short crotch with no cuff. (Evidence: p1 x 1805-1960, y 1400-1460; 6df88b20 x 683-797, y 900-930.)
  - Back: the cuff shows only on about the outer third to half of each hem, at the outer hip. Across the buttock toward the crotch the hem is a plain dark edge. (Evidence: dbcb6747 cuff x 240-520 then a plain edge down to the crotch at about (600,440); p1 middle panel x 464-771, y 1747-1833.)
- **Leg openings:**
  - Front: a very short side seam (about 0.28 head from the waistband top to the bottom of the cuff at the outer hip). The hem rises about 12-20 degrees from the crotch to the outer thigh.
  - Back: a high cheeky cut. Each hem runs diagonally from high on the outer hip down to the crotch. INFER for standing: about the lower third of each buttock is bare (the bent-over panels show 40-50% bare at the lower outside). (Evidence: dbcb6747; p1 middle panel hem points (464,1747) to (930,2290).)

## 7. Tan lines (the main fix)
Colours and edges:
- Pale skin is a light sand-peach (#E5C4AA on the waist band; range #DDB79B-#EDCAB2). It is less saturated and more yellow than the tan (#D89F84 lit, #B97C5F shaded). It is NOT white.
- Edges are crisp (a 1-3 px step at turnaround scale), with no ink outline.
- Wet speculars inside the bands (#F6E8DE) are dropped (dry).

### 7-USER. One even band along every edge of the shorts (user correction, Dec 4; overrides 7a heights and 7d)
The user marked the hips and leg openings of front_v6 and sent the originals 34f934ad (crotch close-up on the bike), 58a6821a (sitting, legs spread), 24536e9f (abs), 47a9aab9 (from below), 54c7567f / de98bf99 / e7c77282 (buttocks from behind and side-back) and 05b4bed0 (page 1).
- **Rule:** the untanned skin is ONE crisp pale band of the SAME width hugging every edge of the shorts: along the waistband from hip to hip and round the lower back, and along both leg openings (inner thigh from the crotch, under the cuff, round the outer hip). Clearest in 58a6821a x 380-900, y 780-1120.
- **Hips:** the waist band keeps its width all the way to the hip outline. It must NOT rise into a wedge or flare up the hip side (front_v6's fault).
- **Leg openings, front:** the band follows the leg opening as one smooth line from the crotch to the outer hip. The folded cuff flaps lie over it, so it does not zig-zag around the cuff tips.
- **Width at turnaround scale (about 2300 px crown to sole):** about 18 px on both the waist and the leg openings (about 0.5 of the waistband height).
- **At the back:** the leg-opening band widens into the broad freckled buttock crescents (7e), because the cheeky cut rides up. The waist band crosses the lower back at about 16-18 px.
- **Colour:** pale follows the local tan's cel shading: tan lit (228,162,138) → pale (243,204,172); tan shade (188,116,90) → pale (210,168,136). Crisp edge, no ink.
- Implemented in v7: `front_v7.png`, with the tool `tanband.py` in the scratch folder.

### 7a. Waist band, front (CORRECTED by the user, page 2 bottom-right panel)
**SAW (user-pointed reference: page 2, bottom-right panel with the navel piercing and "THROB", 8cf32e8e x 585-828, y 880-990):**
- One CONTINUOUS pale strip sits directly on the waistband's top ink line, from hip to hip, with no tan between it and the waistband.
- It does NOT break at the pubic area: the tuft is drawn ON TOP of the strip, and pale skin shows between the hairs right above the waistband.
- Height: thinnest at the centre under the tuft (about 3-5 px on a ~28 px waistband, about 0.15-0.2 wb), growing toward each hip (about 9-10 px, 0.35 wb, at the panel's edges) and tallest at the outer hip silhouette (about 0.75-1 wb on page 1).
- Colours in that panel: tan above #C16A4E / #C07454 / #E0997D; strip #E9AA89, #F4C5A9, #E7BB98 (between hairs), #F7CEB0. Crisp top edge, no ink.

**Evidence (column samples, 8cf32e8e):** x 615 strip #DEA98A-#E9AA89 over tan #C16A4E; x 660 #FFD2B5/#F5C7A6; x 705 (between tuft hairs) #E7BB98/#DAB892; x 735 #DBA47D; x 800 #F7CFB5/#F3CEB3; x 815 #F5BEA0-#F7CEB0 over tan #E0997D.

**Earlier reading, withdrawn:** v5 first read 12798f63 as "plain tan around the tuft, band breaks at the pubic area". That close-up has heavy central shading; the page-2 panel shows the strip clearly continuous. The user's complaint was that an earlier fix ERASED THE HAIR to make the line continuous. Correct: continuous strip AND the tuft kept on top of it.

### 7b. Waist band, sides and back
- Continuous over the hips and all the way across the lower back, hugging the waistband top.
- On the lower back it is about 0.5-0.8 wb (#EAC7AC against tan #D69C81). (Evidence: p3 top-left x 300, y 776-808; eb06e4b5 y 520-560.)
- It is never a diagonal string or strap stripe.

### 7c. Pubic tuft (keep, fix the style)
- **Colour:** pale straw-cream strands (cores #E4D0AA, darker ochre edges #C4A886). No ink outline; never peach or pink.
- **Size:** about 4.3-4.5 button-diameters wide and 2-3 button-diameters (1.5-2 wb) tall.
- **Position:** centred over the button (within 0.3 button-widths). Its base is cut off by the waistband top at the low point of the dip, so it appears to grow from under the denim.
- **Form:**
  - about 20-25 separate, fine, tapered, wavy strands with 1-3 kinks, some forked;
  - the central strands are tallest and near-vertical, the outer ones short and splayed along the waistband;
  - overall a small fan or flame with a ragged top;
  - tan skin clearly shows between the strands;
  - wispy, not bushy; hair covers about 9-14% of its bounding box.
- **Evidence:** 12798f63 x 380-537, y 763-838 (button about 35 px); p3 box 813-950 x 3740-3818; p1 1638-1720 x 1270-1330.
- **Profile:** a few cream wisps at the belly contour just above the waistband.
- **Back view:** none.

### 7d. Upper thighs, front (SUPERSEDED by 7-USER: an even band along both leg openings)
- **SAW (old reading, withdrawn):** the front surface of each thigh directly under the cuff is ordinary tan, often with the cuff's cast shadow. There is no pale band across the front of the thigh and no freckles. (Evidence: p1 x 1840 below the cuff, #DFAD97 fading to #DCA58D; 6df88b20 x 720, tan #E2A087 directly under the cuff.)
- **Pale skin in a standing front view:**
  - A THIN sliver (#DEC2A7; #D7AF87 in shade) along the inner diagonal edge of each leg opening. It is widest at the cuff's inner point (about 0.25-0.6 wb) and tapers to nothing at the crotch. (Evidence: 6df88b20 from (683,930) to (640,970); p2 bottom-right x 637-670, y 995-1025.)
  - A small pale wedge (#E0AF8C) at the outer hip, just beside or under the cuff's outer end, joining the waist band. (Evidence: 6df88b20 x 800, y 903-911.)
- **INFER:** these bands widen around the inner thigh and become the broad buttock crescents at the back. p3 sitting, with the legs spread, shows the inner-thigh band about 1 wb wide (#EED0B8) with freckles toward the buttock end. A standing front view shows only the sliver.

### 7e. Buttocks, back and profile
- **SAW:** directly under each rear hem lies a pale crescent of untanned skin (#DEB596; range #D5A884-#E0B598). Tan below it is #C28468, shading to #B7785B.
- **Shape:** it follows the hem from the outer hip down to the crotch. It is thinnest at the outer hip (about 7-8% of buttock width) and widest toward the crotch (25-30%). Mid-buttock it is about 15%.
- **INFER at standing scale:** about 1-1.3 cuff-heights mid-buttock, about 2 near the crotch, about 0.5 at the outer hip.
- **Edge:** crisp, about 1.5% of buttock width.
- **Evidence:** p1 middle panel, column scans x 460 (1771 to 1877), x 700 (1811 to 1954), x 820 (1879 to 2096); dbcb6747.
- **Side-back:** the crescent is narrower (about 45-50 px in p1 bottom-left; #E9C5A9 lit, #D6A986 in shade) and rises with the hem toward the hip. (Evidence: 3401617f; p1 line (600,3290)-(640,3420).)

## 8. Body freckles (v13 rule: natural distribution)
The user, 2026-12-04: "her freckles look off. They lay on her lower buttocks but not the rest of it? Seems odd. On humans, naturally it doesnt do that." The old rule (freckles ONLY in a band under the rear hem, copied from the comic close-ups) made the bare view look stencilled: a hard-edged band of dots exactly where the hem used to be, and none on the rest of the buttocks. It is retired.

**How real freckles behave (research):**
- Freckles (ephelides) are mostly genetic (MC1R variants, fair skin, light hair) and brought out by sun.
- They are tiny (usually under 3 mm), light to mid brown, irregular, in uneven clumps and gaps, with mixed sizes and tones. They are not a grid and have no hard boundary.
- They are densest on sun-exposed skin (mid-face, nose, cheeks, shoulders, upper back, arms). In a well-freckled person they can spread across the body, fewer and fainter on covered skin.
- They darken in summer and fade in winter.
- They do NOT follow clothing edges. A tan line changes the skin tone under them, not where they are: the same freckles carry on across the tan line, just with less contrast on tanned skin.

**Her freckle map (one continuous field per body area, the same field in the clothed and bare images):**
- **Face:** clusters of small dark reddish-brown dots under each eye and a few across the nose bridge, on a soft rose blush (section on face freckles). Unchanged.
- **Buttocks (comic canon, kept):**
  - The freckles cover the whole of both buttocks as one natural field.
  - Densest over the lower and outer curve (where the comic shows them, right under the rear hem).
  - Thinning gradually upward and toward the cleft, with sparse, fainter dots over the upper buttocks.
  - They also thin out a short way onto the tanned lower curve and the outer hip, and stop before the gluteal fold and the backs of the thighs.
  - No edge of the field lines up with any hem or tan line.
  - In the clothed version, the shorts simply hide part of this field: the visible crescent shows its densest part, and a few dots carry on onto the tan below it. In the bare version the whole field shows.
  - Density (v14, corrected): the v13 numbers (6-10 per 50x50 px at the peak) were far too low and made the canon crescent disappear. The densest zone, the lower and outer curve that the clothed crescent shows, must read as the same dense, sandy stipple of mixed sizes as the comic close-ups (dbcb6747, 3401617f, eb06e4b5) when they are scaled down to turnaround size: roughly 25-45 visible dots per 50x50 px there, many touching or in small clumps. From there the field thins gradually and irregularly upward and toward the cleft to a light sprinkle of about 3-8 per 50x50 px at the top of the buttock. The exact calibration lives in the shared freckle tool (fix14/freckles/README.md); use it so all four views agree.
- **Shoulders and upper back (sun-exposed, never shown in the originals):**
  - A light, sparse dusting over the tops and backs of the shoulders and between the shoulder blades, fainter than the face.
  - It is one irregular field centred on the shoulder tops. It carries on across the sleeve tan line onto the outer and back surface of the upper arm, down to about a third of the way to the elbow, at reduced contrast on the tan. Freckles do not stop at a sleeve line, and sun-exposed skin has at least as many as covered skin.
  - It must never form a row, an arc or a band that follows the body outline, a tan line or a garment edge. Its density varies smoothly, with clumps and gaps, and the silhouette simply cuts it off.
- **Nowhere else:** none on the belly, chest, fronts of the arms, forearms, thighs, knees or shins. The originals show those areas clearly with no freckles.
- **Colour:** warm dark grey-brown on pale skin (cores #5E4438-#73513F, small faint dots #876A59-#9D7865, typical #8F6655). On tan skin the same dots show with less contrast (about 40-60% strength). Not orange.
- **Size:** soft, anti-aliased, round-to-irregular dots, median about 1.8 px and up to about 3.5-4 px at turnaround scale, never hard square pixel blocks. They must read as freckles at 1x (v13's 1-2 px grey specks read as dust). Mixed tone: most mid warm brown, some darker, some faint. Clumps and gaps, no even spacing.

## 8b. Natural skin (v13)
- **Covered skin keeps its form.** The untanned areas under the crop top and shorts have the same light, shadow, core shadows, highlights and anatomy as the tanned skin around them. They are just lighter and a little pinker/peachier (#F3D3B8 lit, #E2B394 in shade, #CFA080 in the darkest folds). They are never a flat beige patch that reads as fabric or underwear.
- **Tan line edge:** crisp but natural (a soft step of about 1-2 px at turnaround scale, not a vector-hard cut). It follows the garment outline from the clothed version exactly (crop top with its short sleeves and V-neck, the shorts' waistband and leg openings, the glove cuffs).
- **Palms and soles** are naturally paler and pinker than the backs of the hands and the tops of the feet, regardless of tan (canon: pinker soles).
- **Hands (fingerless gloves):** pale from the wrist to just past the base knuckles, with the thumb pale to its first joint. The fingers beyond the glove line are tan.
- **Feet (flip-flops):** a Y-shaped pale strap mark on the top of each foot from the gap between the big toe and the second toe out to both sides of the foot. Toes and the rest of the top of the foot are tan all the way to the tips (no sock look).
- **Pubic hair:** a small, soft-edged tuft of fine cream-blonde wisps, growing down and in toward the centre, sparse at its edges. It is not a solid block or a rectangle and has no hard outline.
- **No stray marks:** no specks, dirt bands, smudges or texture blotches anywhere on the skin. The only dots on her skin are the freckles above.

## 9. Legs and feet
- **Band-aid:** on HER LEFT knee (image-right in the front view).
  - An opaque strip with rounded ends and an aspect ratio of about 4.5-5:1.
  - An outlined, roughly square pad sits slightly toward the upper end.
  - Colours: light #BB9A80/#D3B8A2, mid #AE8972, shade #856C5D, thin brown outline #564A3F.
  - It lies diagonally across the front-inner face of the kneecap, rising toward her outer side at about 40 degrees (toward image-right in the front view). Its length is about the kneecap width.
  - (Evidence: 6df88b20 from (585,1240) to (650,1178), 82x17 px; p3 x 1630-1710, y 3550-3610.)
- **Flip-flops:**
  - Dark plum: lit #57252E, shaded #381637, underside #42141F.
  - The thong strap is about the width of the big toenail, with the post between the big and second toes.
  - The sole is about 1.3 times the strap width thick.
  - Bare toes.
  - (Evidence: p1 (350,370) and (450,380); e0ecdde0.)

- **Soles (untanned):** the undersides of her feet are pale, not tanned (user note; evidence: e0ecdde0 right panel).
  - Colour: the same pale as her tan-line strips: local tan plus about (+12..16, +35..44, +33..38) RGB. Measured sole (230,183,150) against the neighbouring lit tan (219,148,117).
  - Lifted foot: the whole sole and the underside of the heel are pale.
  - **Side views (user, Dec 4; reference fb855a25, the pedal foot on the left):** a separate pale cel tone, lit (238,195,167) shading to (212,170,140). It runs along the whole bottom contour of the foot at a steady 10-12% of the foot height, with a crisp edge and no ink line. It thins to a rim under the toes and wraps up the back of the heel. Tool: `solepaint2.py`.
  - **Back view:** a small pale dome cap at the bottom of each heel, about 14 px tall at the centre and tapering to nothing at the sides.
  - Standing foot: the pale skin wraps up from the sole as a soft band. It is tallest on the back of the heel (about 35-40% of the heel height), thin along the outer edge (a few px), and widest under the lifted inner arch. Its upper edge is soft (a short gradient), not an inked line.
  - Shows in: the back view (bottom of each heel above the flip-flop), both side views (a band along the lower edge of the near foot, rising up the heel back). Not visible in the front view.

## 10. Per-view visibility

**Front:**
- Logo on the image-right chest.
- Closed mouth: thin line, no fang.
- Face lock on the image-left cheek.
- Ahoge tip at image-right.
- Band-aid on the image-right knee.
- Tuft over the button.
- One continuous pale strip on the waistband, the same width from hip to hip (7-USER), with the tuft drawn on top. No wedge rising up the hip sides.
- The same pale band along both leg openings, from the crotch under the cuffs to the outer hips.

**Her left side** (she faces image-left):
- Logo visible on the near chest, foreshortened.
- Closed mouth: thin line, no fang.
- Near cheek with thin strands only.
- Band-aid on the front of the near knee.
- Ahoge arches toward the viewer.
- Waist band tallest over the hip, wrapping to the back.
- Tuft wisps at the front contour.
- Pale freckled crescent under the diagonal rear hem at the back of the profile.
- Pale band under the front of the leg opening (narrow), widening into the crescent at the back.
- Pale sole band along the lower edge of the near foot, rising up the back of the heel.

**Back** (her left is image-left):
- Ahoge tip at image-left.
- Hair to the waist, with the lower back visible.
- The cropped tee ends under the hair: no shirt hem or white shirt shows between the hair tips, only bare back skin (shade tone under the hair).
- No red visor showing.
- Continuous lower-back band.
- Diagonal cheeky hems with the cuff only at the outer hip.
- Two freckled crescents.
- No band-aid visible.
- Pale untanned skin at the bottom of each heel, just above the flip-flop.

**Her right side** (she faces image-right):
- Thick face lock across the near cheek to the jaw.
- Logo and band-aid hidden.
- Ahoge arches away from the viewer.
- The same waist and buttock treatment as her left side.
- The same pale sole band along the lower edge of the near foot and up the heel back.

## 11. Recommended reference images for the edit model
- **Front:** image 1 = af7a4a11; image 2 = 12798f63 (tuft and waist strip; the strip continues under the tuft, see 7a); image 3 = 682ff3a1 (white-sclera aqua eye with star, freckles, blush, visor). Copy only the eye, freckles and blush from image 3, not its expression.
- **Both sides:** image 2 = 3401617f; image 3 = dbcb6747.
- **Back:** image 2 = dbcb6747; image 3 = eb06e4b5, which shows the lower-back band.

My working crops are in /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/spec/synth/.

## 12. Per-view prompts and checklists

### side_herleft_prompt

Image 1 is the finished front view of this character. Draw the same character with the same height, leg length, proportions and comic art style, in a strict 90-degree side profile facing image-left, so we see HER LEFT side. She is about seven heads tall; her legs from crotch to sole are half her height. Images 2 and 3 are original close-ups of her shorts and buttocks.
Standing straight, arms hanging at her sides, feet flat in dark plum flip-flops pointing image-left, plain light-grey background, dry matte skin.
Head: one eye with white sclera, flat aqua iris and white four-point star; small nose; closed line mouth (no fang); freckles and soft blush on the cheek under the eye; only thin hair strands on this cheek. Red visor worn like a headband at the hairline, short brim just past the brow. Thin open arched ahoge on the crown. Long straight blonde hair down her back to the waist.
Shirt: white crop top with red collar and hem band, the hem crossing mid-bust so the underside of the small bust is bare; red JIM'S DELIVERY logo on the near chest, foreshortened. Red sleeve band with a pale skin band right below it. Red fingerless glove.
Shorts: very low slate-blue denim. The waistband dips low at the front and rises over the hip bone; a pale sand band hugs its top edge, tallest over the hip and continuing round to the lower back. A few cream-blonde wisps show at the front belly contour just above the waistband. Pale-blue rolled cuff around the outer thigh. The rear leg opening runs diagonally from the short side seam down toward the crotch, leaving the lower curve of the round buttock bare: right under the rear hem is a pale crescent speckled with small dark grey-brown freckles that thin out just below it. The front and side of the thigh are evenly tanned up to the cuff.
Beige band-aid diagonally on the front of the near knee.

### side_herright_prompt

Image 1 is the finished front view of this character. Draw the same character with the same height, leg length, proportions and comic art style, in a strict 90-degree side profile facing image-right, so we see HER RIGHT side. She is about seven heads tall; her legs from crotch to sole are half her height. Images 2 and 3 are original close-ups of her shorts and buttocks.
Standing straight, arms hanging at her sides, feet flat in dark plum flip-flops pointing image-right, plain light-grey background, dry matte skin.
Head: one eye with white sclera, flat aqua iris and white four-point star; small nose; closed line mouth; freckles and soft blush on the cheek under the eye. One thick blonde lock runs from under the visor across this near cheek to the jaw. Red visor worn like a headband at the hairline, short brim just past the brow. Thin open arched ahoge on the crown. Long straight blonde hair down her back to the waist.
Shirt: white crop top with red collar and hem band, the hem crossing mid-bust so the underside of the small bust is bare; the near chest is plain white. Red sleeve band with a pale skin band right below it. Red fingerless glove.
Shorts: very low slate-blue denim. The waistband dips low at the front and rises over the hip bone; a pale sand band hugs its top edge, tallest over the hip and continuing round to the lower back. A few cream-blonde wisps show at the front belly contour just above the waistband. Pale-blue rolled cuff around the outer thigh. The rear leg opening runs diagonally from the short side seam down toward the crotch, leaving the lower curve of the round buttock bare: right under the rear hem is a pale crescent speckled with small dark grey-brown freckles that thin out just below it. The front and side of the thigh are evenly tanned up to the cuff.
The near right knee is plain tanned skin.

### back_prompt

Image 1 is the finished front view of this character. Draw the same character with the same height, leg length, proportions and comic art style, seen from directly behind; HER LEFT side is on image-left. She is about seven heads tall; her legs from crotch to sole are half her height. Images 2 and 3 are original close-ups of her shorts and buttocks from behind.
Standing straight, arms hanging at her sides, feet flat in dark plum flip-flops with heels visible, plain light-grey background, dry matte skin.
Hair: long straight pale cream-blonde hair in broad pointed locks with khaki shadow shapes and white streak highlights, hanging straight down to the waist; the lower back shows between the hair tips and the shorts. The thin ahoge arches over the crown with its tip falling toward image-left. The back of the head is all blonde hair; the visor is hidden under it.
Shirt: back of the white crop top with a red collar band at the nape, red hem band and red sleeve bands, a pale skin band right below each sleeve band. Red fingerless gloves with wide wrist cuffs.
Lower back: a pale sand band hugs the top edge of the waistband all the way across.
Shorts: slate-blue denim with a centre seam and one belt loop at centre back, no back pockets. Each rear leg opening runs diagonally from high on the outer hip down to the crotch, so the lower third of each round buttock is bare. The pale-blue rolled cuff shows only on the outer-hip part of each hem. Right under each hem lies a pale crescent of untanned skin, thinner at the outer hip and widest toward the crotch, densely speckled with small dark grey-brown freckles of mixed sizes that thin out just past its lower edge. Below that the buttocks and backs of the thighs are evenly tanned.

### checklist_front

- HEIGHT: head (crown to chin) is about 0.14 of crown-to-sole height (7.0-7.2 heads to the sole). FAIL if 6.5 heads or fewer.
- LEGS: crotch sits at 0.48-0.50 of height from the crown; crotch to sole is at least 0.50 of height. Thigh (crotch to knee) about 1.4 HH, shin (knee to ankle bone) about 1.8 HH.
- Knee centre at about 0.69 of height; navel at about 0.34; button about 0.6 HH below the navel. The shorts sit very low, not at the waist.
- Crop-top hem about 0.6 HH below the chin; bare midriff from hem to navel about 0.8 HH; underside of the small bust bare below the red hem.
- Fingertips of the hanging arms reach mid-thigh, about 0.35 HH below the crotch.
- Hips (at the leg openings) clearly wider than the shoulders, ratio about 0.85-0.9; slim waist; figure no broader than the user image.
- PUBIC TUFT PRESENT: fan of about 20-25 fine, wavy, unoutlined cream-blonde strands, centred directly over the button, rooted at the waistband top, about 4-4.5 button-widths wide. Not erased, not shortened, not peach, not inked petals.
- Skin under and between the tuft strands is ordinary tan. The pale waist band does NOT run under or through the tuft.
- WAIST BAND: pale sand band directly on the waistband top over each hip, wedge-shaped: tallest at the outer hip silhouette (about 1-1.5 waistband heights), thinning toward the centre. The strip continues unbroken under the tuft (thin there), the tuft drawn on top. No diagonal bikini-string stripes.
- Waistband dips visibly toward the button and rises over each hip.
- UPPER THIGHS: the front of each thigh directly under the cuff is ordinary tan, with no horizontal pale band. Only a thin tapering pale sliver along the inner diagonal edge of each leg opening, plus a small pale wedge at the outer hip beside the cuff end. No broad pale wedges at the crotch.
- No freckles on the thighs, belly, chest or arms.
- FACE FRECKLES: clusters of small dark reddish-brown dots of mixed sizes directly under each eye and a few across the nose bridge, on a soft rose blush. Not orange, not an even block, not hatching only.
- Eyes: white sclera, flat bright aqua iris with a dark-teal top under the lid, crisp white four-point star in the centre, no pupil, no soft glow ring. Angular winged eyes, wide-set (gap about one eye width).
- Calm face: relaxed brows, eyes looking ahead, mouth closed as one thin line with no lip colour and no teeth showing (no fang). Nose without nostrils. Black V shadow under the chin.
- Hair straight and hanging, tips at about waist/navel height; thick lock across the image-left cheek; thin open-hook ahoge with its tip at image-right, about 0.25 HH tall.
- Visor: two-tier red band at the hairline with one thin seam, maroon at the image-left end, crown hair visible above it.
- Full red JIM'S over smaller DELIVERY on the image-right chest, starting just right of the V-neck point; shirt plain white, no beads or studs; no backpack or straps.
- Sleeve bands: one red band each, with a pale skin band directly touching it below (no tan gap). Thin pale strip under the crop-top hem.
- Band-aid on the IMAGE-RIGHT knee: beige strip about 4.5-5:1 with a central pad, tilted about 40 degrees rising toward image-right.
- Navel piercing: small silver ball above the navel; oval red gem in a thin silver bezel inside the navel.
- Gloves: red fingerless, maroon only on shaded planes, wide folded wrist cuffs.
- Rolled pale-blue cuffs widest at the outer thigh, ending in an angled point toward the inner thigh.
- Feet flat on the ground under the hips in dark plum flip-flops; standing straight and square-on; arms hanging relaxed.
- Style matches the user image and originals: tapered black brush outlines, cel shading, blue-grey rim band inside the silhouette, not flat vector art. Dry skin with no sweat drops or wet streaks. Plain light-grey background.

### checklist_herleft

- Faces IMAGE-LEFT in a strict 90-degree profile; only one eye visible.
- Same height as the front: crown, chin, crotch, knee and ground at the same y. Head about 0.14 of height (about 7.1 heads); legs crotch to sole at least 0.50 of height; knee at about 0.69 of height.
- Band-aid visible on the near (left) knee, beige, diagonal, on the front of the kneecap.
- JIM'S DELIVERY logo visible on the near chest, foreshortened.
- Mouth closed as a thin line, no teeth or fang showing; no pink lips; nose without nostrils.
- Near cheek has only thin hair strands; the thick face lock is not on this cheek. Freckles and soft blush on the cheek under the eye.
- Eye: white sclera, flat aqua iris, white four-point star.
- Visor: headband at the hairline with a SHORT brim reaching about the brow; not a baseball-cap bill.
- Ahoge: thin open arch from the crown; not a closed loop or curl.
- Waist band hugs the waistband top, tallest over the hip and continuing toward the lower back; no diagonal string stripes.
- A few cream tuft wisps at the front belly contour just above the low waistband.
- Rear leg opening runs diagonally from the short side seam down toward the crotch; the lower curve of the buttock is bare, with a pale crescent directly under the hem.
- Freckles: dark grey-brown, mixed sizes, dense in the crescent, thinning just below it; none on the front, side or back of the thigh.
- Front and side of the thigh tanned right up to the cuff; no pale ring around the thigh.
- Small bust with its underside bare below the red hem; flat belly; round buttock clearly projecting.
- Pale skin band touching the red sleeve band; red fingerless glove.
- Hair straight down the back to the waist, not longer.
- Feet flat in dark plum flip-flops pointing image-left.
- No backpack, dry skin, plain light-grey background, same comic linework and cel shading as the front.

### checklist_herright

- Faces IMAGE-RIGHT in a strict 90-degree profile; only one eye visible.
- Same height as the front: crown, chin, crotch, knee and ground at the same y. Head about 0.14 of height (about 7.1 heads); legs crotch to sole at least 0.50 of height; knee at about 0.69 of height.
- Thick blonde face lock runs from under the visor across the near cheek to the jaw.
- Logo NOT visible (near chest plain white); band-aid NOT visible on the near (right) knee.
- Mouth closed as a thin line, no pink lips; nose without nostrils; freckles and soft blush on the visible cheek.
- Eye: white sclera, flat aqua iris, white four-point star.
- Visor: headband at the hairline with a SHORT brim reaching about the brow; not a baseball-cap bill.
- Ahoge: thin open arch from the crown, tip going away from the viewer; not a closed loop or curl.
- Waist band hugs the waistband top, tallest over the hip and continuing toward the lower back; no diagonal string stripes.
- A few cream tuft wisps at the front belly contour just above the low waistband.
- Rear leg opening diagonal; the lower curve of the buttock is bare, with a pale crescent directly under the hem.
- Freckles: dark grey-brown, mixed sizes, only in and just below the crescent; none on the thigh.
- Front and side of the thigh tanned right up to the cuff; no pale ring around the thigh.
- Small bust with its underside bare below the red hem; flat belly; round buttock clearly projecting.
- Pale skin band touching the red sleeve band; red fingerless glove.
- Hair straight down the back to the waist, not longer.
- Feet flat in dark plum flip-flops pointing image-right.
- Mirrors the her-left-side view in height and proportions; no backpack, dry skin, plain light-grey background, same comic style.

### checklist_back

- Seen from directly behind; ahoge tip falls toward IMAGE-LEFT (her left).
- Same height as the front: crown, crotch, knee and ground at the same y. Head about 0.14 of height (about 7.1 heads); thighs separate at about 0.49 of height; legs crotch to sole at least 0.50 of height.
- Hair straight, in broad pointed locks with khaki shadows, ending at the waist; the lower back is visible between the hair tips and the waistband (hair does not reach the shorts).
- No red visor band across the back of the head and no maroon visor tabs sticking out at the sides.
- Continuous pale sand band directly along the waistband top across the whole lower back (about 0.5-0.8 waistband heights); no V or diagonal string stripes.
- Each rear leg opening runs diagonally from high on the outer hip down to the crotch; the lower third of each buttock is bare. Hems are not horizontal and do not cover the whole buttock.
- Pale crescent directly under each hem, thinner at the outer hip and widest toward the crotch.
- Freckles: dense dark grey-brown stipple of mixed sizes in each crescent and just below it; none below the gluteal fold or on the backs of the thighs; not orange.
- Pale-blue rolled cuff visible only on the outer-hip part of each hem; the rest of the hem is a plain dark edge.
- Shorts: no back pockets; centre seam; one belt loop at centre back.
- White shirt back with a red collar band at the nape, red hem band and red sleeve bands; pale skin band directly under each sleeve band.
- Red fingerless gloves with wide cuffs on both hands; arms hanging.
- Backs of the thighs and calves evenly tanned; no band-aid visible.
- Heels in dark plum flip-flops, feet flat.
- No backpack, dry skin, plain light-grey background, same comic linework and cel shading as the front.

### Open questions (not shown in any original)

- No original shows her standing full length: total height, leg length, ankles and flat feet come only from the user image (7.1 heads to the sole).
- No original shows a strict profile of the face or visor: nose and lip profile and brim depth are inferred (short brim reaching about the brow ridge).
- No original shows the back of her head: how the hair falls from behind, its exact length at the back, and how the visor strap is hidden are inferred.
- No original shows her standing from behind or in profile: the rear hem angle and how much buttock shows (about the lower third) are inferred from bent-over and side-back panels.
- No original shows the upper back or shoulder blades: no tan lines there besides the sleeve-band tan; a light natural freckle dusting on the shoulders and upper back (section 8, v13).
- No original shows a calm face with aqua iris and white sclera together (user decision): eye rendering comes from distressed panels 682ff3a1 and the page-3 inset, and the calm mouth from page 2 middle and 7570699c.
- No original shows the inner-thigh tan band in a neutral standing front view: its width there (a thin tapering sliver) is inferred from the bike panel and page-2 bottom-right.

## 13. Front build notes (v5)

- Base: nano-banana-pro edit of the user image (af7a4a11), then hand fixes in code: hip tan wedges on the waistband, a fine cream tuft, an underbust strip, inner leg-opening slivers, arm bands under the sleeve trims, darker clustered face freckles, pale blue-grey cuffs, cel shading and denim tone transferred back from the user image (aligned), muted rim light, sweat-bead circles removed, her right glove relit.
- Not changed: hair length reaches about the top of the shorts (originals: about navel level). J-shaped pocket lines kept (originals: short notches).

## 14. Front v6 (front_v6.png), changes after v5

- Waist strip: continuous from hip to hip along the top of the waistband, as in page 2 bottom-right. About 6 px at the centre, about 8 px beside the tuft, rising into the hip wedges. The tuft is drawn on top of the strip; the strip shows between the hairs.
- Tuft: redrawn as fine, tapered, wavy cream strands fanning from under the waistband, about 4.3 button-widths wide and 1.5 tall; no dark outlines.
- Hair tips behind her left waist: three locks of different lengths instead of the regular sawtooth; the inner lock on image-left ends in one pointed tip.
- Flip-flops: each strap end now runs down the side of the foot into the sole (no floating tabs).
- Shading and denim from the user image (max-darkness combine, no double shading). Gloves relit. Sweat beads removed. Logo-area specks smoothed.
