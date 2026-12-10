# RULES_J: tan lines and freckles for Taylor's turnaround (for the v15 pass), revision 2

Evidence for every rule is in `TAN_FRECKLES.md`, which uses the tags [V-web] (confirmed this session), [V-comic] (measured on the pages and confirmed), [S] (sourced but unverified) and [I] (inference). Revision 2 answers the critique of revision 1 point by point; see the changelog (J7).

## J0. Conventions

### What is applied now, and what waits for the user

| Class | Meaning |
|---|---|
| **NOW** | Applied in v15. The comic plus every user decision so far (spec 7-USER, DECISIONS B, C, H3, I, K), plus fixes that stay right whatever the user answers. |
| **HOLD Qn** | Waits for the user's answer to question Qn (J6). Until then the current art stays as it is for that item. |
| **R** | The real-skin version of a HOLD item. Applied only for the questions the user answers with "real". |

- If the user does not answer a question, its default is the comic/current option, never R.
- The research contradicts several earlier user decisions and the comic. Those go to the user as questions (J6), not silent overrides.
- **Upper body.** DECISIONS K1 records the user choosing the comic's T-shirt tan (variant A). The brief for this pass treats the upper-body canon as open: her canon text says the hard lines come from "a sports bra and denim shorts". So A stays applied (NOW), B and both-at-once (C) are fully specified in J3, and Q7 asks the user to confirm A once they have seen what each would really look like.

### Scale

1 HH = 320 px, crown to sole ≈ 2272 px for 170 cm. So 1 cm ≈ 13.4 px, 1 mm ≈ 1.34 px, 1 cm² ≈ 179 px².

### Density unit (as in the freckle tool)

The unit is **map dots per 50x50 px**: expected dots per 2500 px² before clothing hides any.

