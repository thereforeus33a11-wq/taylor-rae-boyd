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

## 3. Targets

| quantity | target | source |
|---|---|---|
| crescent, visible /50² (clothed, the sandy stipple) | mean 25-37, window p90 40-44, window max 43-51 | dbcb her-left 37.4 / 44.4 / 50.9; page p1 30.9 / 39.9 / 43.2; dbcb her-right 25.0 |
| tan just below the crescent | mean 15-25 | dbcb tan 24.5, p1 tan 23.4, 3401 15.3 |
| top of the buttock / near the cleft | 3-8 | spec section 8 |
| shoulders and upper back (bare) | light dusting: mean ≤ ~8, never > ~25 in any 50² window | spec section 8 |
| visible diameter at 1x | median 1.95-2.26, p90 3.0-3.4, max 4-5 | comic at turnaround |
| contrast at 1x | pale median 27-32; tan / pale 0.6-0.8 | comic |
| clumping | 1x R about 1.15-1.35 (detector); dot-list R 0.6-1.2; many touching pairs and small clumps | see above |
| tones | about 1/4 dark, 1/2 typical, 1/4-1/3 faint | contrast spread |

## 4. Dot-size decision (visual)

The sheets `demo/calibration_dot_size_1x.png` and `demo/calibration_dot_size_3x.png` (made by
`dot_size_check.py`) set the comic crescent (dbcb6747 at 0.621) beside the back her-left crescent
rendered at the calibrated size x0.75, x1.0 and x1.3:

| size | visible /50² | d median | contrast median | look |
|---|---|---|---|---|
| x0.75 | 32.3 | 1.95 | 25.0 | fine grey sand at 1x, too uniform at 3x |
| **x1.00 (chosen)** | 27.2 | **2.26** | 27.6 | matches the comic crescent at 1x and 3x |
| x1.30 | 20.8 | 2.52 | 29.1 | blotchy; reads as spots or moles at 1x |

The look decided the size, not the count. Bigger dots merge, so the detector counts fewer of them.
The chosen stamp: lognormal median 2.05 px, sigma_log 0.28, clipped to 1.25-3.6 px, and +10% in the
densest areas.

**Density unit.** A map stores *expected* dots per 50x50 px of the field. In the dense crescent the
1x detector sees about 55-65% of them as separate dots (neighbours merge and the faintest specks drop
out). A map peak of 55-66 therefore gives the comic's ~28-40 visible.

## 5. Tool parameters (`freckles14.CAL`, also `calibration.json["tool_params"]`)

**Size**
- size_median 2.05, size_sigma_log 0.28, size_min 1.25, size_max 3.6, size_density_gain 0.10

**Colour**
- Multiplier at full coverage, with the result on pale #F3CFB2:
  - mult_dark (0.70, 0.61, 0.555) → #AA7E63
  - mult_typ (0.785, 0.72, 0.68) → #BF9579
  - mult_faint (0.885, 0.85, 0.825) → #D7B093
- tone_mix 0.24 / 0.46 / 0.30
- tan_strength 0.5: on tan a dot keeps half its darkening.

**Clumping**
- loose_frac 0.35, rising to 0.80 where the field is dense.
- Thomas clusters: mean 3.2 dots, spread 1.8-4.2 px.
- min_sep_factor 0.85: dots may touch, never stack.

**Density defaults**
- Buttock: peak 62, floor 1.6.
- Shoulder: peak 11, floor 2.6.
- Per area in `maps/<view>.json`:
  - back her-right peak 66;
  - back her-left falloff 36;
  - herleft and herright peak 55, falloff 32;
  - front shoulders peak 13 and 10.

**Rendering**
- clear_px 2.0: a dot that would come within 2 px of a hem, outline, ink line or hair is dropped whole, never clipped.

The rendered cores measure as close to the comic as the detector allows:

| | rendered (demo, back her-left) | comic |
|---|---|---|
| pale, dark quarter | #AE836D, mult (0.81, 0.75, 0.71) | (0.79, 0.73, 0.69) |
| pale, median | #CBA088, mult (0.86, 0.81, 0.79) | (0.90, 0.86, 0.83) |
| tan, median | #C6876F, mult (0.91, 0.89, 0.87) | (0.91, 0.87, 0.84) |

On tan the dots are a little fainter than the comic's darkest tan dots, as spec section 8 asks
("fainter on tan").

## 6. Render verification (demo/, v13 freckles erased, then the tool applied)

These are visible-at-1x numbers that leave out marks present before the render. "c" is the clothed
image and "b" the bare image.

| view / area | dots (drawn bare / clothed) | c crescent mean / p90 / max | b crescent | b upper | d median | contrast c/b | 1x R crescent (c / b) |
|---|---|---|---|---|---|---|---|
| back her-left | 796 (621 / 396) | **26.5** / 33.9 / 48.2 | 28.6 | **6.5** | 2.26 | 28.6 / 29.2 | 1.24 / 1.32 |
| back her-right | 781 (660 / 316) | **33.1** / 40.4 / 47.9 | 35.6 | **6.5** | 2.26 | 44.5 / 43.0 | 1.23 / 1.27 |
| herleft buttock | 356 (205 / 124) | **33.3** / 37.2 / 38.9 | 40.3 | **5.8** | 2.26 | 35.1 / 36.4 | 1.17 / 1.26 |
| herright buttock | 381 (206 / 119) | **27.5** / 33.9 / 34.5 | 30.7 | **5.8** | 2.26 | 40.8 / 45.1 | 1.12 / 1.21 |

Shoulders (bare, visible mean / window max per 50²; drawn bare dots, of which on tan):

| area | mean | window max | drawn bare | on tan |
|---|---|---|---|---|
| back her-left | 6.0 | 21.7 | 56 | 6 |
| back her-right | 6.4 | 15.3 | 49 | 10 |
| front her-right | 2.1 | 8.3 | 14 | 1 |
| front her-left | 3.6 | 14.4 | 26 | 5 |
| herleft | 4.2 | 15.1 | 46 | 19 |
| herright | 3.3 | 13.0 | 32 | 9 |

**Dot lists**
- Size median 1.86-2.11, p90 2.6-3.15, max 3.6.
- Tones: 25% dark, 46% typical, 28% faint.
- Clark-Evans R: 0.78 / 0.82 on the back buttocks, 0.89 / 0.90 on the side buttocks, 0.53-0.77 on the shoulders.
- Touching share in the crescent: 0.30-0.42.
- NN median 3.3 px (all dots, including those hidden by clothing).

**Line checks**
- Hugging ratio (drawn dots within 6 px of a line, against 6-24 px away):
  - hem 1.27-1.52;
  - tan line 0.55-1.34;
  - limit 1.8.
- Stencil score (iso-line alignment with the line):
  - hem 0.64-0.70;
  - tan line 0.59-0.82;
  - sleeve line 0.49-0.74;
  - limit 0.85.
- No dot within 3 px of a gluteal fold.

**Acceptance:** back 40/40, front 13/13, herleft 20/20, herright 20/20. No pixel changed outside
the erase polygons and freckle supports, so the face is unchanged.

**Erase**
- v13 freckles detected inside the supports, against residual detections after the erase:

  | view | clothed | bare |
  |---|---|---|
  | back | 120 → 58 | 243 → 105 |
  | front | 15 → 14 | 56 → 25 |
  | herleft | 43 → 20 | 69 → 33 |
  | herright | 36 → 16 | 57 → 26 |

- The residuals were checked at 3x: they are tan-line junctions, cel-shading corners and pinch
  shadows that the detector also counts, not freckles.
