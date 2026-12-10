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

