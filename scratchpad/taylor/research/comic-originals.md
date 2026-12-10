# How the original comic pages draw Taylor's tan lines and body freckles

Scope: ground truth for style ("always go back to the OG images"). Everything here was measured on the user's pages and close-ups with Python (PIL, numpy, OpenCV). **SAW** = measured or seen. **INFER** = my reasoning, not measured. Cross-references to the sibling research files (tan-physiology.md, freckles.md) are labelled as such. I did not source anything about real skin myself.

Work folder: /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og/
- Evidence sheet (8 labelled crops): /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og/comic_tan_freckle_evidence.jpg
- Scripts: prof.py (colour profiles), edge.py, crescent.py, classify.py (pale/tan map), freck.py, freck2.py (freckle detector with signed distance from the tan line), cover.py (density and ink coverage per distance band), dotstats.py, dotmin.py, match.py, match2.py, spec_test.py, all in that folder.
- Crops, detection overlays and JSON dot lists: og/crops/ (for example fk2_p1L.png/.json, fk2_p1R, fk2_p1bot, fk2_p3midR, cls_*.png pale/tan maps).

Sources (in /root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/): p1 = 9a2d88df (2459x4322), p2 = 33a7fbe2 (828x1455), p3 = f0e82b9e (2459x4322); close-ups 12798f63, e588cf40, 7570699c, 3401617f, dbcb6747, eb06e4b5, 682ff3a1, c59e6b45, 6df88b20, e0ecdde0, 54c7567f. Coordinates are in each file's own pixels.

---

## 0. Before using any number: which files are "original", and at what resolution

