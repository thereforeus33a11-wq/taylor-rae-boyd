# freckles14 calibration

This file explains how the body freckles were measured and what the tool aims for. The source of
truth is `calibration.json`: the same numbers plus every raw measurement, and the tool parameters
(`tool_params`, which `freckles14.py` reads when it loads). Run `write_calibration.py` to rebuild it
from `work/cal_measure.json` (written by `calibrate.py`), `freckles14.CAL`, `freckles14.ACCEPT` and
the demo stats.

All densities are **visible dots per 50x50 px at turnaround scale**. They are counted by the same
1x detector that checks the renders (`detect_dots(img, mask, min_contrast=8, max_d=6)`): luminance
minus a median-filtered background, a half-max diameter, contrast as the peak luminance drop, and a
core colour taken from the darkest 30% of the dot's pixels.

## 1. Scale: comic close-up to turnaround

| source | factor | landmark |
|---|---|---|
| dbcb6747 (rear close-up, both cheeks) | **0.621** | hip width from outline to outline is 825 px (x 172 to 997, y 350-450); back v13 is 512 px (x 571 to 1083, y 1140-1160). One cheek is 412 vs 256 px, which also gives 0.621. |
| page p1 9a2d88df | **0.4012** (0.621 / 1.548) | dbcb6747 is a crop of p1 at 1.548 page px per close-up px. The page shows the same dots at higher resolution and serves as the cross-check. |
| 3401617f (side-back close-up, page p1) | **0.63** | Same page scale as dbcb, so 0.621. Thigh depth just below the buttock is about 440 px (tilt-corrected) vs 280 px on herleft v13, which gives 0.61-0.64. |
| eb06e4b5 (rear from below, page p3) | 0.98 | Hip width about 520 vs 512 px. It shows little dot detail, so it is a cross-check only. |

These pairs are byte-identical: 54c7567f = dbcb6747, e7c77282 = 3401617f, de98bf99 = eb06e4b5.

## 2. Comic measurements (scaled to turnaround size, 1x detector)

| area | n | mean /50² | win p90 | win max | d median / p90 / max | contrast median / p90 | Clark-Evans (1x) | NN median |
|---|---|---|---|---|---|---|---|---|
| dbcb her-left, pale crescent | 127 | **37.4** | 44.4 | 50.9 | 2.26 / 3.39 / 5.05 | 30.4 / 61.6 | 1.31 | 5.6 px |
| dbcb her-left, tan below | 60 | 24.5 | 36.0 | 38.4 | 1.95 / 3.01 / 5.17 | 24.8 / 44.2 | 1.16 | 5.8 px |
| page p1 her-left, pale crescent | 107 | **30.9** | 39.9 | 43.2 | 2.26 / 3.19 / 3.91 | 32.1 / 68.0 | 1.33 | 6.2 px |
| page p1 her-left, tan below | 57 | 23.4 | 34.3 | 35.7 | 2.26 / 2.99 / 4.22 | 24.2 / 45.8 | 1.14 | 5.7 px |
| dbcb her-right, pale (narrow strip) | 22 | 25.0 | – | – | 2.26 / 2.99 / 4.22 | 26.9 / 58.4 | 1.25 | 6.7 px |
| 3401 side-back, tan | 152 | 15.3 | 35.9 | 41.5 | 2.26 / 3.19 / 5.75 | 24.0 / 46.8 | 0.96 | 6.3 px |

At native resolution, dbcb her-left pale measures d 2.53 / 3.57 / 4.95 close-up px, which is
1.57 / 2.22 / 3.07 px after the 0.621 scale. So the true dots are a little smaller than the 1x
half-max reading: the 1x reading of a 1.5 px dot is about 2 px. That is why the tool's stamp median
is 2.05 px and it reads 2.26 at 1x.

**Clumping.** The 1x detector merges dots with a gap under about 1 px, and that raises R. A purely
random (Poisson) field at crescent density measures R 1.20-1.30 with this detector. The comic's
1.31-1.33 on pale skin therefore means about random to slightly clumped at true resolution. The
native-resolution tan regions measure 0.92-1.09. At 3x the comic crescent shows many touching pairs
and triples, with small gaps between them. The detector cannot count touching dots, because they
merge into one detection, so the touching share was matched by eye.

