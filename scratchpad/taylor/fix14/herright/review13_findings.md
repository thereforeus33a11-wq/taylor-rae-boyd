# Review of herright v13 (three independent reviewers)

Images reviewed: /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herright/clothed_v13.png and /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herright/bare_v13.png

## What the v13 artist says is still open

- Far-leg sliver in front of the near knee and shin (895-935, 1560-1820), inherited from her-left's leg overlap and kept for parity. At zoom it reads a little like a doubled front contour.
- Hair/arm boundary: a small dark tick where the hair line starts (712-718, 586-596), and a slightly heavy merge where the two lines join (700-712, 700-715).
- Bare tuft wedge between the groin crease and the belly contour (950-1000, 1060-1180) has a faint whitish haze inherited from her-left's tuft layer.
- Bare shoulder outline is a bit softer than the other ink lines (705-760, 450-560), the same as in her-left.
- The form-shading transfer covers only the hip box (620,940,1010,1330) and chest box (640,430,1010,800). The pale glove area and the crescent under the fingers keep their existing shading.
- Shorts' rear edge is slightly soft where the white sliver was removed (655-720, 990-1050).

## Lens: realism

**Verdict:** Not yet. The main freckle complaint is mostly fixed: there is no longer a stencilled band under the hem, the dots form one soft clumped field over the whole visible buttock that carries a little onto the tan, and no field edge follows a hem. Every tan line matches the clothing exactly (skin outside the garments is pixel-identical in both images, and the flip-flop strap, glove and sleeve marks line up). The hand has five digits and the near foot five toes. But the new pale-skin-only re-shade left a muddy smudge in the waist band, and v12 was clean there. Other problems remain: the bare back of the hand is a flat beige fill, the profile pubic tuft reads as a grey-white haze, the buttock outline has a kink, the far shin shows as a doubled contour, and the freckles are so small and faint that at 1x they read as dust. These are the smudge, glitch and patchwork faults the user has rejected before.

### high
- [clothed_v13.png box [802, 954, 832, 982]] Muddy olive-brown smudge inside the pale waist band, just in front of the forearm. It is about 16 px wide and drawn with hard sides: at x 810-826 the band is (208,162,129), against (227,192,165) on its left and (242,204,176) on its right. The tan directly above it is not darkened at all. A real cast or core shadow darkens tan and untanned skin alike and continues across the tan line, so a dark blotch confined to the pale strip reads as dirt. The cause is s8_form.py: its luminance ratio is gated by the pale map, so shading added to covered skin stops dead at every tan line. v12 was clean here, so this is a regression.
- [bare_v13.png box [802, 954, 832, 982]] The same waist-band smudge appears in the bare image: a darker olive patch confined to the untanned band, with no matching shadow on the tan above. It does not follow the body's lighting, so it reads as a stain, not form. It comes from the pale-gated form transfer, and the same gating also makes the groin and buttock core shadows begin and end exactly at tan lines.

