# His mouth, round 3: study of the user's mouth references, and four toothy resting mouths for his face

The user: "Lets change the mouth as we said we were going to. use the mouth images as reference." Earlier: "You can widen his mouth. Doesnt have to be small. If its more in like with who and how he is, go with that."

The references are for understanding only. They are not fed to any image model, and no character's design, face, hair or style is copied. Only the **mouth mechanics** are taken: proportions, corner movement, how teeth are drawn, and what the eyes and cheeks do.

- **Base:** `scratchpad/fly_closed/final/clothed_front.png` (1664 x 2496), front view only. The head is **not** levelled in this job.
- **Exact geometry:** `mouth3/measure/plan_geometry.json`, written by `mouth3/tools/geometry3.py`, which also prints the checks.
- **Overlay:** `mouth3/measure/geometry_overlay_6x.png` draws R1-R4 at 6x over his current lips, with these colours:
  - red: lower edge of the upper lip
  - orange: top of the lower lip where the lips part
  - blue: top of the upper lip
  - green: bottom of the lower lip
  - white fill: teeth
  - dark red fill: mouth interior
  - white triangles: canines
  - magenta: creases
  - yellow circles: new bite positions
  - thin white line: the level line
- **Measuring tool:** `mouth3/tools/gridcrop.py` draws a labelled pixel grid over a crop. All reference numbers below are in each reference's own full-resolution pixels.
- **Spend:** $0. No image-model calls were made. `mouth3/spend.jsonl` holds one $0 record.

**Terms**
- **IPD** is the distance between the pupil centres.
- **"Head frame"** means measured against the eye line, so that head roll is taken out.
- **"His right"** is image-left. **"Smirk side"** is his left (image-right), the same as rounds 1 and 2.

---

## 1. The references, one by one

### 01: wide sly smile on clenched teeth (3492 x 2588; the head is bowed and looks up through the lashes)

| Item | Value |
|---|---|
| Pupils | (1403, 1173), (2346, 1161). **IPD 943**; the head roll is under 1 deg. |
| Corners | viewer-left (1578, 1832), viewer-right (2215, 1809) |
| **Width** | **637 px = 0.68 IPD**, and about 0.63 of the face width at mouth height (the face is about 1017 px there) |
| Corner heights | Measured against the centre of the upper-lip line (1900, 1888), the corners are **up 56 and 79 px (0.06 and 0.084 IPD)**. That makes a deep U. In the head frame the viewer-right corner is about 15 px (0.016 IPD) higher: nearly symmetric, with one side a touch higher. |
| Opening | The lower boundary is at (1900, 1952), so the teeth band is **64 px (0.068 IPD)** at the centre. It is lens-shaped: widest in the middle, tapering into **dark triangular wedges** about 100 px long at each corner (about 16% of the width each). |

**Teeth**
- One flat, cool grey-white band in shade, with **no tooth outlines**.
- The only marks are **two short, soft diagonal strokes** at about 1/3 and 2/3 of the width (x 1790-1830 and 1950-2010), each about 35 px long. They hint at the canine edges.
- There are no pointed canines and no gum.

**Lines**
- The upper-lip line is black, about 6-8 px (0.007 IPD). It thickens at the corners, where it splits around the dark wedge.
- The lower boundary is a slightly thinner dark line.
- There is no lip colour fill. A soft warm shadow under the lower boundary stands in for the lower lip.
- The nose is two short strokes about 0.07 IPD above the corners.

**Eyes and cheeks**
- The upper lids lie low and flat over the top third of the irises.
- **The lower lids are pushed up into an upward curve by the cheeks**, which gives crescent, knowing eyes with an under-eye crease line.
- Blush runs across the cheeks and nose.
- **Read:** smug and predatory. The deep U would be sweet on its own; the heavy flat lids are what make it sly.

### 02: big open laugh, tongue out (1948 x 1208)

| Item | Value |
|---|---|
| Pupils | (899, 594), (1237, 661). **IPD 345**; the head rolls 11 deg. |
| Corners | (853, 799), (1197, 848) |
| **Width** | **347 px = 1.0 IPD**, about 0.57 of the face width (about 614 px) |
| Corner heights | The mouth tilts 8 deg against an 11 deg roll, so the viewer-right corner is **about 0.05 IPD higher** in the head frame. Each corner ends in a short curled tick above it. |
| Opening | About **0.5 IPD tall**: a full laugh |

**Teeth**
- Upper only: **one white band** about 60 px tall (0.17 IPD) at the centre, tapering to points at both corners.
- **No divisions.** There is a thin warm-brown line on the top edge only, and a grey shade along the bottom edge.
- Below it the interior is dark maroon, with a pink tongue out (wearing a stud).

**Lips**
- No fill.
- The upper lip is the brown line itself. The lower lip is a single brown arc far below, and a chin crease arc sits under that.

**Eyes and cheeks**
- Very heavy lids: a thick black lid line covers the top half of each iris, and the irises are slid to the side (side-eye).
- The lid crease is shaded, and there is blush on the cheeks.
- The lower lids stay fairly flat.
- **Read:** loud, taunting, mocking.

### 03: one-sided toothy smirk (3452 x 2796; a 3/4 view, so one eye shows)

