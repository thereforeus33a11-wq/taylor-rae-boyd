# freckles15 (v15): one shared freckle tool for Taylor's turnaround

`freckles15.py` draws Taylor's body freckles the same way in all four views (front, herleft, herright,
back), in both the clothed and the bare image. It implements DECISIONS L1, L2, L5 and L6 and
research/RULES_J.md J4.1-J4.4. It uses only numpy, scipy, PIL and cv2 and is deterministic: the same
inputs give byte-identical output (checked: the CLI and `make_demos15.py` write identical PNGs, dot
files and maps for all four views).

What v15 draws, one field per view, rendered as ONE layer into both images:

- **The butt patch.** Real freckles on the TANNED lower buttock, below the shorts' pale strip. The
  patch core is at the v14b-calibrated comic crescent density (map 78-85, target 81). It carries down
  the backs of the thighs as one patch and fades to the scatter level by mid-thigh.
  - It thins toward the crisp shorts tan line (ramp W 12 px, L6: 7-14).
  - The inner third toward the cleft is ×0.35, and the last 20 px at the crotch end are 0. There are no
    cleft-end lobes.
  - At the gluteal fold crease it is 0 within 3 px and ×0.5 within 10 px.
- **Covered skin under the denim.** Per buttock, only 1-2 faint spots plus 0-1 mole. At the front
  hip/groin, 0-1 spot plus 0-1 mole. None is within 15 px of the cleft, a hem, a tan line or ink. They
  are not mirrored (L2): the sites are shared by every view that shows them.
- **A light body scatter where the sun hits** (J4.3 zone map, L6 order). Its densest zone is about
  1/3 of the patch: L = 81 / 3 / 1.6 = 16.9, and the factor is 1.6 on the backs of the forearms and
  the fronts of the thighs. Under the tee it is 0.05-0.4 × L.
- **Soft T-shirt edges.** The field ramps to the under-tee value, not to 0: W is 25 px at the sleeve
  and the V-neck, and 80 px at the crop hem.
- **Zero zones.** Nothing goes on the band-aid, strap marks, palms, soles, nipples and areolae, the
  navel ring, the pubic tuft, the face (byte-identical), hair or ink. Hands are 0 apart from a 30 px
  fade below the wrist.

**Do the freckles LAST.** Run the tool on your final CLEAN images: the final art with no body freckles,
and after the v15 tan repaint. The tool reads everything from the two images: skin, ink, hair, the tan
level of every pixel (a shading-invariant fit), the garment over each untanned area, the tan lines and
the hems. A repaint therefore needs no change to the tool or the view files (see "Repaint test").

## Usage (what the v15 artists run)

```sh
FR=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles
OUT=/path/to/your/view/folder
cd $FR

# one call per view (front | back | herleft | herright); inputs = your CLEAN clothed + bare images
python3 freckles15.py apply --view back \
  --clothed $OUT/clothed_clean.png --bare $OUT/bare_clean.png \
  --out-clothed $OUT/clothed_v15.png --out-bare $OUT/bare_v15.png \
  --stats $OUT/back_stats.json --dots $OUT/back_dots.json \
  --layer $OUT/back_layer.npz --map $OUT/back_map.npy

# after all four views: the cross-view checks (same skin zone = same density; herright = herleft mirrored)
python3 freckles15.py crossview \
  --stats front_stats.json back_stats.json herleft_stats.json herright_stats.json \
  --maps herleft=herleft_map.npy herright=herright_map.npy
```

- `apply` prints `acceptance: N checks, K failed` and each failure. It exits with status 1 if any
  check fails, and the same goes for `crossview`. Ship a view only when both pass.
- A run takes about 15-25 s per view. `--no-detect` skips the 1x detector measurements (faster; the
  `patch_core_visible_*` and `dot_d_median` checks are then not run).
- `--dots` and `--dots-in`: save the dot field, or reuse it instead of sampling. With the same clean
  inputs, `--dots-in` reproduces the output byte for byte. `--seed-offset N` draws another sample of
  the same map.
