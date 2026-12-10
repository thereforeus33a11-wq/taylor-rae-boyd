# Trial G: a GPU-guided faithful redraw (10 Dec)

The structure stays locked to the original. The redraw only gives back crispness the source lost. It ran on the same five crops as trials A to E, at 2x (and 1x by area downscale).

## Options built
| Option | Redraw | Lock |
|---|---|---|
| G1 | conservative: denoise 0.25, line-art control 1.0, tile control 0.9, style adapter 0.5 | edge gate (the original has a faint edge within 1 px at 1x) |
| G2 | stronger: denoise 0.40, line-art control 1.0, tile control 0.8, style adapter 0.6 | edge gate |
| GE | G2's redraw | E's full agreement gate (edge gate × local-mean agreement 6–16 levels, eroded 5 px; half weight in trial A's very soft zones) |

Outputs: `trial_G/<option>/<crop>_2x.png` and `_1x.png`. Stages and maps are in `trial_G/stages/<option>/`: the raw redraw, the split, the metal, and the gate, agreement, redraw-weight, flat-clean weight, band and metal-zone maps.

## Pod side (the redraw)
- **Where:** canon pod B ("canon-views"), under `/root/art/clean_G` only.
  - Pod A could not start. The Runpod API answered "not enough free GPUs on the host machine" twice (07:21 and 07:22 UTC).
  - The running queue daemon also cannot start a stopped pod: it is still running its old code (PATCH stopAt → 409). So I used B, which the brief allows.
- **Setup** (`code/setup_G.sh`, run once through the queue):
  - its own venv (system site packages);
  - its own ComfyUI clone and the style-adapter nodes;
  - only the weights G needs:
    - the anime painting model (SDXL, Illustrious family; the same one pod A has);
    - the anime line-art control net and the tile control net (NoobAI SDXL family);
    - the NoobAI style adapter and its image encoder (bigG).
  - 28 GB on the art disk (12 GB venv, 16 GB weights). It took 4.6 min.
- **Inputs uploaded** (only these): for the five crop windows, `in2x_<crop>.png`, `line4x_<crop>.png` and `ref_<crop>.png`, plus `prompts.json`, `workflow_G_api.json` and `run_G_pod.py`.
- **Window:** the crop box plus 24 px at 1x, the same as E. It is cut back to the box after the lock.
- **Input:** a Lanczos 2x of the window. The pod upsamples it once more (Lanczos) to the work scale, which is 4x of the art.
  - Reason: an SDXL latent cell is 8 px. At 2x, the lashes, freckles and lid lines would sit under one cell and mush.
  - The redraw is box-downscaled back to 2x.
- **Line-art control:** the original's own line art, extracted from the input by code (`code/prep_G.py`):
  - a soft XDoG of gamma-lifted luminance;
  - plus a local-contrast black top-hat, so dark-on-dark seams on the belt, boots and jeans register.
  - It filters the original's pixels and draws nothing.
- **Tile control:** the input tile itself.
- **Style adapter:** the original window at 1x as the reference, with weight type "style transfer".
- **Prompts** (`code/prompts.json`):
  - plain tags for the crop's content, plus "clean lineart, crisp lineart, sharp focus";
  - the negative has blur, JPEG/compression artefacts, child-related tags, school uniform, female, breasts, extra piercings, tattoo and nude.
- **Sampler:** 30 steps, cfg 5, dpmpp_2m karras, fixed seeds (1210 + 100·row + col).
- **Tiles:** 1024 px with at least 256 px overlap, and a linear feather over 128 px on shared sides only. Weights are normalised, so there are no seams.
  - The image is reflect-padded to a multiple of 8.
  - Tile count: c1 4, c2 2, c3 4, c4 4, c5 6.
  - About 4.6 s per tile on the GPU once loaded.
- **Files:**
  - the workflow template is `code/workflow_G_api.json`;
  - a filled example per option is in `code/G1_workflow_example.json` and `code/G2_workflow_example.json`;
  - the tile plans are `work/out/G1_tiles.json` and `work/out/G2_tiles.json`.

## Local lock (`code/lock_G.py`)
1. **Low band** (Gaussian σ 1.6 at 2x): always the original's.
2. **High band:** the redraw's, through the option's gate. Everywhere else it is the original's.
3. **Flat paint (new, for "clean skin"):** off the gate, take the cleaner of the two high bands. That is the redraw's only where:
   - it carries less high-frequency energy than the original (the JPEG blocking); and
   - its fine local mean (σ 1.2) agrees with the original's within 4–8 levels, eroded 3 px.

   So blocking goes, but a freckle, crease or shading step the redraw dropped is kept from the original.
4. **No halos:** the result is clamped to the original's local 7×7 range at 2x.
5. **Metal:** C's measured geometry, with the items and positions unchanged.
   - **The blotch fix:** the interiors are now the original's own shading through a repeated small bilateral filter (7 px, 18 levels, σ 2.5, twice), pushed out to the clean edge, then smoothed by 0.5 px. D's model interiors were the blotch source.
   - **Highlights:** the art's own highlight shapes, with a crisp edge and the same total light (D's highlight step).
   - **Nose stud:** C's traced spline of the original's silhouette, unchanged.
