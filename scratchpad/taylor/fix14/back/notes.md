# Taylor back view, v14a (clothed + bare)

Outputs (1664x2496 RGB; same canvas, pose, silhouette and position as v13):
- clothed_v14a.png, bare_v14a.png
- compare_clothed_v13_v14a.png, compare_bare_v13_v14a.png (whole figure, v13 | v14a)
- compare_details_{upper,middle,hands,feet}_v13_v14a.png: detail crops in four columns (clothed v13, clothed v14a,
  bare v13, bare v14a)

Start point: fix13/back v13. Where v13 had regressed from v12, v12 was the reference: hair highlights, sleeve band
corner, outline weights, and the hands (DECISIONS A, H2). Every change was made as a small scripted stage
(tools/s1 ... s22d) and checked at 3-10x. The freckles came last (tools/s23_freckles.py), using the shared tool
fix14/freckles after READY existed (v14b), with no renderer of my own.

## Method (short)
- **Hair holes and edges:** holes refilled from v12's cream highlights and the hair's own fill; edges re-inked along
  smooth fits.
- **Outlines:** bridged and redrawn as tapered strokes along polynomial fits of the existing line. Only darkening,
  never lightening. The rim band is rebuilt from its own cross-profile.
- **Her-left inner elbow (s22c):** s4 had relined it from y 756 down, which left a kink and a 2 px stair-step where the
  new stroke met the old line. The whole edge strip (skin, rim band, outline, background) was re-rendered with exact
  box-filter coverage along one smooth centre line. Same line weight and band width as the clean rows around it.
- **Bare buttocks (H3):** one cel-shaded form (light side, core shadow toward the cleft and lower curve, warm folds),
  lighter and pinker than the tan, with no sticker highlights.
  - The tan lines are one crisp anti-aliased step and the same curve on both cheeks.
  - Shading crosses the tan line continuously.
- **Flanks / outer hips (H3, user markup f8a1848e), s22b + s22d:**
  - The band/skin edges of both flanks were refitted as smooth curves (cubic fit, soft 1 px edge). This removed the
    cream fringe on her right flank and the wavy edge on her left.
  - Each repaint stops above the tan-line corner, so no ledge forms.
  - Pixels that are skin in both images were copied into the clothed image:
    - the left hip below the hem
    - the right waist above the waistband, which removed the band wedge and the cream flecks in the hem corner
- **Hands (H2 and I), s22:**
  - Geometry restored to v12 in both images: relaxed hands, the little-finger edge and part of the palm toward the
    viewer, thumbs on the body side, fingers loosely together. This replaces the earlier v14a draft's mirrored hands.
  - Clothed: v12's crisp palm-side glove, with the halo removed.
  - Bare:
    - Fully tan from the wrist to the fingertips, the same tan as the forearms, with no glove tan anywhere.
    - Recoloured by a gradient-domain (Poisson) solve: the surrounding forearm tan is the boundary, and a designed
      cel target is the guidance. The forearm's lit/shade edge carries on down the hand, and palm creases are kept.
    - Ghost lines from the pale glove area are dropped. Finger lines taper at their tips.
    - The blue-grey rim band is continued along the outer hand edges and tapered.
    - The palm side is a touch lighter and pinker, with a soft transition and no edge.
- **Thigh strips (s22d):** the hand boxes overlapped her outer thigh outlines (her left x 555-580, her right x 1088-1092).
  Those strips are put back exactly as before the hand work: v13 line position, smooth band, no blocky notches.
- **Forearm repaint rectangles:** two 25x40 px patches left by the butt repaint (s6) on both forearms were put back
  from the pre-repaint stage.
- **Clean-up:**
  - Background-side halo and tint fringe removed; ink unchanged.
  - Background specks removed, iterated until none were left; this included the faint dotted column beside the right
    neck at x 980-990, y 345-394.
  - Near-background noise set to the exact background.
