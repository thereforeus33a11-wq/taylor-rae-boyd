# herleft v14a: notes

These are the her-left view's deliverables, a strict 90° profile facing image-left. This is the master side view, and her-right mirrors it.

| file | contents |
|---|---|
| clothed_v14a.png | clothed image, 1664x2496 |
| bare_v14a.png | bare image, 1664x2496 |

The geometry is unchanged from v13: the crown is at y≈97 and the soles at y≈2399. Every step is a script in this folder and runs in this order:

1. stage1: tan layers
2. stage2: breast, pale masks, form-preserving pale map, areola
3. stage3: feet
4. stage4: clothed composite, garment and line repairs
5. stage5: ink-preserving background clean, tuft, post fixes. Output is w/pre_c.png and w/pre_b.png.
6. stage6: freckles with the shared tool, then the deliverables.

The input layers are the v13 tan layers (fix13/herleft/w/Kc_tan.png and Kb_tan.png). They predate the v13 freckle pass, so the v13 body freckles are not in v14 at all and no inpainting was needed.

## Freckles (DECISIONS B)

**Pending.** The shared tool (fix14/freckles) had not written READY when this round was returned (last checked 21:01 UTC), so no freckles are drawn yet, and clothed_v14a.png and bare_v14a.png do not exist yet. DECISIONS B allows no other freckle renderer.

To finish:
1. Run `python3 stage6.py` here. It asserts READY and runs `F.apply_view(view, c, b, erase=False, maps_dir=freckles/maps)` with the her-left seeds 14707 (buttock) and 14808 (shoulder). It prints the acceptance list and writes clothed_v14a.png, bare_v14a.png and w/freckles_herleft.json.
2. Run `python3 tools/compare14.py ../../fix13/herleft/clothed_v13.png ../../fix13/herleft/bare_v13.png clothed_v14a.png bare_v14a.png .`
3. Run `python3 w/fill_notes.py`, which replaces this section with the results.

erase=False is right: the pre-freckle images are built from the v13 tan layers, which predate the v13 freckle pass.

A dry run with the tool version of 20:44 passed 20 of 20 checks. It gave one natural field per buttock cheek that crosses the tan line, and a light shoulder dusting that crosses the sleeve tan line. The tool has been edited since, so that result does not carry over.

## Review items (review13_findings.md)

Status words:
- **fixed**: done and checked at 3-6x.
- **not changed**: left as is, with the reason.
- **open**: still to do.

### What the v13 artist listed as open
- **Under-jaw black wedge (790,390,830,430).** Not changed. DECISIONS F keeps it because her-right has the same shadow.
- **Glove left edge, clothed (836,1165,848,1215).** Fixed. The edge was re-stroked along a smoothed centre, and the skin fringe was refilled (stage4 clean_edge).
- **Clothed heel rim band (948,2320,958,2345).** Fixed in both images. The heel-back rim band was rebuilt with a smooth sub-pixel inner edge (stage3 heel_rim).
- **Bare finger outlines (830,1240,940,1300).** Fixed. They were re-inked black, then deblocked (stage1). The fingers below the glove now share the same pixels in both images.
- **Bare far foot (640,2280,720,2335).** Fixed. The bare feet are the clothed feet with the flip-flops removed (DECISIONS E): same silhouette, same toes, and the sole is on the footbed line.
- **Shorts waistband corner nub (665,1078,672,1086).** Fixed. The front corner was rebuilt from the measured top line (s4fix.waist_corner).
- **Hip tan zone layout (consistency risk).** Not changed. It stays as one smooth leg-opening band plus the back crescent, as spec 7-USER requires. Her-right mirrors this view.
- **No collar or neck tan band.** Not changed for the clothed neck: it is visible skin, so it stays tan. In the bare image the neckline tan line is now a crisp step at the collar's skin edge (stage2).
- **Doubled-looking front thigh and shin lines (680,1200,850,2200).** Fixed. DECISIONS E says the far leg shows only at the lower shin, ankle and far foot.
  - The far-leg sliver is hidden along the thigh, knee and shin (farleg.py).
  - The far shin line now comes out smoothly at y≈2050, with a sub-pixel, smoothed centre and the same 3 px weight as the original line below it. It joins that line with no seam.
  - A small spur where the old line forked off below the knee (795-806,1758-1781) was removed, and the near line was redrawn there.

