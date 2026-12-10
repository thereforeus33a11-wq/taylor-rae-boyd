# v14 interior line and form-shading style (measured)

Measured by `measure_style.py` on the eight v14 bases (fix14/<view>/{clothed,bare}_v14.png). Machine-readable copy: `style.json` (defline.py and gate.py read it).

## Quick reference for the view artists

| image | dark ink RGB | ink on pale skin | gate ref edge w median / p75 (px) | FWHM median | taper: 80 % of peak at (px) | defline default taper_px | shade M tan (s=1) | typical strength | shade transition (px) |
|---|---|---|---|---|---|---|---|---|---|
| front clothed | (24, 6, 4) | (131, 95, 76) | 1.25 / 1.53 | 1.74 | 20.9 | 29.4 | (206, 180, 167) | 0.28 | 14.8 |
| front bare | (24, 6, 4) | (123, 85, 67) | 1.30 / 1.54 | 1.87 | 22.7 | 32.0 | (201, 172, 159) | 0.28 | 14.6 |
| back clothed | (20, 11, 14) | - | 1.13 / 1.48 | 1.98 | 15.6 | 22.0 | (203, 173, 160) | 0.21 | 35.8 |
| back bare | (20, 11, 14) | (40, 19, 16) | 1.16 / 1.50 | 1.97 | 16.7 | 23.5 | (201, 171, 158) | 0.24 | 35.5 |
| herleft clothed | (20, 4, 3) | (93, 49, 35) | 1.47 / 1.59 | 1.87 | 13.5 | 19.0 | (203, 178, 162) | 0.23 | 17.6 |
| herleft bare | (18, 4, 3) | (24, 10, 8) | 1.47 / 1.59 | 2.01 | 13.4 | 18.9 | (204, 178, 162) | 0.23 | 16.8 |
| herright clothed | (20, 4, 2) | (93, 49, 34) | 1.48 / 1.60 | 1.89 | 12.6 | 17.7 | (204, 177, 162) | 0.23 | 17.4 |
| herright bare | (18, 5, 3) | (24, 10, 8) | 1.49 / 1.60 | 2.08 | 13.8 | 19.4 | (204, 178, 162) | 0.23 | 16.6 |

Reading it:
- **Ink is a normal (opaque) colour, not a multiply.** The dark interior lines have the same near-black red-brown core on tan and on pale skin (back and profiles: pale-skin cores stay dark). The one exception is the front hip V / groin crease, a separate lighter brown line (123, 85, 67) on the pale skin (defline: "color" set to it; gate.py accepts it as the crease ink). defline's default colour is each view's dark ink.
- **Widths.** v14 interior lines are thin: FWHM median 1.7-2.1 px; per line the peak coverage width runs from about 1.1-1.3 px (thigh, hip V, creases) through 1.6-2.2 px (knee lines, collar lines) to 2.4-2.8 px (back buttock cleft and gluteal folds); the profiles' buttock contour lines reach 3.2-3.8 px. defline's default peak is 2.0 px; set "width" per line.
- **Ends.** Both ends taper over most of a short line; on long lines the width reaches 80 % of the peak about 13-23 px from the visible tip (front longest, profiles shortest), with a faint 2-5 px tip. The widest point sits near the middle (median 0.5-0.7 of the length). defline's default profile reproduces this: start/end 0.15 px, pow 0.65 ease over taper_px (column above), capped at half the length.
- **Crispness.** A perfectly anti-aliased edge measures 0.8-1.6 px here depending on sub-pixel phase and line width (crisp defline strokes: 0.86 px at 1 px wide, 1.15 at 1.5 px, 1.42 at 2-2.5 px; a 0.5 px Gaussian blur adds 0.1-0.25, 0.7 px adds 0.35-0.5). So gate.py compares like with like: the new lines' median against v14's lines of the same FWHM class (+0.15 px), and the p75 against this image's p75 (+0.15 px).
- **Form shading.** A warm multiply: per unit of luma drop red falls ~0.78, green ~1.18, blue ~1.40. Multiply colour M ~ (204, 178, 162) at strength 1.0 = v14's deepest tan form shadow (luma -26 %); ordinary soft shading is strength ~0.2-0.3. Pale skin in v14 is shaded less (deepest -13 to -19 %), but DECISIONS C wants the same form on pale skin: use the same M with clip "skin" so a shadow crosses the tan line continuously (the multiply keeps the tone step). Shading edges are soft: 10-90 % transition ~12-19 px (front, profiles) and ~26-36 px (back) -> feather ~8-12 px and ~15-20 px.

## How it is measured

- Interior lines: dark thin lines inside the skin. Skin mask (masks.py) eroded 4 px, so the black outline, its anti-aliasing and the blue-grey rim band never count; hair, clothes, the head/neck and the front chest box are excluded. Line darkness D = grey closing (9 px ellipse) - luma; D > 25; skeleton components >= 12 px long with mean width <= 4 px (freckle dots rejected).
- At each skeleton pixel: Hessian normal, sub-pixel centre, a luma cross-section (bilinear, 0.1 px steps, +-7 px). Valid when both sides rise >= 20 levels to a clean skin plateau (no second line within 0.8 px).
- **edge width** = 10-90 % rise distance from the core to the skin on each side (px). **FWHM** = width at half depth (px). **coverage width** = darkness area / (skin luma - ink luma): the stroke width a fully inked line would need to make that much darkness (px). **ink** = core colour of the darkest 15 % of the profiles with FWHM >= 1.6 px (the core pixel fully covered).
- Note: thin lines have no plateau, so FWHM and edge width depend on line width; a perfectly box-filtered edge measures 0.8-1.6 px depending on sub-pixel phase. Compare like with like (gate.py measures new strokes with the same code).

