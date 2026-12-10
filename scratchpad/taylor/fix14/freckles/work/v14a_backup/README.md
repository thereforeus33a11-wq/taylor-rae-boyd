# freckles14: one shared freckle tool for Taylor's turnaround

`freckles14.py` draws Taylor's body freckles (spec section 8, v14; DECISIONS.md section B) the same
way in all four views (front, herleft, herright, back), in both the clothed and the bare image. It
uses only numpy, PIL and cv2 and is fully deterministic: the same inputs and seeds give
byte-identical output.

For each view the tool:

1. **Erases** the old v13 body freckles inside the view's erase polygons. The skin shading,
   tan-line steps, ink lines, hair and the face are left alone.
2. **Builds a density field** per area (each buttock, each shoulder/upper back) from a few
   anatomical polygons:
   - dense over the lower/outer buttock curve, which is the clothed crescent;
   - thinning irregularly upward and toward the cleft to 3-8 visible per 50x50 at the top;
   - carrying faintly onto the tan;
   - zero before the gluteal fold.

   The iso-lines are noise-warped, so no density edge runs along a hem, tan line or outline.
3. **Samples one dot field** per area: a clumped point process with loose dots and small clusters,
   touching pairs and gaps, lognormal sizes, and dark, typical and faint tones.
4. **Renders the same field** onto clothed and bare as soft, irregular, supersampled dots multiplied
   into the skin. On tan a dot keeps half its strength. A dot that would touch clothing, an ink line,
   an outline or hair is dropped whole, never clipped. Skin visible in both images gets identical
   pixels, and clothing just hides the rest.
5. **Measures** the result with the 1x detector used to calibrate against the comic, and runs the
   acceptance checks.

Nothing is drawn on the belly, chest, fronts of the arms, forearms, thighs, shins or face. Only the
areas defined in `maps/<view>.json` get dots, and the acceptance check proves that no pixel outside
the erase polygons and supports changed.

## Files

| path | what |
|---|---|
| `freckles14.py` | The library and CLI. |
| `calibration.json`, `calibration.md` | Comic measurements, scales, targets, the dot-size decision, tool parameters and render verification. `freckles14` loads `calibration.json["tool_params"]` at import. |
| `maps/<view>.json` | Area definitions per view: polygons, density parameters, seeds, erase polygons. Written by `make_views.py`. |
| `maps/<view>_<area>.png` / `.npy` | Density maps. The PNG is 16-bit with value = expected dots per 50x50 px x 100; the `.npy` is float32 and is what `--maps` loads. |
| `demo/` | Demos for every view (see below). |
| `make_views.py` | Source of `maps/<view>.json`. Edit it here, then rerun. |
| `make_demos.py` | Rebuilds `demo/` from the fix13 v13 images. |
| `dot_size_check.py` | Dot-size decision sheet: `demo/calibration_dot_size_{1x,3x}.png`. |
| `calibrate.py` | Measures the comic close-ups and writes `work/cal_measure.json`. |
| `write_calibration.py` | Writes `calibration.json` from that file, `CAL`, `ACCEPT` and the demo stats. |
| `work/` | Scratch helpers used while tuning. Not needed to run the tool. |

Seeds are fixed and distinct per area:

| view | buttock her-left | buttock her-right | shoulder her-left | shoulder her-right |
|---|---|---|---|---|
| back | 14101 | 14202 | 14303 | 14404 |
| front | – | – | 14606 | 14505 |
| herleft | 14707 | – | 14808 | – |
| herright | – | 14979 | – | 15010 |

## Calibration targets (full detail in calibration.md)

Measured on the comic (dbcb6747 at 0.621, page p1 at 0.401, 3401617f at 0.63) with the same 1x
detector that checks the renders. Densities are visible dots per 50x50 px.