6. **Outline band and background:** C's regenerated outline (flat grey 170, the art's own background grain at its 1x grain size), rebuilt so that it keeps the silhouette:
   - the outer edge is a crisp anti-aliased edge (about 1.3 px ramp at 2x) placed at the original's own sub-pixel edge, the bg/band midpoint (91) of the original's luminance;
   - band grey fills only the original's pure band pixels and the outer edge zone;
   - rebuilt metal and the hoops' ink rims stay on top.
   - Two problems in C's own step are fixed here:
     - its fixed 5 px offset made the band wider than the original, which is what failed IoU in round 1;
     - its binary opening deleted the hoops' thin ink rims.

## (d) numbers (the judge's own script)
I used the judge's script unchanged except for the method list and output paths: `code/measure_d_G.py` and `code/regmean_G.py`. The numbers are in `measure/metrics_d_G.json` and the flag maps in `measure/look/diag_*`.

| Crop | Option | IoU 1x / 2x | Edge shift px (p95) | dE00 worst region: per-pixel / region means | New chains / blobs | (d) per pixel | (d) region means |
|---|---|---|---|---|---|---|---|
| c1 face | G1 | 0.9999 / 1.0 | 0.113 (1.0) | 1.91 / 0.31 | 0 / 0 | pass | pass |
| c1 face | G2 | 0.9999 / 1.0 | 0.126 (1.0) | 2.00 / 0.39 | 0 / 0 | pass | pass |
| c1 face | GE | 0.9999 / 1.0 | 0.126 (1.0) | 2.00 / 0.39 | 0 / 0 | pass | pass |
| c2 ears and choker | G1 | 0.9992 / 0.9999 | 0.159 (1.0) | 2.54 / 0.89 | 0 / 0 | pass | pass |
| c2 ears and choker | G2 | 0.9992 / 0.9999 | 0.164 (1.0) | 2.65 / 1.02 | 0 / 0 | pass | pass |
| c2 ears and choker | GE | 0.9992 / 0.9999 | 0.164 (1.0) | 2.64 / 1.02 | 0 / 0 | pass | pass |
| c3 hand and cuff | G1 | 0.9979 / 0.9998 | 0.102 (1.0) | 1.90 / 0.96 | 0 / 0 | pass | pass |
| c3 hand and cuff | G2 | 0.9979 / 0.9998 | 0.113 (1.0) | 2.02 / 0.95 | 0 / 0 | pass | pass |
| c3 hand and cuff | GE | 0.9979 / 0.9998 | 0.112 (1.0) | 2.01 / 0.95 | 0 / 0 | pass | pass |
| c4 belt and navel | G1 | 0.9991 / 1.0 | 0.199 (1.0) | 1.62 / 0.43 | 0 / 0 | pass | pass |
| c4 belt and navel | G2 | 0.9991 / 1.0 | 0.204 (1.0) | 1.68 / 0.44 | 0 / 0 | pass | pass |
| c4 belt and navel | GE | 0.9991 / 1.0 | 0.189 (1.0) | 1.48 / 0.41 | 0 / 0 | pass | pass |
| c5 boot | G1 | 0.9986 / 0.9999 | 0.112 (1.0) | 1.21 / 0.53 | 0 / 0 | pass | pass |
| c5 boot | G2 | 0.9986 / 0.9999 | 0.120 (1.0) | 1.26 / 0.51 | 0 / 0 | pass | pass |
| c5 boot | GE | 0.9986 / 0.9999 | 0.120 (1.0) | 1.26 / 0.51 | 0 / 0 | pass | pass |

