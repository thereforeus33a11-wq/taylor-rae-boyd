# freckles15 calibration

This file explains how the v15 numbers were set. The source of truth is `calibration.json`, written by
`write_calibration15.py`. It holds:
- every tool parameter (`tool_params` = `CAL`, `v15_params`, `factors_tan`, `factors_tee`, the sampling
  styles, `spot_params`, `tan_anchors`);
- the acceptance limits;
- the v15 targets;
- the demo measurements (`demo`) and the repaint test (`repaint_test`);
- the v14b comic measurements this all rests on (`scale`, `comic_measurements`, `face_reference`, `v14b`).

`freckles15` reads `tool_params` back only when `tool_version` is "15". The file holds `CAL` exactly,
so reading it changes nothing (checked: byte-identical output with and without it).

**Density unit.** A map stores *expected* dots per 50×50 px of the field, before clothing, lines or
hair hide any, at turnaround scale (about 2300 px from crown to sole). "Visible at 1x" is what the v14b
detector finds in the render: `detect_dots(img, mask, min_contrast=8, max_d=6)`. In the dense patch
it sees about 0.40 of the map as separate dots, because neighbours merge and the faintest specks drop
out. In sparse areas it sees about 0.5-0.75.

## 1. Scale: comic to turnaround (v14b, unchanged)

| source | factor | landmark |
|---|---|---|
| dbcb6747 (rear close-up, both cheeks) | **0.621** | hip width 825 px vs 512 px on the back view; one cheek 412 vs 256 px |
| page p1 9a2d88df, rear panel | 0.4012 (0.621 / 1.548) | dbcb6747 is a crop of this panel |
| 3401617f (side-back close-up) | **0.63** | thigh depth below the buttock, about 440 vs 280 px |
| eb06e4b5 (rear from below) | 0.98 | hip width; little dot detail, cross-check only |
| 9a2d88df, standing figure (demo arm crop) | 0.80 | navel gem to shorts button, 253 vs 202 px on the front view; approximate, because the comic torso is drawn longer |
| 6df88b20, bike panel (demo thigh-front and shin crops) | 1.31 | navel gem to shorts button, 154 vs 202 px; approximate |

## 2. What the comic shows (v14b measurements, at turnaround scale, 1x detector)

| area | visible /50² | notes |
|---|---|---|
| dbcb her-left, the dense stipple next to the shorts edge | **37.4** (p90 44, max 51) | page p1: 30.9 |
| dbcb her-left, tan below | 24.5 | page p1: 23.4 |
| 3401 side-back, tan | 15.3 (p90 36, max 42) | |
| arm, thigh front, shin (9a2d88df, 6df88b20, 12798f63, 34f934ad, e0ecdde0) | none visible at their scale | see section 7 |

- **Dots.** Visible diameter median 2.0-2.3 px at 1x; the true diameter is about 1.6 px. The contrast
  spread is wide: a few dark cores, mostly mid-brown, and many faint specks (tones 0.22 / 0.40 /
  0.38). On tan the contrast is about 0.75-0.82 of the contrast on pale.
- **Clumping.** Poisson-like to slightly clumped (inhomogeneous NN index about 1.0).

The v14b render verification put the crescent at map 78-85 for 31-35 visible at 1x. That map level
is the v15 patch target (L6).

## 3. v15 targets and parameters (DECISIONS L1, L2, L5, L6; RULES_J J4.1-J4.4)

**The butt patch (L1, L6).**
- **Where and how dense.** The patch sits on the TANNED lower buttock below the pale strip, at the
  crescent density: map 78-85, target 81 (`patch_target`).
  - The plateau `butt_peak` is 92, so the core mean comes out at 76-81. The core is where the patch
    is ≥ 85% of its plateau; the mean includes the 85-100% shoulder, the cleft and fold factors and
    the outline cap.
  - Demo: back 81.2, profiles 78.8.
- **Down the thigh.** It carries down the backs of the thighs and fades to 0 at t = 0.55
  (`patch_fade_t`), where t runs from 0 at the fold to 1 at the knee. At mid-thigh only the scatter is
  left (demo: mid-thigh map / scatter = 1.00).
- **By surface direction.** Weight 1 within 30° of straight back. At the outer side it falls to 0.30
  (the comic side-back panel: about 22-28 map), reaching 0 at 135°. At the inner side it falls to
  0.35 (lighter toward the inner thigh), reaching 0 at 125°.
- **At the shorts line.** A crisp ramp, W 12 px (L6: 7-14), using the J4.3 g(d) ramp anchored at the
  tan line's 50% point.
- **Cleft and crotch.** The inner third toward the cleft is ×0.35: the factor starts 30 px from the
  cleft line and reaches full at 110 px. The last 20 px at each crotch end are 0, with a 16 px fade.
  There are no cleft-end lobes.
