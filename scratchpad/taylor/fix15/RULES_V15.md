# RULES_V15: Taylor's turnaround, v14 → v15 (tan lines, skin tones, geometry, piercings, freckles, heads)

**Revision 2** (2026-12-05, about 02:40). Rev 1 (01:13) is kept as `fix15/rules/r2/RULES_V15_rev1.md`. Every review item on rev 1 is answered in the changelog at the end.

**Status: NOT READY TO PAINT AS A WHOLE.** The lead must answer the gates in §0 first. What can start now, and what waits, is listed there. Gates G1 (profile geometry), G2 (K5 spacing) and G5 (show the user the PALE_R demo) block work. The other gates have a default that applies until the lead answers.

> **Rev 2 amendments (2026-12-05, 05:40; DECISIONS R and S).** These override the text below:
> - G1 = D-final and G2 = B, per `fix15/g1/G1_DECISION.md`. It supersedes §0 G1/G2, §4.1, §4.4 (L-G1 to L-G3), §4.5
>   (the herright chest box goes to y 610), §5.2 (the bar segment shows) and §10.1-10.3.
> - G3 (b), G4 (c), G5 PALE_R (the user chose it), G6 (a), G7 move the logo.
> - af7a4a11 is a render, not an original (DECISIONS R1).
> - The merge order before v15 is DECISIONS P6. Sections O and P (definition lines, outline) apply to every image (P7).

This is the only rulebook for v15. It replaces RULES_J rev 2 for the v15 pass. Every HOLD in RULES_J is settled here, using DECISIONS L5 and L6, the rest of K and L, and M. Where a rule says "now", that is the measured state of the frozen v14 inputs (§1).

