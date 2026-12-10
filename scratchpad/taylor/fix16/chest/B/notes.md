# fix16 chest - artist B notes

Front view only, clothed and bare. Method: a side-derived 3D proxy.
The head, neck, hair and face are not touched.
Every pixel outside measure/allowed_mask.png is identical to v14 (qgate d = 0).
No nipple piercings and no shirt bumps (DECISIONS K5). No freckles on the chest.
No AI image model was used.

## Outputs (this folder)

- bare_v16chest.png and clothed_v16chest.png are 1696x2528 RGB.
- mask.png shows the changed pixels (union 36327; bare 33372; clothed 15841).
- compare_clothed_3x.png and compare_bare_3x.png show v14 | new for the box x 620-980, y 495-690.
- levels_clothed.png and levels_bare.png are the aligned level sheets: front v14 | front new | side.
  The side is shifted down 5 rows (chest transform).
- qgate_bare.json and qgate_clothed.json are from tools/qgate_chest.py. Both exit 0.
- crossview.txt and crossview.json hold my measured levels against the side and the target.
- tools/ holds the scripts. work/ holds the proxy, debug images and the trial renders t1-t12.

## Steps to reproduce

Run from this folder (fix16/chest/B). Tested with Python 3.13.18, numpy 2.5.3, scipy 1.18.1 and Pillow 12.3.0.

    python tools/proxy.py          # work/proxy.npz, work/proxy_meta.json, work/proxy_*.png
    python tools/paint.py          # bare_v16chest.png, clothed_v16chest.png, mask.png, work/paint_info.json
    python ../tools/qgate_chest.py bare_v16chest.png --json qgate_bare.json
    python ../tools/qgate_chest.py clothed_v16chest.png --json qgate_clothed.json
    python tools/cmp3x.py ../../../fix14/front/clothed_v14.png clothed_v16chest.png compare_clothed_3x.png 620 495 980 690 3
    python tools/cmp3x.py ../../../fix14/front/bare_v14.png bare_v16chest.png compare_bare_3x.png 620 495 980 690 3
    python tools/sheets.py         # levels_clothed.png, levels_bare.png
    python tools/measure_levels.py # crossview.json

The run is deterministic. The two paint.py inputs are proxy.npz and curves.py.
proxy.py reads the curves.py ink path, so run proxy.py again after any change to curves.py.

Read-only inputs:
- fix14/front/{bare,clothed}_v14.png
- fix14/herleft/bare_v14.png (the side profile)
- fix16/chest/measure/{target.json, allowed_mask.png}

## Method

1. Curves (tools/curves.py), left half; the right half is the mirror.
   - Hem: v14 at the side seam (x <= 682). A cubic Hermite from v14's value and slope
     runs to the target apex level at x 712 (604.6 top, 617.6 bottom). Then a convex
     u^2 fall goes to the centre V (613.6/626.6), with a 0.6 px notch.
   - Tan line = hem bottom + strip. The strip eases from v14's width to 9 px by x 712.
     From x 756 a single Hermite takes it to 4 px at x 800 with zero slope.
   - Ink: v14's lateral line is kept above y 588. Its centre is x = 655.64 + 0.107 (y - 580.5)
     and its width is 3.0 px. The new stroke starts on that line at y 583 and blends into
     the target lower contour (measure/target.json) by y 614, then follows the target to
     the medial end (782.5).
2. Proxy (tools/proxy.py), at 4x supersampling over x 600-801, y 490-700.
   - The surface S is the chest wall W plus a bump B. W is an elliptic cylinder (168 x 100
     px) plus the side ribcage line.
   - B is a radial bump from the nipple (709, 579) with height H = 42.3 px, the side's
     projection. The up and down profiles are the side profile, mapped to front rows by
     apex 572 -> 579 and fold 645 -> 651, then fitted with constrained polynomials
     (P(0) = 1, P'(0) = 0).
   - The lateral profile is (1 - t^2)^0.6 (0.55 + 0.45 P_dn). The medial profile is soft.
   - The footprint is ray-cast from the ink path, the target medial outline and a
     superellipse upper arc (n 2.2, top at 579 - 66).
   - Then normals, a Lambert light at 62 degrees elevation, and a cast-shadow march at 78 degrees.
3. Paint (tools/paint.py), one half at a time; the right half runs on the mirrored image.
   - Pale wall: v14 luma is predicted from the proxy wall light (a quadratic fit), plus
     v14's RGB residual, filled with a Laplace solve. This is exact at the edge of the fill.
   - Pale form: the tone change dY comes from the proxy (shadow side, rim |nx|, lower-pole
     gradient, highlight at 46 degrees, cavity, dome lift). It is mapped through v14's own
     pale colour-by-luma ramp.
   - Areola and nipple: carried over from v14 by colour ratio (r <= 12.5), as DECISIONS E.
   - Tan crescent (cel, 4x): mid tan (luma 160) under the tan line. The core (143) is a band
     parallel to the ink, up to 12 px thick under the apex, thinning to 3 px at the ends.
     A deep core (135) sits within 2.5 px of the ink.
   - Cast shadow (136) below the fold: the proxy shadow length x 2.6, capped at 9 px.
   - The pale/tan split is drawn at 4x, so the tan line is anti-aliased everywhere.
   - Ink: an 8x stroke in colour #140B0E. Width = target width x 0.85, capped at 2.9.
     The AA of v14's kept lateral ink is re-mixed with the new skin.
   - Clothed: v14 is kept left of x 678, with a crossfade over x 678-683. The shirt is
     extended down by tiling clean v14 shirt rows. The band is drawn again at 8x: top ink
     1.45 px, bottom ink 2.25 px, red fill from v14's band colours. Below the band the
     pixels are the new bare skin. The logo is not touched (no changed pixel above row 592).
   - Parameters are in work/paint_info.json. Override them with --params file.json, and
     use --tag NAME for trial renders.

## Checks

| check | bare | clothed |
|---|---|---|
| a1 | 1.517 (ref 1.516) | 1.465 (ref 1.395) |
| a2 | 1.631 (ref 1.601) | 1.597 (ref 1.580) |
| a3 | 14.0 (ref 12.9) | 14.1 (ref 16.9) |
| b1 | 1.092 (21 tiles) | 0.98 (68 tiles) |
| c | +0.39 % | -1.95 % |
| d | 0 | 0 |
| e | 2/0 | 1/0 |

- Bare b1 passes on only 21 matched tiles (20 are needed), so its margin is thin.
- Measured levels match the target within 0.3 px for hem, tan line and fold. The nipple is kept.
  The breast top is 537.5 (target 535, tolerance 4).