- **Freckles (s23), freckles14 v14b, unchanged maps/back.json:**
  - `F.erase_view` removed the old v13 body freckles: shoulders, lower back, and the few left on the buttocks.
  - One repair to my own art, not to the field: on the her-left gluteal-fold tail (655-672, 1229-1244) the erase had
    smeared the line tip into a blob, so those input pixels were put back.
  - `F.apply_view(..., erase=False)` on the clean pair then rendered one calibrated field into both images.
  - **Acceptance: 80 checks, 0 failed.**
  - Visible dots per 50x50 px at 1x:

    | area | her-left cheek | her-right cheek |
    |---|---|---|
    | clothed crescent | 33.5 | 32.5 |
    | bare mid cheek | 13.2 | 13.5 |
    | bare top of the cheek | 6.7 | 7.6 |
    | tan 0-34 px below the step | 21.8 | 21.6 |
    | tan further down | 5.8 | 3.3 |
    | bare shoulder (mean) | 2.9 | 2.5 |

  - Dot counts:

    | area | dots | drawn bare | drawn clothed |
    |---|---|---|---|
    | her-left cheek | 1029 | 850 | 450 |
    | her-right cheek | 950 | 768 | 380 |
    | her-left shoulder | 59 | 29 | 8 |
    | her-right shoulder | 41 | 20 | 5 |

  - Clean images (no body freckles), the layer and the dot field are kept in work/:
    - clothed_clean.png, bare_clean.png
    - freckles_layer.npz, freckles_dots.json, freckles_stats.json

## Review items (review13_findings.md)
Status: FIXED / NOT CHANGED (reason) / OPEN.

### v13 artist's open list
- Fingertip hatch dots (428-440,1268-1284), (455-460,1272-1280): FIXED. Both images checked at 7x: clean fingertips.
- Pale wedge at the left knee crease (640-648,1702-1716): FIXED. The band is continuous and the crease ends in the tan.
- Busy ankle junction (640-648,2317-2330): FIXED. One outline runs into the strap edge, clothed and bare.
- Bare silhouette vs v12 at the crotch, feet and thumb: NOT CHANGED on purpose for the crotch and feet:
  - The crotch is closed with skin (E).
  - The bare feet follow the clothed foot (E).
  - The hands are back on v12's geometry (H2) and lie within 3 px of v12, apart from single v12 halo pixels.
- Pale bare-hand band, low contrast: FIXED. The bare hands are fully tan now (I), and the rim band is the tan-skin band
  along the outer edges.
- Buttock highlight ovals: FIXED. Removed; form shading instead.

### Lens: realism
- high, empty crotch (803-854,1200-1240): FIXED.
  - Closed with skin; the cleft ends in a Y above a rounded soft-tissue form.
  - The gap apex is rounded and lower (~1238), at the level of the clothed crotch.
- medium, flat beige buttocks (655-1050,990-1205): FIXED.
  - Lit side, core shadow toward the cleft, shade on the lower curve and outer flank, warm darkest folds.
  - Lighter and pinker than the tan, with shading continuous across the tan line (C, H3).
- medium, sticker highlight her left (728-757,1038-1078): FIXED (removed).
- medium, sticker highlight her right (919-954,1036-1079): FIXED (removed).
- medium, thumbs on the body side (400-505,1180-1305): NOT CHANGED, per DECISIONS H2. The back view shows the
  little-finger edge and part of the palm, with the thumbs in front of the hands on the body side, as in v12. The
  earlier v14a draft's mirrored hands (backs to the viewer, thumbs out) were redrawn back to this.
- medium, shoulder freckles only under the sleeves (605-705,470-660): FIXED. The v13 dots are erased. The shared tool
  lays a dusting over the shoulder tops that carries across the sleeve tan line onto the backs of the upper arms,
  fainter on tan and visible in the clothed image too.
- medium, clothed crescents too sparse (615-1060,1068-1236): FIXED. Shared tool: visible crescent mean 33.5 / 32.5 per
  50x50, densest window 49, thinning upward, the same field in both images.