| quantity | comic | tool (demo) |
|---|---|---|
| clothed crescent, mean / window p90 / window max | 30.9-37.4 / 40-44 / 43-51 | 26.5-33.3 / 34-40 / 35-48 |
| top of buttock (bare) | spec: 3-8 | 5.8-6.5 |
| tan below crescent | 15-25 | carried (127-254 drawn dots on tan per back buttock) |
| shoulders (bare) | spec: light dusting | mean 2.1-6.4, window max 8-22 |
| visible diameter median / p90 / max | 2.26 / 3.0-3.4 / 4-5 | 2.26 / ~3 / 3.6 (stamp max) |
| contrast median, pale | 27-32 | 28-45 (clothed crescent) |
| Clark-Evans R at 1x (detector) | 1.16-1.33 | 1.12-1.32 |
| core colour on pale, dark / median | #B1785D / #CC9579 on #E5AF92 | #AE836D / #CBA088 on #F2CCB4 |
| core colour on tan, median | #C57B60 on #DD8F74 | #C6876F on #DF9D85 |
| face freckles (canon, unchanged) | d 1.1 px, #9E6654 on #D98A74 | untouched |

Tool parameters (`CAL`):
- **Size:** dot size median 2.05 px, lognormal sigma 0.28, range 1.25-3.6 px.
- **Colour:** multipliers dark (0.70, 0.61, 0.555), typical (0.785, 0.72, 0.68) and faint (0.885, 0.85, 0.825); tone mix 24/46/30%; tan strength 0.5.
- **Clumping:** loose share 0.35 (0.80 where dense); clusters of mean 3.2 dots, spread 1.8-4.2 px; minimum separation 0.85 x (r1 + r2).
- **Density:** buttock peak 62 / floor 1.6, shoulder peak 11 / floor 2.6. These are expected dots; the detector sees ~55-65% of them where dense.

## Usage

Run from this directory (or use absolute paths). `FIX13` is
`/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13`.
`OUT` is wherever the v14 images should go.

### Command line, one call per view

```sh
# back: both buttocks (dense lower/outer crescent) + both shoulders / upper back
python3 freckles14.py apply --view back \
  --clothed $FIX13/back/clothed_v13.png --bare $FIX13/back/bare_v13.png \
  --out-clothed $OUT/back/clothed_v14.png --out-bare $OUT/back/bare_v14.png \
  --maps maps --stats $OUT/back/freckles_stats.json --dots $OUT/back/freckles_dots.json

# front: only the two shoulder caps, carrying over the sleeve tan line (face untouched)
python3 freckles14.py apply --view front \
  --clothed $FIX13/front/clothed_v13.png --bare $FIX13/front/bare_v13.png \
  --out-clothed $OUT/front/clothed_v14.png --out-bare $OUT/front/bare_v14.png --maps maps

# herleft profile: her left buttock (seen from the side) + her left shoulder / back of the upper arm
python3 freckles14.py apply --view herleft \
  --clothed $FIX13/herleft/clothed_v13.png --bare $FIX13/herleft/bare_v13.png \
  --out-clothed $OUT/herleft/clothed_v14.png --out-bare $OUT/herleft/bare_v14.png --maps maps

# herright profile: the herleft map mirrored (x -> 1663 - x), own seeds
python3 freckles14.py apply --view herright \
  --clothed $FIX13/herright/clothed_v13.png --bare $FIX13/herright/bare_v13.png \
  --out-clothed $OUT/herright/clothed_v14.png --out-bare $OUT/herright/bare_v14.png --maps maps
```

`apply` prints `acceptance: N checks, K failed` and lists each failure. Its options:
- `--no-erase` when the input has no old body freckles (already erased).
- `--maps maps` loads the saved `.npy` density maps. Without it, the maps are rebuilt from the json; the result is the same.
- `--stats` and `--dots` write the stats and the dot field.

Other commands:

```sh
python3 freckles14.py maps  --view back [--shape H,W] [--out maps]   # rebuild maps/<view>_<area>.png/.npy
python3 freckles14.py stats --view back --dots back_dots.json        # stats of a saved dot field
python3 freckles14.py erase --img in.png --poly '[[x,y],...]' --out clean.png
```

