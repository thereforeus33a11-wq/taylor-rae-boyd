# fix16/defs/tools - shared definition-line tools (DECISIONS O, O3, O4, P6)

Python 3 with numpy, scipy, Pillow, OpenCV, scikit-image (`pip install scikit-image` if missing).
Every tool prints its full usage with `-h`. Coordinates everywhere: base pixels, x = column, y = row,
pixel centres at integers.

```
T=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor
TOOLS=$T/fix16/defs/tools
```

| file | what it is |
|---|---|
| `STYLE.md`, `style.json` | measured v14 interior-line style and form shading, per view (task 1). `style.json` is read by defline.py (default ink, taper, shade colour) and gate.py (references). |
| `measure_style.py` | re-measures STYLE.md / style.json from the 8 v14 bases (+ `style_check/<view>_<kind>_points.png`: measured line points, green = valid). |
| `deflib.py` | shared code: masks, line cross-section measurement, curve/width/coverage rendering, compositing. |
| `masks.py` | skin / body / tan masks and protect masks -> `masks/` (already generated for all 8 bases). |
| `defline.py` | stroke and shade renderer (task 2). |
| `trace_ref.py` | register an earlier version to v14 and extract candidate strokes (task 3). |
| `gate.py` | quality gate (task 4). |
| `apply_layer.py` | composite a finished layer onto another (merged) base, optional re-clip to its skin mask. |
| `selftest.py` | end-to-end test on a copy of front bare_v14 (task 5); outputs in `selftest/`. |

## Protect masks (never paint inside)

