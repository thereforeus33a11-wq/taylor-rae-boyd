# Clean master: judging round 2, trial G (10 Dec)

## Result: no winner

None of the four methods passes the pre-registered bar. Nothing ships from this round, so no 2x master is built and his phone keeps the current finals.

The owner's complaint still stands, and he is right. **The face is exactly where every method fails.** G2 (and GE, which is the same picture to the eye) passes every test on the other four crops: ears and choker, hand and cuff, belt and navel, boot. On the face, raters saw too little gain and rater 3 still saw the smudge. E is the only option that clears the smudge on the face, but it does so by redrawing his face.

- **Bar** (fixed before the results, the same as `JUDGE.md`, unchanged here): a method passes only if, on all five crops:
  - (a) at least 2 of 3 raters score it 2+ points crisper than the original;
  - (b) every rater scores it 8+ for faithful;
  - (c) no rater scores it below 7 for artefacts;
  - (d) silhouette IoU is 0.99+, edge shift is under 1 px at 1x, mean ΔE2000 per region is 3 or less, and no structure is invented.
- **Methods** (the key is decoded from `clean/judge_G_key.json`; every option file's sha256 matches the key, and every method option is pixel-identical to its trial output, checked by `judge_G/score/verify_opts.py`):

  | Code | What it is |
  |---|---|
  | G1 | GPU faithful redraw, conservative (light redraw, strong tile hold), behind an edge gate, with the cleaned metal and the rebuilt outline |
  | G2 | The same, a little stronger |
  | GE | G2's redraw behind E's stricter agreement gate. It differs from G2 by 0.1 levels on average at most, and raters scored it the same as G2 on every crop |
  | E | Original low band + the upscale service's high band gated to the original's edges + cleaned metal + the original outline band (the trial crops, from `clean/trial_E`) |
  | original | Lanczos 2x of the final; the control |

- **Result for each method:**

  | Method | (a) crisper | (b) faithful | (c) artefacts | (d) numbers |
  |---|---|---|---|---|
  | G1 | fails c1 | passes | fails c1, c5 | passes all five |
  | G2 | fails c1 | passes | fails c1 | passes all five |
  | GE | fails c1 | passes | fails c1 | passes all five |
  | E | passes all five | fails c1, c2, c5 | fails c1, c2, c3 | fails c1, c2 (per-pixel colour); passes all five under region means |

- **Nearest miss: G2 / GE.** They fail on the face crop only, and on two counts:
  - (a): crisp gains over the original are +1, +2 and +1. Only one rater, not two, sees a 2-point gain.
  - (c): rater 3 scored artefacts 5, because the smudge is still there.
  - Everything else on the face passes: faithful 9, 9, 10; (d) passes with margin.
- **E** has the crispness (mean 7.87, a gain of 3 to 5 on almost every score) but redraws the face and the mouth: a new lip line, a heavier lower lid on his right eye, a lid-crease arc, a reshaped nose stud, extra hair strands, doubled lip and fang lines on c2, and ringing and grain on the hand. Every rater marked it down for that on c1.

## How the tally was done

- **Rater scores:** decoded with the key. "Original" is `original_lanczos2x` on the same crop, and gain is the method's crisp score minus the original's for the same rater. Script: `judge_G/score/tally_G.py` (the round 1 `tally.py` with only the key path and method list changed), with the raw scores in `judge_G/score/raters.json`.
- **Means over 15 scores** (crisp / faithful / artefacts):

  | Method | Crisp | Faithful | Artefacts |
  |---|---|---|---|
  | E | 7.87 | 7.67 | 6.60 |
  | G2 | 6.13 | 9.20 | 7.47 |
  | GE | 6.13 | 9.20 | 7.47 |
  | G1 | 6.00 | 9.20 | 7.40 |
  | original | 3.80 | 9.67 | 5.67 |

- **Ship picks:**

  | Crop | Rater 1 | Rater 2 | Rater 3 |
  |---|---|---|---|
  | c1 face | G2 | E | E |
  | c2 ears and choker | G2 | E | G2 |
  | c3 hand and cuff | G2 | G2 | G2 |
  | c4 belt and navel | E | E | E |
  | c5 boot | G1 | E | E |

  The two raters who picked E for the face both said why it was the only choice ("the only option that removes the face smudge") and both said it changes the face. Rater 3 wrote: "No option fully passes for this crop."
- **All three raters found the original by softness and blocking**, and its artefact scores (3 to 7, mean 5.67) are below the bar again. So bar (c) asks for a result visibly cleaner than the source, which is the point of the job.
- **Raters noticed the near-duplicates.** They reported G1 = G2 = GE as pixel-identical or nearly so on most crops, which is accurate (largest G1–G2 difference 13 to 29 levels, G2–GE 3 to 11).

## How (d) was measured

I ran the judge's own script, `clean/final_judge/measure_d.py`, with only the method list and output paths changed (copy: `judge_G/score/measure_d.py`; colour by region means: `judge_G/score/regmean.py`). Thresholds, background seeds, Canny settings, k-means regions and the invented-structure rules are unchanged; the diff is three lines. I did not reuse trial G's own numbers, though mine agree with them to the last digit.

- **Original:** the crop of `final_E2_MB.png`, in the boxes from `clean/crops/crops.json`. Each method is compared through its own 1x output, and silhouette is also compared at 2x against a Lanczos 2x of the original.
- **Colour:** both readings are reported, as in round 1. The verdict does not depend on which one is used, because E fails (b) and (c) anyway and G passes both.
- **Control:** the Lanczos 2x of the original passes (d) on all five crops (IoU 0.9986 or more, shift 0.054 px or less, worst region ΔE 0.94).
- **The (d) script did not flag E's new lip line or lid crease.** Both sit within 2 px of a faint edge in the original at 1x, which the invented-structure rule treats as "near an existing edge". Raters caught them under (b), and so did I at 4x (`judge_G/score/look/c1_eye_orig_G2_E_4x.png`). The rule is not changed here, because the bar is fixed.
- **Diagnostic maps:** `judge_G/score/look/diag_<crop>_<method>.png` (magenta = new edge, yellow = new blob, cyan = lost edge, red = silhouette change).

## Tables

### Raters, by method and crop (rater 1, 2, 3)

| Method | Crop | Crisp (3 raters) | Original crisp | Gain | Faithful | Artefacts | a | b | c |
|---|---|---|---|---|---|---|---|---|---|
| G1 | c1_face | [5, 6, 4] | [4, 4, 3] | [1, 2, 1] | [9, 9, 10] | [7, 7, 5] | FAIL | pass | FAIL |
| G1 | c2_ears_choker | [6, 6, 7] | [4, 3, 4] | [2, 3, 3] | [9, 9, 9] | [8, 8, 8] | pass | pass | pass |
| G1 | c3_hand_cuff | [6, 8, 8] | [4, 4, 4] | [2, 4, 4] | [9, 9, 9] | [8, 8, 8] | pass | pass | pass |
| G1 | c4_belt_navel_hem | [6, 5, 5] | [4, 3, 3] | [2, 2, 2] | [9, 9, 10] | [8, 8, 7] | pass | pass | pass |
| G1 | c5_boot_jeanshem | [6, 7, 5] | [4, 4, 5] | [2, 3, 0] | [9, 9, 10] | [8, 7, 6] | pass | pass | FAIL |
| G2 | c1_face | [5, 6, 4] | [4, 4, 3] | [1, 2, 1] | [9, 9, 10] | [7, 7, 5] | FAIL | pass | FAIL |
| G2 | c2_ears_choker | [6, 6, 8] | [4, 3, 4] | [2, 3, 4] | [9, 9, 9] | [8, 8, 8] | pass | pass | pass |
| G2 | c3_hand_cuff | [6, 8, 8] | [4, 4, 4] | [2, 4, 4] | [9, 9, 9] | [8, 8, 8] | pass | pass | pass |
| G2 | c4_belt_navel_hem | [6, 5, 5] | [4, 3, 3] | [2, 2, 2] | [9, 9, 10] | [8, 8, 7] | pass | pass | pass |
| G2 | c5_boot_jeanshem | [6, 7, 6] | [4, 4, 5] | [2, 3, 1] | [9, 9, 10] | [8, 7, 7] | pass | pass | pass |
| GE | c1_face | [5, 6, 4] | [4, 4, 3] | [1, 2, 1] | [9, 9, 10] | [7, 7, 5] | FAIL | pass | FAIL |
| GE | c2_ears_choker | [6, 6, 8] | [4, 3, 4] | [2, 3, 4] | [9, 9, 9] | [8, 8, 8] | pass | pass | pass |
| GE | c3_hand_cuff | [6, 8, 8] | [4, 4, 4] | [2, 4, 4] | [9, 9, 9] | [8, 8, 8] | pass | pass | pass |
| GE | c4_belt_navel_hem | [6, 5, 5] | [4, 3, 3] | [2, 2, 2] | [9, 9, 10] | [8, 8, 7] | pass | pass | pass |
| GE | c5_boot_jeanshem | [6, 7, 6] | [4, 4, 5] | [2, 3, 1] | [9, 9, 10] | [8, 7, 7] | pass | pass | pass |
| E | c1_face | [8, 9, 8] | [4, 4, 3] | [4, 5, 5] | [5, 7, 5] | [7, 7, 6] | pass | FAIL | FAIL |
| E | c2_ears_choker | [8, 8, 9] | [4, 3, 4] | [4, 5, 5] | [6, 8, 7] | [6, 7, 5] | pass | FAIL | FAIL |
| E | c3_hand_cuff | [8, 7, 5] | [4, 4, 4] | [4, 3, 1] | [8, 8, 10] | [6, 4, 5] | pass | pass | FAIL |
| E | c4_belt_navel_hem | [8, 8, 8] | [4, 3, 3] | [4, 5, 5] | [8, 9, 9] | [7, 8, 7] | pass | pass | pass |
| E | c5_boot_jeanshem | [8, 8, 8] | [4, 4, 5] | [4, 4, 3] | [7, 9, 9] | [7, 9, 8] | pass | FAIL | pass |

### Numbers for (d), measured here

| Method | Crop | IoU 1x / 2x | Edge shift px (p95) | Edges kept / new edges near old | dE00 worst region: per-pixel mean / of region means | New edge chains / new blobs (px) | (d) |
|---|---|---|---|---|---|---|---|
| original_lanczos2x | c1_face | 0.9999 / 1.0 | 0.039 (0.0) | 0.992 / 0.998 | 0.78 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c2_ears_choker | 0.9993 / 1.0 | 0.042 (0.0) | 0.992 / 0.997 | 0.94 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c3_hand_cuff | 0.9986 / 1.0 | 0.026 (0.0) | 0.999 / 0.998 | 0.86 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c4_belt_navel_hem | 0.9991 / 1.0 | 0.046 (0.0) | 0.984 / 0.993 | 0.33 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c5_boot_jeanshem | 0.9992 / 1.0 | 0.054 (0.0) | 0.989 / 0.999 | 0.91 / - | 0 / 0 (0) | pass |
| G1 | c1_face | 0.9999 / 1.0 | 0.113 (1.0) | 0.98 / 1.0 | 1.91 / 0.31 | 0 / 0 (0) | pass |
| G1 | c2_ears_choker | 0.9992 / 0.9999 | 0.159 (1.0) | 0.985 / 0.999 | 2.54 / 0.89 | 0 / 0 (0) | pass |
| G1 | c3_hand_cuff | 0.9979 / 0.9998 | 0.102 (1.0) | 0.989 / 0.995 | 1.90 / 0.96 | 0 / 0 (0) | pass |
| G1 | c4_belt_navel_hem | 0.9991 / 1.0 | 0.199 (1.0) | 0.943 / 0.979 | 1.62 / 0.43 | 0 / 0 (0) | pass |
| G1 | c5_boot_jeanshem | 0.9986 / 0.9999 | 0.112 (1.0) | 0.974 / 0.969 | 1.21 / 0.53 | 0 / 0 (0) | pass |
| G2 | c1_face | 0.9999 / 1.0 | 0.126 (1.0) | 0.971 / 1.0 | 2.00 / 0.39 | 0 / 0 (0) | pass |
| G2 | c2_ears_choker | 0.9992 / 0.9999 | 0.164 (1.0) | 0.983 / 0.997 | 2.65 / 1.02 | 0 / 0 (0) | pass |
| G2 | c3_hand_cuff | 0.9979 / 0.9998 | 0.113 (1.0) | 0.989 / 0.994 | 2.02 / 0.95 | 0 / 0 (0) | pass |
| G2 | c4_belt_navel_hem | 0.9991 / 1.0 | 0.204 (1.0) | 0.962 / 0.978 | 1.68 / 0.44 | 0 / 0 (0) | pass |
| G2 | c5_boot_jeanshem | 0.9986 / 0.9999 | 0.120 (1.0) | 0.971 / 0.98 | 1.26 / 0.51 | 0 / 0 (0) | pass |
| GE | c1_face | 0.9999 / 1.0 | 0.126 (1.0) | 0.971 / 1.0 | 2.00 / 0.39 | 0 / 0 (0) | pass |
| GE | c2_ears_choker | 0.9992 / 0.9999 | 0.164 (1.0) | 0.983 / 0.997 | 2.64 / 1.02 | 0 / 0 (0) | pass |
| GE | c3_hand_cuff | 0.9979 / 0.9998 | 0.112 (1.0) | 0.989 / 0.994 | 2.01 / 0.95 | 0 / 0 (0) | pass |
| GE | c4_belt_navel_hem | 0.9991 / 1.0 | 0.189 (1.0) | 0.964 / 0.983 | 1.48 / 0.41 | 0 / 0 (0) | pass |
| GE | c5_boot_jeanshem | 0.9986 / 0.9999 | 0.120 (1.0) | 0.971 / 0.98 | 1.26 / 0.51 | 0 / 0 (0) | pass |
| E | c1_face | 0.9999 / 0.9999 | 0.257 (1.0) | 0.968 / 0.986 | 3.82 / 0.90 | 0 / 0 (0) | FAIL per pixel, pass by region means |
| E | c2_ears_choker | 0.9993 / 0.9998 | 0.208 (1.0) | 0.986 / 0.997 | 3.69 / 0.62 | 0 / 0 (0) | FAIL per pixel, pass by region means |
| E | c3_hand_cuff | 0.9986 / 1.0 | 0.134 (1.0) | 0.982 / 0.994 | 2.25 / 0.61 | 0 / 0 (0) | pass |
| E | c4_belt_navel_hem | 0.9991 / 1.0 | 0.316 (1.0) | 0.949 / 0.963 | 2.02 / 0.83 | 0 / 0 (0) | pass |
| E | c5_boot_jeanshem | 0.9991 / 1.0 | 0.205 (1.0) | 0.977 / 0.963 | 0.93 / 0.69 | 0 / 0 (0) | pass |

## What each method fails, and what would fix it

### G2 and GE (nearest miss)
- **Fails, on c1 (face) only:**
  - (a): gains +1, +2, +1. It needs one more rater to see a 2-point gain.
  - (c): rater 3 scored artefacts 5 ("still smudged"); raters 1 and 2 gave 7.
- **Passes:** (b) on all five (9 to 10), (a) and (c) on c2 to c5, and (d) on all five under both colour readings.
- **What I saw at 2x and 4x** (`judge_G/score/look/c1_orig_G2_E.png`, `c1_eye_orig_G2_E_4x.png`): the brow stud, nose stud and ear hoop are cleaner, and the skin is a touch cleaner. The lashes, lid lines, brows, freckle edges, the lip corner and the fangs are almost as soft as the original. That matches trial G's own note: the lock keeps the original's band below σ 1.6 at 2x, and that band is where the face's softness lives.
- **Smallest change that would fix it:** a stronger redraw **on the face only**, with everything else left as G2.
  1. On the pod, redraw the face window again with the stronger settings trial G already proposed: redraw strength 0.50 to 0.55 (from 0.40), line-art control 1.0, tile control 0.6 (from 0.8).
  2. In the lock, split the bands at σ 1.0 instead of 1.6 at 2x, inside the face region only, so that the cleaner redraw supplies the lash, lid, brow, freckle and fang edges. Keep the same edge gate (the original has an edge within 1 px), the same 7×7 range clamp, the same metal step and the same outline band.
  3. Before the panel, look at the mouth corner, the lower lid on his right eye, and the lashes at 8x for exactly the faults that sank E: a new lip line, a lid-crease arc, a heavier lower lid, extra hair strands. If any appears, tighten the gate on the face to E's agreement gate (GE's) and lower the strength to 0.50.
  4. Re-run the judge's (d) script unchanged, then the same blind panel on all five crops (c2 to c5 are G2's pixels and should score as before).
  - This costs about one queued pod job of a couple of minutes on the clean-G setup already on pod B, under `/root/art/clean_G`.
  - In the full master, "face region" means the head window (face, brows, lashes, freckles, mouth, fangs, brow stud, nose stud), feathered into G2 over 32 px at 2x.