**Tone variation.** The contrast spread is wide (pale: median 30, p90 62): a mix of a few dark cores,
mostly mid-brown dots and many faint specks. Dark dots are a little larger on average.

### Core colours (the darkest 30% of each dot's pixels, at turnaround scale)

| | dark quarter | median | faint quarter | skin (bg median) |
|---|---|---|---|---|
| comic pale (dbcb her-left) | #B1785D | #CC9579 | #DEAF94 | #E5AF92 |
| comic tan (dbcb her-left) | #AB5F42 | #C57B60 | #D99C83 | #DD8F74 |
| comic pale, native resolution | #A06C55 | #C0876D | #D3A287 | #E6AE92 |
| comic tan, native resolution | #A2583B | #BE7458 | #CE8E75 | #DF9176 |
| page p1 pale | #A47F68 | #BE9881 | #D5AF96 | #DDB398 |

Core/skin multipliers on pale at turnaround: dark (0.79, 0.73, 0.69), median (0.90, 0.86, 0.83),
faint (0.94, 0.92, 0.91). The darkest single pixel per dot has a median of #B27C62 (dbcb).

### Face freckle reference (canon, never changed)

Measured on the front clothed_v13 cheeks, (735-800, 285-330) and (830-905, 280-330):
- 155 dots, d median 1.13 px (p90 2.26).
- Cores: #8C5546 dark, #9E6654 median, #AD8672 faint, on #D98A74.
- Core/skin multiplier about 0.73.

The face freckles are smaller, darker and redder than the comic's body stipple. The body dots follow
the comic body, not the face. The shoulder demo crops show the face canon at the same scale for
comparison.

## 3. Targets (v14b)

| quantity | target | source |
|---|---|---|
| crescent, visible /50² (clothed, the sandy stipple) | mean 28-45 (tool), window max ≤ 60 | comic: dbcb her-left 37.4 / p90 44.4 / max 50.9; page p1 30.9 / 39.9 / 43.2; dbcb her-right 25.0 |
| mid cheek (bare, 20-70 px above the hem) | 11-24 | between the crescent and the top; look checker asked ~15-20 |
| top of the buttock (bare, `upper` polygon) | 3-9 | spec section 8 says 3-8; +1 for count noise on ~3 windows |
| tan 0-34 px below the tan step (bare) | 12-25 | comic: dbcb tan 24.5, p1 tan 23.4, 3401 15.3 |
| tan more than 40 px below the tan step | ≤ 10 | "carries on faintly a short way onto the tan" |
| shoulders and upper back (bare) | light dusting: mean ≤ 12, window max ≤ 25, at least 6 drawn | spec section 8 |
| visible diameter at 1x | median 1.8-2.8 | comic 1.95-2.26 |
| contrast at 1x | clothed crescent median 25-40; tan / pale 0.6-0.85 (mean over a view) | comic 27-32 and 0.75-0.82 |
| pixel darkening (1 - L / local median) | pale p95 ~0.12-0.17, p98 ~0.20-0.24 | comic pale 0.165 / 0.243 |
| clumping | inhomogeneous NN index 0.75-1.15 (shoulders 0.55-1.15); touching share 0.08-0.50 | see below |
| tones | dark / typical / faint 0.22 / 0.40 / 0.38 (shoulders 0.12 / 0.48 / 0.40) | contrast spread |

**Clumping.** The 1x detector merges dots closer than about a 1 px gap, and that pushes the
Clark-Evans R up: a purely random (Poisson) pattern at crescent density measures R 1.20-1.30 with
it. The comic's 1.25-1.35 therefore means "Poisson-like, a little clumped" in the crescent (v14a's
text said the comic was clumped; that was wrong). A plain R on the tool's own dot list is biased by
the density gradient (an uneven field looks clumped even when the dots are random), so v14b checks
the **inhomogeneous NN index**: the mean nearest-neighbour distance of the dots divided by the same
for Poisson samples of the same map. 1.0 means random for that map, < 1 clumped, > 1 even.

