# freckles15 (v15): one shared freckle tool for Taylor's turnaround

`freckles15.py` draws Taylor's body freckles the same way in all four views (front, herleft, herright,
back), in both the clothed and the bare image. It implements DECISIONS L1, L2, L5 and L6, RULES_J
J4.1-J4.4 and the freckle part of `fix15/RULES_V15.md` (§6, changes T1-T5, lead options G3 and G4). It
uses only numpy, scipy, PIL and cv2 and is deterministic: the same inputs and settings give
byte-identical output.

What v15 draws, one field per view, rendered as ONE layer into both images:

- **The butt patch.** Real freckles on the TANNED lower buttock, below the shorts' pale strip, at the
  v14b-calibrated comic crescent density (core map 72-92, target 81). It carries down the backs of the
  thighs as one patch and fades to the scatter level by mid-thigh.
  - It thins toward the crisp shorts tan line: the patch is multiplied by the same ramp g(d, 12) as the
    scatter (RULES_V15 T1), so the drawn dots thin over the first 12 px too.
  - The inner third toward the cleft is ×0.35 and the last 20 px at the crotch end are 0.
  - At the gluteal fold it is 0 within 3 px and ×0.5 within 10 px.
  - It has extra patchiness of its own (±30 % at about 26 px), and a soft cap instead of a hard 100 cap,
    so its density varies from cell to cell instead of being an even stipple, and it never forms a flat
    plateau (measured in "Butt patch" below).
- **Covered skin under the denim.** Per buttock 1-2 faint spots, at the front hip/groin 0-1 faint spot,
  **no moles** (L1 "at most one or two faint spots"; RULES_V15 T2). None within 15 px of the cleft, a
  hem, a tan line or ink. The sites are shared by every view that shows them, never mirrored (L2).
- **A light body scatter where the sun hits** (J4.3 zone map, L6 order). The densest zone is 1/3 of the
  patch: L = 81 / 3 / 1.6 = 16.9, factor 1.6 on the backs of the forearms and the fronts of the thighs.
  Under the tee it is 0.05-0.4 × L.
- **Soft T-shirt edges.** The field ramps to the under-tee value, not to 0: W 25 px at the sleeve and the
  neckline, **80 px at the crop hem** (G3 default (b), T3; `--w-crop 40` gives option (a)).
- **Hands (G4).** `--hand-factor X` puts X × L on the backs of the hands and the fingers, blended across
  the wrist. The rulebook run uses **1.4** (option (c)); the code default stays 0 (option (a)). Palms
  stay 0: palm skin (PALM/SOLE) reads as untanned and the zones leave it out.
- **Zero zones.** Nothing on the band-aid, strap marks, palms, soles, nipples and areolae, the navel
  ring, the pubic tuft, the face (byte-identical), hair or ink. The no-dot polygons are not density
  edges: the field fades in over 25 px below the head rectangle and 8 px around the others.

**Do the freckles LAST.** Run the tool on your final CLEAN images: the final art with no body freckles,
after the v15 tan repaint. The tool reads everything from the two images: skin, ink, hair, the tan level
of every pixel, the garment over each untanned area, the tan lines and the hems. A repaint needs no change
to the tool or the view files (see "Repaint test"). Images that already carry freckles, or that belong to
another view, are refused (see "Input guards").

## Usage (what the v15 artists run)

```sh
FR=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles
OUT=/path/to/your/output/folder          # one folder for all four views
cd $FR

# one call per view (front | back | herleft | herright); inputs = that view's CLEAN clothed + bare images
python3 freckles15.py apply --view back \
  --clothed /path/to/back_clothed_clean_v15.png --bare /path/to/back_bare_clean_v15.png \
  --out-clothed $OUT/back_clothed_v15.png --out-bare $OUT/back_bare_v15.png \
  --stats $OUT/back_stats.json --dots $OUT/back_dots.json \
  --layer $OUT/back_layer.npz --map $OUT/back_map.npy \
  --hand-factor 1.4          # G4 (c), RULES_V15 6.1; 0.6 for (b); leave out for (a)
  # --w-crop 40              # only if the lead picks G3 (a); the default is 80 = G3 (b)

# after all four views: the cross-view checks (full paths)
python3 freckles15.py crossview \
  --stats $OUT/front_stats.json $OUT/back_stats.json $OUT/herleft_stats.json $OUT/herright_stats.json \
  --maps herleft=$OUT/herleft_map.npy herright=$OUT/herright_map.npy
```

Exit status of `apply`: **0** every check passed; **1** a check failed (each failure is printed; the
images are still written so you can look); **2** the inputs were refused (not clean, or not this view's
images): nothing is written. `crossview` exits 1 if any cross-view check fails. Ship only when every view
and `crossview` give 0, all run with the same `--hand-factor` and `--w-crop` (`crossview` checks that).

- A run takes 20-30 s per view.
- `--no-detect` skips the 1x detector measurements. It is a preview only: the back and the profiles then
  FAIL `patch_core_visible_bare`, `patch_core_visible_clothed` and `dot_d_median` as "not evaluated"
  (the front has no detector checks).
- `--dots` / `--dots-in`: save the dot field, or reuse it. With the same clean inputs and settings,
  `--dots-in` reproduces the images byte for byte (checked). `--seed-offset N` draws another sample of
  the same map.
