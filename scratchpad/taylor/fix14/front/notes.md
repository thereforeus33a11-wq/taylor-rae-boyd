# Front view v14a: notes

Folder: /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/

## Outputs
- `clothed_v14a.png` and `bare_v14a.png`: both 1696x2528 RGB, same canvas as v13. Crown at y=10 and sole at y=2415, both unchanged.
- `pose_check.png`: front, back (mirrored) and herleft, with a clothed row and a bare row, all at the same crown-to-sole height. Guide lines mark the crown, sleeve hem, elbow, cuff top, crotch, fingertips and sole.
- Compare images (all v13 vs v14a):
  - `compare_whole.png`: whole figure;
  - `compare_arms.png`: arms at 0.75x, clothed and bare;
  - `compare_hands.png`: hands at 2.5x (the v13 and v14a hands sit in different places, so each crop has its own box);
  - `compare_details_clothed.png` and `compare_details_bare.png`: detail crops at 3x;
  - `compare_details_bare_vneck_tuft.png`: V-neck tan edge and tuft at 3x.
- `regression_diffmap_clothed.png` and `regression_diffmap_bare.png`, half size:
  - magenta: changed outside the re-pose area;
  - blue tint: the re-pose area (old and new arms and hands);
  - yellow: ink pixels that got lighter.
- Working files are in `repose/` (scripts, stages, sweep sheets in `repose/z/`) and `work/` + `tools/` (the item fixes made before the re-pose).

## Re-pose method (H1, H2, I)
1. **Base.** I first fixed the review items on v13 (stages `tools/s1..s9`, `b1..b3`, giving `work/c_s10.png` and `work/b_s4.png`), then re-posed both images on top.
2. **Target pose,** read from the back and herleft views at the same crown-to-sole scale:
   - arms hang close to the sides with a small gap at the waist, elbows nearly straight;
   - wrists (glove cuff top) at y≈1047-1076, against back ≈1040-1065 and side ≈1085-1095, i.e. at the shorts-hem/crotch height (crotch y≈1180);
   - fingertips at y≈1310-1340, beside the upper thighs.
3. **Clothed arms.**
   - Venice image edit with nano-banana-pro-edit and seedream-v5-5-edit produced re-posed arm and hand guides. Inputs were the clothed front plus a pose guide. Each guide was affine-registered onto the canvas (`reg.py`), and I picked nano-banana-pro #1.
   - The arms themselves (sleeve with red trim, upper arm, forearm) are the original art pixels, moved with a thin-plate-spline warp (`warp_any.py`) onto the new arm axis. Only the hands come from the generation.
   - The hands were ECC-registered, Lab tone-matched, and re-inked as crisp tapered outlines at the D line weight (`finish_hand.py`). They show the back of the red fingerless glove at an angle, thumb on the inner side, little finger outside, fingers together and gently curled.
   - The area the A-pose arms left behind was filled by normalized-convolution fill. The shoulder/armpit junction is ramped (`fix_c_junction.py`).
   - Late fix: that background fill was mottled (±5 levels; grain std 3.6 against 0.7 for the rest of the canvas). I found it on the compare sheet, not in the tile sweep. `repose/bgfix.py` repaints it as the low-pass of the surrounding background plus the canvas's own fine grain. Pixels within 4 px of the figure were not touched. A whole-canvas scan now finds no mottled 48 px window in either image.