## Summary per image (all interior lines)

| image | profiles | ink RGB (full coverage) | ink luma | edge w median / p75 (px) | FWHM median / p90 | coverage w median / p90 | core luma median | depth median |
|---|---|---|---|---|---|---|---|---|
| front clothed | 1072 | (24, 6, 4) | 11 | 1.341 / 1.558 | 1.81 / 2.50 | 1.16 / 2.15 | 50 | 94 |
| front bare | 1467 | (24, 6, 4) | 11 | 1.353 / 1.564 | 1.92 / 2.43 | 1.07 / 1.97 | 88 | 83 |
| back clothed | 376 | (20, 11, 14) | 14 | 1.161 / 1.485 | 1.81 / 2.83 | 0.74 / 2.72 | 70 | 64 |
| back bare | 764 | (20, 11, 14) | 14 | 1.172 / 1.513 | 1.88 / 2.81 | 1.18 / 2.66 | 46 | 105 |
| herleft clothed | 313 | (20, 4, 3) | 9 | 1.360 / 1.584 | 1.78 / 3.17 | 0.97 / 3.10 | 60 | 79 |
| herleft bare | 520 | (18, 4, 3) | 8 | 1.387 / 1.588 | 1.94 / 3.19 | 1.15 / 3.12 | 58 | 87 |
| herright clothed | 315 | (20, 4, 2) | 9 | 1.380 / 1.585 | 1.79 / 3.20 | 0.97 / 3.12 | 59 | 80 |
| herright bare | 534 | (18, 5, 3) | 9 | 1.412 / 1.592 | 1.97 / 3.23 | 1.18 / 3.16 | 57 | 94 |

### Gate reference (feet band y >= 2250 excluded: the regenerated feet are softer than the rest, D)

| image | profiles | edge w median / p75 | FWHM median / p90 | coverage w median / p90 | feet edge w median (n) |
|---|---|---|---|---|---|
| front clothed | 934 | 1.253 / 1.533 | 1.74 / 2.25 | 1.14 / 2.16 | 1.577 (138) |
| front bare | 1362 | 1.296 / 1.541 | 1.87 / 2.33 | 1.07 / 1.98 | 1.879 (105) |
| back clothed | 268 | 1.131 / 1.475 | 1.98 / 2.83 | 1.42 / 2.74 | 1.295 (108) |
| back bare | 614 | 1.161 / 1.501 | 1.97 / 2.81 | 1.51 / 2.67 | 1.249 (150) |
| herleft clothed | 247 | 1.472 / 1.594 | 1.87 / 3.21 | 1.07 / 3.21 | 0.928 (66) |
| herleft bare | 451 | 1.465 / 1.594 | 2.01 / 3.23 | 1.22 / 3.20 | 0.928 (69) |
| herright clothed | 251 | 1.484 / 1.596 | 1.89 / 3.26 | 1.11 / 3.22 | 0.913 (64) |
| herright bare | 464 | 1.486 / 1.598 | 2.08 / 3.27 | 1.28 / 3.22 | 0.923 (70) |

## Ink on tan vs pale skin (normal or multiply?)

| image | ink on tan | ink on pale | darkest-10 % core on tan (skin under it) | darkest-10 % core on pale (skin under it) | edge w tan / pale |
|---|---|---|---|---|---|
| front clothed | (24, 6, 4) | (131, 95, 76) | (24, 2, 0) ((186, 123, 110)) | (130, 93, 74) ((225, 178, 147)) | 1.344 / 1.325 |
| front bare | (24, 6, 4) | (123, 85, 67) | (24, 6, 4) ((180, 118, 102)) | (122, 84, 67) ((211, 166, 136)) | 1.391 / 1.275 |
| back clothed | (20, 11, 14) | - | (20, 11, 14) ((183, 120, 97)) | - (-) | 1.161 / nan |
| back bare | (20, 11, 14) | (40, 19, 16) | (20, 11, 14) ((186, 121, 99)) | (40, 19, 16) ((225, 183, 156)) | 1.131 / 1.379 |
| herleft clothed | (18, 4, 2) | (93, 49, 35) | (20, 8, 8) ((194, 138, 119)) | (93, 49, 35) ((204, 156, 124)) | 1.334 / 1.472 |
| herleft bare | (11, 3, 2) | (24, 10, 8) | (11, 3, 2) ((202, 139, 115)) | (24, 10, 8) ((209, 167, 136)) | 1.360 / 1.430 |
| herright clothed | (19, 4, 2) | (93, 49, 34) | (20, 4, 2) ((193, 136, 118)) | (92, 48, 34) ((198, 142, 112)) | 1.372 / 1.481 |
| herright bare | (12, 3, 1) | (24, 10, 8) | (12, 3, 2) ((201, 139, 115)) | (24, 10, 8) ((209, 168, 136)) | 1.393 / 1.465 |

## Taper (how the ends thin out)

Width along the line from the visible tip, as a fraction of the line's peak coverage width (median over all free line ends). "faint tip" = how far past the measurable end the line stays visible (D > 6). "peak position" = where along the line the widest point sits (0 = one end, 0.5 = middle).