- low, nested second tan line on the lower cheek (625-800,1100-1235): FIXED. The lit/shade boundary follows the cheek's
  roundness and curves under toward the fold.
- low, tan under the collar (686-714,438-455) and (968-992,434-452): FIXED. Pale untanned skin under the collar line.
- low, freckles cut by the hem (930-941,1137-1147), (648-655,1097-1104): FIXED. The old dots are gone, and the tool
  tucks or drops any dot that would touch the hem or ink.
- low, smudge / doubled outline on the inner left foot (728-742,2335-2392) and right foot (904-921,2335-2392): FIXED.
  One tapered contour, no blobs.
- low, shapeless forefoot lump, left (595-652,2333-2402): FIXED. A clean outer forefoot and little-toe edge.
- low, only three fingers visible (405-472,1230-1305): NOT CHANGED, per H2. The relaxed hand is seen from the
  little-finger side with the fingers loosely together, so the index sits behind the middle finger. This is v12's
  drawing.
- low, forked right armpit crease (1012-1037,556-596): FIXED. One tapered stroke mirroring the left.
- low, freckle on the gluteal fold (880-890,1226-1236) and specks hugging the cleft (818-827,1085-1103): FIXED. The v13
  dots are erased, and the tool check dots_within_3px_of_fold = 0.
- low, light blotch on the lower back (894-916,951-965): FIXED.

### Lens: linework
- high, hair holes in the centre (686-784,612-696), clothed + bare: FIXED. Cream hair restored, no grey slits.
- high, hair holes her right (936-966,588-628), clothed + bare: FIXED.
- medium, jagged grey strip on her-right outer strand (953-983,343-450), clothed + bare: FIXED. Smooth cream edge; the
  last faint background flecks beside it were removed in s22c.
- medium, hair/arm junction her right (997-1014,590-662), clothed + bare: FIXED. One clean edge line, no specks or gap.
- medium, dark smudge on the lower back (713-724,821-831), clothed + bare: FIXED.
- medium, bare left shoulder top doubled line / tan wedge (684-719,434-460): FIXED. One shoulder line on the clothed
  line's path, pale skin under it, hair-strand outline unbroken.
- medium, bare right shoulder top doubled line (964-1003,436-463): FIXED (same).
- medium, bare right hand ghost strokes (1163-1242,1098-1250): FIXED. The hand is repainted as continuous tan skin, and
  only the real palm creases and finger lines remain.
- medium, bare left hand ghost strokes (426-472,1178-1254): FIXED (same).
- low, bare right inner wrist stair-step and nubs (1145-1167,1070-1112): FIXED. v12's smooth wrist outline; the rim band
  is continuous and tapers.
- low, bare left wrist thin fragmented line / jagged band (442-466,1044-1092): FIXED. Solid outline and a smooth band.
  There is no tan line at the wrist any more (I).
- low, right waist blobby band wedge (955-973,848-884), clothed + bare: FIXED.
- low, left waist outline weight drop (679-693,864-897), clothed + bare: FIXED. Even near-black weight.
- low, calf/ankle band staircase (719-743,1918-2052): FIXED. Smooth band edge.
- low, left knee jog, pale wedge, pink pixel (624-652,1682-1720): FIXED.
- low, left glove fingertip hatch (426-462,1266-1286): FIXED.
- low, right glove ring finger dots (1220-1232,1271-1284): FIXED (checked at 8x).
- low, aliased left flip-flop outline (600-752,2318-2440): FIXED. Background-side anti-aliasing only; ink unchanged.
- low, aliased right flip-flop outline (898-1056,2318-2440): FIXED (same).
- low, left sleeve corner halo + blocky pink patch (592-610,565-590): FIXED. v12's smooth band highlight; halo removed.
- low, right hip pale fleck / knotted cuff corner, clothed (1045-1066,1070-1082): FIXED. The cream fringe between band
  and outline under the hem was recoloured to the band edge in s22c.
