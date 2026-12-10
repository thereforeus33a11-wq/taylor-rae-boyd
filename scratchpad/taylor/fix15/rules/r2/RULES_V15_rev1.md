# RULES_V15: Taylor's turnaround, v14 → v15 (tan lines, skin tones, geometry, piercings, freckles)

This is the only rulebook for v15. It replaces RULES_J rev 2 for the v15 pass. Every HOLD in RULES_J is settled here, using DECISIONS L5 and L6 and the rest of K and L. Nothing in this file is optional. Where a rule says "now", that is the measured state of the frozen v14 inputs (section 1).

**Order of authority.** It follows DECISIONS K: "The ORIGINAL COMIC IMAGES win over the text documents wherever they differ."
1. The original comic images.
2. DECISIONS L, then K, then the earlier DECISIONS.
3. RULES_J rev 2.

**Source tags.**

| Tag | Source |
|---|---|
| [J2.5] | RULES_J rev 2, that section |
| [D-L5 Q4] | DECISIONS L5, answer Q4 |
| [D-K5] | DECISIONS K5 (other D- tags work the same way) |
| [comic] | the original pages and close-ups in `/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/`. Never open or use cb07da2d. |
| [M] | measured for this rulebook with the scripts in `fix15/rules/`. This is a measurement, not a rule. |

**Conventions.**
- Pixels are each view's own pixels.
  - Front is 1696x2528.
  - Back, herleft and herright are 1664x2496.
- y runs down. h = height above the bare sole line, in px.
- Bare sole lines [M]:

  | View | Bare sole y |
  |---|---|
  | Front | 2401 |
  | Back | 2406 |
  | Herleft | 2380 |
  | Herright | 2380 |

- Scale: 1 cm ≈ 13.4 px [J0].
- Freckle density is in map dots per 50x50 px [J0].
- "Her left" is Taylor's left:
  - Front view: her left is the viewer's right (x > 800).
  - Back view: her left is the viewer's left (x < 830).
  - Herleft view: she faces image-left, so her front contour has the smaller x.
  - Herright is herleft mirrored, u = 1663 − x [D-A, J0].

---

## 1. Inputs and outputs

### 1.1 Frozen inputs (start here; never edit them)

These are copies of the clean v14 images: no body freckles, everything else final. They were copied at about 00:57 on 2026-12-05, from the latest v14 files at that time.

| View | v15 input (in `fix15/inputs/`) | Copied from (`fix14/`) | Same as the v14 final? | md5 |
|---|---|---|---|---|
| Front, clothed | `front/clothed_v14clean.png` | `front/repose2/freck/clothed_clean.png` | Identical to `front/clothed_v14.png` (00:50) | 7dce0f33… |
| Front, bare | `front/bare_v14clean.png` | `front/repose2/freck/bare_clean.png` (= `repose2/stage8_B.png`) | `front/bare_v14.png` minus 24 dark specks at the shoulders (y 445-542) | a65f556d… |
| Back, clothed | `back/clothed_v14clean.png` | `back/stages2/C_t06g.png` | `back/clothed_v14.png` (= `C_t07`, 00:50) minus its v14b freckles | 1ae36c66… |
| Back, bare | `back/bare_v14clean.png` | `back/stages2/B_t06g.png` | `back/bare_v14.png` (= `B_t07`) minus its v14b freckles | 0fbd58a7… |
| Herleft, clothed | `herleft/clothed_v14clean.png` | `herleft/clothed_clean_v14.png` (00:28) | No freckled v14 final exists | 20b17dcb… |
| Herleft, bare | `herleft/bare_v14clean.png` | `herleft/bare_clean_v14.png` | Same | a80603b1… |
| Herright, clothed | `herright/clothed_v14clean.png` | `herright/clothed_clean_v14.png` | Mirror of herleft except 3 regions (§4.5) | e602c76b… |
| Herright, bare | `herright/bare_v14clean.png` | `herright/bare_clean_v14.png` | Same | dc098876… |

**If v14 changes again.**
1. If a fix14 worker publishes a newer v14 after 00:57, copy its clean (pre-freckle) pair over these inputs.
2. Re-run the [M] scripts (§9). Every target in §4 is a body height that does not depend on the version.
3. Update only the "now" columns.

### 1.2 Outputs

| File | Content |
|---|---|
| `fix15/<view>/clothed_clean_v15.png`, `bare_clean_v15.png` | Everything in this file except the freckles |
| `fix15/<view>/clothed_v15.png`, `bare_v15.png` | The finals, with the freckles added last |
| `fix15/<view>/notes.md` | Every task in §7 marked done / not done with evidence, plus the regression maps (§8.A) |

---

## 2. Skin colour tokens and how to paint them

### 2.1 Tokens

The tokens are computed in `fix15/rules/tokens15.py`.

| Token | Lit | Shade | Lab lit / shade | Where | Source |
|---|---|---|---|---|---|
| **TAN** | #E3A088 (227,160,136) | #B3715A (179,113,90) | 71.7 22.0 22.5 / 54.2 23.5 23.6 | All exposed skin | [J0]. Each view keeps its own current tan pixels unchanged. |
| **MED** | #EFB5A1 (239,181,161) | #C68974 (198,137,116) | 78.6 18.4 18.3 / 62.7 20.7 20.5 | Skin under the tee | [D-L3, D-L5 Q1, J3-A R] |
| **PALE_R** | #F8C5B5 (248,197,181) | #D49C8A (212,156,138) | 83.6 15.9 14.9 / 69.2 18.5 17.6 | All never-tanned skin | [D-L4, D-L5 Q6, J0] |
| **PALM/SOLE** | #EEC0AE on TAN lit | #BC8873 on TAN shade | 81.3 14.0 15.3 / 61.2 17.4 18.9 | Soles, heel caps, palms | [J0 PALM/SOLE, J2.10, J2.11; D-L4] |

**How the tokens are built.**
- **MED:** MED = PALE_R × (TAN / PALE_R)^0.4 per channel.
  - e = 0.4 means the thin white tee passes about 1/5 of the sun [J0 MED, tan-physiology §4.3, D-L3].
  - Hue (Lab): PALE_R 43°, MED 45°, TAN 46°.
- **PALE_R:** PALE_R is J0's PALE with G lowered, so untanned skin is a touch pinker than the comic's.
  - The v14 pale sits at 62-64° Lab hue (yellowish). v15 moves it to PALE_R [D-L4, D-L5 Q6].