- **Fold crease.** 0 within 3 px and ×0.5 within 10 px. The fold is found in the bare image's ink
  inside the view's `fold_zone`.

**Covered skin under the denim (L2, J4.3).**
- Per buttock: 1-2 faint spots (d 3-4 px, contrast 0.10-0.15) and a mole with p 0.5 (d 3-5 px).
- Front hip and groin: 0-1 spot and a mole with p 0.5.
- Every spot is ≥ 15 px from the cleft, a hem, a tan line and ink, and ≥ 40 px from other spots.
- One seed (15777) gives every site; each view shows the sites it can see. They are not mirrored.
- Spots go only on skin that the clothed image hides.

**The body scatter (L5, L6, J4.3).**
- `L` = 81 / 3 / 1.6 = 16.9 map, so the densest scatter zone (factor 1.6) is 1/3 of the patch.
- The zone factors × L, per segment and surface direction (A anterior, P posterior, Lat, Med), follow
  L6's order: forearms ≈ fronts of the thighs > upper arms below the sleeve > shins > lower back >
  flanks > midriff.

| segment | TAN skin A / P / Lat / Med | under the tee A / P / Lat / Med |
|---|---|---|
| forearm | 1.0 / 1.6 / 1.6 / 0.5 | 0.4 / 0.4 / 0.4 / 0.2 |
| upper arm | 0.6 / 1.4 / 1.4 / 0.5 | 0.3 / 0.4 / 0.4 / 0.15 |
| shoulder | 0.6 / 1.4 / 1.4 / 0.5 | 0.4 / 0.4 / 0.4 / 0.2 |
| neck band (V of the chest, nape) | 0.9 / 0.3 / 0.9 / 0.9 | 0.15 / 0.25 / 0.15 / 0.15 |
| bare lower breast | 0.4 / 1.25 / 0.7 / 0.7 | 0.15 / 0.25 / 0.05 / 0.05 |
| midriff, lower back, flanks | 0.7 / 1.25 / 1.0 / 1.0 | 0.15 / 0.25 / 0.05 / 0.05 |
| pelvis (outer hip below the cuff) | 0.7 / 1.25 / 1.2 / 1.2 | 0.15 / 0.25 / 0.05 / 0.05 |
| thigh | 1.6 / 1.0 / 1.2 / 0.5 | – |
| knee | 1.3 / 0.35 / 1.1 / 0.9 | – |
| shank | 1.3 / 0.9 / 1.1 / 0.9 | – |
| foot (top) | 1.3 / 0.4 / 1.0 / 1.0 | – |
| hand | 0 (wrist fade only; J4.3's 1.4 is an option) | 0 |

The factors are blended within each surface (σ 14 px) and across ink-free seams (σ 20 px), so no
part border shows as a density edge.

**Other modifiers.**
- The lower back under the hair tips is ×0.5, fading in over 35 px.
- Patchiness: 0.30 at 50 px plus 0.10 at 20 px (J4.1: ±30% at about 40-60 px).
- Outline cap: within 25 px of a silhouette, no denser than the face-on value inside, with dots
  flattened along the outline.
- Cap 100.

**Ramps (J4.3 g(d)).**
- Shorts: crisp, W 12. Strap marks get the same crisp ramp.
- T-shirt: soft, ramping to the under-tee value, not to 0. W is 25 at the sleeve and the V-neck and 80
  at the crop hem.

The demo measures at the line, at W/2 and beyond the ramp:
- at W/2, 0.50-0.51 of the beyond-ramp level (denim) and 0.39-0.47 (tee), against g = 0.5;
- within 2 px of the line, 0.11-0.14;
- beyond the ramp, flat: band ratio 0.86-1.07.

## 4. Dot style (v14b `CAL`, unchanged)

| parameter | value |
|---|---|
| size | lognormal, median 2.05 px, σ_log 0.28, clipped to 1.25-3.6 px; +10% where dense; faint specks ×0.82 |
| tone | dark / typical / faint 0.22 / 0.40 / 0.38 (patch), 0.14 / 0.46 / 0.40 (scatter) |
| colour | multipliers at full coverage: dark (0.745, 0.669, 0.622), typical (0.867, 0.826, 0.802), faint (0.937, 0.918, 0.904) |
| colour on tan | tan_strength 0.9 |
| patch stipple (`PATCH_SAMPLE`) | loose share 0.35 → 0.80 toward the densest map (ref 110); Thomas clusters of 3.2 dots, spread 1.8-4.2 px |
| scatter (`SCATTER_SAMPLE`) | loose share 0.12 → 0.62 over map 10-40; clusters of 3-6 dots, spread 2.2-3.8 px (J4.1: below map 15, loose clusters 8-15 px across) |
| separation | min_sep_factor 0.85: dots touch, never stack |
| clearance | 2 px from ink, hair and every non-skin pixel; a dot is dropped whole, never clipped |
| hem slivers | a dot of which under 40% would show is tucked under the garment |

Demo results:
- visible d median 2.26-2.52 px (limit 1.6-2.8);
- patch inhomogeneous NN index 0.98-1.11 (limit 0.70-1.15);
- no isolated one-pixel specks.

## 5. Tan level, zones and the repaint

**Tan level.** Each skin colour is fitted to PALE(t)^(1-e) · TAN(t)^e per channel. P and T are
interpolated in log space between lit and shaded anchors, measured on the v14 art:
- TAN: lit (226,160,135), shaded (180,111,87);
- PALE: lit (241,209,178), shaded (185,150,119).

e is shading-invariant: PALE about 0, MED about 0.4, TAN about 1.

**Zones.**
- First pass: threshold 0.6. Untanned areas take the garment they touch (≤ 45 px): blue = denim;
  white or red above `y_tee_split` = tee; below `y_feet_split` = other.
- Second pass: per garment, the threshold is the midpoint between that garment's median level and the
  tan median. That is the tan line's 50% point, where the ramps are anchored.

**Repaint test** (`check_repaint15.py`, all four views):
- tee skin pushed to e = 0.4 (MED);
- untanned denim skin to PALE_R (G ×0.970);
- the clothed image changed the same way.

Results:
- The thresholds move with the art, e.g. tee 0.53 → 0.665 on the back.
- The zone boundaries move 0.03-0.53 px on average.
- The maps correlate at 0.992-1.000, with the total within 0.5%.
- Every acceptance check passes. Numbers are in `calibration.json["repaint_test"]` and the README.

## 6. Acceptance limits (`ACCEPT15`) and why

| check | limit | why |
|---|---|---|
| patch_core_map | 72-92 | target 78-85; slack for the plateau-vs-core shape and noise |
| patch_core_visible | 15-45 /50² at 1x | comic tan-side 15-25, the crescent 31-37, max about 50 |
| patch_mid_thigh_over_scatter | 0.75-1.45 | faded to the scatter level by mid-thigh |
| scatter_over_patch | 0.25-0.42 | L6: about 1/3 |
| zone_order | non-increasing, 5% | L6 order (pure regions: one dominant facing, away from ramps, hair and outline) |
| tee_level_xL | ≤ 0.54 | under the tee ≤ 0.4 L, plus noise |
| tee_ramp_floor | 0.65-1.45 | the tee ramp ends at the under-tee value, not at 0 |
| ramp_half / ramp_at_line | 0.3-0.7 / ≤ 0.22 | the J4.3 ramp: g(W/2) = 0.5, g(0) = 0.1 |
| beyond_ramp_band | 0.8-1.25 | no second step or band parallel to a line beyond the one ramp |
| beyond_ramp_stencil | ≤ 0.75 | the map beyond the ramp must not trace the line (about 0.64 = unrelated) |
| ink_band_ratio / ink_hugging | 0.8-1.25 / ≤ 1.8 | no band along ink lines |
| rows / line_clumps | 0 | relative to the map, in both images |
| clothed_hem_band | ≥ 0.75, or not significantly below it (one-sided Poisson 5%) | one draw has only 15-30 dots in the 6 px band; over 6 draws the band carries 0.88-0.97 of its expectation |
| dot_d_median | 1.6-2.8 px | comic 1.95-2.26 |
| patch_inhom_nn | 0.70-1.15 | Poisson-like stipple |
| cross_view | 0.75-1.33 | the same skin zone in two views (map, outside the ramps) |
| herright vs mirrored herleft | ratio 0.9-1.1, corr ≥ 0.9 | herright = herleft mirrored |

Byte and zero checks are exact (0 px): the face, outside the supports, zero zones, one layer,
clothed/bare agreement, the fold within 3 px and the crotch ends.

## 7. Measured on the demo, and what the comic cannot set

The per-zone maps and drawn densities for all four views are in the README tables and in
`demo/densities.json`:
- **Patch core:** map 81.2 (back) and 78.8 (profiles); visible 31.9 / 25.0 / 26.6 at 1x.
- **Densest scatter zone over the patch:** 0.31-0.33. The forearm backs are 25 and the thigh fronts
  26 (front view).
- **Under the tee:** 1.6-6.0.

The comic close-ups that show the arm, the thigh front and the shin show no freckles at their scale
(12798f63, 34f934ad, e0ecdde0, 6df88b20, the 9a2d88df standing figure). The scatter level there comes
from L6's "1/3 of the patch", not from a comic count. The demo crops set the comic beside the render
at the same scale so the look can be judged.
