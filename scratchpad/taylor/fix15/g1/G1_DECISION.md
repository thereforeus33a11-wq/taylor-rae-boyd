# G1 / G2 decision: Taylor's turnaround heights and the K5 spacing

Written 2026-12-05 by the synthesis step of the g1-proportions-check workflow. It merges two judges (judge 1: `g1/judge1/`, judge 2: `g1/j2/`) and three evidence jobs (`g1/orig/`, `g1/views/`, `g1/render/`). Where the judges disagreed, I checked the measurement myself on the originals or on the frozen v14 inputs. Those checks are in `g1/dec/`. No image was edited, and cb07da2d was never opened.

Authority, newest first:
- DECISIONS R: the ORIGINALS win. af7a4a11 and 2ce65b02 are renders.
- DECISIONS Q: for G1, the originals win, then the spec, and all four views must share their landmark heights.

The renders were not used as evidence for any target. af7a4a11 is cited only to explain where the old spec numbers came from.

---

## 0. The decision in one paragraph

**G1 = D-final, the "crown-anchored originals canvas".** It is judge 1's option D with six corrections from the cross-checks (§2).
- **Unit and height.** 1 HH = 333 px, the mean of the front head (330) and the profile head (336). No head is moved or resampled. Every view measures 2291 px from crown to bare sole (6.88 HH).
- **Torso.** The torso targets come from the originals: eye 0.58, nipple 1.50, navel 2.40, waistband at the centre front 2.97, button 3.03, crotch 3.29 HH.
- **Legs.** The legs keep the knee joint that the front, the back and the profile already share. No original shows a standing leg.
- **Anchoring.** Each view keeps its own crown y. Only what is wrong below the neck moves:
  - front: the navel, the shorts, and the foot;
  - back: the crotch, buttock and fold, the rear hem, the sleeve band, and the lower leg and foot;
  - profile: the bust level, and the rear waistband, rear hem, buttock and fold.
- **Common frame.** After the edits, whole images move by an integer number of pixels (front +11, back +12, profiles 0). Every file then has its crown at y 89 and its bare sole at y 2380.

