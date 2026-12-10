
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
    - per-pixel colour 5.9–9.8;
    - IoU 0.9916 on the hand.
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
  - It costs $0 more if it reuses the five trial-B results.
  - The full image needs about 15–24 more Venice tiles, at about $0.02 each, which fits inside this workflow's $0.40 cap.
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
