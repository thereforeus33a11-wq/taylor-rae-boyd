# Taylor front view v13 notes

Outputs (all 1696x2528 RGB):
- clothed_v13.png
- bare_v13.png
- compare_clothed_v12_v13.png, compare_clothed_details_v12_v13.png
- compare_bare_v12_v13.png, compare_bare_details_v12_v13.png

## Freckles (spec 8)
- Face freckles unchanged.
- New: a light sparse dusting on the tops of both shoulders. There are 29 dots, 0.5-1.15 px radius, warm grey-brown (118,80,64) +/- 6, at 45-80% opacity. They are clumped by a low-frequency noise field and keep at least 7.5 px apart. They sit 6-32 px inside the shoulder outline, on the body side only.
- The dot field is stored in work/dots.json and rendered into both images. In the clothed image the shirt covers all of it (2 px are touched, invisibly).
- A blob scan of both images found no freckle-like dots on the belly, chest, arms, thighs, knees or shins.
- The buttocks are not visible from the front.

## Bare: how it was made
- One full-body seedream-v5-pro edit of the v13 clothed image, registered with global ECC plus local DIS flow and colour-matched to the clothed skin.
- It is composited only inside the garment regions, the visor region and the feet.
- Covered skin was recoloured pale with luminance-dependent deltas, which keeps the generation's shading.
- The head comes from a nano-banana-pro crop edit (visor removed), registered with cc 0.997.
- Then ankles.py (malleoli), then tools/bare_fix.py: crotch, vlines, armpits, feet, wrist_l, vneck, specks, areola_l, halo_all.
- Then tools/tuft.py and tools/freckles.py.

## Bare: what changed vs v12
- No patchwork seams; visor remnants and the shadow band are gone.
- Toes are tan with Y-strap marks.
- Pale skin keeps its form shading.
- Thigh gap: two converging tapered inner-thigh contours.
- Groin creases: single clean tapered strokes.
- Simple closed vulva line.
- The hip V-lines run into the groin creases.
- Pubic tuft: about 250 fine wavy cream strands (#E4D0AA cores, #C4A886 edges) in flowing locks, growing down and in, sparse at the edges.
  - Its top fringe is taken from the clothed image so both images match above the waistband.
- Armpits:
  - Left: tick strokes removed.
  - Right: forked loop reduced to one apex.
- Feet: halo removed, rim light carried down the lit side, tapering out.
- Left wrist: the glove line is now one crisp straight edge.
- V-neck tan edge: rebuilt as one smooth crisp edge (it was beaded).
- Left areola: rebuilt from the mirrored right one (0.85 x 0.95) so both match.
- Light halos outside the outline: removed wherever the clothed image has none.
- A pink sleeve-trim speck in the rim band was removed.

## Clothed: what changed vs v12
- Knee strokes redrawn; pink blotch removed; band-aid kept exactly.
- Elbow line, thigh blotch and the finger divider cleaned.
- Waist rim band repainted.
- Dotted V-line replaced by one tapered stroke.
- Waistband stripes smoothed.
- Leg-band lower edges smoothed.
- Ankles reshaped with smooth warps (inner ankle bone higher than outer) and re-inked, with a clean rim.

Geometry: everything else is identical to v12. The ankle changes are smooth local warps of under 6 px.

## Uncertain / not done
- Bare left inner-thigh soft wedge (720-760, 1285-1400): kept from the generation.
- Clothed crotch notch (790-812, 1172-1200) and right V-line fork (855-865, 1015-1020): small, left as is.
- The bare right hand keeps the generation's palm creases and finger shading. They are plausible but differ slightly from the clothed hand pose shading.