- `--layer`: the freckle layer, for `unrender` (removes it again, exact to ±1).
- **Keep your clean images.** Never run `apply` on an image that already has v15 freckles: the second
  field would land on top. Rerun from the clean images, or strip the layer first:
  `python3 freckles15.py unrender --img bare_v15.png --layer back_layer.npz --which bare --out bare_clean.png`.
- **herright.** Use the herright clean images (the mirror rebuild of herleft). Its view file is
  herleft's mirrored, so its map is herleft's map mirrored: `crossview` checks ratio 1.0, corr 1.0.
  The band-aid, logo, face lock and ahoge are not mirrored. The dots have their own seed, because
  freckles on her right side are not a mirror image of her left; the covered-skin spots are not
  mirrored either (L2).
- An image whose size differs from the view file (front 1696×2528, the others 1664×2496) is refused.
  If a pose changes, edit the rough polygons in `make_views15.py` and run `python3 make_views15.py`
  (see "View files").

Other commands:

```sh
python3 freckles15.py maps --view back --clothed C.png --bare B.png --out DIR   # map only (.npy + .png)
python3 freckles15.py unrender --img X_v15.png --layer X_layer.npz --which bare|clothed --out X_clean.png
python3 freckles15.py erase --img in.png --poly '[[x,y],...]' --out clean.png  # OLD body freckles only
python3 check_repaint15.py --view back --clothed C.png --bare B.png --out DIR   # simulated tan repaint
python3 make_demos15.py [--refresh] [view ...]                                  # the demo in demo/
python3 write_calibration15.py                                                  # rebuild calibration.json
```

Python: `res = F.apply_view15(view, clothed, bare)`, then `st = F.stats15(view, res)` and
`acc = F.acceptance15(view, res, st)`. `res` holds `clothed`, `bare`, `dots`, `dens` (the map),
`layer`, `masks` (zones, lines, visibility) and `dd` (every field: scatter, patch, ramps, fold, parts).

## How it works

1. **Read the images** (`view_masks15`):
   - background, silhouette distance, skin in each image, hair masses, ink lines;
   - the tan level e of every skin pixel: a least-squares fit of the colour to
     PALE(t)^(1-e) · TAN(t)^e, with shading t. It reads PALE about 0, MED about 0.4 and TAN about 1,
     whatever the shading;
   - from the clothed image, the garment over each untanned area: blue = denim; white or red above
     `y_tee_split` = tee; under the flip-flops = other;
   - two-pass thresholds: the tan line is the 50% point between the covered level and the tan level,
     measured per garment.

   The zones are TAN, TEE, DENIM and OTHER (strap marks, soles, heel caps).
2. **Body parts and facing** (`part_labels`, `body_parts`):
   - the view file's rough polygons, refined by the art's ink and a few junction cuts;
   - per pixel: segment (shoulder, upper arm, forearm, hand, the torso bands, thigh, knee, shank,
     foot) and surface direction θ (from the facing and the horizontal position across the part);
   - then the anterior, posterior, lateral and medial weights.
3. **Density map** (`density15`), in dots per 50×50 px:
   1. zone factors × L, blended within each surface and across ink-free seams, so no part border is
      a density edge;
   2. the lower back under the hair tips is ×0.5;
   3. the hand fade;
   4. the soft tee ramp to the under-tee value;
   5. the crisp shorts ramp (also at the strap marks);
   6. the butt patch, by soft maximum;
   7. ±30% patchiness at about 50 px (plus ±10% at 20 px);
   8. the fold crease;
   9. zero zones;
   10. the outline cap (within 25 px of a silhouette, no denser than inside);
   11. max 100.
4. **Dots** (`sample_field`):
   - the patch uses the v14b crescent stipple: Thomas clusters, mostly loose where dense;
   - the scatter uses loose clusters of 3-6 dots, 8-15 px across;
   - dots are flattened along the outline near a silhouette;
   - the minimum separation means dots touch but never stack;
   - size, tone and colour come from the v14b comic calibration (`CAL`).
5. **Tidy** (`tidy15`), with both images sharing one field:
   - a dot that a hem would cut to a sliver moves fully under the garment;
   - where the field is light (map under 25), a clump on a line, or a row parallel to a hem or tan
     line beyond what the map expects, is re-placed at the same distance from each kind of line;
   - lone specks where the map is under 3 are dropped;
   - nothing touches a zero zone, the fold or the crotch ends.