`--view` takes a view name (`maps/<name>.json`) or the path to any view json.

### Python, per view

```python
import sys, os
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles")
import freckles14 as F

for name in ("back", "front", "herleft", "herright"):
    view = F.load_view(name)                                   # maps/<name>.json
    c = F.load_rgb(f"{FIX13}/{name}/clothed_v13.png")
    b = F.load_rgb(f"{FIX13}/{name}/bare_v13.png")
    res = F.apply_view(view, c, b, erase=True, maps_dir=os.path.join(F.HERE, "maps"))
    acc = F.acceptance(view, res, c, b)
    assert all(x["ok"] for x in acc), [x for x in acc if not x["ok"]]
    F.save_rgb(res["clothed"], f"{OUT}/{name}/clothed_v14.png")
    F.save_rgb(res["bare"], f"{OUT}/{name}/bare_v14.png")
    print(name, res["summary"])
```

`apply_view` returns a dict with these keys:
- `clothed`, `bare`: the results;
- `clean_clothed`, `clean_bare`: after the erase, before the dots;
- `dots` (area → N x 9 array), `dens` (area → map), `stats`, `summary`, `masks`;
- `removed_clothed`, `removed_bare`, `alpha_clothed`, `alpha_bare`.

To put the same field on a v14 image that differs from v13 only outside the areas, pass
`dots=res["dots"]` from an earlier run (or `F.dots_from_json` of a saved `--dots` file).

### Lower-level API

| function | does |
|---|---|
| `erase_dots(img, region_mask, protect_mask=None, min_contrast=6, max_d=7, grow=1, seed=0, passes=3)` | Removes small dark dots in the region. The fill is the median background + a harmonic residual + grain. Lines, line ends, tan-line corners and shadow wedges are kept (isolation ring, dotness, island test). Returns `(clean, removed_mask)`. |
| `density_field(shape, region, dense=None, peak, floor, falloff, shape_p, falloff_jitter, warp_px, warp_scale, noise_amp, noise_scale, extent, extent_fade, fold, fold_gap, fold_fade, cleft, cleft_fade, cleft_min, seed, kind)` | Expected dots per 50x50 px. `dense` is a polygon, a polyline with half-widths, or a bool mask. |
| `save_density(d, path.png)` / `load_density(path)` | 16-bit PNG (x100) + `.npy`. |
| `sample_dots(density, seed, ..., size_scale=1.0)` | Clumped point process. Returns an N x 9 array (`DOT_FIELDS`: x, y, d, aspect, angle, tone, hue, lobes, lobe_seed). |
| `dots_to_json(D)` / `dots_from_json(lst)` | Saves and loads a dot field. |
| `render(img, dots, visible_mask, tan, clear_px=None, tan_strength=None, extra_lines=None, ss=8, return_layers=False)` | Draws the dots. Returns `(out, alpha[, kept])`. |
| `apply_pair(clothed, bare, dots, masks=None, ...)` | One dot field onto clothed + bare, identical where skin shows in both. Returns `clothed`, `bare`, `kept_*`, `alpha_*`. |
| `view_masks(clothed, bare, view)` | Visible skin (no lines, hair or clothing) per image + the shared tan map + line masks. |
| `detect_dots(img, mask, min_contrast, max_d)` | The calibration detector. Gives x, y, d (half-max), contrast, core and bg colour. |
| `stats(dots, regions, lines, density, kept=None)` | Count, sizes, tones, NN, Clark-Evans, touching share, 50x50 window density, line hugging ratio, stencil score. |
| `view_stats(view, dots, dens, rendered=...)` | The above per area, plus visible-at-1x numbers measured on the renders. |
| `acceptance(view, res, clothed_in, bare_in)` | Pass/fail list against `ACCEPT`. |
| `erase_view`, `apply_view`, `load_view`, `area_density`, `hair_mask`, `line_mask` | View-level helpers. |

Example with your own polygons:

```python
img_c, img_b = F.load_rgb("clothed.png"), F.load_rgb("bare.png")
H, W = img_b.shape[:2]
support = F.poly_mask((H, W), support_poly)
dens = F.density_field((H, W), support, dense=dense_poly, falloff=46, extent=F.poly_mask((H, W), extent_poly),
                       fold=fold_line, cleft=cleft_line, seed=1, kind="butt")
dots = F.sample_dots(dens, seed=14101)
masks = F.view_masks(img_c, img_b)
out = F.apply_pair(img_c, img_b, dots, masks=masks)
print(F.stats(dots, regions={"support": support}, lines={"hem": hem_line}, density=dens))
```

## Area definitions and adapting the maps when the geometry changes

The maps are tied to the v13 geometry (image pixels of `fix13/<view>/*_v13.png`; front 1696x2528,
the others 1664x2496). Each area in `maps/<view>.json` has these keys.

| key | meaning |
|---|---|
| `kind` | `butt` or `shoulder`. Picks the default peak and floor. |
| `seed` | Fixed seed of the area's noise and dots. |
| `params` | `density_field` parameters: peak, floor, falloff, shape_p, falloff_jitter, warp_px/scale, noise_amp/scale, extent_fade, fold_gap/fade, cleft_fade/min. |
| `support` | Hard polygon: where dots may exist at all. It may reach past the outline; the silhouette (visible-skin mask) cuts the field. It must stop at the cleft, hands, gloves and hair. |
| `extent` | Soft polygon: the field fades out over about `extent_fade` px outside it. |
| `dense` | Polygon of the dense zone. Density falls off with (noise-warped) distance from it. Keep its edge irregular, not parallel to the hem or tan line. |
| `fold` / `cleft` | Polylines. No dots within `fold_gap` of the fold; thinning toward the cleft. |
| `hem`, `tan_line`, `sleeve_line`, `outline` | Polylines used only by the stats (hugging and stencil checks). |
| `crescent`, `upper` | Stat regions: the clothed crescent and the top of the buttock. |
| `exclude`, `sample` (optional) | Polygons cut out of the support; overrides for `sample_dots`. |

View-level keys:
- `erase`: polygons in which the old freckles are removed;
- `erase_protect` and `exclude_visible` (optional): polygons the erase must not touch, and polygons where no dot may show.

When the geometry changes:

1. **Small shifts or rescales.** Transform every point of the view's areas (and `erase`) in
   `make_views.py` (or in a copy of `maps/<view>.json`), e.g. `x' = s*x + dx`. Then run
   `python3 make_views.py && python3 freckles14.py maps --view <view>`. With `--view path/to/new.json`
   and no `--maps`, the maps are built on the fly.
2. **New pose or redrawn parts.** Redraw `support` around the new silhouette and `dense` over the new
   lower/outer curve, keeping its top edge irregular against the hem. Move `fold`, `cleft`, `hem`,
   `tan_line` and the stat regions with the art. Check that `support` excludes hands, gloves and
   hair: the herleft hand edge near the buttock, and the back-view hands if v14 redraws them.
3. **Image size changes.** Set `shape`. Rebuild the maps (`maps --view <v> [--shape H,W]`).
4. **Mirrored views.** herright is built from herleft with `mirror_area` (x → 1663 − x) and its own
   seeds. If the v14 herright is again an exact mirror of herleft, the maps still fit. If not, give it
   its own polygons.
5. Rerun `python3 make_demos.py <view>` (or `apply` with `--stats`). Check the acceptance list and
   look at the 1x and 3x crops. If the crescent or the top is off, tune `peak` (crescent) or `falloff`
   (how far up the field reaches), not the render parameters: those are calibrated. Then rerun
   `write_calibration.py` so `calibration.json` matches.

Do not change seeds just to pass a check unless the area is otherwise right. A seed sweep is fine for
a profile view whose crescent is a narrow strip (herright uses 14979 for that reason).