- `--layer`: the layer plus, for every pixel the render changed, its clean and output values.
  `unrender` then restores the clean images **byte for byte** (checked: 32,306 / 30,213 changed pixels of
  herleft bare / clothed restored, 0 pixels different from the input). Save the result under a new name:
  `python3 freckles15.py unrender --img $OUT/back_bare_v15.png --layer $OUT/back_layer.npz --which bare --out $OUT/back_bare_restored.png`.
- `--force-input` runs on refused inputs anyway; the run then fails `input_clean` or `view_match`, so it
  can never pass.
- **herright.** Use the herright clean images (the mirror rebuild of herleft). Its view file is herleft's
  mirrored, but it has its own dot seed and its own patchiness noise (RULES_V15 T5), so its map is
  herleft's noise-free map mirrored, not its noisy map. The band-aid is not mirrored. The covered-skin
  spot sites are shared with the back view (L2: not mirrored).
- An image whose size differs from the view file (front 1696×2528, the others 1664×2496) is refused. If a
  pose changes, edit the rough polygons in `make_views15.py`, run `python3 make_views15.py` (it also
  writes the silhouette references `maps/<view>_sil.png` from `demo/in/<view>_bare.png`, or
  `--sil view=path`).

Other commands:

```sh
python3 freckles15.py maps --view back --clothed C.png --bare B.png --out DIR [--hand-factor X] [--w-crop W]
python3 freckles15.py unrender --img X_v15.png --layer X_layer.npz --which bare|clothed --out X_restored.png
python3 freckles15.py erase --img in.png --poly '[[x,y],...]' --out clean.png   # OLD body freckles only
python3 check_repaint15.py --view back --clothed C.png --bare B.png --out DIR --hand-factor 1.4   # repaint test
python3 make_demos15.py [--refresh] [--hand-factor X] [--w-crop W] [view ...]   # the demo in demo/
python3 write_calibration15.py                                                    # rebuild calibration.json
```

Python:

```python
import sys; sys.path.insert(0, FR); import freckles15 as F
view = F.load_view("back")                       # apply_view15 also takes the name
F.V15["hand_factor"] = 1.4                        # = --hand-factor 1.4
res = F.apply_view15(view, F.load_rgb(clothed_path)[..., :3], F.load_rgb(bare_path)[..., :3])
st = F.stats15(view, res); acc = F.acceptance15(view, res, st)
```

`res` holds `clothed`, `bare`, `dots`, `dens` (the map), `layer`, `masks` (zones, lines, visibility),
`dd` (every field: scatter, patch, ramps, fold, parts), `guards` and `params`. `apply_view15` raises
`F.InputRefused` on refused inputs (`force_input=True` to override).

## How it works

