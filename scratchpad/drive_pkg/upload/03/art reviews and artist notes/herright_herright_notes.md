# herright v14a notes

Inputs: fix13/herright/clothed_v13.png and bare_v13.png (1664x2496). References: mirrored her-left v12
(clean linework) and mirrored her-left v13 (hip box), per "always go back to the OG images".
Outputs (this folder): clothed_v14a.png, bare_v14a.png, compare_*.png (clothed v13 | clothed v14a | bare v13 |
bare v14a), this file. Freckle rerun files (keep): clothed_clean_v14a.png / bare_clean_v14a.png (the final images
without body freckles: the only safe input for a rerun, with `--no-erase`), freckles_layer.npz (for `unrender`),
freckles_dots.json (`--dots-in` reproduces the field), freckles_stats.json, frk_view/herright.json (view json used).

## Method

Every step is a small script in this folder (input -> w/<step>_C.png, w/<step>_B.png), run in this order:
s1 s2 s3 s3b s3c s4 s4f s5a-s5f s6a s7a-s7d s8a-s8c s9a-s9z, then the shared freckle tool (fix14/freckles,
freckles14 v14b) as the last step. Freckle step, exactly as run:
  1. `freckles14.py apply --view herright` with erase on, on w/s9z_*: it erased the v13 body freckles and wrote the
     clean images (w/s10_clean_*). Acceptance 41/42: shoulder drawn_bare_dark_share 0.231 (6 dark of 26 dots, limit
     0.20; the tool's own demo on herright v13 sat exactly on the limit, 5 of 25).
  2. One reroll of the shoulder dot seed only (15010 -> 15011), in a local copy of the view json
     (frk_view/herright.json; the shared fix14/freckles folder was not modified). The density map is unchanged (it is
     her-left's mirrored map, `mirror_map`); the butt area is unchanged.
  3. The post-freckle 3x sweep found one small clothed defect at the glove (s11 below). It was fixed on the CLEAN
     images (s11_glovetab.py -> w/s11_clean_*), and the freckles were re-applied from them with `--no-erase`, as the
     tool's README requires: acceptance 42 checks, 0 failed (freckles_stats.json, freckles_apply.log).
  READY suggested mirroring her-left's clean images for herright. No her-left v14 images exist, and this view was
  worked from herright v13 (an exact mirror of her-left v13), so the tool was run on this view's own images. Its
  herright map is her-left's mirrored, so both profiles get the same field. Rules followed in every step:

- Ink is never lightened. Halo pixels are unmixed by coverage (c = (L_halo - L)/(L_halo - 14);
  new = c*INK + (1-c)*neighbour), so an outline keeps its weight and anti-aliasing.
- Shared skin stays identical in clothed and bare: a fix on skin that shows in both is made once and copied,
  only onto non-ink pixels that are not near clothed-only ink.
- Each step was checked at 3-4x (v/ crops) and against the regression guard (t_regress.py): v13 ink lost
  (K13 & ~dilate(K14,5x5), K = L<100), thinner lines (9x9 ink-mass ratio < 0.8) and softer lines (gradient ratio
  < 0.75 and not thicker). Every cluster it reports was opened at 3x and is an intended redraw (listed below).

## DECISIONS H and I (added during this round)

- I (bare hands fully tan): DONE in s9z. The glove tan is gone from the bare hand: the pale wrist band and pale back of
  the hand (to just past the base knuckles) were converted to the forearm's tan with their form shading kept (per-channel
  ratio lit tan / lit pale measured across both old tan lines, 0.935 / 0.771 / 0.758; the old 2-3 px tan-line ramp
  pixels converted by their pale share; the shading matched to the forearm and the fingers at the old lines so no
  glove-shaped edge is left; the forearm rim band bridged across the old wrist line). Outline untouched (no ink pixel
  lighter). No palm shows in this profile. Clothed unchanged except the 1 px light line above the glove cuff's top edge
  (it matched the bare's old wrist tan line) now forearm tan; fingers and forearm stay identical in both images.
  A 1 px light halo along the bare hand's front outline on the hip (y 1112-1201) was removed at the same time.
- H2 (side hands): the near hand shows its back with the thumb toward the front, as before. Not changed.
- H3 (butt soft and smooth, one smooth crisp tan line, no discs): checked at 1x and 3x. The hip box was rebased on
  mirrored her-left v13 and re-shaded as one continuous form field (s8a); the leg-opening tan line is one smooth curve
  (s5b, s9x); no light disc or pasted shape.
- K (v15 items: tee tan, nipple piercings, etc.): not changed in v14, as DECISIONS K says.
- A says "for herright, use herleft v14 mirrored": no her-left v14 image existed while this round ran, so the clean
  reference used for restoring lines was her-left v12 mirrored (and her-left v13 mirrored for the hip box), which lines
  up with herright v13 exactly (v13 herright is an exact mirror of her-left v13).

## Review items (review13_findings.md line numbers)

Status words: FIXED, NOT CHANGED (with the reason), OPEN. Script names say where each fix is.

### v13 artist's open list
- L7 far-leg sliver in front of the near knee and shin: FIXED (s6a). Per DECISIONS the far leg is hidden along
  the thigh, knee and upper/mid shin (the near leg's front line is the silhouette there); it comes out from behind
  the near shin at y~1990 and shows only at the lower shin, ankle and foot.
- L8 hair/arm tick and heavy merge: FIXED (s4, s9c: one smooth tapered stroke, no tick, no ghost).
- L9 whitish haze in the bare tuft wedge: FIXED (s7b cleans the wedge; s7c draws the tuft).
- L10 soft bare shoulder outline: FIXED (s4 one clean outline with a normal rim; s9h rim band and form).
- L11 form shading only in two boxes, flat glove area: FIXED (s5f hand/wrist form; s8a one continuous form field
  for hip and buttock skin, shadows crossing the tan lines).
- L12 soft rear edge of the shorts: FIXED (s2 v12's single rear outline; s5d top-back outline one stroke).

### realism lens
- L19/L20 olive-brown smudge in the pale waist band (both): FIXED (s2 rebases the hip box on mirrored her-left v13,
  s8a re-shades it; no patch, the band follows the body's light).
- L23 flat glove-covered back of the bare hand: FIXED (s5f: wrist takes the forearm's cross-profile, the back of the
  hand takes the clothed glove's low-frequency shading: knuckle bumps, tendons, metacarpal planes; s9z then made the
  whole bare hand tan per DECISIONS I, keeping that form).
- L24 grey-lavender pubic wedge: FIXED (s7b/s7c: wisps with #E4D0AA cores and #C4A886 edges, no haze).
- L25/L26 step in the buttock back outline (both): FIXED (s2 one smooth stroke; shared below the shorts).
- L27/L28 far leg as a ghost strip along the near leg (both): FIXED (s6a, see L7).
- L29 buttock freckles too small and faint: FIXED (shared tool freckles14 v14b, DECISIONS B). The v13 body freckles were erased and the tool's calibrated field applied: 211 dots drawn in the bare buttock field, median dot diameter 2.26 px, clothed crescent density 32.8 per 50x50 px (back view 33.3), contrast 28.9 on pale skin; dense over the lower/outer curve, thinning upward (upper 3.0 per 50x50).
- L32 shoulder dusting in a vertical row: FIXED (tool). v13's dots erased; the new shoulder dusting is irregular (tool checks: 0 rows or clumps along lines, 0 lone specks, in both images).
- L33/L34 isolated side-hip freckles (both): FIXED (tool erase boxes x 815-883, y 1090-1170). The v13 side-hip dots at (830,1123), (836,1149), (841,1148), (857,1112) are gone in both images (local luminance dip 69/67/23/26 -> 0-1); the new field has no dots in front of the hand.
- L35/L36 stair-step in the leg-opening tan line (both): FIXED (s5b one smooth curve, no S-bump, no vertical jog;
  s9x the curve runs under the cuff flap into the thigh-front contour at y~1197).
- L37 areola invisible: FIXED (s7d: pinker cap ~24 px along the contour, ~5 px deep, nipple bump a little darker).
- L38 no navel dimple: FIXED (s7a: notch in the belly contour, silver ball above, bar through the upper rim, red
  gem below).
- L39 bare far-foot toes 9-10 px lower than clothed: FIXED (s9a: bare feet are built from the clothed feet with the
  flip-flops removed; same silhouette, toes, heel; s9p/s9q heel and toe junctions).
- L40 V-neck skin sliver outside the bare chest contour: FIXED (s4f chest contour on the clothed centreline; s9r
  the wedge is tan in both and the stray second line is gone).

### linework lens
- L47/L48 face lock with an unlined smeared edge and a blunt tip (both): FIXED (s3 removes it and restores the
  approved face/front strands; s3b redraws the lock with ink on both edges and a tapered tip).
- L49 background flood inside the buttock outline (bare): FIXED (s2 rebase; the rim band is back).
- L50 broken buttock contour (bare): FIXED (s2).
- L53 dark knot on the buttock outline (bare): FIXED (s2).
- L54 broken shorts rear edge (clothed): FIXED (s2).
- L55 dark knot in the buttock outline (clothed): FIXED (s2).
- L56 rear hem with no ink line and a stray grey line: FIXED (s5c one crisp lower line, stray line removed).
- L57 ghost outline and stair-step where the white sliver was removed: FIXED (s2 v12 single line; s5d).
- L58/L59 brown smudge/blotch beside the forearm (both): FIXED (s2/s8a, see L19).
- L60/L61 darker rectangle under the sleeve tan line (both): FIXED (s4, s9h; s9x halo under the hem).
- L62/L63 soft then jogging hair/arm line (both): FIXED (s4, s9c).
- L64/L65 black blob and pale blotch at the hair/arm junction (both): FIXED (s4, s9c).
- L66 lavender band and soft doubled bare shoulder outline: FIXED (s4, s9h).
- L67 ghost of the sleeve hem on the bare upper arm: FIXED (s4).
- L68 beaded ahoge (clothed), L72 (bare): FIXED (s1 restores v12's crisp lines; s9e removes the 1 px fringe; s9f
  redraws the tip as one tapered stroke).
- L69 beaded hair contour in front of the face: FIXED (s1, s9e, s9g, s9k).
- L70 beaded back hair tips: FIXED (s1, s9e, s9i, s9j).
- L71/L73 beaded front leg contours (both): FIXED (s6a redraw, s8c one rim band, s9m knee kink, s9n/s9o/s9w rim
  edge and ladder).
- L74 scratchy tuft strokes: FIXED (s7b/s7c).
- L77 blotchy patch and white tick in the denim: FIXED (s2 rebase).
- L78 three dots in a vertical row on the shoulder: FIXED (tool). The three-dot vertical row (761-765, 508-519) and (790,471) are erased (dip 40-63 -> 1-2); no rows in the new dusting.
- L79 cream wisps crossing the front waistband outline (clothed): FIXED (s7c: the wisps stop under the waistband
  ink).
- L80 seam across the face lock (bare): FIXED (s3/s3b).
- L81 rectangular under-visor shadow: FIXED (s3b: one cel band whose lower edge rises toward the brim tip).
- L82 stair-stepped edge of that shadow: FIXED (s3b).
- L83/L84 under-chin strand lost its right ink line (both): FIXED (s9t: v12's line and cream rim restored).
- L85 gap in the sleeve fold line: FIXED (s4f her-left's continuous line).
- L86 dark specks on the underbust crease: FIXED (s4f).
- L87/L88 smudge where the glove/hand outline meets the tan edge: FIXED (s5e, s9v).
- L89 lavender rim sliver inside the bare hand's back edge: FIXED (s5e, s9u).
- L90 grey-brown specks along the glove outline: FIXED (s5e: the glove edge takes the bare hand's crisp outline).
- L91 very dark square freckles: FIXED (tool). The dark square v13 dots, e.g. (709,1174) and (668,1186), are erased (dip 58/73 -> 1/5); the new dots are soft, round anti-aliased marks, 12.8 % dark on the shoulder (limit 20 %).
- L92/L93 seam on the back-of-thigh outline (both): FIXED (s8b).
- L94/L95 forked tick below the knee (both): FIXED (s8c, s9m).
- L96 far-leg sliver doubling the front contour (bare): FIXED (s6a).
- L97/L98 squared rim block at the groin / under the flap: FIXED (s9l rim top; s9x the rim tapers in from under
  the flap; s9y the flap tip is closed and the rim starts under it).
- L99 lavender glow in the arm-torso gap: FIXED (s5a, s9e, s9i).

### onmodel lens
- L106/L107 face lock unlined upper-left edge, blunt faded tip (both): FIXED (s3, s3b).
- L110 seam and haze where the lock meets the bangs (bare): FIXED (s3, s3b).
- L111/L112 broken buttock contour, notch, bump (both): FIXED (s2).
- L113 broken rear-hem lower line: FIXED (s5c).
- L114 canon freckled crescent barely reads: FIXED (tool). The visible clothed crescent now carries 120 drawn dots, 32.8 per 50x50 px (accepted range 28-45, back view 33.3); it reads as a speckled crescent at 1x (compare_hiphand.png).
- L115 whole-buttock field only 34 tiny dots: FIXED (tool). The bare buttock field is 211 dots (v13: 34), thinning naturally toward the top and onto the tan below (tan near 20.3, tan far 1.4 per 50x50), stopping before the gluteal fold.
- L118/L119 freckles on the outer upper thigh in front of the hand (both): FIXED (tool, see L33): no dots on the outer upper thigh or hip in front of the hand in either image.
- L120 shoulder dusting on covered skin: FIXED per DECISIONS B, which settles this: the dusting is centred on the shoulder top and carries across the sleeve tan line onto the outer/back upper arm, fainter on tan. Bare: 39 dots, 16 of them on the tanned upper arm (reaching 82 px below the tan line); clothed: the 17 that fall on the visible tanned arm. No row and no arc.
- L121 grey smudge on the denim near the rear edge: FIXED (s2 rebase).
- L122/L123 ghosted hair/arm line, tick, heavy merge (both): FIXED (s4, s9c).
- L124 far-leg sliver along the knee and shin (clothed): FIXED (s6a).
- L125 nostril stroke: FIXED (s3c; no nostril, as in v12).
- L126 bare feet do not match the clothed feet: FIXED (s9a, s9p, s9q).
- L127 far foot ~60 px higher than the near foot: NOT CHANGED. Far-foot height and placement are out of scope
  (DECISIONS F).
- L128 far-side lock in front of the face: NOT CHANGED. It is part of the face area, which is out of scope
  (DECISIONS F), and is inherited from her-left and the approved earlier versions.
- L129 bare tuft barely reads: FIXED (s7c, see L24).

### Not changed (other)
- The visor brim's facet line at x~951 (present in v12; it is the brim's design).
- Two brown inner lock tips at (690,845) and (675,859) (inherited art, drawn that way in v12).
- The light rim spur at the gluteal fold (the rim band turning into the fold; art).
- The face profile was left out of halo cleaning (face is out of scope).
- The face lock's internal strands differ slightly between clothed and bare (the clothed lock starts under the
  visor, so it is drawn separately; v13 had the same difference; a cross-fade would ghost the strands).

## Found and fixed in the 3x sweeps (not in the review)

- s9w: near-leg front contour, rows 1240-2178: a 2-4 px run of one flat colour between skin and rim jumped from
  row to row (a "ladder" at the knee and above the ankle); a rim speck and a light tick at the ankle junction.
  Rebuilt per row from the skin beside it, smoothed along the leg.
- s9x: a 1 px light halo and three grey specks under the back sleeve's red hem (clothed); the sleeve tan line
  differed between clothed and bare at x 739-835 (now one line); the thigh-front rim and tan line under the
  shorts' flap ended in a squared step (now tapers out from under the flap; the tan line curves into the
  front contour at about y 1197 in both images).
- s9y (clothed): the shorts' cuff flap at the thigh front. Its bottom line had a 1 px light halo and a dark ring on
  the tan skin under it (x 917-958); its tip was open, ending 6 px short of the thigh contour with a light grey
  block and a pale "L" in the corner; and the line broke at its lower-left bend (inherited). The skin under the
  flap now equals the bare's, the bottom line continues on its measured course to close the tip at the contour,
  the flap face and its edge highlight continue to the tip, and the bend is one continuous stroke.
- s9v: a 1-3 px pale sliver along the buttock side of the hand / glove back outline (rows 1146-1221).
- s9g, s9i: 1 px light bumps and grey dots left on the outside of restored lines and inside background gaps.
- s9p, s9q: bare heel back outline and toe junctions left by the flip-flop removal.
- s11 (clothed; post-freckle sweep, done on the clean images): where the shorts' rear leg-opening band ends at the
  glove (x 725-730, y 1103-1114), a light grey-blue tab hung below the band's bottom ink line, closed by a 3-4 px
  dark jog. This was a leftover of v13's glove-outline notch. It is now skin, the same as the bare. The glove line's
  left edge had a 1 px bite at rows 1107-1109, filled darken-only so the edge runs straight. Three grey
  anti-aliasing pixels inside the glove line, at (732,1123), (729,1135) and (728,1139), now take the line-to-red hue
  at the same luminance.

## Regression guard (final images against v13)

Final images (clothed_v14a.png, bare_v14a.png) against v13, t_regress.py, every cluster opened at 3x (v/rg12/):
- Clothed: lost 1994, thin 4565, soft 2024 px in 26 clusters. Bare: lost 3664, thin 6915, soft 3444 px in 19
  clusters. The freckle step changed none of these numbers. s11 changed only the glove-edge cluster (C11).
- All the clusters are intended:
  - Face lock redraw, with the bangs around it (s3/s3b): C00, B00, B01.
  - Hair strand lines restored from v12, and the ghost edge beside the hanging lock in front of the face removed
    (s1/s9e/s9g; 1-7 px each): C01-C03.
  - Nostril removed (s3c): C04, B02.
  - V-neck wedge (s4f/s9r): C05, B04.
  - Bare shoulder outline (s4/s9h): B03.
  - Hair/arm junction (s4/s9c): C06, B05.
  - Underbust specks (s4f): C07, B06.
  - Shorts rear outline (s2/s5d): C08.
  - Forearm halo (s9e): C09.
  - Tuft and groin wedge (s7b/s7c): C10, B08, B09.
  - Glove edge, now one crisp black line, with the s11 tab removed (s5e/s9s/s9v/s11): C11, C12.
  - Buttock contour (s2): C13, B10.
  - Dark square v13 body freckles erased (DECISIONS B; the "lost" pixels are the old dots): C14, C16, B07, B12, B13.
  - Doubled line removed at the thigh front and knee (s6a/s8c/s9m/s9w): C15, C17, C18, B11, B14, B15.
  - Far-leg sliver hidden (s6a): C19, B16.
  - Feet rebuilt (bare = clothed minus the flip-flop), with the halo cleaned (s9a/s9p/s9q): C20-C25, B17, B18.
- No outline got lighter, thinner or softer anywhere else. Every step checks that no ink pixel is lightened:
  - s9y and s9z report 0 ink pixels lightened.
  - s11 lightened only the 4 px stray jog under the old glove notch, a removed mark and not an outline. It kept the
    luminance of every outline anti-aliasing pixel.
  - The freckle tool reports 0 changed pixels outside its areas and in its protect polygons.
  - It reports 0 pixels that were identical in both images before and differ after.
- Shared skin: no pixel that was identical in clothed and bare at s9z differs now, except one glove-line
  anti-aliasing pixel at (728,1139). It was a grey outline pixel in both images; in the clothed image it now blends
  into the red glove.

## Observations for the lead (not changed)
- At overview scale (the 0.3x whole-figure compare), the dense part of the bare buttock field reads as a soft brown
  haze on the pale skin. At 1x and 3x it reads as separate freckles. This is the tool's calibrated density, the same
  as the clothed crescent and the back view, and DECISIONS B forbids own freckle rendering, so it was not retuned
  here. Flagged in case the user's sheet is viewed small.
- The shoulder top in the bare image has a soft vertical highlight streak inherited from v13 (x ~800, y 460-540).
  It is form light, not a seam, and was left as is.