- **Reference, the same run:**
  - E fails per pixel on c1 (3.82) and c2 (3.69), and passes by region means.
  - The Lanczos control passes everywhere.
- **All three G options pass (d) on all five crops under both colour readings.** This is the first method to do so.
- **Caution:** they pass partly because they change little. A_w2xswin passed (d) the same way and then failed (a), "crisper".
- **(a) to (c) are not run.** I built these myself, so a blind panel is still needed.

## What I saw (not blind): 1x, 2x, 4x, 8x
Sheets are in `look/`, each showing orig, E, G1, G2 and GE:
- 1x: `x1_*`;
- 2x: `z2_face`, `z2_hand`, `z2_belt`, `z2_boot`;
- 4x: `z4_eye`, `z4_mouth`, `z4_choker`, `z4_cuff`, `z4_navel`, `z4_buckle`, `z4_toe`;
- 8x: `z8_brow`, `z8_nose`, `z8_fang`, `z8_freckles`, `z8_lashes`, `z8_rear`, `z8_stud`, `z8_dome`, `z8_navelballs`, `z8_prong`, `z8_jeanshem`.

**Invented detail: none seen at any zoom in G1, G2 or GE.**
- No new lip line, lid crease or lash.
- No reshaped piercing, and the piercing count is unchanged.
- No new stitching, grain or zipper.
- The freckles' count, positions and shapes match.
- The fangs are unchanged.

E's own lid-crease arc and lip line, which were already noted, are visible beside G for contrast.

**Better than the original:**
- **Metal is clean, with no blotchy interiors:**
  - choker spikes and stud;
  - cuff spikes, cones and dome;
  - navel ring, bead and top ball;
  - brow stud;
  - both ear hoops.

  Each has a smooth body, a crisp rim and a small crisp highlight of the art's own shape.
- **Outline band:** an even grey with a crisp, smooth outer edge, and the hoops' ink rims are kept.
- **Skin:** a little cleaner on the cheeks, chin and hand.

**Weak (probably fails (a), "crisper"):**
- The line work is only slightly crisper than the original: lashes, lid lines, brows, freckle edges, fangs, the jeans hem and the boot seams.
- At 8x, the lashes and freckles are almost as soft as the original.
- G1, G2 and GE differ very little.
- The agreement gate barely bites (GE ≈ G2), because the redraw agrees with the original almost everywhere.
- Why:
  - a denoise of 0.40 or less with tile control 0.8 or more barely sharpens;
  - the lock keeps the original's band below σ 1.6 at 2x, which is where most of the softness lives.

**Things to decide or fix:**
- **Nose stud:** it keeps the original's silhouette (C's trace), but it is rendered neutral grey. The original reads dark, slightly purple-grey, so its colour is lighter and greyer than the art.
- **Buckle:** the corner and prong highlights are brighter and crisper than the original's dim ones. This is inherited from D's highlight step, the same as E.
- **Navel ring:** there is a faint light crescent inside the lower ring, as in E.
- **Ear hoop:** under the hoop, the regenerated band is a little wider than the original's thin band there. The IoU is unaffected.
- **Outer edge:** at 8x the crisp anti-aliased outer edge shows its pixel steps on diagonals. That is normal for a crisp edge, but it is visible at 8x.

## Next step, if a crisper G is wanted
One more redraw on the pod, about 2 minutes for five crops:
- denoise 0.5–0.55;
- line-art control 1.0;
- tile control 0.6;
- then the same lock, with the edge band split at σ 1.0 instead of 1.6.

Then measure it with the same (d) script, followed by the blind panel.