### medium
- [bare_v13.png box [745, 1100, 808, 1242]] The glove-covered back of the hand is a flat fill: luminance p50 = 209 and p95 = 210, std 5.7, against std 7.1 on the tanned forearm. A real hand shows knuckle bumps, extensor tendons, metacarpal planes and a shadow side even when it is untanned. As drawn, the near hand reads as a beige glove or cut-out laid over the equally pale hip, which spec 8b forbids. The form transfer skipped the hand.
- [bare_v13.png box [958, 1040, 995, 1178]] The profile pubic hair is a faint grey-lavender translucent wedge between the groin crease and the front contour, at about (187,155,143) and (196,177,166), with a few barely visible cream scribbles. It spans 126 px tall but only 26 px wide (tuft layer bbox 963-989 x 1045-1171). Real pubic hair in profile is a soft tuft of distinct cream-blonde strands on the mons, and some strands break the skin silhouette against the background. It is never a desaturated haze inside the outline. The front view's tuft has clearly visible cream strands, so the two views are inconsistent.
- [bare_v13.png box [639, 1112, 656, 1138]] The buttock's back outline has a step. The upper stroke ends with a dark dot at (650,1120), and the next stroke starts about 5 px further out at (643,1125). A gluteal contour is one smooth convex curve, so a kink in the silhouette reads as a glitch.
- [clothed_v13.png box [639, 1112, 656, 1140]] The same outline kink shows on the shorts and buttock back contour at y 1120-1130. Denim stretched over a buttock follows a smooth curve and cannot form a stair-step.
- [bare_v13.png box [880, 1430, 960, 1720]] The far leg shows as an evenly offset ghost strip with its own black outline along the near leg's front contour. The two ink lines sit only 4-8 px apart from the thigh (y 1440) through the knee, so they read as a doubled outline. The strip then widens to 15-20 px down the shin to the ankle (812-860, 1720-2230). A real far leg is not an exact parallel offset of the near one: its knee and shin contours diverge from the near leg's. As drawn, it reads as a registration error.
- [clothed_v13.png box [880, 1430, 960, 1720]] The same doubled front contour from the far-leg sliver appears in the clothed image, from the thigh through the knee, continuing down the shin.
- [bare_v13.png box [645, 1035, 728, 1300]] The buttock freckles are too small and faint to read as freckles at 1x: median dot area is about 2 px with median contrast 25 luminance, against about 3 px and 38 on the back view's buttocks. The original side-back close-up 3401617f shows a dense, clearly visible speckle. The visible gradient is also steep. Of the 34 field dots outside the hand, 17 sit in the 90-px zone around the tan line (y 1150-1240), only 7 are on the whole upper buttock, and 2 sit below the zone. At normal size the upper buttock looks clean and the lower dots look like dust, so the user's 'only on the lower buttocks' impression partly survives. Natural ephelides are visible tan-brown flecks of mixed size, not sub-2-px specks.

### low
- [bare_v13.png box [755, 465, 797, 525]] The shoulder 'dusting' is 4 faint dots, and three of them form a tidy vertical line at (761,508), (763,514) and (765,519). A natural dusting is scattered, not in a row. These dots also sit on skin that the crop-top sleeve covers (pale), while the sun-exposed tanned upper arm just below the sleeve has only 2 dots. Real freckles are fewer under a sleeve, not more. The front view shows a much fuller dusting on the shoulder tops.
- [clothed_v13.png box [825, 1105, 862, 1160]] Isolated freckles on the side of the hip in front of the glove, at (830,1123), (836,1149), (841,1148) and (857,1112), the darkest dots in the image. In the clothed view they are the only dots in front of the glove, more than 100 px from the visible field behind it, so they read as stray specks. A natural field thins out gradually and does not leave lone outliers.
- [bare_v13.png box [825, 1105, 862, 1160]] The same isolated side-hip freckles appear in the bare image, cut off from the rest of the field.
- [clothed_v13.png box [878, 1104, 910, 1178]] The tan line copies a stair-step in the shorts' leg opening. The plain rear hem sits at y about 1100, and the cuff then drops vertically to about 1200, so the tan line has a 40-px vertical jog with tight corners at x 890-900. A real leg-opening edge is one continuous smooth loop that shifts as she moves, so shorts tan lines are smooth curves, not a stencil of the cuff's corner.
- [bare_v13.png box [878, 1104, 910, 1178]] The same stencil-like vertical step in the tan line at the side of the hip shows in the bare image, so the tan reads as cut around a garment corner, not a natural fade line.
- [bare_v13.png box [962, 552, 1002, 600]] The areola is almost invisible: only the nipple bump has a faint pinkish tint, and the surrounding skin is the same pale as the rest of the breast. A real areola is pigmented and shows even more on untanned skin, so in profile it would appear as a slightly darker, pinker cap on the breast apex. The front view v13 draws a clear pink areola, so the two views are inconsistent.
- [bare_v13.png box [985, 855, 1005, 908]] There is no navel dimple. The belly contour is a straight line, and the piercing ball and gem are stuck directly onto the outline. In a real profile the navel makes a small notch in the contour, and the piercing passes through the navel's upper rim.
- [bare_v13.png box [935, 2275, 1055, 2335]] The far foot's toes sit about 9-10 px lower in the bare image than in the clothed one: the toe top is at y 2303 in bare against 2293-2296 in clothed at x 1000. The near foot keeps the same height. The bare reference should show the same body pose as the clothed image, so one foot shifting while the other does not makes the two images inconsistent.
- [clothed_v13.png box [884, 494, 916, 523]] A sliver of tan chest skin shows inside the V-neck, but it lies outside the bare body's chest contour: at (890,505) clothed shows skin (191,120,111) where bare shows ink or background. Skin visible through a neckline must be the same skin as in the bare image, so the clothed and bare silhouettes disagree here by a few px.

