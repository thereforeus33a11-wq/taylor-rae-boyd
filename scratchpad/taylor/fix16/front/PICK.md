# Front face, fix16: the pick

Scope: the FRONT view head only. L = image-left (her right). R = image-right (her left). Coordinates are pixels in the
1696x2528 images. Axis x 800. B mirrors with x -> 1600 - x. Keep that convention.

## Verdict

**Winner: Candidate B** (`B/clothed_v16face.png`, `B/bare_v16face.png`). It ships only after the finishing plan below.

| | quality (hard gate) | straight | on-model |
|---|---|---|---|
| A | 6 | 7.5 | 7 |
| **B** | **8** | 7 | 7 |
| C | 6 | 8 | 6 |

All three pass qgate on both images. No candidate is softer than v14. None of them used an image model.

## Why B

I looked at the images myself:
- `pick/head_clothed_2x.png`, `pick/head_bare_2x.png`: v14, A, B, C heads at 2x.
- `pick/eyes_bare_3x.png`, `pick/lower_bare_3x.png`: the face at 3x.
- `pick/rjaw_bare_5x.png`, `pick/ljaw_bare_5x.png`: the jaws at 5x.
- `pick/visor_clothed_3x.png`, `pick/shadow_clothed_3x.png`: the visor at 3x.
- `pick/1x_clothed.png`: 1x.
- `pick/cb_diff.png`: clothed vs bare differences, in magenta.

1. **Quality.** B is the only candidate whose eyes, brows, nose, mouth and freckles are as clean as v14 at 3x.
   - Its eyes are v14's own eyes rotated as one rigid group. The star, liner, iris rim and lashes are intact.
   - There are no smears, ticks or seams in the eyes or brows.
   - A has a smeared L outer eye corner and strand ticks on both brow ends.
   - C has ragged, scratchy brows that show even at 1x. It also has skin-coloured seams through both liner wings and a blotchy mouth.
   - These are exactly the "glitching" and "poor quality" the user complained about.
   - B's numbers are also the best: edge median 1.42/1.45 px (v14 1.47/1.48), blacker ink, Laplacian 113/106 %, 86 freckle dots at contrast 46.1.
   - Every B defect lies where new geometry was built (visor ends, jaw corner, chin, hair silhouette). None is in the eyes. All can be fixed locally.
2. **Straight.** At 1x, B's face reads square-on and keeps v14's natural look. B does not mirror the eyes, so it does not look like a mask.
   - Its remaining cues can be fixed without touching the eyes. They are:
     - the R hair mass is wider below the crown;
     - the upper cheeks are uneven at y 284-296 (L 89, R 83-84, a ratio of 0.93; straight.py starts at y 300 and misses it);
     - the brows sit off-centre;
     - the wing tips are not level (1.8 deg).
   - C scores higher here, but only through a hair pull-in and a hexagonal outline that cost it quality.
3. **On-model.** B is the same girl at 1x and 3x.
   - Its one real departure is the blunt U chin. The originals (682ff3a1, the page 1 middle panel) and v14 all have a V chin.
   - The plan fixes the chin with A's jaw.

## What is better in the runners-up, and gets grafted

From **A**:
- **The jaw and chin.** A's lower jaw is v14's own clean L jaw line made symmetric. It gives the on-model V chin with a short blunt flat at y 405, and it is the cleanest R jaw of the three (`pick/rjaw_bare_5x.png`).
  - Graft the geometry: below the mouth, use v14's de-rolled L jaw (`half_L` in `measure/target_outline.csv`).
  - Graft the method: draw the jaw with `A/scripts/stroke.py` (`measure_profile`, `render`). The profile is measured from v14's visible L jaw. The part hidden under the lock is a Hermite curve, as in `A/scripts/s2_jaw.py` `outline_L()`.
- **The clothed image built from the finished bare head.** A did this, and its clothed and bare faces match. B's clothed image warps hair, the ahoge and the R strands differently from bare (`pick/cb_diff.png`).
- **The visor shadow colour (optional).** A measured v14's per-channel shadow multipliers from v14's own bare/clothed pixel pairs. Use them only if the symmetric shadow needs pixels where v14 had none.

From **C**:
- **The idea that the R hair can be pulled in, and how far.** C brought the R hair to 153 px at y 220 and 161 at y 250, against 165/174 in B. Its warp is defined on the output, so it cannot fold.
- What not to copy from C: its uneven fade (an S-bend with a 6-9 px flare per 20 rows) and its halos. Do the pull-in inside B's own field and resampler instead. B's warp is clamped, so it makes no halos.

Do **not** graft:
- A's mirrored eyes and brows (smears, ticks), A's visor (centre cusps, blotchy stair-step shadow) or A's hair.
- C's brows, mouth, eye corners, hexagonal outline or warped hair.

