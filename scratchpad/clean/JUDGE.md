# Clean master: judging (10 Dec)

## Result: no winner

None of the five methods passes the pre-registered bar. Nothing ships from this round. The current finals stay what his phone shows, and no 2x master is built yet.

- **Bar** (fixed before the results, unchanged here): a method passes only if, on all five crops:
  - (a) at least 2 of 3 raters score it 2+ points crisper than the original;
  - (b) every rater scores it 8+ for faithful;
  - (c) no rater scores it below 7 for artefacts;
  - (d) silhouette IoU is 0.99+, edge shift is under 1 px at 1x, mean ΔE2000 per region is 3 or less, and no structure is invented.
- **Methods** (the key is decoded from `clean/judge_key.json`):

  | Code | What it is |
  |---|---|
  | A_cugan | Real-CUGAN conservative 2x |
  | A_w2xswin | waifu2x swin 2x |
  | B | Venice upscale, creativity 0 |
  | C | Code only: geometry metal, re-ink, regenerated outline |
  | D | Hybrid of A, C and an ink-weight lock |
  | original | Lanczos 2x of the final; the control |

- **Result for each method:**

  | Method | (a) crisper | (b) faithful | (c) artefacts | (d) numbers |
  |---|---|---|---|---|
  | A_cugan | fails c1, c2, c5 | passes | fails c1, c2, c3, c5 | fails on all five (colour; new edge line on c4) |
  | A_w2xswin | fails all five | passes | fails all five | passes all five, because it changes almost nothing |
  | B | passes all five | fails all five | fails c2 | fails on all five (colour, invented lines); silhouette passes |
  | C | fails c2, c3, c5 | fails c1–c4 | fails all five | fails on all five (IoU, colour, invented strokes) |
  | D | fails c1, c3, c4, c5 | fails c1, c2 | fails all five | passes c4 only (IoU fails c2 and c3; colour fails all but c4; invented strokes on c1, c2) |

- **Nearest misses:**
  - **D** is the most faithful method that adds anything. But raters saw too little gain: its mean crisp is 5.07, against 4.47 for the original.
  - **B** is by far the crispest (mean 8.67), and raters picked it as the one to ship on 9 of 15 votes. But it redraws the design, and every rater marks that down.
  - **A_cugan** passes (a) to (c) on the belt and navel crop (c4) only.

## How the tally was done

- **Rater scores:** decoded with the key. "Original" is `original_lanczos2x` on the same crop, and gain is the method's crisp score minus the original's for the same rater.
- **Means over 15 scores** (crisp / faithful / artefacts):

  | Method | Crisp | Faithful | Artefacts |
  |---|---|---|---|
  | B | 8.67 | 6.20 | 7.27 |
  | A_cugan | 5.47 | 8.87 | 6.20 |
  | D | 5.07 | 8.47 | 5.80 |
  | C | 4.80 | 8.00 | 4.73 |
  | A_w2xswin | 4.27 | 9.07 | 5.87 |
  | original | 4.47 | 9.13 | 6.00 |

- **Ship picks:**

  | Crop | Rater 1 | Rater 2 | Rater 3 |
  |---|---|---|---|
  | c1 | C | B | B |
  | c2 | D | A_cugan | B |
  | c3 | B | A_cugan | B |
  | c4 | A_cugan | B | B |
  | c5 | B | original | B |

- **The original fails bar (c) too.** Raters gave it artefact scores of 3–8 (mean 6.0) and called it JPEG-blocked. So bar (c) asks for a result that is visibly cleaner than the source, which is the point of the job.
- **Raters disagree a lot.** For example, rater 1 gave CUGAN 3 for artefacts on the face, while rater 3 gave it 6. Even so, no method comes close on every crop.

## How (d) was measured

I wrote my own measurement, `clean/final_judge/measure_d.py`. It does not reuse the trials' own numbers. Its thresholds were written into the file header before it ran.

