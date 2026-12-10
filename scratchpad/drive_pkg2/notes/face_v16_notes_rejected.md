# Front face v16face: notes (F = B finished)

## What this is
- The finished front head of Taylor, clothed and bare.
- The start is winner B. The work follows `PICK.md`, steps 0 to 6.
- No image model was used. Every face pixel is v14's own pixel, moved.
- The face is resampled once from v14 (4x Lanczos up, remap, Lanczos down, then a sharpen clamped to the source 3x3 range).
- Outside the head, the neck and the hair around them, both images are v14, pixel for pixel (qgate e: 0 px).

## Results
- qgate: PASS on both.
  - Edge median 1.448 / 1.450 px (v14 1.478 / 1.470).
  - p75 1.577 / 1.579 (v14 1.600 / 1.596). The ink is blacker than v14.
  - Laplacian 108 % / 108 % of v14.
  - Freckles: 84 dots, contrast 45.1 (v14 83, 42.6).
  - Saturation within 1 %.
- straight.py --landmarks: PASS on both.
  - Eye line 0.05 deg. Iris widths 28 / 28 px. Eye openings 0.996 wide and 0.957 high.
  - Nose -0.5 px, mouth 0.0 px, chin 0.0 px from x 800.
  - Cheek ratios 0.997 / 0.996 / 0.997. Jaw mirror rms 0.24 px. The neck is centred (0.0 px).
- The extra checks are in `checks.json`.

## What changed from B, and why

### 1a. Upper cheeks
- I moved SYM_V from (30, 52) to (2, 12).
- The cheek ratio, rows 282-345, now has a mean of 0.994 and a min of 0.967. B had a mean of 0.973 and a min of 0.922.
- Only row 282 is under 0.97 (0.967, R 83.3 against L 86.2). The rigid eye-band points sit 3 px from it, so the field cannot move it further.
- Rows 336-345 are skipped, because the lock crosses the L outline there.

### 1b, 2. V jaw
- The jaw is A's jaw: v14's own clean L jaw made symmetric, with a V chin and a short blunt tip at y 405.
- I did not use the literal `half_L` column of the csv for the chin. It ends in a 28 px flat. So I used A's image-frame jaw (A's `outline_L`).
- The jaw lines are fitted strokes. Their profile is measured from v14's visible L jaw (`jaw2.py`). The R stroke is the mirror of the L curve.
- The lock pixels go back on top.
- The R jaw corner, pink chunk, smear streaks, doubled vertical and L notch are gone. The hair there is filled from B's own hair. The neck skin is extended up to the V.
- Jaw stroke edge width: L 1.18 px, R 1.19 px (v14's L jaw 1.14). The p75 is 1.52 / 1.54 (v14 1.54).
- The chin tip had a dark dot. A clean-up pass removes it.

### 1c. Hair silhouette
- L and R targets replace the uniform crown shift. They are outer-ink half-widths from x 800.
- R: a pull-in from B's 165 / 175 to 150 / 158 at y 220 / 250. It is a straight, smooth line from y 180 down, with no S-bend. It fades into v14 at y 430.
- L: 133 / 138 / 141 / 147 at y 180 / 220 / 250 / 280. The plan asked for 142 / 146 / 150. v14's L hair band beside the eye is only 13-17 px wide, so those values stretched it about 2x. I capped them.
- Hair centre now: L 138 against R 150 at y 220 (B: 138 / 165).
- The field still stretches the L temple band locally (horizontal scale p95 1.9) and squeezes the R band (p5 0.60). That is past the plan's 22 % rule. B was 1.6 / 0.80. At 3x there are no doubled or packed strands, and the strands stay sharp. The pale blue rim is a little wider on the L and narrower on the R.
- I tried content-aware redistribution (`car.py`). It made strands wavy, so it is off.

### Halos
- The moved head contour could leave light pixels just outside the ink. A cap now holds those pixels to the background's own maximum (204). It acts only on changed pixels on the outer background side, within 2 px of ink.
- Halo count (`tools/halo.py`): v14 471, B 849, F 48.

### 4. Liner wing tips
- The tips sat at y 251.3 (L) and 255.3 (R).
- A small warp of the outer wing triangle only moves L down 2 px and R up 2 px. It is composed into the main field, so there is still one resample.
- Both tips now sit at y 253.4 in the pixels.
- straight.py reports 0.68 deg. It reads v14's hand-placed wing points, not the pixels.
- The eye openings and irises do not move.

### 5. Clothed built from the finished bare image
- Clothed equals bare everywhere outside the visor and its shadow band. That is 0 px over 8 levels inside the mask.
- This removes all of B's clothed/bare drift: the R strands, the ahoge, the crown dot, the R brow tail.
- The visor body is B's levelled visor. Its R half is mirrored to make the L half, so the L end is the exact mirror of the R end.
- The black outline is a fitted band of the measured width (1.88 px) around the body's smoothed contour. It is anti-aliased over 1 px.
- No old brim tip, notch, dotted column or strand tip survives outside it. The brim's bottom line is smooth at x 800.
- The shadow band under the brim:
  - Its depth is measured on the R half, fitted with a smooth even curve (24.7 px at the centre, 13 px at the ends), and mirrored. Shadow mirror IoU is 1.0.
  - Its lower edge is sub-pixel and smoothed along x, so there are no stair-steps.
  - Colour: bare times v14's own shadow multipliers. I measured them from v14's clothed/bare pixel pairs: hair (0.779, 0.720, 0.674) and skin (0.817, 0.723, 0.657).
  - I used the multipliers everywhere, not only where B had no shaded pixels. B's shaded pixels do not line up with the new bare hair.
- Visor-end-to-hair gaps at y 160-215: L 11-15, R 14-25. The largest difference is 10 px, which meets the gate (at most 10).

### Freckles
- They are v14's own dots, moved by whole pixels with the field. 82 of 87 lifted dots were placed. 5 were skipped, because they would land on an edge or another mark.
- Four single dots were added as a top-up. Each is a copy of a different v14 dot, at a free skin spot near the band. No pattern was mirrored or repeated.

## Not done (optional, gated)
- Step 3, brows. The L brow spans 34-87 px from the axis and the R brow 14-88. Their tails match within 1 px. The R brow is 20 px longer at its inner end. The L brow head stops 21 px short of the lock.
- The plan's fix was to shift the R brow 5-6 px outward and to draw a new head for the L brow. That would break the tail match (to 6-7 px), and it needs new brow drawing in the most visible spot. So I kept B's brows, as the plan allows.

## Files
- `clothed_v16face.png`, `bare_v16face.png`: the result.
- `compare_head_3x_v14_v16face_v15face.png`, `compare_whole_v14_v16face.png`, `guides_v16face.png`: the sheets.
- `qgate_*.json`, `straight_*.json`, `checks.json`: the numbers.
- `F/scripts/`: the pipeline. Run `build_field.py`, then `render.py`, `landmarks.py`, `checks.py` and `make_final.py`.
- `F/look/`: the zooms I checked.
