# freckles15 calibration

This file explains how the v15 numbers were set. The source of truth is `calibration.json`, written by
`write_calibration15.py`. It holds:
- every tool parameter (`tool_params` = `CAL`, `v15_params`, `factors_tan`, `factors_tee`, the sampling
  styles, `spot_params`, `tan_anchors`);
- the acceptance limits;
- the v15 targets;
- the demo measurements (`demo`) and the repaint test (`repaint_test`);
- the v14b comic measurements this all rests on (`scale`, `comic_measurements`, `face_reference`, `v14b`).

`freckles15` reads `tool_params` back only when `tool_version` is "15". The file holds `CAL` exactly,
so reading it changes nothing (checked: byte-identical output with and without it).

**Density unit.** A map stores *expected* dots per 50×50 px of the field, before clothing, lines or
hair hide any, at turnaround scale (about 2300 px from crown to sole). "Visible at 1x" is what the v14b
detector finds in the render: `detect_dots(img, mask, min_contrast=8, max_d=6)`. In the dense patch
it sees about 0.40 of the map as separate dots, because neighbours merge and the faintest specks drop
out. In sparse areas it sees about 0.5-0.75.

## 1. Scale: comic to turnaround (v14b, unchanged)

| source | factor | landmark |
|---|---|---|
| dbcb6747 (rear close-up, both cheeks) | **0.621** | hip width 825 px vs 512 px on the back view; one cheek 412 vs 256 px |
| page p1 9a2d88df, rear panel | 0.4012 (0.621 / 1.548) | dbcb6747 is a crop of this panel |
| 3401617f (side-back close-up) | **0.63** | thigh depth below the buttock, about 440 vs 280 px |
| eb06e4b5 (rear from below) | 0.98 | hip width; little dot detail, cross-check only |
| 9a2d88df, standing figure (demo arm crop) | 0.80 | navel gem to shorts button, 253 vs 202 px on the front view; approximate, because the comic torso is drawn longer |
| 6df88b20, bike panel (demo thigh-front and shin crops) | 1.31 | navel gem to shorts button, 154 vs 202 px; approximate |

## 2. What the comic shows (v14b measurements, at turnaround scale, 1x detector)

| area | visible /50² | notes |
|---|---|---|
| dbcb her-left, the dense stipple next to the shorts edge | **37.4** (p90 44, max 51) | page p1: 30.9 |
| dbcb her-left, tan below | 24.5 | page p1: 23.4 |
| 3401 side-back, tan | 15.3 (p90 36, max 42) | |
| arm, thigh front, shin (9a2d88df, 6df88b20, 12798f63, 34f934ad, e0ecdde0) | none visible at their scale | see section 7 |

- **Dots.** Visible diameter median 2.0-2.3 px at 1x; the true diameter is about 1.6 px. The contrast
  spread is wide: a few dark cores, mostly mid-brown, and many faint specks (tones 0.22 / 0.40 /
  0.38). On tan the contrast is about 0.75-0.82 of the contrast on pale.
- **Clumping.** Poisson-like to slightly clumped (inhomogeneous NN index about 1.0).

The v14b render verification put the crescent at map 78-85 for 31-35 visible at 1x. That map level
is the v15 patch target (L6).

## 3. v15 targets and parameters (DECISIONS L1, L2, L5, L6; RULES_J J4.1-J4.4; RULES_V15 rev 2)

**The butt patch (L1, L6).**
- **Where and how dense.** The patch sits on the TANNED lower buttock below the pale strip, at the
  crescent density: map 78-85, target 81 (`patch_target`).
  - The plateau `butt_peak` is 96 (92 in the first v15, before the patch ramp T1 thinned the patch at
    the line), so the core mean comes out at 75-81. The core is where the patch is ≥ 85% of its plateau;
    the mean includes the 85-100% shoulder, the cleft and fold factors and the outline cap.
  - Demo: back 80.8, herleft 76.4, herright 74.9 (more of the profile patch lies within 25 px of the rear
    outline, where the outline cap holds it).
- **Down the thigh.** It carries down the backs of the thighs and fades to 0 at t = 0.55
  (`patch_fade_t`), where t runs from 0 at the fold to 1 at the knee. At mid-thigh only the scatter is
  left (demo: mid-thigh map / scatter = 1.00).