## 4. Dot-size decision (visual)

The sheets `demo/calibration_dot_size_1x.png` and `demo/calibration_dot_size_3x.png` (made by
`dot_size_check.py`, re-rendered with the v14b tone) set the comic crescent (dbcb6747 at 0.621)
beside the back her-left crescent rendered at the calibrated size x0.75, x1.0 and x1.3:

| size | visible /50² | d median | contrast median | look |
|---|---|---|---|---|
| x0.75 | 32.3 | 1.95 | 25.1 | fine grey sand at 1x, too uniform at 3x |
| **x1.00 (chosen)** | 30.3 | **2.26** | 28.2 | matches the comic crescent at 1x and 3x |
| x1.30 | 22.8 | 2.52 | 28.9 | blotchy; reads as spots or moles at 1x |

The look decided the size, not the count: bigger dots merge, so the detector counts fewer of them.
Stamp: lognormal median 2.05 px, sigma_log 0.28, clipped to 1.25-3.6 px, +10% in the densest areas;
faint specks 0.82x. Dots under 1.6 px get a slightly softer edge (sigma 0.62 instead of 0.45) so
that no dot renders as a single hard pixel.

**Density unit.** A map stores *expected* dots per 50x50 px of the field, before clothing or lines
hide any. In the dense crescent the 1x detector sees about **0.40-0.45** of them as separate dots
(neighbours merge, the faintest specks drop out); v14a's text said 55-65%, which was wrong for the
v14b tone. Crescent map means are ~78 (back) and ~85 (profiles) for ~33-35 visible. In sparse
areas (top of the cheek, shoulders) the detector sees ~0.6-0.75 of them.

## 5. Tool parameters (`freckles14.CAL`, `BUTT_PARAMS`, `SHOULDER_PARAMS`, `SHOULDER_SAMPLE`)

`calibration.json["tool_params"]` is written from `CAL`; `freckles14` reads it back only when
`calibration.json["tool_version"]` equals `freckles14.TOOL_VERSION` ("14b"), so a stale file can
never override newer code.

**Colour (v14b, matched to the comic's per-dot contrast and per-pixel darkening).** Multipliers on
the skin at full coverage; on pale skin #F2CCB5 (back crescent) and tan skin #E2A087:

| tone | multiplier | on pale | on tan (×0.9 in log) |
|---|---|---|---|
| dark | (0.745, 0.669, 0.622) | #B48871 | ~#AD6F58 |
| typical | (0.867, 0.826, 0.802) | #D2A991 | ~#C7876F |
| faint | (0.937, 0.918, 0.904) | #E3BBA4 | ~#D5947B |

Detected cores on the back render: pale p10 / median #B98F78 / #CFA58E; comic (dbcb, turnaround
scale) dark / median #B1785D / #CC9579 on #E5AF92. v14a's multipliers (0.70, 0.61, 0.555) etc. were
~1.5x too strong on pale skin (look checker; confirmed: v14a crescent contrast medians 29-45).

- tone_mix 0.22 / 0.40 / 0.38.
- **tan_strength 0.9**: a dot on tan keeps 90% of its log-darkening. Tan skin is darker, so the visible
  contrast on tan is ~0.7-0.8 of pale (back: mean 0.77), the comic's 0.75-0.82. v14a's 0.5 gave ~0.45.

**Clumping**
- Buttocks: loose_frac 0.35, rising to 0.80 where dense; Thomas clusters of mean 3.2 dots, spread
  1.8-4.2 px; min_sep_factor 0.85 (dots touch, never stack).
- Shoulders (`SHOULDER_SAMPLE`): loose_frac 0.6, clusters of mean 2.0 (max 3), spread 3-7 px; no
  cluster parent within 4 px of a hem or tan step.

**Density (`BUTT_PARAMS`, `SHOULDER_PARAMS`)**
- Buttocks: peak 140, floor 2, falloff 46, shape_p 2.2, two-scale noise warp 14 px / 60 px and
  7 px / 24 px, noise_amp 0.30, extent fade 26, fold gap 8, cleft fade 75 (min 0.42).