- **PALM/SOLE:** PALM/SOLE = local tan × (1.05, 1.20, 1.28).
  - This is J0's comic sole ratio (1.05, 1.24, 1.28) with the same G × 0.97 shift that turns PALE into PALE_R, because D-L4 makes all untanned skin a touch pinker [J0, D-L4].
  - It replaces J0's #EEC6AE.

### 2.2 Which skin gets which token

One base-tone map is made per view. It is used for both the bare and the clothed image. The clothed image shows only what the garments leave visible [J2 intro, J4.1 "Images"].

**TAN:**
- Face and neck, and the V inside the collar.
- Forearms, and upper arms below the sleeve line.
- Hands: fully tan, backs and fingers, with no glove tan [D-I, J2.11].
- The lowest 10-30 px of each breast below the crop line [J2.8].
- Midriff, flanks, and the lower back down to the waist band.
- Legs below the leg bands.
- The lower buttock below the crescent band.
- Tops of the feet and the toes outside the strap marks.

**MED.** The tee's covered zone [J3-A]:
- Shoulders.
- Upper arms above the sleeve line.
- Armpits.
- Chest and both breasts above the crop line.
- Sides of the ribcage up to the hem line.
- Upper back down to the tee's back hem. In the back view that hem is under the hair, so the visible shoulders outside the hair are MED.
- J3-A's optional ±10 % variation inside MED is **not** used, so the base map stays clean [D-C, D-H3].

**PALE_R:**
- Everything under the denim:
  - the 18 px bands;
  - the crescent lens;
  - the inner-thigh band;
  - the crotch closure [J2.1-J2.5, D-E].
- The flip-flop strap marks [J2.9].

**PALM/SOLE:** soles, heel caps, and palms where a palm shows (back view only) [J2.10, J2.11, D-H2].

**Own colour (never retoned):** these keep their own colour and get no freckles [J3-A, D-E, D-K2, D-K5, J2.12]:
- areolae and nipples;
- the K5 balls and the navel piercing;
- the pubic tuft;
- the band-aid;
- lips, eyes and the face.

### 2.3 The painting method (all views, both images)

1. **Use `tokens15.retone15(img, skin_mask, view, e_target, palm)`.**
   - It fits each skin pixel as P(t)^(1−e)·T(t)^e plus a residual, using the view's current anchors. This is the fit of `freckles15.tan_level`.
   - It keeps t (the shading) and the residual (form, texture).
   - It rebuilds the pixel with:
     - the new base value e_target: TAN 1, MED 0.4, PALE_R 0;
     - the new pale P(t)·k_R, where k_R = PALE_R lit ÷ the view's current pale lit.
2. **Pixels that stay TAN** and are not within 3 px of an old line are copied exactly.
3. **Old lines leave no ghost.** Within 3 px of an old tan line, e is set to e_target exactly.
4. **Edges are built into e_target**, as α (the tan fraction):
   - TAN↔PALE_R: e_target = α.
   - TAN↔MED: e_target = 0.4 + 0.6 α.
   - The edge functions are `crisp(d, w)` and `s_ramp(d, w, R)` in tokens15.py (§3.1).
5. **Quick reference: current pale lit → PALE_R, per channel** (the retone does this exactly):

   | View | Multiplier |
   |---|---|
   | Front | (1.038, 1.000, 1.077) |
   | Back | (1.008, 0.943, 0.995) |
   | Herleft and herright | (1.004, 0.938, 1.006) |

   The front's v14 pale (#EFC5A8) is darker than the other views'. PALE_R makes all four match [M; J1.5 "same in every view"].

### 2.4 Shading rules (all views)

- **One map, one shading pass.** One base-tone map plus one shading pass. The tan map only sets the base tone [J1.1].
- **Keep the full shading of v14:**
  - light side, core shadow and reflected light;
  - the roundness of each buttock and breast;
  - cast shadows.
  - Covered skin has the same form as the tan around it [D-C, J1.2].
- **Shading crosses every line unbroken.** A core-shadow edge is one continuous curve across a tan line. Both tones switch to their shade at the same place [J1.2, D-C, D-H3].
- **Contrast falls in shadow.** The tan/pale ratio is constant, so the step is smaller in shadow. Do not boost it [J1.6].
- **No flat patches:**
  - no beige panels, no sticker highlights, no highlight discs on pale skin;
  - no smudges, no mottling [D-C, D-H3, J1.2].
- **No rims:**
  - no ink line, and no dark, red or light rim or glow at any tan line;
  - no second parallel band, no three-tone stack;
  - no burn strip, no friction marks [J1.3, J1.4, D-C].
- **Curves are smooth.** No stair-step over 1 px, no wobble, no jog [J1.3, D-C, D-H3].
- **Do not draw** [J2.13, J2.14]:
  - glove tan, sock line or helmet-strap lines;
  - bra lines;
  - sunbed spots;
  - a pale crease line in the gluteal fold;
  - any tan line on the face or forehead.
  - The visor's cast shadow (#B76A4C) is lighting, and appears in clothed images only.

---

## 3. Garment lines

### 3.1 Edge types (the only two)

d = distance in px from the clothed garment's edge into the skin, measured perpendicular to the edge. w = where the 50 % point of the line sits.

**Crisp** (all shorts lines and the strap marks) [J1.3 mode C, D-C, D-L5 Q5]:
- One tone step.
- 2 px wide from 10 % to 90 %; 1.5-3 px is allowed.
- Anti-aliased.
- α = `crisp(d, w)`.

**Soft** (tee lines only: sleeves, neckline, crop hem) [J1.3 R, D-L3, D-L5 Q5]:
- An S-ramp: α = 1/(1 + exp(−(d − w)/(R/4.4))).
- 10 % at d = w − R/2, 50 % at d = w, 90 % at d = w + R/2.
- It is smooth along its whole length.

**The band stays.** w > 0 at every shorts and tee edge [D-L5 Q4, D-L4]. The neckline is the only exception: w = 0 there, because the comic shows the tan meeting the collar directly [J2.7, V-comic C19; D-K, the comic wins].

### 3.2 Garment table (all views)

