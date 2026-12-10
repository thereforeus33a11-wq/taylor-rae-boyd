# Outline style: measurements and targets (fix16 outline job)

Source of every number: `tools/style.json`, written by
`python3 tools/measure_style.py` (about 1 min; re-run after any metric change).
Measured along every silhouette edge (luma-100 iso-line, 1 px steps) of the OG `af7a4a11` and the 8 v14 bases.
The OG has a sky background, so it is measured with `sky_background` (bg tolerance 22); the bases use the flat
grey background model (tolerance 4.5). "Width" is integrated ink coverage across the line (not sensitive to the
pixel grid); "lit / shadow side" = samples whose interior just inside the line is in the top / bottom luma tercile.

## 1. Black line (P1)

| image | ink core RGB | width p10 / p50 / p90 | lit side | shadow side | image-left / right | 10-90 % rise p25 / p50 |
|---|---|---|---|---|---|---|
| OG af7a | 18, 3, 5 | 2.26 / 3.04 / 4.09 | 2.88 | 3.26 | 3.08 / 2.95 | 1.56 / 1.71 |
| front clothed | 6, 4, 4 | 2.10 / 3.71 / 4.94 | 2.56 | 3.83 | 3.79 / 3.65 | 1.27 / 1.49 |
| front bare | 7, 6, 6 | 2.10 / 3.71 / 4.97 | 2.48 | 4.12 | 3.80 / 3.63 | 1.28 / 1.49 |
| back clothed | 10, 5, 6 | 2.22 / 3.16 / 3.98 | 3.09 | 3.15 | 3.15 / 3.18 | 1.16 / 1.47 |
| back bare | 10, 6, 7 | 2.16 / 3.11 / 3.95 | 2.92 | 3.20 | 3.08 / 3.14 | 1.17 / 1.49 |
| herleft clothed | 19, 11, 11 | 1.95 / 3.32 / 4.58 | 2.67 | 3.59 | 3.19 / 3.50 | 1.22 / 1.50 |
| herleft bare | 20, 11, 14 | 2.01 / 3.43 / 4.54 | 2.77 | 3.65 | 3.35 / 3.46 | 1.23 / 1.51 |
| herright clothed | 20, 11, 11 | 1.95 / 3.31 / 4.58 | 2.68 | 3.54 | 3.50 / 3.19 | 1.23 / 1.51 |
| herright bare | 20, 11, 14 | 2.01 / 3.41 / 4.54 | 2.75 | 3.58 | 3.46 / 3.32 | 1.24 / 1.52 |

What it means:
- The ink is a warm near-black. reink takes each line's own colour from the darkest 40 % of its old core, so each view keeps its own ink. Override with `--ink-color` only to match a neighbouring fix.
- OG line: about 3.0 px. It is about 0.4 px heavier on the shadow side (2.9 lit, 3.3 shadow) and it is even left to right.
- Front: about 0.7 px heavier than the OG, with a strong lit/shadow contrast (2.5 vs 4.1).
- Back: even, about 3.1 px.
- Profiles: about 3.4 px.
- Do not change a view's overall weight in the outline job. That is global geometry/style, not a local fix. reink keeps the measured median (`w_new_med` ≈ `w_raw_med`) and only smooths the profile. `--curve-weight 0.10` (default) adds up to 10 % under convex bulges, the way the OG thickens on the shadow side.
- Rise: the bases are already sharper than the OG, which is a downscaled painting. A re-inked line must not be softer than the base by more than a few hundredths of a px. The gate reports the base's rise next to the result's.

Free stroke ends (internal strokes): width at 0..15 px from the skeleton tip (p50, coverage px)

| image | 0 | 2 | 4 | 8 | 15 |
|---|---|---|---|---|---|
| OG af7a | 1.74 | 1.94 | 2.04 | 2.28 | 2.32 |
| front bare | 1.06 | 1.50 | 1.63 | 1.91 | 2.08 |
| back bare | 0.83 | 0.94 | 0.98 | 1.13 | 1.32 |
| herleft bare | 1.16 | 1.40 | 1.35 | 1.49 | 1.70 |