6. **Spots** (`place_spots`): covered-skin spot and mole sites come from one seed (15777) that every
   view shares. They are matched to each view by (θ, height), on denim skin, ≥ 15 px clear and not
   visible in the clothed image.
7. **Render** (`apply_pair15`): one layer from the bare image, multiplied into the bare image and into
   the clothed image wherever that shows the same skin. A dot is dropped whole if it would touch ink,
   hair or a non-skin pixel; it is never clipped.

Seeds: front 15100 (noise 15150), back 15200 (15250), herleft 15300 (15350), herright 15400 (herleft's
noise mirrored), spots 15777.

## View files (`maps/<view>.json`, written by `make_views15.py`)

The view files hold only rough geometry:
- body-part polygons, with elbow, wrist and knee levels;
- junction cuts;
- no-dot polygons (`nodot`: head, hair, areolae, navel) and untanned-only exclusions (`nodot_nontan`:
  hair beside a tanned arm, the band-aid, the pubic tuft);
- the butt landmarks (fold search zone, cleft, crotch ends, patch zone);
- the spot regions;
- `y_tee_split` and `y_feet_split`.

The exact borders come from the images, so a repaint needs no edit. A re-pose does: move the polygons
in `make_views15.py`, run it, and check `work15/viz.py`-style overlays or the `maps` command. herright
is generated from herleft (mirrored, x → 1663 − x, band-aid dropped).

## Acceptance checks (`acceptance15`, run by `apply`; limits in `ACCEPT15`)

| group | checks |
|---|---|
| patch (back, profiles) | `patch_core_map` 72-92 (target 81); `patch_core_visible_{bare,clothed}` 15-45 visible /50² at 1x; `patch_mid_thigh_over_scatter` 0.75-1.45 (faded to scatter by mid-thigh); `fold_within3` = 0; `fold_within10_vs_map`; `crotch_end_empty`; `patch_inhom_nn` 0.70-1.15; `dot_d_median` 1.6-2.8 px |
| scatter | `scatter_over_patch` 0.25-0.42 (densest scatter zone / patch, L6 ≈ 1/3); `zone_order` (L6: forearms ≈ thigh fronts > upper arms > shins > lower back > flanks > midriff, 5% tolerance); `tee_level_xL` ≤ 0.54 |
| one ramp per line | per line kind (denim, tee): `ramp_half` 0.3-0.7, `ramp_at_line` ≤ 0.22, `beyond_ramp_band` 0.8-1.25 (**no density step parallel to the line beyond the one ramp**), `beyond_ramp_stencil` ≤ 0.75; `tee_ramp_floor` 0.65-1.45 (the tee ramp ends at the under-tee value, not 0); `ink_band_ratio` 0.8-1.25 and `ink_hugging` ≤ 1.8 (no band along ink) |
| no rows or arcs | `rows_{bare,clothed}` = 0 and `line_clumps_{bare,clothed}` = 0 (relative to what the map expects); `isolated_specks_{bare,clothed}` = 0; `clothed_hem_band`: no empty strip along a hem in the clothed image (near-hem density ≥ 0.75 of the level 6-20 px out, or not significantly below it: one-sided Poisson 5%) |
| zero zones | `layer_zero_on_zero_zones_px`, `layer_zero_on_nodot_hair_other_px`, `freckles_on_denim` = 0 |
| pixels | `head_identical_{bare,clothed}` = 0 (face byte-identical); `changed_outside_support_{bare,clothed}_px` = 0; `identical_in_identical_out_px` = 0; `one_layer_{bare,clothed}_max_level` = 0 (each output is exactly the input × the one layer); `clothed_bare_agree_px` = 0 (skin shown in both images gets identical pixels) |
| spots | `spots_<site>`: buttock ≤ 2 spots and ≤ 1 mole; groin ≤ 1 and ≤ 1 |
| cross-view (`crossview`) | every (segment, facing, skin) zone that two views show outside the ramps: ratio 0.75-1.33; herright vs mirrored herleft: median ratio 0.9-1.1, corr ≥ 0.9 |