1. **Read the images** (`view_masks15`):
   - background, silhouette distance, skin in each image, hair masses, ink lines;
   - the tan level e of every skin pixel: a least-squares fit of the colour to PALE(t)^(1-e) · TAN(t)^e
     with shading t (v14 anchors). It reads the v14 pale about 0.1-0.25 and the tan about 1, whatever
     the shading. Note: the v15 tokens read differently with these anchors: **PALE_R 0.35-0.54 and MED
     0.65-0.76** (measured on the repaint tests), so no fixed threshold can work;
   - from the clothed image, the garment over each hidden area: blue below `y_tee_split` = denim; white,
     red or blue-grey (the tee's own shading) above it = tee; under the flip-flops = other;
   - **levels, no threshold guess** (r1): the covered level of each garment = the median e of the skin it
     hides at least 20 px inside its edge (10 / 5 px for thin garments); the tan level = the median e of
     uncovered skin at least 30 px from any garment. The tan line is the 50 % point between them, per
     garment.

   The zones are TAN, TEE, DENIM and OTHER (strap marks, soles, heel caps, palms). A small tanned island
   enclosed by covered skin is OTHER (no dots) where it touches the view's areola polygons. Elsewhere,
   if the clothed image hides it, it is covered skin the colour fit misread (shaded strips beside the
   back's arms at a dark MED) and takes the class around it; if the clothed image shows it, it is a strip
   of tan ramp between a garment and an ink line and stays TAN.
2. **Body parts and facing** (`part_labels`, `body_parts`): the view file's rough polygons, refined by
   the art's ink and a few junction cuts; per pixel the segment and the surface direction θ, then the
   anterior / posterior / lateral / medial weights.
3. **Density map** (`density15`), in dots per 50×50 px:
   1. zone factors × L, blended within each surface and across ink-free seams;
   2. the lower back under the hair tips ×0.5;
   3. the hands: blended across the wrist into `hand_factor` × L (0 by default);
   4. the soft tee ramp to the under-tee value (W 25 / 25 / 80);
   5. the crisp shorts ramp g(d, 12) (also at the strap marks);
   6. the butt patch × the same shorts ramp, joined by a soft maximum;
   7. the fade-in outside the no-dot polygons (head 25 px, others 8 px);
   8. patchiness: ±30 % at about 50 px, ±10 % at 20 px, plus ±30 % at 26 px weighted by the patch share;
   9. the fold crease; the zero zones; the outline cap (within 25 px of a silhouette, no denser than
      inside);
   10. a soft cap D / (1 + (D / 100)^8)^(1/8): unchanged up to about 80, never a flat 100 strip.
4. **Dots** (`sample_field`): the patch uses the v14b crescent stipple (Thomas clusters, mostly loose
   where dense), the scatter loose clusters of 3-6 dots 8-15 px across. Positions follow the
   **edge-corrected map**: the map mass that lies where no dot can be drawn (next to ink, the rim light,
   hair, zero zones) is moved to the nearest drawable skin, and a cluster child that lands where no dot
   can be drawn is re-drawn around its parent. Dots are flattened along the outline near a silhouette;
   a minimum separation keeps them from stacking; size, tone and colour come from the v14b comic
   calibration (`CAL`).
5. **Balance** (`balance_field`, r1): in every (body part, zone) cell with at least 12 expected dots,
   the dots that will actually be drawn are brought within ±8 % of the map (new loose dots from the
   cell's edge-corrected map, or random removals). The cells are split into the 30 px strip along the
   silhouette and the rest, the butt patch (patch share ≥ 0.5) has zones of its own, and the patch core
   (map ≥ 0.85 × the butt peak) is a cell of its own, so neither a whole zone, the outline strip nor the
   core can come out light by chance (r1: herleft core drawn 0.81 of the map before). A second pass does the same on the
   whole zones (a foot split into four small cells was otherwise not balanced at all: 0.73-1.28 of its
   map on the repaint tests), and after the tidy one more balance-and-tidy round puts back what the tidy
   took (a dot a hem cuts goes).
6. **Tidy** (`tidy15`), with both images sharing one field:
   - a dot that a hem would cut to a sliver, or that a thin clothed-only line would cut to a single hard
     pixel, moves fully under the garment or fully clear of it, or goes;
   - where the field is light (map under 25), a clump on a line, or a row parallel to a hem or tan line
     beyond what the map expects, is re-placed at the same distance from each kind of line; whatever
     cannot be re-placed is dropped (r1: seen on repainted inputs);
   - lone specks where the map is under 3 are dropped; nothing touches a zero zone, the fold or the
     crotch ends.
7. **Spots** (`place_spots`): covered-skin spot sites from one seed (15777) that every view shares,
   matched to each view by (θ, height), on denim skin, ≥ 15 px clear, not visible in the clothed image.
   Faint spots only.
8. **Render** (`apply_pair15`): one layer from the bare image, multiplied into the bare image and into
   the clothed image wherever that shows the same skin. A dot is dropped whole if it would touch ink,
   hair or a non-skin pixel; it is never clipped.

Seeds: front 15100 (noise 15150), back 15200 (15250), herleft 15300 (15350), herright 15400 (15450),
spots 15777.

## Input guards (r1)

`apply` refuses (exit 2, nothing written) when:

- **The inputs are not clean.** Freckle-like dots (detector contrast ≥ 10, d ≤ 4.5 px) on visible skin
  ≥ 5 px from any line, head excluded: more than 10 on the skin under the shorts; more than 2.0 / 50² on
  tanned skin; under the tee a **dusting**: ≥ 8 dots, more than 0.3 / 50² and ≥ 6 of them within 40 px
  of one dot, or more than 1.5 / 50² however they lie. Measured: clean v14 inputs denim 0-1 dots, tan
  0.10-0.26 / 50², tee 0-0.11 / 50²; the v14b finals denim 83-611 dots (back, herleft) and the front's
  shoulder dusting 0.57 / 50² under the tee (12 dots, 11 within 40 px); a v15 output fed in again
  8.8-11.8 / 50² on tan. A repaint by `tokens15.retone15` leaves a few dot-like specks along old lines and
  round the areola (herright: 0.76 / 50², 8 dots, at most 3 within 40 px), which is why the tee test asks
  for a cluster. Every repainted test pair passes (see "Repaint test").
- **The images are not this view's.** The bare image's silhouette (1/8 scale) against the stored
  references `maps/<view>_sil.png`: own IoU ≥ 0.85 and ≥ 0.10 above every other view of the same size.
  Measured: own 0.96-1.00 (v12-v14 art), the mirror view 0.59-0.60, back vs a profile 0.46-0.47.

Tested (`work15/r1/misuse.sh`): the back v14 final (606 dots under the shorts), the herleft v14 final
(83), the front v14b final (0.57 / 50² under the tee) and a herleft v15 output (10.9 / 50² on tan) are
refused; herright's images run with `--view herleft` are refused (IoU 1.00 herright vs 0.59 herleft).

## View files (`maps/<view>.json`, written by `make_views15.py`)

The view files hold only rough geometry: body-part polygons with elbow, wrist and knee levels; junction
cuts; no-dot polygons (`nodot`: head, hair, areolae, navel) and untanned-only exclusions
(`nodot_nontan`: hair beside a tanned arm, the band-aid, the pubic tuft); the butt landmarks (fold search
zone, cleft, crotch ends, patch zone); the spot regions; `y_tee_split` and `y_feet_split`; the seeds.
`maps/<view>_sil.png` are the silhouette references of the view guard.

The exact borders come from the images, so a repaint needs no edit. A re-pose does (RULES_V15 6.1 step
2): move the polygons in `make_views15.py` and run it. herright is generated from herleft (mirrored,
x → 1663 − x, band-aid dropped, its own `seed` 15400 and `noise_seed` 15450, `mirror_noise` false).

## Acceptance checks (`acceptance15`, run by `apply`; limits in `ACCEPT15`)

Every view has a **fixed list** of checks (`EXPECTED15`): a check that could not be evaluated is reported
as a failure ("must be evaluated"), never skipped. Front 39 checks, back 53, herleft and herright 52.

| group | checks |
|---|---|
| patch (back, profiles) | `patch_core_map` 72-92 (target 81); `patch_core_visible_{bare,clothed}` 15-45 visible /50² at 1x; `patch_mid_thigh_over_scatter` 0.75-1.45; `fold_within3` = 0; `fold_within10_vs_map`; `crotch_end_empty` (back); `patch_inhom_nn` 0.85-1.30 (NN index against an inhomogeneous Poisson field on the same map; the comic's Clark-Evans R at turnaround scale is 0.96-1.33); `dot_d_median` 1.6-2.8 px |
| scatter | `scatter_over_patch` 0.25-0.42 (L6 ≈ 1/3); `zone_order` (L6 order, 5 % tolerance); `tee_level_xL` ≤ 0.54; `tee_ramp_floor` 0.65-1.45 |
| one ramp per line | per group — `denim` (all TAN skin at the shorts lines, the patch included), `denim_patch` (patch share ≥ 0.5, back and profiles), `tee` (each pixel at its own W): `ramp_half` 0.3-0.7, `ramp_at_line` ≤ 0.22, `beyond_ramp_band` 0.8-1.25, `beyond_ramp_stencil` ≤ 0.75, and **`drawn_profile`**: the DRAWN dots per band from the line ([0, W/2), [W/2, W), [W, W+12), [W+12, W+40), [W+40, W+90)) against the edge-corrected map: per band \|z\| ≤ 4.0; the ramp [0, W) against the level behind it and the 40 px behind the ramp against further out \|z\| ≤ 3.75; both against the map itself \|z\| ≤ 3.5. Overdispersion measured over 20 draws (`profile_phi*`); the limits sit above the largest \|z\| of 80 clean draws (band 3.58, near / behind 2.89, against the map 3.07; none of the 80 fails), of order 1 % false alarm per full four-view run (r1: 3.5 / 3.0 / 3.25 failed herright offset 2; calibration.md §8). `ink_band_ratio` 0.8-1.25, `ink_hugging` ≤ 1.8 |
| no rows, arcs or strips | `rows_{bare,clothed}` = 0, `line_clumps_{bare,clothed}` = 0 (relative to the map); `isolated_specks_{bare,clothed}` = 0; `clothed_hem_band` (drawn density within 6 px of a hem ≥ 0.75 of the drawn level, the higher of 6-20 px out and all clothed skin, or not significantly below it: the 0.1 % quantile of a negative binomial with the drawn-profile overdispersion, var = `profile_phi` × mean; r1: a Poisson 5 % test failed clean draws, and a 6-20 px reference alone let a 12 px gap along every hem pass; where fewer than 15 dots are expected next to a hem it reports that instead of a ratio) |
| every zone at its map | `zone_drawn_vs_map`: drawn / map 0.80-1.20 in every zone with ≥ 30 expected dots (patch zones separate) |
| zero zones | `layer_zero_on_zero_zones_px`, `layer_zero_on_nodot_hair_other_px`, `freckles_on_denim` = 0 |
| pixels | `head_identical_{bare,clothed}`; `changed_outside_support_{bare,clothed}_px` = 0; `identical_in_identical_out_px` = 0; `one_layer_{bare,clothed}_max_level` = 0; `clothed_bare_agree_px` = 0 |
| covered skin | `spots_covered`: per buttock ≤ 2 spots, hip/groin ≤ 1, no moles, none elsewhere; `spots_faint`: every mark a faint spot (contrast ≤ 0.15). Both read from the dots, so `--dots-in` is checked too |
| inputs | `input_clean`, `view_match` (the guards; a `--force-input` run fails here) |
| cross-view (`crossview`) | `same_settings` (one tool version, `--w-crop`, `--hand-factor`); every (segment, facing, tan/tee/patch) zone two different views show, noise-free map outside the ramps: 0.75-1.33; the patch core and thigh-back regions, back vs each profile: 0.75-1.33; drawn / map of zone pairs with ≥ 40 expected dots: 0.75-1.33; herright vs herleft: noise-free zone ratio 0.95-1.05, zone corr ≥ 0.98, drawn / map ratio 0.80-1.25, noisy maps (mirrored) median 0.9-1.1, corr ≥ 0.75 (T5) |

**Mutation tests** (`work15/r1/mutate15.py`, on the demo fields, each change made to the dots and run
through `--dots-in`; final limits; results `work15/r1/mut/mut_<view>.json`): all caught in every view.

| mutation | caught by (back / herleft / herright / front) |
|---|---|
| +80 dots in a 4-9 px band along the shorts line, in the patch | `drawn_profile_denim_patch` and rows in all three patch views (+ `drawn_profile_denim` back; clumps profiles) |
| remove the patch dots 14-40 px from the line (a gap behind the ramp) | `drawn_profile_denim_patch`, `zone_drawn_vs_map` in all three (+ `drawn_profile_denim` back) |
| remove the patch dots within 12 px of the line (a hard edge) | `drawn_profile_denim_patch` in all three (+ `drawn_profile_denim` back, herright) |
| +60 dots within 5 px of the tee line | `drawn_profile_tee`, rows, clumps in all four (+ `zone_drawn_vs_map` front; front reaches band z 3.98 and ramp-vs-map 3.75, so the 3.5 limit against the map is what catches it there) |
| remove every dot within 12 px of the clothed hems | `clothed_hem_band`, `zone_drawn_vs_map` in all four (+ `drawn_profile_denim` profiles) |
| drop 30 % of one shin zone (herright's r1 defect) | `zone_drawn_vs_map` in all four |
| a mole under the shorts | `spots_covered`, `spots_faint` in all four |
| every dot doubled 3 px away | rows, clumps, profiles, `zone_drawn_vs_map` in all four |

## Repaint test (`check_repaint15.py`)

The v15 artists repaint the tan (MED under the tee, PALE_R under the shorts, RULES_V15 2.3 and 3). The
test repaints a copy of each demo pair **independently of the tool**: from the garment geometry of the
clothed image (garment pixels by colour; signed distance from each garment edge within the same body
part) and the rulebook's edge table (shorts crisp w 18; sleeves soft w 12, R 25; front V w −13, R 25;
side neck w −7, R 14; crop hem w 9 / 4 between the breasts, R 80 or 40 per G3), giving e_target =
min(MED + (1 − MED) a_tee, a_den). Colour by two methods: `retone` = `rules/tokens15.retone15`, the
rulebook's own repaint; `lab` = an additive CIE Lab shift with a plain G/R pale test (a different colour
model, and it leaves faint ghosts of the old lines). The repaint leaves alone what is not skin: hair
(the tool's hair mask; shaded blonde hair passes a plain skin test) and, 60 px or more from every
garment, anything that reads pale by the G/R test (hair, straps, soles, own-colour details: the art is
tan there and stays tan). `--repainted C2 B2` tests a pair repainted by someone else (here the reviewer's
`review/frk_tool/rp*`), with margin truth only (TEE ≥ 30 px under the tee, TAN ≥ 45 px from any
garment); `--ramp-map DIN.npy W` adds that repainter's own tan-line distance map: its ramp (0 ≤ d < W)
is then not TEE truth, and the tool's TEE border must lie at the ramp's midpoint d = W/2 (mean shift
≤ max(2, W/10) px). The reviewer's repaint ramps 40 px from every pixel its own G/R test calls tan,
the areolae and the armpit shading included, so the tan rings it paints there are TAN, not errors.

Truth comes from the painted e_target, never from the tool: deep tee skin must be zone TEE, far tan skin
TAN, the PALE_R band DENIM (each ≥ 0.98); the tool's TEE and DENIM borders must lie on the painted 50 %
lines (mean shift ≤ 2 px); the noise-free map under the tee stays at the under-tee level (0.90-1.10 of
the clean run) and beyond every ramp it is unchanged (0.95-1.05); and the repainted run passes
`acceptance15`. Results in `demo/repaint/` (`<view>_<tag>_repaint_check.json`, sheets: clean bare |
repainted bare | tool zones | painted truth):

| view | repaint | TEE / TAN / DENIM truth | border shift tee / denim (px) | map tee / tan | levels tee / denim / tan | acceptance | result |
|---|---|---|---|---|---|---|---|
| front | lab, MED e 0.40 | 1.000 / 1.000 / 1.000 | 1.47 / 0.17 | 1.005 / 1.000 | 0.66 / 0.35 / 1.05 | 39/39 | ok |
| front | retone, MED e 0.30 | 1.000 / 1.000 / 0.999 | 1.03 / 0.12 | 1.010 / 1.002 | 0.65 / 0.42 / 1.06 | 39/39 | ok |
| front | retone, MED e 0.40 | 1.000 / 1.000 / 0.999 | 1.20 / 0.12 | 1.010 / 1.002 | 0.70 / 0.42 / 1.06 | 39/39 | ok |
| front | retone, MED e 0.40, R/W 40 (G3 a) | 1.000 / 0.999 / 0.999 | 0.92 / 0.12 | 1.015 / 1.002 | 0.69 / 0.42 / 1.06 | 39/39 | ok |
| front | retone, MED e 0.50 | 1.000 / 1.000 / 0.999 | 1.09 / 0.12 | 1.010 / 1.002 | 0.76 / 0.42 / 1.06 | 39/39 | ok |
| front | retone, MED e 0.65 | 1.000 / 0.999 / 0.999 | 1.48 / 0.12 | 1.011 / 1.002 | 0.84 / 0.42 / 1.06 | 39/39 | ok |
| back | lab, MED e 0.40 | 1.000 / 0.990 / 1.000 | 0.51 / 1.54 | 1.001 / 0.999 | 0.69 / 0.54 / 0.94 | 53/53 | ok |
| back | retone, MED e 0.30 | 1.000 / 1.000 / 1.000 | 0.57 / 0.06 | 1.005 / 0.999 | 0.66 / 0.54 / 0.97 | 53/53 | ok |
| back | retone, MED e 0.40 | 1.000 / 1.000 / 1.000 | 0.64 / 0.06 | 1.004 / 0.999 | 0.72 / 0.54 / 0.97 | 53/53 | ok |
| back | retone, MED e 0.50 | 1.000 / 1.000 / 1.000 | 0.79 / 0.06 | 1.004 / 0.999 | 0.77 / 0.54 / 0.97 | 53/53 | ok |
| back | retone, MED e 0.65 | 1.000 / 0.999 / 1.000 | 0.93 / 0.06 | 1.003 / 0.999 | 0.84 / 0.54 / 0.97 | 53/53 | ok |
| herleft | lab, MED e 0.40 | 1.000 / 0.996 / 0.987 | 1.28 / 0.57 | 1.001 / 1.000 | 0.69 / 0.46 / 1.08 | 52/52 | ok |
| herleft | retone, MED e 0.40 | 1.000 / 0.997 / 0.987 | 1.28 / 0.41 | 1.006 / 1.000 | 0.74 / 0.53 / 1.08 | 52/52 | ok |
| herright | lab, MED e 0.40 | 1.000 / 0.996 / 0.996 | 1.34 / 0.40 | 0.999 / 1.000 | 0.69 / 0.46 / 1.08 | 52/52 | ok |
| herright | retone, MED e 0.30 | 1.000 / 0.997 / 0.996 | 1.09 / 0.22 | 1.007 / 1.000 | 0.68 / 0.53 / 1.08 | 52/52 | ok |
| herright | retone, MED e 0.40 | 1.000 / 0.997 / 0.996 | 1.23 / 0.22 | 1.006 / 1.000 | 0.74 / 0.53 / 1.08 | 52/52 | ok |
| front | review rp (independent Lab, ramp W 40) | 1.000 / 0.999 / 1.000 | 1.49 (vs ramp midpoint) / – | 1.007 / 1.000 | 0.65 / 0.56 / 1.04 | 39/39 | ok |
| front | review rp2 (independent Lab, ramp W 40) | 1.000 / 0.999 / 1.000 | 1.02 (vs ramp midpoint) / – | 1.007 / 1.000 | 0.46 / 0.56 / 1.04 | 39/39 | ok |
| front | review rp3 (independent Lab, ramp W 40) | 1.000 / 0.999 / 1.000 | 1.43 (vs ramp midpoint) / – | 1.008 / 1.000 | 0.60 / 0.56 / 1.04 | 39/39 | ok |
| back | review rp (independent Lab, ramp W 40) | 1.000 / 0.999 / 1.000 | 1.99 (vs ramp midpoint) / – | 0.999 / 0.999 | 0.59 / 0.50 / 0.94 | 53/53 | ok |
| herleft | review rp (independent Lab, ramp W 40) | 1.000 / 0.995 / 1.000 | 2.94 (vs ramp midpoint) / – | 1.016 / 1.000 | 0.65 / 0.56 / 1.08 | 52/52 | ok |

All 21 pass. The MED e 0.30-0.65 rows bracket the rulebook's e 0.4 (r1 tool review: an independent,
darker MED repaint collapsed the front TEE zone); the R/W 40 row is G3 (a), run with `--w-crop 40`. The review rows use margin
truth and the reviewer's own ramp map (`--ramp-map <view>_rp_din.npy 40`): without it their TEE truth
included that repaint's 40 px ramp, which no tool could call TEE. 'map tee / tan' is the noise-free
map on the repainted pair over the clean run's; 'levels' are the tan levels e the tool measured on the
repainted pair (TEE / DENIM / TAN; the tee level follows the painted MED e, the reviewer's paler). The sweep ran
before the last acceptance change (profile limits, hem-band reference); `work15/r1/rp_acc_recheck.py`
re-ran `acceptance15` with the final code on all 21 repainted pairs: every one still passes
(`work15/r1/rp_acc_recheck.txt`; sweep scripts `work15/r1/rp_final.sh`, `rp_extra.sh`, table from
`repaint_table.py`).

## Demo (`demo/`, `python3 make_demos15.py`)

Settings: the RULES_V15 rev 2 run, `--hand-factor 1.4` (G4 (c)) and W_crop 80 (G3 (b)). Inputs: the
latest v14 clean images, snapshotted in `demo/in/` (`manifest.json` has each source path, time and
sha256):

| view | clean images used |
|---|---|
| front | `fix14/front/repose2/freck/{clothed,bare}_clean.png` |
| back | `fix14/back/stages2/C_t06g.png`, `B_t06g.png` (the clean pair of the v14 final C_t07 / B_t07; r1: the first demo used the older back/work pair) |
| herleft | `fix14/herleft/{clothed,bare}_clean_v14.png` |
| herright | `fix14/herright/{clothed,bare}_clean_v14.png` (the mirror rebuild of herleft) |

Files: `demo/<view>_{clothed,bare}_v15demo.png`; `<view>_dots.json`, `_layer.npz`, `_map.npy`,
`_stats.json` (stats, per-zone densities, every check); `<view>_density.png` (the map, contours every
10); `densities.json`, `crossview.json`, `acceptance_summary.json`; `crops/<view>_<crop>_{1x,3x}.png`
(comic at the same scale | v15 clothed | v15 bare | v14 clean bare) and `crops/<view>_hand_<arm>_*.png`
(each hand: v15 bare | clean bare); `repaint/` (the repaint tests).

Comic crops: back butt + thigh backs (dbcb6747 ×0.621), herleft / herright butt (3401617f ×0.63,
mirrored for herright), front arm (9a2d88df ×0.80), front and herleft thigh front and front shin
(6df88b20 ×1.31).

**Result: every check passes.**

| view | checks | failed |
|---|---|---|
| front | 39 | 0 |
| back | 53 | 0 |
| herleft | 52 | 0 |
| herright | 52 | 0 |
| crossview | 81 | 0 |

Cross-view: the zone pairs fall in 0.77-1.26 (noise-free maps), drawn / map pairs 0.90-1.08; patch
core back vs profiles 0.995, thigh-back regions 0.90-0.98; herright vs herleft noise-free zone ratio
1.00-1.01 (corr 1.00), drawn / map 0.92-1.06, noisy maps median 0.98, corr 0.94.

**Butt patch** (map / drawn per 50² / visible at 1x, bare):

| region | back | herleft | herright |
|---|---|---|---|
| patch core (tanned lower buttock) | 80.8 / 79.5 / 35.2 | 76.4 / 75.6 / 29.3 | 74.9 / 71.9 / 27.2 |
| thigh back, top (t 0-0.2) | 76.3 / 77.0 / 32.8 | 63.5 / 69.4 / 25.1 | 68.2 / 62.8 / 26.8 |
| thigh back, mid (t 0.5-0.65) | 16.3 / 14.0 / 8.1 | 20.2 / 25.8 / 16.7 | 17.5 / 25.8 / 13.6 |
| thigh back, low (t 0.75-0.95) | 14.6 / 17.1 / 8.6 | 16.3 / 22.1 / 8.8 | 16.1 / 25.1 / 11.8 |

The profiles' mid and low thigh-back regions are small (1650-1700 px, 11-13 expected dots), so ±50 %
there is one-draw noise; their zones as a whole are at 0.98-1.02 of the map.
The comic (v14b calibration) has the crescent at 31-37 visible and the side-back tan at 15. Patch near
the outline (drawn / map within 30 px of the silhouette): back 0.98, herleft 0.98, herright 0.99 (r1
review: 0.64); all TAN skin in that strip 0.97 / 1.00 / 0.99. Inside it the first 10 px next to the
outline carry no patch map (the rim and ink), 10-20 px are drawn at 0.61-0.86 of the map and 20-30 px at
1.08-1.19 (`work15/r1/outline_strip.py`). Above the gluteal fold (r1 review: a 30-40 px empty area in
herleft) the map is no longer empty: 24 dots are expected within 30 px above the fold in herleft; the
demo draws 13 there, and 30 against 21 on herright's identical map, so what is left is one-draw noise
of a small region (`work15/r1/fold_bands.py`).

Patch texture (`work15/r1/patch_texture.py`, r1 review: "even stipple", Clark-Evans R 1.11-1.14,
variance / mean 0.76, map at the 100 cap): the back core's 25 px cell counts now have variance / mean
0.97 (Poisson-like; the profiles' cores hold only 2 such cells); the Clark-Evans R of the drawn core
dots is back 1.14, herleft 1.03, herright 1.11, inside the comic crescent's own 0.96-1.33 at turnaround
scale (the minimum separation keeps neighbours from stacking, so R stays a little above 1); the map in
the patch reaches p99 93.5-98.6 and max 97.2-99.7 under the soft cap, with no flat 100 plateau.

**Scatter: map / drawn per 50², by zone** (TAN skin unless marked):

| zone | front | back | herleft | herright |
|---|---|---|---|---|
| thigh front (A) | 25.8 / 26.1 | – | 21.5 / 22.3 | 21.3 / 21.4 |
| thigh back (P), patch zone | – | 62.0 / 61.5 | 60.5 / 59.7 | 62.1 / 61.0 |
| thigh outer (Lat) | 22.5 / 23.2 | 19.0 / 17.6 | 21.4 / 20.6 | 20.9 / 21.3 |
| thigh inner (Med) | 16.4 / 16.5 | 12.7 / 12.3 | – | – |
| forearm back / outer | – | 25.4 / 25.6 | 25.9 / 26.2 | 23.5 / 24.7 |
| forearm front (A) | 15.6 / 15.4 | – | – | – |
| backs of the hands (hand factor 1.4) | 18.5 / 18.8 | 19.4 / 20.5 | 19.9 / 20.9 | 18.6 / 17.9 |
| upper arm back / outer | 12.7 / 12.8 | 21.2 / 21.6 | 19.1 / 19.2 | 17.9 / 17.9 |
| upper arm front (A) | 12.2 / 11.5 | – | – | – |
| knee | 22.2 / 21.3 | 10.1 / 9.8 | 18.2 / 18.3 | 18.4 / 19.6 |
| shin (A) | 21.3 / 21.8 | – | 19.0 / 19.7 | 19.1 / 19.1 |
| calf / shank sides | 18.9-19.3 / 18.8-20.7 | 14.9-16.2 / 14.3-15.6 | 13.9-17.6 / 13.1-17.6 | 15.7-19.1 / 15.5-19.1 |
| foot top | 13.7 / 13.5 | 7.9 / 7.5 | 13.5 / 13.4 | 13.1 / 13.2 |
| lower back (torso_mid P) | – | 13.9 / 14.0 | 19.6 / 21.0 | 18.9 / 18.3 |
| flanks (torso_mid Lat) | 13.4 / 13.3 | 9.7 / 9.0 | 15.0 / 14.6 | 14.8 / 14.1 |
| midriff (torso_mid A) | 11.5 / 11.5 | – | 13.2 / 13.7 | 12.5 / 12.5 |
| V of the chest (torso_neck A) | 8.2 / 8.2 | – | – | – |
| bare lower breast | 3.5 / 3.6 | – | – | – |
| under the tee: shoulders | 5.8 / 6.1 | 6.2 / 5.5 | 6.2 / 6.6 | 6.7 / 6.6 |
| under the tee: chest, neck, upper back | 1.8-2.7 / 1.2-2.3 | 3.7-4.9 / 3.8-5.6 | 1.8-2.4 / 1.0-3.0 | 1.8-2.3 / 1.2-1.6 |

The densest scatter zone over the patch is about 1/3 in every view (L6). The full table is in
`demo/densities.json`. The hands are below 1.4 L (24) because a hand is thin: most of it lies within
25 px of an outline, where the outline cap holds the field at the value inside.

## Known limits

- The comic close-ups of the arm, the thigh front and the shin (9a2d88df, 6df88b20) show no freckles at
  their scale. The scatter level there (1/3 of the patch) comes from L6, not from a comic measurement.
  The crops put the two side by side. Their comic scales (0.80, 1.31) are approximate.
- The front legs follow the rulebook's zone values (thigh fronts 27, knees and shins 22 = 1.3 L, sides 20,
  inner 8; RULES_V15 6.4). The r1 realism review found them "speckled almost evenly" and suggested knees / shins
  0.9-1.0 × L; that would break L6's order (shins above the lower back, flanks and midriff) unless those
  zones drop too, so it is a lead decision, not a tool change. The map already varies ±30 % at 50 px.
- The profiles' patch core map is 75-76 against 81 on the back (accepted 72-92): more of the profile
  patch lies within 25 px of the rear outline, where the outline cap holds it. Next to the outline the
  first 10-20 px are lighter and the next 10 px a little heavier (the mass of the undrawable rim moved
  inward), but the 30 px strip as a whole is at its map.
- The repaint test's `lab` method leaves faint ghosts of the old tan lines; the tool still finds the
  painted lines (it is a stress test). A MED painted darker than RULES_V15's (e 0.4) brings the tee level
  close to the tan level; see the e 0.5 and e 0.65 rows of the repaint table.
- The drawn-profile checks are one-draw statistics on clustered dots. Their limits sit above the
  largest \|z\| of 80 clean draws (none fails; of order 1 % false alarm per full run), and the mutation
  tests above are caught; a gap smaller than about 30 % of a band in the small profile patch can pass.
  Tighter limits catch smaller gaps but fail clean draws (the first r1 limits failed 3 of 67).
- Herright vs herleft drawn / map per zone: 0.92-1.06 (the zone balance); small regions inside a zone
  (the profiles' mid and low thigh backs, 11-13 expected dots) still vary by ±50 % from draw to draw.
- herleft's visible dot size (d median 2.76 px at 1x) is close to the 2.8 limit: in its dense core more
  neighbours merge into one detected blob (back and herright 2.26).

## Files

| file | what |
|---|---|
| `freckles15.py` | the tool (CLI and library) |
| `make_views15.py` → `maps/*.json`, `maps/*_sil.png` | the view files and silhouette references |
| `check_repaint15.py` | the independent tan-repaint test (uses `../rules/tokens15.py`) |
| `make_demos15.py` → `demo/` | the demo |
| `write_calibration15.py` → `calibration.json` | parameters, targets, guards, expected checks, demo and repaint measurements; `freckles15` reads `tool_params` back only if `tool_version` is "15" |
| `calibration.md` | how the numbers were set |
| `legacy_v14/` | the v14b tool, docs and calibration, for reference |
| `work15/` | working files; `work15/r1/` the r1 fix round (quick runs, mutation, misuse, phi calibration, outline and texture measurements); `work15/r1_before/` the tool before r1 |
| `READY` | written only when every check passes |

## Change log

**r1 (fix round after the two v15 reviews), against the first v15:**

- Patch ramp: the butt patch is multiplied by the shorts ramp g(d_den, 12) before the soft maximum (T1).
- Acceptance: the ramp checks now include the patch (group `denim`) and the patch alone (`denim_patch`);
  new `drawn_profile_*` checks on the drawn dots; a fixed list of checks per view, a missing check fails;
  new `zone_drawn_vs_map`, `spots_covered`, `spots_faint`, `input_clean`, `view_match`; `patch_inhom_nn`
  limit 0.85-1.30 (the comic's own R).
- Input guards: clean-input and view guards; exit 2; `--force-input`.
- Zones: covered and tan levels measured first (no first-pass threshold: a repainted MED tee read e
  0.64-0.76 and fell through the old 0.6); blue above `y_tee_split` is the tee's shading.
- Field: per-zone balance on the drawn dots (zones, patch zones, the outline strip); edge-corrected map
  and child re-draw; patch patchiness and the soft cap; no-dot fades (head 25 px); hand factor (G4);
  W_crop 80 (G3 (b), T3) with `--w-crop`; no moles under the denim (T2).
- Herright: own noise seed (T5); crossview compares noise-free maps, drawn ratios, patch regions and tee
  zones, and checks `same_settings`.
- Tidy: thin-line specks, leftover clumps dropped.
- Balance also on whole zones, and once more after the tidy (repaint tests: small zones such as a foot
  came out 0.73-1.28 of their map).
- Zones: a tanned island inside covered skin is OTHER only at the areolae; hidden islands take the
  class around them, visible ones stay TAN.
- Tee guard: a dusting must be clustered (a `retone15` repaint leaves scattered specks).
- Drawn-profile limits 4.0 / 3.75 / 3.5 and a negative-binomial 0.1 % hem-band test against the
  higher of the 6-20 px level and all clothed skin (the first r1 limits failed 3 of 67 clean draws;
  these fail none of 80 and still catch every mutation; calibration.md §8).
- `unrender` byte-exact; one definition; README commands fixed (full paths, `F.load_view`).
- Repaint test rewritten: independent of the tool's zones, rulebook edges, two colour models, truth
  checks, reviewer repaints (with the repainter's own ramp map); pale-reading pixels far from every
  garment (hair, straps, soles) are not repainted.
- Demo: back inputs are now the clean pair of the v14 final; hand crops; settings recorded.

v15 against v14b: the patch moved to the tanned lower buttock (L1) at the calibrated crescent density
(L6); one field per view from the J4.3 zone map; everything read from the images; new checks for ramps,
rows and clumps, zero zones, byte identity and one-layer exactness; no erase in `apply`.