## Lens: linework

**Verdict:** No. The user would not accept these images yet. The new face lock is pasted in with a soft, unlined edge that smears beige over the cheek and jaw shadow, and it ends in a blunt, square-cut tip. In the bare image the buttock/lower-back contour is broken: the line jogs at y≈1120, there is a knot at y≈1175, and the bg_clean flood replaced the rim light inside the outline with flat background grey, so the skin looks detached from the line. The clothed shorts edge has the same break. On top of that, outlines across the figure are beaded and stair-stepped where v12's were smooth, and there are smudges and seams: a brown blotch at the waist, a dark rectangular patch on the upper arm, a jog and blob where the hair meets the arm, a ghost sleeve-hem line and a sleeve-grey band on the bare shoulder, a ragged unlined shorts hem and a scratchy tuft haze. These are the glitch, smudge and patchwork problems the user has rejected before.

### high
- [clothed_v13.png box [815, 340, 895, 453]] Face lock pasted with a soft alpha edge. Its upper-left side has no ink line and fades as a blurry beige smear into the cheek and over the black jaw-shadow wedge. The tip ends in a blunt, square cut with no taper or outline (815-832, 435-452).
- [bare_v13.png box [815, 340, 895, 453]] Same face-lock defect as the clothed image: an unlined, blurred left edge smearing over the cheek and jaw shadow, and a blunt, square-cut tip with no taper.
- [bare_v13.png box [645, 995, 732, 1176]] The background flood (bg_clean) leaked inside the buttock/lower-back outline. The lavender rim band between the black line and the skin is now flat background grey (201,201,202), about 435 px. The skin fill has a ragged edge and looks detached from the outline. Her-left v13 is clean here.
- [bare_v13.png box [641, 1113, 662, 1136]] Broken buttock contour: the black line stops at about (657,1120) and restarts about 8 px further left at (648,1125), leaving a stepped jog with a grey wedge. This is new; her-left v13 has an unbroken line here.