- **Original:** the crop of `final_E2_MB.png`, in the boxes from `clean/crops/crops.json`. Each method is compared through its own 1x output (an area downscale of its 2x). Silhouette is also compared at 2x, against a Lanczos 2x of the original.
- **Silhouette:** background is everything under luminance 90 that is connected to the image corner in the full final. In each method's output, I fill from the same background seeds. The test is IoU of "not background" at 1x and at 2x, and both must be 0.99 or more.
  - On c4 the crop is 0.1% background, so IoU there tests almost nothing.
- **Edge shift:** I run Canny (30, 80) on 1x luminance and match edges within 3 px. The test is the mean distance over matched edges in both directions, which must be under 1 px.
  - I also ran a global phase-correlation shift. It reads 0.5 px on the face crop for every method, including the plain Lanczos round trip. So that 0.5 is an artefact of the measurement, not a real move, and only the edge-match number is used.
- **Colour:** I split the original 1x into 6 k-means regions in Lab (seed 0). The bar is the mean per-pixel ΔE2000 in each region, and the worst region must be 3 or less.
  - **There are two ways to read "mean ΔE2000 per region".** The trials used the ΔE of each region's *mean* colour. I used the mean of the *per-pixel* ΔE, which is stricter. I report both.
  - In every failing case, the worst region under the per-pixel reading is the mid-tone transition band beside line work. Its mean colour barely moves (for example, L 58 → 60 on the face). Real sharpening changes exactly those pixels, so this reading penalises any crispness gain at 1x.
  - Under the region-means reading, the colour test passes for A_cugan, A_w2xswin, B and C on all five crops. D fails it on c3 (3.14) and c5 (3.27).
  - Neither reading changes the verdict, because no method passes (a) to (c).
- **Invented structure** (at 1x):
  - (i) new Canny (30, 80) edge chains of 8 px or more, lying more than 2 px from any faint edge in the original (Canny 10, 30);
  - (ii) blobs of 8 px or more where luminance differs by 30+ levels, lying more than 2 px from any original edge.
  - The test is zero of both.
  - Maps are in `final_judge/look/diag_<crop>_<method>.png`: magenta = new edge, yellow = new blob, cyan = lost edge, red = silhouette change.
- **Control:** the Lanczos 2x of the original passes (d) on all five crops (IoU 0.9986 or more, shift 0.05 px or less, worst region ΔE 0.94).

## Tables

### Raters, by method and crop (rater 1, 2, 3)