| Item | Value |
|---|---|
| Visible eye | iris centre (1940, 1480). The eye is about **620 px** wide from lash corner to corner. The IPD cannot be measured, so the eye width is the yardstick. |
| Corners | far corner (1633, 2160), near (smirk) corner (2037, 1933) |
| **Width** | 404 px across (465 px straight-line) = **0.75 of the visible eye width**. The far half is foreshortened. |
| Corner heights | The smirk corner is pulled **sharply up and out**, about 29 deg in the image. The far corner stays low and tight. |
| Opening | The lips are parted on the smirk half only. The upper lip lifts off the teeth there by up to about 0.07 of the mouth width. |

**Teeth**
- Clenched upper and lower teeth read as **one white mass** with pale blue-grey shading.
- **Two or three soft grey curved strokes** mark the bite line and one tooth edge.
- A **small pointed canine** shows as a bump in the band's outline on the far side.
- The teeth meet the upper lip under its dark brown line.
- At the bottom **there is no line**: the teeth fade into a soft pink lower lip.

**Lips**
- The upper lip is a pink band, thin and stretched on the smirk side.
- The smirk corner is a **dark wedge** (the mouth interior) with a tiny pale tick just above the tip.
- The far corner is a fine tapered dark line with a small dark wedge.

**Eyes and cheeks**
- The upper lid sits low over the top of the iris, and the lower lid is pushed up into a curve.
- The glance goes sideways toward the viewer.
- The cheek blush has fine hatching.
- **Read:** sly, flirty, confident.

### 05: open-mouthed taunting grins with small canines (3864 x 1664; two faces)

**05a (left face)**

| Item | Value |
|---|---|
| Pupils | (829, 885), (1240, 796). **IPD 420**; the head rolls 12 deg. |
| Corners | (957, 1169), (1224, 1129) |
| **Width** | **270 px = 0.64 IPD** |
| Corner heights | The viewer-left corner is about 0.04 IPD higher in the head frame |
| Opening | about **0.22 IPD** |

- **Teeth:** an upper band about 28 px (0.067 IPD) with **small pointed canines at both ends**, reaching about 0.03 IPD below the band. A lower-teeth band shows at the bottom of the opening.
- **Interior:** dark red-brown.
- **Lips:** a heavy black upper-lip line thickens into black-filled corner wedges. The lower lip is only implied by a lighter rim.

**05b (right face)**

| Item | Value |
|---|---|
| Pupils | (2603, 1090), (3001, 1119). **IPD 399** |
| Corners | (2636, 1385), (2896, 1385) |
| **Width** | **260 px = 0.65 IPD** |
| Opening | about **0.39 IPD** |

- **Teeth:** an upper band about 29 px, with one small canine on the viewer-left side. Lower teeth show at the bottom.
- **Brows:** one raised, one lowered.

**Eyes and cheeks (both faces):** narrowed eyes with the lower lids raised and shadow under the eyes. **Read:** laughing at you, and daring you.

### 06: wide bared-teeth smirk, flushed (2640 x 2180)

| Item | Value |
|---|---|
| Pupils | (894, 1152), (1571, 1082). **IPD 681**; the head rolls 6 deg. |
| Corners | low (1011, 1663), high (1577, 1565) |
| **Width** | **574 px = 0.84 IPD**, about 0.49 of the face width (about 1150 px) |
| Corner heights | The mouth tilts 10 deg against a 6 deg roll, so **the high corner is about 0.057 IPD higher** in the head frame. |
| Opening | Lens-shaped. The upper line is a nearly straight diagonal and the lower line is a deeper curve. The band is deepest, **about 70-75 px (0.11 IPD)**, just past the centre toward the high corner. |

**Teeth**
- Clenched, drawn as **one white band**.
- **Two or three broken, wavy grey hairlines** mark tooth gaps. They are not full outlines.
- There is a faint lavender shade along the top, and a small canine notch near the high corner.

**Lines**
- Black, about 4 px (0.006 IPD).
- The low corner closes into a fine tapered point with a dot. The high corner ends in an open dark wedge.

**Lower lip**
- A full pink fill below the lower line, about 40 px (0.06 IPD), lighter in the middle.
- A small shadow under it.

**Eyes and cheeks**
- Heavy, flat upper lids over the irises, with the lower lids raised.
- Strong blush with hatching across the nose and cheeks.
- **Read:** smug and a little caught out.

### 07: flat, unimpressed closed mouth (2912 x 2208; the head is tilted and turned)

| Item | Value |
|---|---|
| Pupils | (1381, 934), (1948, 1155). **IPD 609**; the head rolls 21 deg. |
| Mouth | **one line** from (1430, 1479) to (1708, 1515) |
| **Width** | **280 px = 0.46 IPD** |
| Corner heights | Against the eye line the far end sits higher, but much of that is perspective from the turned head. **Read as drawn:** a flat line with a slight wave, rising gently over its first third and then sloping off. |

- **Lips:** no fill and no teeth.
- **Marks:** a short separate dark stroke under the far end (a lower-lip or corner mark), and a mole below.
- **Eyes:** lids dropped to half over the irises, looking down the nose, with dark red shading under the eyes and low brows.
- **Read:** stuck-up and bored.

### 08: lips parted in a sly smirk, eyes glancing up (1368 x 1600; a 3/4 view looking up)

