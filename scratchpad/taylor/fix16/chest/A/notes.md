# Artist A - fix16 front chest (warp + redraw)

Goal: the front breasts match the side views in size and proportion.
Clothed and bare. Everything outside the chest mask is pixel-identical to v14.
cb07da2d was never opened. No image model was used (Venice is for artist C only).
Only fix16/chest/A/ was written. fix14, fix15, fix16/front and kyoko-agent/taylor were only read.

## Outputs

- `bare_v16chest.png`, `clothed_v16chest.png` (1696 x 2528).
- `mask.png` = changed pixels, clothed or bare. `mask_bare.png`, `mask_clothed.png` = each one alone.
- `compare_bare_3x.png`, `compare_clothed_3x.png`: v14 | A, box x 620-980, y 490-690, 3x nearest.
- `levels_front_side.png`: v14 front | A front | her-left side (chest transform), bare and clothed, level lines.
- `qgate_bare.json`, `qgate_clothed.json`: the gate. Both PASS.
- `crossview.md`: measured levels vs the side views.
- `work/levels.json`: raw measurements. `work/geom14.json`: measured v14 curves.

## Reproduce

Python 3.13, numpy 2.5.3, scipy 1.18.1, opencv 5.1.0, Pillow 12.3.0, scikit-image 0.26.0.
No random numbers. A rebuild gives byte-identical PNGs (checked with md5).

    cd taylor/fix16/chest/A
    python3 measure14.py        # v14 hem edges, strip, tan line, lateral and bottom ink -> work/geom14.json
    python3 geomA.py            # prints the new geometry (buildA imports it)
    python3 buildA.py           # writes the two images and the masks
    python3 ../tools/qgate_chest.py bare_v16chest.png --json qgate_bare.json
    python3 ../tools/qgate_chest.py clothed_v16chest.png --json qgate_clothed.json
    python3 levelsA.py          # levels, agreement and keep checks -> work/levels.json
    python3 sheetsA.py          # compares and the level sheet

Helpers: `sbs.py` (quick side-by-side) and `tilediag.py` (lists the worst b1 tiles).

## What buildA.py does

Geometry (geomA.py, left breast; the right is the mirror about x 800):
- Hem top edge: v14 lateral of x 676. The target (minus 1 px, which converts the measure step's convention) medial of x 724. A C1 cubic Hermite joins them. A soft extra V of 2.5 px at the centre.
- Hem bottom = new top + v14 band thickness. Tan line = new bottom + v14 strip width (9 rows).
- Fold ink: kept v14 line above y 626. A new path below it, built as a cubic spline through fixed points. It is lowest at y 651.3 near x 720 and ends at (779.7, 621.8). Width 3.0-3.45 px at the lower pole, tapering to 0.1 px.

Bare:
1. Remove v14's old fold ink below y 626 (geometry mask, Telea inpaint, radius 5).
2. Warp the pale skin vertically. The dome top moves up 10 px (soft top 545 -> 535). The lower part stretches down to the new tan line. Low-pass is resampled bilinear, and v14 grain is kept nearest-neighbour, so nothing blurs.
3. Form shadow S: distance to the contour times a terminator depth that varies around the mound (angle about the mound centre 720,593). No shadow on the lateral rim. A thin reflected light above the ink. It multiplies pale and tan alike.
4. Tan area: v14 palette (#E9A28B lit, #C47A5F core) plus v14 abdomen grain.
5. Cast shadow under the fold: a flat cel band 8-10.5 px (#BA7256 on tan, #CFA080 on pale), crisp edge.
6. Ink: 4x supersampled polygon, box downsample, then a 0.30 px anti-alias. #120B09.
7. Mirror the left half to the right, changed pixels only.
8. Areola discs + 2 px are copied back from v14 exactly, feathered to 5 px.

Clothed:
1. Where the hem moves down, the hem band (shirt rim, red band, ink, top of strip) is shifted per column with a Lanczos-3 resample and an anti-ringing clamp. Where it does not move, the band is untouched.
2. The shirt rows the band leaves are filled with the local clean-shirt median plus v14 shirt grain. Logo rows (y <= 587) are never sampled in x 836-922.
3. The strip and everything below the hem = the bare result, so clothed and bare agree on skin.
   In the lateral columns the clothed keeps v14 within 2.5-5.5 px of the mask edge (torso contour anti-aliasing).

## Gate (tools/qgate_chest.py)

| check | bare | clothed |
|---|---|---|
| a1 edge width median | 1.475 (ref 1.516) | 1.490 (ref 1.395, limit 1.545) |
| a2 edge width p75 | 1.593 (ref 1.601) | 1.596 (ref 1.580) |
| a3 ink level | 12.9 | 13.0 |
| b1 Laplacian, matched tiles | 1.048 (36 tiles) | 0.976 (70 tiles) |
| c saturation | -0.06 % | -0.52 % |
| d outside mask | 0 | 0 |
| e seams | 0 / 0 | 0 / 0 |

## Keep checks

- Above y 505 (head, neck, hair): 0 px changed.
- Logo box 845-913 x 540-587: 0 px changed.
- Areola discs: 0 px changed. Nipples stay at (709,579) and (891,579). No K5 piercings, no shirt bumps.
- No freckle-like dots added (dot count in the mask: v14 16, A 5).

## Decisions

- Hem centre V is 2.5 px deeper than the target's dip. v14 and the OG page have a V. Flat looked stiff.
- The valley shadow on the shirt between the breasts was tried and turned off (VALLEY strength 0). It read as a grey bump.
- The lateral line above y 626 is v14's. It already matches the side (x 656.6 at y 593, target 654).
- The shading parameters run on the angle around the mound centre, not on path length. Editing the path no longer moves the shading.
- The clothed strip uses the bare pale (#E8C2A5, spec #E8C3A8). This keeps clothed and bare equal.

## Open items

- G1-C torso compression (notch to navel 362 vs 405 px) is not fixed here.
- v15 G7 moves the logo up later. Not done here.
- v15 tapers the pale strip to 4 px between x 770 and 830. The strip here keeps 9 rows.
- K5 (piercings, shirt bumps) is left for v15.
- The medial ink end is (779.7, 621.8). The target is about (782, 616): 2.3 px short and 5.8 px low.
  An earlier build (older join and shading set-up) ended at (782.4, 616.2) and passed the gate (b1 0.965).
  Moving the end is a small edit to the last points of `_new_pts` in geomA.py. Re-run the gate after.
- The side's tan line is at 634 (front px); the front follows the 9-row strip rule at 627-628.
- 40 skin pixels next to the torso contour still differ between clothed and bare by more than 20 (v14 had 1,967).
