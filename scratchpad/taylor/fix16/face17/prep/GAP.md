# face17 prep: quality gap v15face (r1, r2) vs v14, r1 vs r2 against the originals, maps, registration, tools

Root: /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/
(all paths below are relative to it). Images: v14 = fix14/front/{clothed,bare}_v14.png, r1 =
fix15/front_face/{clothed,bare}_v15face.png, r2 = fix15/front_face/{clothed,bare}_v15face_r2.png.
Raw numbers: prep/qgate_*.json, prep/*_gap.json, prep/regiongap_table.txt (full per-region table, 6 images).

## 1. qgate (M1c gate, tools/qgate.py = v16 qgate, ref = v14 of the same kind)

| check | v14 clothed | r1 clothed | r1 bare | r2 clothed | r2 bare | limit |
|---|---|---|---|---|---|---|
| a ink edge 10-90 % median px | 1.470 | 1.551 PASS | 1.567 PASS | 1.559 PASS | 1.586 PASS | <= ref+0.15 |
| a ink edge p75 px | 1.596 | 2.69 FAIL | 3.22 FAIL | 3.21 FAIL | 3.64 FAIL | <= ref+0.15 |
| a ink luma median | 15.7 | 27.8 FAIL | 28.4 FAIL | 27.1 FAIL | 27.9 FAIL | <= ref+8 |
| b Laplacian var (face box - wedge) | 4145.7 | 61.0 % FAIL | 59.3 % FAIL | 62.4 % FAIL | 60.2 % FAIL | >= 95 % |
| b.i content-normalised sharpness | - | 83.7 % | - | 85.8 % | - | info |
| c freckle dots (cheek band) | 83 | 75 FAIL | 75 FAIL | 82 FAIL | 82 FAIL | >= ref |
| c freckle contrast, strongest 83 | 42.64 | 22.62 FAIL | 22.62 FAIL | 24.52 FAIL | 24.52 FAIL | >= ref |
| d skin saturation | 0.4371 | +3.2 % FAIL | +2.7 % PASS | +4.3 % FAIL | +3.6 % FAIL | within 3 % |
| d iris saturation | 0.8756 | +2.1 % PASS | +2.1 % PASS | -3.0 % FAIL | -3.0 % FAIL | within 3 % |
| e changed px outside allowed_mask | 0 | 3511 FAIL | 2788 FAIL | 4239 FAIL | 3587 FAIL | 0 |

(e): v15face changed pixels outside the v16 allowed_mask: lower-left hair (562,387)-(702,473) 1813 px, collar/neck
(729..872, 444..482) about 1180 px, lower-right hair (927,434)-(1038,473) 478 px. These must go back to v14 bytes,
unless they are hair OUTLINE (the only allowed widening of the mask).
Note the sign of (d): v15 skin is MORE saturated than v14 (orange-pink), not washed out. What reads "washed out" is
grey ink, weaker freckle contrast, lower iris value (r1 0.787 vs 0.836) and missing hair/eye micro-contrast.

## 2. Per-region gap (tools/regiongap.py; regions from the region maps; clothed, bare in brackets when different)

Ink lines (edge = 10-90 % rise in px, med / p75; ink = median luma of the dark side; v14 vs r1 vs r2):
| region | v14 | r1 | r2 | gap |
|---|---|---|---|---|
| all head | 1.45/1.58, ink 14.1 | 1.51/1.62, 26.1 | 1.50/1.62, 24.4 | median width ok, ink +10..12 grey |
| eye liner | 1.43/1.59, ink 15.8 | 1.60/2.07, 23.3 | 1.60/2.18, 24.7 | soft tail (p75 +0.5..0.6) and grey |
| brows | 1.53/1.90, ink 11.4 | 1.59/2.86, 23.9 | 1.57/2.87, 23.6 | softest region (p75 +1.0), 2x greyer |
| mouth | 1.46/1.57, ink 21.1 (81 edges) | 1.46/1.59, 36.8 (32) | same as r1 | line is faint and short (35 px vs 40) |
| nose | 1.52/1.93, ink 20.7 | 1.29/1.68, 50.8 | 1.29/1.58, 50.6 | nose is a soft shade, not an ink stroke |
| skin-side outlines (jaw, face) | 1.37/1.56, 14.5 | 1.50/1.65, 16.3 | 1.50/1.68, 15.2 | close to v14 (jaw already crisp) |
| hair strands | 1.46/1.57, 14.6 (17.3) | 1.47/1.59, 28.9 (34.6) | 1.47/1.58, 26.0 (30.6) | width ok, ink 2x greyer, thin strokes |
| visor outline | 1.47/1.57, 11.7 | 1.51/1.59, 20.9 | 1.45/1.55, 14.9 | r2 visor outline is v14-dark |
| chin shadow / solids | 1.10/1.36, 8.9 | 1.52/1.64, 9.8 | 1.42/1.58, 9.7 | dark enough, edge 0.4 px softer |

Fills (HSV sat / val; Laplacian variance interior / with edges; flatness = median local std 3x3):
| region | v14 | r1 | r2 | gap |
|---|---|---|---|---|
| skin | 0.458/0.815, Lap 181/3389, flat 0.66 | 0.475/0.810, 168/1849, 0.83 | 0.472/0.808, 155/1872, 0.67 | +3.5 % sat, edges carry the lost Laplacian (55 %); r1 skin slightly grainy |
| hair | 0.262/0.871, 773/5543, flat 0.76 | 0.267/0.834, 752/3840, 1.05 | 0.259/0.851, 669/3823, 1.06 | value -4 % (darker), edges 69 %, interior mottled (1.05 vs 0.76) |
| visor | 0.758/0.746, 204/1332 | 0.784/0.710, 90/904 | 0.782/0.769, 83/816 | more saturated; flat interior (no fabric crease / sheen) |
| iris | 0.791/0.860, 2345/10743 | 0.778/0.842, 1257/3820 | 0.747/0.866, 1241/3483 | eyes 35-40 % of v14 Laplacian (soft limbal ring, star) |
| eye white | 0.012/0.934, 1531/18298 | 0.013/0.901, 964/7295 | 0.013/0.902, 856/6975 | whites 3.5 % darker and soft |
| hair rim light | L 95, sat 0.118 | L 80, sat 0.086 | L 82, sat 0.101 | the pale-blue rim is much duller (and narrower) |

Eyes: openings Laplacian 4248 (r1) / 3917 (r2) vs 10701; star 122 px vs 97; iris sat (eye box) 0.874 / 0.826 vs 0.837;
liner luma 23.6 / 24.9 vs 19.1. Per V1 the eyes are transplanted from v14 (registration in section 5).
Brows: luma 28.0 / 27.5 vs 18.2; thickness r1 ~5 px (max 7), v14 5-6, originals ~2.7 px at IOD 108 (3-4 px at
IOD 139 on 7570699c) -> both v14 and v15 brows are about 2x too heavy (V3). No notch in v14, r1 or r2 (V2).
Freckles: count 84 / 76 / 83; area mean 3.9 / 3.8 / 3.6 px; contrast mean 42.2 / 24.9 / 24.7, p90 62 / 32.5 / 32.5;
crispness |Lap|/contrast 2.58 / 2.62 / 2.62 (v15 dots are NOT blurrier per unit contrast, they are lighter);
dot RGB v14 (161,95,78), v15 (193,112,91). Originals: 682ff3a1 area ~5 px native (= 1.6 px at IOD 108), contrast
14-21, RGB (185,104,80) hue 14 sat 0.57; 7570699c area 2.8 (= 1.7), contrast 14-25, RGB (199,119,95).
So v15's dot colour and contrast are CLOSER to the originals than v14's; v14's are too dark/coarse (V4).
Gate conflict: M1c (c) asks count and contrast >= v14 while V4 asks finer, lighter dots. Proposal: keep (c) as
count >= v14 and crispness (|Lap|/contrast) >= v14, and judge contrast against the originals (14-25) instead.
Blush: mean 0.263 / 0.273 / 0.256; area > 0.3 12672 / 12634 / 10234 px; a* p20..p95 21.4..28.6 / 22.5..30.9 /
22.6..30.8. r1 blush matches v14 in area with a little more red; r2 blush is 20 % smaller.

## 3. Originals (7570699c best near-front; 682ff3a1; 33a7fbe2 panels) vs r1 / r2, normalised by IOD

| measure (brow = top of the brow arc) | originals (7570) | r1 | r2 | v14 (turned) |
|---|---|---|---|---|
| crown to brow top | 1.24 IOD | 1.45 | 1.45 | 1.35 |
| brow to chin | 1.66 | 1.64 | 1.64 | - |
| visor height at axis | 0.72 | 0.63 | 0.52 | 0.54 |
| visor bottom to brow top | 0.05-0.065 (band sits on the brows) | 0.37 | 0.38 | 0.40 |
| visor width | 2.12 | 2.17 | 1.94 | 2.30 |
| crown cap above visor | 0.45 | 0.44 | 0.55 | 0.40 |
| brow thickness (median) | 0.025 (2.7 px at IOD 108) | 0.037-0.046 (4-5 px, max 8) | same | 0.048 (5 px, max 9-10) |

The cranium above the brows is ~17 % too tall in both, and the visor is too short (r2 much more) and sits about
0.3 IOD (35 px) too far above the brows: in the originals the TALL band comes down to the brow line, with the bangs
falling out from under it. The cap above the visor is already right in r1 (0.44 vs 0.45): lowering the visor
bottom to ~0.06 IOD above the brows and making it ~0.72 IOD tall, then trimming the dome to keep the 0.45 cap,
fixes V1's visor/dome item.

Notch (V2): on her LEFT brow (image-right), outer third: 7570699c inner arc x 830-873, slit 873-880, outer segment
880-900 (slit at 0.62-0.70 of the brow length from the inner end, gap 3-5 px at IOD 139 = 2.5-3.5 px at IOD 108,
cut nearly perpendicular to the brow, clean edges, both pieces keep full weight to the slit). On r1's image-right
brow (826,244)->(892,237), 74 px arc: slit at arc 48-51 px from the inner end (x ~ 868-871).

## 4. r1 vs r2, region by region against the originals

| region | r1 | r2 | better |
|---|---|---|---|
| visor | taller (0.63 IOD) and wide (2.17), curved band with maroon side end + crease on the left like 7570/682 (only the left end; originals darken both ends) | narrower (1.94), thinner (0.51), symmetric flat hexagon with heavy outline: reads as a headband | r1 (still needs +15 % height, bottom moved down to the brows, both ends shaded) |
| crown dome | same skull for both; dome too big | same; visor smaller so the dome looks bigger | r1 |
| face shape | same face in both (eyes, nose, mouth, jaw lines identical, positions within 0.5 px) | same | tie |
| jaw / chin | V chin at (799.5,410), black chin shadow 17 px at the middle (originals: a black under-jaw shadow, but thinner) | same chin, shadow thinner (10.6 px) | r2's shadow weight, r1's otherwise |
| nose | on axis, soft shaded wedge + highlight, no ink stroke (originals: short ink hook + small shadow) | same | tie (both need a crisp short stroke) |
| mouth | thin closed line 35 px, centred (783-818, y 363): N1 ok, slightly faint | same | tie |
| hair framing | smooth helmet-like mass; strands framing both cheeks; lock between the eyes; layered pointed locks of the originals missing; no bangs under the visor | same mass plus a pink skin chunk glitch at the left face edge (~723,350) and a stair-stepped right outline (x ~950, y 120-175) | r1 |
| the lock | crossing over the left eye to the left jaw, clean crossing lines | same path, glitchy crossing at the face edge | r1 |
| freckles | 76 dots, colour/contrast near the originals | 83 dots, same look | r2 slightly (count) |
| eyes / brows | identical in both (soft, brows heavy, no notch) | identical | tie |
| outside-mask spill | 3511 px | 4239 px | r1 |

Recommendation: build on r1 (visor, clean lock and outline); take r2's thinner chin-shadow weight; use v14's
eyes (V1), new thin notched brows (V2, V3), v14's dots made finer/lighter (V4); then fix V1/V5 shape items
(lower and taller visor, shorter dome, bangs under the visor, pointed layered locks).

## 5. Region maps and registration

Maps (tools/regionmap.py; maps/<name>_*): r1_clothed, r1_bare, r2_clothed, r2_bare (+ v14_clothed, v14_bare for
reference): _labels.png (ids keep 0, bg 1, hair 2, skin 3, visor 4, white 5, iris 6, liner 7, brow 8, mouth 9,
nose 10, ink 11, shadow 12, rim 13, freckle 14), _mask_<class>.png, _blush.png (0..1 a* excess), _inkcov.png,
_freckles.json (dots), _features.json (iris centres, eye openings, wings, brow ends, mouth ends, nose tip, chin,
crown, visor box, face and hair half-widths), _lines.json + _centrelines.png (ink centrelines with width
profiles, tagged by region), _vis.png, _vis_classes.png.
Key r1 features: irises (745.6,272.9) / (853.6,273.6), IOD 107.9, eye line -0.03 deg; brows L (713,235)-(776,236),
R (826,244)-(892,237); mouth (783,363)-(818,363); nose tip (797,334); chin (799.5,410); crown y 70; visor x 672-909,
y 118-186 at the axis. r2: same face; visor x 693-907, y 129-185. v14: irises (749.1,273.8) / (853.0,266.1).
Known map limits: brow inner ends are cut where a hair strand crosses (r1 R brow inner (826,244), r2 bare L brow);
the whole-head centreline run treats brows as fills (use --fill-w 16 for brows).

Registration v14 -> r1 (maps/registration_r1.json, .png; r2 in registration_r2.*); per feature: similarity and
affine from landmarks, ECC refinement, chamfer / IoU residuals; use the transform marked "use":
| feature | similarity s / rot / rms px | affine rms | ECC | use |
|---|---|---|---|---|
| eye L (her right) | 0.972 / -1.18 / 4.22 | 3.39 | IoU 0.646->0.754 but chamfer 2.36->2.65 (lock occludes) | landmark similarity |
| eye R | 1.015 / +3.52 / 2.84 | 2.75 | chamfer 1.35->0.68 | ECC |
| brow L | 1.037 / +5.23 / 4.22 | - | chamfer 0.995->0.724 | ECC (redraw thinner anyway) |
| brow R | 0.902 / -3.20 / 1.61 | - | drifted (chamfer 1.39->2.95) | landmark similarity |
| mouth | 0.869 / +6.70 (v14 40.3 px vs 35) | - | - | similarity (N1: keep one thin line) |
| freckles L / R / nose | ICP s 0.905x0.882 / 0.855x0.817 / -; nn 3.5-6.4 px; density corr 0.914 / 0.884 / 0.885 | - | - | ICP affine ("A") |
| face outline | 1.022 / +2.29 / 3.02 | - | - | context |
r2: eye L rms 4.21, eye R ECC chamfer 1.62->0.67, brow L rms 6.45, brow R rms 1.45 (ECC 1.20->0.47), freckle L
ICP s 1.24x1.09 corr 0.884, band corr 0.758.

## 6. Tool tests (looked at in 3x/4x sheets)

- vectorize + stroke on r1 lock and jaw (work/vec/r1_lockL_ink_ba3x.png, r1_jawR_*): lock re-inked at edge 1.43 px,
  ink 17.0 (from 28.6), jaw 1.46 / 12.7. Small spurs at two junction ends: curate per line (--ids).
- brow redraw with notch on r1 image-right brow (look/brow_notch_test_4x.png): --width-scale 0.7 --taper 8
  --cut L001:-26:-23 --erase interp gives a thinner brow with a clean slit; the first try with the default
  un-composite erase left salmon blotches under the thick brow, hence the new interp erase (refill across the
  line from both side colours). Inner end still shows the crossing strand's outline; the outer tail keeps a faint
  old tail beyond the redrawn end: extend the line or cut the tail explicitly in the build.
- palette (work/pal/r1c_*): first method (L-rank map) wrecked hair (sat 0.27 -> 0.16) because v14's hair has a grey
  sheen tone; rewritten as Lab tone clusters matched by nearest distance (max 15). Result: skin sat 0.473 -> 0.461
  (qgate skin +1.1 %, PASS), iris -1.0 % PASS, hair 0.276, visor 0.757, whites value 0.920; shading kept.
- freckles (work/frk/*): v14 bank of 85 sprites; v14map layout via registration ICP onto palette result: 72 placed
  (5 streak sprites rejected, nudge up to 2 px), old dots cleared cleanly; qgate (c) 73 dots, contrast 39.0
  (all-dot mean 44.4). V4 variant --contrast 0.6 --tint 0.6 --max-area 12: 68 dots, contrast 27.8, area 3.65,
  reddish, crisp (look/freckles_test_4x.png). Tint is weighted by dot darkness (no orange halo).

## 7. Toolkit (tools/, python3, run from face17/; each prints its usage with -h)

- f17lib.py: paths (V14, V15[(r1|r2, kind)], ALLOWED), IO, luma/hsv/Lab, ink_coverage, trace_paths, stroke_coverage,
  polygon_coverage, bilinear, normals.
- qgate.py IMG [--ref] [--mask] [--json] [--dots]: the v16 M1c gate.
- regiongap.py --img --labels [--freckles --blush] --json OUT; --table A.json B.json ...: per-region gap.
- regionmap.py IMG --out maps/NAME [--no-lines]: region maps, features, freckles, blush, centrelines.
- register.py --v15 r1|r2 --out maps/registration_r1.json --sheet ....png: v14 -> v15 per-feature transforms.
- vectorize.py IMG --box x0 y0 x1 y1 --out PREFIX [--labels L --keep-labels 8] [--fill-w 16 for brows]: centrelines,
  spline, width profile, old-line extent and side fill per point, solid fills as polygons.
- stroke.py --base IMG --lines LINES.json --out PREFIX [--ids ..] [--width-scale] [--taper] [--cut ID:s0:s1]
  [--line-scale ID:k] [--erase uncomposite|interp] [--fills] [--ref-show V14]: crisp re-ink with v14's ink
  (6,4,4) and edge sigma 0.35 (10-90 % rise 1.42/1.58 vs v14 1.46/1.59).
- palette.py --src --src-labels --ref --ref-labels --out PREFIX [--classes skin,hair,visor,iris,white] [--mask]:
  Lab tone-cluster transfer v15 -> v14 colours keeping v15 shading.
- freckles.py extract --img V14 --labels L --out BANK; place --base --labels --bank BANK --out PREFIX
  (--layout v14map --reg REG.json | --layout targets --targets DOTS.json) [--clear-old] [--contrast k] [--tint t]
  [--max-area] [--nudge 2]: v14's exact dot pixels re-placed at whole-pixel positions.
- sheet.py OUT --box .. --scale N IMG:label ...; gridcrop.py IMG OUT x0 y0 x1 y1 [scale step]: look sheets.