**G2 = B.**
- Clothed: three separate bumps per breast at nipple x ± 23 (the originals' spacing).
- Bare: 4 px balls at ± 11. A short bar segment shows between the nipple and each ball; §5.2 is amended to allow it.

**Why the front looked 45-80 px high.** Every view was compared in h, the height above its own sole, but the figures are different heights: front 2323 px, back 2329, profile 2291. Measured down from the crown, the front's eyes, chin, shoulders, nipples, crotch and knee already match the profile. The extra height has three sources:
- the front's foot is 32 px too tall, left over from the render's hanging foot;
- its head is 10 px taller than the spec's;
- its navel and waistband sit about 26-32 px high.

The spec's crotch (3.48 HH) and eye line (0.54 HH) were the render's. The originals put them at 3.29 and 0.58. So G1-C (moving the front's crotch, knee and head down to the spec) would have fixed the wrong things. It is not used.

---

## 1. Landmark definitions (used for every number below)

- **Crown:** the outer edge of the hair outline over the skull, without the ahoge.
- **Eye line:** the mean of the two iris centroids.
- **Chin:** the bottom of the chin skin, above the neck shadow.
- **Shoulder top:** the top of the outline over the acromion.
- **Nipple:** the nipple centre (bare); in profile, the centre of the nipple bump on the contour.
- **Navel:** the centre of the cavity. The ball and the gem are ignored.
- **Crotch:** the lowest point where the thighs meet, which is the apex of the thigh gap.
- **Gluteal fold:** back view, the lowest fold ink at the cheek centre; profile, the kink where the rear under-curve meets the thigh.
- **Knee:** the centre of the patella, not the band-aid. The back view draws no patella, and the patella centre can only be read to ±10-15 px. So the **knee joint line** decides the knee: the front patella apex, and the popliteal crease in the back and profile views. The patella centre is kept as a secondary check.
- **Ankle:** the ankle bone (malleolus).
- **Ground:** the bottom of the bare sole outline.
- **Garment edges** are read on the clothed images, at the stated place (centre front, side at the hip outline, centre back, cheek centre).

"Below crown" means px below that view's own crown, which is the frame every row in this file uses. h = 2291 − (below crown). "Common y" is the line in the final files (crown 89, sole 2380).

---

## 2. Where the judges disagreed, what I checked, and the ruling

| # | Item | Judge 1 | Judge 2 | **Ruling** | Evidence |
|---|---|---|---|---|---|
| 1 | Unit | 1 HH = 333 (mean of the two heads; no head resampled) | 330 (front head); profile head rebuilt at 330 | **333** | Both heads fit their chin within ±3 px of 333, so no head changes for G1. If M2 rebuilds the profile head for its own reasons, its chin goes 333 ±3 below the crown. |
| 2 | Frame and total height | Crown-anchored, 2291 px. Common frame crown 89 / sole 2380 by integer shifts | Spec frame, sole 2382, 2294 px | **Crown-anchored, 2291, crown 89 / sole 2380** | 2291 is the profile's height and also the front's once its foot is fixed. Herleft and herright then need no shift. |
| 3 | **Back: where its extra 38 px go** | Keep the head, shoulders and arms. Lift the crotch and fold, shorten below the knee | Move the head, shoulders and arms down 32 px; compress the torso ×0.911; legs unchanged | **Judge 1** | I aligned the views by the crown (`dec/crops/*_cr.png`). The back already matches the front and profile at the shoulder (363 vs 359.5 / 362), the wrists (990-1010), the fingertips (1195 vs 1215 / 1210) and **the knee joint (crease 1614 vs front patella apex 1610 and profile crease 1600)**. What is long in the back: the crotch sits 57 px low (render torso); the calf and narrowest ankle sit 35-55 px low; the heel is 15 px tall. Judge 2's move would put the back's crease at 1583, 17-27 px above the other two knees, and judge 2 then had to move the profile knee to follow. |
| 4 | Profile knee | No move | Up 14 | **No move** | Crown-aligned joint lines: 1610 / 1614 / 1600, all within ±8 of 1608. The front patella read on a CLAHE crop (`dec/crops/knee_front_R_enh.png`): lit shield 1520-1610, centre 1568, apex 1610. |
| 5 | Profile bust | Down 16.5 | No move ("both within ±8 of h 1797") | **Down 14.5, to the front's 501** | Crown-aligned, the front nipple is at 500.5 and the profile at 486.5: 14 px apart, and judge 2's shared target still leaves them 12-14 px apart. Originals: 1.53 ± 0.04 HH (A, B, D; my own check of D 7570699c gives 1.54; chin to nipple 0.53 HH). Front 1.50 is inside that range; profile 1.46 is outside it. The front value is the chest job's locked y 579. This conflicts with DECISIONS N2, so it is reported to the user (§7.1). |
| 6 | Back thigh-gap apex | 1108 | ≈1102 (h 1192) | **1095, the front crotch** | The thigh gap is a see-through gap, so in orthographic front and back views its apex is the same 3D point. Front and back must share it. |
| 7 | Gluteal fold | 1125 (crotch + 0.09 HH) | 1112 (the back's own crotch-to-fold relation of +17) | **1120 ± 8** | No original shows her standing from behind: 05b4bed0's rear panel is bent over and headless, and 3401617f, 54c7567f and de98bf99 are headless (`dec/crops/butt_originals.png`). Anatomy puts the fold 0-40 px below the crotch. 1120 (crotch + 25) keeps both judges inside the window and compresses the back's buttock by 16 % instead of 19 %. |
| 8 | Rear hem (back cheek centre, profile rear contour) | 1027 | ≈1004-1010 | **1024** | Keeps the back's own drawn hem position: 0.62 of the way from the centre-back waistband (869) to the fold. |
| 9 | Waistband top, centre back | 869 (the back's own) | 838 | **869** | 838 follows only from judge 2's move of the back's head (ruled out in #3). |
| 10 | Clothed gusset bottom | 1105 | 1100 | **1100** | The back's gusset lands at 1096 when lifted with its gap. Check: the profile's front leg-opening low point is 1106. |
| 11 | Back sleeve band | Not fixed (listed as a risk) | Up 23-28 | **Up 32, to 477** | Front 482, profile 472, back 509. |
| 12 | Back lower leg | Ankle bone −23, sole −38 (heel compressed 12 %) | Unchanged | **PCHIP through crease fixed, calf −26, ankle bone −27, sole −38** | Brings the calf to within 9 px of the front and profile and keeps the heel compression at 9 %. The narrowest ankle keeps a +24 residual, logged for the silhouette pass. |
| 13 | Front abdomen field | Interior only; silhouette fixed | Full torso width | **Interior only** | My silhouette scan (`dec/sil.json`): a full-width warp would move the front's narrowest waist from 800 to about 826, further from the back's 778. |
| 14 | Front foot | Sole −32 | Sole −30 (×0.80) | **−32** | Gives exactly 2291 px from crown to sole. |
| 15 | Front side waistband | 1000 → 981 | "Rises about 44 px to 981" | **981 (a 19 px move)** | Same target. The larger figure came from RULES' 1004-1013, which was read 20-40 px inside the outline (views finding c). |

Things both judges agreed on, and which I confirmed:
- The front's foot is the main cause of the "front is high" result.
- The front's navel, centre-front waistband and button sit 26-32 px high.
- The front's side seam is 59-72 px too low against the back and the profile, and the originals cut the sides high: waistband to leg opening at the hip is 0.20-0.28 HH, against the front's 0.41-0.45.
- The eye line, chin and shoulders need no move.
- The profile's fold and rear garment must rise.

Also confirmed: **de98bf99 carries an "AI-generated content" label** at the bottom-left (`dec/crops/de98_label.png`), although R2 lists it as an original. It was not used for any number here. Ask the user (§7.6).

---

## 3. The targets (all views)

1 HH = 333 px. Crown to bare sole is 2291 px. P = primary landmark, G = garment edge, S = secondary check.

| Landmark | Class | Below crown | HH | h | Common y | Tol | Front (now → move) | Back | Herleft = herright |
|---|---|---|---|---|---|---|---|---|---|
| Crown | P | 0 | 0 | 2291 | 89 | anchor | 0 | 0 | 0 |
| Eye line | P | 194 | 0.58 | 2097 | 283 | ±8 | 192 ✓ | hidden | 196 ✓ |
| Chin | P | 333 | 1.00 | 1958 | 422 | ±8 | 330 ✓ | hidden | 336 ✓ |
| Shoulder top | P | 361 | 1.08 | 1930 | 450 | ±8 | 359.5 ✓ | 363 ✓ | 362 ✓ |
| Sleeve band bottom, outer arm | G | 477 | 1.43 | 1814 | 566 | ±8 | 482 ✓ | 509 → **−32** | 472 ✓ |
| Nipple centre | P | 501 | 1.50 | 1790 | 590 | ±8 | 500.5 ✓ | hidden | 486.5 → **+14.5** |
| Crop hem, lower edge at the centre front | G | 537 | 1.61 | 1754 | 626 | ±8 | 537 ✓ | hidden | 525 → **+12** |
| Navel | P | 799 | 2.40 | 1492 | 888 | ±8 | 773 → **+26** | hidden | 799.5 ✓ |
| Waistband top, centre back (profile: rear contour) | G | 869 | 2.61 | 1422 | 958 | ±8 | — | 869 ✓ | 904 → **−35** |
| Waistband top, side (front/back: at the hip outline; profile: mid-depth) | G | 903 | 2.71 | 1388 | 992 | ±8 | 922 → **−19** | 902 ✓ | 900 ✓ |
| Waistband top, centre front | G | 989 | 2.97 | 1302 | 1078 | ±8 | 957 → **+32** | — | 985 ✓ |
| Button | G | 1009 | 3.03 | 1282 | 1098 | ±8 | 980 → **+29** | — | — |
| Leg opening at the side seam (front/back: hip outline; profile: outer-hip apex) | G | 1000 | 3.00 | 1291 | 1089 | ±8 | 1059-1072 → **−59 to −72** | 997-1003 ✓ | 1003 ✓ |
| Rear hem (back: cheek centre; profile: rear contour) | G | 1024 | 3.08 | 1267 | 1113 | ±8 | — | 1054 → **−30** | 1061 → **−37** |
| Crotch = thigh-gap apex (bare, front and back) | P | 1095 | 3.29 | 1196 | 1184 | ±8 | 1095 ✓ | 1152 → **−57** | not visible |
| Clothed gusset bottom (front and back) | G | 1100 | 3.30 | 1191 | 1189 | ±8 | 1120 → **−20** | 1153 → −57 (lands 1096) | front leg-opening low point 1106 ✓ |
| Gluteal fold | P | 1120 | 3.36 | 1171 | 1209 | ±8 | — | 1169 → **−49** | 1209 → **−89** |
| Knee joint line (front patella apex; back and profile crease) | P | 1608 | 4.83 | 683 | 1697 | ±8 | 1610 ✓ | 1614 ✓ | 1600 ✓ |
| Knee, patella centre | S | 1572 | 4.72 | 719 | 1661 | ±12 | 1568 ✓ | not drawn | ≈1583 ✓ |
| Calf, widest (silhouette) | S | 1780 | 5.35 | 511 | 1869 | ±15 | 1775 (her right) / 1736 (her left, logged) | 1815 → 1789 | 1780 ✓ |
| Ankle, narrowest | S | 2085 | 6.26 | 206 | 2174 | ±15 | ≈2080 ✓ | 2136 → 2109 (logged) | ≈2088 ✓ |
| Ankle bone (malleolus) | P | 2177 | 6.54 | 114 | 2266 | ±8 | 2174 ✓ | 2202 → **−27** | 2179 ✓ |
| Bare sole | P | 2291 | 6.88 | 0 | 2380 | exact | 2323 → **−32** | 2329 → **−38** | 2291 ✓ |

Which numbers come from the originals: eye, chin, nipple, navel, centre-front waistband, button, crotch, and the high side cut.

Which come from the views' own agreement (no original shows them):
- the shoulder, the centre-back and side waistband, and the side seam: back and profile agree there;
- the knee joint, calf and ankle: front and profile agree; the back's knee joint matches too;
- the total height.

The fold comes from anatomy (crotch + 25). The rear hem keeps the back's own proportion.

The numbers are in `g1/dec/G1_targets_decision.json`. The check sheet is `g1/dec/G1_decision_targets_crown_aligned.png`.

---

## 4. Per-view moves (each view's own pixels, before the final shift)

### FRONT (crown 78; new bare sole 2369; then shift +11)

**Stays:**
- eye 270, chin 408, shoulder 437.5;
- nipple 578.5: the chest job's 579, and the chest box is not touched;
- crop hem 615, bare crotch 1173, patella apex 1688, ankle bone 2252.

**Moves:**

| Item | v14 y | Target y | Δ |
|---|---|---|---|
| Navel cavity (ball 823 → 849, gem 855 → 881, moved as rigid copies) | 851 | 877 | +26 |
| Waistband top, centre front | 1035 | 1067 | +32 |
| Button (rigid copy) | 1058 | 1087 | +29 |
| Waistband top at the hip outline, both sides | 997-1003 | 981 | −19 |
| Leg opening at the hip outline (side seam), both sides | 1137-1150 | 1078 | −59 to −72 |
| Clothed gusset bottom (denim; ink ≤ 1183) | 1198 | 1178 | −20 |
| Bare sole (flip-flop bottom 2415 → 2383) | 2401 | 2369 | −32 |

**Garment consequences:**
- The leg opening becomes one smooth curve from the gusset (1178 at x 800) up to 1078 at each hip outline.
- §4.2 F-G1 (the symmetry table) and §4.2 F-G2 (the 18 px waist band) are redone on the new garment.
- The waistband dips from 981 at the hips to 1067 at the fly, which matches the profile's front-contour 1074.

### BACK (crown 77; new bare sole 2368; then shift +12)

**Stays:**
- shoulder 440, waistband top at the hip outline 977-981, centre-back waistband 946;
- side-seam leg opening 1074-1080, knee crease 1690-1692;
- the head, hair, arms and hands, pixel for pixel;
- the outer hip and thigh silhouette.

**Moves:**

| Item | v14 y | Target y | Δ |
|---|---|---|---|
| Sleeve band bottom, outer arm (garment redraw; the sleeve tan line follows by §3.2) | 586 | 554 | −32 |
| Rear hem at the cheek centres (x ≈ 715 / 945) | 1131 | 1101 | −30 |
| Thigh-gap apex (bare) | 1229 | 1172 | −57 |
| Clothed gusset bottom | 1230 | 1173 | −57 |
| Gluteal fold at the cheek centres | 1246 | 1197 | −49 |
| Widest calf | ≈1892 | 1866 | −26 |
| Ankle bone | 2279 | 2252 | −27 |
| Bare sole (flip-flop bottom 2436 → 2398) | 2406 | 2368 | −38 |

### HERLEFT (crown 89; sole 2380; no shift)

**Stays:**
- eye 284.6, chin 425, shoulder 451, sleeve band 561;
- navel notch 888.5;
- centre-front waistband 1074, mid-depth waistband 989;
- outer-hip apex 1092, front leg opening 1195;
- knee crease 1690, ankle bone 2268, sole 2380;
- the head (unless the M2 check rebuilds it) and the near hand and forearm.

**Moves:**

| Item | v14 y | Target y | Δ |
|---|---|---|---|
| Bust: nipple bump on the contour (shape and size kept) | 575.5 | 590 | +14.5 |
| Crop hem at the front | 614 | 626 | +12 |
| Waistband top at the rear contour | 993 | 958 | −35 |
| Rear hem at the rear contour | 1150 | 1113 | −37 |
| Gluteal fold (L-G3) | 1298 | 1209 | −89 |
| Most posterior point of the buttock | — | about 44 px higher | ≈ −44 |

**RULES §4.4 numbers this replaces** (option A):
- L-G1: the rear contour goes to **958** (not 922). The curve rises monotonically from 989 at x 800.
- Bare waist line, 18 px above the clothed top: front contour 1057, mid-depth 971, **rear contour 940** (not 904).
- L-G2: the rear-hem table becomes, by x: 945 → 1104, 960 → 1106, 975 → 1108, 990 → 1110, rear contour (≈1003) → **1113**. The outer-hip apex stays 1092 ± 4.
- L-G3: the fold goes to **1209** (not 1218).
- The navel piercing (§5.5) is unchanged.
- The near print moves with the chest field. Then re-check §5.4.

### HERRIGHT

The mirror of herleft v15, built by §4.5 (u = 1663 − x). Its three restore boxes stay where they are: the chest box (x 895-1015, y 520-600) still covers the knob after the +14.5 bust move, because the knob ends at ≈ 601. **Widen it to y 610.**

---

## 5. Method (M1c: only original pixels move; nothing generative; no head is resampled)

### 5.1 When and on what

1. G1 runs as a v15 geometry item on the merged base: v14 plus the fix16 outline, face, chest and definition lines.
2. It runs before the tan lines, the retone, K5 and the freckles.
3. The clothed and bare images of a view get the **identical** displacement field, so they stay registered.

**Dependency.** Vector strokes exist for:
- the outline, front and back (`fix16/outline/{front,back}/{bare,clothed}_curves.json`);
- the definition lines, all four views (`fix16/defs/<view>/*_strokes.json`).

The herleft and herright outline `curves.json` do not exist yet. They must be written (or re-traced with `fix16/outline/tools`) before the profile G1 runs. Front and back can go now.

### 5.2 For every warped region

1. **Remove the old ink.** Inside the warp region, delete every vector stroke whose footprint moves by more than 0.25 px (footprint dilated 2 px). Refill those pixels from the neighbouring fill: skin or denim inside, background grey outside.
2. **Warp the ink-free fill.**
   - The field is vertical only, smooth (C1) and monotone along every column (Jacobian > 0).
   - Inverse-mapped: 4x Lanczos upsample, then `cv2.remap` with bicubic sampling, then 4x INTER_AREA downsample.
   - Arms, hands, hair locks, the head and the neck are masked out and keep their exact pixels.
3. **Re-render the strokes.** Apply the same field to every stroke's control points (x unchanged, y' = f(x, y)). Keep the JSON width profiles, tapers and colours **unscaled**, and re-render supersampled with the jobs' own renderers (outline: `reink`; definition lines: `defline`, with their protect and clip masks). This keeps v14 line crispness.
4. **Grain.** Where the local vertical scale differs from 1 by more than 5 %, re-add v14's own high-pass grain (the chest job's `grain_field`).
5. **Rigid items.** These are copied as original pixels, translated only, never scaled:
   - the navel ball and gem;
   - the button and rivets, and the belt loops;
   - the band-aid, the logo, and the tuft (if it has to bend, by 5 % at most);
   - the K5 bumps, which are drawn after the warp.
6. **Garment edges that move by design** are redrawn as outline strokes at their targets, in the D style:
   - the front waistband top, leg openings, cuff flaps and gusset;
   - the back rear hem, gusset and sleeve band;
   - the profile rear waistband, rear hem and cuff band.

   New denim comes from adjacent denim rows, shifted rigidly (P5). Skin uncovered by a higher cut comes from the identically warped bare image. The tan lines then follow the new edges through the v15 scripts (§3: the pale band stays 18 px).
7. **Outside the change masks**, pixels stay byte-identical. Check it with a diff.

### 5.3 The fields (src y → dst y, own pixels)

**Front abdomen (interior only).**
- dy(x, y) = A(y) · c(x).
- A is a PCHIP through (650, 0), (851, +26), (1173, 0). That is ×1.13 above the navel and ×0.92 below it; the crop hem and the chest above 650 do not move, and neither does the crotch.
- c(x) = 1 for |x − 800| ≤ 90, falling to 0 at that row's bare torso contour by a raised cosine. The silhouette stays.
- The vulva cleft and the definition strokes are re-rendered through the field.

**Front foot.**
- Knots 2252 → 2252, 2290 → 2282, 2370 → 2342, 2401 → 2369, below the ankle only.
- The flip-flop sole band moves rigidly by −32.

**Back hips and thighs (interior lift, 2D, vertical displacement only).**
- Control displacements:
  - along the axis (|x − 830| ≤ 30): (946, 0), (1229, −57), (1692, 0);
  - at the cheek centres (x ≈ 715-730 and 930-945): (946, 0), (1131, −30), (1246, −49), (1692, 0).
- Interpolate with a thin-plate or bicubic B-spline. The displacement falls to 0 at the outer hip and thigh contour (raised cosine across the outer 25 % of each half-width), so the outer silhouette stays.
- Local vertical scale: about 0.80-0.84 in the buttock band and 1.11-1.12 in the thigh. No band may go outside 0.78-1.25.

**Back lower leg (all columns).** A PCHIP through 1692 → 1692, 1892 → 1866, 2279 → 2252, 2406 → 2368. Scales are 0.87, then 1.00, then 0.91. The flip-flop below the sole moves rigidly by −38.

**Back sleeve band.** The arm keeps its pixels. Only the red trim, the white sleeve hem and the tan line are redrawn 32 px higher. The vacated sleeve becomes arm skin from the same arm's neighbouring rows.

**Herleft chest.**
- PCHIP 451 → 451, 575.5 → 590, 614 → 626, 888 → 888. That is ×1.12 above the apex and ×0.95 below it.
- It applies only in front of the arm, feathered 30 px at the arm edge. The back contour, the arm and the hair do not move.

**Herleft buttock (RULES L-G3 method).**
- Behind the thigh line, reshape the buttock with a mesh warp: compress it toward the waist so the fold lands at 1209 and the most posterior point rises about 44 px. Keep its depth and roundness.
- Continue the thigh's rear contour upward to the new fold. The freed area becomes background or thigh skin from neighbouring pixels.
- The near hand and forearm are re-composited unchanged.

### 5.4 Finish

1. The M1 head merge (front; box x 540-1060, y ≤ 500) is untouched by G1, because the chest and head are outside every field.
2. Whole-image integer shifts: **front +11, back +12**, profiles 0. Fill the vacated top rows with the flat background (201 / 203). Only background is cropped at the bottom: the content ends at 2394 (front) and 2410 (back).
3. Herleft → herright by §4.5.

### 5.5 Gates (any failure sends the view back)

- **Landmarks.** Re-run the landmark scripts (`g1/views/g1_views.py`, `g1/dec/tools/sil.py`):
  - every P and G row of §3 within ±8 px of target, in every view;
  - S rows within ±12 / ±15 (the logged residuals in §7.4 excepted);
  - crown y 89 and bare sole y 2380 exact, in every final file.
- **Front and back agree, measured from the crown:**
  - thigh-gap apex within 4 px;
  - gap width at 1150-1450 within 10 px;
  - outer silhouette rows unchanged from v14.
- **M1c quality on every moved region:**
  - ink edge 10-90 % width at most v14 + 0.15 px;
  - Laplacian variance at least 95 % of v14;
  - saturation within 3 %;
  - a 3x side-by-side against v14, and against the originals at matching scale.

  The back's buttock and the profile's buttock are also compared for roundness with 54c7567f, 3401617f and the bent-over panel of 9a2d88df / 05b4bed0.
- **Pixels.** Pixels outside the change masks are identical, up to the integer translation.
- **Then, on the new garment:** redo the §4.2 F-G1 table, the §5 positions (front K5 y 579 → 590 after the shift; logo box +11), and the tan-line geometry.

---

## 6. G2 decision: B, with the sizes measured on the originals

**What the originals show.** Every panel with the chest visible shows three separate bumps with clear gaps:
- A 9a2d88df, B 6df88b20 and C f0e82b9e (judges 1 and 2);
- D 7570699c (judge 2, and my own check: centre spacing 29-30 px raw at a 410 px head, which is ±23.5 at 333).

So G2-A (touching ball bumps at ±13) contradicts every original.

**Clothed front** (front own px; +11 after the shift), all level at y 579:

| Breast | Ball bump x | Nipple bump x | Ball bump x |
|---|---|---|---|
| Her right | 686 | **709** | 732 |
| Her left | 868 | **891** | 914 |

- Nipple bumps 22 × 19 px; ball bumps 12 × 10 px; gaps of about 6 px; never touching.
- The width ratio is 1.83, inside the originals' 1.5-2.1 and K5's "about 1.7".
- Ink arc, shadow and light top as in §5.4.

**Bare front:**
- Balls 4 px across at nipple x ± 11: (698, 579), (720, 579), (880, 579), (902, 579).
- At that spacing about 5 px of bar shows between the 7 px nipple and each ball. So **§5.2 is amended**: draw that segment as a 1.5 px polished-silver bar (#A3A1A8) with a 1 px dark lower edge (#140B0E at about 60 %).
- K5's "bar hidden in the nipple" was the lead's inference from the tenting, not the user's words.
- The 12 px offset between the clothed bumps and the bare balls goes into the rig notes.

**Profiles:** unchanged (§5.3). The near-ball bump is 12 px wide. The knob follows the herleft bust move (+14.5).

**Show the user** the K5 result (RULES §10.5), with the one alternative: bare balls at ±7, with the bar nearly hidden.

---

## 7. Risks and items for the user

1. **The profile bust moves down 14.5 px.** That goes against DECISIONS N2 ("the side views are the reference; report side-vs-OG conflicts"). The originals and the front put the nipple at 1.50-1.54 HH; the side view is at 1.46.
   - Tell the user that this is a side-view-against-originals conflict.
   - Only the level changes; the profile breast's shape and size are kept.
   - The fallback, raising the front 14 px instead, would take the front outside the originals.
2. **Buttocks.**
   - The back's buttock band gets 16-20 % shorter. The profile fold rises 89 px, the largest move.
   - This follows from the originals' crotch (3.29 HH, against the render's 3.46-3.48), and from the rule that front and back must share the thigh-gap apex.
   - Check roundness against the originals at matching scale. The fallback is the fold at 1128 (top of the window); the gap apex cannot move.
3. **No original shows the legs, the knee or the total height.** These rest on the three views agreeing (knee joint 1600-1614, calf, ankle). The figure is 6.88 HH, not the spec's render-derived 7.10.
4. **Logged residuals for a later silhouette pass** (not G1: they are widths or shapes, not the listed heights):
   - The front's waist is narrowest at 800 below the crown, against the back's 778, and it is 35-41 px wider.
   - The back's hips are 23-37 px wider than the front's at 1000-1400 below the crown, and its thighs 15-20 px wider.
   - The front's two calves differ: widest at 1775 (her right) and 1736 (her left).
   - After its field, the back's narrowest ankle sits 24 px low.
   - The back's fingertips are 15-20 px higher than the front's and the profile's. The arms stay rigid.
5. **The front shorts change a lot:**
   - the side seam rises 59-72 px, the hips 19 px, the fly drops 32 px, and the gusset rises 20 px;
   - the F-G1 table, the tan lines and the 18 px bands are all redone.

   The originals support the high side cut (0.20-0.28 HH). Show the user the result.
6. **de98bf99** carries an "AI-generated content" label but is listed as an original (R2). It is not used here. Ask the user whether it, and its duplicates eb06e4b5 and f95292aa, should stay on the originals list. spec §11 still recommends eb06e4b5 for the back.
7. **Documents to update** (lead): these are now superseded by §3.
   - taylor_spec.md §1: the canvas numbers, eye 0.54, crotch 3.48, knee, sole and the HH table;
   - RULES_V15 §0 G1 and G2, §4.1, §4.4 (L-G1 to L-G3), §4.5 (chest box to y 610), §5.2 (bar), §10.1-10.3.

   RULES §10.1 is reversed: measured from the crown, the profile bust is 14 px HIGH, not 16-20 px low.
8. **Dependency:** the herleft and herright outline `curves.json` (see 5.1).

---

## 8. Files

All in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/`.

| File | Contents |
|---|---|
| `G1_DECISION.md` | This file |
| `dec/G1_targets_decision.json` | Every target row: below crown, HH, h, common y, tolerance; per view: now, offset, planned move, own-y target |
| `dec/G1_decision_targets_crown_aligned.png` | Check sheet: v14 crown-aligned with the targets and the planned moves |
| `dec/my_checks.json` | My cross-check measurements: knee joints, hands, calf, ankles, silhouettes, gussets, panel D |
| `dec/sil.json` | Front and back silhouette and thigh-gap widths |
| `dec/crops/` | The crops I read: `knee_*_enh.png`, `*_cr.png` strips, `7570_D.png`, `05b4_standing.png`, `butt_originals.png`, `de98_label.png` |
| `dec/tools/` | `strip.py`, `sil.py`, `targets.py`, `sheet.py` |

Inputs used:
- the judges' files, in `judge1/` and `j2/`;
- the evidence jobs' files, in `orig/`, `views/` and `render/`;
- the frozen v14 clean inputs, in `fix15/inputs/`;
- the originals listed in DECISIONS R2.
