# fix16 chest: the pick

Winner: **B** (side-derived 3D proxy). Runners-up: A, then C.

## Why B

I looked at the images myself:
- pick/gestalt_bare_1p5x.png and pick/gestalt_clothed_1p5x.png (v14, A, B, C at 1.5x)
- pick/row_1x.png (v14, A, B, C and the side view, at 1x)
- pick/leftbreast_4x.png, pick/band_6x.png, pick/B_upper_3x.png

1. Quality gate. All three PASS qgate_chest.py. All three reviewers found 0 px outside the allowed mask. Nobody calls any of
   them softer than v14 at 3x. Each one has a flaw in the clothed hem band:
   - A: the Lanczos shift widens the band edges (1.385 to 1.535 px).
   - B: the redrawn band ink is lighter and thinner, and the bright line above it is gone.
   - C: the band bottom edge is speckled, and it reads as dotted at 3x.
   The band gets redrawn in the finish anyway (step 6). Apart from the band, B's bare is the cleanest. Every new skin colour
   in B is already in v14's palette, B removed v14's two stray specks, and the joins are clean at 8x.
2. Cross-view. B has the best score (8, against C 7 and A 6). Every level is within 2.5 px of the side. Width is 132,
   projection 42.3 against the side's 43, and the nipple sits at 37 % of the mound height against the side's 40 %.
3. Anatomy. This is the deciding point. B is the only candidate whose pale zone has real form: a dome with a highlight
   near the apex, shading that wraps, and a fuller lower pole. A and C kept v14's pale shading, warped it vertically, and
   added a new U under it. At 1x and 1.5x they still look like v14's flat breasts with a bigger bowl underneath. C's warp
   also made the shading boxy, and boxy is the "squared" look the user complained about. B reads as the same small, round,
   projecting bust as the profile.
4. Shirt. None of the three shows the bust on the shirt above the hem, so this does not separate them. C's lilac
   "starburst" is a defect: it reads as a decal.
5. v15. B already thins the strip to 4 px between the breasts, as RULES_V15 asks. A and C keep 9 px there.

Note: DECISIONS R1 (04:00) says af7a4a11 is a RENDER, not an original. Several reviews cite af7 as "the user's own
front". In this plan, af7 is never the reference. The shirt shading follows OG page 1 (33a7fbe2), OG page 2 (f0e82b9e)
and the side views.

## What to graft

- **From C:** the hem band renderer (C/build_base.py, lines 299-364). It builds each column from v14's own band profile
  at 8x8 supersampling. It keeps v14's ink weights and the 1 px bright line (#FCF9F9) above the top ink. Graft it with
  two changes:
  - Take the interior profile as a median over ±8 columns, not ±3.
  - Below the bottom ink, use B's bare pixels instead of the per-column v14 `strip_first` and `stripc`.
  Those two per-column samples are what make C's dotted bottom edge.
- **From A:**
  - The shirt fill for vacated rows (A/buildA.py `build_clothed`, lines 351-357, with `SHIRT_HP` at line 323). It uses
    the local clean-shirt median plus v14 shirt grain, and it never samples logo rows. It replaces B's tiled rows, which
    leave 4-6 row streaks.
  - The skin grain (A/buildA.py `grain_field`, line 197). It adds v14's own high-pass grain to the new flat fills,
    nearest-neighbour, at 0.9 strength. B's flat grain is 0.79 against v14's 1.04, and B's bare b1 passes on only 21
    tiles where 20 are needed. This graft raises that margin.
- **Not grafted:** C's starburst folds, C's two-tone cast shadow, A's per-column Lanczos band shift, and the vertical
  pale warp in A and C.

## Finishing plan

Work in fix16/chest/final/. Copy B/tools (curves.py, proxy.py, paint.py) to final/tools and change the copies. Never write
to B/. The left half gets painted and then mirrored, exactly as in B. Inputs stay read-only: fix14/front v14, the
herleft side, measure/target.json and measure/allowed_mask.png. Do not touch the head, neck or hair (the face job owns
fix16/front). Do not add K5 bumps or freckles. Logo pixels stay identical to v14.

### Bare (clothed copies all of this below the band)

