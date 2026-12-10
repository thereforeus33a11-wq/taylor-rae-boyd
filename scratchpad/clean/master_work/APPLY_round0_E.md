# Clean master: method E and the apply step (10 Dec)

## Result: not applied

I built method E (the judge's fix) on the five trial crops and measured it with the judge's own (d) script. It passes (d) on all five crops if colour is read as region means. It fails on c1 and c2 if colour is read per pixel. It has **not** been through the blind rater panel, which is parts (a) to (c) of the bar. I cannot run a blind panel on my own work, so it has not passed the bar.

So nothing was applied. No `master_2x/` or `master_1x/` exists. The four current finals are still what his phone shows, unchanged.

- Spend: **$0** in this step. No Venice call and no GPU pod. The workflow total is still $0.10 of the $0.40 cap (5 logged calls, all from trial B).
- I did not open any excluded folder or file.

## What E is

Code: `clean/trial_E/code/run_E.py`. Settings are in `trial_E/run_info.json`. E reuses trial B's paid Venice results.

1. **Low band:** the original (a Lanczos 2x of `final_E2_MB`), Gaussian split at sigma 1.6 px at 2x.
2. **High band:** Venice's high band, but only where all of these hold:
   - the original has a faint edge (Canny 10/30, the same set the (d) script uses) within 1 px at 1x;
   - Venice's local mean matches the original's (luminance blurred at sigma 3, difference under 6 to 16 levels, eroded 5 px). This drops any place where Venice moved an edge or drew a new line next to an old one. It was needed because the 1 px gate alone still let Venice's hard tee-hem line through;
   - the pixel is not in the outline band, the background, a metal zone (plus 4 px), or within 12 px of a Venice tile border.

   Everywhere else the original's own high band is kept.
3. **Very soft edges** (trial A's three zones: tee hem, skin side of the belt top, navel surround): Venice weight is halved. At full weight the steepened hem left a knee in the shadow ramp below it, which the (d) script counts as 3 new edge chains (31 px).
4. **No halos:** the result is clamped to the original's local range (7x7 at 2x).
5. **Metal:** D's metal step, unchanged: C's measured geometry, D's model interiors (CUGAN or swin), and the art's own highlight shapes with a crisp edge.
6. **Outline band and background:** the original's own, so there is no regenerated outline.

## (d) numbers: the judge's script, unchanged except that E is added

Script: `trial_E/measure/measure_d_E.py`, plus `regmean_E.py`. The thresholds are the judge's. Numbers are in `trial_E/measure/metrics_d_E.json`, and the flag maps are in `trial_E/measure/look/`.

| Crop | IoU 1x / 2x | Edge shift (px) | New chains / blobs | dE00 worst region, per-pixel mean | dE00 worst region, of region means | (d) by region means | (d) per pixel |
|---|---|---|---|---|---|---|---|
| c1 face | 0.9999 / 0.9999 | 0.26 | 0 / 0 | 3.82 | 0.90 | pass | FAIL |
| c2 ears and choker | 0.9993 / 0.9998 | 0.21 | 0 / 0 | 3.69 | 0.62 | pass | FAIL |
| c3 hand and cuff | 0.9986 / 1.0 | 0.13 | 0 / 0 | 2.25 | 0.61 | pass | pass |
| c4 belt and navel | 0.9991 / 1.0 | 0.32 | 0 / 0 | 2.02 | 0.83 | pass | pass |
| c5 boot | 0.9991 / 1.0 | 0.21 | 0 / 0 | 0.93 | 0.69 | pass | pass |

- E is the first method that adds crispness and still gets zero invented structure and full silhouette IoU on all five crops.
- E's worst per-pixel colour (3.82) is lower than A_cugan's (5.31), B's (9.82) and D's (11.37), but still over 3 on the face and choker.
- **The colour reading is not settled, and I did not choose one for the verdict.** The judge recommends region means: the trials used it, and it matches the bar's intent of "same colours". The per-pixel reading compares the 1x image pixel by pixel, so any real crisping of 1x line work fails it. Even so, the bar does not say which reading applies, so the owner or the workflow should decide. Under region means, E passes (d). Under per pixel, it fails on c1 and c2.

## What I saw (not blind)

Views are in `trial_E/look/`:
- 1x: `x1_orig_vs_E.png`;
- 2x: `z2_face.png`, `z2_hand.png`, `z2_boot.png`;
- 4x: `z4_eye`, `z4_mouth`, `z4_choker`, `z4_rear`, `z4_cuff`, `z4_navel`, `z4_buckle`;
- 8x: `z8_brow`, `z8_nose`, `z8_mouthcorner`.

Each sheet shows the original next to B, D and E.

**Better than the original and faithful:**
- Lash, lid and brow lines, iris edge and catchlight, hair strand edges and fang outlines.
- Choker spikes and stud, and the cuff spikes, cones and dome: the shapes are kept, and they are cleaner than the original.
- Boot edges and the jeans hem.

**Not redrawn** (these are the Venice changes the raters penalised):
- no lip line or lip highlight;
- no lid crease or lower-lid line;
- no ring-shaped brow stud, no faceted nose stud and no reshaped ear hoop;
- no belt stitching, grain or zipper;
- no bevelled outline.

**Still weak, so (a) may fail:**
- **Navel ring and balls:** nearly as soft as the original. The model interior for these is swin, which is soft.
- **Brow stud:** soft rim with a faint light ring.
- **Nose stud:** still a plain grey teardrop. Nothing in the art shows its true shape, so the owner needs to decide it.
- **Buckle:** frame a little crisper. The corner highlights are a little brighter than the original's.
- **Outline band:** as soft as the original, since that is what fixed the IoU.
- **Skin by the nose and mouth:** a little streaky at 2x.
- **At 1x** the gain is visible but small.

## What is ready

- **Blind panel set for the re-run:** `clean/judge_E/crop_1` to `crop_5`. Each crop has 7 options (the old 6 plus E) and a `strip.png`, in the same format and order rule as the first panel (sorted sha256). The key is in `clean/judge_E_key.json`. E is option 5, 4, 1, 4 and 1 on crops 1 to 5. Raters should not see the key.
- **If E passes the panel**, the apply step needs:
  - Venice 2x for the whole figure, in tiles with at least 32 px overlap. The tile count must be checked against the $0.30 left before any call, and the balance must stay above $25.30.
  - Venice for the E1/E2 and MA/MB eye and mouth boxes.
  - Then `run_E.py`'s `build()` per tile on the shared art once, with the variants pasted only inside their difference masks (as `run_D.py` does), metadata stripped, and 3872x5806 and 1936x2903 outputs.
  - Metal geometry exists only for the items inside the five crops. Any other metal would need measuring first.
