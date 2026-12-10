# freckles14 (v14b): one shared freckle tool for Taylor's turnaround

`freckles14.py` draws Taylor's body freckles (spec section 8; DECISIONS.md sections B and H) the
same way in all four views (front, herleft, herright, back), in both the clothed and the bare image.
It uses only numpy, PIL and cv2 and is deterministic: the same inputs and seeds give byte-identical
output (the CLI and `make_demos.py` produce identical PNGs).

**Do the freckles LAST** (DECISIONS B and H). Run the tool only after every skin repaint is final:
the butt repaint (smooth tan line, no highlight discs), redrawn hands, the front re-pose, halo and
line fixes. If you repaint skin under the freckles afterwards, start again from your CLEAN image (see
"Never erase a freckled image" below) and rerun the tool.

## What it does, per view

1. **Erase** the old v13 body freckles inside the view's `erase` polygons (never inside
   `erase_protect`: shadowed hair that passes for skin by colour). The fill is the local skin
   (median background + harmonic residual) plus the skin's own grain at 1.0x. Skin shading, tan
   steps, ink, hair and the face are untouched. Pixels identical in both input images stay identical.
2. **Find the lines in the images** (`view_masks`): visible skin per image, the tan map, the
   **hem** (skin-side edge of every garment: where the bare image shows skin and the clothed one does
   not), the **tan step** (pale/tan boundary of the bare image) and the **ink** lines. No hand-drawn
   hem or tan polylines any more; they adapt automatically when the art changes.
3. **Build a density map** per area (each buttock, each shoulder with its upper arm): a soft union of
   a few rounded lobes (`blobs`) in noise-warped coordinates. Buttock: one dense patch over the lower
   and outer curve (what the clothed crescent shows), a lobe up the outer cheek, a weaker middle, a
   lower inner peak near the cleft end, a faint broad wash; it thins irregularly upward and toward
   the cleft to a light sprinkle at the top, carries on a short way onto the tan and stops before the
   gluteal fold. Shoulder: the shoulder top, the upper back beside it, and the back/outer upper arm
   (its own lobe, a third of the way to the elbow, not peaking at the sleeve line). Rounded lobes have
   no edge that can run along a hem or tan line.
4. **Sample one dot field** per area: a clumped point process (loose dots + small clusters, touching
   pairs, gaps; lognormal sizes; dark, typical and faint tones). Shoulders: no cluster centred within
   4 px of a hem or tan step.
5. **Tidy** sparse fields: clusters of 3+ dots on a line, rows of 5+ dots along a line and lone specks
   far from everything are re-placed from the map. Dots of which only a sliver would show under a
   garment are tucked fully under it.
6. **Render ONE freckle layer** from the bare image and multiply it into the bare image where its skin
   is visible and into the clothed image where its skin is visible. The garments simply hide part of
   the field and cut dots at the hem, as in the comic. On tan a dot keeps 90% of its log-darkening.
7. **Measure** with the 1x detector used for the comic calibration and run the acceptance checks.

Nothing is drawn outside the areas in `maps/<view>.json`; the acceptance checks prove that no pixel
outside the erase polygons and supports changed (the face is byte-identical).

## Files

| path | what |
|---|---|
| `freckles14.py` | Library and CLI. `BUTT_PARAMS`, `SHOULDER_PARAMS` (calibrated map parameters), `SHOULDER_SAMPLE`, `CAL` (render), `ACCEPT` (checks), `TOOL_VERSION = "14b"`. |
| `calibration.json`, `calibration.md` | Comic measurements, scales, targets, decisions, tool parameters, demo verification. `calibration.json["tool_params"]` is read at import only if its `tool_version` is "14b". |
| `maps/<view>.json` | Area definitions per view (written by `make_views.py`: edit there and rerun). |
| `maps/<view>_<area>.npy` / `.png` / `.hash` | Density maps (`.png` is 16-bit, value x100) and their fingerprint. |
| `make_views.py` | Source of `maps/<view>.json` (lobes, supports, erase and protect polygons, seeds). |
| `make_demos.py` | Rebuilds `demo/` from the fix13 v13 images. |
| `dot_size_check.py` | Dot-size sheet `demo/calibration_dot_size_{1x,3x}.png`. |
| `calibrate.py`, `write_calibration.py` | Comic measurements → `work/cal_measure.json`; that + CAL + ACCEPT + demo stats → `calibration.json`. |
| `work/` | Scratch and tuning helpers (`work/v14b/`), v14a backup (`work/v14a_backup/`). Not needed to run the tool. |