| Method | Crop | Crisp (3 raters) | Original crisp | Gain | Faithful | Artefacts | a | b | c |
|---|---|---|---|---|---|---|---|---|---|
| A_cugan | c1_face | [3, 5, 3] | [3, 4, 4] | [0, 1, -1] | [10, 8, 9] | [3, 5, 6] | FAIL | pass | FAIL |
| A_cugan | c2_ears_choker | [4, 6, 5] | [5, 4, 5] | [-1, 2, 0] | [9, 9, 9] | [4, 8, 7] | FAIL | pass | FAIL |
| A_cugan | c3_hand_cuff | [6, 8, 6] | [4, 4, 5] | [2, 4, 1] | [9, 9, 8] | [6, 8, 6] | pass | pass | FAIL |
| A_cugan | c4_belt_navel_hem | [7, 7, 5] | [3, 4, 5] | [4, 3, 0] | [9, 8, 9] | [7, 7, 7] | pass | pass | pass |
| A_cugan | c5_boot_jeanshem | [5, 7, 5] | [5, 7, 5] | [0, 0, 0] | [9, 9, 9] | [5, 7, 7] | FAIL | pass | FAIL |
| A_w2xswin | c1_face | [4, 5, 4] | [3, 4, 4] | [1, 1, 0] | [9, 9, 9] | [5, 7, 7] | FAIL | pass | FAIL |
| A_w2xswin | c2_ears_choker | [5, 4, 5] | [5, 4, 5] | [0, 0, 0] | [9, 9, 9] | [5, 7, 6] | FAIL | pass | FAIL |
| A_w2xswin | c3_hand_cuff | [3, 4, 6] | [4, 4, 5] | [-1, 0, 1] | [10, 9, 8] | [3, 7, 6] | FAIL | pass | FAIL |
| A_w2xswin | c4_belt_navel_hem | [4, 4, 5] | [3, 4, 5] | [1, 0, 0] | [9, 9, 9] | [4, 7, 7] | FAIL | pass | FAIL |
| A_w2xswin | c5_boot_jeanshem | [3, 4, 4] | [5, 7, 5] | [-2, -3, -1] | [10, 9, 9] | [4, 7, 6] | FAIL | pass | FAIL |
| B | c1_face | [9, 9, 8] | [3, 4, 4] | [6, 5, 4] | [4, 6, 6] | [7, 8, 7] | pass | FAIL | pass |
| B | c2_ears_choker | [9, 9, 8] | [5, 4, 5] | [4, 5, 3] | [4, 5, 6] | [6, 7, 6] | pass | FAIL | FAIL |
| B | c3_hand_cuff | [9, 9, 7] | [4, 4, 5] | [5, 5, 2] | [8, 8, 7] | [8, 7, 7] | pass | FAIL | pass |
| B | c4_belt_navel_hem | [9, 9, 9] | [3, 4, 5] | [6, 5, 4] | [4, 8, 7] | [7, 8, 8] | pass | FAIL | pass |
| B | c5_boot_jeanshem | [9, 9, 8] | [5, 7, 5] | [4, 2, 3] | [7, 6, 7] | [8, 7, 8] | pass | FAIL | pass |
| C | c1_face | [6, 6, 5] | [3, 4, 4] | [3, 2, 1] | [8, 7, 8] | [5, 4, 5] | pass | FAIL | FAIL |
| C | c2_ears_choker | [2, 6, 3] | [5, 4, 5] | [-3, 2, -2] | [10, 6, 8] | [2, 4, 5] | FAIL | FAIL | FAIL |
| C | c3_hand_cuff | [5, 5, 5] | [4, 4, 5] | [1, 1, 0] | [8, 6, 9] | [5, 4, 5] | FAIL | FAIL | FAIL |
| C | c4_belt_navel_hem | [5, 6, 5] | [3, 4, 5] | [2, 2, 0] | [8, 7, 8] | [4, 5, 5] | pass | FAIL | FAIL |
| C | c5_boot_jeanshem | [4, 4, 5] | [5, 7, 5] | [-1, -3, 0] | [9, 9, 9] | [4, 7, 7] | FAIL | pass | FAIL |
| D | c1_face | [5, 5, 5] | [3, 4, 4] | [2, 1, 1] | [8, 7, 9] | [5, 4, 6] | FAIL | FAIL | FAIL |
| D | c2_ears_choker | [7, 6, 5] | [5, 4, 5] | [2, 2, 0] | [8, 6, 9] | [7, 4, 6] | pass | FAIL | FAIL |
| D | c3_hand_cuff | [5, 6, 5] | [4, 4, 5] | [1, 2, 0] | [8, 9, 9] | [5, 7, 6] | FAIL | pass | FAIL |
| D | c4_belt_navel_hem | [4, 5, 4] | [3, 4, 5] | [1, 1, -1] | [9, 9, 9] | [4, 7, 7] | FAIL | pass | FAIL |
| D | c5_boot_jeanshem | [6, 4, 4] | [5, 7, 5] | [1, -3, -1] | [9, 9, 9] | [6, 7, 6] | FAIL | pass | FAIL |

### Numbers for (d), measured here