The OG's strokes taper gently over about 8 px to about 75 % of their width at the skeleton tip; the real tip extends about 1 px beyond it. Use `--tip 0.6..1.0` with a taper of 8-14 px (the reink default for a free end is min(14, a quarter of the stroke)).

## 2. Rim band (P2)

| image | band RGB (median) | inside the line: fraction of edge | width p10 / p50 / p90 | on image-left / right | on lit / shadow side | outside the line (halo) frac / width |
|---|---|---|---|---|---|---|
| OG af7a | 167, 169, 179 | 0.22 | 3.2 / 6.9 / 11.2 | 0.34 / 0.11 | 0.11 / 0.45 | 0.06 / 1.5 |
| front clothed | 180, 191, 201 | 0.47 | 3.2 / 7.2 / 11.4 | 0.53 / 0.41 | 0.39 / 0.52 | 0.04 / 1.0 |
| front bare | 181, 193, 203 | 0.51 | 3.2 / 6.8 / 11.0 | 0.57 / 0.46 | 0.36 / 0.64 | 0.04 / 1.0 |
| back clothed | 180, 192, 204 | 0.68 | 3.4 / 6.3 / 10.4 | 0.70 / 0.67 | 0.69 / 0.54 | 0.01 / 3.8 |
| back bare | 183, 194, 206 | 0.76 | 3.4 / 6.3 / 10.2 | 0.77 / 0.75 | 0.66 / 0.84 | 0.01 / 4.2 |
| herleft clothed | 198, 192, 197 | 0.45 | 3.0 / 5.5 / 15.2 | 0.56 / 0.34 | 0.31 / 0.64 | 0.05 / 3.5 |
| herleft bare | 200, 193, 198 | 0.46 | 3.1 / 5.9 / 16.0 | 0.54 / 0.39 | 0.33 / 0.70 | 0.09 / 2.2 |
| herright clothed | 198, 191, 196 | 0.45 | 3.0 / 5.5 / 15.2 | 0.34 / 0.55 | 0.29 / 0.63 | 0.05 / 3.2 |
| herright bare | 200, 193, 197 | 0.46 | 3.1 / 5.8 / 16.0 | 0.39 / 0.53 | 0.31 / 0.71 | 0.09 / 1.8 |

What it means:
- **Side**: the band belongs INSIDE the black line. Any band colour outside it is a halo, which is a defect: reink removes it, and detect.py flags it as `halo`.
- **Where it appears**:
  - In the OG it is a rim light mostly on the shadow side (0.45 vs 0.11 on the lit side), more on image-left.
  - The bases carry it along 45-76 % of the edge.
  - reink `--band auto` keeps it only where the old line had a band. Gaps under 25 px are closed and islands under 15 px are dropped, so it starts and stops cleanly.
- **Width**:
  - OG 6.9 px; front 6.8-7.2; back 6.3; profiles 5.5-5.9 (p50).
  - P2 asks for a steady width. reink uses the measured median of the selected contour, clamped to 1.5-14 px, along the whole re-inked run. At cut ends it blends back to the original's band over at least 24 px, longer if the change is large.
  - Set `--band-width` explicitly to match a neighbouring fix on the same limb.
- **Colour**:
  - Front and back: blue-grey, about (181, 193, 204).
  - Profiles: a warmer mauve-grey, about (199, 193, 197).
  - OG: a darker grey (167, 169, 179).
  - reink keeps the local band colour, smoothed along the contour (σ 12 px).
- **v14 band defects**:
  - Doubled / ragged band edges: light cyan streaks inside the band at its edges, 15-19 RGB from the band colour. A clean band is 2-6. detect.py flags these as `streak`. They run along almost every limb in all views (`work/det2/back_bare_overlay.png`).
  - Band jitter (bandjag).
  - Halos.