- low, right hip cream flecks in the band, bare (1049-1059,1061-1081): FIXED. The band edge was refitted in s22b; band
  width kept.
- low, crotch top white dash / flat-topped band starts (848-866,1236-1252) and (792-811,1235-1252): FIXED. The bands
  taper in under the gap, with no dash and no hooks.
- low, doubled left heel outline (727-741,2358-2395): FIXED.
- low, right foot inner smudges (910-930,2320-2394): FIXED.
- low, right ankle streak (997-1010,2310-2342): FIXED.
- low, pasted-on strap rectangles (616-632,2343-2398) and (1021-1037,2346-2390), ankle blob (639-649,2316-2338): FIXED.
  Smooth pale strap marks; the toes are tan.
- low, geometric highlight ellipses (726-758,1036-1080), (918-955,1034-1080): FIXED (removed).
- low, blurry tan-line edges (630-1000,920-948 and the crescents): FIXED. One crisp anti-aliased step; the waist line
  is straight.
- low, left elbow jog and nub (627-638,774-793): FIXED. In s22c the whole inner-elbow edge (y 738-792) was also
  re-rendered as one smooth curve.

### Lens: onmodel
- high, her left crescent too sparse (588-800,1085-1228): FIXED. Shared tool; visible crescent mean 33.5 per 50x50.
- high, her right crescent too sparse (868-1062,1090-1232): FIXED. Visible crescent mean 32.5 per 50x50.
- medium, bare field reads as pepper or dirt (598-1052,990-1236): FIXED. The calibrated field is dense on the
  lower/outer cheek and sparse at the top, with mixed sizes and tones and soft dots. It is the same field as the
  clothed image.
- medium, doubled tan line salmon band, clothed (586-790,1100-1240): FIXED. No hard salmon band; the lit/shade tan
  follows the form.
- medium, same in bare (586-800,1100-1240): FIXED.
- medium, cool grey-mauve shade around the cleft bottom (735-925,1105-1240): FIXED. Warm shade with soft edges.
- medium, kink and bump in the bare right hair edge (990-1020,558-624): FIXED. A straight line, matching the clothed one.
- medium, dark smear at the bare left index knuckle (438-459,1202-1233): FIXED. The hand is repainted in tan.
- low, grey-mauve strip on the left flank (608-662,945-1100): FIXED. Warm shade and a smooth band edge (s22b).
- low, 2 px jog in the bare left hair edge (682-694,550-566): FIXED.
- low, left nape outline break / muddy wedge (698-720,418-462): FIXED.
- low, right nape light gap (962-976,446-462): FIXED.
- low, muddled right index knuckle (1204-1230,1195-1238): FIXED. The hand is repainted in tan.
- low, crotch hooks + pointed arch (794-872,1198-1250): FIXED (see the high item).
- low, bare left heel 14 px too long, oversized cap (645-741,2386-2424): FIXED. The heel matches the clothed foot, and
  the cap is the clothed 15 px tapering dome.
- low, bare right heel, same problem (921-1010,2386-2424): FIXED.
- low, dark fill in the right medial toe bulge (906-920,2370-2392): FIXED.
- low, left foot outer smudges / strap rectangle / toe strokes (612-652,2314-2398): FIXED.
- low, left foot medial doubled outline (728-740,2368-2388): FIXED.
- low, clothed-only speck under the left hem (702-709,1128-1134): FIXED. Removed; the field is identical in both
  images.
- low, identical mirrored highlight ellipses (724-955,1036-1080): FIXED (removed).
- low, cool grey sacral dimple arcs (782-885,960-988): FIXED. Warm dark-brown thin arcs.
- low, no freckles on the sun-exposed lower back (648-1012,860-926): NOT CHANGED. This is a spec-level question:
  - DECISIONS B limits body freckles to the buttock fields and the shoulder/upper-arm dusting, and the shared tool
    draws only those. Its erase also removed the few v13 dots on the lower back.
  - DECISIONS I and K defer the new canon points (freckles on hips and thighs) to v15.