- Head and neck: front = `$T/fix16/front/measure/allowed_mask.png` (the face job's area); back = rows y < 446;
  her-left / her-right = rows y < 473 (the hair is also excluded by the skin mask).
- Front chest (clothed and bare): `$T/fix16/chest/mask_v16chest.png` when it exists, else the box measured here:
  **x 625-975, y 505-657 inclusive** (`FRONT_CHEST_BOX = (625, 505, 976, 658)` end-exclusive in deflib.py):
  bust mound top y~520, lowest underbust-fold ink y = 645 (+12 = 657), breast side contours x~637 / ~962.
  The ribcage line under the bust starts below y 658.
- defline.py and gate.py add these automatically (from the view in the file name, or `--view`); add more with
  `--protect MASK.png` (repeatable). Ready-made files: `masks/<view>_<kind>_protect_{head_neck,chest,all}.png`.
- Skin masks: `masks/<view>_<kind>_skin.png` (skin only, interior lines and freckles included; outline, rim band,
  hair, clothes, background and the knee band-aid excluded), `_body.png` (skin + outline/rim next to it),
  `_tan.png`, and `_overlay.png` for a visual check. defline recomputes them from whatever base it is given.

## Workflow for a view artist

1. Guides from an earlier version (optional, e.g. v12 bare back onto v14 bare back):
   ```
   python3 $TOOLS/trace_ref.py --ref $T/../drive_pkg/upload/02/v12/bare_back_bare.png \
       --base $T/fix14/back/bare_v14.png --out $T/fix16/defs/back/guides/v12back \
       --auto --flow --region 520,560,1150,1500 --thr 14 --shade-thr 0.08
   ```
   - `--auto` (bbox similarity + ECC affine on the silhouettes; `--fit-region x0,y0,x1,y1` to fit only where the
     pose matches, e.g. the torso of the A-pose v12 front), `--flow` (smooth dense correction), and/or
     `--landmarks LM.json` (`[{"ref":[x,y],"base":[x,y]}, ...]`, thin-plate spline `--warp tps` or `--warp piecewise`).
   - Check `..._align.png` (green v14 outline, magenta warped old outline, white = coincide) and `..._overlay.png`
     (old lines magenta, candidates cyan with item numbers, shade candidates orange with strength).
   - `..._strokes.json` holds the candidates (`"guide": true`). Delete the wrong ones, fix points and widths, set
     colours. They are guides only: the art is rendered by defline.py, never pasted.
2. Write / edit the strokes JSON (format below; example: `selftest/dummy_strokes.json`).
3. Render:
   ```
   python3 $TOOLS/defline.py --base $T/fix14/back/bare_v14.png \
       --strokes $T/fix16/defs/back/back_bare_strokes.json --out $T/fix16/defs/back/out/back_bare_defs
   ```
   writes `_layer.png` (RGBA definition layer), `_ink.png` (line items only), `_shade_mul.png`, `_change.png`,
   `_composite.png`, `_report.json`. Read the per-item warnings (clipped by hair / outline / protect).
4. Gate:
   ```
   python3 $TOOLS/gate.py --base $T/fix14/back/bare_v14.png --prefix $T/fix16/defs/back/out/back_bare_defs
   ```
   prints PASS / FAIL with the numbers, writes `_gate.json` and `_gate_sheet_NN.png` (base | composite, 3x
   nearest neighbour, every changed region). Look at every sheet with the Read tool.
5. Deliver the layer, the strokes JSON (the source of truth), the gate output.

## Strokes JSON

A list of items, or `{"view": "back_bare", "defaults": {...}, "items": [...]}`.

```json
{"view": "front_bare",
 "items": [
  {"type": "line", "name": "thigh_L", "curve": "spline",
   "points": [[640, 1300], [652, 1360], [668, 1420], [690, 1470]],
   "width": [0.15, 1.6, 0.15]},
  {"type": "line", "name": "shin_R", "curve": "bezier",
   "points": [[928, 1880], [938, 1930], [941, 1990], [935, 2050]],
   "width": {"start": 0.2, "peak": 1.6, "end": 0.1, "taper_in": 12, "taper_out": 30}},
  {"type": "line", "name": "crease", "curve": "polyline", "points": [[760, 1100], [778, 1150]],
   "color": [123, 85, 67], "widths": [0.15, 1.2, 1.8, 1.2, 0.15]},
  {"type": "shade", "name": "glute_L", "polygon": [[930, 1300], [990, 1290], [1000, 1420], [945, 1440]],
   "strength": 0.25, "feather": 12},
  {"type": "shade", "name": "spine_soft", "curve": "spline", "points": [[830, 700], [831, 800], [832, 900]],
   "width": 24, "strength": 0.2, "feather": 10}
 ]}
```

- line: `curve` = polyline | spline (Catmull-Rom through the points) | bezier (cubic, P0 C1 C2 P1 C1 C2 P2 ...);
  `width` = number | [start, peak, end] | {start, peak, end, taper_in, taper_out, shape (pow|cos|linear|sqrt),
  power, peak_at} or `widths` = list along the line; `color` (default: the view's measured v14 dark ink);
  `opacity`; `blend` = ink (normal, never lightens a channel) | multiply; `clip` = skin (default) | body | tan |
  pale | none | mask path. Default width: start/end 0.15, peak 2.0, both ends tapered over the view's measured
  taper length (STYLE.md) with a pow 0.65 ease.
- shade: `polygon`, or `points` + `width` (a soft wide stroke); `color` = multiply colour (default: the view's
  measured shade colour, about (204, 178, 162)); `strength` 0..1; `feather` = Gaussian radius px; `clip` = skin
  (default: crosses tan lines continuously, DECISIONS C/H3) | tan | pale | body | none | mask path. Shades fade
  out over `--protect-fade` px (6) before a protect mask.

Rendering: lines are the union of discs of radius w(s)/2 along a 0.05 px dense centreline, sampled at 4x4
sub-pixels with a one-sub-pixel edge ramp and box-averaged (`--ss`, `--filter lanczos` available); polygons are
filled at 4x with 1/16 px precision. The layer is quantised to 8 bits and the composite is
`PIL.Image.alpha_composite(base, layer)`, so compositing the layer reproduces the composite byte for byte and
every pixel outside the change mask is byte-identical to the base.

## Gate checks (gate.py)

A outside-change-mask pixels identical; B protect-mask pixels identical; C alpha_composite(base, layer) ==
composite and no layer alpha in a protect mask; D no pixel lightened by >= 2 luma levels; E no ink on hair,
clothes or background; F1 new-line 10-90 % edge width median <= v14's lines of the same width class + 0.15 px;
F2 p75 <= this image's v14 p75 + 0.15 px; G every ink stroke's colour within dE76 8 of a measured v14 ink (this
view's dark ink or the front crease brown); H >= 10 valid new-line profiles. INFO lines: unmatched edge median,
widths, composite core colour. Why matched: crisp anti-aliased strokes measure 0.86 px at 1 px wide but 1.42 px
at 2 px wide, so a fair comparison is like for like (STYLE.md, Crispness).

## v15 merge (DECISIONS P6)

The definition layer goes on after the outline, face and chest jobs, clipped to the merged image's skin mask.
Preferred: re-render the same strokes JSON on the merged image (vector source, base-independent):
```
python3 $TOOLS/defline.py --base MERGED.png --strokes STROKES.json --out PREFIX_v15
```
Or composite the finished layer: `python3 $TOOLS/apply_layer.py --base MERGED.png --layer PREFIX_layer.png
--out OUT.png --clip-skin --v14 V14.png` (reports layer pixels where the merged base differs from v14).

## Self-test

`python3 $TOOLS/selftest.py` - positive run must PASS; blurred (sigma 0.7), leak-outside-mask, into-head-mask and
red-ink runs must FAIL on F1/F2, A/C, B and G. Zoom sheet: `selftest/zoom4x_new_vs_v14.png`.

## Additions (2026-12-05, fix round 1, back defs job)
Both are additive; items and runs that do not use them behave exactly as before (selftest OK after the change).
- defline.py: a shade item may give `"map": "coverage.png"` instead of a polygon or curve: a grayscale PNG the size
  of the base, 8-bit (0-255) or 16-bit (0-65535) = coverage 0..1, multiplied by `strength` and the clip as usual.
  `feather` defaults to 0 for maps. Used for computed smooth fields (fix16/defs/back/work/gen.py: lower-buttock
  shading and the absorption of v14's left-cheek blob). Re-run the generator on a merged base before re-rendering.
- gate.py check G also accepts extra measured v14 reference inks listed in tools/ink_refs_extra.json, keyed by view
  or view_kind. It now holds the back's family-B secondary-line brown (tan (116,58,40), pale (122,74,58)), measured
  on v14's own Achilles, knee-tendon, elbow and dimple lines. Originals of both files: fix16/defs/back/work/tool_patch/.

## Additions (2026-12-05, fix round 1, herleft defs job)
Additive and opt-in; runs without the new flags behave exactly as before (selftest OK after the change; the gate
output on an unchanged input is identical). Original: fix16/defs/herleft/r1/gate_orig_copy.py.
- gate.py `--g-min-alpha A`: ink alpha threshold for the strokes check G looks at (default 0.5 as before; 0.1 also
  checks faint, low-opacity strokes, which G used to skip).
- gate.py `--core-check` (required check G2, tolerance `--core-tol`, default 0.03): per stroke, the COMPOSITE core
  colour (darkest 25 % of its pixels) against the local skin (ring 3-6 px around it, minus ink, outline and
  rim-coloured pixels): warmth = ratio R - ratio B at darkening gd = 1 - ratio G must be within the tolerance of what
  one of this view's warm v14 interior inks in ink_refs_extra.json gives over the same skin at the same gd. It
  catches near-black ink laid at low opacity, which composites grey instead of v14's warm brown (the herleft round-0
  fold, knee and rib lines fail it; round 1 passes, worst 0.021).
- ink_refs_extra.json: "herleft" = v14 herleft ab/hip-line core (87,41,28) and STYLE.md's ink on pale (93,49,35).
- (herright defs job, fix round 1) tools/ink_refs_extra.json key "herright": v14 herright's own secondary-brown line
  cores, darkest 30 % of valid profiles (herright/r1/v14refs.py): serratus (138,76,52), oblique median (124,71,54),
  elbow (133,70,50), malleolus (97,44,25). Her-left v14 has the same lines mirrored with the same cores (serratus
  (139,77,54), oblique (123,71,54), elbow (129,70,49), malleolus (97,44,25)); her-left's key is that job's to extend.
  Additive only; nothing else in the tools changed.

## Additions (2026-12-05, fix round 2, front defs job)
Additive and opt-in; items without the new keys render byte-identically (front r1 strokes re-rendered identical,
selftest OK after the change). Originals: fix16/defs/front/work/r2/tool_patch/ (defline_orig.py, README_orig.md,
front_clothed_body_orig.png).
- defline.py line items may give `"opacities": [o0, o1, ...]` and/or `"colors": [[r,g,b], ...]`: samples evenly
  spaced along the stroke's arc length (first = first point, last = last point). Each pixel takes the value at its
  nearest centreline point (opacities PCHIP-interpolated and multiplied into the coverage alpha, clipped 0..1;
  colours linearly interpolated). Used for fade-in/out tails and brown-to-dark cross-fades inside one continuous
  stroke (front ab centre line, hip V, cleft tip, outer collarbones). The darken guard still applies per pixel.
- tools/masks/front_clothed_body.png: removed 30 denim-tinted pixels (B > R+5) just below the front waistband
  outline, among them (903,1015), (904,1015), (902,1016), where clothed strokes clipped to it had leaked brown.