## Repaint test (`check_repaint15.py`)

The v15 artists will repaint the tan: MED under the tee, PALE_R under the shorts. The tool was tested
on a simulated repaint of all four demo views. The repaint changes colour only (nothing moved), on a
copy of both clean images:

- **Tee skin (zone TEE) → MED.** Each pixel is pushed along its own shading to tan level e = 0.4.
  Shading and line art survive, with a 6 px soft edge.
- **Untanned denim skin → PALE_R.** Green ×0.970 (#F8CBB5 → #F8C5B5), with a 3 px soft edge.
- **The clothed image** gets the same change wherever it shows that skin.

The full tool then runs on the repainted pair and the result is compared with the unpainted run.

| view | tee / denim level before → after | tan-line thresholds before → after | boundary shift (tan / tee / denim) | map corr, total | acceptance |
|---|---|---|---|---|---|
| front | 0.21 / 0.24 → 0.40 / 0.35 | 0.63 / 0.645 → 0.725 / 0.70 | 0.07 / 0.17 / 0.06 px | 0.998, 0.997 | 33/33 |
| back | 0.11 / 0.11 → 0.38 / 0.24 | 0.53 / 0.53 → 0.665 / 0.595 | 0.03 / 0.11 / 0.03 px | 1.000, 1.000 | 42/42 |
| herleft | 0.15 / 0.20 → 0.39 / 0.32 | 0.62 / 0.645 → 0.74 / 0.705 | 0.08 / 0.53 / 0.15 px | 0.992, 0.995 | 41/41 |
| herright | 0.15 / 0.20 → 0.39 / 0.32 | 0.62 / 0.645 → 0.74 / 0.705 | 0.08 / 0.52 / 0.14 px | 0.992, 0.995 | 42/42 |

The tee level comes out at MED (0.38-0.40). PALE_R reads 0.24-0.35, because the fit sees its extra
red as a little tan. The tool follows the new 50% points by itself. The zones move by under 1 px on
average, the map is unchanged (corr ≥ 0.99) and every check still passes. The details are in
`demo/repaint/<view>_repaint_check.json`. `demo/repaint/<view>_repaint_sheet.png` shows, at 0.5x:
clean bare | repainted bare | v15 on clean | v15 on repainted.

## Demo (`demo/`, `python3 make_demos15.py`)

Inputs: the latest v14 clean images, snapshotted in `demo/in/` (`manifest.json` has each source path,
time and sha256):

| view | clean images used |
|---|---|
| front | `fix14/front/repose2/freck/{clothed,bare}_clean.png` |
| back | `fix14/back/work/{clothed,bare}_clean.png` |
| herleft | `fix14/herleft/{clothed,bare}_clean_v14.png` |
| herright | `fix14/herright/{clothed,bare}_clean_v14.png` (the mirror rebuild of herleft) |

Files:
- `demo/<view>_clothed_v15demo.png` and `demo/<view>_bare_v15demo.png`: the results;
- `<view>_dots.json`, `<view>_layer.npz`, `<view>_map.npy`, `<view>_stats.json` (stats, per-zone
  densities, every check);
- `<view>_density.png`: the map over the bare image, contours every 10;
- `densities.json`, `crossview.json`, `acceptance_summary.json`;
- `crops/<view>_<crop>_{1x,3x}.png`: comic at the same scale | v15 clothed | v15 bare | v14 clean bare.

Crops:

| crop | view box | comic |
|---|---|---|
| butt + thigh backs | back (560,1010)-(830,1450) and (835,1010)-(1105,1450) | dbcb6747 ×0.621 |
| butt + thigh backs | herleft (900,980)-(1070,1400); herright mirrored | 3401617f ×0.63 (mirrored for herright) |
| arm | front (430,700)-(630,940) | 9a2d88df standing figure ×0.80 |
| thigh front | front (585,1180)-(785,1480) and herleft | 6df88b20 ×1.31 |
| shin | front (600,1780)-(760,2080) | 6df88b20 ×1.31 |
| arm, shin (no comic) | back | – |

**Result: every check passes.**

| view | checks | failed |
|---|---|---|
| front | 33 | 0 |
| back | 42 | 0 |
| herleft | 41 | 0 |
| herright | 42 | 0 |
| crossview | 40 | 0 |

In crossview, the 38 zone pairs fall in 0.79-1.29, and herright vs mirrored herleft is ratio 1.00,
corr 1.00. Determinism: a second run of the CLI gives byte-identical images, dots and maps.

**Butt patch** (map / drawn per 50² / visible at 1x, bare / clothed):

| region | back | herleft | herright |
|---|---|---|---|
| patch core (tanned lower buttock) | 81.2 / 67.6 / 31.9 / 31.9 | 78.8 / 57.1 / 25.0 / 25.0 | 78.8 / 64.6 / 26.6 / 26.2 |
| thigh back, top (t 0-0.2) | 76.7 / 65.6 / 30.8 / 30.8 | 64.4 / 46.0 / 25.1 / 25.1 | 64.4 / 61.9 / 29.3 / 29.3 |
| thigh back, mid (t 0.5-0.65) | 16.3 / 16.5 / 8.1 / 8.1 | 20.2 / 12.1 / 7.6 / 7.6 | 20.2 / 15.2 / 10.6 / 10.6 |
| thigh back, low (t 0.75-0.95) | 14.6 / 15.2 / 7.3 / 7.3 | 16.3 / 3.0 / 0 / 0 | 16.4 / 1.5 / 1.5 / 1.5 |

The comic (v14b calibration) has the crescent at 31-37 visible and the side-back tan at 15. The
profiles' low thigh-back strip is a thin band along the outline, where dots keep clear of the ink, so
few are drawn there.

**Scatter: map / drawn per 50², by zone** (TAN skin unless marked; "patch" = share from the butt
patch):

| zone | front | back | herleft | herright |
|---|---|---|---|---|
| thigh front (A) | 25.8 / 25.3 | – | 21.5 / 16.1 | 21.4 / 18.2 |
| thigh back (P) | – | 39.9 / 36.4 (patch 0.53) | 49.4 / 35.0 (patch 0.65) | 49.4 / 40.3 (patch 0.65) |
| thigh outer (Lat) | 22.5 / 19.7 | 32.4 / 27.3 (patch 0.45) | 26.0 / 23.1 (patch 0.29) | 25.8 / 23.5 (patch 0.28) |
| thigh inner (Med) | 16.4 / 13.2 | 26.3 / 18.9 (patch 0.49) | – | – |
| forearm back / outer (P, Lat) | – | 25.3 / 22.5 | 25.9 / 25.7 | 25.9 / 17.2 |
| forearm front (A) | 15.6 / 16.1 | – | – | – |
| upper arm back / outer (P, Lat) | 12.8 / 7.2 | 21.2-21.9 / 18.9 | 19.1-21.6 / 14-16 | 19.1-21.6 / 15-18 |
| upper arm front (A) | 12.2 / 10.5 | – | – | – |
| knee | 20.8-22.2 / 11-19 | 10.1-12.0 / 5-8 | 18.2 / 18.6 | 18.2 / 13.3 |
| shin (A) | 21.3 / 22.5 | – | 19.0 / 14.5 | 19.0 / 12.0 |
| calf / shank sides | 18.9-19.3 / 15-21 | 14.9-16.2 / 10-16 | 13.9-17.6 / 6-18 | 13.9-17.6 / 10-13 |
| foot top | 13.7 / 13.3 | 7.3 / 5.9 | 6.9-13.5 / 2-14 | 6.9-13.5 / 3-11 |
| lower back (torso_mid P) | – | 13.8 / 12.0 | 19.6 / 14.9 | 19.6 / 6.1 |
| flanks (torso_mid Lat) | 13.4 / 10.1 | 9.5 / 6.7 | 15.0 / 13.0 | 15.0 / 15.3 |
| midriff (torso_mid A) | 11.6 / 11.8 | – | 13.5 / 11.6 | 13.5 / 8.7 |
| V of the chest (torso_neck A) | 10.7 / 6.4 | – | – | – |
| bare lower breast | 3.5 / 3.1 | – | – | – |
| hands (wrist fade only) | 0.3 / 1.0 | 0.4 / 0 | 0.6 / 1.1 | 0.6 / 0.8 |
| under the tee: shoulders | 6.0 / 2.5 | 5.8 / 1.3 | 5.7 / 7.2 | 5.7 / 3.9 |
| under the tee: chest, neck, upper back | 1.7-2.9 / 1.5-3.8 | 3.1 / 1.3 | 1.6-3.1 / 0-0.8 | 1.6-3.1 / 1.5-3.0 |
| under the tee: upper arm above the sleeve line | 4.9 / 3.4 | – | – | – |

The densest scatter zone over the patch is 0.31-0.33 in every view (L6: 1/3). The full table, every
zone and its area, is in `demo/densities.json`. "Drawn" is lower than the map in thin zones along an
outline, because dots keep clear of the ink.

## Known limits

- The comic close-ups of the arm, the thigh front and the shin (9a2d88df, 6df88b20) show no
  freckles at their scale. The scatter level there (1/3 of the patch) comes from L6, not from a comic
  measurement. The crops put the two side by side.
- The comic scales for 9a2d88df (0.80) and 6df88b20 (1.31) are approximate: navel to shorts button,
  and the comic torso is drawn longer. The butt scales (0.621, 0.63) are the v14b measurements.
- Hands are 0 apart from the wrist fade (the brief's zero list). J4.3's factor 1.4 for the backs of
  the hands is one line in `FACTORS_TAN` if it is wanted.
- The profiles' patch core is 78.8 against 81.2 on the back, both in the 78-85 target. Visible at 1x
  it is 25-27 against 32, because more of the profile patch lies near the outline.
- The cross-view comparison covers only zones that two views show outside the ramps and the hair
  fade. Under-tee zones lighter than 3 are not compared.
- `clothed_hem_band` is a one-draw statistic on about 15-30 dots. Over 6 draws per view, the
  near-hem density is 0.88-0.97 of the expectation. The check fails only on a significant deficit,
  so a real strip is caught.

## Files

| file | what |
|---|---|
| `freckles15.py` | the tool (CLI and library) |
| `make_views15.py` → `maps/*.json` | the view files |
| `check_repaint15.py` | the simulated tan-repaint test |
| `make_demos15.py` → `demo/` | the demo |
| `write_calibration15.py` → `calibration.json` | parameters, targets, demo measurements; `freckles15` reads `tool_params` back only if `tool_version` is "15" |
| `calibration.md` | how the numbers were set |
| `legacy_v14/` | the v14b tool, docs and calibration, for reference |
| `work15/` | working files (inputs, runs, debug scripts) |
| `READY` | written only when every check passes |

## Change log

v15, against v14b:
- **Patch.** The patch moved from the pale crescent to the TANNED lower buttock below the pale strip
  (L1), at the calibrated crescent density (L6). It carries down the thigh backs as one patch, with a
  crisp shorts ramp, the cleft and crotch-end rules, and the fold crease. Covered skin under the denim
  keeps only 1-2 faint spots and 0-1 mole per buttock, and 0-1 / 0-1 at the groin.
- **One field per view.** A whole-body scatter now comes from the J4.3 zone map, blended across part
  borders, with soft tee ramps to the under-tee value and crisp shorts ramps.
- **Images, not drawn lines.** Everything is read from the images: zones from a shading-invariant tan
  level, so the tool survives the MED / PALE_R repaint; parts from rough polygons plus the art's ink.
- **New checks:**
  - one ramp per line, with no band or step beyond it;
  - rows and clumps relative to the map, in both images;
  - zero zones;
  - face and outside-support byte identity;
  - one-layer exactness and clothed/bare agreement;
  - cross-view zone agreement and herright = mirrored herleft.
- **Tidy.** A clump or row that is moved keeps its distance to each kind of line (hem vs tan step or
  ink), so the band next to a hem keeps its density. `clothed_hem_band` is Poisson-aware.
- **No erase in `apply`.** The inputs are the clean images; `erase` is kept for old freckles only.
