# Trial A: open-weight restore models at 2x (10 Dec)

**What was run.** Two models from the audit, on CPU, on the five trial crops plus the three other face variants. Each was run at 2x with nothing else added: no sharpening, no masks, no paint.
- **CUGAN**: Real-CUGAN pro conservative 2x (`models/cugan_pro_conservative_2x.onnx`, alpha 1.0).
- **swin**: waifu2x swin_unet art 2x (`models/w2x_swin_art_2x.onnx`).

No Venice call was made ($0 spent). No GPU pod was used.

**Files**
- Results:
  - `trial_A/cugan/<crop>_2x.png` and `trial_A/w2xswin/<crop>_2x.png`;
  - the 1x downscale of each is `<crop>_1x.png`, made with area averaging from the 2x result.
- Code: `trial_A/code/run_trial.py` (runner) and `code/measure_trial.py` (metrics). `code/sheet.py` makes the side-by-side views.
- Numbers: `trial_A/metrics.json`; timings are in `timing.json`.
- Views (`trial_A/look/`):
  - 1x: `c5_1x.png`, `c1_face_1x_down.png`;
  - 2x: `c1_face_2x.png`, `c2_2x.png`, `c3_2x.png`, `c4_2x.png`, `c5_2x.png`;
  - 3–4x: `z4_eyes`, `z4_choker`, `z4_cuff`, `z4_buckle`, `z3_fingers`, `z3_teehem`, `z3_jeanshem`;
  - 6–8x: `z8_nose`, `z8_brow_ear`, `z8_rear`, `z6_fangs`, `z6_navel`, `z6_toe`, `z8_teehem_left`, `z8_nailtip`;
  - residual maps (CUGAN 1x minus the original; red = lighter, blue = darker): `resid_cugan_*.png`;
  - per-pixel flags (yellow = overshoot, magenta = new edge, cyan = lost edge): `diag_*.png`.
- I looked at every crop at 1x, 2x, 4x and 8x.

**Alignment** is exact for both models. A sub-pixel shift search gives 0.00 px; the runner fixes the padding so both height and width are multiples of 4.

## Short answer

- **CUGAN** gives real crispness. It cleans the line work, hair edges, brows, lids, fangs, cuff studs, choker spikes and the stair-stepped head outline, and the 1x downscale reads cleaner too.
  - It does change things. It draws a hard black line along the tee hem and the top of the belt, and it puts a dark rim around the navel ring and makes the ring lumpy. It wipes the background and fabric grain, makes some lines heavier, and moves a few small metal shapes by about 1–1.5 px.
  - It does not rebuild any metal into clean geometry. The nose hoop is still a blob, only a crisper one.
- **swin** is a faithful 2x resample and close to a no-op as a cleanup.
  - Its 1x round trip is 55–64 dB with ΔE2000 ≤ 0.04 everywhere. It keeps every smear and the pixel stair-steps of the head outline.
  - It is safe, but it does not answer the owner's complaint.
- **Verdict:** neither model alone makes the clean master.
  - CUGAN is the better base for line work, hair, skin edges and the outline, provided it is kept off the metal, the tee hem, the belt's top edge and the navel, and the background grain is regenerated.
  - swin, or the original, is the safer fill for soft paint (flush, freckles, fabric).
  - Metal needs the code rebuild whichever model is used.
- **Speed:** CUGAN takes 1.1–2.1 s per crop, about 2–3 min for the whole image. swin takes 3–10 s per crop, about 8–10 min.

## How the measurements were taken

- **Detail bands.**
  - What is measured: the luminance power in frequency bands, in 1x cycles per pixel: <1/16, 1/16–1/8, 1/8–1/4, 1/4–1/2, and 1/2–1. The last band only exists at 2x, beyond what 1x can hold.
  - "Gain" is the model's 2x output against a plain bicubic 2x of the crop. 1.0 means no new detail.
  - The 1x downscale is also compared with the crop itself.