## Finishing plan

Work in a new folder, `fix16/front/F/`. Copy `B/scripts` there and point the outputs at F. Do not edit A, B or C. Never call an image model.

### Step 0. Baseline

- Re-run B's pipeline from F with no changes. Confirm it reproduces B byte for byte.

### Step 1. Field changes in `build_field.py`, then one re-render

The face is still resampled only once, from `v14_clean`.

**1a. Upper cheeks symmetric.**
- Move `SYM_V` from (30, 52) to about (8, 20). The outline then reaches the symmetric half-width of 86.0 by y 282.
- Do the same for the "top" points above the csv's first row, from y 282 down.
- The rigid eye band keeps its control points, so the eyes do not move.
- Target: L/R cheek ratio at least 0.97 on every row from y 282 to 345, measured from the pixels at the skin-side 50 % crossing. Skip the rows the lock hides.

**1b. V jaw.**
- For y 357 and below, set the outline target to `half_L` from `target_outline.csv` (v14's own L jaw, de-rolled).
- Blend from `half_target` over y 335-357.
- The chin is a blunt flat about 8 px wide (796-804) at y 405.2.
- This replaces the U parabola in `jaw.py` (`chin_fix`).

**1c. Hair silhouette.**
- Replace the uniform `CROWN_SHIFT` with separate L and R silhouette targets. The moves are horizontal only.
- The targets are outer-ink half-widths from x 800, with a tolerance of 3 px:

| y | 100 | 140 | 180 | 220 | 250 | 280 | 310 | 340 | 370 | 400 | 430 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L (B now) | 77 | 120 | 135 | 138 | 138 | 148 | 155 | 159 | 162 | - | 158 |
| **L target** | 77 | 120 | 133 | 142 | 146 | 150 | 155 | 159 | 162 | v14 | v14 |
| R (B now) | 75 | 121 | 147 | 165 | 174 | 181 | 186 | 191 | 195 | 201 | 209 |
| **R target** | 75 | 121 | 141 | 152 | 159 | 167 | 176 | 185 | 193 | 201 | 209 |

- On the L, this restores a smooth convex temple. It fixes B's boxy, dead-vertical stretch at y 185-250.
- On the R, this is a pull-in of up to 15 px. It fades into v14's fixed hair at y 430. Below the mask the hair stays v14.
- Rules for the field:
  - The curves must be smooth. Below y 220 the curvature keeps one sign, so there is no S-bend.
  - The hair between the face band and the silhouette may squeeze or stretch by at most 22 %.
  - The face band does not move: the eyes, the wings and the face outline.
  - The Jacobian must stay above 0.75.
- Use B's `warp.py`: Lanczos 4x up, remap, Lanczos down, then the sharpen clamped to the 3x3 source range.

**Check after Step 1:**
- The eye band differs from B by at most 2 levels (mean).
- The eye-box edge width is not worse than B's.
- The halo count on the head contour is at most v14 + 15 %. This is the measure C failed.
- No doubled or packed strands at 3x in the R hair (x 900-990, y 160-420).

### Step 2. Jaw redraw in `jaw.py`, using A's stroke tools

1. Draw each jaw line as one fitted stroke along the new outline:
   - from the cheek corner (about y 335) to the chin flat;
   - profile measured with `A/scripts/stroke.py` `measure_profile` from v14's visible L jaw (x 745-792, y 362-402), including the lilac rim on the skin side;
   - the R stroke is the mirror of the L curve (x -> 1600 - x), rendered fresh with the same profile;
   - put B's lock pixels back on top of the L stroke, using the lock matte.
2. Clean the R jaw corner and its surroundings:
   - Remove the old R outline remnant and the reddish skin strip outside the face ([876,336,887,384]).
   - Remove the pink chunk ([874,347,882,357]) and the per-column smear streaks ([851,378,861,402]).
   - Fill these from B's own R hair along the strand direction (`A/scripts/fill.py` `dirfill`). Do not stretch columns.
3. Fill between B's U and the new V:
   - between the neck lines (x 756-844), extend B's neck skin upward;
   - outside the neck lines, extend B's hair (`dirfill`).
4. Fix the neck junctions:
   - the R neck line (x 844) runs up cleanly into the R jaw stroke, as its mirror does on the L;
   - remove the doubled vertical at [842,372,854,402];
   - remove the L notch at [746,372,760,392].
5. What does not change:
   - No black wedge and no cast shadow under the chin in this pass.
   - The inside of the face keeps B's skin and freckles.
   - The mouth and nose stay exactly as B made them.
6. Gates:
   - jaw mirror rms at most 1 px;
   - the jaw stroke edge width within v14 + 0.15 px;
   - the rim continuous on both sides;
   - no stair-steps or knots at 6x.

### Step 3. Brows (optional, gated; revert to B's brows if the gate fails)

Today the thick parts run L 34-87 px and R 11-78 px from the axis, so the R brow sits about 16 px closer to the centre.

1. Lift B's R brow ink as a layer. Fill the skin under it with a Laplace fill and the hair along the strand direction.
2. Re-paste the R brow shifted +5 to +6 px outward by whole pixels. Use the exact pixels, with no resampling.
3. Put the crossing strands (about x 814-818 and 868-874) back on top from B's hair.
4. Extend the L brow head inward from x 766, so it tucks under the lock edge at about x 778. Use a fitted tapered stroke with the L brow's own head profile. That area is open skin today.
5. Target:
   - the brow tails mirrored within 3 px;
   - the R inner end about 17 px from the axis, with the L inner end hidden under the lock;
   - the brows level within 1 px.
6. Gate:
   - the brow-box Laplacian at least 95 % of B's;
   - the 75th-percentile edge width at most B's + 0.15 px;
   - no new ticks, notches or doubled heads at 6x.

### Step 4. Liner wing tips (optional, gated)

- Today they are at L (697,251) and R (903,255).
- Move the L tip down about 2 px and the R tip up about 2 px. Use a small local warp of the outer wing triangle only (x < 722 and x > 878). Resample at 4x and apply the clamped sharpen.
- The opening and the iris must not move.
- Target: the wing-tip line within 0.6 deg.

### Step 5. Clothed image, built from the final bare image

- Use `clothed = bare_final` everywhere outside the visor matte and the shadow band. This removes all of B's clothed/bare drift:
  - the R strands (x 912-992, y 198-286);
  - the ahoge sub-pixel shift;
  - the crown strands and the dot at (800,97);
  - the R brow tail and temple strand (x 870-892, y 228-256).
- Visor layer: B's levelled, mirrored visor, composited through a matte.
  - The matte ends at the outer edge of the visor's black outline, anti-aliased by 1 px.
  - The L end contour is the exact mirror of the clean R end.
  - Outside the matte, the pixels are bare hair. This removes:
    - the bright dotted column at x 673-677 (y 160-225);
    - the grey-blue old brim tip and the black notch ([668,218,688,234]);
    - the strand tips poking into the top corners ([684,148,697,160] and [904,150,915,163]).
  - Redraw the soft grey-brown top corners as a fitted stroke. Measure its profile on the visor top line at x 740-860.
  - Redraw the brim's bottom line across x 776-824 as a fitted stroke. Measure its profile at x 740-775 and 825-860. The line must be smooth at x 800, with no cusp, no dark ticks below it and no light specks.
- Shadow band under the brim:
  - The mask is B's current shadow on the R half plus its mirror. The lock keeps its own shading.
  - Close any holes. Remove lobes with an opening of radius 2.
  - The edge is anti-aliased by 1 px.
  - Colour: B's own shaded pixels where they line up with bare. Elsewhere, bare times A's per-material v14 multipliers. Note this in notes.md.
- Gates:
  - Outside the visor matte and the shadow band, the clothed image equals the bare image, with 0 px differing by more than 8 levels.
  - The shadow mask matches its own mirror with an IoU of at least 0.9, not counting the lock.
  - The visor-end-to-hair-outline gaps on L and R differ by at most 10 px at y 160-215.

### Step 6. Final checks and outputs

1. Run `tools/qgate.py` on both images. They must PASS, with 0 px changed outside `measure/allowed_mask.png`.
2. Run `tools/straight.py --landmarks` on both. They must PASS.
3. Run the extra pixel checks from steps 1a, 1c, 2, 3, 4 and 5. Record them in `F/checks.json`.
4. Re-inspect every box from B's three reviews at 6x. Each one must be clean. This includes the boxes in `review_B_*/`.
5. Make the compare sheets:
   - v14 | B | F head at 3x (nearest neighbour), clothed and bare;
   - a figure-scale sheet like `pick/1x_clothed.png`;
   - eyes at 3x next to v14.
   Nobody should be able to call F softer than v14.
6. Write `F/notes.md` in plain short sentences: what changed from B, and why.

## Open items for the lead (not in this pass)

- The originals show a black cast shadow under the chin (a symmetric V band on the neck). The spec removes v14's one-sided wedge. A symmetric chin shadow could come later if the user wants it.
- The nose keeps v14's three-quarter build: the bridge curve on the L and one nostril dash at +9 px. MEASURE says to keep it. It is a mild cue only.
- The hair below y 430 is fixed v14, and it is wider on the R by design. So the R hair still flares more than the L near the shoulders.