1. **p2 is the native resolution; p1 and p3 are about 3x upscales.** 2459/828 = 2.97 and 4322/1455 = 2.97. Spectral test (spec_test.py): energy above 1/3 of the Nyquist frequency is about 1% in p1 and p3 against 11% in p2. So every edge in p1/p3 is blurred by about 3x. A tan line that is 1-2 px in p2 measures 5-12 px in p1/p3. **SAW.**
2. **The close-ups are not plain crops.** Multi-scale template matching puts them at about 1.93-1.97x native (scale 0.507-0.52 to p2-native). Match scores: 0.71-0.79 for 12798f63, e588cf40, 7570699c, 682ff3a1, 6df88b20, e0ecdde0; only 0.53 for eb06e4b5, and 0.40-0.62 for dbcb6747 and 3401617f. **SAW.**
   - eb06e4b5 carries an "AI-generated content" label in its bottom-left corner.
   - dbcb6747 and 54c7567f are the same file (identical md5). The page's creature is removed and the area repainted.
   - In 3401617f the tentacle is removed and the buttock outline completed.
   - Colours are shifted against the page at the same spot (dbcb6747 mapped to p1 with scale 1.55 and offset (-5,1595)): R +7..+10, G -1..-8, B -2..-9, so the close-ups are redder and more saturated. Examples: crescent page #DBB293 vs close-up #E2AD8B; tan page #C08064 vs #C9785B. 7570699c vs p2 is shifted the same way, more mildly.
   - Freckle dots in dbcb6747 are more orange-brown (median darkest pixel #A27560 on pale, #99664B on tan) than on the page (#997663, #97634E).
   - **Use the pages for colour and freckle density. Use the close-ups only for shape.**
3. **Scale (head heights, HH).** Turnaround: 1 HH = 320 px.
   - p2 middle panel: HH ≈ 210 px (native). SAW: crown y≈372, chin y≈588.
   - p1 standing panel: HH ≈ 360 p1 px. SAW: crown y≈265, chin y≈625.
   - p3 sitting panel: HH ≈ 460 p3 px (INFER, ±10%, the head is tilted).
   - p1 middle (bent-over buttocks) and p1 bottom-left (side-back) panels show no head. INFER from hip width (1240 p1 px, hips about 1.3-1.45 HH): **HH ≈ 850-950 p1 px**. I use 900, so p1-middle px × 0.36 ≈ turnaround px. Treat every HH figure for those two panels as ±10%.

---

## 1. Tan lines: where they are and how they are drawn

### 1.1 Every place pale (untanned) skin shows in the pages (SAW)

| Place | Evidence | Width (perpendicular to the garment edge) | In HH | At turnaround (HH 320) |
|---|---|---|---|---|
| Upper arm, directly under the red sleeve trim (both arms) | p1 (2200, 820-930): pale y 840-858, edge 858-868; p2 native line (522,655)-(535,690): pale 670-677 | p1 ≈ 19 px; p2 ≈ 7-8 px | 0.035-0.055 | ≈ 11-17 px |
| Inside the raised sleeve opening (armpit side) | p1 line (1650,660)-(1790,640): pale #EAC7AC at x 1734-1750 | small patch | – | – |
| Underbust, directly under the crop hem | p1 (1790, 754-766); p2 bike x=340, y 955-957; **absent** at p2 x=300 (tan right under the hem) | p1 ≈ 12 px (0.9-1.2x the hem-band height); p2 ≈ 3 px; intermittent | ≈ 0.03 | ≈ 8-11 px where present |
| Front waist strip on top of the waistband | p1 x=1600 (pale 1252-1260 above the ink); p1 x=1790 (1324-1332); p2 bottom-right x=660 (pale 941-946, 1 px edge at 940/941) | p1 6-10 px; p2 3-10 px on a ~28 px waistband (thinnest at the centre front, widest toward the hips) | 0.02-0.035 | ≈ 5-11 px |
| Lower back, on top of the rear waistband | p3 x=300: pale y 776-806, edge 806-812 | ≈ 30 p3 px | – | – |
| Inner thigh along each leg opening (sitting, legs apart) | p3 lines (895,3935)-(1000,4014) and (745,3917)-(640,3917) | 22-40 p3 px | ≈ 0.05-0.09 | ≈ 15-28 px |
| Rear crescent under each hem, bent over | p1 middle panel; distance-transform thickness | lens-shaped. Left cheek: 72-118 px outer-mid, 128 px max inner-mid, 53 px near the crotch, 20 px at the outer end. Right cheek: 25 px near the crotch, rising to 77 px mid-outer, 24-28 px at the outer end | max 0.085-0.14; ends 0.02-0.03 | max ≈ 27-46 px; ends ≈ 7-10 px |
| Rear crescent, side-back view | p1 bottom-left, columns x 480-940 | 22-53 px, max 50-53 mid-span, tapering both ends | ≈ 0.055-0.06 | ≈ 18-19 px |
| Covered buttock skin (shorts pulled aside) | p3 middle-right panel, x 1990-2459, y 1450-2100 | large area. The leg-opening tan line is a smooth curve across the lower part | – | – |
| Soles and heel | p1 top-left panels and e0ecdde0 (right panel) | whole sole and the back of the heel pale | – | – |

Places the comic **never** shows bare: the shoulders, the upper back and the chest under the tee, the hands under the gloves, and the top of the foot under the flip-flop strap. The skin inside the V-neck above the collar is tan (p2 middle: tan right down to the red collar trim).

### 1.2 Colours (SAW): one consistent pale and one consistent tan

| | Hex | HSV | CIELAB |
|---|---|---|---|
| Pale, lit (p1 arm, p3 covered buttock, p3 lower back, p1 raised-arm patch; all within ±3) | **#EAC7AC** (234,199,172) | H 25°, S 0.26 | (83, 9, 18) |
| Pale, lit, other panels | p2 arm #F0CCB6; p3 inner thigh #EED0BB; p1 side-back #E7BFA5; p1 middle crescent #DBB293-#E6C3AD (part in shade) | | |
| Pale, in cel shade | **#D5A987** (p3 x=2120, y 1986-2040) | | |
| Tan, lit | **#D79E82-#D89F84** (p1 arm 870-930, p3 2300/2420, p3 lower back) | H 19-20°, S 0.40 | (70, 18, 23) |
| Tan, in shade | **#B27355-#B47659** (p3 x 2120-2250); #C08064 on the p1 middle crescent | | |

- Lit tan/pale per-channel ratio: **(0.92, 0.79, 0.75)**, almost the same in every panel (p2 arm 0.96/0.81/0.79; p3 0.92/0.79/0.75; p1 side-back 0.91/0.79/0.74).
- In shade: tan-shade/pale-shade ≈ (0.85, 0.70, 0.66).
- Pale-shade/pale-lit = (0.91, 0.85, 0.78). Tan-shade/tan-lit = (0.84, 0.75, 0.68).
- ΔL* ≈ 11-13 (lit) and 17 (shaded side). a* roughly doubles (8-9 to 18-22), b* rises 4-5.
- In words: the pale skin is lighter, less saturated and a touch yellower; the tan is darker and clearly redder. It is never white, grey or pink.

### 1.3 Edge (SAW)
- **At native resolution the tan line is a hard cel step of 1-2 px** with no ink line. Examples: p2 arm, 677 (241,195,171) to 678 (226,170,147); p2 waist, 940 (211,149,124) to 941 (241,185,158); 7570699c (2x), 660 to 662.
- In the 3x pages the same edges measure 10-90% widths of 4.6-7 px (p3 tan line, x 2200-2420), 6-12 px (p1 crescents) and about 8-10 px (p1 arm). That is the upscaler's blur, not the art.
- In HH: 1-2 native px at HH 210 is about 0.005-0.01 HH, so **about 1.5-3.5 px at turnaround scale**.
- No darker or red rim on the tan side. p2 native and p3 show none. One p1 crescent (x 420-580) has a zone 12-30 L darker just below the line, but that zone is full of freckles and form shading; it does not recur elsewhere, so it is not a drawn device.

### 1.4 How shading crosses the tan line (SAW)
- The pale areas have their own lit and shade tones, and **the cel-shadow shapes run straight across the tan line**. Only the base tone changes. Evidence: p3 x=2120 runs pale-shade #D5A987 (y 1986-2040), then the line, then tan-shade #B47659 (y 2124 on), inside the same diagonal shadow; it is lit pale #EAC7AD and lit tan #D79E82 further right (x 2250-2420). Evidence sheet tile E.
- Highlights (the wet specular blobs) also sit on top of both tones.
- The p1 middle crescent darkens toward the hem (L 177 just under the hem to 190 at the tan line), which reads as the hem's cast shadow.

### 1.5 How the comic places the bands (SAW, plus INFER on intent)
- A pale band appears **directly against every garment edge**: sleeve trim, crop hem, waistband top and leg openings. There is never a tan gap between the garment and the pale skin. INFER: the artist draws each garment slightly displaced from where she tans, so the line always shows. That is a visual convention, not a physical necessity.
- Widths differ by place. Front waist and underbust are the thinnest (about 0.02-0.035 HH). Sleeves are about 0.035-0.055 HH. The inner thigh is about 0.05-0.09 HH when seated. The rear crescent is the widest (0.085-0.14 HH when bent over, about 0.06 HH side-back).
- The rear crescent is **lens-shaped**: thickest somewhere mid-span, tapering at both ends. It is not monotonic toward the crotch, and it is asymmetric between cheeks within one panel (left max 128 px, right 77 px).

---

## 2. Body freckles: where, how dense, what they look like

### 2.1 Where they appear (SAW)
1. **p1 middle panel, both rear crescents.** Dense stipple in the pale crescent that carries on across the tan line onto the tan below. Evidence sheet tiles A and B.
2. **p1 bottom-left (side-back).** A diagonal cloud over the upper-outer curve of the buttock, **mostly on the tan**: 102 of 118 detected dots are on tan. The pale strip there is thin (tile C).
3. **p3 top-left (from below, motion-blurred).** Small clusters at the hems on both cheeks, along the edge of the pale wedge and onto the tan.
4. **p3 middle-right (shorts pulled aside).** A **sparse, faint field on the normally covered skin**, denser toward the outer side (tile D). A denser cluster at and across the leg-opening tan line (tile E).
5. **p3 sitting.** A fine stipple patch on the under-buttock and inner thigh at the lower end of each leg-opening band, on both the pale band and the tan beside it (tile F). Dots 2-5 p3 px, median 3.2.
6. **Face, in every face panel.**

**None** on the belly, chest, fronts of the arms, forearms, fronts of the thighs, knees, shins, feet or lower back. The detector found ≤0.4 per 50x50 page px there, and every hit I inspected was a false positive: sweat drops, line tips, hair, the piercing. Regions checked: p1 belly, p1 left arm, p1 thighs, p3 abs, p3 lower back, p3 sitting thighs. Shoulders and upper back are never shown bare, so the comic says nothing about them.

### 2.2 Density versus distance from the tan line (SAW, p1 middle panel, p1 px)
Signed distance: negative = pale side, positive = tan side. "Coverage" = fraction of skin area covered by dot pixels, which does not depend on scale.

| Band (p1 px) | Left cheek: dots per 50x50 / coverage | Right cheek | ≈ turnaround px |
|---|---|---|---|
| pale, ≥20 px inside | 6.5-6.9 / 10.1% | 6.7 / 13.3% | crescent core |
| pale, last 20 px | 3.7 / 6.1% | 4.3 / 5.7% | 0-7 px inside |
| tan 0-20 | 3.2 / 5.6% | 2.8 / 5.7% | 0-7 past the line |
| tan 20-40 | 2.3 / 3.1% | 1.8 / 1.4% | 7-14 |
| tan 40-60 | 1.75 / 1.6% | 0.4 / 0.1% | 14-22 |
| tan 60-80 | 0.7 / 0.8% | 0.4 / 0.3% | 22-29 |
| tan 80+ | ≈0 | 0 | beyond ≈29 |

- By distance from the **hem** (left cheek): 4.0 at 0-20 px, 4.3-5.1 at 20-80, 3.3 at 80-100, 1.9-2.9 at 100-140, 1.5 at 160-200, about 0.2 beyond 200. The peak is a little **inside** the crescent, not right at the denim.
- So the field **crosses the tan line and fades over about 60-80 p1 px** (about 0.07-0.09 HH, about 0.6-0.8x the local crescent thickness), halving roughly every 20 p1 px.
- **Along each crescent:** the right cheek has **no** freckles on its inner third toward the crotch (x 1040-1220); all its dots are on the outer two thirds. The left cheek has none in the last ~60 px at the crotch end and is sparse at the extreme outer end.
- **Side-back (p1 bottom-left):** a broad, sparse cloud on the tan: 1.0-2.1 per 50x50 (1.2-3.1% coverage) from 0 to about 140 px past the thin strip, 0.4 per 50x50 (0.5%) beyond, and fading by about 180 px.
- **Covered skin (p3 middle-right):** 0.4-0.9 per 50x50 p3 px, **about 1.2-1.5% coverage**, roughly 1/7-1/8 of the crescent core. A few of those hits are false positives near the censor bars. Densest toward the outer side, sparse toward the cleft. Across the line: about 1 per 50x50, 2% coverage.
- **Covered-skin dots are also fainter.** Relative darkness (bg L - core L)/bg L is 0.16-0.17 there, against 0.23-0.30 in the p1 crescent.

### 2.3 Size, shape, spacing (SAW)
- **Diameter (equivalent circle), page px:**
  - p1 crescents: median 5.5-6.0, p10 3.6-3.9, p90 8.8-10.4, max 13-15.
  - p3 covered skin: median 6.3. p1 side-back: 5.8. p3 sitting stipple: 3.2.
  - Face: p1 standing 3.0 (p90 5.3); p3 eye close-up 5.8; p2 native 1.6 (p90 3.3).
  - **Dot size changes only about 2x across about a 10x change in zoom**, so the artist draws freckles with a near-constant brush of about 1-3 native px. That is screen-space stipple: a stylization.
- **At turnaround scale:** scaling the p1 crescent dots physically gives median ≈ 2.1 px, p90 ≈ 3.6, max ≈ 5. The artist's own size at a standing-figure scale like the turnaround (p1 standing face) gives median ≈ 2.7, p90 ≈ 4.7.
- **Shape:** irregular, slightly elongated blobs. Bounding-box aspect median 1.2, p90 1.7-1.8. Mixed sizes (coefficient of variation 0.35-0.52), with some 2-3-dot merges. Soft-edged in the 3x pages.
- **Spacing:** nearest-neighbour median 12.5-12.8 p1 px in the crescent, which is **1.9-2.1 dot diameters**. Side-back 2.8; covered skin 4.6; face 3.3.
- **Clustering:** Clark-Evans R ≈ 1.0-1.2 inside each field: close to random scatter on top of a smooth density gradient. Not a grid, and not strongly clumped. Side-back R = 0.83, mildly clustered.

### 2.4 Colour (SAW)
- Darkest pixel per dot (dots ≥5 px):
  - Pale side: p10 #7B5E4C / #735C4C, median #997663 / #99755F.
  - Tan side: p10 #784B38, median #97634E / #8F624F.
  - A few near-black outliers (#251C18-#413735).
  - Covered skin (p3): median #C4A089, p10 #665142 (fainter).
- They act like a **multiply layer**: the dot core is about (0.69, 0.66, 0.65) × the local pale skin and (0.74, 0.68, 0.66) × the local tan. That makes them grey-brown, never orange, and they take on the hue of the skin under them.
- **Relative contrast is the same on tan as on pale** (0.28-0.32 for dots ≥6 px). The absolute L drop on tan is about 90% of that on pale.

---

## 3. What the comic does that matches real skin, and what is stylization

Real-skin statements below come from the sibling files (tan-physiology.md, freckles.md), not from my own sourcing. The comparison is my INFER.

**Consistent with real skin (as the sibling files describe it):**
- Pale skin is lighter and less saturated; the tan is darker and warmer.
- The tan line lies on the surface, and the body's light and shade run across it.
- The tan side has no dark or red rim (a settled line).
- Freckles cluster where the skin is exposed, cross the tan line and fade out over a short distance rather than stopping at it.
- Freckles avoid the inner, self-shaded end of the crescent near the crotch and cleft.
- No body freckles on the belly or arms in the comic (that one is a style choice, but not an implausible one).
- Soles are pale.

**Stylization or departure from real skin:**
- **Hard 1-2 native px step at every edge**, including edges real skin would show as a soft ramp. tan-physiology.md §3.2 gives 13-65 px ramps for a riding-up leg opening or crescent and 40-130 px for a crop hem. The comic always uses a crisp cel step.
- **A pale band against every garment edge**: the garment is always drawn displaced.
- **Freckles inside the pale crescent itself and a sparse field on denim-covered skin** (p3). freckles.md: freckles form only where UV reaches, and denim blocks almost all of it. On a real person the covered skin would carry only isolated moles. The comic's densest freckles sit in the pale band, which on a real person would be the least-exposed of the visible skin. INFER: the comic is treating the crescent as "skin the sun sometimes catches", not as fully covered skin.
- **Screen-space dot size** (about 1-3 native px whatever the zoom).
- **The tan's redness**: a* doubles from pale to tan, while tan-physiology.md §4 says real tanning mainly raises b* and only slightly a*.

---

## 4. Upper-body tan: what the comic shows versus the two canon options (described, not decided)
- **What the pages show (SAW):** a pale band directly under each sleeve trim on the upper arm; a pale strip under the crop hem; tan forearms and midriff; tan inside the V above the collar. The shoulders, chest and upper back are never bare.
- **T-shirt (crop-tee) tan, as the comic implies (INFER):**
  - Arms tan up to a line at the sleeve hem, mid upper arm, with pale above it to the shoulder.
  - Tan V at the neck, with the rest of the chest, shoulders and back pale.
  - The tanned midriff ends at a line around the lower ribs / underbust where the crop hem sits. That line is intermittent in the comic.
  - In a bare drawing the pale area would be the whole tee shape, in the comic's pale #EAC7AC (relative to its tan).
- **Sports-bra tan (canon text) (INFER):**
  - The upper arms would be **tan all the way to the shoulder**, with no sleeve line.
  - The pale area would be only the bra shape: band under the bust, cups, and straps over the shoulders (crossing or straight on the back).
  - Tan chest above the bra, tan shoulders, tan upper back outside the straps.
- **The comic's sleeve bands are the one feature that tells the two apart.** They exist only with a sleeve tan line. No page shows any bra-shaped pale mark. Both options agree with the comic's tanned midriff and with the underbust strip (a bra band also covers the underbust).

---

## 5. Where the spec (taylor_spec_before_v14.md, sections 7, 8, 8b) disagrees with these measurements

**Section 7 header:**
- Pale "#E5C4AA, range #DDB79B-#EDCAB2": the comic's lit pale is #EAC7AC, slightly lighter than the spec's centre. Close enough.
- Tan shaded "#B97C5F": the comic's is #B27355-#B47659, a little darker and redder.
- "Edges crisp, 1-3 px step at turnaround scale": **agrees** (1-2 native px ≈ 1.5-3.5 px).

**7-USER (one even 18 px band on the waist and leg openings):**
- The comic does **not** draw one even width. Front waist about 5-11 px at turnaround, thinnest at the centre front. Sleeves about 11-17. Inner thigh seated about 15-28. Rear crescent up to 27-46 when bent over (about 18-19 side-back).
- This section is a **user correction**, so it stands. I only note that it is not what the comic measures.
- 7-USER's pale mapping: for lit tan (228,162,138) the spec gives pale (243,204,172). The comic's ratio predicts about (248,205,184): the spec's pale is about 10 points low in blue, so slightly too yellow and saturated. For shade (188,116,90), the spec gives (210,168,136) and the comic predicts about (221,166,136).

**7a (front waist strip, 3-10 px on a ~28 px waistband, continuous under the tuft):** agrees with my native p2 check (6 px at x=660, 1 px edge; about 12 px including the tuft at x=615).

**7b (lower back, #EAC7AC against #D69C81):** agrees exactly (p3 x=300: #EAC6AC / #D69C80, 30 p3 px).

**7e (rear crescent):**
- Colour "#DEB596 (range #D5A884-#E0B598), tan below #C28468" was read from dbcb6747, which is an AI-processed copy. The page shows #DBB293-#E6C3AD and #C08064 (shade) / #D79E83 (lit). The difference is small; prefer the page values.
- "Thinnest at the outer hip (7-8% of buttock width), **widest toward the crotch (25-30%)**, mid 15%": **disagrees**. Measured as a fraction of a ~620 px cheek, the crescent is lens-shaped.
  - Left cheek: max about 19-21%, in the inner-middle.
  - Right cheek: max about 12%, in the middle-outer, and **thinnest (≈4%) toward the crotch**.
  - Both ends taper to about 3-5%.
- "Edge about 1.5% of buttock width": the p1 measurement (6-12 px ≈ 1-2%) agrees, but it is upscale blur. Natively the edge is about 0.5%.
- Side-back "45-50 px": agrees (50-53).

**8 (body freckles):**

| Spec says | Comic measures | Verdict |
|---|---|---|
| Densest area 6-10 dots per 50x50 px at turnaround; 0-2 on the upper buttocks | Crescent core coverage **10-13%**. With 2.1-2.7 px dots that is about **35-70 dots per 50x50 px** (≈7-11 per 20x20). The spec's numbers give about 0.5-1% coverage. Covered skin (p3) about 1.2-1.5% coverage, ≈ 5-10 dots per 50x50 at the same dot size | **Spec is ~10-20x too sparse** in the crescent and about 3-5x too sparse on covered skin, against the comic. This fits the v14 lead's note that v13 "lost its dense stipple". |
| Size median 1.5 px, up to 3.5 px | Median ≈ 2.1-2.7 px, p90 ≈ 3.6-4.7, max ≈ 5 | Spec is about 30-40% small |
| Nearest-neighbour 3-5 dot diameters | Crescent ≈ 2 diameters; 2.8 side-back; 4.6 on covered skin; 3.3 on the face | 3-5 fits only the sparse areas |
| Cores #5E4438-#73513F, faint #876A59-#9D7865, typical #8F6655 | Darkest pixel per dot: p10 #7B5E4C (pale) / #784B38 (tan), median #997663 / #97634E | The spec's cores are darker than the 3x pages show. At native resolution cores are darker, so the spec range is plausible as "ink" with soft falloff. Same hue family, grey-brown. |
| "On tan skin the same dots show with less contrast (40-60% strength)" | Relative contrast on tan is the **same** as on pale (0.28-0.32); absolute L drop is ≈90% of pale | **Disagrees with the comic.** That number came from real-skin reasoning, not from the pages. |
| Densest on the lower and outer curve, thinning upward and toward the cleft | Supported: the right cheek's inner third is empty; the p3 covered field is denser toward the outer side | Agrees |
| Freckles cross the tan line and thin out a short way onto the tan | Supported: fade over 60-80 p1 px (≈0.07-0.09 HH ≈ 22-29 turnaround px), halving about every 7 turnaround px | Agrees (now quantified) |
| Field stops before the gluteal fold and the backs of the thighs | p1 middle: none on the thighs. **But** p3 sitting shows stipple on the under-buttock and inner thigh at the lower end of the leg-opening bands | Mostly agrees; the under-buttock near the leg opening can carry some |
| Freckles on the whole buttock as one field, sparse and faint on the upper buttocks | Supported by p3 middle-right: a sparse, **fainter** field on covered skin (contrast 0.16-0.17) | Agrees; the comic's covered-skin dots are also fainter |
| None on the belly, chest, fronts of arms, forearms, thighs, knees, shins | Confirmed | Agrees |
| Light dusting on the shoulders and upper back | Never shown in the comic | Unverifiable here (INFER) |

**8b:**
- Covered skin "#F3D3B8 lit, #E2B394 shade, #CFA080 darkest": the comic's covered skin is #EAC7AD lit and #D5A987 shade, about 8-10 points darker. The comic's shade/lit ratio (0.91, 0.85, 0.78) matches the spec's (0.93, 0.84, 0.80). Acceptable if the turnaround tan is also lighter than the comic's.
- "Tan line edge 1-2 px": agrees (2-3 px would be equally faithful).
- "Covered skin keeps its form; shading crosses the line": agrees (p3, §1.4).
- "Hands pale under the fingerless gloves": **conflicts with the user's decision** that her hands are fully tan. The comic never shows bare hands, so it gives no evidence either way. 8b should be updated.
- "Feet: Y-shaped pale strap mark": **the comic never shows it**; the strap always covers that skin. INFER only.
- "Palms and soles paler": soles confirmed pale (p1 top-left, e0ecdde0). Palms are always gloved.
- "No stray marks": consistent.

---

## 6. Rendering implications for the turnaround (INFER, built on the measurements)
1. **Tan line:**
   - A hard tone step of about 2-3 px, with no ink line and no rim.
   - Base-tone ratio tan/pale ≈ (0.92, 0.79, 0.75) lit and (0.85, 0.70, 0.66) in shade.
   - The same cel-shadow shapes run straight across the line.
2. **Rear crescent (back and profiles):**
   - Lens-shaped, thickest mid-span, tapering to 7-10 px at both ends.
   - Standing will be narrower than the bent-over 27-46 px; the side-back panel's 18-19 px is the best standing-like anchor.
   - A slight asymmetry between the cheeks is in character.
3. **Freckle field per cheek:**
   - Dense sandy stipple: about 10-13% ink coverage in the crescent core, dots 2-3 px median (p90 ≈ 4-5 px), spaced about 2 diameters, random scatter.
   - Peak density a little inside the crescent, not right at the hem.
   - Crossing the tan line: coverage about 6% at the line, about 3% at +7-14 px, about 1% at +14-22 px, gone by about +25-30 px.
   - On the outer two thirds of each crescent; the inner end toward the crotch is nearly bare.
4. **Covered buttock skin (bare images):**
   - A sparse field of about 1.2-1.5% coverage (≈1/8 of the crescent core), with fainter dots (about 0.55x the contrast).
   - Denser toward the outer side, sparse toward the cleft.
   - This is what the comic draws. freckles.md says real denim-covered skin would carry only isolated moles. The user's complaint ("lay on her lower buttocks but not the rest of it") matches the comic's own p3 panel, which shows the rest of the buttock lightly freckled.
5. **Freckle colour:**
   - A multiply of about (0.66-0.74) on the local skin, so grey-brown on both tones.
   - Keep the same relative strength on tan as on pale (the comic does not fade them on tan).
   - Make the covered-skin dots fainter.
6. **Other bands:**
   - Front waist strip thin (about 5-11 px), widening toward the hips. This differs from the 7-USER 18 px even band; the user's correction governs.
   - Sleeve band about 11-17 px if the T-shirt tan is chosen.
   - Underbust strip about 8-11 px and intermittent.

## 7. Open questions
- HH for the two buttock panels is inferred from hip width (±10%). If a better anchor exists (the buttock panels next to a full figure), recompute the turnaround conversions; the coverage and ratio figures do not depend on it.
- Whether to follow the comic's covered-skin freckles (sparse field) or real skin (nearly none under denim) is a canon choice for the user. Both are documented here and in freckles.md.
- The comic gives no evidence for the shoulders, upper back, chest, glove-covered hands or the strap-covered top of the foot.