### medium
- [bare_v13.png box [642, 1166, 655, 1182]] Dark knot or blob on the buttock outline, with a grey smear interrupting the rim band. Not present in her-left.
- [clothed_v13.png box [641, 1114, 662, 1137]] Broken outline on the shorts' rear edge: the line jogs and gaps, with a grey/white notch where the shorts meet the buttock. Her-left v13 is clean here.
- [clothed_v13.png box [642, 1166, 655, 1182]] Dark knot in the buttock outline, with the rim band interrupted.
- [clothed_v13.png box [700, 1098, 730, 1128]] The shorts' rear hem bottom edge has no ink line from x 705 to 727 and a ragged boundary against the skin. A thin grey vertical stray line ending in a speck (709-713, 1105-1127) is left from the white-sliver removal.
- [clothed_v13.png box [676, 1000, 720, 1042]] Ghost outline where the white sliver was removed: a faint grey second line runs parallel outside the shorts' rear-top outline, and there is a stair-step notch at (712-718, 1003-1012).
- [clothed_v13.png box [808, 958, 830, 980]] Soft brown smudge from the form-shading transfer on the pale waistband just in front of the forearm, plus a small white tick at (812-818, 972-977) above the waistband line. Not in her-left.
- [bare_v13.png box [808, 958, 830, 1002]] A blurry brown oval blotch from the form-shading transfer sits on the pale hip skin beside the forearm and reads as a smudge. Not in her-left.
- [clothed_v13.png box [721, 582, 737, 624]] Visible patch on the upper arm just below the sleeve tan line: a darker rectangle with a hard vertical edge at x≈734 and a horizontal edge at y≈613, plus a pale diagonal tick (723-733, 613-622).
- [bare_v13.png box [721, 582, 737, 624]] The same darker rectangular patch, with a hard vertical edge and a pale tick, on the upper arm below the tan line.
- [clothed_v13.png box [704, 636, 722, 726]] Hair/arm boundary line: from y 640 to 695 it turns soft greyish-brown, then at y≈700 it jogs about 4 px left into a heavier black segment, so it reads as a doubled, kinked outline.
- [bare_v13.png box [704, 636, 722, 726]] The same soft-then-jogging, doubled hair/arm boundary line.
- [clothed_v13.png box [699, 583, 716, 602]] Black blob where the hair, sleeve and arm lines meet, next to a pale beige blotch inside the dark hair (700-708, 585-598).
- [bare_v13.png box [699, 583, 716, 602]] The same black blob and pale blotch at the hair/arm junction.
- [bare_v13.png box [700, 455, 724, 565]] A lavender-grey band inside the bare shoulder's outline reads as a leftover of the white sleeve's rim and shading. The outline there is soft and doubled (black line plus a grey line) compared with the other ink.
- [bare_v13.png box [798, 566, 830, 592]] Ghost of the sleeve hem: a faint red-brown dashed diagonal line on the front of the upper arm just above the tan line. This is the part of the stitch remnant that was not removed.
- [clothed_v13.png box [745, 18, 912, 100]] The ahoge outline is beaded: alternating dark and light dots along a stair-stepped edge. This aliasing is inherited from her-left v13 and appears along the whole hair silhouette. v12 had smooth antialiased lines.
- [clothed_v13.png box [955, 190, 1012, 420]] The outer hair contour in front of the face is beaded and dotted rather than a solid line; the hanging strand tips under the chin (840-955, 410-485) are the same.
- [clothed_v13.png box [560, 720, 700, 890]] Hair-tip outlines at the back are beaded and stair-stepped.
- [clothed_v13.png box [895, 1250, 975, 1830]] The front contours of the thigh, knee and shin (including the outer far-leg line) are beaded and jagged; the back-leg contour (690-740, 1290-1650) is the same.
- [bare_v13.png box [745, 18, 912, 100]] Beaded, stair-stepped ahoge outline, more pronounced than in her-left's bare image. The same beading runs along the hair silhouette (955-1012, 190-420) and the hair tips (560-700, 720-890).
- [bare_v13.png box [895, 1250, 975, 1830]] The front leg contours are beaded and jagged; the back-leg contour (690-740, 1290-1650) is the same.
- [bare_v13.png box [950, 1035, 995, 1185]] The pubic tuft wedge is scratchy, disordered cream strokes over a whitish haze. It reads as stray marks or a smear rather than clean linework.

