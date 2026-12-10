# His mouth, round 2: wide, because that is who he is (plan)

The user's new direction: "You can widen his mouth. Doesnt have to be small. If its more in like with who and how he is, go with that."

There is no small-mouth cap any more. His character sets the width: proud, vain, taunting, flirty and sexually confident, with "a permanent smirk or sneer", never shy or modest. The mouth must still be soft and femme, never "a nanderthal".

**Why round 1 fell short.** Round 1's best option, M1 "Smug", read as "sly half smile" (smug 7/10), but only as a *subtle* one. At 45.5 px wide (0.37 of the distance between his pupils) the mouth cannot be told from the old one at full-body size. Round 2 makes the mouth about 1.3-1.7 times wider, with fuller lips, so the expression carries at every size.

- **Base:** `scratchpad/fly_closed/final/clothed_front.png`, 1664 x 2496, front view only.
- **Outputs:** only under `scratchpad/mouth2/`.
- **Exact planned geometry:** `mouth2/measure/plan_geometry.json`, written by `mouth2/tools/geometry.py`, which also prints the derived checks.
- **Overlay:** `mouth2/measure/geometry_overlay_6x.png` draws the four plans over his current lips, with these colours:
  - red: lip line
  - blue: top of the upper lip
  - green: bottom of the lower lip
  - orange: top of the lower lip where the lips part
  - white: teeth
  - magenta: creases
  - yellow circles: new bite positions
  - white line: the level line

---

## 1. Measurements of his face (image px, 1x, base)

"His right" is image-left. The head rolls about 6 deg toward his right shoulder, so a level line in the face is **y = 459.3 - 0.105 (x - 841)** (the "chord", as in round 1). Below, "v" is the height above that line, so v > 0 means the point is up in his face.

| Item | Value | How measured |
|---|---|---|
| Pupil centres | his right **(776, 376)**, his left **(897.5, 363)** | darkest core inside each iris, below the lid; y is from the sheet's centroids 375.4 / 362.7 |
| **Inter-pupil distance (IPD)** | **122 px** (121.5 across, 13 down; 122.2 straight-line) | |
| Iris centres / distance between irises | 775 / 900; **123.5 px** (sheet) | from the lower magenta crescents, x 761-789 and 885-912 |
| Iris extent | his right x ≈ 759-792; his left x ≈ 882-914 (about 32 px across) | so the **inner iris edges are x 792 and x 882** |
| Eye corners | his right: outer (738, 378), inner (798, 381); his left: inner (871, 372), outer (933, 358) | sheet, checked on the 3x crop |
| Inner-corner distance | 73 px (73.6 straight-line) | |
| Outer-corner distance | 195 px (196 straight-line) | |
| Eye opening | about 60-62 px | |
| Nose width | **28 px**, x 824-851. The nose is drawn only by shading, and the redder nose shading spans the same x as the septum ring. | nose centre x ≈ 837.5 |
| Vertical landmarks (face centre) | pupils ≈ 369 (mean) · nose-tip glint 432 · septum ring bottom 443 · top of upper lip 451 · lip line 457-459 · bottom of lower lip 467 · chin 500-501 | |
| Gaps | eye line to mouth 89 · nose tip to mouth 25-26 · **ring to upper lip 8** · mouth to chin 42-43 · lower lip to chin 33 | |
| **Face width at mouth height** (outline to outline) | y 455: x 757-916 (159) · **y 460: about x 761-911 (about 150)** · y 465: 768-905 (137) · y 470: 771-902 (131) · y 475: 782-891 (109) · y 480: 792-884 (92) · y 485: 801-876 (75) · y 490: 812-868 (56) | dark-outline scan out from the centre |
| Half-face at mouth height | 841 to his right outline ≈ 80-84 px; 841 to his left outline ≈ 70-75 px. His left half reads narrower because of the roll. | |
| Cheek line | The cheek blush band (redness R-G ≥ 45) sits under the eyes and over the nose, at y ≈ 395-440. At mouth height it only reaches **x ≤ 795 on his right**. On his left it has faded by y ≈ 425 for x ≥ 880. Between **x 797 and 897**, at y 444-488, the skin is one flat field (R-G 34-39, lum 197-206). There are **no freckles or moles** in x 788-900, y 438-490: a spot scan found only lip texture, the bites, the ring and the jaw outline. | |
| Current mouth | 42 px between the corners (x 820-862; the sheet rounds this to 44, x 819-863) = **0.34 of the IPD**. That is 1.5 times the nose width and 28% of the face width at mouth height. | round 1 |