1. **Upper pole: no ring.** In B the dome footprint edge shows as a 3-6 luma ring near y 519, so the eye reads the
   top 16 px too high.
   - Lower the upper superellipse arc in proxy.py from 579 - 66 = 513 to a top of about 531.
   - Make the bump start from the wall with zero slope, C1 at least.
   - Ramp the dome lift in over the outer 15 px of the footprint, on the upper and medial edges.
   - Check: along x 720 and along the medial edge, no step over 1 luma per px between y 505 and 545. The point where the
     shading leaves the wall by 3 luma sits at y 533-537 (the side's top is 535.2). Make a 3x contrast-stretch with
     v14 next to it.
2. **No facet seams.** The direction-dependent up/down bump profiles leave 1-luma radial ridges, for example from the
   nipple toward (745, 520) and toward (748, 615).
   - Blend the profiles over angle with a smooth cos² weight. This works on the profile parameters, never as a pixel blur.
   - Check: a high-pass at 4x shows no ridge.
3. **Rounder lateral third.** At row 580 the skin from x 660 to 695 is one flat shadow (186-193), and v14's lateral ink
   runs straight.
   - Shade the outer third as a gradient: darkest in a band 6-8 px inside the lateral ink, lighter toward the areola.
   - Replace the 0.8 px inward bow at y 596-610 with a gentle outward bulge of 1.5-2.5 px, at its widest near y 603.
   - Join v14's kept line above y 583, and join the U by y 615 with no kink.
   - The bulge stays inside the torso contour, so the silhouette and the back view do not change.
4. **Lower pole: one cel terminator that crosses the tan line.** This follows DECISIONS C and RULES_V15 ("one
   continuous curve across a tan line", "no second parallel band, no three-tone stack"). Replace B's stack of mid tan
   160, core band 143 and deep core 135.
   - The terminator is the U ink offset inward. The offset is about 13 px at the lowest point (x ~717), so it sits near
     y 638 at the apex column. It eases to 7 px at the medial end. On the lateral side it runs up 8-10 px inside the ink
     and fades into the lateral shading from step 3 by y 595.
   - Below the terminator, tan pixels take the tan core #C47A5F (side #C6785E). Pale pixels take
     pale_lit × (tan_core / tan_lit), per channel. That keeps the same shade ratio, so only the base tone changes at the
     tan line.
   - Above the terminator, the tan is lit tan. The pale is lit pale.
   - Draw the edge at 4x, with a 1 px AA step. No deep-core band. No reflected-light rim band, which in A read as a halo.
5. **Strip and tan line.** Keep B's geometry: tan line = hem bottom + 9 px on each breast, thinning to 4 px at x 770-830,
   and 627 ± 2 at the apex. Inside the strip, above the terminator, lift the pale to luma 196-205 at x 700-745
   (B now has #D8B091, luma 186). The strip must read as lit pale in both images. It stays one crisp 1-2 px step. The
   v15 retone makes it soft later.
6. **Fold ink: tapered, lighter.** B's U is 2.6-3.0 px wide with a core luma of 14, which makes "cups under a strap".
   The side's fold line is 1.5-1.9 px.
   - Use v14's ink colour (18, 11, 9), not #140B0E.
   - Width: 2.8 px at the join with v14's lateral line, 2.2 px at the lowest point, 1.4 px 10 px before the medial end.
     Round taper over the last 6 px.
   - Render at 8x and box-filter down. No Gaussian.
   - The medial end stays at about (783, 616). Its tip must not be a 1 px stair.
7. **Cast shadow under the fold.**
   - One flat tone: v14's own rib-tan shade. Its luma must not be below the lower-pole core.
   - At most 6 px tall at the lowest point, tapering to 0 at x ~690 and x ~770.
   - Lower edge anti-aliased at 4x. In B it has no AA at x 722-725.
   - It must not read as a second underline under the ink.
8. Keep B's areola and nipple carry-over (DECISIONS E). Keep the nipple at (709, 579) and its mirror. Keep the area
   clean for v15's K5.

### Clothed

9. **Hem band.** Draw B's hem curve with the C renderer (see Grafts).
   - Ease the shoulder at x 686-702. Run the Hermite from x 682 to about 720, with 605 ± 1 at x 709-712 and 618 ± 1 at
     the bottom.
   - If the join has to move left to about x 672, redraw that part of the band too (the maroon underarm shading),
     column by column from v14.
   - The band stays 13 px tall. One soft V at the centre.
   - Check against v14 over x 690-910:
     - median top-ink core luma ≤ 10;
     - top and bottom ink weight within ±10 % of v14's column median;
     - bright line present on ≥ 75 % of the columns;
     - 10-90 % edge width ≤ v14 + 0.05 px;
     - no change in weight across the join at x 672-684 and its mirror.
10. **Shirt fill** above the moved hem: A's median plus grain fill (see Grafts). No row tiling. Check: under a contrast
    stretch the white shows no repeat with a period of 4-6 rows.
11. **Shirt form (new).** All four reviewers flag this as the remaining clothed gap. Use flat cel shapes in v14's own shirt
    shadow tone, sampled at (166, 162, 178) #A6A2B2. A lighter step at 50 % toward the shirt white (239, 235, 236) is
    about (202, 198, 207). Edges are 4x AA. No ink. Left side first, then mirror about x 800.
    - a. Drag wedges (the side view's and OG p1's language). One or two tapered blades grow inward and up from v14's
      existing lateral wedge, toward the apex. They are 20-35 px long and at most 4-6 px wide, in #A6A2B2. Each tip ends
      at least 24 px lateral of the nipple: x ≤ 685 on the left, x ≥ 915 on the right. That clears the logo
      (x 845-913) and the v15 bump zone (x 686-732 / 868-914, y 565-592).
    - b. Under-bust turn. A thin lens in the lighter step sits on the band's bright line over each breast. It runs
      x 690-772 and y 598-604. It is at most 3-4 px tall, thickest near x 735, and tapers at both ends. It stays at
      y ≥ 591, which is ≥ 3 px below the logo bottom (587).
    - c. Valley. One narrow inverted V in the lighter step between the breasts. It runs x 778-822, from about y 585 down
      to the hem top at the centre V. Its two sides are concave and follow the medial dome curves. No blades and no fan
      from the hem centre.
    - Gate: compare the clothed front at 1x and 1.5x next to the clothed side. It must read as fabric over two round
      forms, not as a decal or a "grey bump". Drop any shape that fails, and write down why (A tried a valley and turned
      it off for this reason). Keep a FOLDS=0 build ready.
12. Below the band, clothed = bare pixels (B already does this). Logo, collar, sleeves and side seams: 0 px changed.

### Gates before handing over

- qgate_chest.py PASS on both images. Bare b1 must have more matched tiles than B's 21 (at least 25).
- 0 px changed outside measure/allowed_mask.png. 0 px changed in head, neck, hair, logo and collar.
- Write final/mask.png (union), plus final/mask_bare.png and final/mask_clothed.png.
- Levels in front px, measured by the measure step's rules:
  - visible top 535 ± 4 (aim 533-537);
  - nipple 579;
  - hem 605 / 618 ± 1 at the apex;
  - tan line 627 ± 2;
  - fold 651 ± 2;
  - width 132 ± 3;
  - top to fold 116 ± 4.
- Exact mirror about the same line as v14's torso. Deterministic rebuild (md5 identical on a re-run).
- Sheets:
  - compare_bare_3x.png and compare_clothed_3x.png against v14 (box 620-980 x 490-690);
  - a 6x band crop against v14;
  - a 1x and 1.5x gestalt with the side view, bare and clothed;
  - a contrast-stretched upper pole.
  Nobody can call the new chest softer than v14.
- Short notes.md: steps, package versions, and what changed against B.

## Open items, not for this job

- G1-C front torso compression (notch to navel 362 against 405). Under a head-aligned fit the front bust sits 15 px low.
  That is inside 1 % of figure height. Report it for the crown-aligned turnaround sheet.
- v15: logo move G7, K5 balls and bumps, the soft crop-tan ramp, and the PALE_R retone (DECISIONS R).
- The expression and viseme sheets and the rig still use the v14 chest. Rebuild them from the final front.