Seeds (dots; the map noise uses the same seed + 11..17):

| view | buttock her-left | buttock her-right | shoulder her-left | shoulder her-right |
|---|---|---|---|---|
| back | 14151 | 14322 (her-left mirrored, two lobes nudged) | 14303 | 14404 |
| front | – | – | 14606 | 14505 |
| herleft | 14707 | – | 14808 | – |
| herright | – | 15029 (map = herleft's mirrored) | – | 15010 (map = herleft's mirrored) |

## Calibration targets (detail in calibration.md)

Comic: dbcb6747 at 0.621, page p1 at 0.401, 3401617f at 0.63, measured with the same 1x detector
(`detect_dots`, min_contrast 8, max_d 6). Visible dots per 50x50 px unless stated.

| quantity | comic / spec | accepted | demo (v14b) |
|---|---|---|---|
| clothed crescent, mean | 25-37 | 28-45 | back 32.9 / 33.8, herleft 35.2, herright 33.5 |
| crescent, densest window | 43-51 | ≤ 60 | 43-54 |
| mid cheek (bare) | – | 11-24 | 13.3-20.2 |
| top of the buttock (bare) | spec 3-8 | 3-9 | 2.9-8.7 |
| tan 0-34 px below the tan step | 15-25 | 12-25 | 11.6-22.7 |
| tan > 40 px below | "a short way" | ≤ 10 | 1.7-10.4 |
| shoulders (bare) | light dusting | mean ≤ 12, window ≤ 25 | mean 2.1-4.6, window ≤ 12 |
| visible diameter median | 1.95-2.26 | 1.8-2.8 | 1.95-2.26 |
| contrast median, clothed crescent | 27-32 | 25-40 | 26-30 |
| contrast tan / pale | 0.75-0.82 | 0.6-0.85 (view mean) | back 0.77 |
| inhomogeneous NN index | – | 0.75-1.15 (shoulders 0.55-1.15) | 0.97-1.04 (buttocks) |
| touching share, crescent | many | 0.08-0.50 | 0.37-0.44 |
| profile crescent vs back cheeks | – | ±10% (visible, 2σ) and ±10% (map) | ×1.06 / ×1.01; map ×1.09 / ×1.08 |
| face freckles (canon) | d 1.1 px, #9E6654 on #D98A74 | untouched | untouched |

Tool parameters:
- **Size:** median 2.05 px, lognormal sigma 0.28, 1.25-3.6 px; faint specks 0.82x. Visible median 2.26 px.
- **Colour** (multiplier on the skin at full coverage): dark (0.745, 0.669, 0.622) = #B48871 on pale
  #F2CCB5; typical (0.867, 0.826, 0.802) = #D2A991; faint (0.937, 0.918, 0.904) = #E3BBA4. Mix
  0.22 / 0.40 / 0.38 (shoulders 0.12 / 0.48 / 0.40). On tan #E2A087 the typical dot is ~#C7876F.
- **tan_strength 0.9** (visible contrast on tan ≈ 0.77 of pale, as in the comic).
- **Maps:** buttocks peak 140 / floor 2 expected dots per 50x50 (the detector sees ~0.40-0.45 of them
  as separate dots where dense: crescent map ~78-85 → ~33-35 visible); shoulders peak 10 / floor 1.2.

## Usage