| Method | Crop | IoU 1x / 2x | Edge shift px (p95) | Edges kept / new edges near old | dE00 worst region: per-pixel mean / of region means | New edge chains / new blobs (px) | (d) |
|---|---|---|---|---|---|---|---|
| original_lanczos2x | c1_face | 0.9999 / 1.0 | 0.039 (0.0) | 0.992 / 0.998 | 0.78 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c2_ears_choker | 0.9993 / 1.0 | 0.042 (0.0) | 0.992 / 0.997 | 0.94 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c3_hand_cuff | 0.9986 / 1.0 | 0.026 (0.0) | 0.999 / 0.998 | 0.86 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c4_belt_navel_hem | 0.9991 / 1.0 | 0.046 (0.0) | 0.984 / 0.993 | 0.33 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c5_boot_jeanshem | 0.9992 / 1.0 | 0.054 (0.0) | 0.989 / 0.999 | 0.91 / - | 0 / 0 (0) | pass |
| A_cugan | c1_face | 0.9999 / 0.9998 | 0.17 (1.0) | 0.98 / 0.983 | 5.31 / 1.75 | 0 / 0 (0) | FAIL |
| A_cugan | c2_ears_choker | 0.9989 / 0.9993 | 0.133 (1.0) | 0.986 / 0.999 | 3.75 / 1.37 | 0 / 0 (0) | FAIL |
| A_cugan | c3_hand_cuff | 0.9967 / 0.9983 | 0.114 (1.0) | 0.98 / 1.0 | 3.84 / 2.13 | 0 / 0 (0) | FAIL |
| A_cugan | c4_belt_navel_hem | 0.9991 / 1.0 | 0.453 (2.0) | 0.985 / 0.864 | 7.36 / 1.66 | 4 / 0 (56) | FAIL |
| A_cugan | c5_boot_jeanshem | 0.997 / 0.9991 | 0.212 (1.0) | 0.97 / 0.976 | 3.95 / 1.98 | 0 / 0 (0) | FAIL |
| A_w2xswin | c1_face | 1.0 / 0.9999 | 0.011 (0.0) | 1.0 / 1.0 | 0.25 / 0.04 | 0 / 0 (0) | pass |
| A_w2xswin | c2_ears_choker | 0.999 / 0.9994 | 0.008 (0.0) | 1.0 / 1.0 | 0.23 / 0.03 | 0 / 0 (0) | pass |
| A_w2xswin | c3_hand_cuff | 0.997 / 0.9996 | 0.008 (0.0) | 1.0 / 1.0 | 0.19 / 0.04 | 0 / 0 (0) | pass |
| A_w2xswin | c4_belt_navel_hem | 0.9991 / 1.0 | 0.015 (0.0) | 0.989 / 0.999 | 0.07 / 0.02 | 0 / 0 (0) | pass |
| A_w2xswin | c5_boot_jeanshem | 0.9982 / 0.9998 | 0.014 (0.0) | 1.0 / 1.0 | 0.35 / 0.13 | 0 / 0 (0) | pass |
| B | c1_face | 0.9989 / 0.9988 | 0.427 (2.0) | 0.973 / 0.948 | 9.59 / 1.88 | 4 / 0 (52) | FAIL |
| B | c2_ears_choker | 0.9972 / 0.9966 | 0.347 (1.41) | 0.985 / 0.944 | 9.82 / 2.48 | 1 / 0 (14) | FAIL |
| B | c3_hand_cuff | 0.9916 / 0.9937 | 0.251 (1.0) | 0.972 / 0.974 | 5.92 / 1.25 | 1 / 0 (26) | FAIL |
| B | c4_belt_navel_hem | 0.9991 / 1.0 | 0.623 (2.24) | 0.985 / 0.736 | 7.17 / 0.99 | 9 / 2 (293) | FAIL |
| B | c5_boot_jeanshem | 0.9941 / 0.9954 | 0.437 (1.41) | 0.991 / 0.867 | 9.4 / 0.49 | 6 / 0 (66) | FAIL |
| C | c1_face | 0.9938 / 0.9937 | 0.222 (1.0) | 0.986 / 0.968 | 5.91 / 1.66 | 4 / 2 (189) | FAIL |
| C | c2_ears_choker | 0.9852 / 0.9847 | 0.283 (1.41) | 0.989 / 0.973 | 6.52 / 1.39 | 7 / 5 (306) | FAIL |
| C | c3_hand_cuff | 0.9864 / 0.9815 | 0.313 (1.0) | 0.989 / 0.985 | 9.01 / 2.15 | 1 / 0 (8) | FAIL |
| C | c4_belt_navel_hem | 0.9991 / 1.0 | 0.276 (1.41) | 0.977 / 0.955 | 5.97 / 2.25 | 9 / 0 (130) | FAIL |
| C | c5_boot_jeanshem | 0.9949 / 0.9916 | 0.244 (1.0) | 0.995 / 0.984 | 11.73 / 2.06 | 0 / 0 (0) | FAIL |
| D | c1_face | 0.9938 / 0.9937 | 0.187 (1.0) | 0.984 / 0.977 | 4.4 / 1.91 | 3 / 2 (177) | FAIL |
| D | c2_ears_choker | 0.9852 / 0.9847 | 0.25 (1.41) | 0.992 / 0.979 | 5.59 / 1.6 | 6 / 5 (294) | FAIL |
| D | c3_hand_cuff | 0.9864 / 0.9815 | 0.253 (1.0) | 0.985 / 0.996 | 6.34 / 3.14 | 0 / 0 (0) | FAIL |
| D | c4_belt_navel_hem | 0.9991 / 1.0 | 0.217 (1.0) | 0.978 / 0.944 | 2.05 / 0.8 | 0 / 0 (0) | pass |
| D | c5_boot_jeanshem | 0.9949 / 0.9916 | 0.344 (1.0) | 0.986 / 0.951 | 11.37 / 3.27 | 0 / 0 (0) | FAIL |