- Shoulders: peak 10, floor 1.2, falloff 60, shape_p 1.6, warp 14/45 and 6/20, noise_amp 0.45.
- Each area's shape comes from its lobes (`blobs`) in `maps/<view>.json`; the lobes are soft-unioned
  (cube root of the sum of cubes), so the peak is the densest lobe's weight × peak.

**Occlusion.** Garments cut dots at the hem as in the comic. A dot of which less than 40% would show
(`clothing_sliver_frac`) is moved up to 4 px until it is fully under the garment, so no sliver sticks
to a hem line. Ink lines and hair keep a 2 px clearance (`clear_px`).

**Erase grain.** Repainted spots get white noise at 1.0x the skin's high-pass level (MAD of the
sigma-1.2 high-pass, 4-10 px from the spots). Repainted / surrounding grain ratio on the demos
0.8-1.2.

## 6. Render verification (demo/, v13 freckles erased, then the tool applied)

Visible-at-1x numbers, leaving out marks present before the render. "c" = clothed, "b" = bare.

| view / area | drawn b / c | c crescent | b upper | b mid | b tan 0-34 | b tan > 40 | d median | contrast c crescent / b tan | map steps hem / tan | map CV along tan |
|---|---|---|---|---|---|---|---|---|---|---|
| back her-left | 823 / 429 | **32.9** | 5.9 | 13.3 | 22.7 | 5.1 | 2.26 | 28 / 23 | 1.09 / 1.10 | 0.69 |
| back her-right | 764 / 375 | **33.8** | 8.7 | 14.7 | 20.9 | 3.0 | 2.26 | 30 / 21 | 1.15 / 1.23 | 0.71 |
| herleft buttock | 186 / 124 | **35.2** | 2.9* | 18.4 | 21.0 | 10.4* | 1.95 | 27 / 19 | 1.11 / 1.22 | (line too short) |
| herright buttock | 204 / 116 | **33.5** | 2.9* | 20.2 | 11.6* | 1.7 | 2.26 | 26 / 22 | 0.99 / 0.99 | (line too short) |

\* small regions (under 4 windows): checked with 2 Poisson sigma of slack.

Cross-view (`demo/cross_view.json`): back cheeks 32.9 / 33.8 (map 77.6); herleft 35.2 (×1.06, map
×1.09), herright 33.5 (×1.01, map ×1.08), all within ±10%.

Shoulders (bare): mean 2.1-4.6 visible per 50², window max ≤ 12; drawn bare 32 / 16 (back), 6 / 9
(front), 27 (herleft), 25 (herright); on tan 7 / 5 (back), 10 (herleft), 7 (herright), reaching
53-85 px past the sleeve tan step; dark share 0.09-0.22.

**Dot lists:** size median 1.7-2.1, p90 2.5-3.1, max 3.6; touching share in the crescent 0.37-0.44;
inhomogeneous NN index 0.97-1.04 (buttocks), 0.77-1.05 (shoulders).

**Line checks:** stencil score hem 0.57-0.71, tan step 0.49-0.73 (limit 0.75; ~0.64 = unrelated);
clothed hem band ratio 0.92-1.23 (≥ 0.8; herleft 0.52 on ~23 expected dots passes with 2 sigma);
no row, clump or lone speck along a line after the tidy step; no dot within 3 px of a gluteal fold;
0 isolated one-pixel specks.

**Acceptance:** back 83/83, front 30/30, herleft 42/42, herright 42/42. No pixel changed outside
the erase polygons and supports or inside `erase_protect` (the face and hair are unchanged), and every
pixel identical in the v13 clothed and bare images is identical in the outputs.

**Erase:** v13 freckles detected inside the supports → residual detections after the erase: back
114 → 52 (c), 239 → 103 (b); front 3 → 3, 44 → 15; herleft 35 → 12, 61 → 24; herright 28 → 8,
49 → 18. The residuals were checked at 3x: tan-line junctions, ink ends and cel-shading corners, not
freckles.