`FR` is this folder, `FIX13` is `…/scratchpad/taylor/fix13`, `OUT` is wherever your v14 images go:

```sh
FR=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles
FIX13=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13
OUT=/path/to/your/view/folder
cd $FR
```

### Command line, one call per view

```sh
# Input: your FINAL clothed and bare images WITH the old v13 body freckles (the tool erases them)
python3 freckles14.py apply --view back \
  --clothed $OUT/clothed_pre_freckles.png --bare $OUT/bare_pre_freckles.png \
  --out-clothed $OUT/clothed_v14.png --out-bare $OUT/bare_v14.png \
  --out-clean-clothed $OUT/clothed_clean.png --out-clean-bare $OUT/bare_clean.png \
  --layer $OUT/freckles_layer.npz --maps maps --stats $OUT/freckles_stats.json --dots $OUT/freckles_dots.json
```

- `apply` prints `acceptance: N checks, K failed` and each failure. All four demos pass every check
  (back 83, front 30, herleft 42, herright 42).
- `--no-erase`: the inputs are already clean (no old body freckles), e.g. your saved clean images.
- `--maps maps`: use the saved maps; a map whose fingerprint no longer matches the view json (or the
  image size) is rebuilt with a warning. Without `--maps` the maps are built on the fly (same result).
- `--out-clean-*`: KEEP these. They are your images without any body freckles: the only safe input
  for a rerun.
- `--layer`: the freckle layer, for `unrender`.
- `--dots` / `--dots-in`: save the dot field (exact floats) / reuse it instead of sampling. With the
  same clean inputs, `--dots-in` reproduces the output byte for byte.
- An image whose size differs from the view json raises an error (`check_shapes`); see "Adapting".

Other commands:

```sh
python3 freckles14.py maps     --view back [--shape H,W] [--out maps]      # rebuild maps (+ .hash)
python3 freckles14.py unrender --img bare_v14.png --layer freckles_layer.npz --which bare --out bare_clean.png
python3 freckles14.py stats    --view back --dots freckles_dots.json [--clothed CLEAN_c.png --bare CLEAN_b.png]
python3 freckles14.py erase    --img in.png --poly '[[x,y],...]' --out clean.png
```

`unrender` divides the layer back out (exact to ±1 per channel; tested on herleft: max diff 1, no
pixel off by more). `--view` takes a view name (`maps/<name>.json`) or a path to any view json.

### Python

```python
import os, sys
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F

name, OUT = "back", "/path/to/your/view/folder"
view = F.load_view(name)                                    # maps/back.json
c = F.load_rgb(f"{OUT}/clothed_pre_freckles.png")           # final art, old v13 body freckles still in
b = F.load_rgb(f"{OUT}/bare_pre_freckles.png")
res = F.apply_view(view, c, b, erase=True, maps_dir=os.path.join(FR, "maps"))
acc = F.acceptance(view, res, c, b)
bad = [x for x in acc if not x["ok"]]
F.save_rgb(res["clothed"], f"{OUT}/clothed_v14.png")
F.save_rgb(res["bare"], f"{OUT}/bare_v14.png")
F.save_rgb(res["clean_clothed"], f"{OUT}/clothed_clean.png")    # keep: the safe input for reruns
F.save_rgb(res["clean_bare"], f"{OUT}/bare_clean.png")
F.save_layer(f"{OUT}/freckles_layer.npz", res["layer"])
print(name, res["summary"], bad)
```

`apply_view(view, clothed, bare, erase=True, maps_dir=None, dots=None, masks=None)` returns
`clothed`, `bare`, `clean_clothed`, `clean_bare`, `dots` (area → N x 9), `dens` (area → map),
`layer` (log multiplier, H x W x 3), `stats`, `summary`, `masks`, `tidy`, `removed_*`, `alpha_*`.
Pass `dots=` (e.g. `{k: F.dots_from_json(v) ...}` of a saved `--dots` file) to reuse a field.

### Never erase a freckled image; herright