| Item | Value |
|---|---|
| Visible eye | iris about (775, 665). The eye white is about **195 px** wide (about 280 px with lashes). |
| Corners | near (smirk) corner (705, 970), where a small **upward hook tick** sits; far corner (920, 1055) |
| **Width** | **231 px**, about 1.2 visible eye openings |
| Opening | Almond-shaped, at most **about 50 px**, about 0.22 of the mouth width |

**Teeth**
- A **pale pink-white upper band** along the top inside (x 790-900).
- It has no lines and fades softly into the dark pink interior. **There is no outline under the teeth.**

**Lips**
- The upper-lip line is dark brown, about 6-8 px, heaviest at the far corner (a dark wedge).
- The lower lip is a mauve fill bounded by a soft, darker brown.

**Eyes:** glancing up, with a heavy upper-lid line, the lower lid raised, and blush. **Read:** scheming and seductive.

### 09: bitchy bared-teeth sneer (2636 x 2076)

| Item | Value |
|---|---|
| Pupils | (792, 1179), (1262, 1037). **IPD 491**; the head rolls 17 deg. |
| Mouth ends | (927, 1599) and (1177, 1532) |
| **Width** | **259 px = 0.53 IPD** |
| Corner heights | The mouth tilts 15 deg, almost parallel to the eye line, so the two ends are **about level in the head frame**. |

**Shape**
- It is asymmetric. On the viewer-left half, **the upper lip arches up off the teeth**, opening up to about 35-40 px (0.08 IPD).
- That end drops into a **big dark wedge**, where the corner is drawn back.
- The other end is a **small, solid dark pinch** (pressed lips).

**Teeth**
- **One pale grey-blue band** with no divisions.
- The top edge is a **very faint thin grey hairline**. The bottom edge is a mid-grey line (the lower-lip edge).
- A faint pink lower lip sits below, with no outline.

**Line logic:** the dark weight sits only at the two ends, with light hairlines across the middle. This is the same logic as his own lip line (dark strokes at the ends, a mid-tone centre).

**Eyes:** an annoyed squint. The brows are pulled down and in, the upper lids are heavy, the lower lids are raised, and there is red shading under the eyes. **Read:** condescending.

### Summary table

| Ref | Mouth | Width / IPD | Corners (head frame) | Opening / IPD | Teeth drawing |
|---|---|---|---|---|---|
| 01 | wide smile, clenched | **0.68** | both up 0.06-0.08 above the centre; one 0.016 higher | 0.068 band | one band, 2 soft diagonal hints, dark corner wedges |
| 02 | open laugh | **1.0** | one 0.05 higher | 0.5 | one upper band, no divisions |
| 03 | one-sided toothy smirk | 0.75 eye widths | smirk corner hard up, the other low | small, on one side | one mass, 2-3 soft strokes, a canine bump, no line under |
| 05a/b | open taunting grin | **0.64-0.65** | one 0.04 higher | 0.22-0.39 | upper band plus small canines; lower teeth at the bottom |
| 06 | bared-teeth smirk | **0.84** | one 0.057 higher | 0.11 band | one band, 2-3 broken hairlines, a canine notch |
| 07 | flat deadpan | **0.46** | about level, slight wave | 0 | none |
| 08 | parted sly smirk | 1.2 eye openings | near corner hooked up | 0.22 of the width | pale upper band, no lines, no line under |
| 09 | sneer | **0.53** | level; the lip lifts on one side | 0.08 | one band, a faint top hairline |

## 2. What carries over to him

1. **Width class.** The toothy references sit at **0.64-0.84 IPD** in faces whose lower face is wider than his. Measured against the **face width at mouth height**, the same mouths take **0.49-0.63** of it (06: 0.49, 02: 0.57, 01: 0.63).
   - His face is about 150 px wide at the mouth (round 2 measurement), and round 2's limits still apply: corners inside the inner iris edges (x 792 / 882) and inside the flat skin field (x 797-897), clear of the cheek blush and the jaw.
   - So his toothy mouths run **64-74 px (0.52-0.61 IPD, 0.43-0.49 of his face width)**. That is ref 06's share of the face, and ref 01's IPD ratio scaled to his shorter, narrower lower face.
2. **Corners pulled up and out, one side higher.** In every smiling reference (01, 02, 05 and 06) the corners lift **0.04-0.08 IPD in the head frame**, with one side **0.016-0.057 IPD** higher than the other.
   - On him that is **5-10 px** of lift, with the smirk side 3-6 px higher.
   - The non-smirk corner is never below the level line.
3. **Teeth are one shape.** No reference draws a row of separate tiles. Each draws:
   - one pale band (two for an open mouth)
   - at most two or three broken soft hairlines
   - a soft shade along the top edge
   - a canine as a small bump or point, never a boxed tooth
   - the upper edge as the dark lip line
   - **the lower edge drawn lighter, or not at all** (03, 08, 09), or as a thinner line (01, 06)
   - **dark interior wedges at the corners** where the lips part (01, 03, 05, 06, 09)