## 3. Smoothness and crispness thresholds (gate.py / detect.py)

Calibrated on the OG's clean limb lines (boxes `OG_CLEAN_BOXES` in measure_style.py: legs and forearms; no hair, hands or feet). 40 px windows, step 20, along each edge.

| key | measure (per window) | threshold | OG clean p50 / p75 / p90 |
|---|---|---|---|
| pos | std of the edge's offset from a local cubic fit (Savitzky-Golay 11 px): jaggies / stair-steps | 0.0782 px (p75 × 1.25) | 0.052 / 0.063 / 0.078 |
| curv | std of curvature (σ 1.5 edge) minus a 21 px local cubic fit of it: wobble, kinks (tight smooth turns are not penalised) | 0.0210 /px | 0.012 / 0.017 / 0.028 |
| wj | std of line width minus its σ 4 smooth (junctions excluded) | 0.119 px | 0.074 / 0.095 / 0.166 |
| wjump | max width change over 3 px (junctions excluded) | 1.0 px | 0.24 / 0.32 / 0.67 |
| bj | std of band width minus its σ 4 smooth | 0.35 px | 0.06 / 0.11 / 0.90 |
| rise | median 10-90 % rise of the outer edge | 1.913 px (OG crisp p25 1.763 + 0.15) | 1.90 / 2.05 / 2.12 |
| fringe | p90 of grey fringe outside the line (max channel deviation from the background, 1-3 px out) | 8 | (OG sky not comparable) |
| halo | fraction of samples with band colour ≥ 1 px outside the line | 0.02 | |

Junctions (another stroke joining the line) are found where a circle 3.5 px wider than the line crosses ink 3 or more times. They are left out of the width statistics, because a junction reads as a width spike that is not a defect.

## 4. Regions the outline job must not change

`python3 tools/masks.py` builds `tools/masks/protect_{view}_{kind}.png` (gate.py `--view/--kind` uses them automatically):

| view | protected |
|---|---|
| front (clothed and bare) | face/neck job area `fix16/front/measure/allowed_mask.png` + 2 px, and chest job area `fix16/chest/measure/allowed_mask.png` + 2 px (`fix16/chest/mask_v16chest.png` replaces it automatically once it exists; it does not exist yet) |
| herleft / herright | the profile head: rows y ≤ 452 (chin/jaw bottom measured at y 430-445) |
| back | nothing: the back head and hair, and all hair below the heads, are in scope |

Front chest box (measured from the chest job's mask): **x 639..961, y 505..676**. It is also written as `tools/masks/front_chest_box.png` (a stricter rectangle, for anyone who wants it). The torso contour beside the bust lies outside the chest job's mask, so the outline job owns that contour.

## 5. Working recipe per contour (what the self-test does)

1. **Find defects**: `python3 detect.py BASE.png --out DIR --name V --view V --kind K --skip-protected`. Look at `V_overlay.png` and `V_crops3x_*.png`.
2. **Re-ink one contour**: `python3 reink.py --base BASE.png --out DIR --name N --box X0 Y0 X1 Y1 --pick x,y [--smooth 40..80 for limbs, 14..20 for toes/fingers] [--push / --nudge / --corner]`. Then check `N_debug4x.png` (red = old edge, green = new, dots = ctrl) and `N_ba3x.png`.
   - Put the box ends where the old line is clean, or where the band naturally ends. A cut in the middle of a badly streaked band shows as a band-width taper.
3. **Clean smudges**: `python3 clean.py --base N_result.png --out DIR --name N2 --box ... [--accumulate]`.
4. **Gate**: `python3 gate.py --base BASE.png --result FINAL.png --change CHANGE.png --view V --kind K --out DIR --name N`. It must print `GATE PASS`. Also look at the 3x sheet.
5. **Chain fixes on the same view**: feed each result as the next `--base`, and pass `--accumulate PREV_change.png` so the change mask covers the whole set. Gate the final result against the original v14 base with the accumulated change mask.