### G1
- **Fails:** the same as G2 on c1 ((a) +1/+2/+1, (c) rater 3 gave 5), plus (c) on c5: rater 3 gave 6 for the boot and took G1 for "the noisy original", because the boot keeps some compression mottling.
- **Fix:** none needed separately. G2 is G1 with a slightly stronger redraw and scored at least as well everywhere, so G1 is dropped.

### E
- **Fails:**
  - (b) on c1 (5, 7, 5), c2 (6, 8, 7) and c5 (7, 9, 9). Raters saw a new lip shape and lip line, a heavier lower lid on his right eye, a reshaped nose stud, extra hair strands, redrawn lips and fangs with doubled lines on c2, and painterly brush texture on the jeans and boot. I see the lid-crease arc and the lip line too at 4x.
  - (c) on c1 (rater 3: 6), c2 (rater 1: 6, rater 3: 5) and c3 (6, 4, 5: dark ringing along the outlines and grain on the skin).
  - (d) per-pixel colour on c1 (3.82) and c2 (3.69); it passes under region means (worst 0.90).
- **Passes:** (a) on all five; it is the only method raters found clearly crisper on the face.
- **Fix:** none that keeps it E. Its crispness comes from a high band that redraws lines near the original's edges, and the edge gate cannot stop a new line that sits within a pixel of an old one. Use G's face fix above instead.

## Recommendation

- **Ship nothing new yet.** The current finals stay on his phone; no 2x master is built from this round.
- **Build G3 = G2 everywhere, with the stronger face redraw above** (one pod job), then run the same (d) script unchanged and the same blind panel on all five crops. G2 already passes everything off the face, so the face is the whole remaining job, and it is the part the owner asked about.
- If G3 passes, build the full master from G3 (2x and 1x, with the 1x held to the original as in `APPLY.md`) into `clean/master_G`, then the check and the sheet into `clean/sheet_G`.

## Files
- `clean/judge_G/score/raters.json`: the three raters' scores as given.
- `clean/judge_G/score/tally_G.py`, `tally.json`: the decoded tally.
- `clean/judge_G/score/verify_opts.py`: key hash check and option-to-trial identity check.
- `clean/judge_G/score/measure_d.py`, `regmean.py`, `metrics_d.json`: the (d) checks (the judge's script, method list and paths only changed).
- `clean/judge_G/score/look/`: diagnostic maps (`diag_*`), the face strip at 2x (`c1_orig_G2_E.png`) and the eye at 4x (`c1_eye_orig_G2_E_4x.png`). I looked at the face strip and the eye zoom before writing this.