- **Edge σ.** The same blur-width measure as the audit, in 1x pixel units. The crops start at 0.45–0.78, and the belt/navel crop at 1.9.
- **Sameness.**
  - **Round-trip PSNR**: the 1x downscale against the crop.
  - **Outline IoU** (overlap of the grey sticker ring), at 1x.
  - **Edge positions** at 2x, using Canny edges:
    - "new" is a strong output edge more than 2 px from any edge in the original, including faint ones;
    - "lost" is a strong original edge more than 2 px from any output edge;
    - "shift" is the distance between matching strong edges.
  - **Colour**: the ΔE2000 change in each colour class's mean, plus the per-pixel p95.
  - **Overshoot**: 2x pixels more than 10 levels outside the local 7x7 range of a linear upscale, which catches halos and ringing. A bicubic upscale is given for comparison.
  - **Metal**: the centroid shift, area ratio and overlap of the low-chroma metal mask in each named item's box.
  - **Freckles**: dots detected on both cheeks.
  - **Grain**: the high-pass standard deviation in flat dark areas.

## Results by crop

Each cell gives the value for CUGAN, then for swin.

| | c1 face | c2 ears + choker | c3 hand + cuff | c4 belt, navel, hem | c5 boot + jeans hem |
|---|---|---|---|---|---|
| CPU seconds | 1.1 / 4.6 | 1.2 / 3.7 | 2.0 / 9.9 | 1.9 / 6.8 | 2.1 / 7.0 |
| Edge σ, original → 2x output (1x units) | 0.65 → **0.30** / 0.58 | 0.59 → **0.28** / 0.40 | 0.78 → **0.25** / (stair-steps)¹ | 1.94 → **0.57** / 1.05 (= bicubic) | 0.45 → **0.25** / 0.18¹ |
| Gain in band 1/4–1/2, 2x vs bicubic | **3.8** / 1.5 | **2.4** / 1.5 | **1.9** / 1.4 | **32** / 1.3 | **1.7** / 1.4 |
| Gain beyond 1x (1/2–1) | 21 / 2.8 | 6.3 / 5.4 | 4.8 / 7.2¹ | 22 / 0.5 | 4.5 / 9.7¹ |
| 1x downscale, band 1/4–1/2 vs crop | 2.5 / 1.05 | 1.5 / 0.99 | 1.2 / 1.00 | 21 / 0.99 | 1.05 / 1.00 |
| Round-trip PSNR | 31.7 / 54.9 dB | 33.7 / 54.8 | 35.9 / 61.0 | 31.3 / 62.2 | 38.2 / 63.9 |
| 1x pixels changed by more than 8 levels | 11% / 0.01% | 8.7% / 0.02% | 4.5% / 0 | 7.6% / 0 | 2.3% / 0 |
| Outline IoU at 1x | 0.79² / 1.00 | 0.87² / 1.00 | 0.94 / 1.00 | n/a (tiny piece) | 0.97 / 1.00 |
| Edge shift at 2x, mean / p95 (px) | 0.45/2.2 vs 0.22/1.0 | 0.30/1.0 vs 0.24/1.0 | 0.28/1.0 vs 0.21/1.0 | **1.06/4.0** vs 0.27/1.0 | 0.30/1.0 vs 0.41/2.8 |
| New strong edges (share) | 2.1% / 0.6% | 0.6% / 0.4% | 1.2% / 0.8% | **8.2%** / 0.8% | 0.3% / 3.4%¹ |
| Lost original edges (share) | 1.0% / 0.0% | 0.9% / 0.2% | 1.7% / 0.1% | 2.0% / 0.0% | 1.3% / 0.0% |
| ΔE2000 of class means: skin | 0.45 / 0.00 | 0.30 / 0.00 | 0.23 / 0.00 | 0.23 / 0.00 | – |
| ΔE2000 of class means: dark fills | 0.64 / 0.02 | 0.49 / 0.01 | 0.43 / 0.00 | 0.27 / 0.01 | 0.43 / 0.00 |
| ΔE2000 of class means: grey (outline, metal) | **2.8** / 0.02 (L* +3.3) | 1.5 / 0.03 | 1.1 / 0.04 | **4.6** / 0.04 (L* +5.1) | 2.0 / 0.04 |
| ΔE2000 of class means: red (iris, locks, knuckles) | 0.58 / 0.02 | 0.30 / 0.02 | 1.9 / 0.02 (n = 638) | 1.6 (n = 54) | – |
| ΔE2000 per pixel, p95 | 6.1 / 0.57 | 5.1 / 0.56 | 3.7 / 0.00 | 5.2 / 0.31 | 2.5 / 0.00 |
| Overshoot pixels at 2x (bicubic) | 4,853 / 279 (281) | 4,003 / 734 (1,403) | 4,969 / 968 (2,840) | **10,439** / 3 (84) | 3,251 / 85 (3,024) |
| Grain std in flat dark areas, original → output | 0.94 → **0.40** / 0.93 | 0.96 → **0.28** / 0.96 | 0.97 → **0.27** / 0.97 | 2.1 → 3.3 / 2.1 | 0.97 → **0.24** / 0.96 |