- **By surface direction.** Weight 1 within 30° of straight back. At the outer side it falls to 0.30
  (the comic side-back panel: about 22-28 map), reaching 0 at 135°. At the inner side it falls to
  0.35 (lighter toward the inner thigh), reaching 0 at 125°.
- **At the shorts line (T1).** The patch is multiplied by the same crisp ramp as the scatter, g(d, 12)
  (L6: W 7-14; J4.3 ramp anchored at the tan line's 50% point), before the soft maximum with the
  scatter. The drawn dots thin over the first 12 px too (`drawn_profile_denim_patch`).
- **Texture.** Extra patchiness ±30% at about 26 px (`patch_noise_amp`, `patch_noise_scale`), weighted
  by the patch share, on top of the body patchiness. Back core on the demo: variance / mean of 25 px cell
  counts 0.97 (the first v15: 0.76, an even stipple); Clark-Evans R 1.03-1.14 over the three patch views,
  inside the comic crescent's 0.96-1.33. The comic does not show a clumpier crescent, so the amplitude
  was not raised further.
- **Cleft and crotch.** The inner third toward the cleft is ×0.35: the factor starts 30 px from the
  cleft line and reaches full at 110 px. The last 20 px at each crotch end are 0, with a 16 px fade.
- **Fold crease.** 0 within 3 px and ×0.5 within 10 px. The fold is found in the bare image's ink
  inside the view's `fold_zone`.

**Covered skin under the denim (L1, L2, J4.3; RULES_V15 T2).**
- Per buttock: 1-2 faint spots (d 3-4 px, contrast 0.10-0.15). Front hip and groin: 0-1 faint spot.
- **No moles** (`mole_p` 0): L1 allows "at most one or two faint spots"; a dark 3-5 px mole is not faint.
- Every spot is ≥ 15 px from the cleft, a hem, a tan line and ink, and ≥ 40 px from other spots.
- One seed (15777) gives every site; each view shows the sites it can see. They are not mirrored
  (herright shares the back view's cheek_R sites).
- Spots go only on skin that the clothed image hides. Demo: back 2 + 2, herleft 2, herright 2, front 0;
  contrast 0.103-0.141.

**The body scatter (L5, L6, J4.3).**
- `L` = 81 / 3 / 1.6 = 16.9 map, so the densest scatter zone (factor 1.6) is 1/3 of the patch.
- The zone factors × L, per segment and surface direction (A anterior, P posterior, Lat, Med), follow
  L6's order: forearms ≈ fronts of the thighs > upper arms below the sleeve > shins > lower back >
  flanks > midriff.

| segment | TAN skin A / P / Lat / Med | under the tee A / P / Lat / Med |
|---|---|---|
| forearm | 1.0 / 1.6 / 1.6 / 0.5 | 0.4 / 0.4 / 0.4 / 0.2 |
| upper arm | 0.6 / 1.4 / 1.4 / 0.5 | 0.3 / 0.4 / 0.4 / 0.15 |
| shoulder | 0.6 / 1.4 / 1.4 / 0.5 | 0.4 / 0.4 / 0.4 / 0.2 |
| neck band (V of the chest, nape) | 0.9 / 0.3 / 0.9 / 0.9 | 0.15 / 0.25 / 0.15 / 0.15 |
| bare lower breast | 0.4 / 1.25 / 0.7 / 0.7 | 0.15 / 0.25 / 0.05 / 0.05 |
| midriff, lower back, flanks | 0.7 / 1.25 / 1.0 / 1.0 | 0.15 / 0.25 / 0.05 / 0.05 |
| pelvis (outer hip below the cuff) | 0.7 / 1.25 / 1.2 / 1.2 | 0.15 / 0.25 / 0.05 / 0.05 |
| thigh | 1.6 / 1.0 / 1.2 / 0.5 | – |
| knee | 1.3 / 0.35 / 1.1 / 0.9 | – |
| shank | 1.3 / 0.9 / 1.1 / 0.9 | – |
| foot (top) | 1.3 / 0.4 / 1.0 / 1.0 | – |
| hand (backs, fingers) | `hand_factor` (G4): code default 0 = (a); the rulebook run 1.4 = (c); 0.6 = (b) | 0 |

The factors are blended within each surface (σ 14 px) and across ink-free seams (σ 20 px), so no
part border shows as a density edge. The hand factor is blended across the wrist. Palms stay 0: a
PALM/SOLE pixel reads as untanned and the zones leave it out (on the v14 inputs the palms are not yet
PALM-toned; they read as tan skin of the hand).

**Other modifiers.**
- The lower back under the hair tips is ×0.5, fading in over 35 px.
- Patchiness: 0.30 at 50 px plus 0.10 at 20 px (J4.1: ±30% at about 40-60 px), plus the patch term above.
- Outline cap: within 25 px of a silhouette, no denser than the face-on value inside, with dots
  flattened along the outline.
- No-dot polygons are not density edges: the field fades in over 25 px below the head rectangle and
  8 px around the areolae and the navel.
- Cap: a **soft** cap D / (1 + (D / 100)^8)^(1/8) (`soft_cap_k` 8): unchanged up to about 80, never a
  flat 100 plateau where the noise peaks (r1 realism: the patch hit a hard 100 cap).

**Ramps (J4.3 g(d)).**
- Shorts: crisp, W 12. Strap marks get the same crisp ramp. The patch too (T1).
- T-shirt: soft, ramping to the under-tee value, not to 0. W is 25 at the sleeve and the neckline and
  **80 at the crop hem** (`W_crop`; G3 default (b), RULES_V15 T3; `--w-crop 40` gives (a)). Every
  acceptance test of the tee ramp uses each pixel's own W (r1: one median W mixed 25 and 80).

The demo measures at the line, at W/2 and beyond the ramp:
- at W/2, 0.505-0.512 of the beyond-ramp level (denim, patch included) and 0.47-0.50 (tee), against
  g = 0.5;
- within 2 px of the line, 0.11-0.14;
- beyond the ramp, flat: band ratio 0.86-1.03.

## 4. Dot style (v14b `CAL`, unchanged)

| parameter | value |
|---|---|
| size | lognormal, median 2.05 px, σ_log 0.28, clipped to 1.25-3.6 px; +10% where dense; faint specks ×0.82 |
| tone | dark / typical / faint 0.22 / 0.40 / 0.38 (patch), 0.14 / 0.46 / 0.40 (scatter) |
| colour | multipliers at full coverage: dark (0.745, 0.669, 0.622), typical (0.867, 0.826, 0.802), faint (0.937, 0.918, 0.904) |
| colour on tan | tan_strength 0.9 |
| patch stipple (`PATCH_SAMPLE`) | loose share 0.35 → 0.80 toward the densest map (ref 110); Thomas clusters of 3.2 dots, spread 1.8-4.2 px |
| scatter (`SCATTER_SAMPLE`) | loose share 0.12 → 0.62 over map 10-40; clusters of 3-6 dots, spread 2.2-3.8 px (J4.1: below map 15, loose clusters 8-15 px across) |
| separation | min_sep_factor 0.85: dots touch, never stack |
| clearance | 2 px from ink, hair and every non-skin pixel; a dot is dropped whole, never clipped |
| hem slivers | a dot a hem would cut to a sliver, or a thin clothed-only line to a single hard pixel, moves fully under the garment or fully clear of it, or goes |

Demo results:
- visible d median 2.26-2.76 px (limit 1.6-2.8);
- patch inhomogeneous NN index 1.07-1.17 (limit 0.85-1.30);
- no isolated one-pixel specks, in either image.

## 5. Tan level, zones, guards and the repaint

**Tan level.** Each skin colour is fitted to PALE(t)^(1-e) · TAN(t)^e per channel. P and T are
interpolated in log space between lit and shaded anchors, measured on the v14 art:
- TAN: lit (226,160,135), shaded (180,111,87);
- PALE: lit (241,209,178), shaded (185,150,119).

e is shading-invariant: the v14 pale reads 0.1-0.25, TAN about 1. The v15 tokens read differently with
these anchors: PALE_R 0.35-0.54 and MED 0.65-0.77 (measured on the repaint tests), so no fixed
threshold can work.

**Zones (r1: no first-pass threshold).**
- Levels first: the covered level of each garment = the median e of the skin it hides at least 20 px
  inside its edge (10 / 5 px for thin garments); the tan level = the median e of uncovered skin at least
  30 px from any garment. Garment by colour in the clothed image: blue below `y_tee_split` = denim;
  white, red or blue-grey (the tee's own shading) above it = tee; under the flip-flops = other.
- Per garment the threshold is the midpoint between its level and the tan level: the tan line's 50%
  point, where the ramps are anchored. Demo levels: tee 0.11-0.20, denim 0.12-0.26, tan 0.94-1.08.
- Untanned areas take the garment they touch (≤ 45 px). A tanned island enclosed by covered skin is
  OTHER at the areola polygons, the class around it where the clothed image hides it (a misread shaded
  strip), and TAN where the clothed image shows it (a strip of tan ramp between a garment and ink).

**Input guards** (`GUARD15`; `apply` exits 2, nothing written). Freckle-like dots (contrast ≥ 10,
d ≤ 4.5 px) on visible skin ≥ 5 px from any line, head excluded:

| where | refused when | clean v14 inputs | refused cases |
|---|---|---|---|
| under the shorts | > 10 dots | 0-1 | v14b finals: back 606, herleft 83 |
| tanned skin | > 2.0 / 50² | 0.10-0.26 | a v15 output fed in again: 8.8-11.8 |
| under the tee | ≥ 8 dots, > 0.3 / 50² and ≥ 6 within 40 px of one dot; or > 1.5 / 50² | 0-0.11 | front v14b shoulder dusting: 0.57, 12 dots, 11 within 40 px |

A `tokens15.retone15` repaint leaves a few dot-like specks along old lines and at the areola (herright:
0.76 / 50², 8 dots, at most 3 within 40 px); the cluster condition lets it through.

The view guard compares the bare image's silhouette (1/8 scale) with `maps/<view>_sil.png`: own IoU
≥ 0.85 and ≥ 0.10 above any other same-size view. Measured: own 0.96-1.00 (v12-v14 art), the mirror
view 0.59-0.60, back vs a profile 0.46-0.47.

**Repaint test** (`check_repaint15.py`; README "Repaint test"). The test repaints each demo pair from
the garment geometry and the rulebook's edge table, independently of the tool's zones, with two colour
models (`tokens15.retone15`, and an additive Lab shift), and checks the tool against the painted truth.
It also runs the reviewer's independent soft-edged repaints (`review/frk_tool/rp*`) with margin truth
and that repaint's own ramp map.

Limits (`check_repaint15.LIM`): deep TEE, far TAN and the PALE_R band each ≥ 0.98 of their truth
pixels; the tool's TEE and DENIM borders within a mean 2 px of the painted 50 % lines (for the
reviewer's 40 px ramps: within max(2, W/10) = 4 px of the ramp midpoint); the noise-free map under the tee 0.90-1.10 of the clean run and
beyond every ramp 0.95-1.05; the repainted run passes `acceptance15`. Result: 21 of 21 pass (README
table): truth 0.987-1.000, border shifts 0.06-1.54 px for the painted pairs and 1.02-2.94 px from the
reviewer's ramp midpoint, map under the tee 0.999-1.016, MED painted at e 0.30, 0.40, 0.50 and 0.65 and
R/W 40 (G3 (a)).

How the r1 round changed the test, each from a failing case:
- The reviewer's repaints ramp 40 px from every pixel their own G/R test calls tan, the areolae and the
  armpit shading included. Their TEE truth therefore contained that 40 px ramp; with `--ramp-map` the
  ramp is not TEE truth and the tool's border is checked against the ramp's midpoint instead.
- The test's own repaint turned shaded blonde hair and pale details far from every garment tan (they
  pass a plain skin test). Pixels that read pale by the G/R test 60 px or more from every garment are
  left alone (`pale_far_px_left_alone` in each result). Excluding the tool's hair mask instead was
  tried and reverted: it also removed pale skin wedges next to the hair.
- The back e 0.50 repaint left shaded strips inside the tee that read as tanned islands; they are now
  zoned by the island rule (README "Zones").
- A `retone15` repaint leaves a few specks along old lines and an areola disc; the tee guard's cluster
  condition lets the specks through (above), and the areola stays OTHER.

## 6. Acceptance limits (`ACCEPT15`) and why

Every view has a fixed list of checks (`EXPECTED15`: front 39, back 53, herleft and herright 52); a check
that cannot be evaluated fails ("must be evaluated").

| check | limit | why |
|---|---|---|
| patch_core_map | 72-92 | target 78-85; slack for the plateau-vs-core shape and noise |
| patch_core_visible | 15-45 /50² at 1x | comic tan-side 15-25, the crescent 31-37, max about 50 |
| patch_mid_thigh_over_scatter | 0.75-1.45 | faded to the scatter level by mid-thigh |
| scatter_over_patch | 0.25-0.42 | L6: about 1/3 |
| zone_order | non-increasing, 5% | L6 order (pure regions: one dominant facing, away from ramps, hair and outline) |
| tee_level_xL | ≤ 0.54 | under the tee ≤ 0.4 L, plus noise |
| tee_ramp_floor | 0.65-1.45 | the tee ramp ends at the under-tee value, not at 0 |
| ramp_half / ramp_at_line | 0.3-0.7 / ≤ 0.22 | the J4.3 ramp: g(W/2) = 0.5, g(0) = 0.1; per group `denim` (patch included), `denim_patch`, `tee` (each pixel at its own W) |
| beyond_ramp_band | 0.8-1.25 | no second step or band parallel to a line beyond the one ramp |
| beyond_ramp_stencil | ≤ 0.75 | the map beyond the ramp must not trace the line (about 0.64 = unrelated) |
| drawn_profile_* | per band \|z\| ≤ 4.0; ramp vs behind and behind vs further out \|z\| ≤ 3.75; both vs the map \|z\| ≤ 3.5 | the DRAWN dots per band ([0, W/2), [W/2, W), [W, W+12), [W+12, W+40), [W+40, W+90)); variance phi × mean with phi measured over 20 draws (see §8) |
| ink_band_ratio / ink_hugging | 0.8-1.25 / ≤ 1.8 | no band along ink lines |
| rows / line_clumps / isolated_specks | 0 | relative to the map, in both images |
| clothed_hem_band | ≥ 0.75 of the drawn level (the higher of 6-20 px out and all clothed skin), or n_near ≥ the 0.1 % quantile of 0.75 × expected under a negative binomial with var = `profile_phi` × mean; "too few expected" (< 15) is reported, not skipped | one draw has only 12-47 dots next to a hem, and they come in clusters (§8) |
| zone_drawn_vs_map | 0.80-1.20 per zone with ≥ 30 expected dots | the per-zone balance holds ±8%; demo 0.93-1.07 |
| dot_d_median | 1.6-2.8 px | comic 1.95-2.26 |
| patch_inhom_nn | 0.85-1.30 | the comic crescent's own Clark-Evans R at turnaround scale: 0.96-1.33 |
| spots_covered / spots_faint | per buttock ≤ 2, hip/groin ≤ 1, no moles; contrast ≤ 0.15 | L1, T2; read from the dots, so `--dots-in` is checked too |
| input_clean / view_match | the guards (§5) | a `--force-input` run cannot pass |
| crossview `same_settings` | identical tool version, `W_crop`, `hand_factor` | one set of settings for all four views |
| crossview zones / patch regions / drawn | 0.75-1.33 | the same skin zone in two views (noise-free map outside the ramps; drawn / map with ≥ 40 expected) |
| herright vs herleft | noise-free zone ratio 0.95-1.05, corr ≥ 0.98; drawn / map 0.80-1.25; noisy maps median 0.9-1.1, corr ≥ 0.75 | T5: own noise, same field |

Byte and zero checks are exact (0 px): the face, outside the supports, zero zones, one layer,
clothed/bare agreement, the fold within 3 px and the crotch ends.

## 7. Measured on the demo, and what the comic cannot set

Settings: `--hand-factor 1.4` (G4 (c)), W_crop 80 (G3 (b)). The per-zone maps and drawn densities for
all four views are in the README tables and in `demo/densities.json`:
- **Patch core:** map 80.8 (back), 76.4 / 74.9 (herleft / herright); drawn 79.5 / 75.6 / 71.9; visible
  at 1x 35.2 / 29.3 / 27.2 (comic crescent 31-37).
- **Densest scatter zone over the patch:** 0.31-0.34. The forearm backs are 25 and the thigh fronts
  26 (front view).
- **Hands:** map 18.5-19.9 (1.1-1.2 L): a hand is thin, so most of it lies within 25 px of an outline
  where the outline cap holds the field at the value inside.
- **Under the tee:** 1.8-6.7 (chest and neck 1.8-3.7, shoulders 5.8-6.7).
- **Dots:** visible d median 2.26-2.76 px; patch inhomogeneous NN index 1.07-1.17.

The comic close-ups that show the arm, the thigh front and the shin show no freckles at their scale
(12798f63, 34f934ad, e0ecdde0, 6df88b20, the 9a2d88df standing figure). The scatter level there comes
from L6's "1/3 of the patch", not from a comic count. The demo crops set the comic beside the render
at the same scale so the look can be judged.

## 8. r1: how the new numbers were set

- **Balance** (`balance_tol` 0.08, `balance_min_exp` 12). Cells: (zone key, body part, the 30 px strip
  along the silhouette, the patch core); then the whole zone keys; then once more after the tidy. Set
  from the r1 review (herright's forearm and shin drawn at 0.73-0.77 of the map herleft drew at ~1.0;
  an empty strip along the profile butt outline) and the repaint tests (a foot split into four small
  cells came out 0.73-1.28; herleft's core 0.81 inside a zone at 0.97). Demo: every zone 0.93-1.07,
  the outline strip 0.97-1.00 (patch alone 0.98-0.99), the patch core 0.96-0.99.
- **Edge correction** (`edge_sigma` 5 px): the map mass that lies where no dot can be drawn is moved to
  the nearest drawable skin, so a band next to ink or the rim light is not left empty.
- **Drawn-profile overdispersion.** Band counts of the clustered sampler over 20 draws of back, herleft
  and herright: variance / mean 1.24-1.33 per band, 1.82-1.87 for the ramp-vs-behind comparison, 1.45
  against the map. Limits: `profile_phi` 1.6, `profile_phi_near` 2.2, `profile_phi_abs` 1.6, with
  \|z\| ≤ 4.0 / 3.75 / 3.5.
- **False alarms, 80 draws** (`work15/r1/draws_check.py`; results `work15/r1/phi/draws_<view>.json`):
  seed offsets 1-20 of each view on the demo inputs, final code, every check but the three detector
  checks. **None of the 80 fails.** The largest \|z\|: per band 3.58 (herright tee, offset 2; next 3.02,
  2.88), ramp vs behind 2.89, behind vs further out 2.89, against the map 3.07 / 2.66; rms 0.90-1.06 for
  the comparisons (1.45 for the per-band test, which takes the largest of five bands). Every zone drawn
  / map: 0.90-1.08. A full run has 11 drawn-profile checks (about 100 z values, many correlated); the
  limits sit 0.4-0.9 above the largest null value, which with a Gaussian tail is of order 1 % false
  alarm per four-view run.
- **Hem band over the same 80 draws:** evaluated in all 80 (6-48 dots expected next to a hem). The
  near-hem count over its expectation varies 0.31-1.81 from draw to draw (variance / mean up to 2.7 on
  the back and herleft, where few dots are involved), but pooled it is 0.94 (front 0.89, back 0.94,
  herleft 0.96, herright 1.03): there is no systematic strip along the hems, only one-draw noise. So the
  test fails a strip that is clearly empty, not an unlucky draw: the smallest margin over the 80 draws
  is herleft offset 12 (6 dots near the hems against a limit of 3). Mutation M4 (no dot within 12 px of
  any clothed hem) gives 0 dots and fails in every view.
- **What changed during r1.** The first r1 limits (\|z\| 3.5 / 3.0 / 3.25 and a Poisson 5 % hem test
  against the 6-20 px level alone) failed 3 of the 67 draws made with them: herright offset 2
  (`drawn_profile_tee`, band z 3.58), back offset 6 and herleft offset 12 (`clothed_hem_band`: 12 dots
  near the hems against 26.5 expected, 6 against 19.4; the sampler draws clusters, so a Poisson test is
  too narrow). Loosening the hem test that way let M4 pass on the back and herleft (the 12 px gap also
  empties half of the 6-20 px reference band), so the reference became the higher of that band and all
  clothed skin.
- **Mutation tests** (`work15/r1/mutate15.py`): every mutation is caught in every view (README table).
- **Guards:** measured on the clean v14 inputs, the v14b finals, a v15 output and the retone15 repaints
  (§5).
- **Soft cap** k 8: the patch map's top values stay below 100 with no flat plateau (README "Butt patch").