4. **Line weight.** The references' lines are 0.006-0.008 IPD, which is **0.7-1.0 px on him**. His own 1 px core plus 1 px of anti-aliasing already matches. Ref 09 puts the dark weight at the ends and light hairlines in the middle, which is exactly his style.
5. **Teeth height.** The clenched bands are 0.064-0.11 IPD (8-13 px on him). As a **resting** face he gets **4-5.5 px**, never taller than his upper lip (about 7 px), so the lips lead and the face stays soft.
6. **Eyes and cheeks.** In 01, 03, 05, 06, 08 and 09 the **lower lids rise** when the mouth smiles or sneers, and the upper lids stay low and flat. That pairing (heavy lids plus lifted lower lids) is what makes a wide smile read knowing instead of sweet. It is offered as the separate variant **R2e** (§4.5); all other options keep his eyes exactly.
7. **No smile lines or cheek bulges** in the cheeks of any reference, apart from a tiny corner tick. Each option allows only a 1 px corner comma.

### His colours and line, for every option

| Part | Colour and treatment |
|---|---|
| Upper lip | #C47372 (sheet #C97676), 1 px #B16564 at the top edge, pale rim #F4C7C1-#F8CBC5 above it |
| Lower lip | #D88989 (#D78D8C-#D98989), highlight #DF9998-#E7A2A2 (peak #EFA9A9), shadow under it #DEA39D going to #E4B6AD. No lipstick. |
| Lip line | core #3A0303-#4F090B, 1 px of anti-aliasing #975455 / #984E4C, centre mid-tone #A85A5A-#B16263. Two dark strokes from the corners and a lighter centre, with tips tapering to about 0.5 px. |
| Teeth | taken from his own eye whites (measured: median #E5D7DB-#EAE2E4, shade #D2C5C9)<br>- body **#E8DCE0**, lightest at the centre **#EDE4E7**<br>- the 1 px row under the upper lip **#D6C8CC**<br>- bite line and hairlines **#CDBFC3 / #C9B9BD** at 35-45%, broken, only where the band is at least 3 px<br>- canine sides: only 1 px #975455 at 50%<br>- **no dark outline round any tooth or round the band** |
| Where teeth meet lips | **Top:** his line core, thinned to 0.6-0.8 px across the teeth; the dark strokes stay at the ends.<br>**Bottom:** no core, only a 1 px soft #975455 transition at 50% into the lower lip, as in refs 03, 08 and 09. |
| Interior | #5E2226 next to the teeth, fading through #7A3436 to #975455 at the lower-lip top. Only in the corner wedges (R1, R2, R4) and in R4's opening. No tongue. No gum, except as allowed in E3 later. |
| Skin | #E3BFB7 near the corners, #E6C4BD on the chin |
| Bites | black ball studs with 1 px pale halos (#F2D3CF-#F5D9D4)<br>- his right: core 5x5, dim grey sheen<br>- his left: core 6x5, grey-white glint at its upper right<br>- each is cut as an 11 x 11 patch and moved by **whole pixels only**<br>- the old spot is filled from the skin around it |

## 3. His face (from round 2, `mouth2/PLAN.md` §1 and `mouth2/measure/`)

- **Pupils** (776, 376) and (897.5, 363): **IPD 122**.
- **Inner iris edges:** x 792 and x 882.
- **Nose:** x 824-851, centre about 837.5. The septum ring's bottom is at y 443.
- **Level line (chord):** **y = 459.3 - 0.105 (x - 841)**. The head rolls about 6 deg toward his right shoulder, and this job keeps that roll.
- **Current mouth:**
  - corners (820, 461.5) and (862, 458.5): **42 px**
  - top of the upper lip at about 451, lip line at 457-459, bottom of the lower lip at 467
  - bites at (823.2, 471.8) and (856.8, 469.0)
- **Face width:** about 150 px at y 460, and 109 px at y 475.
- **Flat skin field:** x 797-897 at y 444-488, with no freckles or moles in x 788-900, y 438-490.
- **Chin:** at y 500.
- **Limits for every option:**
  - The top of the upper lip stays at **y ≥ 449.3 across x 824-851**, under the ring.
  - The bottom of the lower lip stays at **y ≤ 472** (R4 alone ≤ 473, flagged below).
  - Each corner stays inside **x 797-882**.
  - Each bite keeps **at least 3.5 px** of skin under the lip at its centre column, and at least 2 px across the whole core, with its centre **9-12 px** below the level line.

The lower lids (lash line, now), used only by R2e:
- his right: (742, 386) (750, 393) (758, 395) (766, 396) (774, 394) (782, 392) (790, 389.5) (798, 387)
- his left: (874, 378.5) (886, 378.5) (898, 380) (906, 380) (914, 378.5) (922, 374.5) (926, 371)

## 4. The four resting-mouth options

All point lists are smooth curves (Catmull-Rom or PCHIP) through the points; exact copies are in `plan_geometry.json`.

- **ul_bot:** the lower edge of the upper lip. Where the lips are closed, this is the lip line.
- **ll_top:** the top of the lower lip where the lips part.
- **v:** height above the level line, in px (positive is up).
- **Cupid's bow:** the dip stays at x 841.
- **Lip line:** flat (v ≈ 0-1) across the centre in every option, so the frown bow is gone.

### 4.1 R1, sly toothy smirk (refs 03, 06, 08)

Lips parted on the smirk side over clenched teeth. The smirk corner is pulled up and out; the other corner is just above level.

| Item | Geometry |
|---|---|
| Width | **68 px** (x 810-878), **0.56 IPD**, 69.7 straight-line |
| Corners | **C_R (810, 461.6)**, v +1.0<br>**C_L (878, 446.5)**, v +8.9: out 16 px and up 12 px in the image |
| ul_bot | (810,461.6) (818,461.4) (826,460.8) (834,459.9) (841,458.9) (848,457.6) (855,456.0) (862,454.2) (868,452.2) (873,449.8) (878,446.5) |
| ll_top | Closed from C_R to x 837, then (837,459.4) (844,460.0) (851,460.4) (858,459.6) (864,457.8) (869,455.2) (873.5,451.8) (876.5,448.6) (878,446.5).<br>The opening is 3.5 px at x 851, **4.4 px at most (x 858)**, 3.4 at x 869 and 2.3 at x 873.5. |
| Teeth | **Clenched**, filling the opening across x 839-875.<br>Bite line at 55% of the band height, x 848-869, 1 px #CDBFC3 at 40%, broken.<br>**One small canine**, smirk side: base x 865-869 on the upper teeth, tip (867.2) 1.2 px past the bite line (ref 03's bump, ref 06's notch).<br>No lower canine and no other divisions. |
| Corner wedge | x 874.5-878: the interior #5E2226 shows as a 1-2 px dark wedge that runs into the line tip (refs 03 and 06). |
| Upper-lip top | (810,461.6) (817,458.2) (825,455.0) (833,452.0) (837,451.2) (841,452.0) (845,451.0) (852,450.6) (860,450.0) (867,448.8) (873,447.6) (878,446.5)<br>6.9 px thick at the centre, stretched to about 3.5 px at x 868. The lowest point under the ring is 450.7. |
| Lower-lip bottom | (810,461.6) (817,465.0) (825,468.2) (833,470.2) (841,471.0) (849,470.8) (857,469.0) (864,465.6) (870,460.8) (875,453.6) (878,446.5)<br>11.3 px at the centre. The highlight is a 2-row band over x 832-850 at about 70%. |
| Crease | one 1 px comma off the smirk tip: (880.0,445.2) → (881.4,448.2) → (881.0,451.2), #C98A86 at 55% |
| Bites | **B_R (815.2, 471.8)**, moved (-8, 0): skin gap 5.2 at the centre, 4.9 at the minimum<br>**B_L (872.8, 466.0)**, moved (+16, -3): skin gap 6.2 / 4.0 |
| Read | "I know exactly what you're thinking." Ref 03's one-sided parted smirk, with ref 06's clenched teeth. |

### 4.2 R2, wide knowing smile (ref 01)

Both corners up, lips parted on a band of clenched teeth, the smirk side a touch higher.

| Item | Geometry |
|---|---|
| Width | **74 px** (x 804-878), **0.61 IPD** (49% of his face width); the widest option |
| Corners | **C_R (804, 457.2)**, v +6.0<br>**C_L (878, 446.4)**, v +9.0<br>The centre line is at v +1.0, so the corners rise **5 and 8 px above the centre**: ref 01's U, scaled to him. |
| ul_bot | (804,457.2) (808,458.8) (813,459.7) (820,459.9) (828,459.5) (835,458.9) (841,458.3) (848,457.6) (855,456.6) (861,455.2) (866,453.5) (871,451.2) (875,448.8) (878,446.4) |
| ll_top | (804,457.2) (809,460.0) (815,461.8) (822,463.0) (830,463.6) (836,463.7) (841,463.5) (848,463.0) (855,462.0) (861,460.4) (866,458.3) (871,455.2) (875,451.4) (878,446.4)<br>A lens: 2.1 px at x 815, 4.1 at x 830, 5.2 at the centre, **5.4 at most (x 848)**, 4.8 at x 866 and 2.6 at x 875. |
| Teeth | **Clenched band** over x 809-874.<br>Bite line at 55%, x 818-866, broken, 40%.<br>**Canines: no.** Instead, ref 01's **two soft diagonal hairlines** at x 823 (down-out to 821.8) and x 859 (down-out to 860.4), each 2 px long from the top edge, #C9B9BD at 40%. |
| Corner wedges | x 804-809 and 874-878: dark interior wedges, as in ref 01, run into the line tips. On him they read as the line thickening at the ends, which is already his style. |
| Upper-lip top | (804,457.2) (810,455.0) (818,452.8) (826,451.2) (834,450.2) (838,450.4) (841,451.2) (844,450.4) (848,450.0) (856,449.9) (864,449.2) (871,448.0) (878,446.4)<br>7.1 px at the centre. The lowest point under the ring is 450.0. |
| Lower-lip bottom | (804,457.2) (809,461.8) (816,465.8) (824,468.8) (832,470.6) (841,471.4) (850,471.0) (858,469.2) (865,465.6) (871,459.8) (875,453.6) (878,446.4)<br>7.9 px at the centre: stretched by the smile, so it no longer pouts. The highlight is a 1-2 row band over x 834-852 at about 75%. |
| Creases | Smirk side: (880.4,444.8) → (881.8,447.8) → (881.3,450.8) at 55%.<br>His right: a faint tick (801.8,455.6) → (801.2,458.4) at 35%, kept only if it reads clean at 1x. |
| Bites | **B_R (809.2, 472.8)**, moved (-14, +1): skin gap 8.4 / 8.0. It sits low because his right corner rises. If it looks detached at 1x, it may go up 1 px (to v 9.2), keeping a gap of at least 7.<br>**B_L (871.8, 466.0)**, moved (+15, -3): skin gap 4.4 / 2.8. |
| Read | Ref 01's "I've already won" smile. Under his unchanged heavy lids it is knowing; with R2e it is fully ref 01. |

### 4.3 R3, bitchy sneer (ref 09, a touch of 06)

The upper lip is lifted on the smirk side over the upper teeth and that corner is up; the other side is pressed flat. Condescending, not angry.

| Item | Geometry |
|---|---|
| Width | **64 px** (x 813-877), **0.52 IPD** (ref 09 is 0.53) |
| Corners | **C_R (813, 462.2)**, v 0: pressed, flat, level<br>**C_L (877, 449.0)**, v +6.5 |
| ul_bot | (813,462.2) (821,461.6) (829,460.8) (837,459.8) (843,459.0) (848,457.4) (853,455.0) (858,453.6) (863,453.2) (867,453.4) (871,452.6) (874,451.2) (877,449.0)<br>A **smooth asymmetric arch** over x 846-874. It is not a step, so it does not repeat round 1's bitten-lip kink. |
| ll_top | Pressed: it stays on the closed curve. (843,459.0) (849,458.6) (855,458.0) (861,457.4) (866,456.6) (870,455.2) (873.5,452.8) (877,449.0)<br>The opening is 3.2 px at x 853, **4.1 at most (x 858)**, 3.9 at x 863, 2.9 at x 867 and 2.2 at x 871. |
| Teeth | **Upper teeth only**, over x 846-874, filling the opening down to the pressed lower lip, as in ref 09.<br>A faint top hairline: his core thinned to 0.6 px across the arch.<br>**One canine**: base x 862-866, tip (864.2) 0.8 px past the others, with a 1 px #5E2226 shadow at 50% on each side of the tip, so it reads as one sharp tooth.<br>No bite line. No gum, or optionally a 1 px #B5585E line at 40% under the lip over x 856-866, only if it reads clean. |
| Pressed half | The centre mid-tone over x 820-842 darkens to about #9A4E50, so that half reads as one pressed seam. **C_R pinch:** the core thickens to 1.5 px over its last 3 px (x 813-816) before the taper; ref 09's dark pinch, toned down. |
| Upper-lip top | Lifted with the sneer, keeping about 6 px of thickness:<br>(813,462.2) (820,458.6) (828,455.2) (835,452.4) (841,452.4) (846,450.8) (852,449.4) (858,447.6) (863,447.0) (868,447.4) (873,448.0) (877,449.0)<br>The lowest point under the ring is 449.6; the arch's peak, at x 858-868, is past the ring. |
| Lower-lip bottom | (813,462.2) (820,465.6) (828,468.4) (836,469.8) (843,470.0) (850,469.2) (857,467.4) (863,464.6) (868,461.0) (872,456.6) (875,452.6) (877,449.0)<br>10.7 px. The highlight is cut to a 1 px strip at about 55%, because pressed lips are less glossy. |
| Marks | Corner comma (878.6,448.0) → (879.6,451.0) at 50%.<br>Optional sneer tension tick (866,445.2) → (867,447.6) at 30%.<br>**The nose is not touched.** |
| Bites | **B_R (818.2, 471.8)**, moved (-5, 0): skin gap 4.6 / 4.3<br>**B_L (871.8, 466.0)**, moved (+15, -3): skin gap 6.2 / 4.7 |
| Read | "Ugh, *you*." Ref 09's lifted lip and pressed pinch, on his permanent smirk side. |

### 4.4 R4, taunting grin (refs 05 and 02, toned down to a resting face)

Lips open a little more, the upper teeth showing with two small canines, corners up, as if he's about to laugh at you.

| Item | Geometry |
|---|---|
| Width | **70 px** (x 806-876), **0.57 IPD** |
| Corners | **C_R (806, 459.5)**, v +3.5<br>**C_L (876, 448.1)**, v +7.5<br>The centre line is at v +0.4. |
| ul_bot | (806,459.5) (811,460.6) (818,461.0) (826,460.6) (834,459.6) (841,458.9) (848,458.2) (855,457.2) (861,455.8) (866,454.0) (870,452.0) (873,450.2) (876,448.1) |
| ll_top | Dropped: (806,459.5) (810,461.4) (816,463.4) (823,464.8) (831,465.5) (838,465.7) (844,465.6) (851,465.0) (858,463.0) (864,461.0) (869,458.4) (873,454.4) (876,448.1)<br>The opening is **6.75 px at the centre and 7.2 at most (x 851)**. |
| Upper teeth | A band hanging from ul_bot down to teeth_bot over x 812-871. **3.4 px at the centre**, tapering to about 1 px at both ends.<br>teeth_bot: (812,461.6) (818,463.0) (826,463.7) (834,463.0) (841,462.3) (848,461.6) (855,460.6) (861,459.2) (866,457.6) (871,454.8)<br>No divisions. |
| Canines | **Two small canines** (ref 05):<br>- his right: base x 822-825.4, tip (823.6) 1.4 px below the band<br>- smirk side: base x 858.6-862, tip (860.2) 1.4 px below the band<br>Slightly pointed, with sides only in 1 px #975455 at 50%. |
| Interior | Between teeth_bot and ll_top: about 3 px at the centre, #5E2226 under the teeth fading to #7A3436, with a 1 px #975455 edge into the lower lip. The corners x 806-812 and 871-876 are dark wedges.<br>**No tongue and no lower teeth.** At this size a lower band would turn it into a talking mouth. |
| Upper-lip top | (806,459.5) (812,456.6) (820,454.0) (828,451.8) (835,450.6) (841,451.4) (847,450.4) (855,450.2) (862,449.6) (868,448.8) (872,448.4) (876,448.1)<br>7.5 px at the centre. The lowest point under the ring is 450.3. |
| Lower-lip bottom | (806,459.5) (810,464.0) (816,467.8) (824,470.6) (832,472.4) (841,473.0) (850,472.6) (858,470.6) (865,466.4) (870,461.0) (874,454.6) (876,448.1)<br>7.4 px. **The bottom reaches y 473, 1 px past the ≤ 472 rule.** That leaves 27 px to the chin (base 33); the dropped jaw needs it. If it reads long at the thumbnail, lift ll_top and lower_bot 1 px together. |
| Creases | Smirk side (878.2,446.8) → (879.6,449.8) → (879.2,452.8) at 55%. His right (803.6,457.8) → (803.0,460.6) at 35%, optional. |
| Bites | They move down with the lower lip.<br>**B_R (811.2, 472.8)**, moved (-12, +1): skin gap 5.5 / 5.1<br>**B_L (870.8, 467.0)**, moved (+14, -2): skin gap 4.3 / 2.45 |
| Read | Mid-taunt, with laughter about to break: ref 05's small fangs at resting volume. **It is the boldest option.** It may also look like he is about to speak, and reads best in his app as a beat before E1. |

### 4.5 R2e, R2 with smiling eyes (refs 01, 03, 06 and 09: the lower lids pushed up by the cheeks)

Only the lower lids change. The upper lids, irises, lashes, liner, brows and blush stay exactly as they are.

- **Lift:**
  - the lower-lid lash line rises **2.0 px** at the centre on his right and **2.5 px** on his left (the smirk side's cheek pushes more)
  - the lift tapers to 0 at both corners
  - the lower lashes move with the line
- **His right, new:** (742,386) (750,391.6) (758,393.2) (766,394.0) (774,392.2) (782,390.4) (790,388.6) (798,387)
- **His left, new:** (874,378.5) (886,377.0) (898,377.6) (906,377.6) (914,376.6) (922,373.6) (926,371)
- **Iris:** the lid may cover at most 1 px of the iris bottom. The lower-lid curve becomes slightly upward-bowed, which is ref 01's crescent.
- **Not allowed:** no under-eye crease line or cheek line. Ref 01 has one, but on him it would add a smile line, which the brief forbids.
- **Mask:** lips area plus two lower-lid bands, x 738-802 by y 383-402 and x 868-932 by y 366-392.
- R1, R3 and R4 can take the same lid lift later if the user likes it. It is planned on R2 because ref 01 depends on it most.

### 4.6 Summary

| | Width (IPD) | C_R (v) | C_L (v) | Upper / lower lip px | Opening max | Teeth | Canines | B_R / B_L | Refs |
|---|---|---|---|---|---|---|---|---|---|
| Base | 42 (0.34) | (820,461.5) (0) | (862,458.5) (-1.4) | 6-7 / 9-10 | 0 | none | none | (823.2,471.8) / (856.8,469.0) | |
| **R1** sly toothy smirk | 68 (0.56) | (810,461.6) (+1.0) | (878,446.5) (+8.9) | 6.9 / 11.3 | 4.4 at x 858 | clenched, smirk half, x 839-875 | 1, smirk side | (815.2,471.8) / (872.8,466.0) | 03, 06, 08 |
| **R2** wide knowing smile | 74 (0.61) | (804,457.2) (+6.0) | (878,446.4) (+9.0) | 7.1 / 7.9 | 5.4 at x 848 | clenched band, x 809-874 | no (2 soft hints) | (809.2,472.8) / (871.8,466.0) | 01 |
| **R3** bitchy sneer | 64 (0.52) | (813,462.2) (0) | (877,449.0) (+6.5) | 6.9 / 10.7 | 4.1 at x 858 | upper only, under the arch, x 846-874 | 1, smirk side | (818.2,471.8) / (871.8,466.0) | 09, 06 |
| **R4** taunting grin | 70 (0.57) | (806,459.5) (+3.5) | (876,448.1) (+7.5) | 7.5 / 7.4 | 7.2 (upper teeth 3.4) | upper band plus interior, x 812-871 | 2 small | (811.2,472.8) / (870.8,467.0) | 05, 02 |
| R2e | as R2, plus the lower lids lifted 2.0 / 2.5 px | | | | | | | | 01 |

**What none of them do**
- no lipstick, no new lip colour, and no outline round the lips
- no tile teeth, no hard dark outline round a tooth, no lower teeth, no tongue
- no square jaw, no cheek bulges, no smile lines down the cheeks, no dimples
- no change to the chin, jaw outline, nose, septum ring, moles, freckles, blush, brows, hair, makeup, body, outfit (fly closed), A-pose or background
- no change to the eyes, except R2e's lower lids
- the head is not levelled

## 5. How to build them (next step; $0 planned)

1. **Paint the pixels and vectors** using round 2's code, copied to `mouth3/tools/from_mouth2/`: `mouthlib.py`, `wlib.py`, `wbuild.py` and `wpost.py`.
   - **Work box:** x 796-886, y 440-480.
   - **Bites:** `remove_bites`, then shape, then `paste_bite` with the whole-pixel moves above.
   - **Fills:** warp his own lip fills with the thin-plate-spline map, then re-flatten them to his cel colours (§2 table). Repaint the highlight, the pale rim and the shadow under the lower lip along the new edges.
   - **Line:** repaint as vector strokes in his line spec.
   - **Teeth, canines, wedges and interior:** paint by hand in the colours in §2, never with an outline.
2. **Mask and composite.**
   - **Mask:** the lip polygon dilated 4 px, plus the creases, plus the old and new bite discs (r 7). R2e adds the two lid bands.
   - **Feather:** 2 px.
   - **Clamps:**
     - y ≥ 446 for x 822-853 (under the ring)
     - at least 4 px inside the jaw outline
     - x ≥ 797
   - **Paste-back:** the base's own pixels go back everywhere outside the mask.
3. **An image-model edit is optional and not planned.** Allow one only if hand-painted teeth fail the soft-teeth check twice.
   - Use `venice_help/turnaround/tools/vimg.py`, copied to `mouth3/tools/` with its ledger pointed at `mouth3/spend.jsonl`, a $3 cap and a $25 floor. Run "status" before and after.
   - Mask it to the mouth area, composite it over the base, and repaint over it in his line style.
   - The prompt describes only the clothed character's expression and says "adult man", with no age number.
4. **Checks (round 2 §6, updated):**
   - **Containment:** 0 px changed outside the mask; the jaw and chin outline byte-identical to the base.
   - **Geometry:** width within ±1 px; corner v within ±0.7; the non-smirk corner's v ≥ 0; top of the upper lip ≥ 449.3 under the ring; bottom of the lower lip ≤ 472 (R4 ≤ 473).
   - **Colour:** lips within ΔE 3 of his own; the skin round the mouth within ΔE 2.
   - **Teeth:** no pixel darker than #5E2226 touches a tooth except along the upper-lip line; no closed outline round any tooth; the band no taller than the plan.
   - **Bites:** exactly 2 round studs, at the planned positions.
   - **Looking:** each option at 1x, at 4x on the mouth, and as a full-body thumbnail (about 600 px tall) next to the base. No seams, halos, smudges, tile teeth or unplanned asymmetry.
   - Options are judged on who he is and on the references, not on any guess at his age.

## 6. Extra expressions for his app later (not built now)

| # | Expression | From | One line |
|---|---|---|---|
| E1 | Open laugh | 02, 05 | Mouth about 0.75-0.8 IPD wide and 0.25 IPD open. One soft upper-teeth band with small canines and the tongue tip just showing; the smirk corner higher. The eyes are squeezed into heavy-lidded crescents with the lower lids high, and the head tips back a touch. |
| E2 | Deadpan unimpressed | 07 | A closed flat line, about 0.40-0.44 IPD, with a faint wave, the smirk corner a hair up, the lower lip pressed thinner, a tiny mark under one corner. The lids drop to half over the irises and he looks down his nose. |
| E3 | Full sneer | 09 | The upper lip hiked high on his left, showing the upper teeth, one canine and a sliver of gum. That nostril lifts about 1 px and the other corner is a tight dark pinch. The brows pull low and in, and the eyes narrow with the lower lids up. |
| E4 | Toothy grin | 06, 05 | A wide clenched grin, about 0.70-0.75 IPD, with both corners high and a 6-7 px teeth band with broken hairline gaps. The blush flares across the nose under heavy lids: smug, and a little caught out. |
| E5 | Tongue-out taunt ("bleh") | 02 | Lips parted toward the smirk corner, with the tongue tip poking out there and a side-eye under heavy lids. Teasing and bratty. |
| E6 | Glance-up parted smirk | 08 | Almond-parted lips with a pale sliver of upper teeth and the smirk corner hooked up, eyes glancing up through the lashes. Scheming and flirty. |

In every expression the vampire bites move with the mouth corners. For any expression with an open mouth, his app's talking cycle has to keep the bites outside the lip shapes (the open must-fix "lip piercing while talking").

## Files (all under `scratchpad/mouth3/`)

- `STUDY.md`: this file
- `measure/plan_geometry.json`: exact geometry and derived checks for R1-R4 and the R2e lids
- `measure/geometry_overlay_6x.png`: the four plans drawn over his current lips
- `tools/geometry3.py`: rebuilds the JSON and the overlay, and places the bites by the skin-gap rule
- `tools/gridcrop.py`: the measuring grid used on the references
- `tools/from_mouth2/`: round 2's builders, copied for reuse
- `spend.jsonl`: one $0 record