**Order of authority.** It follows DECISIONS K: "The ORIGINAL COMIC IMAGES win over the text documents wherever they differ."
1. The original comic images (and the user's own front af7a4a11).
2. DECISIONS, newest first: **M** (front head square-on; side and back heads checked against the strict 90-degree profile), then L, then K, then the earlier sections.
3. `taylor_spec.md`, including its canvas numbers in §1, which are the height reference for J1.5.
4. RULES_J rev 2.

**Source tags.**

| Tag | Source |
|---|---|
| [J2.5] | RULES_J rev 2, that section |
| [D-L5 Q4] | DECISIONS L5, answer Q4 |
| [D-K5] | DECISIONS K5 (other D- tags work the same way; [D-M1], [D-M1b], [D-M2] are section M) |
| [spec §1] | `/home/user/kyoko-agent/taylor/taylor_spec.md`, that section |
| [comic] | the original pages and close-ups in `/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/`. Never open or use cb07da2d. |
| [M] | measured for this rulebook with the scripts in `fix15/rules/` and `fix15/rules/r2/`. This is a measurement, not a rule. |
| [R-rules] | the independent review of rev 1; its evidence images are in `fix15/review/rules/` |

**Conventions.**
- Pixels are each view's own pixels.
  - Front is 1696x2528.
  - Back, herleft and herright are 1664x2496, the spec canvas size.
- y runs down. h = height above the bare sole line, in px.
- Bare sole lines [M]:

  | View | Bare sole y |
  |---|---|
  | Front | 2401 |
  | Back | 2406 |
  | Herleft | 2380 |
  | Herright | 2380 |
  | Spec canvas [spec §1] | 2382 |

- Scale: 1 cm ≈ 13.4 px [J0].
- Freckle density is in map dots per 50x50 px [J0].
- "Her left" is Taylor's left:
  - Front view: her left is the viewer's right (x > 800).
  - Back view: her left is the viewer's left (x < 830).
  - Herleft view: she faces image-left, so her front contour has the smaller x.
  - Herright is herleft mirrored, u = 1663 − x [D-A, J0].

---

## 0. Lead gates (answer before the blocked steps start)

Each gate lists its options, the default that applies until the lead answers, and what it blocks.

| Gate | Question | Options | Default until answered | Blocks |
|---|---|---|---|---|
| **G1** | Which heights are the master for the profiles? (§4.1) | **A** (recommended): the spec canvas. Keep the profile navel, centre-front waistband, mid-depth waistband, front leg opening and outer-hip apex, which match the spec or sit between front and back. Move only the buttock and rear garment to the back view, which matches the spec crotch: fold, rear hem, centre-back waistband. **B** (rev 1): front and back are the masters. The profile navel moves up 71 px and the CF waistband up 60. This contradicts the spec (navel 66 px above it) and shortens the profile midriff by 25 %. **C**: A now, plus a later pass that re-proportions the front to the spec. Front navel, waistband, crotch and knee move down about 45-80 px, the head about 28 px. That pass is outside v15. | **None. Blocking.** | §4.4 (all herleft geometry), §4.5 (the herright build), the profile tan lines and freckle maps that follow them. The front and back are not blocked. |
| **G2** | K5 spacing: the clothed bumps and the bare balls describe different hardware (§5.2). | **A** (recommended): bare balls at ±11 px (a 14 mm bar). Clothed bumps sit over them: ball bumps centred at ±13, nipple bump 20 px wide, ball bumps 12 px wide (ratio 1.67), touching. Clothed and bare overlay within 2-3 px. **B**: bare ±11. Clothed kept at af7's ±23 (60 px cluster). The tenting is drawn bigger than the anatomy, and the riggers are told about the 12 px overlay offset. **C** (rev 1): bare ±6, clothed ±23. Not recommended: the balls almost touch the nipple (0.5 px gap) and the overlay is off by 17 px. | **None. Blocking.** | §5 drawing in the front images (both). The profiles are not affected: the bar points at the viewer there (§5.3). |
| **G3** | Crop-hem ramp: L5 Q5 maps the freckle ramp widths to J4.3, which gives crop W = 80. Rev 1 used W 40 to match a tan ramp R 40. | **(a)** tan R 40, freckle W 40. This changes a user-mapped value. **(b)** tan R 80, freckle W 80 (J4.3's "they match", and inside J1.3 R's 40-130). | **(b)**: it follows L5 literally. The tool was set to W 40 at 02:31 (following rev 1); T3 (W_crop back to 80) is done in the r1 tool (05:31 READY), and `--w-crop 40` gives (a). | Nothing. The crop line is script-built, so switching later means re-running the base map, the retone and the freckle step. |
| **G4** | Freckles on the backs of the hands (§6.3) | **(a)** 0, as in rev 1 and the tool now. This leaves a glove-shaped boundary in the freckle layer, the cue DECISIONS I rejected. **(b)** 0.6 L. **(c)** 1.4 L: J4.3's zone value. L6 says to use J4.3's zone order, and rev 1 already used J4.3 values for every other zone missing from L2's list (feet, V, lower breast, calves). | **(c)**. Palms 0 either way. | The freckle step only: run the tool with `--hand-factor 1.4` (T4) |
| **G5** | PALE_R is compliant with L5 Q6 but large. The pale moves from Lab hue 62-64° (v14) to 43°, a little pinker than the tan itself (45.6°). | Show the user `fix15/rules/retone_demo_back.png`, then pick: **PALE_R** (248,197,181), 43°; **half step** (248,200,181), 48°; **J0 PALE** (248,203,181), 53° (the comic's own pale, not pinker). | **None for the full repaint. Blocking.** | The full retone of all four views (§2.3 step 1, §7 steps 4-5). Geometry, K5, the head work and the base-tone maps can go ahead. |
| **G6** | The rear crescent lens (18 / 22 / 11 px, a 2:1 range) against L4's "keep the EVEN pale strip along the shorts' edges (7-USER)" (§3.2) | **(a)** the lens, as the comic shows it (J2.5, V-comic C7, C16). K: the comic wins. **(b)** an even 18 ± 2 px band. **(c)** a compromise 18 / 20 / 14. | **(a)** | Nothing. The crescent is script-built. |
| **G7** | The front logo moves off the bump cluster (§5.4). This follows the comic and af7, and also makes the print slightly smaller and higher than the spec text says. | Confirm, or keep the v14 print and accept bumps drawn over the letters (against the comic) | **Move it**, as in §5.4 | Nothing |

What can start now, in every view: copying the inputs (§1.1); the front M1 head merge, once the M1 head is approved (§1.1); the front leg-opening symmetry F-G1 and F-G2 (§4.2); the back tan-line geometry B-G1 and B-G2 (§4.3); the base-tone maps (§3); the M2 head checks (§4.6); and the logo move (§5.4).

---

## 1. Inputs and outputs

### 1.1 Frozen inputs (start here; never edit them)

These are copies of the clean v14 images: no body freckles, everything else final. Front and back were copied at 00:56. Herleft and herright were **re-frozen at 02:10** from the 01:02 / 01:06 clean files, which carry the v14 final fixes. Those fixes are the hand outline (m29), the feet (m30, m35), the chest contour (m27, m28) and the herright head (h2-h4: lock edge, visor, apex). The superseded 00:56 copies are kept in `fix15/inputs/_stale_0056/` for traceability only. Never start from them.

| View | v15 input (in `fix15/inputs/`) | Copied from (`fix14/`) | Relation to the freckled v14 final | md5 |
|---|---|---|---|---|
| Front, clothed | `front/clothed_v14clean.png` | `front/repose2/freck/clothed_clean.png` | Identical to `front/clothed_v14.png` (00:50) | 7dce0f33… |
| Front, bare | `front/bare_v14clean.png` | `front/repose2/freck/bare_clean.png` (= `repose2/stage8_B.png`) | `front/bare_v14.png` minus 24 dark specks at the shoulders (y 445-542) | a65f556d… |
| Back, clothed | `back/clothed_v14clean.png` | `back/stages2/C_t06g.png` | `back/clothed_v14.png` (= `C_t07`, 00:50) minus its v14b freckles | 1ae36c66… |
| Back, bare | `back/bare_v14clean.png` | `back/stages2/B_t06g.png` | `back/bare_v14.png` (= `B_t07`) minus its v14b freckles | 0fbd58a7… |
| Herleft, clothed | `herleft/clothed_v14clean.png` | `herleft/clothed_clean_v14.png` (01:02) | `herleft/clothed_v14.png` (01:07) minus its freckles: 2266 px differ, all darker [M `r2/regions.py`] | 5c0beeb5… |
| Herleft, bare | `herleft/bare_v14clean.png` | `herleft/bare_clean_v14.png` (01:02) | `herleft/bare_v14.png` (01:07) minus its freckles: 4313 px, all darker | a6503b87… |
| Herright, clothed | `herright/clothed_v14clean.png` | `herright/clothed_clean_v14.png` (01:06) | `herright/clothed_v14.png` (01:07) minus its freckles: 2691 px, all darker. Mirror of herleft except 3 regions (§4.5) | 0993d2ed… |
| Herright, bare | `herright/bare_v14clean.png` | `herright/bare_clean_v14.png` (01:06) | `herright/bare_v14.png` (01:07) minus its freckles: 4436 px, all darker | 1378ba72… |

**The front head (DECISIONS M1).** The v14 front head is replaced by the square-on M1 head being built in `fix15/front_face/` (its review rounds were still running at 02:02).
1. When the lead approves an M1 head, run `python3 fix15/rules/merge_m1_head.py <approved_clothed> <approved_bare>`. This writes `front/clothed_v14clean_m1.png` and `front/bare_v14clean_m1.png`.
   - It copies only the pixels M1 changed against its own base (`fix14/front/{clothed,bare}_v14.png`), so the 24 shoulder specks cannot come back.
   - It refuses if M1 touched anything outside x 540-1060, y 0-500.
   - Tested on the 01:39 preview: 128677 / 127972 px copied, all inside x 565-1035, y 1-479 (`fix15/rules/r2/m1_preview/`).
2. From then on, the `_m1` pair is the front input. Record its md5 here.
3. Until it lands, work on the front below y 480 only. Never paint the v14 head.

**If v14 changes again.** At 02:10 nothing under `fix14/` had changed since 01:21 (DECISIONS.md) and 01:07 (the images).
1. If a fix14 worker publishes a newer v14, copy its clean (pre-freckle) pair over these inputs. Update the md5s.
2. Re-run the [M] scripts (§9). Every target in §4 is a body height that does not depend on the version.
3. Update only the "now" columns.

### 1.2 Outputs

| File | Content |
|---|---|
| `fix15/<view>/clothed_clean_v15.png`, `bare_clean_v15.png` | Everything in this file except the freckles |
| `fix15/<view>/clothed_v15.png`, `bare_v15.png` | The finals, with the freckles added last |
| `fix15/<view>/notes.md` | Every task in §7 marked done / not done with evidence, the regression maps (§8.A), and the M2 head report (§4.6) |
| `fix15/herleft/{clothed,bare}_geo_v15.png` | Herleft checkpoint after §4.4 geometry (G1), before the retone and K5. Herright reads this (§4.5). |

---

## 2. Skin colour tokens and how to paint them

### 2.1 Tokens

The tokens are computed in `fix15/rules/tokens15.py`.

| Token | Lit | Shade | Lab lit / shade | Where | Source |
|---|---|---|---|---|---|
| **TAN** | #E3A088 (227,160,136) | #B3715A (179,113,90) | 71.7 22.0 22.5 / 54.2 23.5 23.6 | All exposed skin | [J0]. Each view keeps its own current tan pixels unchanged. |
| **MED** | #EFB5A1 (239,181,161) | #C68974 (198,137,116) | 78.6 18.4 18.3 / 62.7 20.7 20.5 | Skin under the tee | [D-L3, D-L5 Q1, J3-A R] |
| **PALE_R** | #F8C5B5 (248,197,181) | #D49C8A (212,156,138) | 83.6 15.9 14.9 / 69.2 18.5 17.6 | All never-tanned skin | [D-L4, D-L5 Q6, J0]. **G5:** the user sees the demo first. |
| **PALM/SOLE** | #EEC0AE on TAN lit | #BC8873 on TAN shade | 81.3 14.0 15.3 / 61.2 17.4 18.9 | Soles, heel caps, palms | [J0 PALM/SOLE, J2.10, J2.11; D-L4] |

**How the tokens are built.**
- **MED:** MED = PALE_R × (TAN / PALE_R)^0.4 per channel.
  - e = 0.4 means the thin white tee passes about 1/5 of the sun [J0 MED, tan-physiology §4.3, D-L3].
  - Hue (Lab): PALE_R 43°, MED 45°, TAN 46°.
- **PALE_R:** J0's PALE (248,203,181), hue 53°, with G lowered by 6, so untanned skin is a touch pinker than the comic's.
  - The v14 pale sits at 62-64° Lab hue (yellowish). v15 moves it to PALE_R [D-L4, D-L5 Q6].
  - **G5:** this is a big step, slightly pinker than the tan. Show the user `retone_demo_back.png` before the full repaint. If they pick the half step (248,200,181, hue 48°), MED is rebuilt from it with the same formula, and the §8.B hue bands move by +5°.
- **PALM/SOLE:** PALM/SOLE = local tan × (1.05, 1.20, 1.28).
  - This is J0's comic sole ratio (1.05, 1.24, 1.28) with the same G × 0.97 shift that turns PALE into PALE_R, because D-L4 makes all untanned skin a touch pinker [J0, D-L4].
  - It replaces J0's #EEC6AE.

### 2.2 Which skin gets which token

One base-tone map is made per view. It is used for both the bare and the clothed image. The clothed image shows only what the garments leave visible [J2 intro, J4.1 "Images"].

**TAN:**
- Face and neck, and the V inside the collar.
- Forearms, and upper arms below the sleeve line.
- Hands: fully tan, backs and fingers, with no glove tan [D-I, J2.11].
- The lower breast below the crop line, as a soft ramp, not a flat TAN strip (§3.2 crop row).
  - With G3 (b), R 80: the ramp is 38 % tan at the hem edge (e 0.63) and reaches 90 % only 49 px below the hem, below the inframammary fold.
  - With G3 (a), R 40: 27 % at the hem edge, 90 % at 29 px.
  - Either way, the 10-30 px of lower breast never becomes full TAN.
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

**Never retoned and never freckled.** These keep their own colour exactly [D-K4, J3-A, D-E, D-K2, D-K5, J2.12]:
- **Hair: head hair, the ahoge, the face lock, the strands over the shoulders and back, and the pubic tuft.** K4 says the hair is exactly as in the originals, with no colour change. Blonde hair (239,217,180) is Lab hue 84°. Pale skin in v14 is 58-68°, but blonde hair in shade (185,151,118) is the same colour as pale skin in shade. probe.classes calls 95 % of the back-view hair block (x 700-960, y 200-800) "pale" [R-rules, M].
- Ink lines, the blue-grey rim-light band, the visor, garments, gloves, flip-flops and the logo.
- Areolae and nipples; the K5 balls and the navel piercing.
- The band-aid.
- Eyes, brows, lips and the face. The front head is the M1 head; the side heads follow §4.6.

**How the skin mask is built: `fix15/rules/skinmask15.py`** (new in rev 2):
- Use `skin = skin_mask15(img, view, extra=<K5 ball mask>, e_target=e)`, then `retone15(img, skin, view, e)`.
- skin = the skin-colour test (0.52 ≤ G/R ≤ 0.875, lum ≥ 70), minus hair, minus own-colour polygons (areola, navel, band-aid, from the freckle maps), minus the K5 balls. Inside the head polygon, pixels with a TAN target are also dropped.
- The hair mask uses three things:
  - an ink-region vote: a region bounded by ink that is mostly hair-coloured is hair, its shade tones included;
  - strict colour seeds for wisps: hair-coloured and B/G ≤ 0.855, which leaves out skin highlights;
  - the tuft box.
- Tested on the v14 inputs (`fix15/rules/r2/test_skinmask.py`):
  - back hair block: 0.4 % skin (probe.classes: 95 %);
  - herleft hair behind the back: 0.1 %;
  - pale bands, tan thighs, MED shoulders, lower back, front midriff and chest: 99-100 % skin.
- **Always inspect the mask at 3x** before the retone: `python3 skinmask15.py <image> <view> <prefix>` writes `<prefix>_skin.png` and `<prefix>_hair.png`. Any hair island marked as skin goes into `extra`.

### 2.3 The painting method (all views, both images)

1. **Use `tokens15.retone15(img, skin, view, e_target, palm)`**, with `skin = skin_mask15(img, view, extra, e_target)` (§2.2).
   - It fits each skin pixel as P(t)^(1−e)·T(t)^e plus a residual, using the view's current anchors. This is the fit of `freckles15.tan_level`.
   - It keeps t (the shading) and the residual (form, texture).
   - It rebuilds the pixel with:
     - the new base value e_target: TAN 1, MED 0.4, PALE_R 0;
     - the new pale P(t)·k_R, where k_R = PALE_R lit ÷ the view's current pale lit (or the G5 choice).
   - Herright uses the anchors `view='herleft'`. They are identical (`tokens15.CUR`), so mirrored pixels retone identically.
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
6. **K4 check after every retone:** `python3 skinmask15.py --k4 <input> <output> <view>` must report 0 hair pixels changed by more than 1 level (§8.B).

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

d = distance in px from the clothed garment's edge into the skin, measured perpendicular to the edge. d > 0 is the uncovered (tan) side, d < 0 the covered side. **w = the d at which the line's 50 % point sits.**

**Crisp** (all shorts lines and the strap marks) [J1.3 mode C, D-C, D-L5 Q5]:
- One tone step.
- 2 px wide from 10 % to 90 %; 1.5-3 px is allowed.
- Anti-aliased.
- α = `crisp(d, w)`.

**Soft** (tee lines only: sleeves, neckline, crop hem) [J1.3 R, D-L3, D-L5 Q5]:
- An S-ramp: α = 1/(1 + exp(−(d − w)/(R/4.4))).
- 10 % at d = w − R/2, 50 % at d = w, 90 % at d = w + R/2.
- It is smooth along its whole length.

**The band stays.** w > 0 at every shorts edge, the sleeves and the crop hem, so a strip of the lighter tone shows below the clothed edge [D-L5 Q4, D-L4]. **The neckline is the only exception: w < 0**, because the comic shows tan right up to the collar [J2.7, V-comic C19; D-K, the comic wins]:
- front V: w = −13;
- over the shoulders and at the back of the neck: w = −7.

There the 50 % line lies on the covered side, and the collar edge itself is at least 90 % TAN.

### 3.2 Garment table (all views)

| Garment edge | w | Edge | Tones | Placement | What the clothed image shows | Source |
|---|---|---|---|---|---|---|
| **Waistband, front** (fly included) | 18 px above the clothed waistband's top ink line, hip outline to hip outline | Crisp | PALE_R below / TAN above | Copies the waistband's own dip to the centre front. Same width at the hip outline, never a wedge. No line or notch at the fly. The tuft is drawn over the band and past it into the tan. | An even 18 px PALE_R strip above the waistband | [J2.1, D-C, D-E, D-L4] |
| **Waistband, sides and lower back** | 18 px above the clothed top, **all the way to each outline** | Crisp | PALE_R / TAN | Continues the front band around the hips. No centre-back dip (J2.2 R is not used). | An even 18 px strip | [J2.2, D-L5 Q4] |
| **Leg openings, front** | 18 px below the clothed opening | Crisp | PALE_R above / TAN below | Level under the cuff, then rising along the inner opening to the crotch. One smooth line. The cuff flaps lie over it. No jog at a cuff tip. Not moved up under the hem (J2.3 R is not used). | An 18 px strip below the hem, partly under the cuff flaps | [J2.3, D-C, D-L5 Q4] |
| **Leg openings, profiles** | 18 px | Crisp | PALE_R / TAN | One line: from the front of the thigh, rising to the outer hip under the cuff, then down and back along the rear hem into the crescent. No step, no vertical jog. Follows the G1 garment (§4.4). | An 18 px strip | [J2.4, D-C] |
| **Rear crescent** (back; the back of the profiles) | A lens: **18** px at the outer hip, **22** px at 50 % of the way to the crotch end, **11** px at the crotch end. Smooth in between. | Crisp | PALE_R / TAN | Mirror-symmetric about the cleft (back: u = 1660 − x). Not widest at the crotch. Profiles show its outer part: 18 px at the outer hip, 20 px at the rear contour. **Why a lens, against L4's "even":** 7-USER's rule is one band of the same width along the waistband and the leg openings. The rear crescent in the comic (V-comic C7, C16; the side-back panel 3401617f) is a lens, and K says the comic wins over the text. The lens is the comic's shape at 18 ± 4 px, never the comic's stretched bent-over 27-46 px. **G6:** the lead confirms, or picks an even 18 px. | The lens under each rear hem | [J2.5, D-K, D-H3, D-L5 Q4; G6] |
| **Inner thigh and crotch** | 11 px → 18 px, smoothly, along the inner thigh | Crisp | PALE_R / TAN | The skin closure under the shorts' crotch is PALE_R, continuous with both crescent ends. | Back view only, at the crotch | [J2.5, D-E] |
| **Sleeves** | w = **12** px below the red trim's lower edge (allowed 11-14) | Soft, R = **25** px | MED above / TAN below | A ring square to the upper arm, following the hem. In profile slightly higher at the back than the front. A gentle downward arc in front and back. No ride-up offset (J2.6 R's 13-40 px is not used). At the trim edge α = 0.11, so a soft MED band shows. | A soft MED band about 12 px wide under the trim | [J2.6, D-L3, D-L5 Q1, Q4, Q5] |
| **Neckline, front V** | **w = −13**: the 50 % line sits 13 px outside the collar trim's inner edge, on the covered side. The V point is rounded (radius about 20 px). | Soft, R = **25** px | TAN inside / MED outside | The collar edge itself is ≥ 90 % TAN (α(0) = 0.91). Front: the V point is now at (800, 530) [M], so the 50 % line passes about (800, 543). | Tan right up to the collar. No pale band. | [J2.7, J2.7 R, V-comic C19, D-K, D-L5 Q5] |
| **Neckline, over the shoulders and the back of the neck** | **w = −7**: the 50 % line 7 px under the collar edge, on the covered side | Soft, R = **14** px | TAN / MED | Collar edge α(0) = 0.90. Profiles: along the collar's side edge at the base of the neck. Back: under the hair, so nothing is drawn. | Tan to the collar | [J2.7 R] |
| **Crop hem** (lower breast) | w = **9** px below the red hem band's lower edge on each breast. It thins smoothly to **4** px between the breasts (front x 770-830). No break. | Soft, **R per G3: 80 (default) or 40** | MED above / TAN below | Profiles: from the front of the breast, back and slightly down along the hem. Back view: under the hair, nothing. **What it looks like:** with R 80, e is 0.63 at the hem edge, 0.70 at 9 px and 0.86 at 30 px. With R 40: 0.56 / 0.70 / 0.95. The clothed image shows only a faint lighter zone under the hem, and the 10 % point lies under the hem, so the ramp width can only be measured on the bare image (§8.C). | A faint, soft lighter strip | [J2.8, J2.8 R, J1.3 R (40-130), J4.3, D-L3, D-L5 Q1, Q4, Q5; G3] |
| **Flip-flop straps** | w = 0. The mark is exactly the strap's footprint, measured from the clothed strap of the same view. | Crisp, 2-3 px | PALE_R / TAN | Front: a pale V on each forefoot. The apex is in the first toe web, with a small pale spot at the toe post. Profiles: the near strap arm's diagonal stripe. Back: nothing. Toes are TAN to the tips. | Nothing. The strap covers it, with no halo. | [J2.9, D-E] |
| **Soles and heels** | Profiles: a band 10 px tall (allowed 8-12) along the bottom contour of the near foot. It thins to a 3 px rim under the toes and wraps up the heel as a cap 35 % of the heel height. The far foot gets the same band, widening under the arch. Back: a heel cap 14 px tall at the centre, tapering to 0 at the sides. Front: none. | 2-3 px, no ink | PALM/SOLE | — | Whatever the footbed leaves visible | [J2.10, D-E] |
| **Palms** (back view only) | Palm centre and fingertip pads at full PALM/SOLE | Soft, 8 px (allowed 6-10) along the little-finger edge | PALM/SOLE / TAN | Never a glove-shaped edge | Where the glove leaves skin visible | [J2.11, D-I, D-H2] |
| **Hands** | — | — | TAN | Wrist to fingertips; no glove tan | Unchanged (red fingerless gloves) | [D-I, J2.11] |
| **Band-aid** (her left knee: the viewer's right in front; the near knee in herleft) | — | — | Own colour, masked | No tan mark. No freckles. | Unchanged | [D-K3, J2.12] |

### 3.3 What the clothed images change

In the clothed images these change:
- the PALE_R bands and the crescent lens;
- the MED sleeve band and the faint MED strip under the crop hem;
- palms (back);
- the profile garment geometry (§4.4, per G1);
- the front leg openings (§4.2);
- the K5 bumps (§5, per G2);
- the logo position, front and if needed herleft (§5.4, G7);
- the front head (the M1 head, §1.1) and, if the M2 check fails, the side heads (§4.6);
- the freckle layer (§6).

Garments, gloves and visor otherwise stay as in v14 [D-I, D-F, J4.1]. The hair keeps its exact colour everywhere (K4).

---

## 4. Geometry (do this first; the tan lines follow the garments)

### 4.1 The J1.5 landmark check (G1)

**The height reference is the spec canvas** [spec §1: "All four views share the same crown, chin, crotch, knee and ground heights"; canvas crown 110, chin 430, navel 887, crotch 1223, knee 1684, bare sole 2382]. RULES_J J1.5 picked "front and back" as masters, but added "The lead decides". The measurements below show that the front is the outlier. Its torso, crotch and knee sit 45-80 px above the spec, the back and the profiles. So front and back cannot both be masters: at the side seam they disagree with each other by 35-45 px (waistband) and 55-80 px (leg opening).

- Tolerance: ±8 px in h. Differences under about 15 px are measurement noise only when the landmark is hard to find [J1.5].
- All values are [M] on the frozen inputs (front and back 00:56, profiles 01:02).
- Herleft v14 worker, notes2 O7: "her-left matches the spec canvas; the front is the outlier." Knees aligned by height: `fix15/review/rules/knees_h_aligned.png`. Heads: `heads_h_aligned.png`.

| Landmark | Spec y (h) | Front y (h) | Back y (h) | Profile now y (h) | **G1 option A target** (change) | Option B (rev 1, not used unless chosen) |
|---|---|---|---|---|---|---|
| Sleeve line, outer arm | — | agrees | agrees | agrees | none | none |
| Eye line / chin (M1, M2) | 283 (2099) / 430 (1952) | M1: 274 (2127) / 411 (1990) | — | ≈285 (2095) / ≈422 (1958) | none: the profile matches the spec. The front is 28-38 px high (G1-C). | — |
| Navel, cavity centre | 887 (1495) | ≈850 (≈1551); cavity ≈834-868, ball 823, gem 855 | — | notch 890 (1490); ball 880, gem 898 | **keep 890**. Re-space the piercing only (§5.5). | 831 (up 59-71) |
| Waistband top, centre front | 1060 (1322) | 1036 (1365) | — | ≈1075 (1305) at the front contour | **keep** (17 px below the spec, 60 px below the front) | 1015 |
| Waistband top, side (front/back: where the band meets the hip outline; profile: mid-depth, x 800) | 1032 (1350) | 1004-1013 (1388-1397) | 1044-1055 (1351-1362) | 989 (1391) | **keep**. Front and back disagree by 35-45 px (§10.2). The profile agrees with the front; the back agrees with the spec. A planar waistband through the profile's CF (h 1305) and the back's CB (h 1458) puts the side at h 1381, 7 px from the profile now. | 983 (front only) |
| Waistband top, centre back | — | — | 947-950 (1456-1459) | ≈994 (1386) at the rear contour, x ≈938 | **922 (1458), up 72** | 922 |
| Leg opening, lowest point at the front of the thigh (clothed) | (cuff at the outer thigh 1163 (1219)) | 1149-1173 (1228-1252); mean of the sides 1163 | — | ≈1198 (1182) at the front contour | **keep** | 1142 |
| Leg opening, outer-hip apex (under the cuff flap) | — | side seam 1142-1157 (1244-1259) | side seam 1071-1081 (1325-1335) | ≈1092 (1288), behind the forearm, x ≈820-900 | **keep ≈1092 (±4)**. It sits between front and back, which disagree by 55-80 px (§10.2). | not given |
| Rear hem where it meets the rear contour (back: cheek centre, x 715) | — | — | 1131 (1275) | ≈1150 (1230), contour x ≈1003 | **1109 (1271), up 41**; the curve between is in §4.4 | 1109 |
| Gluteal fold (back: fold ink at the cheek centre; profile: where the rear under-curve meets the thigh) | crotch 1223 (1159) | crotch ≈1175 (≈1226) | 1244 (1162) | ≈1298 (1082) | **1218 (1162), up 80** | 1218 |
| Knee | 1684 (698) | band-aid centre ≈1623 (≈778) | knee crease ≈1686-1701 (705-720) | band-aid centre ≈1668 (712) | none | none |
| Profile bust and crop hem | — | — | — | 16-20 px low against the front | **not fixed in v15** (§10.1) | not fixed |

**Option A, profile bare lines, 18 px above the clothed top:**
- front contour 1057;
- mid-depth 971;
- rear contour **904** (922 − 18; rev 1 said 906 from a target of 924, an arithmetic slip: 2380 − 1458 = 922).

**Midriff check** (crop-hem lower edge → navel). Spec: 0.81 HH = 259 px. Front: 611 → ≈850, 239 px. Herleft now: 612 → 890, 278 px. Option A keeps 278. Option B would make it 207 (0.65 HH), 25 % short.

### 4.2 Front (one garment fix; not a height master)

**F-G1. The clothed leg openings become mirror-symmetric about x = 800.** The CF axis is the V point (800, 530) and the navel at x 800 [M].
- Now they differ by up to 17 px between the sides [M, `garment.py` re-run at 02:30].
- At each offset, the target is the mean of the two sides now.
- The bare leg line then sits exactly 18 px below (J2.3). The band is now 8-31 px wide [M].
- If the lead picks G1-C, this table is redone after the re-proportion.

Targets (y of the clothed opening's lowest edge, cuff included; line = +18). Rows ±80, ±100, ±120, ±180 and ±200 are corrected from rev 1:

| Offset from x 800 | Her right x / her left x | Now (her right / her left) | Target clothed | Target bare line |
|---|---|---|---|---|
| ±60 | 740 / 860 | 1173 / 1158 | 1166 | 1184 |
| ±80 | 720 / 880 | 1163 / 1149 | 1156 | 1174 |
| ±100 | 700 / 900 | 1155 / 1158 | 1157 | 1175 |
| ±120 | 680 / 920 | 1158 / 1169 | 1164 | 1182 |
| ±140 | 660 / 940 | 1172 / 1162 | 1167 | 1185 |
| ±160 | 640 / 960 | 1171 / 1155 | 1163 | 1181 |
| ±180 | 620 / 980 | 1164 / 1147 | 1156 | 1174 |
| ±200 | 600 / 1000 | 1157 / 1142 | 1150 | 1168 |

How to apply the targets:
- The "now" values include the cuff-flap points, so they are noisy. Smooth the target curve. Do not copy noise from the table.
- Redraw the opening's ink, the cuff flaps and the denim shading to it.
- Keep the thigh outlines.
- Re-ink to the D standard: tapered, crisp, no doubled lines.

**F-G2. Waistband band.** It is now 18-23 px at x 620-980 (28 px at x 800, where the tuft interferes with the measurement) [M]. Make it 18 everywhere [J2.1].

### 4.3 Back (tan-line fixes only; its heights match the spec)

**B-G1. Waist line.**
- Now, within about 40 px of each hip outline (x ≈ 600-660 and 1000-1060), the bare line dips under the waistband, so no band shows [M].
- Fix: the band is 18 px above the clothed top all the way to the outline [J2.2].

**B-G2. Crescent.**
- Now an uneven band [M, `garment.py` 02:30]: 19-31 px at the outer hip, 52-60 px in the middle, 25-31 px at the crotch end.
- Make it the J2.5 lens (18 / 22 / 11, or the G6 choice), mirror-symmetric about x 830 [J2.5, D-H3].
- The rear hem and the fold do not move.

### 4.4 Herleft (the master profile; fix once, then mirror). **Blocked by G1.** Option A below.

Do these in this order: the clothed image first, then the bare to match [J1.5]. Save the result as `herleft/{clothed,bare}_geo_v15.png` (§1.2).

1. **L-G1 (A). Waistband, rear part only.**
   - Redraw the clothed waistband so its top ink line meets the rear contour at **922** (now ≈994, x ≈938). The front contour stays 1075 and mid-depth (x 800) stays 989.
   - One smooth, monotone curve rising toward the back: y ≈ 989 at x 800, ≈968 at x 860, ≈945 at x 900, 922 at the rear contour. Most of it lies behind the forearm (x ≈820-940).
   - The visible change is at the rear contour, x ≈928-945: the lower back y 922-994 becomes denim.
   - Keep the waistband's height (thickness), belt loops and style.
2. **L-G2 (A). Leg opening, rear segment only.**
   - The front of the thigh (≈1198) and the cuff at the front stay.
   - The outer-hip apex stays at ≈1092 (±4), behind the forearm.
   - The rear hem meets the rear contour at **1109** (now ≈1150, contour x ≈1003). The visible segment right of the forearm follows this target curve (now in brackets):

     | x | Target y | Now |
     |---|---|---|
     | 945 | 1100 | 1107 |
     | 960 | 1102 | 1113 |
     | 975 | 1104 | 1121 |
     | 990 | 1106 | 1133 |
     | rear contour (≈1003) | 1109 | ≈1150 |

   - The curve is monotone and smooth, and joins the hidden part at the forearm edge without a kink.
   - The pale-blue cuff band along this segment moves with the hem: same width, tapering toward the rear contour as now.
   - The denim between the new edges is repainted with v14's shading.
3. **L-G3. Gluteal fold.**
   - Reshape the lower buttock so the rear under-curve meets the thigh at y **1218** (now ≈1298).
   - Raise the buttock's most posterior point by about half that (≈ 40 px).
   - Keep its depth (x) and roundness.
   - Continue the thigh's rear contour smoothly below.
   - The near hand and forearm stay where they are. Re-composite them over the reshaped hip.
4. **L-G4 (A). Navel.** The notch stays (centre 890). Only the piercing is re-spaced (§5.5).
5. **L-G5. Bare lines.** The bare tan lines then follow the new clothed edges (§3.2):
   - waist line 1057 / 971 / **904**;
   - leg line 18 px under the new opening;
   - crescent 18 px at the outer hip, 20 px at the rear contour. Now about 35-40 px.
6. **L-G6. Check.** Re-run the landmark table (§9). Every option A row must be within ±8 px.

If the lead picks **B**, use rev 1's §4.4 targets (`rules/r2/RULES_V15_rev1.md`), with the centre-back fixed to 922 and its bare line to 904.

### 4.5 Herright (built from herleft v15)

Herright v14 is herleft v14 mirrored (u = 1663 − x), except in three regions. Re-measured on the 01:02 / 01:06 inputs [M `r2/regions.py`]:

| Region | Changed px (x, y) | Restore box | Images | What it holds |
|---|---|---|---|---|
| Head | x 848-986, y 108-440 (bare) / 209-440 (clothed) | x 840-994, y 100-448 | Both | Face, the thick face lock on her right cheek (with v14's h2-h4 fixes), the ahoge arching away |
| Chest | x 909-990, y 535-590 | **x 895-1015, y 520-600** (extended past the shirt contour at x ≈1005, so no part of herleft's logo or knob can survive) | Clothed | No logo: the logo is on her left chest, the far side here |
| Knee | x 826-908, y 1602-1738 | x 820-915, y 1596-1744 | Both | No band-aid: her right knee |

Building herright v15 (each step once, in this order):
1. **Mirror** herleft's clean v15 pair (after its K5 step is fine: the restore below removes herleft's clothed chest K5 and logo).
2. **Restore the three regions**, blended with no seam [D-G]:
   - **Head:** if the M2 check (§4.6) left the herleft head unchanged, copy the head box from the herright frozen input. It carries h2-h4, and its skin is TAN, which the retone leaves unchanged. If M2 changed the herleft head, rebuild herright's head the v14 way on the new herleft head instead: mirror, paste the lock (`fix14/herleft/v15/h1_build.py`), then redo h2-h4. Run the M2 check on the result. Never copy the v14 head back over an M2 fix.
   - **Chest** (clothed): from the herright frozen input. The box holds only shirt, trim and background (no skin), so no retone is undone.
   - **Knee:** from the herright frozen input. It is TAN skin with no line, so it is identical to the retoned result.
3. **K5, drawn once**, after the restore, in the clothed chest: the near-breast knob and the near-ball bump, the mirror of herleft's (§5.3). The bare near ball comes with the mirror and is not redrawn.
4. Check: outside the three boxes, herright clean v15 equals the mirrored herleft clean v15 within ±1 per channel.
5. Herright gets its own freckle draw (§6).

### 4.6 Heads: the DECISIONS M checks (new in rev 2)

**Front (M1).**
- The front head is the lead-approved M1 head (§1.1), the same in the clothed and bare images except the visor.
- A reviewer **fails** any front head that still has a 3/4 turn: an eye width or cheek width unequal by more than 6 % [D-M1b].
- Also check: nose on the centre line (x 800 ± 3); both eyes the same size (iris areas within 6 %) and height (eye line level within 1°); mouth centred (± 4 px); jaw symmetric with a clean line on both sides; no wedge, broken jaw line or doubled strokes [D-M1].
- Measured on the 01:39 M1 preview (front_face notes): eye line −0.03°, iris areas 475 / 482, mouth x 803.4.

**Profiles (M2).** The lead's note: "the current her-left and her-right heads turn toward the viewer". Check each side head against the strict 90-degree profile [spec checklists "strict 90-degree profile; only one eye visible"]. Report the numbers in `notes.md`, and fix in v15 if any check fails [D-M2]:
- **P1.** Exactly one eye. No pixel of the far eye, far brow, far lashes or far cheek shows beyond the face's front contour.
- **P2.** The eye seen side-on:
  - the eye opening is as tall as the front's (front 21-22 px ± 2; herleft now 27, a fail);
  - its length is 0.5-0.65 × the front's opening width (front 47-51 → 24-33 px; herleft now 31);
  - the iris is a narrow ellipse, width/height ≤ 0.55 (herleft now 13/26 = 0.50), as tall as the front iris ± 2 (front 22; herleft now 26, a fail), at the eye's front corner (gaze straight ahead).
  - [M `r2/iris.py`, eye openings measured as sclera + iris.]
- **P3.** The brow ridge, nose, lips and chin form the silhouette. The mouth is a short line from the lip contour. The jaw line runs from the chin back to the jaw angle under the ear, which sits at about mid-depth of the head under the hair. No 3/4 cheek plane widens the face between the eye and the jaw.
- **P4.** Head upright. Eye line and chin at the spec heights within ±8 px: eye line y ≈281, chin ≈428 at herleft's sole 2380. Now ≈285 / ≈422.
- **P5.** On-model: no nostril, closed mouth, freckle band on the near cheek, the short visor brim reaching about the brow [spec checklists]. Herright: the face lock across the near cheek.
- A head fix is redrawn coherently [D-G], once on herleft. Herright follows §4.5 step 2. Before failing a head on P2's numbers, the reviewer compares them with any side-on panel in the originals.

**Back (M2).** The back head shows no face, ear or eye. The hair mass and outline are mirror-symmetric about x 830 within ±6 px, except the ahoge. The crown is at the same height as the other views, ±8 px. Report; fix only if it breaks these.

---

## 5. Piercings (K5 nipple barbells; K2 navel)

### 5.1 Measured anatomy [M] (`fix15/rules/measure_nipples.py` on the frozen bare inputs)

| View | Nipple centre | Nipple size (w×h) | Areola size | Areola tone |
|---|---|---|---|---|
| Front | Her right (708.9, 579.0), her left (891.1, 579.0) | 7×8 px | 18×19 px | L 71, a* 21 |
| Herleft | Near breast apex, knob x 663-672, y 570-582 (centre ≈ (667, 576)) | — | — | — |
| Herright | Near breast apex (996, 576) | (mirror) | — | — |

Herleft clothed shirt contour at the apex [M]: x 664 at y 570, 661 at y 575, 659 at y 580. It is unchanged by the 01:02 re-freeze.

### 5.2 The barbell (all bare views) [D-K5]. **Spacing blocked by G2.**

- **Type and metal:**
  - a horizontal, straight barbell through each nipple;
  - polished silver #A3A1A8, matching the navel piercing's silver ball.
- **Balls:**
  - 4 px diameter, which is about 0.57 × the 7 px nipple, inside K5's "half to two thirds";
  - a soft dark lower edge (ink #140B0E at about 60 %, 1 px);
  - a silver core;
  - one 1 px specular highlight (#F4F4F6) at the upper left.
- **Bar:** hidden inside the nipple, so no bar pixel shows.
- **Spacing (G2).** K5 fixes the ball SIZE ratio, not the spacing.
  - Rev 1's ±6 px leaves 0.5 px (≈0.4 mm) between the ball and the 7 px nipple.
  - A real nipple bar of 12-16 mm puts the ball centres at about ±9-12 px.
  - The clothed tenting in af7 (bumps at x 866 / 888 / 911, i.e. ±23 [R-rules af7_L.png]) is a comic-scale drawing of the same hardware.
  - **G2-A (recommended):** balls at ±11, clothed bumps over them (§5.4).
  - **G2-B:** balls at ±11, clothed bumps at ±23. The 12 px overlay offset is written in the rig notes.
- **Placement:** both barbells are level and mirror-symmetric. The areola and nipple rules of DECISIONS E still apply: no donut, matching size and tone [D-E].

### 5.3 How each view shows it

| View | Bare | Clothed |
|---|---|---|
| Front | Both nipples. Ball centres at nipple x ± s, y 579, with s from G2: s = 11 gives (698, 579), (720, 579), (880, 579), (902, 579). | Three bumps per breast, level at y 579. **G2-A:** x 696 / **709** / 722 and 878 / **891** / 904 (ball bumps at ±13). **G2-B:** x 686 / **709** / 732 and 868 / **891** / 914 (±23). |
| Herleft | Near breast only: the near ball centred on the near face of the nipple at (667, 577). In profile the bar points at the viewer, so G2 does not move it. The far breast: nothing. | A nipple knob on the shirt contour, 21 px tall centred at y 576. Its apex is 3 px outside the current contour (x ≈658), with ink following it and no corner. Plus the near-ball bump, centred over the bare ball at ≈(668, 577), 9-11 px tall, the same width as the front's ball bump. The far ball is hidden. |
| Herright | Mirror: near ball at (996, 577) | Mirror: knob apex x ≈1005, near-ball bump at ≈(995, 577). Drawn once, after the chest restore (§4.5). |
| Back | Not visible | Not visible |

### 5.4 Drawing the clothed bumps, and the logo

This follows the comic's way; the source is [D-K5, comic p3 f0e82b9e, p2 33a7fbe2, the user's front af7a4a11].

- **Sizes:**
  - **G2-A:** nipple bump 20 px wide × 18 px tall, ball bumps 12 × 9 px, touching.
  - **G2-B:** nipple bump 24 × 21, ball bumps 14 × 11, with gaps as in af7.
  - Either way the nipple bump is ≈1.7 × a ball bump's width, clearly taller and rounder, in the middle. Never only the balls. Never three equal bumps.
- **Each bump has:**
  - a thin dark ink arc around its lower side, U-shaped: #140B0E, 1.5 px at the bottom, fading to 0 at both ends;
  - a soft grey-blue shadow (#A9BACB) just beneath, 2-4 px, blurred;
  - a light top (#F7F7F7 to #FFFFFF).
- **Style:** subtle and small, with soft folds in the fabric. Left and right are symmetric.

**The logo moves off the cluster (G7).**
- In every original with the chest visible, the print sits **above** the tenting and never under it:
  - p2 33a7fbe2 (`nip/p2_chest.jpg`);
  - p3 f0e82b9e (`nip/p3_chest.jpg`);
  - the user's own af7a4a11 (print at y ≈530-575, bumps below at y ≈565-590; `fix15/rules/r2/af7_chest_g.png`).
- In the v14 front, the print covers x 845-913, y 540-587, and 'DELIVERY' (y 569-587) lies right on her left cluster [M `r2/logo.py`].

Rules:
- **Front:**
  - Move the whole print, unchanged in shape, layout and colour (JIM'S over DELIVERY, left edges aligned, #B73028), up and toward her left side. Scale it down uniformly to 0.90; af7's print is about 10 % smaller than v14's.
  - Worked placement [M `r2/logo_fit.py`]: top-left ≈(866, 521), bbox ≈ x 866-928, y 521-564.
  - Constraints:
    - ≥ 4 px below the collar trim's lower edge (y 519 at x 860, 515 at x 870, 511 at x 880);
    - the lowest red pixel ≥ 4 px above the top of her left nipple bump (≈ y 568-570, so print bottom ≤ 564);
    - right edge ≤ 930, because hair strands lie over the shirt from x ≈935;
    - letters not cut.
  - Repaint the vacated shirt with v14's shirt shading.
  - This puts the print's top-left above the V-point level, against spec §4's "level with it or slightly below". The comic and af7 win (K).
- **Herleft:** the print stays where it is: x 678-753, y 546-589, beside the apex. Exception: if any print pixel, anti-aliasing included, comes within 6 px of the knob, the near-ball bump or their shadows, move it back along the chest (toward +x) by the needed amount (≤ 10 px), and scale it by the front's 0.90.
  - In profile the print cannot be raised to the front's relative height without hitting the collar (collar trim at y ≈520-540 over x 700-760). This is part of the profile-bust open item (§10.1).
- **Herright:** no print (far side).

### 5.5 Navel (K2)

- The piercing's type, size and colours are as in the originals [D-K2; spec §4 piercing]:
  - a small silver ball (#A3A1A8) above the navel, separated from it by a small gap;
  - a teardrop navel, pointed at the top;
  - an oval red gem (#C4201D), about 1.5:1 tall, in a thin silver bezel about 1.5-1.6 × the ball's width, flush in the lower part of the navel.
  - Close-up 12798f63: ball 23 px; bezel 35 × 50; ball-to-bezel centre 60 px (2.6 ball widths); gap 24 px.
- **Front (reference; unchanged):**
  - ball centre (800, 823), 11 px;
  - teardrop cavity ≈834-868, so its centre is ≈850, not rev 1's 840;
  - bezel 15-16 px wide including its ink (1.4-1.5 ×), 21 px tall, gem centre (800, 855);
  - ball-to-gem centre 32 px [M `r2/fr_navel.png`].
- **Profiles:** the same hardware seen side-on. Heights do not depend on the view, so the vertical spacing must match the front's. Now the ball is 8-9 px, ball-to-gem is 18 px and the gem 6×8 [M `r2/hl_navel.png`; R-rules f_navel/hl_navel].
  - Under option A, keep the notch centre at 890 and redraw:
    - ball 11 px, centred at **(667, 861)**: 29 px above the cavity centre, as in front;
    - the notch (the navel opening in the contour) from y ≈874 to ≈906, 32 px, shallow;
    - gem and bezel centred at **y 893** (32 px below the ball, in the lower part of the notch), seen edge-on: 21 px tall and 5-8 px deep, mostly inside the notch.
  - Under option B, the same layout around the B navel.
  - Herright mirrors it.
- No freckles on it, and it is never retoned (own colour).

---

## 6. Freckles (LAST step, the v15 tool in `fix15/freckles/`)

### 6.1 Process [D-B, J4.1]

1. Do the freckles only after the `*_clean_v15.png` pair of the view passes §8 A-E and H.
2. Update `fix15/freckles/maps/<view>.json` (`make_views15.py`) to the v15 geometry:
   - profiles, option A: `fold_y_default` 1218 (now 1296);
   - the `patch_zone` and fold zone moved up with the fold;
   - the navel no-dot polygon over the re-spaced piercing (ball at y 861, notch 874-906);
   - all views: the K5 balls inside the areola no-dot polygons;
   - the band-aid zone;
   - the front `head` polygon over the M1 head, the side ones over any M2-fixed head.
3. Run the tool once per view, with one layer multiplied into both images:

   ```
   python3 freckles15.py apply --view <view> \
     --clothed <clothed_clean_v15> --bare <bare_clean_v15> \
     --out-clothed <clothed_v15> --out-bare <bare_v15> \
     --stats <view>_stats.json --layer <view>_layer.npz \
     --map <view>_map.npy --dots <view>_dots.json \
     --hand-factor 1.4        # G4 default (c); 0.6 under (b); omit under (a)
   ```

   Then run `crossview` on the four stats files, with `--maps herleft=<map> herright=<map>`.
4. The face is unchanged: its canon freckles stay. There are no new dots on the head. The hair never gets dots (K4) [D-F, D-B, J4.1].
5. Never erase dots on a v15 output. Use `unrender` with the saved layer [tool README].

### 6.2 Tool changes required before the freckle step (for the tool owner)

The rulebook cites the tool's own parameters by name and does not fix their values: the values are whatever `freckles15.py` `V15`, `FACTORS_TAN`, `SPOT_PARAMS` and `ACCEPT15`, and `make_views15.py`, hold at TOOL_VERSION 15. The tool owner kept changing them while rev 2 was written: at 02:31 `V15["butt_peak"]` was 96 (92 at 01:22; it is the patch plateau, tuned so the core lands on `V15["patch_target"]` 81), and `V15["W_crop"]` was 40. The tool's READY (01:22) predates the 02:29-02:31 changes and the T3 change below. It is valid for v15 only after the tool owner re-runs the acceptance demos and re-issues it. **r1 (05:31):** the tool owner re-ran the demos and the repaint tests with T1-T5 and re-issued READY (`freckles/READY`: every check passes with `--hand-factor 1.4` and `W_crop` 80).

State of each request, checked in the tool at 02:40:

| # | Change | Why | Status |
|---|---|---|---|
| T1 | The butt patch is multiplied by the denim ramp g(d_den, `W_denim`), like the scatter. | L6: the patch "thins toward the tan line"; J4.3 W 12. In the 01:22 tool the patch started at full density right at the crescent line. | **Done** (02:31: `density15` uses `Pp = Pp0 * gd`) |
| T2 | Under-denim moles off: `mole_p` 0 for `cheek_L`, `cheek_R` and `GROIN`. The 1-2 faint spots per cheek and the 0-1 groin spot stay. | L1: "almost none on the skin the shorts cover (at most one or two faint spots)". A dark 3-5 px mole is not faint. | **Done** (02:29, `make_views15.py`) |
| **T3** | `V15["W_crop"]` per G3: **80** under the default (b); 40 only if the lead picks (a). The tool has no CLI flag for it, so this is a one-line change (or a new `--w-crop` flag). | L5 Q5 maps the freckle W to J4.3 (80); rev 1's 40 overrode that without a sign-off | **Done** (r1: `V15["W_crop"]` 80; new flag `--w-crop 40` for (a); the value is recorded in each stats file and `crossview` `same_settings` checks that all four views used the same) |
| T4 | Hands per G4: run `apply` with **`--hand-factor 1.4`** (default c), or 0.6 under (b). `V15["hand_factor"]` stays 0 in the code, so a run without the flag gives option (a). Palms (PALM/SOLE pixels, back view) stay 0. | A freckle-free hand next to 27-map forearms is a glove-shaped edge (DECISIONS I) | **Available** (02:31). The flag must be on every `apply` call. |
| T5 | Herright noise: its own dot seed **and** its own patchiness noise (`mirror_noise` false, own `noise_seed`), as rev 1 asked. The `crossview` herright check is therefore **relaxed, not dropped**: the noise-free maps must still match (per-zone ratio 0.95-1.05, zone means corr ≥ 0.98, drawn/map per zone 0.80-1.25), and with `--maps` the noisy maps need median ratio 0.9-1.1 and corr ≥ 0.75 (was 0.9 with mirrored noise). | Her right side is not her left side mirrored, but it carries the same freckle field. The relaxed check still catches a wrong map. | **Done** (02:29-02:31) |
| T6 | The view json geometry of §6.1 step 2 | v15 geometry | After G1 |

### 6.3 Density plan (L6)

- **The butt patch** is the densest body freckling:
  - Core map `V15["patch_target"]` (81; accepted 72-92 per the tool), the v14b-calibrated comic crescent density, on the **tanned** lower buttock below the pale crescent.
  - It carries down the backs of the thighs as one patch, fading to the scatter level by mid-thigh.
  - It thins toward the shorts line over W = `V15["W_denim"]` (12 px), through T1 [D-L1, D-L6].
- **The scatter:**
  - The densest scatter zone is 1/3 of the patch: 27 map (`V15["L"]` = 81/3/1.6 = 16.9).
  - The other zones follow J4.3's zone map in L6's order: forearms ≈ fronts of the thighs > upper arms below the sleeve > shins > lower back > flanks > midriff.
  - Under the tee: 0.05-0.4 × L.
  - Under the denim: spots only [D-L2, D-L6, J4.3].
  - **One rule for every zone:** each zone takes its J4.3 value scaled by L, including those L2's short list does not name (feet, V of the chest, lower breast, calves, backs of the hands per G4). The one exception is the lower back (below).
- **Ramps** use g(d) = 1/(1 + exp(−(d − W/2)/(W/4.4))). d is measured from the line's 50 % point into the tan.

  | Edge | W | Falls to |
  |---|---|---|
  | Shorts lines and strap marks | 12 | 0 |
  | Sleeves | 25 | the under-tee value |
  | Neckline | 25 | the under-tee value |
  | Crop hem | **80** (G3 default b; 40 under a) | the under-tee value |

  No other density step runs parallel to any line [J4.3, D-L5 Q5].
- **Dot rules:** all as J4.1 (size, shape, spacing, colour, strength 0.9 on tan) [J4.1].
  - No dots on ink, hair, in the rim-light band, or within 3 px of the fold.
  - Capped and flattened within 25 px of an outline.
  - Never a row, arc or band.
- **Lower back.** J4.3 gives 1.4 for the lower back. v15 uses 1.25 so that L6's order (upper arms 1.4 > shins 1.3 > lower back) holds [D-L6 wins over J4.3].
- **Hands (G4).** Default 1.4 L (24 map) on the backs of the hands and fingers, palms 0 [J4.3, D-I; G4].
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
| Backs of the hands and fingers | 24 (G4 c) | Continuous with the forearm (the tool's 25 px blend) |
| Upper arms below the sleeve: front / outer | 10 / 24 | Ramp W 25 down to the under-tee value |
| V of the chest | 15 | Ramp W 25 |
| Bare lower breast | 7 | Ramp W 80 (G3) |
| Midriff | 12 | |
| Flanks | 17 | |
| Under the tee: shoulder tops / chest and breasts / sides and armpits | 7 / 2.5 / 1 | |
| Under the denim, the PALE_R bands, the groin | 0, plus 0-1 faint spot. **No mole** (T2) | |
| Face, hair, areolae, nipples, K5 balls, navel, tuft | 0 new | |

**Back:**

| Zone | Map | Notes |
|---|---|---|
| Tanned lower buttock, crescent line to the fold, outer 2/3 | **81** | Ramp W 12 at the crescent line (T1) |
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
| Hands: little-finger edge and backs / palms | 24 / 0 | G4 |
| Shoulders outside the hair (MED) | 7 | |
| Hair | 0 | K4 |
| Under the denim (incl. the PALE_R crescent) | 1-2 faint spots per cheek, **no mole** (T2) | Not mirrored; at least 15 px from the cleft, the hem and any line |

**Herleft** (herright: the same values, its own draw):

| Zone | Map | Notes |
|---|---|---|
| Tanned lower buttock below the rear band, facing straight back | 81 | Tapering to × 0.30 (24) toward the side. Outline cap within 25 px of the rear contour. Ramp W 12 (T1). |
| Back of the thigh, fold (1218, option A) → mid-thigh (≈ 1459) | 81 → 17 | Knee y 1700 |
| Outer hip and side of the thigh below the cuff | 20 | Ramp W 12 |
| Front of the thigh (front edge) | 27 | |
| Knee and shin: front / side | 22 / 19 | Herleft band-aid masked |
| Tops of the feet | 22 | 0 on the strap stripe |
| Forearm (outer) / back of the hand / upper arm below the sleeve (outer) | 27 / 24 / 24 | Ramp W 25 at the sleeve |
| Flank / midriff (front edge) / lower back (rear edge) | 17 / 12 / 21 | |
| Bare lower breast / V and side of the neck | 7 / 15 | Ramps W 80 / W 25 |
| Shoulder and upper arm under the tee | 7 | |
| Under the denim | Spots only, no mole, as in the back view | |

---

## 7. Task list per view (v14 → v15, in this order)

### Every view

1. Copy the frozen inputs (§1.1) to `fix15/<view>/`. Front: the `_m1` pair once the M1 head is approved.
2. Geometry, clothed first (§4). Profiles: only after G1.
3. Build the base-tone map:
   - Lines are placed from the clothed garment of the same view.
   - Use the widths and edges of §3.2 (crop R per G3, crescent per G6).
4. Build the skin mask (`skin_mask15`, §2.2). Inspect it at 3x. Retone the bare skin with `retone15` (§2.3). **After G5.**
5. Retone the visible skin of the clothed image with the same map. Run the K4 check on both images.
6. K5 (§5, after G2) and the logo (§5.4).
7. Heads (§4.6): the M1 head in front; the M2 report, and a fix if needed, on the profiles and the back.
8. Sweep at 3x: linework [D-D], butt smoothness [D-H3], no rims or seams, hair untouched.
9. Save the `*_clean_v15.png` pair.
10. Freckles (§6), after T3 and the tool's re-issued READY; `--hand-factor` per G4.
11. Save the finals.
12. Regression maps against the frozen inputs [D-A].

### Front

1. M1 head merge (§1.1). Until then, nothing above y 480.
2. F-G1: make the leg openings symmetric (table in §4.2).
3. Waist band 18 [F-G2]. Leg bands 18. Crisp, PALE_R.
4. Tee zone → MED.
5. Sleeve lines: soft, w 12, R 25. Now crisp, 11-13 px [M].
6. V-neck: soft, w −13 (50 % line 13 px outside the collar, on the covered side), R 25, collar edge ≥ 90 % TAN. Now crisp at the collar.
7. Crop line: soft, w 9 on the breasts and 4 between, R per G3. Now crisp, 7-9 px, about 5 between [M].
8. Strap V marks: PALE_R, crisp, the exact footprint, no halo. Toes TAN.
9. Hands TAN (already). There is no palm tone in the front view: the backs of the hands show [D-H2].
10. Band-aid masked. Tuft over the waist band (hair: never retoned).
11. K5 per G2: bare balls; clothed bumps (§5.3, §5.4).
12. Logo moved off her left cluster (§5.4).
13. M1 checks (§4.6).
14. Freckles: scatter only.

### Back

1. B-G1: waist band 18 above the waistband right to both outlines.
2. B-G2: crescent lens 18 / 22 / 11 (G6), mirror-symmetric about x 830.
3. Inner-thigh band 11 → 18. Crotch closure PALE_R.
4. Shoulders outside the hair → MED. Sleeve lines soft (w 12, R 25). The hair mask keeps every hair pixel unchanged (K4).
5. Lower back TAN from the hair tips to the band.
6. Palms PALM/SOLE with an 8 px soft edge. Heel caps 14 px.
7. No K5 (not visible).
8. M2 back-head check (§4.6).
9. Freckles: patch plus scatter.

### Herleft

1. After G1: §4.4 (option A: L-G1, L-G2, L-G3, L-G4, L-G5, L-G6). Save `*_geo_v15.png`.
2. Shorts bands 18 crisp; rear band 18 → 20 at the rear contour; no jog at the cuff.
3. Tee zone MED.
4. Sleeve: soft, w 12, R 25, slightly higher at the back.
5. Crop line: soft, w 9, R per G3, back and down along the hem.
6. Side-neck line: soft, w −7, R 14.
7. Near foot: sole band 10 px, 3 px rim under the toes, heel cap 35 %. Far foot: band widening under the arch. Near strap stripe.
8. Band-aid masked (near knee).
9. K5: near ball at (667, 577); the knob and the near-ball bump over it (§5.3). Logo check (§5.4).
10. Navel piercing re-spaced (§5.5).
11. M2 head check (§4.6); fix if it fails.
12. Freckles: patch at the back of the buttock and thigh, plus scatter.

### Herright

1. Build from herleft clean v15 (§4.5): mirror, then restore the three regions (the head per M2), then the K5 knob and bump once.
2. Check: outside the three boxes, herright clean v15 equals the mirrored herleft clean v15, within ±1 per channel.
3. M2 checks on its head (§4.6).
4. Freckles: its own draw, its own noise on the mirrored noise-free map (§6.2 T5).

---

## 8. Acceptance checklist for reviewers

Check each view, both images. Measure with the scripts in §9. Any FAIL sends the view back.

### A. Inputs and regression

- [ ] It started from the frozen inputs of §1.1, with the md5s listed there (profiles: the 02:10 re-freeze; front: the `_m1` pair once it exists) [D-A].
- [ ] There is a difference map against the frozen input for both images. Every changed region is one this file asks for.
- [ ] No outline got lighter, thinner, softer, doubled or broken [D-A, D-D]. The v14 final fixes (herleft hand x 833-953 y 1166-1300, feet y 2338-2382, chest x 663-787 y 493-642, herright head) are intact.
- [ ] Outside the changed regions the pixels are identical, within ±1.

### B. Tones and shading

- [ ] Lit PALE_R skin is within ±4 per channel of (248,197,181), or the G5 choice. Measure it as the p90 of the pale cluster with `tokens.py` / `probe.py`, restricted to `skin_mask15`.
- [ ] Lit MED (shoulder tops, upper arms above the sleeve, upper chest) is within ±5 of (239,181,161), or the MED rebuilt from the G5 choice.
- [ ] TAN pixels away from changed lines are unchanged.
- [ ] Lab hue, on `skin_mask15` pixels only: PALE_R 40-47°, MED 42-48° (+5° under the G5 half step). No skin area is still yellow (above 55°) [D-L4].
- [ ] **K4: the hair is untouched.** `skinmask15.py --k4 <input> <output> <view>` reports 0 hair pixels changed by more than 1, in both images. A 3x difference map of the hair region is empty, apart from deliberate M1/M2 head redraws [D-K4].
- [ ] The palm/sole hue is close to PALM/SOLE (#EEC0AE on lit tan).
- [ ] Shading is intact: the core shadows, the roundness of the buttocks and breasts, the reflected light [D-C, D-H3].
- [ ] Shadow edges run straight across every line [J1.2].
- [ ] No flat or sticker patches, no highlight discs, no mottling or smudges at 1x and 3x [D-C, D-H3].
- [ ] No rims [J1.3]: across every line the luminance profile is monotone within ±2 levels over ±10 px (no overshoot). No ink and no second band.
- [ ] Hands are fully TAN [D-I]. Glove tan is a HIGH defect.

### C. Lines

Measure the widths perpendicular to the edge (`bandwidth.py`).

- [ ] Shorts bands are 18 ± 2 px, including at the hip outlines (back, B-G1) and under the cuffs.
- [ ] Crescent (G6 a): 18 ± 2 at the outer end, 22 ± 2 at the middle, 11 ± 2 at the crotch end. It is a lens, not an even band.
- [ ] Sleeve: the 50 % point is 12 ± 2 below the trim. The 10-90 width is 25 ± 5.
- [ ] Crop, **measured on the bare image** (in the clothed image the 10 % point lies under the hem): the 50 % point is 9 ± 2 on the breasts and 4 ± 1 between. The 10-90 width is 80 ± 15 (G3 b) or 40 ± 8 (G3 a).
- [ ] V-neck: w = −13 ± 3 (the 50 % line on the covered side), and the collar edge is at least 90 % TAN. Side-neck: w = −7 ± 2, width 14 ± 4.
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
  - a faint soft lighter zone under the crop hem;
  - tan right to the collar.

### D. Geometry

- [ ] Every profile row of the §4.1 table is within ±8 px of its G1 target (herleft and herright alike), including the outer-hip apex ≈1092 and the §4.4 rear-hem curve.
- [ ] Front leg openings are symmetric per §4.2, within 6 px.
- [ ] The profile garment edges are clean, re-inked to the D standard. The near hand and forearm are untouched.
- [ ] Herright equals the mirrored herleft outside the three §4.5 boxes. The head, the chest without the logo, and the knee without the band-aid are correct and seamless. There is exactly one knob and one near-ball bump, with no doubled or seamed contour at x ≈1000-1015.

### E. Piercings and logo

- [ ] Bare front: two silver balls per nipple at the §5.3 positions for the chosen G2, ±1 px, 4 px each, with a highlight. Level and symmetric. No visible bar.
- [ ] Clothed front: three bumps per breast at the G2 positions. Under G2-A, each ball bump lies over its bare ball within 3 px when the images overlay. The nipple bump is the biggest (about 1.7 × a ball bump's width, ±0.2), taller, and in the middle. U-shaped ink arcs, a grey-blue shadow, light tops. Symmetric, subtle.
- [ ] Bare profiles: the near ball only, on the nipple's near face.
- [ ] Clothed profiles: the knob on the contour plus the near-ball bump over the bare ball.
- [ ] Back: none.
- [ ] Logo: in front, no print pixel lies on or within 4 px of a bump or its shadow; it is ≥ 4 px clear of the collar trim, ≤ x 930, unchanged in shape and layout, and the vacated shirt carries no ghost. Herleft: ≥ 6 px from the knob and bump [§5.4, comic].
- [ ] Navel (K2): the same hardware in every view: ball 11 px, ball-to-gem 32 px ± 2, the gem in the lower part of the navel. Profile: ball (667, 861), gem y 893 under option A.

### F. Freckles

- [ ] The tool carries T1-T3 and the run used `--hand-factor` per G4 (§6.2). The tool's READY is dated after its last change. `apply` reports 0 failed checks per view. `crossview` reports 0 failed, including the herright checks of T5.
  - The pass ranges are the tool's own `ACCEPT15` (patch core map, visible density, mid-thigh / scatter, scatter / patch, ramp at W/2 and at the line, under-tee floor, band ratio, dot size, inhomogeneous NN, cross-view). The reviewer reads them from the tool, not from this file. At 02:31 the patch core map range was 72-92 and the cross-view range 0.75-1.33.
- [ ] The patch sits on the TAN below the pale crescent. It runs across the fold onto the backs of the thighs as one patch, lighter on the inner thigh, gone to scatter by mid-thigh [D-L1, D-L6].
- [ ] PALE_R skin carries no field. At most 1-2 faint spots per cheek, different on each cheek, and **no mole** [D-L1, J4.3].
- [ ] The patch thins toward the crescent line: no density peak at the line, and no island of dots on the pale strip.
- [ ] Scatter: light, irregular, clumped. Never along an outline, a line or the rim band. Never an all-over spray. The hands continue the forearm field with no glove-shaped edge (G4) [D-L2, D-B, J4.1, D-I].
- [ ] No dots on:
  - the face (canon freckles unchanged), hair, ink;
  - areolae, nipples, K5 balls, the navel, the tuft;
  - the band-aid, palms, soles, strap marks.
- [ ] Clothed and bare use one layer. The dots are cut at the hems [J4.1].

### G. Do not flag (decided or out of scope)

- The face freckles and the face's skin colour: the approved canon pattern and tone, carried over unchanged onto the M1 head and any M2-fixed head [D-F, D-M1].
- The profile bust and crop hem being 16-20 px low, and the profile print's height that depends on it (§10.1).
- The far foot's height and the visor length [D-F].

Everything else about the heads is checked (§8.H). The K5 spacing and the logo are checked (§8.E). Neither is on this list any more.

### H. Heads (DECISIONS M)

- [ ] Front: the approved M1 head. FAIL if the eye widths or cheek widths differ by more than 6 % (a 3/4 turn), or any §4.6 front check fails. The clothed and bare heads are identical except the visor [D-M1, D-M1b].
- [ ] Profiles: P1-P5 of §4.6 all pass and are reported with numbers. Herright's head matches herleft's construction plus its own lock [D-M2].
- [ ] Back: the §4.6 back-head checks pass and are reported [D-M2].

---

## 9. Measuring tools (`fix15/rules/`, read-only on the inputs)

| Script | What it does |
|---|---|
| `measure_v14.py <view> x0,x1,… y0 y1` | Clothed denim / pale / red runs per column on the frozen inputs, with the bare sole |
| `m2.py <view> xs y0 y1` | Garment (clothed ≠ bare) / pale / red / ink runs per column |
| `probe.py <image> xs y0 y1 [pale\|tan\|ink\|all]` | Column class strings; crown and sole. **Not a skin mask:** it calls blonde hair "pale". |
| `bandwidth.py <view> x0 y0 x1 y1 [step]` | Perpendicular width of the visible pale strip beside the garment |
| `garment.py <view> xs y0 y1 top\|bottom` | Garment top or bottom per column, and the band to the pale run |
| `measure_nipples.py <bare> x y …` | Areola and nipple position and size (front; unreliable at a profile apex) |
| `tokens.py` | The current pale and tan anchors per view |
| `tokens15.py` | The token table; `retone15`, `crisp`, `s_ramp` (§2.3) |
| **`skinmask15.py`** | `skin_mask15` / `hair_mask15` (§2.2); the CLI writes the mask PNGs; `--k4` is the hair check (§8.B) |
| **`merge_m1_head.py`** | Merges the approved M1 front head into the frozen front inputs (§1.1) |
| `r2/regions.py` | Herright's own regions against the mirrored herleft; final-vs-clean check of the v14 profile finals |
| `r2/wtop.py` | Denim top per column (front, back): the side-seam waistband heights of §4.1 |
| `r2/logo.py`, `r2/logo_fit.py` | Logo extent; the front logo move that clears the trim and the cluster |
| `r2/iris.py` | Iris components per head (M2 P2) |
| `r2/test_skinmask.py` | The skin and hair mask coverage test of §2.2 |

Evidence images:

| Topic | Images |
|---|---|
| Profiles | `ov_v14_all.png`, `hl14_hips_grid.png`, `hl14_front_zoom.png`, `hl14_rear_zoom.png` (rev 1, stale input); rev 2: `r2/hl_hips_c.png`, `r2/hl_hips_b.png`, `r2/hl_rear_c.png` |
| Cross-view heights | `fix15/review/rules/knees_h_aligned.png`, `heads_h_aligned.png`, `hl_frozen_vs_0102_butt.png` |
| Back | `bk14_hips.png`, `bk14_crescent_zoom.png`, `bk14_gmask.png`, `r2/bk_hips_c.png` |
| Front hips | `r2/fr_hips_c.png` |
| Navel | `navel_v14_zoom.png`, `r2/fr_navel.png`, `r2/hl_navel.png` |
| Front chest, bumps and logo | `front14_chest.png`, `hl14_nip_zoom.png`, `af7_chest.png`, `af7_bumps_grid.png`, `p2_bumps_grid.png`, `p3_bumps_grid.png`, `logo_v14_vs_af7.png`, `r2/af7_chest_g.png`, `r2/fr_chest_g.png`, `r2/fr_chest_right.png`, `r2/hl_chest_wide.png` |
| Front symmetry | `front14_sym.png` |
| Skin and hair masks | `r2/mv_back.png`, `r2/mv_herleft.png`, `r2/mv_front.png`, `r2/hl_shoulder_hair.png` (the misclassified shoulder that the region vote fixed) |
| Heads | `r2/hl_head.png` |
| Retone | `retone_demo_back.png` (v14 / PALE_R / MED demo, for G5) |

---

## 10. Known open items (outside v15, or for the lead)

1. **Profile bust and crop hem** are 16-20 px low against the front. They are not fixed in v15 [J1.5]. Because of this, the profile print cannot sit at the front's height relative to the bust (§5.4).
2. **Front against back at the side seam:**
   - waistband: front 1004-1013 (h 1388-1397) against back 1044-1055 (h 1351-1362), 35-45 px;
   - leg opening: front 1142-1157 against back 1071-1081, 55-80 px.
   - The profile cannot match both: under option A its side waistband agrees with the front and its apex sits between. This needs the lead's call (G1-C would settle it). It is not changed in v15.
3. **Front proportions against the spec (G1-C):** the front's navel is ≈55 px, CF waistband 43 px, crotch ≈67 px, knee 60-80 px and eye line 28 px above the spec, while the back and the profiles match it. A front re-proportion is outside v15.
4. **Front leg-opening asymmetry** is fixed by averaging (§4.2). If the lead prefers one side as the master instead, re-run §4.2.
5. **The user has not seen** the moved logo (G7), the K5 spacing choice (G2) or PALE_R (G5).
6. **Freckle tool:** T1, T2, T4 (flag) and T5 are in the 02:31 tool; T3 (W_crop 80, `--w-crop`) is in the r1 tool, and READY was re-issued at 05:31 after the acceptance re-runs (§6.2).
7. **M1 head:** still in review at 02:02 (`fix15/front_face/r2`). The front's head region waits for it (§1.1).

---

## Appendix: how every RULES_J HOLD and option is resolved

| RULES_J item | v15 rule | Source |
|---|---|---|
| Q1, tee zone | MED (J3-A R). The sleeve band and lower-breast strip in the clothed images are MED. | D-L5 Q1 |
| Q2, butt freckles | (c), the real patch (J4.3, as set by L6), thinning at the shorts line (T1). J4.2 C1-C4 and (b) are not used. | D-L1, D-L5 Q2, D-L6 |
| Q3, body freckles | Scattered; the densest zone is 1/3 of the patch; every zone at its J4.3 value × L (lower back 1.25; hands per G4) | D-L2, D-L5 Q3, D-L6 |
| Q4, pale band | Keep w > 0 at every shorts edge, the sleeves and the crop hem. The neckline keeps w < 0 (front V −13, side −7: tan to the collar, as in the comic). Not used: J2.2 R, J2.3 R, J2.5 R (LIGHT_TAN), J2.6 R ride-up. | D-L4, D-L5 Q4, D-K |
| Q5, edges | Crisp 2 px for the shorts and straps. Soft for the tee: sleeves R 25, front V R 25, side neck R 14, crop R 80 (G3 default; 40 under a). Freckle W per J4.3: 12 / 25 / 25 / 80. | D-L3, D-L5 Q5, J4.3 |
| Q6, untanned hue | PALE_R (G5: shown to the user first); palms and soles G × 0.97 | D-L4, D-L5 Q6 |
| Q7, upper body | J3-A T-shirt tan only. J3-B and J3-C are not used. | D-K1, D-L5 Q7 |
| J3-A optional MED variation | Not used | D-C, D-H3 |
| J4.3 level knob L | Patch `patch_target` 81; L = 16.9 | D-L6 |
| J4.3 crop freckle W 80 | **80** (G3 default b); 40 only if the lead picks (a) | D-L5 Q5, J4.3 "they match" |
| J4.3 lower back 1.4, hands 1.4 | 1.25; hands 1.4 (G4 default c) | D-L6 order; J4.3; D-I |
| J4.3 covered-skin "0-1 mole" | No mole: at most 1-2 faint spots (T2) | D-L1 |
| J1.5 master "front and back; the lead decides" | G1: option A recommended (spec canvas; the buttock and rear garment to the back view) | spec §1, D-M (heights), J1.5 |
| J2.11 palms "a little lighter" | PALM/SOLE token, soft edge | J2.11, D-I |
| K5, K2, K3, K4 | As §5 (spacing G2), §5.5, §3.2. Hair exactly as the originals, never retoned (skinmask15, K4 check). | D-K2 to D-K5 |
| M1, M2 | §1.1 (M1 merge), §4.6, §8.H | D-M1, D-M1b, D-M2 |

---

## Changelog: rev 1 → rev 2 (every review item)

| # | Review item (severity) | What rev 2 does |
|---|---|---|
| 1 | Stale profile inputs; "never a freckled herleft v14 final" false; §4.5 would copy the old herright head back (high) | Re-froze herleft and herright from the 01:02 / 01:06 clean files (new md5s, §1.1). The old copies are moved to `inputs/_stale_0056/`. Verified that each freckled final = clean + freckle dots only (`r2/regions.py`). Re-measured the herright regions and the profile landmarks. Rev 1's §10.7 is deleted. §4.5 restores the head from the new frozen input (h2-h4) or rebuilds it after an M2 fix, never from the old head. |
| 2 | DECISIONS M ignored (high) | M is first in the authority list. The front input takes the approved M1 head through `merge_m1_head.py` (§1.1). A new §4.6 holds the M1 checks, the M2 profile checks P1-P5 and the M2 back-head check, plus a new §8.H. §8.G now covers only face freckles and face colour (plus the far foot and the visor). §3.3, §6.1 and §7 are updated. |
| 3 | Profile height targets from an outlier front; front and back disagree (high) | §4.1 is rebuilt against the spec canvas, with the evidence (navel, midriff, knees, heads, O7). Escalated as **G1**. Recommended option A keeps the profile navel, CF and mid-depth waistband, front leg opening and apex, and moves only the fold (1218), the rear hem (1109) and the CB waistband (922) to the back view and spec crotch. Option B (rev 1) is kept only as an alternative. |
| 4 | Waistband side row "agrees" contradicts §10.2; leg opening likewise (medium) | The row now shows front 1004-1013 against back 1044-1055 (`r2/wtop.py`) and says they disagree. Option A keeps the profile side. §10.2 lists both the waistband and the leg-opening gap. |
| 5 | skin_mask undefined; hair not protected; §8.B hue check could pink the hair (high) | Hair, ink, rim band and visor are added to the never-retoned list. `skinmask15.py` (`skin_mask15`, `hair_mask15`, region vote, tested: back hair 95 % → 0.4 % skin). The §8.B hue checks run on skin-mask pixels only. A new K4 check: hair unchanged within ±1 (`--k4`). |
| 6 | Clothed ±23 and bare ±6 describe different hardware; settled alone and shielded in §8.G (medium) | Escalated as **G2** with options (A: bare ±11 with bumps over the balls; B: bare ±11 with clothed ±23). Removed from §8.G. §8.E checks the overlay under G2-A. |
| 7 | Logo under the bumps contradicts the comic (medium) | §5.4: the print moves up and right and is scaled to 0.90 so it clears the cluster, as in p2, p3 and af7. A worked placement x 866-928, y 521-564 (`r2/logo_fit.py`) with constraints for the trim and the hair. Herleft rule: ≥ 6 px from the knob and bump. G7 confirms. Removed from §8.G. |
| 8 | Under-denim mole exceeds L1 (medium) | Dropped: T2 (`mole_p` 0 for the cheeks and the groin; the tool owner made it at 02:29). §6.4 and §8.F say "no mole". |
| 9 | W_crop 40 overrides the user-mapped W 80 (medium) | **G3**. The default is (b) R 80 / W 80, which follows L5 Q5 literally. The tool moved to 40 at 02:31 following rev 1, so T3 sets it back to 80 (done in the r1 tool). (a) R 40 / W 40 only on the lead's sign-off. |
| 10 | Outer-hip apex and cuff flap had no target (medium) | §4.1 and §4.4 L-G2: the apex stays ≈1092 ± 4, with an explicit rear-hem curve table (x 945-1003), and the cuff band moves with the hem. |
| 11 | K2 spacing differs between views; front notch centre is ≈850 (low) | §5.5: the front is the reference (ball 11 px, ball-to-gem 32, cavity 834-868, centre ≈850). The profile piercing is re-spaced to the same hardware: ball (667, 861), gem y 893, notch 874-906. Checked against the spec piercing text. |
| 12 | V-neck w = 0 contradicts the 13 px offset (low) | w = −13 (front V) and w = −7 (side neck) on the covered side; collar edge ≥ 90 % TAN (computed 0.91 / 0.90). §3.1 explains the negative w. |
| 13 | The lower breast never full TAN; the clothed strip barely reads; §8.C width only measurable on bare (low) | §2.2 and the §3.2 crop row give the real α and e values and say so. §8.C measures the crop width on the bare image only. |
| 14 | Tool constants out of date (butt_peak 92); herright noise vs crossview corr (low) | §6.2 and §8.F cite the tool's parameter names (`V15`, `ACCEPT15`) instead of values; `butt_peak` is a plateau tuned to `patch_target` (96 at 02:31). T5 states the herright corr check is relaxed (noisy maps ≥ 0.75), not dropped, with the noise-free map checks kept. |
| 15 | Centre-back arithmetic 924 → 922, bare 906 → 904 (low) | Fixed in §4.1 and §4.4. |
| 16 | F-G1 "now" values, band widths wrong (low) | Re-measured with `garment.py`: five rows and two targets corrected (±200 target 1150); leg band 8-31, waist band 18-23. |
| 17 | Hands 0 recreates a glove edge; rule applied unevenly (low) | **G4**. The default is J4.3's 1.4 L on the backs of the hands, the same rule as every other zone (`--hand-factor 1.4`, T4). 0.6 and 0 are options. |
| 18 | Crescent lens vs L4 "even" strip (low) | The comic-wins reasoning is now explicit in the §3.2 crescent row. **G6** asks the lead to confirm. |
| 19 | PALE_R noticeably salmon (low) | **G5**: show the user the demo before the full repaint, with two milder options (48°, 53°). |
| 20 | Herright knob straddles the restored chest region (low) | The chest restore box is extended to x 1015. K5 is drawn once, after the restore (§4.5 step 3). §8.D checks for exactly one knob. |