¹ swin redraws the 1x pixel grid as hard 2x steps, so the outline and dark-on-dark edges become crisp staircases. That reads as a low σ and as energy beyond 1x, but it is the old pixels made bigger, not cleaner shapes (see `z8_rear`, `z8_nailtip`, `z3_jeanshem`).
² CUGAN rounds off the stair-stepped head outline, which is the cleanup the audit asked for. The IoU drop is mostly that smoothing.

**Freckles (c1).** 45 dots were detected in the original. CUGAN gives 48 detected, with 43 of the 45 still within 1.5 px; at 8x, a couple of nose-bridge dots turn into short dashes. swin gives 44, all 44 matched.

**Variants.** The four face crops were run separately.
- With CUGAN, the area where two variants differ overlaps the original's difference area by 0.71–0.75 (swin 0.94–0.99).
- With both models, pixels more than 12 px outside the eye and mouth areas still differ by up to 8–9 levels. Each model looks well beyond the pixel it is drawing, so changing the eyes changes nearby skin slightly.
- For the build: run the shared base once, run each variant's face, and paste back only inside the variant masks.

### Metal items (1x)

Each cell gives the centroid shift in px, the area ratio and the mask overlap. swin is 0.0 px / 1.00 / ≥0.98 on every item.

| Item | CUGAN | What it looks like |
|---|---|---|
| Brow stud | 0.05 / 0.98 / 0.96 | A crisper round stud, highlight kept. Still a soft ball, not a clean sphere. |
| Nose hoop | **1.34** / 0.96 / **0.75** | Crisper edge, but still a blob. The pale patch becomes a hard-edged pale square at its upper left (`z8_nose`). No hoop shape appears. |
| His left ear: ball / hoop | 0.26 / 0.90 / 0.90; 0.52 / 0.90 / 0.89 | Cleaner hoop and pale rim. The ball loses about 10% of its area. |
| His right ear hoop | **1.01** / 0.92 / 0.86 | Clean oval with a pale rim and a sharper top highlight (`z8_rear`). It still runs into the outline at the bottom. |
| Choker spikes (4) | ≤0.8 / 0.94–1.02 / 0.92–0.98 | Cleaner facets and highlights, same shapes (`z4_choker`). The stray grey bits under the outer spikes are kept, not cleaned. |
| Choker stud | 0.15 / 1.01 / 0.96 | Clean dome, highlight kept. |
| Cuff cones and dome (3 of 5 measured) | ≤0.49 / 0.95–1.00 / ≥0.95 | Crisper, same highlights (`z4_cuff`). A few small inner highlight edges are lost (around 367,1198 and 384,1173). |
| Navel top ball | **1.54 / 1.36 / 0.42** | Grows by a third and gains a dark underline (`z6_navel`). |
| Navel ring bead | 0.34 / 0.91 / 0.83 | Turns faceted, like a diamond, not a ball. |
| Navel ring | **1.10 / 0.82 / 0.75** | Gains a dark ink rim the original doesn't have. The tube is uneven, with a kink at the lower right. Neither of these is in the design. |
| Buckle and prong | (black, no metal mask) | Crisper frame and prong with a top-left highlight, but dark rims are added along the frame (`z4_buckle`). |