## What each method fails, and what would fix it

### A_cugan
- **Fails:**
  - (a): no real crispness gain on the face (gains 0, 1, −1), the choker (−1, 2, 0) or the boots (0, 0, 0).
  - (c): raters scored artefacts 3–6 on the face, choker, hand and boot.
  - (d), colour: per-pixel transition bands only. Under the region-means reading it passes, worst 2.13.
  - (d), invented structure: on c4 it draws a hard dark line along the tee hem and the top of the belt (4 new chains, 56 px), plus a dark rim on the navel ring and a lumpy ring.
- **Fix:** it is not enough on its own. It is useful as an edge base away from the tee hem, the belt top and the navel, which is what D did.

### A_w2xswin
- **Fails:**
  - (a) on every crop: it is a faithful resample that changes almost nothing.
  - (c): raters scored it as soft or blocky, like the original.
- **Fix:** none. It is a safe fill for soft paint inside another method, never the cleaner.

### B (Venice)
- **Fails:**
  - (b) on every crop. Raters saw redraws:
    - the nose stud became a ring;
    - the ear hoop has a different shape, with an extra top ring;
    - added lip, eye, lash and under-eye lines, and changed freckles;
    - the fangs are filled white;
    - the pyramid spikes became cones;
    - skin grain was added;
    - a different buckle, belt loops, an added fly zipper and leather grain;
    - a thicker, faceted navel ring;
    - extra boot gloss and a thinner outline.
  - (c) on c2: speckle on the chin and a doubled halo.
  - (d) on every crop:
    - new edge chains: 4 on the face (52 px), 9 chains and 2 blobs on c4 (293 px), 6 on the boot;
    - per-pixel colour 5.9–9.8 (region means pass, worst 2.48).
  - Silhouette IoU passes on all five, lowest 0.9916 on the hand.
  - My 8x look confirms the added lip line at the mouth corner (`look/z_mouthcorner_8x.png`) and the redrawn lashes (`look/z_eye_4x.png`).