- **Never run the erase (or `apply` without `--no-erase`) on an image that already has v14 freckles**:
  the erase would take out some of them and the second field would land on top. Rerun from the
  `--out-clean-*` images with `--no-erase`, or strip the dots first with `unrender` and the saved layer.
- **herright** (DECISIONS: herright = herleft v14 mirrored): mirror your herleft **CLEAN** images
  (not the freckled ones, or herright would carry herleft's dots mirrored), then
  `apply --view herright --no-erase`. Its map is herleft's mirrored (`mirror_map`), so both profiles
  carry the same field; its dots use their own seed. Tested: passes 42/42.

### Lower-level API

| function | does |
|---|---|
| `view_masks(clothed, bare, view=None, exclude_polys=None)` | Visible skin per image, tan map, `occ_clothed`, `hem`, `tan_step`, `ink`, `same` — all from the images. |
| `view_regions(view, shape, masks)` / `view_lines(view, masks)` | Stat regions (crescent, mid, upper, tan_near, tan_far, arm) and line masks per area. |
| `density_field(shape, region, blobs=…, kind="butt"\|"shoulder", seed, extent, fold, cleft, **overrides)` | Expected dots per 50x50 px. Defaults = `KIND_PARAMS[kind]`. Blob: `dict(c=[x,y], r=[rx,ry], a=deg, w=0..1, p=exponent)`. |
| `area_density(area, shape)` / `area_hash` / `save_area_map` / `load_area_map` | Map of one json area; fingerprint; save / load-if-fresh. |
| `sample_dots(density, seed, kind=…, avoid=None, size_scale=1.0, ...)` | Clumped point process → N x 9 (`DOT_FIELDS`: x, y, d, aspect, angle, tone, hue, lobes, lobe_seed). |
| `fit_to_clothing(dots, masks)`, `tidy_dots(D, dens, masks, kind, seed)` | Sliver tucking; clusters / rows / lone specks re-placed. |
| `render_layer(shape, dots, visible_mask, tan)` → `(logm, alpha, kept)`; `apply_layer(img, logm, mask)`; `unrender(img, logm, mask)` | The layer, applying it, removing it. `render(img, …)` is the one-image wrapper. |
| `apply_pair(clothed, bare, dots, masks)` | One layer from bare onto both images. |
| `erase_dots(img, region_mask, protect_mask=None, ...)`, `erase_view(view, clothed, bare)` | The erase. |
| `detect_dots(img, mask, min_contrast, max_d)` | The calibration detector. |
| `stats`, `view_stats`, `acceptance`, `inhom_nn_index`, `step_ratio`, `along_line_cv`, `stencil_field`, `isolated_specks` | Measurements and checks. |
| `load_view`, `check_shapes`, `no_dot_polys`, `protect_mask`, `save_layer`, `load_layer`, `dots_to_json`, `dots_from_json` | Helpers. |

## Area definitions and adapting the maps (front re-pose, redrawn hands, butt repaint)

The maps are in image pixels of the v13 geometry (front 1696x2528, the others 1664x2496). What adapts
by itself and what you must move:

- **Adapts by itself:** hem, tan step, ink, visible skin, tan map, the crescent / tan / mid regions,
  occlusion. A repainted butt with a smoother tan line (DECISIONS H3) needs nothing: the tan step is
  read from your bare image. The no-stencil checks then measure against your real lines.
- **You move (in `make_views.py`, then `python3 make_views.py && python3 freckles14.py maps --view <v>`):**
  - `support`: hard polygon where dots may exist. It may reach past the outline (the silhouette cuts
    the field) but must stop at the cleft, hands, gloves and hair.
  - `blobs`: the lobes (centre, radii, angle, weight). Keep the dense patch on the lower/outer curve
    that the clothed crescent shows, the lobes rounded, and the weights as they are.
  - `extent` (soft fade-out polygon), `fold` and `cleft` polylines, `upper` (top of the cheek stat
    region), `erase`, `erase_protect`, `exclude_visible`.
- **Front re-pose (H1/H4):** the front has only the two shoulder areas. Move each `support` and its two
  lobes onto the new shoulder tops (keep them off the chest and collarbone; `arm_visible=False`
  because the front sees the arm's front). Move the two hair `erase_protect` polygons with the hair.
  If the image size changes, set `shape` and rebuild the maps.
- **Redrawn hands (H2):** profiles: the hand covers the front of the buttock; make sure `support`
  stops at the new hand and glove edge (the herleft polygon's left edge at x≈936-955). Back view: the
  hands are well away from the areas.
- **Small shifts / rescales:** transform every point of the view's areas (and `erase`), e.g.
  `x' = s*x + dx`.
- **Mirrored views:** `mirror_area(a, seed, W, nudge=...)` mirrors polygons and lobes; herright's
  areas carry `mirror_map` (herleft's area) so the map is herleft's flipped. If herright stops being
  an exact mirror of herleft, delete `mirror_map` and give it its own lobes.
- A stale `.npy` (area, shape, kind params or tool version changed) is detected by its `.hash` and
  rebuilt; a size mismatch between images and view json raises.

Then rerun (`make_demos.py <view>` or `apply --stats`), check the acceptance list and look at the
crops at 0.4x, 1x and 3x. Tune lobe positions and weights, never the render parameters (calibrated).
If one check fails narrowly on a small region (a profile's crescent holds ~35 dots), try the next dot
seed for that area: sampling noise is ±15% there. Rerun `write_calibration.py` afterwards.

## Acceptance checks (`freckles14.ACCEPT`, run by `acceptance()` and `apply`)

Visible numbers: 1x detector, marks present before the render excluded, per 50x50 px. Regions under
4 windows get 2 Poisson sigma of slack on the count (marked "small region" in the check name).

| check | applies to | limit |
|---|---|---|
| visible_crescent_clothed_mean_per50 / win_max / d_median / contrast_pale | each buttock | 28-45 / ≤ 60 / 1.8-2.8 / 25-40 |
| visible_mid / upper / tan_near / tan_far (bare) | each buttock | 11-24 / 3-9 / 12-25 / ≤ 10 |
| contrast_tan_over_pale (per cheek) / _mean (view, 2 cheeks) | buttocks | 0.5-1.05 / 0.6-0.85 |
| tan_near_left_right_diff | back | ≤ 0.30 |
| touching_share_crescent | each buttock | 0.08-0.50 |
| drawn_bare_on_tan | buttocks / shoulders with `arm_visible` | ≥ 5 / ≥ 3 and reach ≥ 15 px |
| inhom_nn_index (≥ 40 drawn) | every area | 0.75-1.15 (shoulders 0.55-1.15) |
| hugging_ratio_drawn (bare: tan step, ink; clothed: all) | every area, ≥ 5 dots within 6 px | ≤ 1.8 |
| stencil_field: hem, tan_step | every area | ≤ 0.75 (~0.64 unrelated, 1 parallel) |
| map_step_hem / map_step_tan (±12 px) | buttocks (a shoulder map holds 1-3 dots per window, so a ±12 px ratio means nothing there; shoulders get the clump / row / lone-speck tests instead) | 0.8-1.25 |
| map_cv_along_tan_pale30 (tan-line pieces ≥ 150 px) | buttocks | ≥ 0.35 |
| clothed_hem_band_ratio (0-6 px vs 6-20 px, per expected dot) | every area with ≥ 15 expected | ≥ 0.8 |
| dots_within_3px_of_fold | buttocks | 0 |
| visible_bare_mean / win_max, drawn_bare, dark_share | each shoulder | ≤ 12 / ≤ 25, ≥ 6, ≤ 0.20 (or ≤ 2 dark dots) |
| clumps_on_lines / rows_along_lines / lone_specks (bare, clothed) | each shoulder | 0 |
| isolated_one_pixel_specks | view | 0 |
| changed_px_outside_areas, changed_px_in_erase_protect (both images) | view | 0 |
| identical_before_differ_after_px | view | 0 |

The numbers are necessary, not sufficient: look at the `_0.4x`/`_1x` panels (a sandy stipple over the
lower/outer cheek thinning upward, not a band) and the `_3x` crops (irregular comic dots, pairs and
small clumps, nothing on lines, hair or the fold).

## Demos (`demo/`, `python3 make_demos.py`)

| file | what |
|---|---|
| `<view>_clothed.png`, `<view>_bare.png` | Full images (v13 + erase + v14b freckles). |
| `<view>_dots.json`, `<view>_layer.npz` | The dot field per area; the freckle layer. |
| `<view>_stats.json` | Summary, acceptance list, erase counts and grain ratio, crescent map means, all stats, CAL. |
| `<view>_density.png` | Density overlay (iso-lines every 5 or 2 per 50x50). |
| `<view>_<area>_{1,2,3}x.png` | Comic close-up at turnaround scale, v14 clothed, v14 bare, v13 clothed, v13 bare (shoulders also show the canon face freckles). |
| `<view>_butts_{0.4,1}x.png` | Whole buttocks (back, profiles) at sheet size and 1x. |
| `cross_view.json` | Profile crescents against the back view's cheeks. |
| `calibration_dot_size_{1x,3x}.png` | The dot-size decision sheet. |

## Proposed text for spec section 8 (the lead edits the spec; this tool cannot)

The spec's Colour and Size lines are stale (v13 values). Proposed replacement:

> - **Colour:** warm brown, never near-black or orange. On pale skin (#F2CCB5) typical cores about
>   #D2A991, the darkest about #B48871, faint specks about #E3BBA4 (comic close-ups at turnaround
>   scale: #CC9579 / #B1785D on #E5AF92). On tan the same dots show at about 0.75-0.8 of the pale
>   contrast (typical about #C7876F on #E2A087). Mixed tone: about a fifth dark, two fifths typical,
>   two fifths faint.
> - **Size:** soft, anti-aliased, round-to-irregular dots: visible median about 2.2 px (drawn 1.25-3.6
>   px), never single hard pixels. Clumps, touching pairs and gaps; no rows or even spacing.

## Change log

**v14b (this version)**, from the "look" and "tool" checker reports. Each claim was verified first.

- [look, high] Bare buttock field read as a band along the tan line. **Confirmed, fixed.** Maps are
  now rounded lobes (dense lower-outer patch, lobe up the outer cheek, weaker middle, lower inner
  peak) instead of a dense polygon hugging the crescent. Map density varies along the tan line
  (CV 0.69-0.71 at 30 px above it; ≥ 0.35 required), mid cheek 13-20, top 3-9 visible. I kept the
  spec's 3-8 for the top (+1 for count noise), not the checker's 8-10. 0.4x panels added.
- [look, med] tan_strength 0.5 too weak; pale dots too strong. **Confirmed.** tan_strength 0.9;
  multipliers lowered so that pale crescent contrast is 26-30 (comic 27-32; v14a 29-45) and
  tan/pale 0.77 (comic 0.75-0.82).
- [look, med] Clumps on the sleeve tan line. **Confirmed, fixed:** no shoulder cluster centred within
  4 px of a hem or tan step; clusters of 3+ near a line are re-placed; dark share ≤ 0.20.
- [look, med] Row of dots on herleft. **Fixed:** row test (≥ 5 dots in a 4 px band over ≥ 50 px,
  within 20° of a nearby line) re-places them; checked = 0.
- [look, med] Arm only had the tail of the shoulder blob. **Fixed:** each shoulder has its own arm
  lobe; dots carry 53-85 px past the sleeve tan step.
- [look, low] Lone outliers, sparse crescent, unmatched cheeks, profile crescents. **Fixed:** lone
  specks re-placed; crescent 33-35 visible; back her-right uses her-left's mirrored lobes (two lobes
  nudged to its own tan line); herright uses herleft's map mirrored; cross-view check ±10%.
- [look, low] Tighter ACCEPT. **Done:** stencil ≤ 0.75, CV ≥ 0.35, pale contrast 25-40, tan/pale
  0.6-0.85. **Partly:** the CV check skips tan-line pieces under 150 px (a profile shows ~83 px
  between the hand and the back contour; 40-60 px lobes cannot vary 2x over that).
- [look, low] Spec colour/size lines stale. **Agreed;** replacement text above (spec is read-only here).
- [look, low] Back shoulder clumps: loose_frac 0.6, sigma 3-7. **Done** (`SHOULDER_SAMPLE`).
- [look, low] Order of operations. **Done:** "freckles last" above and in READY.
- [tool, high] Clothed and bare out of sync at the hems (empty strip). **Confirmed, fixed** by one
  layer rendered from bare and applied to both; garments occlude (dots cut by the hem, slivers under
  40% tucked under) instead of keeping a clear gap. Hem band ratio 0.92-1.23 on the back
  (≥ 0.8). identical_before_differ_after_px = 0 on all views; this check also found an erase desync
  (30-313 px per view) that is now fixed.
- [tool, high] Map stepped at the hem. **Fixed:** buttock map step ratios at the hem and the tan step
  0.99-1.23 (0.8-1.25 required).
- [tool, high] Polylines missed the real lines. **Confirmed, fixed:** hem, tan step and ink are
  derived from the images; json polylines remain only for fold and cleft.
- [tool, med] Spec colours stale. See the proposed text above.
- [tool, med] unrender, --out-clean, mirroring warning. **Done** (CLI and API; tested exact to ±1).
- [tool, med] Stale maps. **Done:** `.hash` fingerprint (area, shape, kind params, version); stale
  maps are rebuilt; `check_shapes` raises on a size mismatch.
- [tool, med] README example used uncalibrated defaults. **Fixed:** the calibrated parameters live in
  the tool (`BUTT_PARAMS`, `SHOULDER_PARAMS`); the examples define FR/FIX13/OUT.
- [tool, med] Native dot count 1.7x too high. **Partly disagree.** The native count used a
  min_contrast-12 detector at native resolution, which misses the faint specks and counts merged
  clumps differently, so it is not comparable with the field. I calibrated against the comic with
  the same detector at turnaround scale plus the per-pixel darkening distribution. On those, v14a's
  visible density was right but its tone was ~1.5x too strong. That is what made it look "too many",
  and the tone is now fixed. Map values are expected dots: the detector sees ~0.43 of them as
  separate dots in the crescent.
- [tool, low] Clark-Evans on an uneven field. **Agreed:** replaced by the inhomogeneous NN index
  (vs Poisson on the same map). calibration.md's Clark-Evans text is corrected ("Poisson-like").
- [tool, low] Erase touched shadowed hair. **Fixed:** `erase_protect` polygons (also no-dot zones);
  changed_px_in_erase_protect = 0.
- [tool, low] Erase grain too weak. **Partly.** Restored at 1.0x as asked, but the measurement was the
  real problem: the 4 px ring std included the old dots' soft edges, which made the grain uneven,
  speckled in places. The level is now the MAD 4-10 px from the spots; repainted/surrounding grain
  ratio is 0.8-1.2, invisible at 5x contrast.
- [tool, low] JSON precision, --dots-in, one-pixel specks, front support/clump, tan band checks.
  **Done:** exact floats and byte-identical `--dots-in`; small dots get a softer edge and
  isolated_one_pixel_specks = 0; front supports limited to the shoulder tops; tan_near / tan_far /
  map_step_tan checks.
- New: small-region checks use 2 Poisson sigma of slack; hugging and hem-band checks likewise for
  profiles (~20 dots at the hem).

**v14a:** first shared tool (polygon maps, v13 erase, comic calibration of size and density).