| image | ends | 0-2 | 2-4 | 4-6 | 6-8 | 8-12 | 12-16 | 16-24 | 24-32 | 32-48 | dist to 80 % (median, IQR) | faint tip | peak pos (IQR) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| front clothed | 36 | 0.23 | 0.36 | 0.41 | 0.43 | 0.56 | 0.63 | 0.80 | 0.82 | 0.78 | 20.9 [14.5, 27.9] | 3.75 | 0.61 [0.43, 0.83] |
| front bare | 43 | 0.23 | 0.36 | 0.42 | 0.45 | 0.57 | 0.65 | 0.79 | 0.83 | 0.77 | 22.7 [14.4, 27.9] | 3.75 | 0.5 [0.4, 0.65] |
| back clothed | 19 | 0.32 | 0.64 | 0.59 | 0.57 | 0.76 | 0.84 | 0.96 | 0.93 | 0.98 | 15.6 [10.7, 27.7] | 4.75 | 0.46 [0.21, 0.63] |
| back bare | 35 | 0.32 | 0.38 | 0.55 | 0.51 | 0.69 | 0.80 | 0.92 | 0.97 | 0.91 | 16.7 [11.2, 27.1] | 3.5 | 0.48 [0.28, 0.66] |
| herleft clothed | 13 | 0.37 | 0.63 | 0.71 | 0.76 | 0.87 | 0.90 | 0.91 | 0.97 | 0.59 | 13.5 [12.4, 36.3] | 1.75 | 0.66 [0.47, 0.8] |
| herleft bare | 20 | 0.37 | 0.63 | 0.74 | 0.78 | 0.78 | 0.89 | 0.88 | 0.86 | 0.68 | 13.4 [5.7, 34.4] | 2.62 | 0.61 [0.34, 0.81] |
| herright clothed | 12 | 0.37 | 0.64 | 0.71 | 0.77 | 0.83 | 0.92 | 0.92 | 0.96 | 0.59 | 12.6 [10.6, 30.8] | 1.75 | 0.71 [0.62, 0.81] |
| herright bare | 20 | 0.37 | 0.71 | 0.71 | 0.78 | 0.81 | 0.88 | 0.85 | 0.93 | 0.68 | 13.8 [5.7, 30.8] | 2.62 | 0.68 [0.45, 0.82] |

## Per view and band

### front clothed

| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |
|---|---|---|---|---|---|---|
| shoulders_upperback 446-660 | 137 | (24, 0, 0) | 1.242 / 1.556 | 1.73 | 1.63 / 2.16 | 25 |
| torso_waist 660-960 | 189 | (57, 25, 16) | 1.094 / 1.397 | 1.45 | 0.67 / 1.43 | 101 |
| hips_groin_buttocks 960-1235 | 102 | (124, 74, 60) | 1.345 / 1.543 | 2.04 | 0.99 / 1.12 | 97 |
| thighs 1235-1580 | 200 | (32, 12, 9) | 1.386 / 1.572 | 1.83 | 1.29 / 2.08 | 47 |
| knees 1580-1800 | 306 | (24, 6, 4) | 1.221 / 1.512 | 1.75 | 1.51 / 2.43 | 22 |
| feet 2250-2528 | 138 | (30, 2, 1) | 1.577 / 1.683 | 2.54 | 1.18 / 2.10 | 96 |

Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; core RGB 10th pct; on tan):

- [717, 1276, 742, 1392] len 126.4, peak w 1.28, edge 0.988, core (74, 36, 28), tan
- [706, 1629, 736, 1738] len 121.4, peak w 1.66, edge 0.852, core (31, 3, 0), tan
- [686, 458, 781, 488] len 107.4, peak w 2.16, edge 1.227, core (26, 0, 0), tan
- [819, 458, 914, 488] len 107.4, peak w 2.16, edge 1.254, core (26, 0, 0), tan
- [663, 925, 698, 1015] len 105.1, peak w 1.11, edge 1.269, core (123, 74, 59), tan
- [636, 1633, 652, 1726] len 99.6, peak w 2.6, edge 1.38, core (24, 6, 4), tan
- [907, 925, 937, 1005] len 92.4, peak w 1.07, edge 1.205, core (133, 83, 68), tan
- [943, 1650, 953, 1707] len 61.1, peak w 1.64, edge 1.373, core (61, 28, 19), tan
- [878, 1702, 894, 1749] len 53.6, peak w 2.56, edge 1.321, core (14, 10, 10), tan
- [1025, 768, 1037, 814] len 51.0, peak w 1.73, edge 1.347, core (61, 28, 19), tan

### front bare

| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |
|---|---|---|---|---|---|---|
| shoulders_upperback 446-660 | 188 | (24, 0, 0) | 1.119 / 1.548 | 1.62 | 1.16 / 2.12 | 45 |
| torso_waist 660-960 | 186 | (57, 25, 16) | 1.081 / 1.415 | 1.46 | 0.68 / 1.44 | 99 |
| hips_groin_buttocks 960-1235 | 490 | (131, 72, 54) | 1.369 / 1.541 | 2.13 | 1.04 / 1.18 | 98 |
| thighs 1235-1580 | 192 | (32, 11, 9) | 1.439 / 1.594 | 1.83 | 1.28 / 2.12 | 49 |
| knees 1580-1800 | 306 | (24, 6, 4) | 1.221 / 1.512 | 1.75 | 1.51 / 2.44 | 22 |
| feet 2250-2528 | 105 | (126, 69, 53) | 1.879 / 2.185 | 2.78 | 1.06 / 1.85 | 114 |

Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; core RGB 10th pct; on tan):