- **Fix to try:** a frequency split, since B is the only source of real crispness. Take the low band from the original, and take B's high band only where the original already has an edge within 1 px. That drops B's invented lines, zipper, grain and colour drift.
  - Its metal must not be used, because B redraws metal. Put back C's measured geometry, with D's model interiors, for the nose stud, hoops, spikes, navel ring and buckle.
  - Keep the original's own outline band.
  - It must then be judged again blind, against the same bar.

### C (code only)
- **Fails:**
  - (a) on c2, c3 and c5.
  - (b): rater 2 gave 7, 6, 6 and 7 on c1 to c4.
  - (c) on all five: posterised skin, grey halos, jagged or doubled outline, smeared "oil paint" hand.
  - (d):
    - silhouette IoU 0.985 on c2 and 0.986 on c3, because the regenerated 5 px outline sits wider than the original;
    - per-pixel colour up to 11.7 (region means pass, worst 2.25);
    - re-inked strokes counted as new: 4 chains and 2 blobs on the face, 7 and 5 on c2, 9 chains on c4.
  - At 4x the lower lash is broken into a blob (`look/z_eye_4x.png`), and the navel ring is smeared (`look/z_navel_4x.png`).
- **Fix:** drop the re-ink and the outline regeneration. Keep only the metal geometry, which then feeds a hybrid.

### D (hybrid)
- **Fails:**
  - (a) on c1, c3, c4 and c5: gains of 0–2, so too soft. Only c2 gets 2 of 3.
  - (b) on c1 and c2: rater 2 gave 7 and 6.
  - (c) on all five: rater 2 found it posterised with grey halos on the face, with blocky spikes and jagged halos on the choker; others found it soft or waxy.
  - (d):
    - IoU 0.985 / 0.986 on c2 / c3, from the same outline regeneration as C;
    - per-pixel colour 4.4–11.4 on c1, c2, c3 and c5. Region means fail too on c3 (3.14) and c5 (3.27): the boot and outline area tone moved.
    - new strokes on the face (3 chains, 2 blobs) and the choker (6 chains, 5 blobs).
  - D passes (d) on c4 only.
- **Fix:**
  - Keep the original outline band, which fixes the IoU and the c5 tone drift.
  - Remove the posterising step. The structure-tensor smoothing in flat paint is the likely cause, so limit it to line pixels.
  - Get the crispness from the gated B high band described above, not from CUGAN. CUGAN gave raters too little gain.

## Recommendation

- Build one new method, **E**: the original's low band, plus B's high band gated to the original's edges, plus C's metal geometry with D's interiors, plus the original's outline band.
  - Trying it on the five trial crops costs nothing, because it reuses trial B's results.
  - The full image would need a tile plan for further Venice calls. Trial B paid $0.02 a call, and $0.10 of the $0.40 cap is spent. Check the tile count against what is left of the cap before any call.
- Re-run the same blind panel and the same (d) script, `final_judge/measure_d.py`, unchanged.
- Settle the colour-test reading before that run. Region means is what the trials used and what the bar's intent ("same colours") suggests.
- Until a method passes, ship nothing new.

## Files
- `clean/final_judge/measure_d.py`: the (d) checks; thresholds are in its header.
- `clean/final_judge/regmean.py`: the region-mean colour reading.
- `clean/final_judge/worst.py`: the worst region in detail, and the blurred colour drift.
- `clean/final_judge/tally.py`, `raters.json`, `tally.json`: the decoded rater tally.
- `clean/final_judge/metrics_d.json`, `regions_detail.json`: all the numbers.
- `clean/final_judge/look/`:
  - diagnostic maps and sheets;
  - 1x strips (`x1_*`);
  - 2x (`z_cuff_2x`);
  - 4x (`z_eye_4x`, `z_choker_4x`, `z_navel_4x`);
  - 8x (`z_brow_8x`, `z_mouthcorner_8x`).
  - I looked at all of them before writing this.