- low, left outer hip kink (592-604,1062-1096): FIXED. One smooth curve, with the band edge refitted in s22b.
- low, blue-white wedge at the left knee crease (637-649,1698-1720): FIXED.
- low, left glove fingertip dashes (424-462,1266-1286): FIXED.

## New decisions applied in this round (H, I)
- H2, hands: redrawn to the v12 geometry as described (both images). FIXED.
- H3, butt: smooth and even at 1x and 3x. FIXED:
  - The tan line is one smooth, mirror-symmetric curve.
  - The flanks have smooth band edges with no doubled bands, no cream fringe and no ledge at the tan corners.
  - There are no discs of light, and shading crosses the tan line continuously.
- I, bare hands: fully tan from the wrist to the fingertips, the same tan as the forearms. FIXED:
  - No pale band, no pale thumb and no tan line at the wrist or knuckles.
  - The palm side is slightly lighter and pinker, with a soft transition.
  - The outline is untouched; the clothed image is unchanged.
- K items (T-shirt tan, navel gem, band-aid, hair, nipple piercings): not touched (v15).

## Also fixed in v14 (not in the review list)
- Skin visible in both images is identical in both (inherited v13 differences unified):
  - the hips and waist right under and above the shorts
  - the left hip below the hem
- Background-side salmon/blue fringes and light halos along outlines (glove, waist, hips) removed; ink untouched.
- Hand boxes vs neighbouring parts: the thigh strips and the forearm patches described above were put back.
- Faint isolated background specks cleared, iterating until none were left (1-px flecks beside the right neck).
- Right inner-thigh band: a 3 px jump in its inner edge smoothed (both images).
- Clothed right glove: the cuff top edge is inked (v12's crisp glove).

## Regression guard (final images vs v13)
- **Ink pixels that got lighter:** every component of v13 ink (lum < 70) that is now more than 35 lighter was listed
  and checked at 4-8x. All are intended redraws:
  - hands (v12 geometry)
  - feet without flip-flops, and the crotch closure
  - nape and shoulder-top doubled lines, and the right armpit fork
  - crotch/thigh-gap doubled lines in the clothed image
  - the clothed tank-top hatch at (590-620,555-585)

  No outline elsewhere got lighter, thinner or softer. The elbow, flanks and thigh strips are crisp or crisper.
- **Silhouette:**
  - Clothed: unchanged within 3 px everywhere.
  - Bare: unchanged within 3 px except the intended changes:
    - the crotch closure (811-848, 1211-1242)
    - bare feet without the flip-flop soles
    - hands back on v12's geometry (within 3 px of v12)
- **Background and seams:**
  - No stray background components in either image.
  - The figure is one connected component.
  - The seam scan (straight colour steps) finds nothing new compared with the pre-hand stage.
- **Clothed vs bare:** skin visible in both images matches, except at the hands (glove vs bare tan), the feet
  (flip-flops), the crotch, and per-image hair-gap fills along the shirt or skin edge.
- **Full sweep:** both images, 24 tiles at 2x, plus 3-10x crops of every changed area. Nothing left that I would call a
  glitch, smudge, speck or doubled line.

## Still open / notes
- The bare thumbs still show more than "mostly hidden" (H2). This is v12's drawing, kept as the H2 base; turning the
  thumb further behind the hand would mean a new drawing rather than a fix.
- The bare thigh-gap top is a rounded arch with a fairly flat top at y~1238, kept at the level of the shorts' crotch
  hem on purpose. A taller round arch would curve inward below the hem, where the clothed image shows the thighs'
  straight inner outlines and background. It reads correctly at 1x.
- The shoulder-top line next to the neck is a little heavier than the rest of the outline (one line replacing v13's
  doubled lines). It is crisp, with no doubled edges.