### Realism lens
- **High: bare front-thigh "boy-short" tab (735,1110,800,1215).** Fixed. One smooth leg-opening band runs 18 px outside the leg opening, from the crotch to the side hem and under the hand, into one smooth crescent curve. There is no step at the cuff flap.
- **High: clothed crescent almost free of freckles.** See the Freckles section.
- **Medium: clothed cuff zig-zag strip (745,1112,790,1182).** Fixed with the same smooth band. The cuff flap lies over it.
- **Medium: bare dots in a row along the tan line (940,1138,994,1165).** Fixed. The v13 dots are gone, and the new field is in the Freckles section.
- **Medium: dark clump on the upper buttock (976,1058,997,1088).** Fixed. The v13 dots are gone, and the grey dot at (977-983,1065-1071) was filled.
- **Medium: bare grey-lavender band at the back of the shoulder (938,462,962,566).** Fixed. Skin now runs to the contour, with one thin rim (stage1 shoulder_rim).
  - That fix had cut the back-of-arm contour into a stub at y≈562. The line now runs on and merges, tapering, into the shoulder contour at y≈535, as in v12 and v13 and under the clothed sleeve.
- **Medium: pubic hair not readable (668,1045,706,1165).** Fixed. The old haze was removed. The tuft was redrawn as cream wisps (cores #E4D0AA, edges #C4A886) at and slightly past the mons contour.
  - Its layout, sizes and colours are her-right's s7c_tuft.py rules mirrored (u = 1663 - x), so the two side views agree.
  - The wisps cross the outline by design (DECISIONS E). The outline itself is continuous under them.
- **Low: boxy breast, nipple too high, unpigmented (655,553,700,628).** Fixed. There is a new contour with its apex at the nipple (y 600), inside the shirt silhouette. The areola is a pinkish-brown cap at the apex, not a donut, with a small, slightly darker nipple.
- **Low: compressed shading on the pale chest and shoulder.** Fixed. The pale map keeps the skin's local light and shadow, with gain 1.22 against the base tone change.
  - The highlight oval on the upper chest, which this made hard-edged, was softened (stage5 softhl).
- **Low: pink dotted sleeve-hem ghost (835,562,945,588).** Fixed. It is gone in v14, checked at 3x.
- **Low: four lone shoulder specks.** Fixed. The v13 dots are gone, and the new dusting is in the Freckles section.
- **Low: pale wedge at the gluteal fold (945,1285,977,1315).** Fixed in both images.
  - The two rim bands taper into the cusp, and a short tapered crease makes it the darkest point.
  - The fill above the crease had picked up the old rim's lavender. It now has the warm chroma of the skin next to it.
  - The rim's inner edge below the fold now tapers as one smooth curve, with no 1 px steps.
- **Low: clothed tuft was 2-3 cream pixels (668,1050,684,1072).** Fixed. A few cream wisps show at the belly contour above the waistband. They are clipped at the waistband's top edge.
- **Low: tan skin at the clothed hem's front tip (664,608,680,624).** Fixed. The underbust band runs to the breast contour in both images.

### Linework lens
- **High: ahoge outline faded and dashed (clothed and bare).** Fixed. The v13 bg_clean blur was replaced by an ink-preserving clean (stage5 newclean). The ahoge outline is black and crisp again, as in v12.
- **High: blurred hair-lock tips by the chin (clothed and bare, 712,400,800,492).** Fixed by the same clean.
- **Medium: thin hair strands in front of the face (655,200,705,415).** Fixed. The blurry fringe is gone, and the edge is v12-crisp.
- **Medium: soft back hair edge and tips (1010,580,1112,890).** Fixed by the same clean.
- **Medium: soft collar and chest silhouette, ragged collar tip (660,470,810,615).** Fixed.
  - The edges are crisp again.
  - The collar's lower edge was re-stroked anti-aliased.
  - The collar tip matches v12.
- **Medium: flat light-blue patch left of the glove cuff, glove outline missing (830,1072,866,1097).** Fixed.
  - The glove's own outline is back.
  - Each row of the shorts, cuff band and hem now continues flat in its own cel colour, as in v12, up to that outline.
  - Nothing is copied or stretched across the gap. An earlier v14 try that copied texture had made a repeated fold line, and it was replaced.
- **Medium: dashed ghost line under the visor brim (710,209,834,225).** Fixed. It is gone.
- **Medium: sleeve-band ghost on the bare arm (908,561,946,581 and 834,572,860,590, plus a speck at 865,572).** Fixed.
- **Medium: bare mound silhouette broken and speckled by tuft pixels (666,1045,700,1170).** Fixed. The old speckle was removed and the contour is continuous. The new wisps are drawn over it, as described above.
- **Medium: ragged glove right edge (936,1098,954,1232).** Fixed with stage4 clean_edge.
- **Medium: stair-stepped glove left edge and light chips (822,1100,860,1256).** Fixed.
  - The edge was re-stroked.
  - The chip at (834-840,1197-1203) was re-inked.
  - The chip at (850-858,1243-1252) is gone.
- **Medium: underbust dashes, abrupt crease, flat pink block, orange speck, humped tan edge (662,608,700,648), clothed and bare.** Fixed. The dashes were removed, the crease is one tapered stroke, and the band runs to the contour with a smooth edge.
- **Medium: halo outside the bare hand line (822,1136,838,1202).** Fixed with stage1 hand_halo.
- **Medium: aliased instep top line and white speck (736,2252,826,2336).** Fixed in both images.
  - The speck was filled.
  - The line was re-stroked AA along one smoothed shared centre line.
  - The rim was rebuilt from its own profile.
  - The bare and clothed versions now agree.
- **Medium: soft neckline smear and blurry clavicle in the bare image (745,455,905,512).** Fixed. The neckline is a crisp step at the collar edge, and the clavicle was re-inked and sharpened.
- **Low: hard square shoulder freckles.** Fixed. The v13 dots are gone; see Freckles.
- **Low: streaky back-of-shoulder band, dark pixel and ghost curve (934,496,960,550).** Fixed with shoulder_rim.
- **Low: dotted mauve ghost line inside the buttock rim (948,1008,1006,1106).** Fixed. The rim band was re-rendered from its own median profile (rim_rebuild).
- **Low: hard square buttock freckles.** Fixed. The v13 dots are gone; see Freckles.
- **Low: soft, airbrushed bare hand (850,1100,946,1242).** Partly fixed. The outlines are now black and crisp (re-ink, deblock). The knuckle sharpen is clamped to the 5x5 input range, so there is no light fringe beside the finger lines. The interior shading is still the base art.
- **Low: soft bare bangs (700,115,836,260).** Partly fixed.
  - The hair strands were re-inked and sharpened. The sharpen is clamped to each pixel's 3x3 input range, so it leaves no light fringe beside a strand (DECISIONS D). An earlier v14 pass had left such fringes, and the final sweep caught them.
  - The eyebrow and eye (720-806, 234-268) are left exactly as in v13 (DECISIONS F).
  - The strand detail is from the base and still a little softer than v12. Still open as minor polish; the face is out of scope.
- **Low: smeared toe creases, olive speck, brown blob (688,2326,792,2366).** Fixed. The bare toes come from the clothed drawing, with crisp creases and no specks.
- **Low: colour noise at the ankle front, faded ankle crease (846,2210,868,2252).** Fixed. The rebuilt feet have smooth skin and the crisp crease from the clothed image.
- **Low: sleeve tip running into the arm outline, white speck, tan blob (938,553,962,600).** Fixed with s4fix.sleeve_tip.
- **Low: S-lobe on the crescent's lower edge (942,1138,1014,1204).** Fixed. It is one smooth crescent curve in both images.
- **Low: waist band edge and waistband top line staircases, cream specks (672,996,748,1068).** Fixed. The band edge is sub-pixel, and the specks were cleaned.
- **Low: back-thigh rim notch and residual line (946,1394,964,1408), both images.** Fixed. The interpolation was redone, and the 1-row jog in the outline at y 1400 was morphed out at sub-pixel level.
- **Low: blocky base texture (718,1138,882,1342, hip, foot, back of hand).** Partly fixed.
  - The hand and thigh areas were deblocked.
  - The feet and ankle were rebuilt from the clothed drawing.
  - Faint base texture is left on the upper thigh. It is visible only with a contrast boost.
- **Low: stair-stepped sole-rim bands and footbed notch (648,2304,762,2380).** Fixed. The old bands went back to tan, one new smooth sole band was painted in both images, and the notch was filled.
- **Low: doubled streak under the near-foot strap (742,2334,812,2370).** Fixed. The skin side was refilled and the line re-stroked (restroke_edge).
- **Low: band-aid halo (768,1618,850,1724).** Fixed with stage1 bandaid_halo, in both images.
- **Low: doubled front thigh and shin outlines (690,1420,830,2040).** Fixed. The far leg is hidden; see the first section.

### On-model lens
- **Medium: clothed crescent under-freckled, and the bare field reads as two clusters.** See Freckles.
- **Medium: clothed tuft wisps gone (665,1028,700,1070).** Fixed; see above.
- **Medium: bare tuft low contrast, nothing past the mons (668,1040,716,1182).** Fixed; see above.
- **Low: nipple poking through the shirt silhouette (660,553,684,588).** Fixed. The apex is at y 600, inside the shirt.
- **Low: bare feet 12-15 px lower than the clothed feet (625,2285,970,2392).** Fixed. They are the clothed feet without the flip-flops.
- **Low: hip tan line stepping at the cuff (690,1105,860,1222).** Fixed with the smooth leg-opening band.
- **Low: waistband front spike (670,1072,686,1092).** Fixed.
- **Low: visor brim too long (678,135,845,218).** Not changed. Out of scope (DECISIONS F).
- **Low: cross-view mismatch with her-right.** Her-right mirrors this view (DECISIONS). The tuft and navel use her-right's own s7a/s7c parameters mirrored. The freckles come from the shared tool's maps (her-right uses the mirrored her-left map with its own seed).

## Also fixed in v14 (found in this round's sweeps)
- **Navel in profile (DECISIONS E).** A small notch in the belly contour, with the piercing through its upper rim: a silver ball above and a red gem below. The geometry is her-right's s7a_navel.py mirrored.
- **Belly contour.** The dashed line was redrawn as one tapered stroke. The row-929 seam and contour jog were removed.
- **Nostril.** No nostril stroke (DECISIONS E). Both images.
- **Forearm.** A v14 regression, where the waist pale band crossed the forearm, was caught by the regression guard and fixed.
- **Bare heel back line.** The heel stroke started 1.4 px off the drawn line, and the cut-out polygon clipped the line's anti-aliasing above y 2318. Both are fixed, and the line is continuous.
- **Bare near-sole bottom line (770-946, 2355-2375).** Redrawn smooth. This removed the lumps, a light gap at x 929, and a brown strip.
  - Its weight is 4.5 px, so it is not thinner than v13's soft 4.6-4.9 px line (DECISIONS A). A first redraw at 3.5 px was caught by the line-weight guard and replaced.
  - The toe underside, which comes from the clothed drawing at 3.3 px, got +1 px on the background side. The whole bare sole silhouette now has one weight, about 4.3-4.5 px.
- **Bare far-foot top line.** The nub where it joins the near-leg line was removed.
- **Small specks.** On the thigh, the heel, the far foot, the glove corner, and a tan tick on the crescent.
- **Bare neck-to-shoulder contour (752-800, 498-510).** The old v12 tick there had merged into the outline as a doubled, smudged stretch, 6-8 px wide with a brown middle. It was redrawn as one clean line along a curve fitted through the clean rows on both sides, with the background side cleared (vline.redraw2).
- **Shin line below the knee (790-806, 1752-1788), both images.** The v14 spur fix had left the outer edge jittering by up to 0.6 px (old-line pixels outside the new line) and grey specks in the rim band. The stretch was rebuilt from the median cross-profile (background, ink, rim, skin) of the clean rows above and below, blended by row, along one smooth sub-pixel edge, with 6-row blends at both ends (vline.profile_rebuild).
- **Skin-coloured specks outside the outlines.** Peach pixels sat on the background side of the arm's back line (945-950, 913-930) in both images, and of the nipple bump (655-657, 587-612) in the bare image. There were also warm single pixels at the steps of the front thigh and shin lines, where the far-leg sliver used to touch them. Each pixel on the background side of the body outlines that is off the ink-to-background colour line was set to the ink/background mix of the same luminance (vline.fringe_fix). This keeps the anti-aliasing, and nothing gets lighter.

## Regression guard (DECISIONS A)
`tools/guard.py` compares v13 and v14 pixel by pixel. It flags ink that was lost, made lighter, or made thinner, and writes amplified difference maps to w/guard_c.png and w/guard_b.png. A second check maps every skin pixel that changed by more than 10 in luminance (w/skin_delta.png). Every flagged region was looked at in a 3-6x crop.

Intended changes (removals or redraws):
- far-leg sliver
- shin spur
- bare feet rebuilt from the clothed feet
- breast contour
- navel notch
- waistband spike
- cuff gap
- re-stroked instep, strap, collar and heel lines

Weight checks:
- `tools/weight.py` compares the mean ink width per 32x32 block (ink coverage divided by half the edge length) and lists blocks that are more than 15% thinner than v13. Each listed block was also measured with cross-line profiles and looked at in a 4x crop.
  - It caught the bare sole and toe line, which were then thickened (see above).
  - The remaining listed blocks were checked: the far-leg hide, the breast and underbust, and the rebuilt far foot. In the others, v13's line was blurred over more pixels, and the v14 line has the same weight in profile but is crisp: the heel back (3.9-4.0 px in both), the collar, the hair tips and the ahoge.
  - The far shin line is 3.0 px, matching the original line below it.
- Where v13 looked "wider", it was the v13 blur. v14 is crisp at the v12 weight.

Other checks:
- No new pale band on the arm, and no other pale-map leak.
- Neck and forearm changes are edge sharpening only.

The final full 3x tile sweep of both images found no remaining glitch, smudge, speck, ghost line, halo or seam.

## Still open
- Bare bangs: the strand detail is slightly softer than v12. This is minor, and the face is out of scope.
- Faint base texture on the upper thigh, visible only with a contrast boost.
- The bare hand's interior shading is the base's softer painting. The outlines are crisp.

## Compare images
- compare_clothed_v13_v14a.png and compare_bare_v13_v14a.png: the whole figure, v13 on the left and v14a on the right.
- compare_details_v13_v14a_1.png to _3.png, detail crops:
  - face and nostril
  - breast and areola
  - collar and neckline
  - shoulder and back of arm
  - navel and piercing
  - waist and tuft
  - glove and cuff
  - buttock and crescent
  - gluteal fold
  - knee and far leg
  - feet and instep