4. **Bare arms.**
   - The same TPS warp, with identical parameters, was applied to the bare arms, so the bare contours equal the clothed ones.
   - Bare hands were generated per side by image edit of the clothed hand crop. The prompt is `repose/genb/p_bare.txt`: remove the glove, fully tan, no tan lines; same pose and contours.
   - nano-banana-pro-edit refused the bare LEFT hand twice (HTTP 422 content policy). Per the rules I changed model, not prompt: seedream-v5-5-edit (two candidates, rejected because the shape drifted) and gpt-image-2-edit (#0, used). The right hand is nano-banana-pro-edit #0.
   - Both hands were placed on the clothed hand contours and Lab tone-matched to the forearm tan just above the wrist (`bare_hand.tone_match`), then re-inked.
5. **Section I check: the bare hands are FULLY TAN.** Mean RGB of skin pixels:

   | Hand | Forearm | Wrist | Back of hand | Fingers |
   |---|---|---|---|---|
   | Her right | 180/114/90 | 175/111/88 | 183/116/91 | 180/115/92 |
   | Her left | 221/154/131 | 214/147/124 | 216/150/126 | 196/128/104 (shaded side) |

   There is no pale wrist band, pale back of hand, pale thumb or glove tan line anywhere.
6. **Kept unchanged:** the head and face pixels, torso, hips, legs, canvas size and crown/sole heights. Hair that the old arms had covered was completed and re-inked, and checked at 3x in the sweep. Hair specks and the elbow-gap hair were cleaned up (`elbow_R`, `hair_specks_R`).
7. **Measured pose:**
   - Her left arm (image-right): upper arm about 6° from vertical, forearm about 15°, shoulder to wrist about 8-9°. Gap to the hip at y=1040 is about 68 px.
   - Her right arm (image-left): upper arm about 8°, forearm about 25°, shoulder to wrist about 15°. Gap to the hip at y=1040 is about 21 px.
   - Why they differ: the inherited torso offset puts the shoulders about 65 px right of the hip centre, so her right hip sticks out about 100 px past her right shoulder. Keeping her right hand beside the thigh therefore needs a wider arm angle on that side. See the open items.

## Fixes added in the final pass (`repose/post.py`, `fix_items_c.py`, `fix_items_b.py`, `fix_vneck.py`, `bgfix.py`)
- Her-left knee: speckled ghost strokes between the outline and the crease were removed. The crease was redrawn as one tapered stroke; the band-aid is untouched.
- Waist, her left side: the outline was re-inked as one smooth line with one clean rim band.
- Elbow gap, her left side: a hair-coloured gap was refilled and the ink stroke redrawn.
- Shirt speck at (983,569) and tinted glove specks removed (clothed only).
- Ankles:
  - inner rim step at her left (2096-2184);
  - outer ankle outlines on both legs re-inked as smooth lines with malleolus bumps;
  - pale and hue ghosts on the skin removed;
  - her-left inner ankle widened back to v13 weight (darkness-sum width 4.0).
- Bare V-neck tan edge: the fringe was smoothed into one crisp step. The patch shape is unchanged (canon).
- Bare forearms: outer and inner outlines re-inked; outer rim band redrawn.
- Bare foot, her left outer edge: re-inked.
- Clothed background in the vacated A-pose area de-mottled (see 3).

## DECISIONS A-K
- **A. Start from v13, never go backwards: done.**
  - Every stage started from v13. Where v13 was worse (bare hair ends, shoulder and upper-arm rims, feet), the area was rebuilt from the clothed image's crisp pixels or re-inked. Ink pixels were never changed by background work.
  - Regression guard, on the final images:
    - clothed: 30,200 px changed by more than 6 levels outside the re-pose area, in 43 boxes;
    - bare: 75,550 px in 26 boxes.
  - I viewed every box at 3x and each change is intended:
    - item fixes: underbust doubled line made single, shorts corner lining, waist/hair spikes, ankles, knee, crotch, V-lines, chest stage, hips stage, feet lines, tuft;
    - the freckle swap.
  - Ink pixels that got lighter (1,222 clothed / 1,067 bare): all are removed doubled strokes, specks, ghost lines or forks. No kept outline got lighter or thinner:
    - widths were measured on the re-inked ankles, waist and feet;
    - shin outline darkness-sum is 5.3-5.6 in both versions;
    - feet are now 4.7-5.6, against bare v13's soft 3.7-5.4.
- **B. Freckles: done with the shared tool** (fix14/freckles, READY present), as the last main step.
  - `repose/fr/front.json` is an unchanged copy of the shared front map (byte-identical to fix14/freckles/maps/front.json). No map move was needed, because the clean images keep the v13 silhouette at the shoulders. I did not edit any shared file.
  - The v13 shoulder dots were inpainted away in the chest stage (b2) before the tool ran, so it was run with `noerase`. The clean images are kept as `repose/fr/*_pre_freckles.png` for reruns.
  - Result:
    - her right shoulder: 16 dots drawn, mean 6.6 per 50 px²;
    - her left shoulder: 9 dots drawn, mean 4.2, window max 11.8;
    - irregular, with no rows or arcs along outlines or tan lines;
    - acceptance 30 of 30 checks passed (rows_along_lines, clumps_on_lines, stencil_field, lone/one-pixel specks, protect areas).
  - Clothed: the tool drew nothing (the shoulders are under the shirt).
  - The face freckles are unchanged.
- **C. Covered skin:**
  - The bare chest and hips were rebuilt as "clothed image minus garment" (b2, b3). Form shading runs continuously across the tan lines, and the breasts are shaded the same on both sides, with no disc or sticker highlights.
  - Tan lines are one crisp 1-2 px step. The leg-opening band is one smooth band, with no jog at the cuff flap (`s7 legband_left`, `cuff_left`).
- **D. Linework: done.** Single tapered outlines with one rim band. The 958/1241 seams are gone: the step at x 582 and x 1022 is now under 1 level. The new hands, feet and hair ends match the crisp line weight.
- **E. Anatomy:**
  - Feet: re-inked only. The bare foot keeps the clothed silhouette, Y-strap mark and tan toes.
  - Hands: replaced by H2/I.
  - Nipples: fixed. Soft pinkish-brown discs with a raised nub, matched on both sides.
  - Collarbones: carried out to the shoulders.
  - V-line: one continuous groin fold per side, mirrored.
  - Tuft: rebuilt with the shared strand model. Fine anti-aliased wavy wisps, cores #E4D0AA and edges #C4A886, growing down and in, reaching to just above the cleft. The clothed fringe is 100x48 px, about 4.5-5 x 2.2-2.5 button widths, and rises past the waist strip into the tan.
- **F. Out of scope, respected:** face, face freckles, visor.
- **G. Process:**
  - Full 3x tile sweeps of both images (`repose/sweep.py`, sheets `repose/z/sw_*`), with every finding fixed.
  - The sweep skipped tiles that were almost all background, so it missed the background mottling. I then added a whole-canvas background scan (`bgfix.py` check) and fixed the mottling.
- **H1. Pose: done.** See the method above, `pose_check.png` and the open items. Calves (H1 question):
  - At the widest calf (y 1800-1850) the front and back widths agree within about 5% (front 146-160 px, back 145-155 px).
  - On the lower calf (y 1934-2000) the back is 8-17% wider.
  - The side views cannot show left-right width. I left the front legs unchanged, per this task's keep-list; the lead should decide.
- **H2. Hands, front: done.** Backs of the hands at an angle, thumbs toward the midline, little finger outside, fingers together and gently curled. Clothed: back of the red fingerless glove with the red cuff. Bare: see I.
- **H3. Butt:** not visible in the front view.
- **H4.** The pose is now in scope. Torso and hips were NOT squared, because this task's instructions say to keep the torso and hips. See the open items.
- **I.** The bare hands are fully tan, with no glove tan (table above). The canon-doc items (upper-body tan pattern, feet tan, hip/thigh freckles, hair, piercing) were not changed.
- **K.** Not applied in v14, as instructed: T-shirt tan, nipple piercings and shirt tenting are for v15.

## review13_findings.md, item by item
"Superseded" means the old arm or hand no longer exists after the re-pose. The new hands were built to H2/I and checked at 3x.

### Artist-open items (v13)
1. Bare inner-thigh shading wedge (720-760,1285-1400):
   - **Fixed:** the doubled crease is now one tapered stroke, and the inner contour was re-inked (`s3_thighs`).
   - **Not changed:** the soft adductor shadow, which is intended form shading and matches the clothed image.
2. Clothed crotch notch: **fixed.** The gusset bottom is one smooth curve (`crotch`).
3. Clothed right V-line fork: **fixed.** One tapered stroke ending above the waist band (`s6 vline_right`).
4. Bare image-right hand palm creases: **superseded** by the re-pose. New back of the hand, fully tan.
5. Bare tuft density: **fixed** (see E).

### Lens: realism
1. Her-left shoulder freckle arc (medium): **fixed** (see B).
2. Her-right shoulder dots: **fixed** (see B).
3. Collarbones stop at the collar: **fixed.**
4. Image-right V-line stops, with a separate groin crease: **fixed.** One continuous fold per side, mirrored.
5. Near-black nipple ring: **fixed.**
6. Clothed tuft cut off at the tan line: **fixed.**
7. Bare tuft looks like a fountain or broom: **fixed.**
8. The breasts are rendered differently: **fixed.**
9. Palm side of the fingers is tan: **superseded** (H2 shows the backs of the hands; I makes them fully tan).
10. Ankle bones don't match: **fixed.** Both legs now show an inner bump higher than the outer one, with similar strength.
11. Straight underside stroke on the image-left breast: **fixed.** Curved fold, clothed and bare.
12. Ink blob at the image-right armpit: **fixed.**
13. Smudge at the arm/torso line and sleeve tan line: **fixed.**
14. Clothed V-line forked tip: **fixed.**

### Lens: linework
1. (high) Her-right shoulder freckles: **fixed.**
2. (high) Her-left shoulder freckles: **fixed.**
3. Bare hair ends over her right shoulder: **fixed** (crisp clothed pixels).
4. Bare hair ends over her left shoulder: **fixed.**
5. Doubled rims on her right upper arm: **fixed** (one rim band).
6. Knob on her left shoulder edge: **fixed.**
7. Armpit apex on her left side: **fixed.**
8. Pink smear and block under her right breast: **fixed.**
9. Stair-steps on the bikini tan line's top edge: **fixed.**
10. Bare right hip V-line fork: **fixed.**
11. Specks in the rim at her right hip: **fixed.**
12. Double rim at her left hip: **fixed.**
13. Glitter rim on her left hand: **superseded.**
14. Visor ghost: **fixed** (`b1 visor_ghost`).
15. Clothed V-line crossing the waist band: **fixed.** It ends above the band.
16. Clothed crotch keyhole and thigh stairs/speck: **fixed.**
17. Her-left inner ankle zigzag and rim step: **fixed.**
18. Stray cream speck at (639,517): **fixed.**
19. Pink blob on the sleeve tan edge: **fixed.**
20. White halo on her left breast: **fixed.**
21. Diagonal cut and smudge under her left breast: **fixed.**
22. Hard 1-px tuft strands: **fixed** (anti-aliased).
23. Ghost cuff line at her left wrist: **superseded.** The new wrist is fully tan with no line.
24. Cyan tick and pale blob on her right hand: **superseded.**
25. Her right foot's thick, soft outline and toe smear: **fixed.**
26. Her left foot, same problem: **fixed.**
27. Bare seam at y958: **fixed.**
28. Bare seam at y1241: **fixed.**
29. Clothed outer ankle of her right foot, lumpy double wave: **fixed.**
30. Clothed outer ankle of her left foot, jog and pale speck: **fixed.**
31. Her right ankle's tick and grey ghost: **fixed.**
32. Stair-steps on the underbust strip, her left: **fixed.**
33. Pink block under the underbust strip, her right: **fixed.**
34. Hard rim cut at the waist, her right: **fixed.**
35. Clothed seam at y958: **fixed.**
36. Clothed seam at y1241 and the vertical edges at x 582/1022: **fixed.** The step is now under 1 level.
37. Doubled crease and smear on her right inner thigh: **fixed.**
38. Inner-thigh rims at the gap (jagged edge, red smear, cyan blotch): **fixed.**
39. Ghost trail at her right knee: **fixed.**
40. Specks at her left knee: **fixed.**
41. Black nub on the torso outline: **fixed.**
42. Staircase pixels in the shorts' outer corner, her left: **fixed.**
43. Specks on the denim: **fixed.**
44. Pink rectangles at the band ends: **fixed.** They were recoloured to the band's maroon.
45. Pixelated face freckles: **not changed.** Out of scope (F: approved canon, used by the live 2D rig).

### Lens: onmodel
1. Two groin lines on image-right: **fixed.**
2. Her-left shoulder freckles: **fixed.**
3. Image-left shoulder freckles: **fixed.**
4. Nipples don't match: **fixed.**
5. Armpit blob and brown tick: **fixed.**
6. Doubled contour, specks and kink on the image-right hand: **superseded.**
7. Bare inner-thigh band end 20-25 px higher than clothed: **fixed.** The bare and clothed band edges now match to the pixel (for example 1192/1192 at x=830 and 1182/1182 at x=850).
8. Mauve specks, mottled rim and ghost arc on the upper arm and breast side: **fixed.**
9. Palm-forward anatomy note: **superseded** (H2/I).
10. Bare tuft as a narrow strip: **fixed.**
11. Clothed tuft too small: **fixed.**
12. Crotch seam bulb: **fixed.**
13. Ankle strength mismatch: **fixed.**
14. Torso turn (informational): **not changed.** This task keeps the torso and hips, and F covers it; it is listed as open below because of its effect on the arms.

## Still open, for the lead
1. **Arm symmetry.**
   - Her right arm (image-left) is about 15° out from the shoulder (forearm about 25°); her left arm is about 9°. The waist gaps are about 21 px vs 68 px at y=1040. H1 asks for 8-10°.
   - The cause is the inherited torso offset: the shoulders sit about 65 px right of the hip centre. Hands beside the thighs on both sides force her right arm wider.
   - Fixing it needs the torso squared (H4), which this task excluded. That is the lead's call.
2. **The back view's arms are wider than H1:** about 20°, from the old back stage. The front now matches the side view better than the back.
3. **Calves:** on the lower calf the back is 8-17% wider than the front (front unchanged; see H1 above).
4. **Bare background:** flat #CACACA (202) around the figure, from v13's clean-up and the new arm fill, against the faint canvas grain elsewhere. It is invisible at 1x and only shows under strong contrast stretch. I left it.
5. **Freckle-tool layer:** `repose/fr/clothed_v14a.png` (the tool's output) is the clothed image before `bgfix.py`. The final `clothed_v14a.png` differs from it only in background pixels away from the figure, where the tool drew nothing.