## Acceptance checks (`freckles14.ACCEPT`, run by `acceptance()` and by `apply`)

Visible numbers come from the 1x detector (`min_contrast 8`, `max_d 6`). They leave out marks that
were there before the render, and are per 50x50 px.

| check | applies to | threshold | demo values |
|---|---|---|---|
| visible_crescent_clothed_mean_per50 | each buttock | 24-45 | 26.5, 33.1, 33.3, 27.5 |
| visible_crescent_clothed_win_max | each buttock | ≤ 60 | 34.5-48.2 |
| visible_upper_bare_mean_per50 (top of buttock) | each buttock | 2-9 (target 3-8) | 6.5, 6.5, 5.8, 5.8 |
| visible_crescent_bare_d_median | each buttock | 1.8-2.8 px | 2.26 |
| visible_crescent_bare_contrast_median | each buttock | 18-50 | 29-45 |
| touching_share_crescent (dot list) | each buttock | 0.08-0.50 | 0.30-0.42 |
| drawn_bare_on_tan (field carries onto the tan) | each buttock | ≥ 5 | 58-254 |
| clark_evans_support (dot list, if ≥ 40 dots in the support) | every area | 0.6-1.2 (clumped to random, never even) | 0.74-0.90* |
| hugging_ratio_drawn: hem / tan_line / outline / sleeve_line | every area, if ≥ 5 dots within 6 px | ≤ 1.8 (row along a line ≈ 2+) | 0.55-1.52 |
| stencil_field: hem / tan_line / sleeve_line | every area | ≤ 0.85 (1 = iso-lines parallel to the line) | 0.49-0.82 |
| dots_within_3px_of_fold | buttocks with a fold | 0 | 0 |
| visible_bare_mean_per50 | each shoulder | ≤ 12 | 2.1-6.4 |
| visible_bare_win_max | each shoulder | ≤ 25 | 8.3-21.7 |
| drawn_bare | each shoulder | ≥ 6 | 14-56 |
| drawn_bare_on_tan (crosses the sleeve tan line) | each shoulder | ≥ 1 | 1-19 |
| changed_px_outside_areas_{clothed,bare} | view (face etc. byte-identical) | 0 | 0 |

\* The front shoulders have 25 and 35 dots, fewer than 40, so R is not checked there (a light dusting is
too sparse for R; their R is 0.53 and 0.73).

Current result: back 40/40, front 13/13, herleft 20/20, herright 20/20.

The numbers are necessary, not sufficient. Also look at the `_1x` crops (the dots should read as a
sandy stipple, like the comic panel at the same size) and the `_3x` crops (irregular comic dots in
pairs and small clumps, no rows, nothing on lines, hair or the fold).

## Demos (`demo/`)

Made by `python3 make_demos.py`: the v13 body freckles are erased, then the tool is applied with
`maps/`.

| file | what |
|---|---|
| `<view>_clothed.png`, `<view>_bare.png` | Full images. |
| `<view>_dots.json` | The dot field per area, the same in both images. |
| `<view>_stats.json` | Summary, acceptance list, erase counts, all stats, CAL. |
| `<view>_density.png` | Density overlay (dots / 50x50 px, iso-lines every 5 or 2). |
| `<view>_<area>_{1,2,3}x.png` | Panels: comic close-up at turnaround scale, v14 clothed, v14 bare, v13 clothed, v13 bare. Shoulder panels also show the canon face freckles at the same scale. |
| `calibration_dot_size_{1x,3x}.png` | The dot-size decision sheet. |

Crops per view:
- back: `butt_herleft`, `butt_herright`, `shoulder_herleft`, `shoulder_herright`;
- front: `shoulder_herleft`, `shoulder_herright`;
- herleft and herright: `butt`, `shoulder`.

## Determinism

Every random choice comes from the area seed: the noise fields use seed+11 to seed+15, and the dots
use `default_rng(seed)`. The erase uses fixed seeds. `apply` on the CLI and `make_demos.py` produce
byte-identical PNGs.