### low
- [clothed_v13.png box [658, 1052, 688, 1094]] Blotchy darker patch and a white tick (667-671, 1078-1083) inside the denim near the shorts' back corner. Not in her-left.
- [bare_v13.png box [758, 465, 774, 524]] Three isolated dark dots in a vertical row on the shoulder cap, plus one at about (771,471). They read as stray specks rather than freckles.
- [clothed_v13.png box [966, 1040, 992, 1068]] The cream wisps above the front waistband read as random scratches, and some cross the waistband's black outline at the front corner.
- [bare_v13.png box [932, 224, 965, 236]] A faint horizontal seam across the face lock at y≈228-232, where the lock was ramped into the bangs. The strand texture changes abruptly there.
- [clothed_v13.png box [925, 212, 966, 236]] The under-visor shadow on the new lock is a rectangle with a ruler-straight bottom edge and a sharp corner. It looks mechanical and patch-like.
- [clothed_v13.png box [836, 207, 902, 222]] The edge of the under-visor shadow band on the hair is stair-stepped into short dashes.
- [clothed_v13.png box [877, 415, 888, 437]] The hanging hair strand under the chin lost the thin ink line on its right edge (eaten by the background flood), so the strand butts straight onto the background.
- [bare_v13.png box [877, 415, 888, 437]] Same missing ink line on the right edge of the under-chin hair strand.
- [clothed_v13.png box [760, 469, 771, 476]] A new gap breaks the grey fold line inside the sleeve; it is continuous in her-left.
- [clothed_v13.png box [968, 635, 979, 645]] Dark specks on the underbust crease line.
- [clothed_v13.png box [716, 1142, 724, 1154]] Dark smudge where the glove's left outline meets the buttock tan edge.
- [bare_v13.png box [716, 1142, 724, 1154]] Grey smudge where the hand's back outline meets the tan edge.
- [bare_v13.png box [721, 1158, 729, 1190]] A lavender/grey rim sliver remains inside the bare hand's back edge, below the area that was repainted.
- [clothed_v13.png box [709, 1205, 716, 1226]] Grey-brown specks along the glove's left outline, on the buttock skin.
- [clothed_v13.png box [664, 1148, 714, 1190]] Some freckle dots are very dark, square and hard-edged, for example at about (708,1154), (709,1174), (668,1186) and (837,1149) beside the glove. They read as dirt specks rather than soft freckles.
- [clothed_v13.png box [697, 1393, 712, 1407]] Horizontal seam on the back-of-thigh outline: the rim band and the skin edge step sideways at y≈1400, with a faint grey tick across the rim. Inherited from her-left.
- [bare_v13.png box [697, 1393, 712, 1407]] The same horizontal seam step in the back-of-thigh outline and rim at y≈1400.
- [clothed_v13.png box [854, 1760, 867, 1778]] The near-leg front outline forks into a small doubled tick inside the lavender rim, just below the knee.
- [bare_v13.png box [854, 1760, 867, 1778]] The same forked tick in the near-leg front outline below the knee.
- [bare_v13.png box [868, 1450, 952, 1830]] The far-leg sliver in front of the near thigh and shin makes the front contour read as doubled: black line, rim, skin strip, then a second beaded line. The artist acknowledged this as inherited.
- [bare_v13.png box [962, 1181, 973, 1192]] The lavender rim band inside the thigh-front outline starts with a squared-off block at the groin instead of tapering in.
- [clothed_v13.png box [960, 1195, 971, 1205]] The thigh-front rim band starts as a squared block below the shorts' front corner.
- [clothed_v13.png box [814, 775, 832, 885]] A lavender-white glow sits outside the ink line on the torso side of the arm-torso gap and bleeds softly into the skin (inherited halo).

## Lens: onmodel

**Verdict:** Not yet acceptable. The geometry is right: both images are an exact mirror of her-left v13, so heights, legs, butt shape and shorts height match. The clothed and bare images agree outside the clothing except at the feet, and the new hand (five fingers, glove tan) and the repaired near knee are clean. But the new face lock has an unlined, airbrushed edge and a blunt end that fades out over the neck, and in the bare its ramp-in leaves a soft seam across the bangs. The freckle-removal fill also broke the butt's back contour and the rear hem ink line. The new freckle field, which is the user's actual request, is so sparse (34 dots of 1-3 px) that the canon freckled crescent barely shows and the bare buttock reads as stray specks. A few dots have also landed on the outer thigh and on the covered shoulder.

### high
- [clothed_v13.png box [812, 338, 902, 455]] Lower half of the added face lock. Only its lower-right edge is inked. The upper-left edge, from about (882,345) to (820,440), is a soft unlined fade into the cheek, and the tip stops bluntly and fades out over the neck at about (815-830,432-452), below the jaw. It reads as a pasted, feathered patch, not an inked ribbon lock like every other lock. In the comic (682ff3a1) the lock ends at the jaw with a tapered tip.
- [bare_v13.png box [812, 338, 902, 455]] The same face-lock fault in the bare: an unlined, feathered upper-left edge and a blunt, faded tip over the neck below the jaw.