| Conversion | |
|---|---|
| Per 100 px² | map ÷ 25 |
| Per cm² | map × 0.0715 |
| Visible dots per 50x50 (the tool's 1x detector) | about 0.42 × map where map ≥ 60, about 0.55 × at 20-60, about 0.7 × below 20 |
| Clinical grades (freckles.md §6) | grade 1 "sparse" 0.3-2 per cm² = **4-28 map**; grade 2 2-6 per cm² = 28-84 map; grade 3 5-20 per cm² = 70-280 map |

### Reference coordinates

These are the current art's positions, for orientation only. Always place lines from the clothed garment of the same view, after the landmark check (J1.5).

| View | File | Positions |
|---|---|---|
| Front | `fix14/front/repose/work_b3.png` / `work_c6.png` (1696x2528) | V-collar point (800,520); sleeve lines y≈600-615; **crop-hem tan line across the lower breast y≈616-624; inframammary fold (ink) y≈632-653 (x 720-880)**; navel ≈870; waist line y≈981 at the hip outlines, ≈1006-1015 at the centre (beside and under the tuft); crotch ≈1170-1180; leg lines y≈1165-1180; bare sole y 2401 |
| Back | `fix14/back/bare_v14a.png` | sleeve lines y≈606-626; lower-back line level at y≈927-933, turning down to y≈985-996 at the hip outlines; hair tips y≈880-900; crescent tan lines (600-610,1095-1100)→(790,1225) on the image-left cheek and (1040,1100)→(870,1230) on the right; gluteal fold y≈1240-1250; cleft x≈830; bare sole y 2406 |
| Her right | `fix14/herright/bare_v14a.png` | sleeve line (745,577) at the back to (820,593) at the front; crop-hem line (980,625) at the breast to (820,665); waist line from (815,959) (its rear part is hidden by the forearm, x≈700-800) to (985,1040) at the front contour; leg line from the front thigh (965,1197) up to the outer-hip apex hidden behind the forearm (≈ x 740-800, y≈1100), then down the rear hem to ≈(660,1175); rear under-curve meets the thigh at ≈(690,1300); bare sole y 2381 |
| Her left | `fix13/herleft/bare_v13.png` (v14 unfinished: stage6 pending) | **The master profile.** Her right is her left mirrored, u = 1663 − x (DECISIONS A: "for herright, use herleft v14 mirrored"; herleft notes: "the master side view"). Her-right v14a was built from her-right v13, an exact mirror of her-left v13, so they agree now. |

**Never mirrored between the profiles:** the band-aid on her left knee (near knee in her-left only; no tan mark; no freckles on it), the logo on her left chest (her-left near side, clothed), the thick face lock on her right cheek (her-right near cheek), and the ahoge (arches toward the viewer in her-left, away in her-right) (spec §10).

### Colour tokens

All derived from the comic's measured tan/pale ratios [V-comic C3, C17], applied to the art's current tan. MED-type tokens are PALE × (tan/pale)^e per channel [I].

| Token | Lit | Shade | e | Used for |
|---|---|---|---|---|
| TAN | **#E3A088** (227,160,136) | **#B3715A** (179,113,90) | 1 | current art (comic p2 #E3A187; shade #B27355-#B47659) |
| PALE | **#F8CBB5** (248,203,181) | **#D4A48A** (212,164,138) | 0 | TAN ÷ (0.915, 0.787, 0.753) lit, ÷ (0.845, 0.690, 0.652) shade |
| PALE_FOLD (deepest folds) | ≈ #BF8B71 | | | PALE_SHADE × (0.90, 0.85, 0.82) |
| MED (R, Q1) | **#EFB9A1** (239,185,161) | **#C68D74** (198,141,116) | 0.4 (range 0.35-0.5: #F0BBA4-#EDB49D) | skin under the tee, variant A real |
| MED_HIGH (J3-C) | #E9AC94-#E6A68E | #BC7E66-#B87760 | 0.7-0.85 | tee zone outside the bra, both canons |
| MED_LOW (J3-C) | #F0BBA4-#EFB9A1 | #C89077-#C68D74 | 0.35-0.4 | bra zone, both canons |
| NEAR_TAN (J3-C) | #E5A48C-#E3A088 | #B6755E-#B3715A | 0.9-1.0 | lower breast and underband, both canons |
| LIGHT_TAN (R, lay-out step) | #EDB49D | #C3886F | 0.5 | the light side of a crisp lay-out step that riding softens (J2.5 R) |
| PALE_R (Q6 only) | **#F8C5B5** (248,197,181) | **#D49C8A** (212,156,138) | | PALE with G −6 / −8: hue at or just below the tan's (pinker), as real untanned skin |
| PALM / SOLE | local tan × **(1.05, 1.24, 1.28)** → #EEC6AE on TAN lit | #BC8C73 on TAN shade | | measured comic sole ratio (spec §9) [V-comic C18; I for palms] |

- **Pale per pixel:** pale = local tan ÷ ratio. The ratio is interpolated from the lit ratio to the shade ratio by where the local tan sits between TAN lit and TAN shade. This keeps every shading step. The same holds for every MED-type token.
- **Current pale is slightly yellow.** The art's covered skin measures #F7D2B7 (hue ≈25°), against PALE's ≈20° and TAN's ≈16°. Optionally pull G down 5-7 to PALE. (Pulling it further, to PALE_R, is Q6.)
- **Hue wording.** The comic's pale is lighter, less saturated and a touch **yellower** than the tan. DECISIONS C and spec 8b call covered skin "a little pinker"; that wording is wrong for the tokens and is replaced by the comic's wording here. Real untanned skin is relatively pinker and more see-through: that is Q6.

## J1. Global tan rules

1. **One base-tone map plus one shading pass.** The tan map only sets each pixel's base tone (TAN, PALE, or a MED-type token). Light, core shadow, reflected light and cast shadows are one pass laid over it. [I; V-comic C5] NOW.
2. **Shading crosses every line unbroken.** A core-shadow edge is one continuous curve across a tan line, and both tones switch to their shade token at the same place. Shadows are relatively deeper on tan, as in the comic:

   | | Shade ÷ lit |
   |---|---|
   | Pale | (0.855, 0.808, 0.762) |
   | Tan | (0.789, 0.706, 0.662) |

   - Never a highlight disc on pale skin.
   - Never shading that starts or stops at the line (DECISIONS C, H3). NOW.
3. **The edge.**
   - **Mode C (NOW; HOLD Q5):** one tone step, **2 px** wide (10-90 %, allowed 1.5-3), anti-aliased. This satisfies DECISIONS C ("crisp, natural 1-2 px"), spec 7 (1-3 px) and the comic (1.5-2.7 native px ≈ 2-3 px at turnaround [V-comic C4]).
     - No ink line, no dark, red or light rim, no glow.
     - No second parallel band, no three-tone stack (DECISIONS C).
     - The curve is smooth: no stair-steps over 1 px, no wobble or jog.
     - Mirror-symmetric left and right where the garment is (DECISIONS H3).
     - **Why crisp:** the canon text ("Hard tan lines", Canon_pack line 52) and the comic. Physically, crisp is right only for lines set while lying still: her shorts lay-outs, and the bra lines in variant B. The T-shirt lines of variant A can only come from riding, where they would be soft. So crisp tee lines are a style choice (Q5).
   - **Mode R (Q5 = soft):** each edge is an S-shaped ramp (steepest at the edge's usual position, long soft tails; tan-physiology §3.2), 10-90 % width per edge [I, tan-physiology §3.3]:

     | Edge | Ramp width | Where the ramp sits |
     |---|---|---|
     | Front denim waistband | 4-13 px | at the waistband (stays near-crisp) |
     | Back denim waistband | 20-55 px | sides at the band; centre back dips 27-67 px below it (J2.2) |
     | Front of the leg opening | 13-40 px | 13-40 px above the clothed hem, under the denim (J2.3) |
     | Back of the leg opening, lower buttock | 27-65 px | from the clothed hem upward, under the denim (J2.5) |
     | Sleeve | 13-40 px | under the sleeve; higher on the back and outer arm (J2.6) |
     | Front of the V-neck | 13-40 px | the V reaches 13-40 px below the collar point (J2.7) |
     | Back collar | 7-20 px | at the collar (under the hair) |
     | Crop hem | 40-130 px | at or under the hem (J2.8) |
     | Any line set lying still (shorts lay-outs; bra in B or C) | 2 px | crisp, as mode C |

     - With her canon lay-outs in these shorts, the shorts lines keep a crisp step and riding adds a soft ramp beyond it (J2.5 R). Every ramp is smooth along its length, with no stack of flat bands.
4. **No burn or friction marks.** No pink burn strip: it exists only for days after a garment shifts. No friction darkening. [S/I] NOW.
5. **Same line in every view (NOW; a blocker for v15).** Each line sits at the same body landmark in all four views, and each band width is picked once and reused.
   - **Check:** measure every landmark below as a height above the bare sole line, in every view. Tolerance **±8 px**; treat differences under about 15 px as measurement noise. Crown-to-sole heights differ (front 2385, back 2373, her right 2354, her left v13 2359 px), but the sleeve line agrees in raw height in all three measured views, so that difference is probably in the hair, not the body. Compare raw heights.
   - **Master:** for heights, the front and back views, which agree with each other; the profiles' pelvis and buttocks are the outlier (table). This reverses the critique's suggestion (profile as master), because the measurements put the profile 30-80 px low at three landmarks (four with the crop hem) while its sleeve line and side waist height agree. The lead decides. Fix the **clothed garments** (and, for the fold, the anatomy) first; the tan lines follow the garments. Her-left is the master profile and her-right its mirror, so a profile fix is made once.
   - **Current measurements** (this revision, `research/audit/tools/landmarks.py`; heights above the bare sole, raw px):

     | Landmark | Front | Back | Her right (profile) | Verdict |
     |---|---|---|---|---|
     | Sleeve line, outer arm | ≈1786-1801 | ≈1780-1800 | ≈1788-1806 | agree |
     | Crop-hem line at the front of the breast | ≈1777-1785 | under the hair | ≈1756 | ≈20-30 px lower in profile: check |
     | Waist line where it meets the hip outline (front, back) or at mid-depth (profile, x≈860-880) | ≈1419 | ≈1410-1421 (after the line turns down near the outline) | ≈1406-1412 | agree |
     | Waist line, centre back | – | ≈1477-1479: flat across the back, turning down ≈60 px within ≈60-80 px of each outline (the right projection of a line that descends around the side) | hidden by the forearm (visible end at x 815: ≈1422; the line steepens toward the rear contour, so it cannot be extrapolated) | cannot be checked in the profile; recheck when her-left v14 is finished |
     | Waist line, centre front | ≈1386-1395 (≈1391-1395 beside the tuft; a shallow 25-30 px dip below the side value) | – | ≈1341-1344 where it meets the front contour (≈65 px below its side value) | **profile ≈45-55 px lower** |
     | Leg line at the front of the thigh | ≈1222-1224 | – | ≈1184-1191 | **profile ≈30-40 px lower** |
     | Outer end of the crescent (back: where the line meets the hip outline; profile: the leg line's outer-hip apex) | – | ≈1306-1311 | apex hidden by the forearm | cannot be checked |
     | Gluteal fold (back: fold ink at the centre of each cheek; profile: where the rear under-curve meets the thigh) | (front crotch ≈1221-1231) | ≈1156-1166 | ≈1081-1086 | **profile ≈70-80 px lower** (anatomy, not a tan rule). From behind, the fold can sit a little below the front crotch (here ≈60 px, plausible); the profile's is ≈140 px (≈10 cm) below it. Report to the lead before painting the crescents. |
     | Underbust line (variant B underband top) | inframammary fold ink ≈1748-1769 | – | – | for B only |

6. **Contrast falls in shadow.** The tan/pale ratio is constant, so the absolute step is smaller in shadow. Do not boost it there. NOW.

## J2. Garment lines

**Rule for every garment in mode C:** the tan line is the clothed garment's edge, offset into the skin by the band width w. The pale side faces the garment. In the clothed image a pale band of width w shows beside the garment edge, with no tan gap (comic convention [V-comic C6], user rule 7-USER). NOW; the band itself is HOLD Q4.

**Mode R for the band (Q4 = real):** w = 0 at every edge. The tan reaches the garment edge, or under it where the edge moves, so no pale band peeks out in clothed views. Where each bare line then sits, and how soft it is (Q5), is given per garment.

### J2.1 Waistband, front (button fly included)

- **Position, all views (NOW):** w = **18 px** above the clothed waistband's top ink line (7-USER), from hip outline to hip outline.
  - It copies the waistband's own dip to the centre front, and stays level otherwise.
  - Same width at the hip outline: never a wedge or flare up the side (7-USER).
  - Front now: y≈981 at the hip outlines, ≈1006-1015 at the centre, about 120-135 px (9-10 cm) below the navel. That is a very low rise, which is canon.
  - The profile's centre-front waist sits ≈45-55 px lower than the front's (J1.5): settle the garment first (recommended: raise the profile's).
- **Button fly:** no line of its own (double denim). No V notch: the comic's button is closed. [I]
- **Pubic tuft:** drawn on top of the band, rising past it into the tan. Hair does not stop at a tan line (spec 7a, 7c).
- **Mode R:** w = 0. Near-crisp (4-13 px at most), because the front waistband sits firmly on the skin and her lay-outs set it lying still. [I]

### J2.2 Waistband, sides and lower back

- **Position (NOW):** w = **18 px** (comic lower back ≈ 21 px [C6]; current 17 px, fine). It continues the front band around the hips at the same width.
  - **Back view now:** level at y≈927-933 across the back, turning down within ≈60-80 px of each outline to y≈985-996 at the outline. The outline height agrees with the front and the profile (J1.5); keep it. The centre-back height cannot be checked in the profile (forearm): recheck on her-left v14.
  - The tanned lower back shows between the hair tips (y≈880-900) and the line.
- **Mode R:** w = 0 at the sides. At centre back the line dips **27-67 px (2-5 cm) below** the standing waistband in a soft shallow U (ramp 20-55 px; Q5), where the band gapes when she leans to the bars. [I] In the clothed back view the waistband hides this dip.

### J2.3 Leg openings, front

- **Position (NOW):** w = **18 px** below the clothed leg opening (7-USER).
  - It runs level under the cuff, then rises diagonally along the uncuffed inner opening to the crotch.
  - It is parallel to the opening, one smooth line.
  - The cuff flaps lie over the band, and the line never jogs around a cuff tip (DECISIONS C).
  - Front now: y≈1165-1180, meeting the crotch at ≈1175.
- **Mode R:** w = 0. The front hem rides up 1-3 cm on the bike onto strongly sunlit thigh, so the tan reaches past the standing hem. The bare line sits **13-40 px above** the clothed hem, hidden under the denim; a 13-40 px ramp if Q5 = soft, crisp if not. [I]

### J2.4 Leg openings, sides (profiles)

- **Position (NOW):** w = 18 px. One smooth line:
  1. From the front of the thigh at about crotch level.
  2. Rising to the outer hip under the cuff.
  3. Turning down and back along the rear hem, where it becomes the crescent's tan edge (J2.5).
- **No step, no vertical jog.** v13 her-left had one at the front of the thigh; her-right v14a is correct, and her-left v14 must be its mirror.
- **Mode R:** as J2.3 at the front of the thigh, as J2.5 at the back.

### J2.5 Rear crescent (back view, back of the profiles)

- **Position (NOW):** the band under each rear hem is **lens-shaped** (not an even band, not widest at the crotch) [V-comic C7, C16]:
  - 18 px where it continues the side band at the outer hip.
  - Widening to **20-24 px** at 40-65 % of the way from the outer hip to the crotch end [I: the standing-like side-back panel measures a maximum of 18-21 px; the bent-over panel 27-46 px is stretched by the pose].
  - Tapering to **10-12 px** at the crotch end, where it closes against the gluteal fold beside the cleft. (The comic's ends are 7-10 px; 10-12 px lets the band meet the 18 px inner-thigh band without a visible jump.)
  - **Mirror-symmetric** left and right (DECISIONS H3). No deliberate asymmetry.
  - Back now: (600-610,1095-1100)→(790,1225) and its mirror, current width 13-26 px, close to an even band.
- **Inner thigh and crotch (NOW):** on the inner (medial) thigh, hidden in every view except at the back-view crotch, the band widens smoothly from the crescent's 10-12 px to the front's 18 px. The small skin closure below the end of the cleft (DECISIONS E) lies under the shorts' crotch and is **PALE**, continuous with both crescents' inner ends.
- **Gluteal fold:** J-shaped, deepest and anatomically anchored on the inner half, fading to a crease toward the side [V-web]. The tan triangle between the line and the fold is tallest at the outer cheek (≈140 px now) and closes to zero at the inner end. Its height depends on the fold's position, which disagrees between views (J1.5).
- **Mode R** [I]:
  - w = 0: no pale band below the hem in the clothed image.
  - The bare lower buttock below the clothed hem is **TAN**, the same token as the backs of the thighs, with **no step at the gluteal fold**.
  - Above the hem, under the denim, the tan fades to PALE over **27-65 px** in an S-ramp, because the hem rides up when she sits (Q5 = soft).
  - With her canon lay-outs in these shorts: a crisp 2 px step sits at the clothed hem position, from TAN to LIGHT_TAN (#EDB49D / #C3886F), and the soft ramp continues from LIGHT_TAN to PALE over at least 30 px above it. One crisp step and one soft fade, never two flat bands.
  - If Q5 = crisp: one crisp TAN → PALE step at the clothed hem.

### J2.6 Sleeves (T-shirt tan, J3-A)

- **Position (NOW):** w = **11-14 px** below the bottom edge of the red sleeve trim (comic 11-17 [C6]; current 8-11 at the front, 11.5 in profile, optional).
  - A ring square to the upper-arm axis, following the hem.
  - In profile it is slightly higher at the back than the front (current 577 → 593).
  - Front and back views show it as a gentle downward arc.
- **Colour:** C: TAN below / PALE above. R: TAN below / MED above (Q1).
- **Mode R:** w = 0. The sleeve rides up 1-3 cm on the back and outer arm when she reaches for the bars, so in the bare image the ramp sits **13-40 px higher on the back and outer arm** than on the front and inner arm, where it is at or just under the clothed edge (0-13 px). Ramp 13-40 px if Q5 = soft. [I]

### J2.7 Neckline (V-collar)

- **Mode C (NOW):** w = **0**. The tan V meets the inner edge of the red collar trim directly, with no pale band [V-comic C19].
  - Bare front: the tan V's point sits exactly at the collar's V point (now ≈(800,520)).
  - Profiles: the line follows the collar's side edge over the shoulder at the base of the neck.
  - Back: the collar is hidden by the hair; if any shows, it is a shallow arc at the collar position.
- **Colour:** C: TAN inside the V, PALE outside. R: TAN / MED.
- **Mode R:** the front neckline gapes when she leans forward, so the tan V reaches **13-40 px below the collar point**, under the tee, slightly rounder and wider than the collar's V, with a 13-40 px ramp if Q5 = soft [S/I, tan-physiology §3.3]. Over the shoulders and at the back of the neck it stays at the collar edge with a 7-20 px ramp. The clothed image is unchanged (the tee hides the extra tan).

### J2.8 Crop hem: the lower breast and the back hem

- **Labels:** the crop hem crosses the bust at about mid-height (spec §4). Its tan line runs **across the lower breast** (front y≈616-624). The inframammary fold (the ink line under each breast) is lower, at y≈632-653 (x 720-880). The lowest 10-30 px of each breast, between the line and the fold, is TAN.
- **Position (NOW):** w = **8-11 px** below the lower edge of the red hem band, on the lower breast.
  - It **thins to 3-5 px between the breasts**, and may break for 10-20 px at the sternum (comic: intermittent, "faint at the centre" [C6], spec §4). Current: a continuous 8-10 px strip.
  - Below it: a tanned lower breast and midriff to the waistband band.
  - Profiles: the line runs from the front of the breast back and slightly down toward the back, where the tee hangs.
  - Back view: under the hair, nothing to draw.
- **Mode R:** no strip. The hem rides up when she reaches for the bars, so the tan reaches **at or under the hem**. The step is TAN → MED (Q1). If Q5 = soft, the ramp runs upward from the hem over 40-130 px, capped at about half the breast's height above the hem; if not, one crisp step at the hem.

### J2.9 Flip-flop straps (NOW)

- **The mark is exactly the strap's footprint**, measured from the clothed strap in the same view: same width, same path. In the clothed image the strap covers it with **no pale halo**.
- **Front view:** a pale **V** on top of each forefoot.
  - Its apex is in the first toe web, with a small pale spot on the facing sides of the big and second toes (the toe post).
  - Arm width = the drawn strap width (current ≈13-16 px; real straps 1-2 cm [S]).
  - True arm length is 95-130 px (7-10 cm) to the sole edge on both sides near the ball of the foot; in the front view the arms are foreshortened, so take the length from the clothed strap.
  - Edge 2-3 px.
  - Toes and the rest of the top of the foot are TAN to the tips. [S/I]
- **Profiles:** the near strap arm's footprint, a pale diagonal stripe from the toe web up over the side of the instep down to the sole edge near the ball. The far foot shows its strap only where visible.
- **Back view:** nothing on top of the foot.
- The comic shows tan right up to the strap [V-comic C18], so w = 0 in both modes.

### J2.10 Soles and heels (NOW; one rule, replacing the two in spec §9)

Soles and the underside of the heel are pale in both modes: palmoplantar skin barely tans [V-web]. Colour: local tan × (1.05, 1.24, 1.28), the measured comic sole ratio (lit ≈#EEC6AE, shade ≈#BC8C73 on TAN; spec §9's (238,195,167) is close).
- **Near foot in profile (both profiles show its outer, lateral side):** a band **8-12 px** tall (≈10-12 % of the foot height) along the bottom contour, with a 2-3 px edge. It thins to a 2-4 px rim under the toes and wraps up the back of the heel as a cap **30-40 % of the heel height**.
- **Far foot in profile (its inner, medial side shows):** the same band, widening under the lifted arch to cover the arch's underside.
- **Back view:** a pale heel cap about 14 px tall at the centre, tapering to nothing at the sides (spec §9).
- **Front view:** not visible.
- No ink line on the band edge.

### J2.11 Hands (NOW)

**Fully TAN**, backs of the hands and fingers alike, with no glove tan (DECISIONS I, user decision, given). Clothed images are unchanged.
- **Palms**, where they show (back view, H2: the little-finger edge, part of the palm and the fingertip pads): local tan × (1.05, 1.24, 1.28), the sole ratio [V-comic C18; I]. Full strength at the palm centre and the fingertip pads, with a soft 6-10 px transition along the side of the hand (the ridge along the little-finger edge), never a glove-shaped edge. This is lighter than DECISIONS I's "a little lighter"; it matches the user's pale soles.
- Physically consistent if she does her deliberate tanning without gloves. [I]

### J2.12 Band-aid (her left knee, K3; NOW)

- It stays on in the bare images. It is not clothing, so no tan mark shows. No freckles are drawn on it (mask it).
- If an image ever shows the knee without it: a slightly lighter rounded rectangle of the strip's exact outline, crisp 1-2 px, at **20-30 %** of the pale/tan step. A clearly pale patch needs weeks of wear while the tan was building. [S/I]

### J2.13 Visor and face (NOW)

- **No tan line on the face or forehead** in either mode. Most UV is diffuse sky light, which a visor does not block. [S/I]
- The visor's crisp cast **shadow** (#B76A4C, spec §3) is lighting, not tan. Draw it only in the clothed images.
- The face and face freckles are canon and out of scope.

### J2.14 Do not draw

- Glove tan.
- Sock line.
- Helmet-strap lines.
- Bra lines in variant A (she wears no bra under the tee: K5 shows nipple piercings tenting it).
- Sunbed pressure spots.
- A pale crease line in the gluteal fold.
- **In mode C:** any tan line that does not correspond to a garment edge in the clothed image of the same view. (Mode R moves some lines off the clothed edge on purpose: J2.2, J2.3, J2.5-J2.8.)

## J3. Upper body: three variants

DECISIONS K1 records the user choosing **A**, which is applied now. The brief keeps the question open, so B and C are specified in full and Q7 asks the user to confirm.

### J3-A. T-shirt tan (the comic's; current; NOW)

**Covered zone** (the clothed tee's shape):
- Shoulders.
- Upper arms above the sleeve lines.
- Armpits.
- Chest: both breasts **above the crop-hem tan line** (front y≈616-624). The lowest 10-30 px of each breast, below that line, is TAN.
- Sides of the ribcage up to the hem line.
- The upper back down to the tee's back hem. In the back view that hem is under the hair, so the visible shoulders outside the hair are covered skin.

**Bare zone (TAN):**
- Neck and the V inside the collar.
- Arms below the sleeve lines.
- The lower breast below the hem line, the midriff, and the lower back down to the waistband band.

**In every variant:** the areolae, nipples and the K5 nipple piercings keep their own colour and carry no freckles.

**Mode C:** the covered zone is PALE, the same tone as under the denim (current). The comic measures the band under the sleeve trim at the same pale as the shorts band [V-comic C3].

**Mode R (Q1):** the covered zone is **MED** (#EFB9A1 / #C68D74). Only the denim zone stays PALE. [V-web: a white tee passes about 1/5 of UV dry and about 1/3 wet; I: daily Texas exposure gives a partial tan.]
- The sleeve band and the strip under the crop hem in the clothed images become MED too (if Q4 keeps them).
- Optional variation inside the MED zone, smooth, no new edges:
  - Shoulder tops (up-facing, stretched, sweaty) about 10 % closer to TAN.
  - The upper back **under her hair** gets less sun: no shift toward TAN there, and up to 10 % closer to PALE where the hair lies [I].
  - Chest sides and armpits about 10 % closer to PALE.
- Result: a two-step farmer's tan, deep to medium at the tee and deep to pale at the denim. Edges per Q5.

### J3-B. Sports-bra tan, racerback (her canon text)

**Why racerback:**
1. It is the standard high-support sports-bra cut and the shape people mean by a "sports-bra tan". [S]
2. It stays on the shoulders when her arms reach forward to the handlebars or up over her head lying face down.
3. Its front scoop sits below her V-collar point and its straps run inside the tee's shoulders, so the tee hides it in clothed views, except at the lower breast.
4. It leaves the shoulder blades tanned, which suits "hours horizontal" lay-outs.

**Alternatives:**
- X-back: two 13-27 px stripes crossing between the shoulder blades.
- Scoop U-back: two 27-53 px straps into a U at mid-back.
- Plain straps: two 20-33 px parallel stripes.

**Shapes** (crisp 2 px; PALE tokens; she tans lying still [S/I]):

| Part | Spec |
|---|---|
| Front scoop | Lowest point **70-100 px below the throat notch**. It must stay **≥ 20 px below the V-collar point**, so the V shows only tan (comic). Upper chest above it TAN. |
| Straps (front) | **33-45 px wide**. They leave the scoop's upper corners and pass over the shoulders with their inner edge **30-60 px out from the side of the neck**. The shoulder caps outside them are TAN. |
| Armholes | Cut in: the side edge runs from the strap down to the band **25-40 px in front of the armpit fold**, so the outer upper chest beside the armpit is TAN. |
| Cups | The whole breast PALE. The areolae and nipples keep their own colour. |
| Underband | PALE, **45-60 px tall** (3.4-4.5 cm). Its **top edge is on the inframammary fold** (front ink y≈632-653; not the crop-hem tan line at y≈616-624), **level all round**. At the back, just below the lower tips of the shoulder blades. Level in profile. |
| Back | The straps run from beside the neck down and inward and meet at the spine at about **mid-shoulder-blade height**. One central panel **55-90 px wide** (4-7 cm) runs straight down the spine to the underband. Shoulder blades and the upper back outside the Y are TAN. |
| Profile | A strap stripe from the top of the shoulder near the neck curving down and back to the spine. The cup and a side panel from the armpit straight down to the band are PALE. The arm is TAN all the way to the shoulder (no sleeve line). |

**Consequences B has for the clothed images** (both contradict the comic, which is why the comic implies A):
- The pale band under each sleeve trim disappears: the arm is tan right up to the trim.
- The strip under the crop hem becomes the whole bare lower breast plus the underband: about **60-90 px of PALE** below the hem at the front, and the same under the hem in profile.

**Freckles in B (R only, Q3):** outside the bra on the shoulders and back, 1.4 L (lay-outs face down); none under the bra [I, freckles.md §7].

### J3-C. Both at once: rides in the tee daily and lays out in a sports bra and shorts

What her canon text describes literally [I; tan-physiology §7 Option C; garment-tan-shapes §4.3, §9.3]. Riding happens in the tee with no bra (K5); lay-outs happen in the racerback bra (J3-B shapes) and the shorts.

| Zone | Sun it gets | Token (lit / shade) |
|---|---|---|
| Neck, V, arms below the sleeve, midriff, lower back | riding and lay-outs | TAN |
| Tee zone outside the bra: shoulder caps, upper chest above the scoop, shoulder blades and upper back outside the racerback, upper arms above the sleeve | lay-outs bare, riding through the tee | MED_HIGH #E9AC94-#E6A68E / #BC7E66-#B87760 (e 0.7-0.85) |
| Bra zone above the crop hem: the cups' upper part, straps, the back panel | riding through the tee only | MED_LOW #F0BBA4-#EFB9A1 / #C89077-#C68D74 (e 0.35-0.4) |
| Lower breast below the crop hem, and the underband | riding bare, covered at lay-outs | NEAR_TAN #E5A48C-#E3A088 / #B6755E-#B3715A (e 0.9-1.0) |
| Denim zone | none | PALE |

**Edges:**
- Crisp (2 px) only for lines set lying still: the bra's outline (scoop, strap edges, armholes, racerback) and the shorts lines.
- Every step that comes from riding is a soft gradient of **at least 30 px** (sleeve TAN → MED_HIGH; V-neck; crop hem NEAR_TAN → MED_LOW across the breast). So no three-tone stacks: where the crop hem crosses the cups, the riding step is soft and the crisp bra edge stands alone.
- The underband's lower edge falls between NEAR_TAN and TAN, a step of a few RGB: draw it as that faint crisp step or leave it out.
- Back of the legs: one crisp lay-out step at the hem (TAN → LIGHT_TAN) plus a soft ≥ 30 px fade to PALE above it (J2.5 R). Hidden under the denim in clothed views.
- Clothed images: no pale band at the sleeve (TAN meets MED_HIGH under the trim); if Q4 keeps bands, each band takes the tone of the zone it belongs to (MED_HIGH at the sleeve, MED_LOW at the crop hem, PALE at the shorts).

## J4. Freckles

### J4.1 Dot rules (all modes)

The shared tool `fix14/freckles/freckles14.py` (v14b) already does every row marked **tool**. Rows marked **new** need a tool change or a post pass.

| Property | Rule | |
|---|---|---|
| Size | Stamp lognormal, median **2.05 px**, sigma_log 0.28, clipped 1.25-3.6 px; visible median about 2.0-2.3 px. Real ephelides are 1-2 mm = 1.3-2.7 px [S]; comic about 2.0 px [V-comic C12]. Nothing over 4 px is a freckle (it reads as a mole). | tool |
| Shape | Irregular blobs, aspect median 1.2 (p90 1.7), soft edge, mixed sizes, some touching pairs and triples (touching share 0.08-0.50). | tool |
| Spacing | Poisson-like on a smooth, noise-warped density map (inhomogeneous NN index 0.75-1.15). Large-scale patchiness ±30 % at about 40-60 px. Never a grid, row, arc or band. No cluster centred within 4 px of a line. No dots on ink, and none within 3 px of the gluteal fold. | tool |
| **Outlines** | No dots in the blue-grey rim-light band (about 6-10 px inside the silhouette, spec §2) (**tool**). Within 25 px of a silhouette, cap the map density at the face-on value just inside that zone, and flatten the dots there (aspect 1.5-2.5, long axis along the outline), so a surface turning away never piles dots into a dotted arc (DECISIONS B). Her-right v14a's butt field hugs the rear outline: fix. | **new** |
| Colour | A multiply on the local skin, so dots take the skin's hue and the form shading. Dark (0.745, 0.669, 0.622) / typical (0.867, 0.826, 0.802) / faint (0.937, 0.918, 0.904), mixed 0.22 / 0.40 / 0.38 (shoulders 0.12 / 0.48 / 0.40). | tool |
| On TAN | The same multiply at log strength **0.9**: about 0.77-0.86 of the pale contrast [V-comic C13]. **Never 40-60 %**: spec §8 is wrong there. | tool |
| On covered skin | Contrast × **0.65** (fainter) [V-comic C11], reached through a ramp, never a switch: contrast goes from 1.0 to 0.65 over 30-40 px, centred about 15 px above the clothed hem on the covered side, the ramp's centre line noise-warped (±8 px at a 40-60 px scale). Only with Q2 = (b). | **new**, HOLD Q2 |
| Example cores | On PALE lit: typical #D7A891, dark #B98870. On TAN lit: typical #C88770, dark #AE6F59. On MED lit (R): typical #D19A83. Grey-brown, never orange or black. | tool |
| Moles (R only) | Round, uniform, crisp-edged, **3-5 px**, multiply ≈ (0.62, 0.56, 0.54) → #9A7262 on PALE lit. | new |
| Faint covered-skin spots (R only) | 1-2 per cheek, **3-4 px**, soft, warm, contrast 0.10-0.15, exempt from the tool's tidy (lone-speck) pass. No 1.5-2.5 px specks: they read as dust or pepper (DECISIONS B). | new |
| Sparse zones (R) | Below 15 map, render either nothing or loose clusters of 3-6 dots (cluster about 8-15 px across), placed by the density, never evenly spaced single specks. | new |
| Face | Canon, untouched (smaller, darker, redder dots; separate rule). | – |
| Images | One layer from the bare image, multiplied into both bare and clothed. The garments hide part of it and cut dots at hems. Freckles are applied LAST (DECISIONS B). | tool |

### J4.2 Mode C (canon)

**What C does, plainly** (say this in Q2 and Q3): almost every body freckle in C sits on skin that C's own tan map paints as unexposed (the pale shoulders under the tee, the pale crescent, the denim-covered cheek), and every well-exposed site (forearms, upper arms below the sleeve, thighs, shins, lower back) has none. That is the inverse of real skin.

**NOW (right under every answer to Q2; Q2 = (c) replaces them all with J4.3):**

1. **C1. Bare inner end** [V-comic C10]: the inner third of each crescent toward the crotch and cleft is at most **0.25 ×** crescent density, and the last **20 px** at the crotch end is empty. The tool's back map has a "lower inner peak near the cleft end" lobe at (773,1210) and (889,1210), weight 0.65: remove it, or drop it to weight ≤ 0.15 and move it outward. This also obeys DECISIONS B, "thins toward the cleft".
2. **C4. Freckles on the tan at the side of the buttock** [V-comic p1 side-back: 102 of 118 dots on tan; calibration "3401 side-back, tan" 15.3 visible]: on the tan below the leg line, from the outer hip back to the rear contour, a floor of **22-30 map** from the line out to about **50 px**, fading to 0 by about **65 px**, densest toward the outer and upper side. Where the crescent's own fade onto the tan is higher near the line, keep the higher value. This is what the profiles show. Use the same body map in the back view, where it appears in the outer half of each tan triangle near the hip outline (the inner half keeps the faster fade of the table below), so the views agree.
3. **C5. Outlines:** the J4.1 outline rule (cap within 25 px of a silhouette, flattened dots).
4. **Shoulders:** a light dusting, peak **10** map, floor 1.2 (visible mean ≤ 12, window ≤ 25), centred on the shoulder tops and upper back. It carries across the sleeve line onto the back and outer upper arm, fainter on tan, and **fades to 0 about 60-80 px below the sleeve line**. Nothing on the forearm. Front: apply the tool last.
5. **Band-aid:** masked; no dots on it (her-left).

**Zone densities** (map /50²):

| Zone | (a) v14 with the NOW fixes (default) | (b) comic pattern, HOLD Q2 |
|---|---|---|
| Crescent (lower and outer curve, the visible pale band) | **78-85** (visible 28-45) | 78-85, densest mid-crescent (C2) |
| Mid-cheek (covered) | ≈44 | **10-15** (C3) |
| Top of the buttock | **6-10** (visible 3-9) | 6-10 |
| Back view, tan 0-34 px below the crescent line, inner half | ≈45 now (visible 12-25) | mean ≈17-22 (visible ≈10-15) (C2) |
| Back view, tan more than 40 px below the line, inner half | ≤ 5 | ≤ 4 (≤ 0.05 ×) |
| Tan below the leg line at the outer hip and rear (profiles; outer half of the back-view tan triangles) | at least **22-30 to ≈50 px, 0 by ≈65 px** (C4) | same |
| Inner third / last 20 px at the crotch end | ≤ 0.25 × / empty (C1) | same |
| Gluteal fold | the field stops before it | same |
| Shoulders | as item 4 | same |
| Elsewhere | nothing: belly, chest, forearms, thighs, knees, shins, feet, lower back [V-comic C8] | same |

**HOLD Q2 = (b), the comic's own pattern:**

- **Warning for Q2:** (b) puts a dense band on the lower buttock under a sparse cheek. That is the look the user complained about ("they lay on her lower buttocks but not the rest of it"). It is shown to the user as an option, never applied by default.
- **C2. Densest mid-crescent, not at the hem** [V-comic C9]:
  - Across the crescent the density rises from about **0.7 ×** at the hem [V-comic, **disputed**: comic-originals §2.2 gives ≈0.8 ×, the og_check C9 re-measure 0.2-0.5 ×] to **1.0 ×** in its middle, and dips to about **0.55 ×** in the last 5-7 px before the tan line.
  - **Monotone rule:** the hem value is never below the covered density just above the hem. A density trough along the (invisible) hem in the bare image is a stencil (DECISIONS B).
  - On the tan: **0.5 × at the line, halving every 12 px, ≤ 0.05 × by 40 px.** Mean over 0-34 px ≈ 0.22-0.27 × ≈ 17-22 map ≈ 10-15 visible. Set the tool's ACCEPT `tan_near` for (b) to **10-20 visible** (it is 12-25 now, which this profile would fail at its low end).
  - Hem `hugging_ratio` ≤ 1.0 (her-right v14a measures 1.58: legal under the tool's ≤ 1.8, but denser at the hem than the comic).
- **C3. Covered skin like the comic's** [V-comic C11]: about 1/7-1/10 of the crescent density, **10-15 map**, with fainter dots (the J4.1 contrast ramp), denser toward the outer side. Top 6-10. Still a field over the whole cheek, as DECISIONS B asks.

### J4.3 Mode R (real skin; only after Q2 and Q3)

**Principle** [V-web 5.1, 5.2, 2.2; I]: freckle density follows each spot's cumulative sun dose, and the freckled area is the tanned area. Skin always under denim has no sun freckles, only one or two faint spots and perhaps a mole.

**Exposure order on her** [V-web 6.1; I]: forearms ≈ fronts of the thighs ≈ upper arms below the sleeve > lower back > shins, tops of the feet > backs of the thighs ≈ lower buttock > midriff > under the tee > under denim (≈ 0). Her hair shades the nape and upper back; gloves cover the backs of her hands while riding (TAN_FRECKLES §6.3).

**One level knob, L** = density on the tanned lower buttock. Presets:

| Preset | L | Result |
|---|---|---|
| **Scattered** (her canon: "scattered on shoulders/hips/thighs"; canon checklist "not all-over spray") | **16** | The densest zones (× 1.6) reach ≈26 map ≈ 1.8 per cm², the top of clinical grade 1 ("sparse"). The butt carries 16 map (≈11 visible per 50x50), about a third of the comic's crescent. |
| **Dense** (flagged: breaks the canon checklist "not all-over spray") | 70 | The tanned lower buttock as dense as the comic's crescent; physics then puts as many or more on every more-exposed area (limbs at the 100 cap, grade 2-3). Only if the user asks for it after seeing this. |

Cap any zone at **100** map.

**Zone map (× L):**

| Zone | × L | At L=16 | At L=70 |
|---|---|---|---|
| Tanned lower buttock between the tan line and the fold, outer 2/3 | 1.0 | 16 | 70 |
| Same, inner third toward the cleft | 0.35 | 6 | 25 |
| Same, last 20 px at the crotch end | 0 | 0 | 0 |
| Backs of the thighs, first 30 px below the fold | 0.9 | 14 | 63 |
| Backs of the thighs, outer half | 1.1 | 18 | 77 |
| Backs of the thighs, inner half | 0.8 | 13 | 56 |
| Back-of-knee crease (±10 px) | 0.2 | 3 | 14 |
| Calves | 0.9 | 14 | 63 |
| Outer hip and side of the thigh below the cuff (tan) | 1.2 | 19 | 84 |
| Fronts of the thighs | 1.6 | 26 | 100 (cap) |
| Inner thighs, upper third | 0.4 | 6 | 28 |
| Knees, shins, tops of the feet | 1.3 | 21 | 91 |
| Toes | 0.8 | 13 | 56 |
| Strap mark, soles, palms, band-aid | 0 | 0 | 0 |
| Lower-back band (bare), below the hair tips | 1.4 | 22 | 98 |
| Lower-back band under the hair tips (fade over 20-40 px) [I] | 1.4 → 0.7 | 22 → 11 | 98 → 49 |
| Bare flanks above the waistband ("hips") | 1.0 | 16 | 70 |
| Midriff | 0.7 | 11 | 49 |
| Bare lower breast below the crop hem | 0.4 | 6 | 28 |
| V of the chest | 0.9 | 14 | 63 |
| Nape and upper back under the long hair [I] | 0.2-0.3 | 3-5 | 14-21 |
| Upper arm below the sleeve, back and outer | 1.4 | 22 | 98 |
| Upper arm below the sleeve, front and inner | 0.5 | 8 | 35 |
| Forearm, back and outer | 1.6 | 26 | 100 (cap) |
| Forearm, inner | 0.5 | 8 | 35 |
| Backs of the hands and fingers (as tanned as the forearms, DECISIONS I) [I] | 1.4 | 22 | 98 |
| Under the tee: shoulder tops, upper arm above the sleeve | 0.4 | 6 | 28 |
| Under the tee: chest and breasts | 0.15 | 2 | 10 |
| Under the tee: sides and armpits | 0.05 | 1 | 4 |
| Under denim: whole upper buttock, hips, groin (incl. the visible pale bands) | spots only | see below | see below |

- Zones under 15 map follow the J4.1 sparse-zone rule (nothing or loose clusters).
- Backs of the hands: if the user wants freckles only where her canon lists them (shoulders, hips, thighs), set them to 0 instead.

**Transitions at every tan line (R)** [I, freckles.md §3]:
- The ramp comes from the edge's movement (the skin near a moving hem is uncovered only part of the time) plus tan saturation; it is not caused by "freckles needing a stronger dose" (TAN_FRECKLES 5.7).
- Density is multiplied by g(d) = 1 / (1 + exp(−(d − W/2) / (W/4.4))), where d is the distance in px from the tan edge's 50 % point **into the tanned side**, and W is the freckle ramp width. g = 0.10 at the line, 0.5 at W/2, 0.9 at W; about 0.01 at W/2 into the pale side.
- **W per edge** (the freckle ramp and the tan ramp come from the same movement, so they match):

  | Edge | W if Q5 = crisp, or any line set lying still | W if Q5 = soft |
  |---|---|---|
  | Front waistband, bra lines | 7-14 px | 7-14 px |
  | Sleeve, front leg opening, front V-neck | 7-14 px | 25 px |
  | Back waistband | 7-14 px | 35 px |
  | Back leg opening, lower buttock | 7-14 px | 45 px |
  | Crop hem | 7-14 px | 80 px |

- At tee lines (TAN → MED) the field ramps down to the under-tee value, not to zero.
- Apart from this one ramp, no density step or band runs parallel to any line, and density never jumps at the gluteal fold except inside its 10 px crease (0 within 3 px, × 0.5 within 10 px).

**Spots on covered skin** (per buttock):
- **1-2 soft, warm, faint spots** of 3-4 px (contrast 0.10-0.15) plus **0-1 mole** (3-5 px). Exempt from the tool's tidy pass.
- Randomly placed, not within 15 px of the cleft, a hem or a tan line, and different on the two cheeks (not mirrored).
- The front hip and groin area under the denim: 0-1 spot, 0-1 mole.

**What R looks like in the back view** (with the 7-USER pale band kept):
- The pale shorts shape and the pale crescent band are clean, with one or two faint spots and maybe a mole.
- The freckles start a little below the tan line on the tanned lower-outer buttock.
- They run down over the gluteal fold onto the backs of the thighs as one continuous field, lighter at the inner thigh.
- The clothed crescent shows only a few strays near its lower edge. The freckles sit on the tan below it.

**R variant without the rear pale band** (Q4 = real): the freckled tan reaches up to the hem, so the clothed back view looks close to the comic's side-back panel: freckles right under the hem, on tanned skin.

### J4.4 Buttocks, side by side

| | (a) v14 + NOW | (b) comic pattern | (c) R |
|---|---|---|---|
| Where the dense part is | Pale crescent under the hem, lower and outer curve | Pale crescent, peak mid-crescent | Tanned lower-outer buttock and the backs of the thighs |
| Upper buttock under the denim | Field thinning from ≈44 to 6-10 | 10-15, fainter dots | 1-2 faint spots plus 0-1 mole per cheek |
| Across the tan line | From pale onto tan, ≈45 map near the line, gone by ≈40 px; 22-30 to ≈50 px at the outer hip | From pale onto tan, halving every 12 px; same outer-hip cloud | From tan toward pale, thinning over the last W px of tan; only strays on pale |
| Gluteal fold | Field stops before it | Field stops before it | Field continues across it (thin only in the 10 px crease) |
| Backs of the thighs | None | None | Continuous with the buttock field |
| Inner third and cleft end | ≤ 0.25 ×; last 20 px empty | same | 0.35 ×; last 20 px empty |
| Real skin? | No: freckles on skin that gets no sun, and an island that stops at the fold | No, and it is the look the user complained about | Yes for where the freckles are; the tan edge follows Q5 |

## J5. Audit: current art against these rules

Files: v13 = `fix13/<view>/{clothed,bare}_v13.png`. v14 = `fix14/back/*_v14a.png`, `fix14/herright/*_v14a.png`, `fix14/front/repose/work_c6.png` / `work_b3.png` (no body freckles yet). Her-left has no finished v14; its v13 is shown. Measurements: `research/audit/tools/bands.py`, `prof.py`, `grid.py`, `landmarks.py` (J1.5), and the overlays `research/audit/grid_*.png`, `cls_*.png`.

**Tan lines**

| # | Item | Now (v13 → v14) | Change needed (NOW) | If R is chosen |
|---|---|---|---|---|
| 1 | Edge | v13: patchy, stair-steps, sticker look. v14: one smooth crisp step about 2 px. | None; keep v14's. | Soft ramps per J1.3 (Q5). |
| 2 | Colours | Tan lit #E3A088, shade #B3715A. Covered pale lit #F7D2B7 (back), front chest #EBC2A6. | Optional: G of PALE −5..−7 (target #F8CBB5 lit, #D4A48A shade). | Tee zone → MED (Q1); pale → PALE_R (Q6). |
| 3 | Shading across lines | v13: flat pale panels and highlight discs on the butt. v14a: soft continuous form. | None; keep v14. | Same. |
| 4 | Waist band, front | v14: 17 px band, small centre dip (≈25-30 px), tuft on top. | Width fine (18 ± 2 px). **The profile's centre-front waist is ≈45-55 px lower than the front's (J1.5): settle the garment (recommended: raise the profile's).** | Band 0 (Q4); near-crisp. |
| 5 | Waist band, lower back | v14a: 17 px, level across the back at y≈927-933, turning down near the outlines to y≈985-996. | None: the height at the hip outlines agrees with the front and profile (J1.5). Optional width 18-21 px. | 0 px at the sides; soft 27-67 px dip at centre back in bare. |
| 6 | Leg openings, front | v14: 16-17 px band, level under the cuffs, rising to the crotch; no jog. | Width fine. The profile's front-thigh leg line is ≈30-40 px lower: settle with the profile (J1.5). | Band 0; bare line 13-40 px above the hem, under the denim. |
| 7 | Leg line, profiles | v13 her-left: **vertical jog / step** at the front of the thigh. Her-right v14a: smooth. | Her-left v14 = her-right mirrored (her-left is the master; DECISIONS A). Verify no jog. | Same geometry, w = 0. |
| 8 | Rear crescent | v14a: 13-26 px, close to an even band along the diagonal. | **Lens-shaped**: 18 px at the outer hip, **20-24 px** at 40-65 % of the span, **10-12 px** at the crotch end, mirror-symmetric (J2.5). Crotch closure PALE; medial band 10-12 → 18 px. | No pale band; TAN to the hem, soft ramp above it (J2.5 R). |
| 9 | Sleeves | v14: band 8-11 px at the front, 11.5 in profile; ring at about 1/3 of shoulder-to-elbow. | Optional: 11-14 px. | MED above; band 0; ramp 13-40 px higher on the back and outer arm. |
| 10 | V-collar | v14: tan V meets the collar, no band. | None. | V reaches 13-40 px below the collar point, soft; MED outside. |
| 11 | Lower-breast strip | v14: continuous 8-10 px strip under the hem, including between the breasts. | Thin to 3-5 px between the breasts (break allowed for 10-20 px). | No strip; TAN → MED at or under the hem. |
| 12 | Tee-covered skin (bare) | Same PALE as the denim zone (all views). | None in C. | → MED (Q1). |
| 13 | Hands (bare) | v13: glove-pale hands. v14 front, back, her-right: fully tan, palms lighter. | Her-left v14 must match. Back-view palms at the sole ratio with a soft 6-10 px side transition (J2.11). | Same. |
| 14 | Flip-flop marks | v14: pale V, 13-16 px arms, apex in the toe web, toes tan; side stripe; no mark on top in the back view. | Make each mark exactly the clothed strap's footprint (no halo in clothed images); the side stripe reaches the sole edge near the ball, not the heel. | Same. |
| 15 | Soles and heels | v14: pale sole band and heel cap. | Apply the one rule of J2.10 (near foot 8-12 px band with a 2-3 px edge, heel cap 30-40 % of heel height, arch only on the far foot). | Same. |
| 16 | Band-aid | On in the bare images; no mark. | Mask it from the freckle layer. | Same. |
| 17 | Visor, forehead | No line in the bare images; bangs cover the forehead. | None. | Same. |
| 18 | Cross-view landmarks | No check existed. | **J1.5 table: the profiles' pelvis sits low against the front and back (centre-front waist ≈45-55 px, front-thigh leg line ≈30-40 px, gluteal fold ≈70-80 px); sleeve line and side waist height agree; centre back and the crescent's outer end cannot be checked in the profile (forearm).** Fix the garments (and report the fold to the lead) before painting. | Same. |

**Freckles**

| # | Item | Now (v13 → v14) | Change needed (NOW) | Under Q2/Q3 |
|---|---|---|---|---|
| 19 | Butt: crescent density | v13: sparse dark specks (spec §8 was 10-26x too sparse). v14a: crescent map ≈81, visible ≈33. | None. | (b): peak mid-crescent, hem 0.7 ×. (c): crescent → strays only; the dense part moves onto the tan below. |
| 20 | Butt: inner end, cleft | v14a: dense lobe near the cleft end on both cheeks (lobes at (773,1210), (889,1210), weight 0.65). | **C1**: inner third ≤ 0.25 ×, last 20 px empty. | Same in (b); 0.35 × in (c). |
| 21 | Butt: profiles, tan below the leg line | v14a: a little on the tan right below the line only. | **C4**: 22-30 map out to ≈50 px, 0 by ≈65 px, outer side. Same map in the back view's outer tan. | (c): per the J4.3 table. |
| 22 | Butt: outline crowding | Her-right v14a: the field hugs the rear outline. | **C5**: cap within 25 px of the silhouette; flatten dots there. | Same. |
| 23 | Butt: hem hugging | Her-right v14a hem hugging_ratio 1.58 (denser at the hem). | HOLD Q2. | (b): ≤ 1.0, peak mid-crescent. (c): moot. |
| 24 | Butt: covered mid and top | v14: mid ≈44 map, top ≈8; field over the whole cheek. | HOLD Q2. | (b): mid 10-15, contrast ramp to 0.65, denser outward. (c): 1-2 faint spots plus 0-1 mole per cheek. |
| 25 | Butt: onto the tan, thighs | v14: tan_near ≈45 map, tan_far ≈3; stops before the fold; backs of the thighs clean. | None beyond C4. | (b): halving every 12 px. (c): continues across the fold down the backs of the thighs. |
| 26 | Dot look | v14: median 2.05 px stamp, multiply colours, tan strength 0.9. | None. | Add moles and faint 3-4 px spots; sparse zones as clusters. |
| 27 | Shoulders and upper arms | v13: dotted arcs along outlines. v14 tool: light dusting peak 10; back and her-right have it, front not yet. | Front: apply the tool last. Extent: 0 by 60-80 px below the sleeve line. | (Q3) under the tee 0.4 L; more below the sleeve on the back and outer arm (1.4 L); forearms 1.6 L. |
| 28 | Hips, thighs, arms, lower back, shins | None in any view. | None (comic C8). | Per the J4.3 table (Q3). |

**Spec text errors**

| Spec section | Says | Correct to |
|---|---|---|
| §7 / 7-USER | pale (243,204,172) | (248,203,181) |
| §7e | crescent "widest toward the crotch" | lens-shaped (J2.5) |
| §8 | tan contrast "40-60 %" | about 80-86 % |
| §8 | freckles "densest right under the rear hem" | densest mid-crescent |
| §8b | "Hands pale under gloves" | fully tan (DECISIONS I) |
| §8b, DECISIONS C | covered skin "a little pinker" | lighter, less saturated and a touch yellower than the tan (the comic's ratios); pinker is Q6 |
| §9 | two sole-band rules (steady 10-12 % crisp band vs "thin along the outer edge, soft") | the one rule of J2.10 |

### J5b. Every change this file asks for, per view

**NOW (v15)**

- **All views:** run the J1.5 landmark check and fix the clothed garments before painting tan lines; keep the 2 px crisp edge, continuous shading and no rims; optional PALE G −5..−7; apply freckles last with C5 (outline cap) and the band-aid mask.
- **Front:** no height change (front and back agree; the profile is the outlier, J1.5); lower-breast strip thinned to 3-5 px between the breasts (break allowed); flip-flop V = the clothed strap's exact footprint, toes tan; shoulder freckle dusting (tool, last), fading to 0 about 60-80 px below the sleeve line; optional sleeve band 11-14 px; areolae, nipples and piercings keep their own colour and carry no freckles.
- **Back:** waist line height unchanged; crescents lens-shaped (18 → 20-24 → 10-12 px) and mirror-symmetric; crotch closure PALE; report the ≈70-80 px gluteal-fold mismatch with the profile to the lead; freckles: remove the cleft-end lobes (C1), add the outer-hip tan cloud in the outer half of each tan triangle (C4), cap near the hip outlines (C5); palms at the sole ratio with a soft side transition; heel caps per J2.10.
- **Her right** (made as her-left mirrored once her-left v14 exists): the shorts and the lines they set brought up to the front and back views (centre-front waist ≈45-55 px, front-thigh leg line ≈30-40 px higher), and the buttock under-curve ≈70-80 px higher, if the lead agrees (J1.5); crop-hem line ≈20-30 px lower than the front's: check; freckles: the outer-hip and rear tan cloud below the leg line (C4) and the outline cap at the rear contour (C5); near-foot sole band 8-12 px with a 2-3 px edge and a heel cap of 30-40 % of the heel height; strap mark = strap footprint.
- **Her left:** finish v14 (stage6 freckles), then make it the master that her-right mirrors, except the band-aid, logo, face lock and ahoge; no jog in the leg line at the front of the thigh; hands fully tan; band-aid masked from the freckles, no tan mark; the same height fixes (if the lead agrees), C4, C5 and foot rules as her-right; her-right is then remade as its mirror.

**HOLD (each applied only if the user picks the real or alternative option)**

- **Q1 (tee zone):** front, back, both profiles: tee-covered skin → MED; the sleeve band and the lower-breast strip in the clothed images → MED.
- **Q2 (butt freckles):** (b): C2 and C3 plus the covered-skin contrast ramp, in the back view and both profiles. (c): the J4.3 R map on the butt and the backs of the thighs, in the back view and both profiles (and the clothed images, through the shared layer).
- **Q3 (rest of the body):** all views: the J4.3 zone map at the chosen L.
- **Q4 (pale band):** all views: w = 0 at every garment edge; bare lines shifted per J2.2, J2.3, J2.5-J2.8.
- **Q5 (soft edges):** all views: the J1.3 R ramps; freckle ramp widths W per J4.3.
- **Q6 (hue):** all views: PALE → PALE_R.
- **Q7 (upper body):** front, back, both profiles: J3-B or J3-C instead of J3-A, with the clothed-image consequences listed there.

## J6. Questions for the user (each says what the research found and what changes)

**Q1. Skin under the white T-shirt.**
- Finding: a white cotton tee lets about 1/5 of the sun through dry and about 1/3 when sweaty. People burn through them. So in real life her shoulders, chest and upper arms under the tee would be **medium-tanned**, clearly lighter than her arms but clearly darker than the skin under her denim. A two-step farmer's tan.
- The comic draws the strip under the sleeve exactly as pale as the shorts strip.
- Choice: keep one pale (comic, current), or switch to medium under the tee (real; J3-A mode R)?

**Q2. Freckles on her butt.**
- Finding: real freckles only form where sun reaches the skin. Denim blocks nearly all of it. In a lab, freckles could only be raised on normally covered skin with a single sunburn-level dose, and only in people who already had freckles.
- So for someone who always wears these shorts, freckles on the lower buttock and **not** on the part under the shorts is what real skin does.
- What makes the current version look wrong:
  1. The freckles do not continue down the backs of her thighs.
  2. They sit on pale skin. Skin that gets enough sun to freckle also tans.
  3. In the comic-based pattern almost every body freckle sits on skin the art shows as never in the sun, and none on her arms and legs, which get the most sun. That is the opposite of real skin.
- Freckles over the whole buttock only happen if she tans with her butt bare (thong, nude or sunbed). Then the whole butt would be tanned too, with no shorts line across it.
- The comic itself is mixed: its back panels put the dense freckles on the pale strip, but its side-back panel puts them on the **tan** below a thin pale strip. So the real version (c) is not against the comic there.
- Choice between three:
  - **(a)** Keep v14: a field over the whole cheek, densest in the pale crescent. It follows your earlier note but is not how real skin works.
  - **(b)** The comic's back-panel pattern: a dense band on the lower buttock under a sparse cheek. That is the look you said seemed off.
  - **(c)** Real: freckles on the tanned lower buttock continuing down the backs of the thighs, and almost none under the shorts (J4.3).

**Q3. Freckles on the rest of her body.**
- Finding: if she freckles at all on her butt, real sun exposure says she would freckle **at least as much** on her forearms, upper arms, fronts of the thighs, lower back and shins. Those get the most sun on a bike.
- The comic shows none there. Her docs say "scattered freckles on shoulders, hips and thighs" and "not all-over spray".
- Choice: none (comic, current), or scattered (docs; real placement, light: about a third of the comic's butt density everywhere it belongs)? A dense all-over version exists (L = 70) but breaks her own checklist.

**Q4. The pale strip that shows next to her clothes.**
- Finding: in real life, clothes worn the same way every day leave the tan line right at the clothing edge, or under it where the edge moves. Riding pushes every line under the clothes, not out from them. A pale strip peeking out is a comic convention; in real life it would need her to tan in bigger clothes than she wears.
- You asked for the even pale band (spec 7-USER), and the comic draws it.
- Choice: keep it for style (recommended: it reads well and it is yours and the comic's), or go strictly real, with the tan reaching the clothing edges?

**Q5. Sharp or soft lines.**
- Finding: a line set while lying still in the sun is sharp. A line set while riding is soft, blurred over 1-5 cm (up to 10 cm at the crop top's hem), because the clothes move. Her canon lay-outs are in a sports bra and the shorts, so sharp shorts lines are real. Her T-shirt lines can only come from riding, so real ones would be soft.
- Her canon says "Hard tan lines" and the comic draws every line sharp.
- Choice: keep all lines sharp (canon, current), or soft where the clothes move (real: sharp shorts lines, soft T-shirt lines)?

**Q6. The colour of the untanned skin.**
- Finding: real untanned skin looks a little pinker and more see-through than tanned skin; tanning adds yellow-brown. The comic does the opposite: its pale is slightly yellower and its tan redder.
- Choice: keep the comic's colours (current), or make the pale skin a touch pinker (real)?

**Q7. Upper body: T-shirt tan, sports-bra tan, or both.**
- Your canon text says her hard lines come from "a sports bra and denim shorts" and that she lays out on purpose. The comic pages show a T-shirt tan. Earlier you picked the T-shirt tan (K1).
- Real versions: T-shirt only (riding): tanned arms, neck V and stomach; a medium-tan T-shirt shape; soft edges. Sports bra only (lay-outs): a crisp pale racerback-bra shape and shorts shape, everything else evenly tanned, no sleeve line. Both (what her text literally says): a crisp bra shape inside a fainter, softer T-shirt shape.
- Choice: keep the T-shirt tan, switch to the sports-bra tan, or show both?

**Not a question (settled by the user):**
- Hands fully tan. Real fingerless gloves would leave a glove tan, unless she tans without them.

## J7. Changelog

**Revision 2 (2026-12-04), answering the critique of revision 1.** Item numbers are the critic's.

| # | Critic point | Verdict after checking | Change |
|---|---|---|---|
| 1 | C2/C3 rebuild the complaint; C2 alone makes a trough at the hem | Confirmed (C3 makes a dense low band under a sparse cheek; C2 with mid-cheek ≈44 gives a hem value ≈32 below the covered value) | Only C1 is NOW. C2 and C3 are HOLD Q2 = (b), with a warning; monotone hem rule added (J4.2). |
| 2 | Mode C contradicts the comic in the profiles | Confirmed (comic-originals §2.1-2.2; calibration 3401 = 15.3 visible ≈ 22-28 map) | New C4: 22-30 map on the tan to ≈50 px, 0 by ≈65 px, also in the back view's outer tan (I used 22-30 rather than the critic's 25-35, from the 0.55-0.7 detector factor). Q2 now says the comic's side-back panel puts freckles on tan. |
| 3 | C2 decay too steep; table contradicts itself; ACCEPT fails | Confirmed (C2 averaged ≈0.16-0.19 × over 0-34 px; the "40-50 map" row contradicted it) | One profile: 0.5 × at the line, halving every 12 px, ≤ 0.05 × by 40 px; table rewritten with (a) and (b) columns; ACCEPT `tan_near` 10-20 for (b). |
| 4 | 0.4 × hem ratio rests on disputed measurements | Confirmed (0.8 × vs 0.2-0.5 ×) | Tagged disputed; 0.7 × used; monotone rule. TAN_FRECKLES 7.6 updated. |
| 5 | Cross-view mismatch of the shorts lines; no check | **The missing check is confirmed; the direction is not.** The critic compared centre back with centre front and with the profile's visible middle, which are different points on a low-rise waistband. Measured at matching points: the waist line where it meets the hip outline agrees in all three views (≈1406-1421); the back view's line is level across the back and turns down ≈60 px near the outlines, which is the right projection of a line that descends around the side; centre back cannot be checked in the profile (forearm). What is out of line is the **profile's pelvis**: centre-front waist ≈45-55 px, front-thigh leg line ≈30-40 px and the buttock under-curve ≈70-80 px lower than in the front and back views (the fold mismatch confirms the critic's). | J1.5 landmark table (tolerance, master, current values; master = front and back, not the profile); `research/audit/tools/landmarks.py`; audit row 18; J5b per-view changes. |
| 6 | Q4's "plausible" is physically wrong | Confirmed | Q4 and TAN_FRECKLES §8 call it a comic convention; "keep for style" stays recommended. |
| 7 | Edge softness never asked; R is not real | Confirmed (canon lay-outs are in a bra and shorts; tee lines come from riding) | J1.3 split into C (crisp, justified by canon text and style) and R (per-edge ramps); R per garment in J2; new Q5; g(d) widths tied to Q5. |
| 8 | Option C underspecified; brief vs K1 | Confirmed | J3-C zone table with tokens and edge rules; J0 and J3 reconcile K1 with the brief (A applied, B and C specified, Q7 asks the user to confirm). |
| 9 | Say plainly what C does | Confirmed | J4.2 opening paragraph; Q2; TAN_FRECKLES §8. |
| 10 | "Heavy" breaks canon; "scattered" is not scattered | Confirmed (L = 25 puts the front thighs at 40 map, grade 2) | Scattered L = 16 (densest zone ≈26 map, grade 1); L = 70 flagged; grades added to J0. |
| 11 | Trace spots repeat the pepper mistake | Confirmed | 1-2 soft 3-4 px spots per cheek, exempt from the tidy pass; sparse-zone cluster rule. |
| 12 | Covered-skin contrast has no transition | Confirmed, and the tool has no such factor at all | Ramp 1.0 → 0.65 over 30-40 px, noise-warped; marked new and HOLD Q2. |
| 13 | g(d) rationale and wording | Confirmed | Rationale rewritten (movement plus saturation), W per edge, wording fixed; TAN_FRECKLES 5.7 corrected. |
| 14 | No rule against crowding at outlines | Confirmed (her-right v14a). The rim-band exclusion already exists in the tool. | Outline cap and flattened dots (J4.1, C5). |
| 15 | Mirror direction wrong | Confirmed (DECISIONS A; her-left notes call it the master) | J0 fixed; non-mirrored items listed. |
| 16 | Crescent asymmetry vs H3 | Confirmed | Removed. |
| 17 | Width break at the inner thigh; crotch closure tone | Confirmed | Crotch end 10-12 px, medial band 10-12 → 18 px, closure PALE. |
| 18 | 24-28 px is an interpolation | Confirmed | 20-24 px, tagged [I]. |
| 19 | C3's 15-25 contradicts its own measurement | Confirmed (1/7-1/10 of 78-85 = 8-12) | 10-15 map. |
| 20 | Flip-flop rule contradicts itself | Confirmed | Mark = the clothed strap's exact footprint; foreshortening noted. |
| 21 | Spec §9 foot rules conflict | Confirmed | One rule (J2.10). |
| 22 | Palm rule cannot be drawn | Confirmed | Sole ratio (1.05, 1.24, 1.28), soft 6-10 px side transition. |
| 23 | Breast and underbust labels | Confirmed (front_chest_pair: the tan line crosses the lower breast; the fold ink is lower) | Labels fixed in J0, J2.8, J3-A, J3-B; areolae, nipples and piercings keep their own colour, no freckles. |
| 24 | J2.8 R contradicts itself | Confirmed | R: no strip, line at or under the hem, wide ramp (Q5). |
| 25 | J2.7 R ignores its research | Confirmed | R: the V reaches 13-40 px below the collar point, soft. |
| 26 | J2.5 R cannot be drawn | Confirmed | Tokens and profile given; no step at the fold; lay-out step plus soft ramp. |
| 27 | R ignores her hair | Confirmed in principle; no source measures it | Under-hair zones lighter and less freckled, tagged [I]. |
| 28 | Backs of the hands in R | Partly: grade 3 is for bare hands; she rides in gloves, but the user made her hands fully tan | 1.4 L (as tanned as the forearms), or 0 if the user wants the canon list only. |
| 29 | Hue wording contradicts itself | Confirmed | Wording follows the tokens; Q6 offers the real (pinker) pale with a token. |
| 30 | Small fixes | Confirmed: shoulder dusting extent (0 by 60-80 px below the sleeve line); J2.14's last item limited to mode C. The third sub-point was cut off in the critique I received ("J1.3's 1.5-3 px ed..."); I treated it as the edge-width numbers disagreeing across DECISIONS C (1-2 px), spec 7 (1-3 px), the comic (2-3 px) and J1.3 (2 px, 1.5-3), and reconciled them in J1.3. | Done. |

Also in this revision: the spec text-error table gained the "a little pinker" and the two sole-band rules; J5b lists every change per view.

**Revision 1:** first version, built from TAN_FRECKLES.md and the four research reports.