| Garment edge | w | Edge | Tones | Placement | What the clothed image shows | Source |
|---|---|---|---|---|---|---|
| **Waistband, front** (fly included) | 18 px above the clothed waistband's top ink line, hip outline to hip outline | Crisp | PALE_R below / TAN above | Copies the waistband's own dip to the centre front. Same width at the hip outline, never a wedge. No line or notch at the fly. The tuft is drawn over the band and past it into the tan. | An even 18 px PALE_R strip above the waistband | [J2.1, D-C, D-E, D-L4] |
| **Waistband, sides and lower back** | 18 px above the clothed top, **all the way to each outline** | Crisp | PALE_R / TAN | Continues the front band around the hips. No centre-back dip (J2.2 R is not used). | An even 18 px strip | [J2.2, D-L5 Q4] |
| **Leg openings, front** | 18 px below the clothed opening | Crisp | PALE_R above / TAN below | Level under the cuff, then rising along the inner opening to the crotch. One smooth line. The cuff flaps lie over it. No jog at a cuff tip. Not moved up under the hem (J2.3 R is not used). | An 18 px strip below the hem, partly under the cuff flaps | [J2.3, D-C, D-L5 Q4] |
| **Leg openings, profiles** | 18 px | Crisp | PALE_R / TAN | One line: from the front of the thigh, rising to the outer hip under the cuff, then down and back along the rear hem into the crescent. No step, no vertical jog. | An 18 px strip | [J2.4, D-C] |
| **Rear crescent** (back; the back of the profiles) | A lens: **18** px at the outer hip, **22** px at 50 % of the way to the crotch end, **11** px at the crotch end. Smooth in between. | Crisp | PALE_R / TAN | Mirror-symmetric about the cleft (back: u = 1660 − x). Not widest at the crotch. Profiles show its outer part: 18 px at the outer hip, 20 px at the rear contour. | The lens under each rear hem | [J2.5, D-H3, D-L4, D-L5 Q4] |
| **Inner thigh and crotch** | 11 px → 18 px, smoothly, along the inner thigh | Crisp | PALE_R / TAN | The skin closure under the shorts' crotch is PALE_R, continuous with both crescent ends. | Back view only, at the crotch | [J2.5, D-E] |
| **Sleeves** | w = **12** px below the red trim's lower edge (allowed 11-14) | Soft, R = **25** px | MED above / TAN below | A ring square to the upper arm, following the hem. In profile slightly higher at the back than the front. A gentle downward arc in front and back. No ride-up offset (J2.6 R's 13-40 px is not used). | A soft MED band about 12 px wide under the trim | [J2.6, D-L3, D-L5 Q1, Q4, Q5] |
| **Neckline, front V** | w = 0. The 50 % line sits **13 px outside** the collar trim's inner edge (on the covered side), with the V point rounded (radius about 20 px). | Soft, R = **25** px | TAN inside / MED outside | The collar edge itself is at least 90 % TAN. Front: the V point is now at (800, 530) [M], so the 50 % line passes about (800, 543). | Tan right up to the collar. No pale band. | [J2.7, J2.7 R, V-comic C19, D-K, D-L5 Q5] |
| **Neckline, over the shoulders and the back of the neck** | 50 % line 7 px under the collar edge | Soft, R = **14** px | TAN / MED | Profiles: along the collar's side edge at the base of the neck. Back: under the hair, so nothing is drawn. | Tan to the collar | [J2.7 R] |
| **Crop hem** (lower breast) | w = **9** px below the red hem band's lower edge on each breast. It thins smoothly to **4** px between the breasts (front x 770-830). No break. | Soft, R = **40** px | MED above / TAN below | Profiles: from the front of the breast, back and slightly down along the hem. Back view: under the hair, nothing. Below the line: the TAN lower breast and midriff. | A soft MED strip, 9 px on the breasts and 4 px between | [J2.8, J2.8 R, D-L3, D-L5 Q1, Q4, Q5] |
| **Flip-flop straps** | w = 0. The mark is exactly the strap's footprint, measured from the clothed strap of the same view. | Crisp, 2-3 px | PALE_R / TAN | Front: a pale V on each forefoot. The apex is in the first toe web, with a small pale spot at the toe post. Profiles: the near strap arm's diagonal stripe. Back: nothing. Toes are TAN to the tips. | Nothing. The strap covers it, with no halo. | [J2.9, D-E] |
| **Soles and heels** | Profiles: a band 10 px tall (allowed 8-12) along the bottom contour of the near foot. It thins to a 3 px rim under the toes and wraps up the heel as a cap 35 % of the heel height. The far foot gets the same band, widening under the arch. Back: a heel cap 14 px tall at the centre, tapering to 0 at the sides. Front: none. | 2-3 px, no ink | PALM/SOLE | — | Whatever the footbed leaves visible | [J2.10, D-E] |
| **Palms** (back view only) | Palm centre and fingertip pads at full PALM/SOLE | Soft, 8 px (allowed 6-10) along the little-finger edge | PALM/SOLE / TAN | Never a glove-shaped edge | Where the glove leaves skin visible | [J2.11, D-I, D-H2] |
| **Hands** | — | — | TAN | Wrist to fingertips; no glove tan | Unchanged (red fingerless gloves) | [D-I, J2.11] |
| **Band-aid** (her left knee: the viewer's right in front; the near knee in herleft) | — | — | Own colour, masked | No tan mark. No freckles. | Unchanged | [D-K3, J2.12] |

### 3.3 What the clothed images change

Only skin pixels change in the clothed images:
- the PALE_R bands and the crescent lens;
- the MED sleeve band and the MED lower-breast strip;
- palms (back);
- the profile garment geometry (§4);
- the front leg openings (§4.2);
- the K5 bumps (§5);
- the freckle layer (§6).

Garments, gloves, visor, logo and face stay as in v14 [D-I, D-F, J4.1].

---

## 4. Geometry (do this first; the tan lines follow the garments)

### 4.1 The J1.5 landmark check

**Masters.** The front and back views are the masters for heights. The profiles are fixed to them [J1.5].
- Tolerance: ±8 px in h.
- Differences under about 15 px are measurement noise only when the landmark is hard to find [J1.5].

All values are [M] on the frozen inputs.

| Landmark | Front y (h) | Back y (h) | Profile target y (h) | Profile now y | Change |
|---|---|---|---|---|---|
| Sleeve line, outer arm | agrees | agrees | agrees | — | none |
| Side waist (narrowest) | agrees | — | agrees | — | none |
| Navel notch centre | ≈840 (1561); silver ball 823 (1578); gem 855 (1546) | — | **819** (1561); ball → 809, gem → 827 | 890; ball 880, gem 898 | up 71 |
| Waistband top, centre front | 1036 (1365) | — | **1015** (1365) at the front contour | ≈1075 | up 60 |
| Waistband top, side (front: hip outline; profile: mid-depth) | 1002-1007 (1394-1399) | agrees at the outlines [J1.5] | **983** (1397) | ≈992 | up 9 |
| Waistband top, centre back | — | 948 (1458) | **924** (1456) at the rear contour | ≈993 | up 69 |
| Leg opening, lowest point at the front of the thigh (clothed) | 1163 (1238), the mean of both sides (§4.2) | — | **1142** (1238) at the front contour | ≈1198 | up 56 |
| Bare leg line, front of the thigh | 1181 (1220) | — | **1160** (1220) | ≈1200 | up 40 |
| Rear hem at the cheek centre / rear contour | — | ≈1135 (1271) | **1109** (1271) | ≈1150 | up 41 |
| Gluteal fold (back: fold ink at the cheek centre; profile: where the rear under-curve meets the thigh) | — | 1244 (1162) | **1218** (1162) | ≈1298 | up 80 |
| Profile bust and crop hem | — | — | (16-20 px low) | — | **not fixed in v15** (§10) |

Profile bare waist line after the fix, 18 px above the clothed top:
- front contour: 997;
- mid-depth: 965;
- rear contour: 906.

### 4.2 Front (master; one garment fix)

**F-G1. The clothed leg openings become mirror-symmetric about x = 800.** The CF axis is the V point (800, 530) and the navel at x 800 [M].
- Now they differ by up to 16 px between the sides [M].
- At each offset, the target is the mean of the two sides now.
- The bare leg line then sits exactly 18 px below (J2.3). Now the band is 9-25 px wide [M].

Targets (y of the clothed opening's lowest edge, cuff included; line = +18):

| Offset from x 800 | Her right x / her left x | Now (her right / her left) | Target clothed | Target bare line |
|---|---|---|---|---|
| ±60 | 740 / 860 | 1173 / 1158 | 1166 | 1184 |
| ±80 | 720 / 880 | 1165 / 1149 | 1157 | 1175 |
| ±100 | 700 / 900 | 1161 / 1158 | 1160 | 1178 |
| ±120 | 680 / 920 | 1159 / 1169 | 1164 | 1182 |
| ±140 | 660 / 940 | 1173 / 1162 | 1168 | 1186 |
| ±160 | 640 / 960 | 1171 / 1155 | 1163 | 1181 |
| ±180 | 620 / 980 | 1165 / 1147 | 1156 | 1174 |
| ±200 | 600 / 1000 | 1157 / 1154 | 1156 | 1174 |

How to apply the targets:
- Smooth the target curve. Do not copy noise from the table.
- Redraw the opening's ink, the cuff flaps and the denim shading to it.
- Keep the thigh outlines.
- Re-ink to the D standard: tapered, crisp, no doubled lines.

**F-G2. Waistband band.** It is now 18-21 px [M; x 640-680 is 21]. Make it 18 everywhere [J2.1].

### 4.3 Back (master; tan-line fixes only)

**B-G1. Waist line.**
- Now, within about 40 px of each hip outline (x ≈ 600-660 and 1000-1060), the bare line dips under the waistband, so no band shows [M].
- Fix: the band is 18 px above the clothed top all the way to the outline [J2.2].

**B-G2. Crescent.**
- Now an uneven band [M]: about 20 px at the outer hip, 40-44 px in the middle, 9-14 px at the crotch end.
- Make it the J2.5 lens (18 / 22 / 11), mirror-symmetric about x 830 [J2.5, D-H3].
- The rear hem and the fold do not move.

### 4.4 Herleft (the master profile; fix once, then mirror)

Do these in this order: the clothed image first, then the bare to match [J1.5].

1. **L-G1. Waistband.** Redraw the clothed waistband so its top ink line passes:
   - front contour: 1015;
   - mid-depth (x ≈ 800): 983;
   - rear contour: 924.
   It is one smooth curve rising toward the back. Keep its height, belt loops and style.
2. **L-G2. Leg opening.** Redraw the clothed leg opening so that:
   - its lowest point at the front contour is 1142;
   - the rear hem meets the rear contour at 1109.
   The cuff flap at the outer hip moves with the hem. The denim between the new edges is repainted with v14's shading.
3. **L-G3. Gluteal fold.**
   - Reshape the lower buttock so the rear under-curve meets the thigh at y 1218.
   - Raise the buttock's most posterior point by about half that (≈ 40 px).
   - Keep its depth (x) and roundness.
   - Continue the thigh's rear contour smoothly below.
   - The near hand and forearm stay where they are. Re-composite them over the reshaped hip.
4. **L-G4. Navel.**
   - Move the navel notch, the silver ball and the red gem up 71 px together, along the unchanged belly contour.
   - Re-ink the notch.
   - Do not change the piercing [D-K2, D-E].
5. **L-G5. Bare lines.** The bare tan lines then follow the new clothed edges (§3.2). The bare waist line passes 997 / 965 / 906.
6. **L-G6. Check.** Re-run the landmark table (§9). Every row must be within ±8 px.

### 4.5 Herright (built from herleft v15)

Herright v14 is herleft v14 mirrored (u = 1663 − x), except in three regions [M; D-A, J0]:

| Region | x | y | What it holds |
|---|---|---|---|
| Head | 842-993 | 94-435 (both images) | Face, the thick face lock on her right cheek, and the ahoge arching away |
| Chest | 903-1007 | 528-597 (clothed) | No logo: the logo is on her left chest, the far side here |
| Knee | 820-915 | 1596-1744 (both images) | No band-aid: her right knee |

Building herright v15:
1. Mirror herleft's clean v15 pair.
2. Copy those three regions back from the herright frozen input, blended with no seam [D-G].
3. In the chest region, draw the K5 near-breast bumps (the mirror of herleft's) on top (§5).
4. Herright gets its own freckle draw (§6.4).

---

## 5. Piercings (K5 nipple barbells; K2 navel)

### 5.1 Measured anatomy [M] (`fix15/rules/measure_nipples.py` on the frozen bare inputs)

| View | Nipple centre | Nipple size (w×h) | Areola size | Areola tone |
|---|---|---|---|---|
| Front | Her right (708.9, 579.0), her left (891.1, 579.0) | 7×8 px | 18×19 px | L 71, a* 21 |
| Herleft | Near breast apex, knob x 663-670, y 570-582 | (centre ≈ (667, 576)) | — | — |
| Herright | Near breast apex (996, 576) | (mirror) | — | — |

### 5.2 The barbell (all bare views) [D-K5]

- **Type and metal:**
  - a horizontal, straight barbell through each nipple;
  - polished silver #A3A1A8, matching the navel piercing's silver ball.
- **Balls:**
  - 4 px diameter, which is about 0.57 × the 7 px nipple, inside K5's "half to two thirds";
  - a soft dark lower edge (ink #140B0E at about 60 %, 1 px);
  - a silver core;
  - one 1 px specular highlight (#F4F4F6) at the upper left.
- **Bar:**
  - 12 px from ball centre to ball centre (≈ 9 mm);
  - hidden inside the nipple, so no bar pixel shows.
- **Placement:** both barbells are level and mirror-symmetric. The areola and nipple rules of DECISIONS E still apply: no donut, matching size and tone [D-E].

### 5.3 How each view shows it

| View | Bare | Clothed |
|---|---|---|
| Front | Both nipples. Balls centred at (703, 579) and (715, 579), and (885, 579) and (897, 579). | Three bumps per breast, level, at y 579: x 686 / **709** / 732 and 868 / **891** / 914. |
| Herleft | Near breast only: the near ball at (667, 577), on the near face of the nipple. The far breast: nothing. | A nipple knob on the shirt contour at (655, 576): 21 px tall, protruding 3 px, ink following it with no corner. Plus the near-ball bump, 10×9 px, centred 7 px inside the contour at (662, 577). The far ball is hidden. |
| Herright | Mirror: near ball at (996, 577) | Mirror: knob at (1008, 576), near-ball bump at (1001, 577) |
| Back | Not visible | Not visible |

### 5.4 Drawing the clothed bumps

This follows the comic's way; the source is [D-K5, comic p3 f0e82b9e, p2 33a7fbe2, the user's front af7a4a11].

- **Sizes:**
  - nipple bump: 24 px wide × 21 px tall;
  - ball bumps: 14 × 11 px.
  - So the nipple bump is about 1.7 × a ball bump's width, and clearly taller and rounder.
  - The nipple bump is always the biggest and sits in the middle. Never only the balls. Never three equal bumps.
- **Each bump has:**
  - a thin dark ink arc around its lower side, U-shaped: #140B0E, 1.5 px at the bottom, fading to 0 at both ends;
  - a soft grey-blue shadow (#A9BACB) just beneath, 2-4 px, blurred;
  - a light top (#F7F7F7 to #FFFFFF).
- **Style:** subtle and small, with soft folds in the fabric. Left and right are symmetric.
- **The logo.** Her left breast's bumps overlap the print. The bumps are drawn over it:
  - the ink arcs go on top of the print;
  - the shadow multiplies over the red letters;
  - the letters are not moved or cut.

**Spacing differs from the bare on purpose.** The clothed bumps are spaced ±23 px. The bare balls are at ±6 px. This follows the comic and af7, which draw the tenting larger than the anatomy; the bare follows K5's text. Reviewers must not flag this [D-K, D-K5].

### 5.5 Navel (K2)

- Unchanged in every view: the red gem and the silver ball, the same type, size and colours as v14 [D-K2].
- In the profiles it moves up 71 px with the notch (§4.4 L-G4).
- No freckles on it.

---

## 6. Freckles (LAST step, the v15 tool in `fix15/freckles/`)

### 6.1 Process [D-B, J4.1]

1. Do the freckles only after the `*_clean_v15.png` pair of the view passes §8 A-E.
2. Update `fix15/freckles/maps/<view>.json` (`make_views15.py`) to the v15 geometry:
   - profiles: `fold_y_default` 1218 (now 1296);
   - the `patch_zone` and fold zone moved up with the fold;
   - the navel no-dot polygon moved up 71 px;
   - all views: the K5 balls inside the areola no-dot polygons;
   - the band-aid no-dot zone.
3. Run the tool once per view, with one layer multiplied into both images:

   ```
   python3 freckles15.py apply --view <view> \
     --clothed <clothed_clean_v15> --bare <bare_clean_v15> \
     --out-clothed <clothed_v15> --out-bare <bare_v15> \
     --stats <view>_stats.json --layer <view>_layer.npz \
     --map <view>_map.npy --dots <view>_dots.json
   ```

   Then run `crossview` on the four stats files.
4. The face is unchanged: its canon freckles stay; there are no new dots on the head [D-F, D-B, J4.1].
5. Never erase dots on a v15 output. Use `unrender` with the saved layer [tool README].

### 6.2 Tool settings that must be in place first

| Setting | Value | Why |
|---|---|---|
| `W_crop` | **40** (the tool has 80) | The freckle ramp must match the tan ramp of the same edge [J4.3 "they match"]. The crop tan ramp is R = 40 (§3.2). |
| Butt patch at the shorts line | Multiply the patch by g(d_den, W_denim = 12), as the scatter already is | Now `density15` adds the patch after `D = D * gd`, so the patch starts at full density right at the crescent line. L6 says it "thins toward the tan line" [D-L6, J4.3]. |
| Herright | `mirror_noise` false; its own `noise_seed`, dot seed and `spot_seed` | Her right side is not her left side mirrored. A mirrored patchiness reads as a copy on the sheet [J4.1 spacing, J4.3 spots "not mirrored"]. |
| Everything else | The tool's V15 defaults, as listed below | — |

The V15 defaults:
- Patch: `patch_target` 81, `butt_peak` 88, L = 81/3/1.6 = 16.9, `max_map` 100.
- Ramps: `W_denim` 12, `W_sleeve` 25, `W_neck` 25.
- Noise: ±30 % at 50 px plus ±10 % at 20 px.
- Outlines: `outline_cap_px` 25 with flattened dots.
- Fold: 0 within 3 px, × 0.5 within 10 px.
- Cleft: `cleft_min` 0.35 from 30 to 110 px.
- Crotch end: 0 for 20 px, then a 16 px fade.
- Patch fade: t 0 → 0.55 (fold → knee).
- Patch side weights: `patch_lat` 0.30, `patch_med` 0.35.
- Hair: `hair_fade` 35 px to 0.5.
- Sparse zones: `sparse_map` 15, with clusters of 3-6.
- Hands: 0.
- Spots per cheek: 1-2 (3-4 px, contrast 0.10-0.15), a mole with p 0.5 (3-5 px).
- Groin: 0-1 spot and 0-1 mole.

### 6.3 Density plan (L6)

- **The butt patch** is the densest body freckling:
  - Core map **81** (78-85), the v14b-calibrated comic crescent density, on the **tanned** lower buttock below the pale crescent.
  - It carries down the backs of the thighs as one patch, fading to the scatter level by mid-thigh.
  - It thins toward the shorts line over W = 12 px [D-L1, D-L6].
- **The scatter:**
  - The densest scatter zone is 1/3 of the patch: 27 map.
  - The other zones follow L6's order: forearms ≈ fronts of the thighs > upper arms below the sleeve > shins > lower back > flanks > midriff.
  - Under the tee: 0.05-0.4 × L.
  - Under the denim: spots only [D-L2, D-L6, J4.3].
- **Ramps** use g(d) = 1/(1 + exp(−(d − W/2)/(W/4.4))). d is measured from the line's 50 % point into the tan.

  | Edge | W | Falls to |
  |---|---|---|
  | Shorts lines and strap marks | 12 | 0 |
  | Sleeves | 25 | the under-tee value |
  | Neckline | 25 | the under-tee value |
  | Crop hem | 40 | the under-tee value |

  No other density step runs parallel to any line [J4.3, D-L5 Q5].
- **Dot rules:** all as J4.1 (size, shape, spacing, colour, strength 0.9 on tan) [J4.1].
  - No dots on ink, in the rim-light band, or within 3 px of the fold.
  - Capped and flattened within 25 px of an outline.
  - Never a row, arc or band.
- **Lower back.** J4.3 gives 1.4 for the lower back. v15 uses 1.25 so that L6's order (upper arms 1.4 > shins 1.3 > lower back) holds [D-L6 wins over J4.3].
- **Hands.** J4.3's 1.4 is not used. L2's list does not include hands [D-L2].
- **Visible density.** Visible ≈ 0.42 × map at 60 or more, 0.55 × at 20-60, and 0.7 × below 20 [J0]. So the patch shows about 34 per 50x50, and the densest scatter about 15.

### 6.4 Zone list per view (map dots per 50x50 px)

**Front** (no butt patch):

| Zone | Map | Notes |
|---|---|---|
| Fronts of the thighs below the leg bands | 27 | Ramp W 12 at the leg lines |
| Sides of the thighs | 20 | |
| Inner thighs | 8 | Loose clusters (<15) |
| Knees, shins | 22 | Band-aid masked (viewer's right knee) |
| Tops of the feet and toes | 22 | 0 on the strap V, ramp W 12 |
| Forearms (front 17, outer 27) | 17-27 | |
| Hands | 0 | Fading in over 25 px above the wrist |
| Upper arms below the sleeve: front / outer | 10 / 24 | Ramp W 25 down to the under-tee value |
| V of the chest | 15 | Ramp W 25 |
| Bare lower breast | 7 | Ramp W 40 |
| Midriff | 12 | |
| Flanks | 17 | |
| Under the tee: shoulder tops / chest and breasts / sides and armpits | 7 / 2.5 / 1 | |
| Under the denim, the PALE_R bands, the groin | 0, plus 0-1 faint spot and 0-1 mole | |
| Face, areolae, nipples, K5 balls, navel, tuft | 0 new | |

**Back:**

| Zone | Map | Notes |
|---|---|---|
| Tanned lower buttock, crescent line to the fold, outer 2/3 | **81** | Ramp W 12 at the crescent line |
| Same, inner third toward the cleft | 28 (× 0.35) | |
| Last 20 px at the crotch end | 0 | |
| Backs of the thighs, fold → mid-thigh | 81 → 17 | Fold 1243-1244, knee y 1700, mid-thigh ≈ 1494 |
| Fold crease | 0 within 3 px, × 0.5 within 10 px | Continuous across it otherwise |
| Backs of the thighs below mid-thigh: middle / outer / inner | 17 / 20 / 8 | |
| Back of the knee | 6 | |
| Calves | 15 | |
| Heels | 7 | 0 on the heel caps |
| Lower back, hair tips to the waist band | 21 | × 0.5 at the hair tips, full 35 px below |
| Flanks | 17 | |
| Upper arms below the sleeve (back / outer) | 24 | Ramp W 25 |
| Forearms (back / outer) | 27 | |
| Hands, palms | 0 | |
| Shoulders outside the hair (MED) | 7 | |
| Under the denim (incl. the PALE_R crescent) | 1-2 faint spots and 0-1 mole per cheek | Not mirrored; at least 15 px from the cleft, the hem and any line |

**Herleft** (herright: the same values, its own draw):

| Zone | Map | Notes |
|---|---|---|
| Tanned lower buttock below the rear band, facing straight back | 81 | Tapering to × 0.30 (24) toward the side. Outline cap within 25 px of the rear contour. Ramp W 12. |
| Back of the thigh, fold (1218) → mid-thigh (≈ 1483) | 81 → 17 | Knee y 1700 |
| Outer hip and side of the thigh below the cuff | 20 | Ramp W 12 |
| Front of the thigh (front edge) | 27 | |
| Knee and shin: front / side | 22 / 19 | Herleft band-aid masked |
| Tops of the feet | 22 | 0 on the strap stripe |
| Forearm (outer) / upper arm below the sleeve (outer) | 27 / 24 | Ramp W 25 |
| Flank / midriff (front edge) / lower back (rear edge) | 17 / 12 / 21 | |
| Bare lower breast / V and side of the neck | 7 / 15 | Ramps W 40 / W 25 |
| Shoulder and upper arm under the tee | 7 | |
| Under the denim | Spots only, as in the back view | |

---

## 7. Task list per view (v14 → v15, in this order)

### Every view

1. Copy the frozen inputs (§1.1) to `fix15/<view>/`.
2. Geometry, clothed first (§4).
3. Build the base-tone map:
   - Lines are placed from the clothed garment of the same view.
   - Use the widths and edges of §3.2.
4. Retone the bare skin with `retone15` (§2.3).
5. Retone the visible skin of the clothed image with the same map.
6. K5 (§5).
7. Sweep at 3x: linework [D-D], butt smoothness [D-H3], no rims or seams.
8. Save the `*_clean_v15.png` pair.
9. Freckles (§6).
10. Save the finals.
11. Regression maps against the frozen inputs [D-A].

### Front

1. F-G1: make the leg openings symmetric (table in §4.2).
2. Waist band 18 [F-G2]. Leg bands 18. Crisp, PALE_R.
3. Tee zone → MED.
4. Sleeve lines: soft, w 12, R 25. Now crisp, 11-13 px [M].
5. V-neck: soft, 50 % line 13 px under the collar, R 25. Now crisp at the collar.
6. Crop line: soft, w 9 on the breasts and 4 between, R 40. Now crisp, 7-9 px, about 5 between [M].
7. Strap V marks: PALE_R, crisp, the exact footprint, no halo. Toes TAN.
8. Hands TAN (already). There is no palm tone in the front view: the backs of the hands show [D-H2].
9. Band-aid masked. Tuft over the waist band.
10. K5: bare balls; clothed bumps over the logo (§5.3, §5.4).
11. Freckles: scatter only.

### Back

1. B-G1: waist band 18 above the waistband right to both outlines.
2. B-G2: crescent lens 18 / 22 / 11, mirror-symmetric about x 830.
3. Inner-thigh band 11 → 18. Crotch closure PALE_R.
4. Shoulders outside the hair → MED. Sleeve lines soft (w 12, R 25).
5. Lower back TAN from the hair tips to the band.
6. Palms PALM/SOLE with an 8 px soft edge. Heel caps 14 px.
7. No K5 (not visible).
8. Freckles: patch plus scatter.

### Herleft

1. L-G1 to L-G6 (§4.4).
2. Shorts bands 18 crisp; rear band 18 → 20 at the rear contour; no jog at the cuff.
3. Tee zone MED.
4. Sleeve: soft, w 12, R 25, slightly higher at the back.
5. Crop line: soft, w 9, R 40, back and down along the hem.
6. Side-neck line: soft, 7 px under the collar, R 14.
7. Near foot: sole band 10 px, 3 px rim under the toes, heel cap 35 %. Far foot: band widening under the arch. Near strap stripe.
8. Band-aid masked (near knee).
9. K5: near ball at (667, 577). Knob and near-ball bump. The logo stays.
10. Navel moved, unchanged otherwise.
11. Freckles: patch at the back of the buttock and thigh, plus scatter.

### Herright

1. Build from the herleft clean v15 (§4.5): mirror, then restore the three regions, then K5 bumps over the chest region.
2. Check: outside the three regions, herright clean v15 equals the mirrored herleft clean v15, within ±1 per channel.
3. Freckles: its own draw (§6.2).

---

## 8. Acceptance checklist for reviewers

Check each view, both images. Measure with the scripts in §9. Any FAIL sends the view back.

### A. Inputs and regression

- [ ] It started from the frozen inputs of §1.1 [D-A].
- [ ] There is a difference map against the frozen input for both images. Every changed region is one this file asks for.
- [ ] No outline got lighter, thinner, softer, doubled or broken [D-A, D-D].
- [ ] Outside the changed regions the pixels are identical, within ±1.

### B. Tones and shading

- [ ] Lit PALE_R skin is within ±4 per channel of (248,197,181), measured as the p90 of the pale cluster with `tokens.py` / `probe.py`.
- [ ] Lit MED (shoulder tops, upper arms above the sleeve, upper chest) is within ±5 of (239,181,161).
- [ ] TAN pixels away from changed lines are unchanged.
- [ ] Lab hue: PALE_R 40-47°, MED 42-48°. No pale area is still yellow (above 55°) [D-L4].
- [ ] The palm/sole hue is close to PALM/SOLE (#EEC0AE on lit tan).
- [ ] Shading is intact: the core shadows, the roundness of the buttocks and breasts, the reflected light [D-C, D-H3].
- [ ] Shadow edges run straight across every line [J1.2].
- [ ] No flat or sticker patches, no highlight discs, no mottling or smudges at 1x and 3x [D-C, D-H3].
- [ ] No rims [J1.3]: across every line the luminance profile is monotone within ±2 levels over ±10 px (no overshoot). No ink and no second band.
- [ ] Hands are fully TAN [D-I]. Glove tan is a HIGH defect.

### C. Lines

Measure the widths perpendicular to the edge (`bandwidth.py`).

- [ ] Shorts bands are 18 ± 2 px, including at the hip outlines (back, B-G1) and under the cuffs.
- [ ] Crescent: 18 ± 2 at the outer end, 22 ± 2 at the middle, 11 ± 2 at the crotch end. It is a lens, not an even band.
- [ ] Sleeve: the 50 % point is 12 ± 2 below the trim. The 10-90 width is 25 ± 5.
- [ ] Crop: the 50 % point is 9 ± 2 on the breasts and 4 ± 1 between. The 10-90 width is 40 ± 8.
- [ ] V-neck: the 50 % line is 13 ± 3 under the collar, and the collar edge is at least 90 % TAN. Side-neck: 7 ± 2 under the collar, width 14 ± 4.
- [ ] Shorts and strap edges are crisp, 10-90 in 1.5-3 px.
- [ ] No step or jog at a cuff flap or at the side of the hip [D-C].
- [ ] Symmetry:
  - back crescents and waist line mirror about x 830 within 4 px;
  - front leg lines within 6 px about x 800;
  - front waist line within 4 px [D-H3].
- [ ] Strap marks are the strap's exact footprint, with no halo in the clothed image. Toes are tan [J2.9].
- [ ] Soles, heel caps and palms are as in §3.2 [J2.10, J2.11].
- [ ] The band-aid has no tan mark and no freckles [J2.12].
- [ ] Clothed images:
  - an even PALE_R strip at every shorts edge;
  - a soft MED band under the sleeve trims;
  - a soft MED strip under the crop hem;
  - tan right to the collar.

### D. Geometry

- [ ] Every profile row of the §4.1 table is within ±8 px of its target (herleft and herright alike).
- [ ] Front leg openings are symmetric per §4.2, within 6 px.
- [ ] The profile garment edges are clean, re-inked to the D standard. The near hand and forearm are untouched.
- [ ] Herright equals the mirrored herleft outside the three §4.5 regions. The head, the chest without the logo, and the knee without the band-aid are correct and seamless.

### E. Piercings

- [ ] Bare front: two silver balls per nipple at the §5.3 positions, ±1 px, 4 px each, with a highlight. Level and symmetric. No visible bar.
- [ ] Bare profiles: the near ball only.
- [ ] Back: none.
- [ ] Clothed front: three bumps per breast. The nipple bump is the biggest (about 1.7 × a ball bump's width, ±0.2), taller, and in the middle. U-shaped ink arcs, a grey-blue shadow, light tops. Symmetric, subtle.
- [ ] Clothed profiles: the knob on the contour plus the near-ball bump.
- [ ] The navel (K2) is unchanged, and moved with the profile fix.

### F. Freckles

- [ ] `apply` reports 0 failed checks per view. `crossview` reports 0 failed.
  - Tool targets:
    - patch core map 72-92;
    - visible 15-45;
    - mid-thigh / scatter 0.75-1.45;
    - densest scatter / patch 0.25-0.42;
    - ramp at W/2 0.30-0.70 and at the line ≤ 0.22;
    - under-tee floor 0.65-1.45;
    - band ratio 0.8-1.25;
    - dot median 1.6-2.8 px;
    - inhomogeneous NN 0.70-1.15;
    - cross-view 0.75-1.33.
- [ ] The patch sits on the TAN below the pale crescent. It runs across the fold onto the backs of the thighs as one patch, lighter on the inner thigh, gone to scatter by mid-thigh [D-L1, D-L6].
- [ ] PALE_R skin carries no field. Only 1-2 faint spots and 0-1 mole per cheek, different on each cheek [D-L1, J4.3].
- [ ] The patch thins toward the crescent line: no density peak at the line, and no island of dots on the pale strip.
- [ ] Scatter: light, irregular, clumped. Never along an outline, a line or the rim band. Never an all-over spray [D-L2, D-B, J4.1].
- [ ] No dots on:
  - the face (unchanged), hair, ink;
  - areolae, nipples, K5 balls, the navel, the tuft;
  - the band-aid, palms, soles, strap marks, hands.
- [ ] Clothed and bare use one layer. The dots are cut at the hems [J4.1].

### G. Do not flag (decided or out of scope)

- The clothed bump spacing (±23 px) against the bare ball spacing (±6 px) (§5.4).
- The profile bust and crop hem being 16-20 px low (§10).
- The face and face freckles, the far foot's height, the visor length [D-F].
- The logo overlapping her left bump cluster in front. This is decided: the bumps are drawn over the print (§5.4).

---

## 9. Measuring tools (`fix15/rules/`, read-only on the inputs)

| Script | What it does |
|---|---|
| `measure_v14.py <view> x0,x1,… y0 y1` | Clothed denim / pale / red runs per column on the frozen inputs, with the bare sole |
| `m2.py <view> xs y0 y1` | Garment (clothed ≠ bare) / pale / red / ink runs per column |
| `probe.py <image> xs y0 y1 [pale\|tan\|ink\|all]` | Column class strings; crown and sole |
| `bandwidth.py <view> x0 y0 x1 y1 [step]` | Perpendicular width of the visible pale strip beside the garment |
| `garment.py` | Garment top and bottom per column |
| `measure_nipples.py <bare> x y …` | Areola and nipple position and size |
| `tokens.py` | The current pale and tan anchors per view |
| `tokens15.py` | The token table; `retone15`, `crisp`, `s_ramp` (§2.3) |

Evidence images (same folder):

| Topic | Images |
|---|---|
| Profiles | `ov_v14_all.png`, `hl14_hips_grid.png`, `hl14_front_zoom.png`, `hl14_rear_zoom.png` |
| Back | `bk14_hips.png`, `bk14_crescent_zoom.png`, `bk14_gmask.png` |
| Navel | `navel_v14_zoom.png` |
| Front chest and bumps | `front14_chest.png`, `hl14_nip_zoom.png`, `af7_chest.png`, `af7_bumps_grid.png`, `p2_bumps_grid.png`, `p3_bumps_grid.png`, `logo_v14_vs_af7.png` |
| Front symmetry | `front14_sym.png` |
| Retone | `retone_demo_back.png` (v14 / PALE_R / MED demo) |

---

## 10. Known open items (outside v15, or for the lead)

1. **Profile bust and crop hem** are 16-20 px low against the front. They are not fixed in v15 [J1.5].
2. **Front against back side seam** (older finding): the waistband differs by about 30 px and the leg opening's outer end by about 55 px where the two views meet at the hip outline. This needs the lead's call. It is not changed in v15.
3. **Front leg-opening asymmetry** is fixed by averaging (§4.2). If the lead prefers one side as the master instead, re-run §4.2.
4. **Logo against the bumps on her left breast** (front): the bumps are drawn over the print. The user has not seen this combination.
5. **Freckle tool gaps** (§6.2): the patch is missing the shorts-line ramp; `W_crop` is 80, not 40; herright uses mirrored noise. Fix these before the freckle step.
6. **v14 was still moving at 00:46-00:50** (front repose2 stage8, back stages2 t07). If a later v14 appears, refresh §1.1 and re-measure.
7. **Herleft never had a freckled v14 final.** The clean input is the v14 state.

---

## Appendix: how every RULES_J HOLD and option is resolved

| RULES_J item | v15 rule | Source |
|---|---|---|
| Q1, tee zone | MED (J3-A R). The sleeve band and lower-breast strip in the clothed images are MED. | D-L5 Q1 |
| Q2, butt freckles | (c), the real patch (J4.3, as set by L6). J4.2 C1-C4 and (b) are not used. | D-L1, D-L5 Q2, D-L6 |
| Q3, body freckles | Scattered; the densest zone is 1/3 of the patch | D-L2, D-L5 Q3, D-L6 |
| Q4, pale band | Keep w > 0 at every shorts and tee edge. The V-neck keeps w = 0 (comic). Not used: J2.2 R, J2.3 R, J2.5 R (LIGHT_TAN), J2.6 R ride-up. | D-L4, D-L5 Q4, D-K |
| Q5, edges | Crisp 2 px for the shorts and straps. Soft for the tee: sleeves R 25, front V R 25, side neck R 14, crop R 40 (the low end of J1.3 R's 40-130, because the visible strip is 9 px and the lower breast below it only 10-30 px). | D-L3, D-L5 Q5 |
| Q6, untanned hue | PALE_R; palms and soles G × 0.97 | D-L4, D-L5 Q6 |
| Q7, upper body | J3-A T-shirt tan only. J3-B and J3-C are not used. | D-K1, D-L5 Q7 |
| J3-A optional MED variation | Not used | D-C, D-H3 |
| J4.3 level knob L | Patch 81; L = 16.9 | D-L6 |
| J4.3 crop freckle W 80 | 40, to match the crop tan ramp | J4.3 "they match" |
| J4.3 lower back 1.4, hands 1.4 | 1.25 and 0 | D-L6 order, D-L2 list |
| J2.11 palms "a little lighter" | PALM/SOLE token, soft edge | J2.11, D-I |
| K5, K2, K3, K4 | As §5, §3.2; hair is exactly as the originals, with no colour change | D-K2 to D-K5 |
