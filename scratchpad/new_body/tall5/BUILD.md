# Test 5, build C: 8.0 heads, same body (9 Dec)

Owner: "dont change his dimensions. Just the 'heads' measurement." (DECISIONS.md, DM amendment.)
Only build C exists: the head stays as it is; everything below the neck is scaled evenly by one factor.
Code only (numpy/scipy/OpenCV/PIL). No image model, $0.

## Files
- cand_C.png: 1936x2903 PNG, no metadata (only IHDR/IDAT/IEND chunks)
- compare_same_head.jpg: T0 and C at the same pixel scale (skull tops aligned), with head-unit ticks
  (blue = one head each; orange = T0's soles)
- compare_same_height.jpg: both scaled to the same skull-top-to-sole height, as a viewer sees one picture
- measure.json: T0 landmarks and how they were placed
- code/build.py (build), code/finish.py (PNG strip + comparisons), code/verify.py (checks); work/ has the raw render and crops

## Measurements on T0 (details in measure.json)
- Skull top y 159.3 (±3). I fitted a circle to the outer edge of the cranium line on the shaved side (53 edge points,
  y 177-378) with its centre held on the face centre line x 830, and took its apex. Hair spikes are ignored.
  With the centre anywhere from x 826 to 836, the apex lands at 157.0-162.7.
- Chin y 495 (±2). The two jaw lines converge at the top edge of the choker strap on the centre line. Their
  extrapolated crossing is about 497, just under the strap edge.
- Head = 335.7 px. Soles = 2436.5 (lowest interior row of each boot, 2435 / 2438). Neck base y 536 (the neck sides
  turn into the shoulder slope there). Centre line x 830.5.
- **T0 = 6.78 heads** ((2436.5-159.3)/335.7). With the orchestrator's rough 160/488 it would be 6.94.

## Method
- The scale is **k = 1.21489**, about the neck base (x 830.5, y 536). Below y 536 every pixel maps from
  (830.5 + (x-830.5)/k, 536 + (y-536)/k), so there is one factor both ways and no stretch. That covers the
  shoulders, tee, arms, cuffs, hands, nails, belly, navel ring, tattoos, belt, jeans and boots (bicubic resampling).
- Head layer: every interior pixel above y 490 (hair, face, ears, piercings), plus the red locks that hang below the
  chin on the image-left. Their own outline pixels are included too. This layer is pasted rigid on top, and
  verify.py measures it **100.000% pixel-identical** to T0 (98,944 px). Its only change is a whole-pixel shift of
  +120 px in x so it sits centred on the wider canvas. y is unchanged.
- Neck (y 490-536): rows map 1:1 vertically, and the horizontal scale rises from 1.00 to k along a smoothstep. So the
  neck keeps its own width under the jaw and widens smoothly to the scaled width at its base. No seam at either end.
- Choker: it stays on the same rows. The strap follows the neck warp, so it is fitted to the neck's width on each
  row: about 3% wider at its top and about 18% wider at its bottom. The 2 outer spikes, 2 inner spikes and the
  centre stud were lifted out first (the strap under them was inpainted). They were then pasted back rigid, at
  their positions scaled with the strap, so they stay round, their own size, and evenly spaced in the same ratio as
  in T0. Each one moves outward by the strap's scale at its own row (1.05-1.10): -3 and +4 px for the outer and inner spikes, 0 for the stud.
- Outline: the white sticker outline is redrawn around the whole new silhouette, 5 px wide, grey 170 like T0's,
  anti-aliased from a 2x supersampled distance map. T0's outline is never scaled: its pixels (including stray
  ring-grey bits up to 9 px inside the edge) are excluded from the body before scaling. The head keeps its own
  original outline pixels. Where the locks' outline meets the shoulder outline, the two merge.
- Background: everything uncovered is fresh near-black at T0's level (mean 12.7, fine grain std 1.2). No old body,
  outline or edge leftovers.
- Canvas: 1936x2903 (about 2:3). Figure top 58 px from the top (unchanged), outline bottom 51 px from the bottom,
  141 px at each side.

## Result
- Soles at y 2842 / 2846 (mean 2844.0). Skull top to soles = 2684.7 px, which is **7.997 heads** (target 8.0 ±0.05).
- Robustness to where the landmarks are put: skull 157-162.7 with chin 495 gives 7.95-8.07. Chin 493 gives 8.06,
  chin 497 gives 7.95. The rough 160/488 gives 8.18. Any reasonable reading lands between 7.95 and 8.07.
- Body proportions are T0's exactly: every body width and length is ×1.215, so all body ratios are unchanged. Only
  the head is smaller relative to the body.

## Checked at full size (2-8x crops)
Head and neck, choker, both shoulders, the locks over the shoulder, both hands and nails, the belt and navel ring,
the crotch gap, knees and boots. I found no seams, no doubled outlines and no outline gaps.

## Known imperfections
- The choker strap is now visibly trapezoidal (narrower at the top than at the bottom), because it follows the neck
  as it flares from the jaw width to the scaled base. The spikes are rigid and round, but the strap between them is
  slightly wider at the bottom than in T0.
- Under each outer choker spike there are still T0's own small dark and grey linework fragments where the strap
  meets the neck. They are T0 detail carried over and moved with the strap, not new damage, but they look a little
  busy at 4x.
- The body linework is scaled with the body, so the lines inside it are about 1.2x thicker than the head's lines. At
  normal viewing size this is hardly visible. Bicubic upscaling softens them very slightly next to the head.
- The neck base, shoulders and torso are 1.215x wider against the unchanged head. That is the intended result of
  "same body, only the head count changes", but the head now reads smaller on broader shoulders.
- The redrawn outline is anti-aliased, while T0's outline (kept on the head) has hard stair-stepped edges. The two
  meet without a break, but at 8x the edge character differs slightly.
- T0's faint darker background halo around the figure is not reproduced. The new background is uniform near-black.