- [812, 925, 937, 1166] len 292.8, peak w 1.17, edge 1.251, core (122, 83, 66), pale
- [663, 925, 787, 1165] len 291.4, peak w 1.18, edge 1.321, core (121, 73, 59), pale
- [717, 1276, 742, 1392] len 126.4, peak w 1.29, edge 0.988, core (74, 36, 28), tan
- [706, 1629, 736, 1738] len 121.4, peak w 1.66, edge 0.852, core (31, 3, 0), tan
- [686, 458, 781, 488] len 107.4, peak w 2.16, edge 1.198, core (26, 0, 0), tan
- [819, 458, 914, 488] len 107.4, peak w 2.16, edge 1.198, core (26, 0, 0), tan
- [636, 1633, 652, 1726] len 99.6, peak w 2.6, edge 1.38, core (24, 6, 4), tan
- [878, 2371, 906, 2384] len 67.7, peak w 2.22, edge 2.019, core (122, 68, 53), tan
- [685, 2373, 711, 2382] len 64.4, peak w 1.8, edge 2.075, core (137, 77, 55), tan
- [943, 1650, 953, 1707] len 61.1, peak w 1.65, edge 1.373, core (61, 28, 19), tan

### back clothed

| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |
|---|---|---|---|---|---|---|
| torso_waist 660-960 | 43 | (90, 41, 33) | 0.926 / 1.138 | 1.30 | 0.62 / 0.82 | 75 |
| thighs 1235-1580 | 161 | (20, 11, 14) | 1.287 / 1.481 | 2.67 | 2.59 / 2.74 | 14 |
| knees 1580-1800 | 59 | (66, 30, 22) | 1.115 / 1.492 | 1.41 | 0.56 / 1.24 | 98 |
| feet 2250-2528 | 108 | (134, 70, 51) | 1.295 / 1.542 | 1.64 | 0.52 / 0.75 | 92 |

Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; core RGB 10th pct; on tan):

- [858, 1235, 999, 1246] len 148.9, peak w 2.75, edge 1.352, core (20, 11, 14), tan
- [659, 1235, 796, 1246] len 144.9, peak w 2.74, edge 1.377, core (20, 11, 14), tan
- [648, 1651, 661, 1713] len 67.4, peak w 1.45, edge 0.988, core (66, 30, 22), tan
- [669, 2248, 672, 2306] len 60.1, peak w 0.67, edge 0.963, core (121, 64, 46), tan
- [702, 2252, 706, 2306] len 56.1, peak w 0.55, edge 1.174, core (128, 68, 49), tan
- [946, 2261, 950, 2308] len 48.7, peak w 0.67, edge 1.205, core (114, 52, 34), tan
- [929, 1678, 941, 1717] len 44.0, peak w 0.73, edge 0.875, core (114, 54, 34), tan
- [980, 2271, 984, 2309] len 39.7, peak w 1.01, edge 1.729, core (178, 111, 88), tan
- [996, 1638, 1000, 1673] len 36.7, peak w 0.88, edge 1.543, core (184, 117, 93), tan
- [1066, 837, 1085, 864] len 34.9, peak w 0.82, edge 0.932, core (90, 40, 33), tan

### back bare

| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |
|---|---|---|---|---|---|---|
| shoulders_upperback 446-660 | 78 | (50, 17, 6) | 1.552 / 1.661 | 2.27 | 1.87 / 2.44 | 33 |
| torso_waist 660-960 | 43 | (90, 41, 33) | 0.926 / 1.138 | 1.30 | 0.62 / 0.82 | 75 |
| hips_groin_buttocks 960-1235 | 247 | (20, 11, 14) | 1.115 / 1.487 | 1.89 | 1.54 / 2.36 | 27 |
| thighs 1235-1580 | 186 | (20, 11, 14) | 1.174 / 1.478 | 2.65 | 2.50 / 2.74 | 14 |
| knees 1580-1800 | 59 | (66, 30, 22) | 1.115 / 1.492 | 1.41 | 0.56 / 1.24 | 98 |
| feet 2250-2528 | 150 | (20, 11, 14) | 1.249 / 1.542 | 1.73 | 0.59 / 2.22 | 85 |

Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; core RGB 10th pct; on tan):

- [826, 1016, 834, 1204] len 194.2, peak w 2.37, edge 1.429, core (40, 19, 16), pale
- [857, 1233, 999, 1246] len 150.7, peak w 2.75, edge 1.352, core (20, 11, 14), tan
- [659, 1234, 799, 1246] len 148.3, peak w 2.74, edge 1.377, core (20, 11, 14), tan
- [648, 1651, 661, 1713] len 67.4, peak w 1.45, edge 0.988, core (66, 30, 22), tan
- [669, 2248, 672, 2306] len 60.1, peak w 0.71, edge 0.963, core (121, 64, 46), tan
- [646, 559, 667, 608] len 57.7, peak w 2.54, edge 1.652, core (49, 16, 4), pale
- [702, 2252, 706, 2306] len 56.1, peak w 0.55, edge 1.18, core (128, 68, 49), tan
- [1017, 559, 1038, 604] len 54.1, peak w 2.21, edge 1.166, core (56, 24, 10), pale
- [1186, 1145, 1213, 1185] len 51.2, peak w 0.58, edge 0.915, core (125, 59, 40), tan
- [946, 2261, 950, 2308] len 48.7, peak w 0.67, edge 1.205, core (114, 52, 34), tan

### herleft clothed

| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |
|---|---|---|---|---|---|---|
| shoulders_upperback 446-660 | 32 | (48, 14, 9) | 1.496 / 1.591 | 1.79 | 1.36 / 1.73 | 46 |
| torso_waist 660-960 | 99 | (10, 0, 0) | 1.470 / 1.630 | 1.71 | 0.68 / 3.21 | 94 |
| hips_groin_buttocks 960-1235 | 84 | (20, 11, 14) | 1.429 / 1.576 | 1.87 | 1.18 / 2.95 | 56 |
| thighs 1235-1580 | 31 | (20, 11, 14) | 1.574 / 1.671 | 3.21 | 2.99 / 3.51 | 14 |
| feet 2250-2528 | 66 | (64, 17, 6) | 0.928 / 1.091 | 1.23 | 0.77 / 1.08 | 64 |

Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; core RGB 10th pct; on tan):