### medium
- [bare_v13.png box [924, 218, 968, 262]] Where the face lock is ramped into the bangs (y 222-258), a soft horizontal seam and a whitish haze cross the hair over the outer brow. Strand lines stop abruptly. Mirrored her-left bare has crisp strands here.
- [bare_v13.png box [640, 1114, 656, 1134]] The buttock's back contour ink is broken, with a step and a grey gap, where the old under-hem freckles were filled out. Mirrored her-left v13 is smooth here. There is also a small dark bump on the same contour at about (641-653,1168-1184).
- [clothed_v13.png box [640, 1114, 656, 1134]] The same notch and break in the outer butt/shorts contour as in the bare, with a small dark bump below at about (641-653,1168-1184). Not present in her-left v13.
- [clothed_v13.png box [676, 1106, 704, 1130]] The rear hem's lower ink line, under the pale-blue cuff band, is broken. A short stretch has been replaced by mottled pink-grey pixels, apparently eaten by the unfreckle fill. Her-left v13 has an unbroken line here.
- [clothed_v13.png box [645, 1105, 722, 1245]] The canon freckled crescent barely reads. About 10 tiny 1-2 px specks sit in the visible pale crescent and about 6 on the tan below it. At 1x they look like dust, not the visibly speckled crescent of the originals (3401617f, dbcb6747). The densest window just reaches the spec minimum.
- [bare_v13.png box [640, 1015, 732, 1285]] The whole-buttock freckle field the user asked for is only 34 dots (radius 0.5-1.4 px) over the visible buttock strip. The coverage is now natural, but the dots are so sparse and isolated that at viewing size the buttock looks clean with a few stray dark specks, not freckled.

### low
- [clothed_v13.png box [824, 1105, 864, 1160]] Five freckle dots (about 830,1124; 836-842,1148-1153; 857,1113) sit on the tanned outer upper thigh just below the side seam, in front of the hand. The hand separates them from the butt field, so they read as a stray speck cluster. This breaks the rule of no freckles on the thighs.
- [bare_v13.png box [824, 1105, 864, 1160]] The same isolated freckle specks on the outer upper thigh in front of the hand.
- [bare_v13.png box [757, 465, 797, 525]] The 'sun-exposed shoulder dusting' sits on the pale shoulder cap, which the tee covers (the tan line proves it). The 2 dots on the exposed back of the upper arm are invisible. This inverts the sun-driven logic the artist's own research cites. Visually it is a dot at (790,471) and a vertical chain of 3 at (761-765,508-520), which read as specks or a scratch.
- [clothed_v13.png box [660, 1075, 675, 1094]] A small dark-grey smudge on the denim near the rear edge that is not in her-left v13, probably left by the fill.
- [clothed_v13.png box [702, 583, 722, 714]] Where the doubled hair/arm line was removed, a blurred ghost of the old line runs down the hair beside the arm. There is a dark tick at the top (705-718,585-598) and a heavy merge at the bottom (710-716,697-712).
- [bare_v13.png box [702, 583, 722, 714]] The same ghosted line remnant, tick and heavy merge at the hair/arm boundary in the bare.
- [clothed_v13.png box [893, 1540, 937, 1830]] An 8-10 px far-leg sliver runs parallel along the near knee and shin with its own soft outline, so the front leg contour reads as doubled or ghosted. Inherited from her-left, but it stands out on the clean near knee.
- [clothed_v13.png box [940, 339, 958, 350]] A short dark stroke under the nose tip reads as a nostril. The spec says the nose has no nostrils, and v12 had none. Inherited from her-left v13. The same stroke is in the bare.
- [bare_v13.png box [690, 2190, 1015, 2392]] The bare feet do not match the clothed feet outside the flip-flops. Each bare foot is about 10-13 px deeper (sole contour y 2371-2384 against clothed skin bottom 2361-2374). The toes are redrawn differently, and the heel and ankle outlines are offset by 1-3 px.
- [clothed_v13.png box [830, 2255, 1020, 2345]] The far foot and its flip-flop sit about 60 px higher than the near foot and further forward, a top-down perspective cue that contradicts a strict 90-degree profile where both soles share the ground line. Inherited from her-left.
- [clothed_v13.png box [955, 225, 995, 432]] A far-side hair lock hangs 15-20 px in front of the nose, mouth and chin profile. That does not fit the front view, where that lock lies along the cheek. Inherited from her-left and earlier versions.
- [bare_v13.png box [950, 1045, 992, 1180]] The bare pubic tuft barely reads: a few near-invisible cream strands with a faint whitish haze in the wedge between the groin crease and the front contour. The artist already noted this.