Lip colours, line style and bite measurements are round 1's (`mouth/PLAN.md` §1) and still hold:

- **Line:** a 1 px core (#330000-#4F090B) plus 1 px of anti-aliasing (#7A3838-#984E4C). It is two dark strokes fading to a mid-tone centre (#A85A5A-#B16263). There is no outline round the outside of the lips.
- **Lips:**
  - upper lip #C47372 (sheet #C97676), with a 1 px #B16564 transition at its top edge
  - a pale rim above the upper lip, #F4C7C1-#F8CBC5
  - lower lip #D88989, with a highlight band #DF9998-#E7A2A2 (peak #EFA9A9)
  - a soft shadow under the lower lip, #DEA39D going to #E4B6AD
- **Skin:** #E3BFB7 near the corners and #E6C4BD on the chin.
- **Bites:** his right (823.2, 471.8), core 5x5; his left (856.8, 469.0), core 6x5 with a grey glint at its upper right. Each has a 1 px pale halo (#F2D3CF-#F5D9D4) and is about 7 px across in all.

## 2. The width range for THIS face

### The user's references (proportions only)

None of these characters' designs is copied. The numbers are approximate, because each reference head is rolled or turned.

| Ref | Expression | Mouth width / distance between eye centres |
|---|---|---|
| 01 femboy smug (the closest) | closed, sly, one-sided half-lidded smile | **≈ 0.59** (mouth ≈ 62 px, eyes ≈ 105 px apart; the mouth is about one eye-width) |
| 03 smirk | one-sided toothy smirk, turned 3/4 | ≈ 0.72 |
| 06 grin | full toothy grin, eyes shut | ≈ 0.77 |
| 02 goth taunt | wide-open taunt with the tongue out | ≈ 0.87 |
| **Taylor now** | closed, small, corners down | **0.34** (42 px) |
| Round 1 M1 | closed lopsided smirk | 0.37 (45.5 px) |

### Why the range stops where it does

**Lower bound: 54 px (0.44 IPD).** Below about 0.45 the mouth is still in round 1's size class, and it vanishes at full-body size. Round 1 found that every option looked the same as the base in the thumbnail.

**Upper bound: 76 px (0.62 IPD).** Four things set it.

1. **Soft-femme anchor.** The corners stay inside the inner iris edges (x 792 / 882). At 76 px centred near x 842 the corners sit at about 803-879. Pushing the corners past the iris lines is what turns a doll-like anime face into a "big grin" face.
2. **The cheek line.** The corners stay in the flat skin field (x 797-897), clear of the cheek blush on his right (x ≤ 795). They also stay at least 30 px from the face outline, so the mouth never reaches the jaw corners and the jaw never reads square.
3. **His short, narrow lower face.** Mouth to chin is only 42 px, and the chin V narrows fast (109 px wide at y 475, where the bites are). The 0.72-0.87 widths in refs 02, 03 and 06 belong to big open, toothy, talking expressions. On his face, 88-106 px would take up 65-80% of the face width at the bite line and read as a big masculine grin or a "Joker" mouth. The task forbids that.
4. **Ref 01 is the target energy, and its ratio is 0.59.** A mouth about as wide as one of his eyes (60-62 px) up to a little more (72 px) matches it on his face.

> **Range: 54-76 px between the corners, which is 0.44-0.62 of his 122 px IPD.**
> **Sweet spot: 60-72 px (0.49-0.59 IPD).** That is 2.1-2.6 times his nose width, 40-48% of the face width at mouth height, and 1.4-1.7 times the current mouth.
> The options that show teeth sit at the narrow end, because teeth add visual size and lowered round 1 M4's femme score to 5.7. The closed options sit at the wide end.

Thumbnail check: at a 600 px-tall full-body view (0.24x), 60-72 px becomes 14-17 px, against 10 px now. That is enough for the shape to read.

## 3. Which side carries the smirk: his left (image-right), as in round 1

His face gives no reason to switch.

- His left is the exposed, "showing off" half of the face: side part, bare brow with the barbell, the moles and the fully visible ear.
- The roll already tips that side up. Lifting that corner makes the cocky tilt-and-smirk; lifting the other corner would only level the mouth and read as crooked.
- His left half is narrower (70-75 px from the centre to the outline). Even so, a corner at x 875-878 stays 33-36 px inside the outline and inside the iris line (882).
- The non-smirk corner (his right) is **never below the level line** in any option.

## 4. The four options

**Shared rules**

- **Point lists:** each is a smooth curve (Catmull-Rom or PCHIP) through the points. Exact copies are in `plan_geometry.json`, and the overlay draws them.
- **Mouth centre:** the cupid's-bow dip stays at x 841, under the philtrum.
- **Lip line:** flat across the centre (v ≈ 0), so the frown bow is gone in every option. It is drawn in his style: two dark strokes fading to a mid-tone centre. The strokes grow with the width, each about a third of it, and their core tapers to about 0.5 px over the last 2 px at each tip.
- **Fullness:**
  - upper lip 6.6-7.6 px at the centre (base 6-7)
  - lower lip 10.3-12.2 px (base 9-10)
  - lip colours exactly his own, with no lipstick
- **Ring clearance:** the top of the upper lip stays at y ≥ 449.3 across the ring's x range (824-851). That leaves 6.3-8 px of skin under the ring (base 8).
- **Chin clearance:** the bottom of the lower lip stays at y ≤ 471.6. That leaves at least 28 px to the chin (base 33).
- **Untouched:** the chin, jaw outline and nose.
- **Bites:**
  - Each stays a crisp round stud: cut as an 11 x 11 patch with its halo, the old spot filled from the skin around it, and pasted back moved by **whole pixels only**, never resampled.
  - Each ends up 9.4-11.4 px below the level line, so the pair matches as it does now.
  - Each sits under the lower lip near its new corner, with **at least 3.5 px of skin** between the lip edge and the stud core.

### W1 wide smug: closed lopsided smirk (round 1's M1, grown up)

- **Width:** 66 px (x 811-877), **0.54 IPD**; 67.7 px straight-line.
- **Corners:**
  - **C_R (811, 462.5)**, v = 0: level and relaxed, 9 px further out than now.
  - **C_L (877, 447.5)**, v = +8.0: up 11 px in the image and out 15 px. That is about 7 deg in the face, so it reads as a smirk, not a crooked mouth.
- **Lip line:**
  - (811,462.5) → (820,461.6) → (830,460.5) → (841,459.0) → (852,457.8) → (861,456.6) → (867,454.6) → (872,451.6) → (877,447.5)
  - Flat up to x 861, then a 16 px upward curl.
  - The his-right stroke runs from x 811 to 833. The his-left stroke runs from x 849 through the curl to the tip. The centre stays mid-tone.
- **Upper-lip top:**
  - (811,462.5) → (818,458.6) → (826,455.0) → (835,451.3) → **(841,452.0)** → (847,451.0) → (856,451.6) → (864,451.4) → (870,449.8) → (877,447.5)
  - A soft low cupid's bow: peaks at x 835 and 847, dip at x 841.
  - **7 px** thick at the centre. On the smirk side it stretches thin, to about 3 px at x 866 and 0 at the tip. The pale rim follows the edge.
- **Lower-lip bottom:**
  - (811,462.5) → (818,465.5) → (826,468.5) → (834,470.2) → **(841,470.5)** → (848,470.0) → (856,467.6) → (863,464.0) → (869,459.5) → (874,453.0) → (877,447.5)
  - Relaxed and full, **11.5 px** at the centre.
  - The highlight is a 2-row band across x 836-856 (shifted 2 px toward the smirk) at about 70%: a sheen, not a pout.
- **Crease:** one soft 1 px comma joined to the tip: (879.5,446) → (881,449) → (880.5,452), in #C98A86 at 55%. It is short, so it cannot age him.
- **Bites:**
  - **B_R (816.2, 471.8)**: moved (-7, 0). 4.6 px of skin under the lip.
  - **B_L (868.8, 466.0)**: moved (+12, -3). 3.8 px of skin under the lip.
- **Teeth:** none.
- **Read:** "I know I'm hot." A full-size smirk, warm-smug and lazy.

### W2 cocky parted smirk: lips parted on the smirk side, a clean sliver of upper teeth

- **Width:** 62 px (x 814-876), **0.51 IPD**.
- **Corners:**
  - **C_R (814, 462.1)**, v = 0.
  - **C_L (876, 449.0)**, v = +6.6: up 9.5 px in the image and out 14 px.
- **Upper-lip line (the lower edge of the upper lip):**
  - (814,462.1) → (824,461.1) → (834,459.9) → (841,458.8) → (848,457.4) → (856,456.0) → (863,454.6) → (869,452.6) → (873,450.8) → (876,449.0)
- **Lower-lip top (where the lips part):**
  - The lips are **closed from C_R to x 838**.
  - Then: (838,459.3) → (845,460.8) → (852,461.0) → (859,460.0) → (865,458.0) → (870,455.0) → (873.5,452.0) → (876,449.0)
  - The opening is **4 px at most (x 852-856)** and closes to nothing 3 px before C_L.
- **Teeth:**
  - Only upper teeth, x 842-868. **2 px tall across x 848-860**, tapering to 0 at both ends.
  - Colours:
    - top row #D9C6C9 (in the lip's shadow)
    - body #EEE3E6 (his eye-white palette)
    - no gaps between teeth; at most one divider at x 853 at 25%
  - The teeth sit right under the ordinary lip-line core. That core thins to about 0.6 px across the teeth.
  - Under the teeth is a 1 px soft interior, #5E2226, at x 850-862 only. It fades through #975455 to the lower-lip top.
  - **No dark outline at the sides or under the teeth** (round 1's M4 failed on exactly that).
  - No tongue and no lower teeth.
- **Upper-lip top:**
  - (814,462.1) → (821,458.3) → (829,454.6) → (836,451.6) → (841,452.2) → (846,451.4) → (855,451.4) → (864,450.8) → (870,449.6) → (876,449.0)
  - 6.6 px at the centre.
- **Lower-lip bottom:**
  - (814,462.1) → (822,465.8) → (831,469.0) → (841,471.0) → (850,470.8) → (858,468.8) → (865,464.2) → (871,457.5) → (876,449.0)
  - 11 px. It is dropped about 1 px on the parted side.
  - The highlight sits on the top row at about 75%, on the closed half and the centre.
- **Crease:** (878.5,447.5) → (880,450.5) → (879.5,453.5), at 50%.
- **Bites:** B_R (816.2, 471.8), moved (-7, 0), 6.2 px gap. B_L (868.8, 466.0), moved (+12, -3), 3.5 px gap.
- **Read:** a cocky "mm-hm, sure", half-open mid-taunt. It is flirty, not shouting.

### W3 sly smile: wide closed knowing smile, both corners up, the smirk side higher, a full pouty lower lip (ref 01's energy)

- **Width:** 72 px (x 806-878), **0.59 IPD**, the same ratio as ref 01. It is the widest option, which is safe because it is closed.
- **Corners:**
  - **C_R (806, 460.0)**, v = +3.0: out 14 px. A small curl up over its last 8 px.
  - **C_L (878, 446.6)**, v = +8.8: up 12 px in the image and out 16 px.
- **Lip line:**
  - (806,460.0) → (812,461.2) → (820,461.4) → (830,460.6) → (841,459.4) → (852,458.2) → (861,456.9) → (868,454.6) → (873,451.2) → (878,446.6)
  - A wide shallow U that is flat in the middle. The his-left end lifts about 3 times as much as the his-right end.
- **Upper-lip top:**
  - (806,460.0) → (812,457.4) → (820,454.6) → (829,452.0) → (836,451.0) → (841,451.8) → (846,450.8) → (855,451.0) → (864,450.6) → (871,449.2) → (878,446.6)
  - 7.6 px at the centre.
- **Lower-lip bottom:**
  - (806,460.0) → (811,463.4) → (818,466.8) → (826,469.6) → (834,471.2) → **(841,471.6)** → (849,471.0) → (857,468.8) → (864,465.0) → (870,459.6) → (875,452.6) → (878,446.6)
  - **12.2 px**: the full, pouty lower lip.
  - **His highlight** is a 2-row band across x 834-856 at about 90% (#DF9998-#E7A2A2, peak #EFA9A9).
  - The soft shadow under the lip follows the new edge, 2-5 px.
- **Creases:**
  - Smirk side: (880.5,445) → (882,448) → (881.5,451), at 55%.
  - His right: an optional faint tick (803.8,458.2) → (803.2,461) at 35%. Keep it only if it reads clean at 1x.
- **Bites:** B_R (811.2, 471.8), moved (-12, 0), 5.8 px gap. B_L (869.8, 466.0), moved (+13, -3), 3.7 px gap.
- **Teeth:** none.
- **Read:** "you're cute, and I'm cuter." Knowing, flirty, pleased with himself: the half-lidded femboy smugness of ref 01.
- **Risk:** under his heavy lids it could read sweet. Two things guard against that: the 3:1 corner asymmetry, and the his-right corner only reaching v +3.

### W4 bitchy smirk-sneer: wide, upper lip lifted on the smirk side to show a canine tip, the other side pressed

- **Width:** 60 px (x 815-875), **0.49 IPD**.
- **Corners:**
  - **C_R (815, 462.0)**, v = 0: pressed and level.
  - **C_L (875, 450.0)**, v = +5.7: up 8.5 px in the image and out 13 px.
- **Upper-lip line:**
  - (815,462.0) → (825,461.0) → (835,459.9) → (843,459.1) → (848,457.4) → (853,455.6) → **(858,454.9)** → (863,455.2) → (867,454.6) → (871,452.6) → (875,450.0)
  - The sneer is a **smooth asymmetric arch**, up to 3.5 px over x 845-866. It is not a step: round 1's M3 kinked at x 848-852 and read as a bitten lip.
- **Lower-lip top (pressed, not dropped):**
  - (843,459.1) → (850,458.4) → (856,457.8) → (861,457.3) → (865,456.4) → (868,455.0) → (871,452.8) → (875,450.0)
  - The opening is 2.5-2.7 px at x 853-858 and closes at both ends.
- **Upper-lip top (lifted with the sneer):**
  - (815,462.0) → (822,458.4) → (830,455.0) → (836,452.4) → (841,452.6) → (846,450.8) → (852,449.0) → **(858,448.4)** → (864,449.0) → (870,449.4) → (875,450.0)
  - The lip **keeps 6.5 px of thickness** where it lifts. It does not thin, so it reads as a sneer and not a coy bite.
  - At x 851, the right end of the ring's x range, it leaves 6 px of skin under the ring.
- **Canine tip:**
  - A pointed triangle with its base at (857,455.0)-(861,455.1) and its **tip at (859.2,458.0)**: 4 px wide and 3 px tall.
  - Body #EEE3E6; the upper half under the lifted lip #D9C6C9.
  - Only a 1 px #975455 anti-aliasing at 50% on its two slanted sides. No dark outline.
  - Next to it, a 1 px incisor sliver across x 849-856 in #E4D9DC at 80%.
  - The rest of the opening (x 846-849 and 861-868) is soft interior #5E2226 fading to #975455.
  - The canine must read as one sharp tooth. Round 1's 3x2 fleck did not.
- **Pressed side:** the centre mid-tone on his right half darkens to about #9A4E50, so that half reads as one pressed seam.
- **Lower-lip bottom:**
  - (815,462.0) → (822,465.4) → (830,468.2) → (838,469.6) → (845,469.6) → (853,468.4) → (860,466.0) → (866,462.6) → (871,457.4) → (875,450.0)
  - 10.3 px. The highlight is cut to a 1 px strip at about 55%, because pressed lips are less glossy.
- **Marks:**
  - Corner comma (877.5,449) → (878.5,452), at 50%.
  - An optional 1 px sneer tension mark (866,446) → (867,448.5) at 30%, only if it reads clean.
  - **The nose is not touched.**
- **Bites:** B_R (819.2, 471.8), moved (-4, 0), 5.3 px gap. B_L (866.8, 468.0), moved (+10, -1), 3.7 px gap.
- **Read:** "ugh, *you*", condescending and taunting, with a little bite.

### Summary

| | Width px (IPD) | C_R (v) | C_L (v) | Upper / lower lip px | Teeth | B_R / B_L |
|---|---|---|---|---|---|---|
| Base | 42 (0.34) | (820, 461.5) (0) | (862, 458.5) (-1.4) | 6-7 / 9-10 | none | (823.2,471.8) / (856.8,469.0) |
| W1 wide smug | **66 (0.54)** | (811, 462.5) (0) | (877, 447.5) (+8.0) | 7 / 11.5 | none | (816.2,471.8) / (868.8,466.0) |
| W2 cocky parted | **62 (0.51)** | (814, 462.1) (0) | (876, 449.0) (+6.6) | 6.6 / 11 | upper sliver, 2 px tall, x 842-868 | (816.2,471.8) / (868.8,466.0) |
| W3 sly smile | **72 (0.59)** | (806, 460.0) (+3.0) | (878, 446.6) (+8.8) | 7.6 / 12.2 | none | (811.2,471.8) / (869.8,466.0) |
| W4 smirk-sneer | **60 (0.49)** | (815, 462.0) (0) | (875, 450.0) (+5.7) | 6.7 / 10.3 | one canine 4x3 + 1 px incisor sliver | (819.2,471.8) / (866.8,468.0) |

**What none of them do:**

- no lipstick or new lip colour, and no outline round the lips
- no full row of teeth, no lower teeth, no tongue
- no square jaw, no smile lines down the cheeks, no dimples
- no change to the chin, jaw, nose, ring, freckles, moles, blush, eyes, brows, hair, body, outfit (fly closed), A-pose or background

## 5. How to build them ($0 planned)

1. **Repaint the pixels and vectors, reusing round 1's code** (`mouth/tools/mouthlib.py`, read-only; copy what is needed into `mouth2/tools/`).
   - **Work box:** widen ROI to about **(790, 436, 900, 494)**.
   - **Bites:** `remove_bites` → shape → `paste_bite` with the whole-pixel moves above.
   - **Fills:** warp the fills with the thin-plate-spline map (`build_map`/`remap`), using these control points:
     - both corners
     - the line at x 830 / 841 / 852
     - the upper-lip top at x 835 / 847 / 860
     - the lower-lip bottom at x 826 / 841 / 856
     - plus the far ends for W3
   - **Then re-flatten the fills.** Stretching to 1.4-1.7x would smear the cel shading, so after the warp, set the upper and lower fills back to their measured medians and gradients:
     - upper lip flat #C47372, with the 1 px #B16564 top transition
     - lower lip #D88989, getting slightly lighter toward its top
     - repaint the highlight band, the pale rim and the shadow under the lower lip along the new edges
   - **Line:** erase the old strokes and repaint the line as vector strokes (`curve_stroke`):
     - core #3A0303 / #380101-#4F090B
     - 1 px of anti-aliasing #975455
     - centre mid-tone #A85A5A-#B16263
     - total weight 2 px, with tapered tips
   - **Teeth (W2 and W4):** paint them by hand in the colours above, never with a hard outline.
   - **Skin under the old lip edges and the old bite spots:** fill from the flat skin field around it (#E3BFB7 / #E6C4BD), keeping its faint gradient.
2. **Mask and composite.**
   - **Mask:** for each option, the union of:
     - the lip polygon (upper-lip top plus lower-lip bottom), dilated 4 px
     - the creases
     - the old and new bite discs (r 7)
   - **Feather:** 2 px.
   - **Clamps:**
     - y ≥ 446 for x 822-853 (3 px under the ring)
     - at least 4 px inside the jaw outline: right side (905,465), (891,475), (884,480); left side (768,465), (782,475), (792,480)
     - x ≥ 797, so the mask stays off the cheek-blush edge on his right
   - **Size:** the widest bounding box (W3) is about x 798-888, y 442-480.
   - **Paste-back:** the base's own pixels are pasted back everywhere outside the mask.
3. **Image-model edits are optional and not planned.** If the hand-painted teeth of W2 or W4 fail the soft-teeth check twice, allow **one** masked shape-check edit per option:
   - **Input:** a head crop (about x 690-1000, y 290-520).
   - **Prompt:** "adult man", the clothed character's expression only. For example: "the same adult man, front view, clothed; only his mouth changes: a cocky one-sided smirk, lips slightly parted on his left side showing a thin sliver of soft off-white upper teeth; his own dusty rose lips; everything else identical". No age numbers, and never reword a prompt to get past a filter.
   - **Composite:** only the mouth mask goes over the base, then the base pixels go back outside it. Use it as a shape guide and repaint over it in his line style.
   - **Helper (internal note):**
     - `venice_help/turnaround/tools/vimg.py` writes its ledger to `venice_help/turnaround/spend.jsonl`, which this job must not write to.
     - Its guards are also floor $5 and cap $1000.
     - So copy it to `mouth2/tools/vimg_mouth2.py` with `LEDGER = mouth2/spend.jsonl`, `CAP = 3.00`, `FLOOR = 25.00`.
     - Run `status` on the original (read-only) and on the copy, before and after.
   - **Spend:** cap $3; the balance must never go below $25. Record every run in `mouth2/spend.jsonl`, including a $0 record if no call is made.
4. **Scratch:** in `/dev/shm/mouth2_*`, deleted afterwards by explicit path.

## 6. Checks for each option (all must pass before the user sees it)

- **Containment:**
  - 0 px changed outside the mask.
  - The jaw and chin outline pixels are byte-identical to the base.
  - The ring, nose, freckles and blush are untouched.
- **Geometry:**
  - The width is within ±1 px of the plan.
  - Each corner's v is within ±0.7 of the plan.
  - The non-smirk corner's v is ≥ 0.
  - The top of the upper lip is ≥ 449 under the ring.
  - The bottom of the lower lip is ≤ 472.
- **Colour:**
  - Upper and lower lip medians are within ΔE 3 of #C47372 / #D88989.
  - The skin ring round the mouth is within ΔE 2.
  - The highlight colour is in his range.
- **Line:**
  - The core is ≤ 2 px everywhere and the anti-aliasing is 1 px.
  - There is no dark pixel (lum < 70) round the outside of the lips.
- **Teeth:**
  - W1 and W3: 0 px.
  - W2: a band ≤ 2 px tall and ≤ 27 px long.
  - W4: a canine ≤ 4x3 plus a sliver ≤ 1 px.
  - No tooth pixel touches a pixel darker than #5E2226 except along the upper lip line.
- **Bites:**
  - Exactly 2 round studs with cores of 5-6 px and their halos.
  - Positions within 0.5 px of the plan.
  - At least 3.5 px of skin under the lip.
- **Looking:**
  - Every option at 1x, at 4x on the mouth, and as a full-body thumbnail (about 600 px tall), next to the base.
  - No seams, halos, smudges, stretched texture or unplanned asymmetry.
- **Blind read:** the four options plus the base and round 1's M1, coded and shown to readers who do not know which is which.
  - **Pass bar:**
    - smug or confident ≥ 7
    - shy ≤ 2.5 and sulky ≤ 2.5
    - femme ≥ the base's 7
    - masculine ≤ 2
    - it must read better than M1 at full-body size

## 7. Risks

- **His eyes stay as they are.** With heavy lids, low brows and a strong blush, a wide closed smile can read sleepy or sweet. W3 is the most exposed to this, so it relies on the corner asymmetry. W1 and W4 carry more bite.
- **Teeth can cost femme points**, as round 1's M4 did (femme 5.7). The teeth are narrow and soft, the options with teeth are the narrow ones, and there is no hard outline.
- **Stretching the old lips 1.4-1.7x** leaves soft texture smears. Re-flattening the fills to his cel colours fixes this. Check it at 4x.
- **The image tilt on the smirk side** (12-13 deg in the image, about 7 deg in his face) can look crooked in the thumbnail. A flat centre with the curl only in the last 16 px prevents that.
- **The jaw sits close below the bites**, and W3 is the widest. The mask clamps keep the outline byte-identical.