- [704, 902, 723, 1034] len 139.9, peak w 1.2, edge 1.411, core (89, 43, 30), tan
- [684, 638, 757, 646] len 78.0, peak w 1.73, edge 1.496, core (48, 14, 9), tan
- [850, 684, 863, 749] len 70.8, peak w 3.46, edge 1.609, core (7, 0, 0), tan
- [903, 2268, 916, 2297] len 34.4, peak w 0.88, edge 0.897, core (89, 36, 19), tan
- [925, 785, 929, 817] len 33.7, peak w 0.76, edge 1.033, core (128, 69, 49), tan
- [698, 2343, 724, 2358] len 32.2, peak w 0.98, edge 0.942, core (88, 32, 18), tan
- [711, 2349, 735, 2363] len 30.4, peak w 0.88, edge 0.874, core (106, 45, 27), tan
- [900, 1289, 918, 1297] len 27.1, peak w 3.46, edge 1.574, core (20, 11, 14), tan
- [730, 2356, 749, 2366] len 23.1, peak w 1.07, edge 0.865, core (63, 16, 3), tan
- [835, 1216, 842, 1235] len 21.9, peak w 3.23, edge 1.447, core (20, 11, 14), tan

### herleft bare

| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |
|---|---|---|---|---|---|---|
| shoulders_upperback 446-660 | 88 | (48, 14, 9) | 1.550 / 1.717 | 2.24 | 1.35 / 2.02 | 70 |
| torso_waist 660-960 | 100 | (10, 0, 0) | 1.470 / 1.634 | 1.72 | 0.67 / 3.21 | 93 |
| hips_groin_buttocks 960-1235 | 236 | (19, 10, 8) | 1.406 / 1.570 | 2.00 | 1.37 / 3.12 | 51 |
| thighs 1235-1580 | 26 | (10, 3, 2) | 1.573 / 1.683 | 3.35 | 3.19 / 3.65 | 14 |
| feet 2250-2528 | 69 | (66, 20, 8) | 0.928 / 1.073 | 1.25 | 0.81 / 1.08 | 65 |

Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; core RGB 10th pct; on tan):

- [835, 1027, 866, 1214] len 200.7, peak w 3.82, edge 1.388, core (12, 0, 0), tan
- [704, 902, 723, 1058] len 164.7, peak w 1.27, edge 1.385, core (89, 43, 30), tan
- [696, 1060, 708, 1165] len 110.4, peak w 2.29, edge 1.356, core (24, 10, 8), pale
- [684, 631, 767, 646] len 91.3, peak w 1.68, edge 1.529, core (48, 14, 9), tan
- [847, 679, 863, 749] len 76.6, peak w 3.45, edge 1.609, core (8, 0, 0), tan
- [822, 473, 849, 499] len 39.5, peak w 1.99, edge 1.366, core (68, 40, 32), pale
- [822, 533, 834, 564] len 37.6, peak w 2.71, edge 1.624, core (48, 8, 1), pale
- [903, 2268, 916, 2297] len 34.4, peak w 0.88, edge 0.897, core (89, 36, 19), tan
- [925, 785, 929, 817] len 33.7, peak w 0.75, edge 1.033, core (128, 69, 49), tan
- [698, 2343, 724, 2358] len 32.2, peak w 0.98, edge 0.948, core (89, 33, 19), tan

### herright clothed

| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |
|---|---|---|---|---|---|---|
| shoulders_upperback 446-660 | 33 | (48, 14, 9) | 1.510 / 1.589 | 1.78 | 1.36 / 1.72 | 46 |
| torso_waist 660-960 | 100 | (10, 0, 0) | 1.491 / 1.681 | 1.75 | 0.69 / 3.22 | 92 |
| hips_groin_buttocks 960-1235 | 84 | (20, 11, 14) | 1.426 / 1.574 | 1.88 | 1.18 / 2.96 | 56 |
| thighs 1235-1580 | 33 | (20, 11, 14) | 1.581 / 1.681 | 3.21 | 3.00 / 3.49 | 14 |
| feet 2250-2528 | 64 | (62, 16, 4) | 0.913 / 1.085 | 1.21 | 0.82 / 1.11 | 61 |

Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; core RGB 10th pct; on tan):

- [940, 902, 958, 1034] len 139.5, peak w 1.2, edge 1.405, core (89, 42, 29), tan
- [906, 638, 980, 646] len 79.4, peak w 1.72, edge 1.51, core (48, 14, 9), tan
- [800, 686, 813, 749] len 68.4, peak w 3.42, edge 1.601, core (5, 0, 0), tan
- [747, 2268, 760, 2297] len 34.4, peak w 0.88, edge 0.897, core (89, 36, 19), tan
- [734, 785, 738, 817] len 33.7, peak w 0.72, edge 1.033, core (131, 69, 48), tan
- [939, 2343, 965, 2358] len 32.2, peak w 0.98, edge 0.948, core (88, 31, 17), tan
- [928, 2349, 952, 2364] len 30.2, peak w 0.89, edge 0.89, core (87, 29, 15), tan
- [745, 1289, 763, 1297] len 27.1, peak w 3.53, edge 1.581, core (20, 11, 14), tan
- [914, 2356, 933, 2366] len 23.1, peak w 1.11, edge 0.869, core (62, 15, 3), tan

### herright bare

| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |
|---|---|---|---|---|---|---|
| shoulders_upperback 446-660 | 90 | (48, 14, 9) | 1.561 / 1.723 | 2.25 | 1.35 / 2.08 | 71 |
| torso_waist 660-960 | 101 | (12, 0, 0) | 1.491 / 1.674 | 1.76 | 0.69 / 3.22 | 92 |
| hips_groin_buttocks 960-1235 | 233 | (19, 10, 8) | 1.405 / 1.572 | 1.99 | 1.37 / 3.16 | 50 |
| thighs 1235-1580 | 39 | (10, 4, 3) | 1.600 / 1.681 | 3.26 | 3.05 / 3.57 | 14 |
| feet 2250-2528 | 70 | (63, 16, 5) | 0.923 / 1.076 | 1.21 | 0.84 / 1.12 | 61 |

Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; core RGB 10th pct; on tan):

- [797, 1027, 827, 1214] len 201.1, peak w 3.83, edge 1.244, core (11, 0, 0), tan
- [940, 902, 958, 1058] len 163.9, peak w 1.29, edge 1.385, core (89, 43, 30), tan
- [954, 1060, 967, 1165] len 111.2, peak w 2.3, edge 1.349, core (24, 10, 8), pale
- [896, 631, 979, 646] len 91.3, peak w 1.69, edge 1.538, core (48, 14, 9), tan
- [800, 679, 815, 749] len 76.2, peak w 3.42, edge 1.601, core (5, 0, 0), tan
- [814, 473, 840, 499] len 38.5, peak w 2.0, edge 1.424, core (68, 40, 32), pale
- [829, 533, 840, 564] len 36.1, peak w 2.69, edge 1.651, core (49, 11, 3), pale
- [747, 2268, 760, 2297] len 34.4, peak w 0.88, edge 0.897, core (89, 36, 19), tan
- [734, 785, 738, 817] len 33.7, peak w 0.72, edge 1.033, core (131, 69, 48), tan
- [939, 2343, 965, 2358] len 32.2, peak w 1.0, edge 0.948, core (89, 32, 18), tan

## Soft form shading, LOCAL (use these for shade items)

Relative to the local lit skin of the same class (tan or pale): local lit luma = 85th percentile of same-class skin in a 121 px window; depth d = 1 - L / L_lit. "drop per luma" = how much each channel falls per unit of luma drop (k_R, k_G, k_B; > 1 means that channel falls faster: a warm, reddish shadow). multiply colour M = 255 * (1 - k * d97): with defline's multiply shade at strength 1.0 it gives v14's deepest form shadow (d97); "typical strength" = median shaded depth / d97 (use about this strength for ordinary soft form shading). transition = 10-90 % width of shading edges (px), a guide for the feather radius (feather ~ transition / 1.7).

| image | class | lit RGB | shaded frac | d median (shaded) | d90 | d97 | drop per luma (R,G,B) | multiply colour M (s=1) | typical strength | transition px |
|---|---|---|---|---|---|---|---|---|---|---|
| front clothed | tan | (233, 166, 141) | 0.48 | 0.070 | 0.177 | 0.245 | (0.78, 1.20, 1.42) | (206, 180, 167) | 0.28 | 14.8 |
| front bare | tan | (233, 166, 141) | 0.48 | 0.075 | 0.194 | 0.271 | (0.79, 1.20, 1.39) | (201, 172, 159) | 0.28 | 14.6 |
| front bare | pale | (236, 196, 166) | 0.52 | 0.076 | 0.107 | 0.130 | (0.83, 1.13, 1.36) | (227, 218, 210) | 0.59 | 18.7 |
| back clothed | tan | (193, 129, 105) | 0.19 | 0.057 | 0.053 | 0.271 | (0.76, 1.19, 1.38) | (203, 173, 160) | 0.21 | 35.8 |
| back bare | tan | (207, 140, 116) | 0.21 | 0.066 | 0.072 | 0.279 | (0.75, 1.19, 1.37) | (201, 171, 158) | 0.24 | 35.5 |
| back bare | pale | (234, 192, 165) | 0.81 | 0.105 | 0.149 | 0.170 | (0.47, 0.78, 0.97) | (235, 221, 213) | 0.62 | 25.9 |
| herleft clothed | tan | (229, 160, 136) | 0.42 | 0.060 | 0.130 | 0.258 | (0.78, 1.18, 1.42) | (203, 178, 162) | 0.23 | 17.6 |
| herleft bare | tan | (228, 160, 135) | 0.41 | 0.059 | 0.118 | 0.257 | (0.78, 1.17, 1.41) | (204, 178, 162) | 0.23 | 16.8 |
| herleft bare | pale | (248, 210, 180) | 0.40 | 0.064 | 0.139 | 0.189 | (0.86, 1.14, 1.35) | (214, 200, 190) | 0.34 | 11.6 |
| herright clothed | tan | (228, 160, 136) | 0.42 | 0.060 | 0.127 | 0.258 | (0.78, 1.18, 1.42) | (204, 177, 162) | 0.23 | 17.4 |
| herright bare | tan | (228, 160, 135) | 0.41 | 0.060 | 0.118 | 0.258 | (0.78, 1.18, 1.41) | (204, 178, 162) | 0.23 | 16.6 |
| herright bare | pale | (248, 210, 180) | 0.41 | 0.070 | 0.154 | 0.189 | (0.85, 1.12, 1.33) | (214, 201, 191) | 0.37 | 11.5 |

## Soft form shading, GLOBAL percentiles (context)