## Invented, lost, warped or haloed

**CUGAN, by crop**
- **c1 face**
  - The lower lid line of his left eye and both brows come out darker and heavier (blue in `resid_cugan_c1_face.png`).
  - The fine skin grain on the forehead and cheeks is smoothed away.
  - Two freckles become dashes.
  - The nose hoop's highlight becomes a hard pale square.
  - The head outline's stair-steps are smoothed. That is wanted, but the outline moves by up to about 1 px at 1x.
  - Fangs: crisper, same shape and tips (`z6_fangs`).
  - No new features. 2.1% new edges, mostly hardened soft edges in the hair and the lash flicks.
- **c2 ears and choker**
  - The cleanest result: 0.6% new edges, 0.3 px mean shift.
  - The right-ear hoop shifts about 1 px.
  - The stray bits under the spikes stay.
  - Background grain is removed.
- **c3 hand and cuff**
  - Contours and knuckle creases are cleaner. The nail-tip ink and the outline separate more cleanly (`z8_nailtip`), though the tip ink and the nail are still one shape.
  - Some small stud highlight edges are lost (1.7% lost edges).
  - About 70% of the background grain is removed.
  - Knuckle reds shift ΔE 1.9 (a small area).
- **c4 belt, navel, hem** (the worst crop)
  - **Invented:** a hard black line along the whole tee hem where the original has a soft shadow (`z8_teehem_left`, `z3_teehem`). A similar darkened line along the belt's top edge on the skin. A dark rim around the navel ring and under the top ball.
  - **Warped:** the navel ring tube is uneven and kinked, the bead is faceted, and the top ball is +36% larger.
  - Edge shift: mean 1.06 px, p95 4 px at 2x.
  - Overshoot: 10,439 px, against 84 for bicubic. It is mostly ink pushed darker than the original's darkest value, not bright halos.
  - Belt holes, loops and buckle come out crisper, but with darker rims.
- **c5 boot and jeans hem**
  - Folds and the sole line are slightly crisper. The toe highlight keeps its shape.
  - The fine fabric and leather grain is flattened (grain std 0.97 → 0.24).
  - No invented folds.

**No bright ringing halos** were visible at 8x on any crop with either model. CUGAN's overshoot count is darker ink cores and darker freckle centres, which shows as line weight, not as halos.

**swin**
- Nothing invented or lost, and no warp (flow p95 ≤ 0.25 px at 2x).
- It keeps every smear: the nose blob, the lumpy navel ring, the soft tee and jeans, and the 1x stair-steps on the head outline and nail tips (now as hard 2x staircases).

## What this means for the build

1. **Base at 2x.** Run CUGAN on the whole image for the hair, face line work, hands, cuffs, choker strap, boots and the outline.
   - Blend toward swin, or the original's bicubic, inside flat paint areas: the cheek flush, freckles, belly shading and fabric interiors. That keeps the grain and the soft dots.
   - Do the blend with an edge-distance mask, so CUGAN applies only within about 2–3 px of strong edges.
2. **Keep CUGAN off these areas.** In these boxes, use swin (or bicubic) as the base and then re-ink in code:
   - the tee hem (760–1140, 1030–1064);
   - the skin-side top edge of the belt (760–1140, 1137–1191);
   - the navel area (916–976, 1066–1151).
3. **Metal, rebuilt in code in every case.** That covers the brow stud, nose hoop, ear hoops and ball, choker spikes and stud, cuff spikes and studs, navel ball, ring and bead, and the buckle frame and prong.
   - Neither model makes geometry, and CUGAN distorts the navel.
4. **Regenerate the background grain** after CUGAN, since about 70% of it is removed.
5. **Line weight.** CUGAN darkens some lid and brow lines. Check them against the original line paths before accepting, or re-ink them.
6. **Variants.** Run the shared base once, then each eye and mouth variant, and paste only inside the variant masks. Running each final whole would leak 8–9-level differences outside the face boxes.