Per skin class, line-free skin (eroded 3 px, lines cleared 2 px, protect masks out). lit = mean RGB at the 80-90th luma percentile, mid = 25-35th, core = 3-8th. ratio = shade / lit per channel = the multiply factor. strength = 1 - luma ratio. "M at s=1" = multiply colour that gives the core shadow at strength 1. "M50" = multiply colour scaled so strength 1.0 darkens luma by 50 % (apply with strength = wanted luma drop / 0.5). transition = typical 10-90 % width of shading edges (px).

| image | class | lit RGB | mid ratio (strength) | core ratio (strength) | M at s=1 | M50 | transition px | highlight p99 |
|---|---|---|---|---|---|---|---|---|
| front clothed | tan | (228, 162, 138) | (0.90, 0.83, 0.80) (0.15) | (0.80, 0.68, 0.62) (0.28) | (205, 174, 157) | (165, 109, 79) | 14.8 | (248, 179, 150) |
| front clothed | pale | (242, 202, 170) | (0.92, 0.89, 0.87) (0.10) | (0.86, 0.81, 0.77) (0.18) | (219, 205, 197) | (154, 117, 95) | 7.2 | (245, 207, 175) |
| front bare | tan | (228, 162, 137) | (0.89, 0.82, 0.79) (0.15) | (0.80, 0.68, 0.62) (0.28) | (204, 173, 159) | (164, 108, 83) | 14.6 | (248, 179, 150) |
| front bare | pale | (240, 200, 170) | (0.93, 0.90, 0.88) (0.09) | (0.87, 0.82, 0.79) (0.16) | (221, 210, 202) | (152, 119, 93) | 18.7 | (246, 207, 177) |
| back clothed | tan | (226, 162, 137) | (0.79, 0.69, 0.64) (0.28) | (0.77, 0.66, 0.61) (0.30) | (196, 169, 156) | (158, 112, 90) | 35.8 | (233, 170, 146) |
| back clothed | pale | (246, 209, 182) | (0.92, 0.86, 0.83) (0.12) | (0.88, 0.80, 0.76) (0.17) | (224, 205, 195) | (166, 112, 83) | 10.3 | (246, 209, 182) |
| back bare | tan | (226, 162, 137) | (0.79, 0.69, 0.64) (0.28) | (0.77, 0.66, 0.61) (0.30) | (196, 169, 156) | (158, 112, 90) | 35.5 | (232, 170, 146) |
| back bare | pale | (246, 209, 182) | (0.97, 0.96, 0.95) (0.04) | (0.89, 0.82, 0.78) (0.16) | (226, 209, 199) | (167, 112, 83) | 25.9 | (246, 209, 182) |
| herleft clothed | tan | (225, 158, 132) | (0.98, 0.95, 0.95) (0.04) | (0.81, 0.71, 0.66) (0.25) | (208, 182, 167) | (161, 111, 81) | 17.6 | (240, 174, 148) |
| herleft clothed | pale | (243, 206, 176) | (0.98, 0.94, 0.95) (0.04) | (0.89, 0.79, 0.76) (0.18) | (227, 201, 194) | (177, 105, 85) | 11.4 | (255, 226, 194) |
| herleft bare | tan | (225, 158, 132) | (0.98, 0.96, 0.95) (0.04) | (0.81, 0.72, 0.66) (0.25) | (208, 183, 168) | (161, 111, 81) | 16.8 | (240, 174, 148) |
| herleft bare | pale | (244, 207, 177) | (0.97, 0.95, 0.95) (0.04) | (0.86, 0.80, 0.76) (0.18) | (219, 205, 195) | (155, 117, 88) | 11.6 | (255, 219, 189) |
| herright clothed | tan | (225, 158, 132) | (0.97, 0.95, 0.94) (0.04) | (0.81, 0.72, 0.66) (0.25) | (208, 182, 167) | (161, 111, 81) | 17.4 | (240, 174, 148) |
| herright clothed | pale | (243, 206, 176) | (0.98, 0.94, 0.95) (0.04) | (0.89, 0.79, 0.76) (0.18) | (227, 200, 193) | (178, 104, 84) | 11.0 | (255, 226, 194) |
| herright bare | tan | (225, 158, 132) | (0.98, 0.96, 0.95) (0.04) | (0.81, 0.72, 0.66) (0.25) | (208, 183, 168) | (161, 111, 81) | 16.6 | (240, 174, 148) |
| herright bare | pale | (244, 207, 177) | (0.97, 0.95, 0.95) (0.04) | (0.86, 0.80, 0.76) (0.18) | (219, 205, 194) | (155, 117, 88) | 11.5 | (255, 219, 189) |

Per band (bare images), core ratio and strength:

| image | class | band | lit RGB | core ratio | strength core | mid strength | transition |
|---|---|---|---|---|---|---|---|
| front | tan | shoulders_upperback | (231, 163, 139) | (0.82, 0.72, 0.67) | 0.24 | 0.04 | 10.2 |
| front | tan | torso_waist | (230, 162, 138) | (0.85, 0.75, 0.70) | 0.22 | 0.03 | 11.9 |
| front | tan | hips_groin_buttocks | (227, 161, 137) | (0.77, 0.66, 0.61) | 0.30 | 0.23 | 12.9 |
| front | tan | thighs | (227, 162, 138) | (0.81, 0.69, 0.62) | 0.27 | 0.08 | 15.3 |
| front | tan | knees | (226, 158, 134) | (0.79, 0.65, 0.58) | 0.30 | 0.26 | 16.7 |
| front | tan | lower_legs | (226, 160, 136) | (0.81, 0.69, 0.63) | 0.27 | 0.24 | 18.8 |
| front | tan | feet | (227, 161, 136) | (0.94, 0.91, 0.89) | 0.08 | 0.01 | 22.8 |
| front | pale | shoulders_upperback | (242, 203, 174) | (0.96, 0.93, 0.91) | 0.06 | 0.02 | 24.1 |
| front | pale | hips_groin_buttocks | (235, 194, 163) | (0.88, 0.84, 0.82) | 0.15 | 0.09 | 18.9 |
| front | pale | feet | (240, 202, 171) | (0.94, 0.81, 0.80) | 0.15 | 0.01 | 3.9 |
| back | tan | shoulders_upperback | (226, 167, 141) | (0.81, 0.67, 0.63) | 0.28 | 0.06 | 19.6 |
| back | tan | torso_waist | (228, 163, 138) | (0.77, 0.66, 0.60) | 0.31 | 0.22 | 15.8 |
| back | tan | hips_groin_buttocks | (227, 163, 138) | (0.76, 0.66, 0.61) | 0.31 | 0.27 | 27.1 |
| back | tan | thighs | (226, 162, 137) | (0.77, 0.66, 0.61) | 0.30 | 0.28 | 39.6 |
| back | tan | knees | (226, 162, 138) | (0.77, 0.66, 0.60) | 0.31 | 0.28 | 35.4 |
| back | tan | lower_legs | (226, 161, 136) | (0.78, 0.67, 0.61) | 0.30 | 0.28 | 58.3 |
| back | tan | feet | (225, 159, 136) | (0.78, 0.68, 0.62) | 0.29 | 0.27 | 25.4 |
| back | pale | shoulders_upperback | (244, 206, 183) | (0.90, 0.83, 0.78) | 0.15 | 0.01 | 26.6 |
| back | pale | torso_waist | (246, 209, 182) | (0.94, 0.90, 0.88) | 0.09 | 0.00 | 7.5 |
| back | pale | hips_groin_buttocks | (246, 209, 182) | (0.88, 0.81, 0.77) | 0.17 | 0.06 | 27.1 |
| herleft | tan | shoulders_upperback | (234, 166, 140) | (0.83, 0.72, 0.67) | 0.24 | 0.05 | 8.2 |
| herleft | tan | torso_waist | (225, 158, 133) | (0.81, 0.70, 0.64) | 0.26 | 0.06 | 14.3 |
| herleft | tan | hips_groin_buttocks | (226, 158, 133) | (0.83, 0.74, 0.68) | 0.23 | 0.03 | 19.3 |
| herleft | tan | thighs | (225, 156, 130) | (0.83, 0.73, 0.68) | 0.23 | 0.05 | 20.3 |
| herleft | tan | knees | (225, 157, 132) | (0.84, 0.74, 0.68) | 0.23 | 0.03 | 20.2 |
| herleft | tan | lower_legs | (226, 157, 132) | (0.86, 0.80, 0.76) | 0.18 | 0.03 | 16.1 |
| herleft | tan | feet | (226, 158, 134) | (0.79, 0.71, 0.66) | 0.26 | 0.04 | 16.4 |
| herleft | pale | shoulders_upperback | (245, 209, 179) | (0.85, 0.80, 0.76) | 0.19 | 0.04 | 12.1 |
| herleft | pale | hips_groin_buttocks | (243, 205, 176) | (0.86, 0.81, 0.77) | 0.18 | 0.06 | 13.0 |
| herleft | pale | feet | (241, 204, 174) | (0.89, 0.83, 0.80) | 0.15 | 0.12 | 5.0 |
| herright | tan | shoulders_upperback | (233, 165, 139) | (0.83, 0.73, 0.68) | 0.24 | 0.05 | 8.4 |
| herright | tan | torso_waist | (225, 158, 133) | (0.81, 0.70, 0.64) | 0.26 | 0.06 | 14.3 |
| herright | tan | hips_groin_buttocks | (226, 158, 133) | (0.83, 0.74, 0.68) | 0.23 | 0.03 | 19.2 |
| herright | tan | thighs | (225, 156, 130) | (0.83, 0.73, 0.68) | 0.23 | 0.05 | 20.3 |
| herright | tan | knees | (225, 157, 132) | (0.85, 0.75, 0.69) | 0.22 | 0.04 | 16.5 |
| herright | tan | lower_legs | (226, 157, 132) | (0.86, 0.80, 0.76) | 0.18 | 0.03 | 16.1 |
| herright | tan | feet | (226, 158, 134) | (0.79, 0.71, 0.66) | 0.26 | 0.04 | 16.4 |
| herright | pale | shoulders_upperback | (245, 209, 179) | (0.85, 0.80, 0.76) | 0.19 | 0.04 | 12.1 |
| herright | pale | hips_groin_buttocks | (243, 206, 176) | (0.86, 0.81, 0.76) | 0.18 | 0.06 | 12.6 |
| herright | pale | feet | (241, 204, 174) | (0.89, 0.83, 0.80) | 0.15 | 0.12 | 5.0 |

## Outline (context, not an interior line)

| image | outline core RGB | outline width at luma<110 median / p90 |
|---|---|---|
| front clothed | (19, 12, 14) | 6.0 / 22.36 |
| front bare | (14, 11, 11) | 5.66 / 6.0 |
| back clothed | (42, 18, 26) | 10.0 / 36.06 |
| back bare | (20, 11, 14) | 4.47 / 6.0 |
| herleft clothed | (30, 14, 17) | 6.0 / 21.63 |
| herleft bare | (20, 11, 14) | 5.66 / 6.32 |
| herright clothed | (31, 14, 17) | 6.0 / 21.54 |
| herright bare | (20, 11, 14) | 5.66 / 6.0 |

