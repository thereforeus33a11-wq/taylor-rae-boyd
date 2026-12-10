# Clean master: judging round 3, trial G3 (10 Dec)

## Result: G3b wins

**G3b passes the pre-registered bar on all five crops, and it is the winner.** G3a and G2 also pass. G3b has the best crisp score overall (mean 8.07) and the best on the face (8, 8, 9 against the original's 5, 5, 5). It is as faithful as G3a (9 from every rater on every crop), and no rater scored its artefacts below 8.

This is the first round with a passing method. Read the caveat below before you trust the face result too far. **The pass on the face is real but narrow, and it rests partly on a change in how the panel scored.**

- **Bar** (fixed before the results, the same as `JUDGE.md` and `JUDGE_G.md`, unchanged here): a method passes only if, on all five crops:
  - (a) at least 2 of 3 raters score it 2+ points crisper than the original;
  - (b) every rater scores it 8+ for faithful;
  - (c) no rater scores it below 7 for artefacts;
  - (d) silhouette IoU is 0.99+, edge shift is under 1 px at 1x, mean ΔE2000 per region is 3 or less (under both colour readings), and no structure is invented.
- **Methods** (decoded from `clean/judge_G3_key.json`):
  - Every option file's sha256 matches the key.
  - Every method option is pixel-identical to its trial output.
  - G2's five options have the same sha256 as in round 2, so these are the same G2 pixels that failed last time.
  - Checked by `judge_G3/score/verify_opts_G3.py`.

  | Code | What it is |
  |---|---|
  | G3a | G2 everywhere, with a stronger redraw inside a face and head window: redraw strength 0.50, tile control 0.6, line-art control 1.0, and the lock's band split at σ 1.0 at 2x (G2 uses 1.6). It also fixes the nose-stud colour and the band under the ear hoops |
  | G3b | The same as G3a, with redraw strength 0.55 |
  | G2 | Round 2's nearest miss, unchanged; the reference |
  | original | Lanczos 2x of the final; the control |

  - c3, c4 and c5 are G2's own files in all three methods (byte-identical), because the face window does not reach them.
  - On c1 and c2, G3a and G3b differ from G2 by up to 84–85 levels (at the ear hoops) and from each other by up to 19 levels (mean 0.17–0.34).

- **Result for each method:**

  | Method | (a) crisper | (b) faithful | (c) artefacts | (d) numbers | Verdict |
  |---|---|---|---|---|---|
  | **G3b** | passes all five | passes all five (9 everywhere) | passes all five (min 8) | passes all five | **PASS, winner** |
  | G3a | passes all five | passes all five (9 everywhere) | passes all five (min 8) | passes all five | PASS |
  | G2 | passes all five | passes all five (min 8) | passes all five (min 8) | passes all five | PASS (it failed c1 in round 2 on the same pixels; see the caveat) |

- **Why G3b and not G3a:**
  - **Crisp:** G3b's mean crisp is 8.07; G3a and G2 both score 7.93.
  - **The face:** this is the whole difference. On c1, G3b scores 8, 8, 9 and G3a scores 8, 7, 8.
  - **Ship picks:** two of three raters picked G3b to ship for the face.
  - **The tie rule** (ties go to the most faithful) is not needed: G3b leads on crisp, and G3a and G3b are tied on faithful anyway (9.00 each).

## Caveat: the panel moved, not just the picture

1. **The same G2 face scored very differently.**
   - Round 2, with E in the line-up, gave G2's c1 crisp 5, 6, 4 and artefacts 7, 7, 5, so it failed.
   - This round, the byte-identical G2 c1 gets crisp 8, 7, 8 and artefacts 8, 8, 8, so it passes.
   - The original also moved, from 4, 4, 3 to 5, 5, 5.
   - The likeliest cause is anchoring. In round 2, E (much crisper, but redrawn) set the top of the scale. Here the line-up was the original plus three near-identical cleaned versions, so every cleaned version looks clearly crisper by comparison.
   - The bar itself did not change. It compares against the original, not against the other options, so the pass is valid under the rules. But the jump from failing to passing on c1 is mostly a panel effect, not the G3 change.
2. **All three raters said they could not view the crops zoomed** (their task did not allow writing files). They judged at 2x full size, backed by pixel measurements. That makes small-scale faults (a doubled lash, a new lid line) less likely to be caught under (b). I checked for those myself (point 4).
3. **G3's own gain over G2 on the face is small:**
   - +1 crisp from two of three raters (rater 2: 7 to 8, rater 3: 8 to 9);
   - the same score from rater 1.
   - Trial G3's sharpness proxy agrees: high-frequency energy on the original's own face edges is +15 % for G2, +17 % for G3a and +22 % for G3b over the original.
4. **What I saw** (my own sheets, `judge_G3/score/look/c1_full_2x.png`, `c1_4x_q_*.png`, `c2_mouth_4x.png`; orig, G2, G3a and G3b at 4x nearest neighbour):
   - **Clearly cleaner than the original:** the nose stud, the brow stud, the ear hoop (G3 also removes G2's doubled inner rim) and the fang outlines.
   - **A little firmer than G2:** the upper lid line and lashes on his left eye.
   - **Still close to the original's softness:** the brows, the freckle edges, the lower lids and the lip line.
   - **Nothing invented:** no new lip line, no lid crease, no heavier lower lid, no extra hair strands, no doubled fang or lip lines, and the same freckle count and positions. E's faults are absent.
   - **One thing inherited from G2:** the nose stud is C's traced shape, crisper and a touch more wedge-like than the original's soft blob. Every rater scored faithful 8 or 9 with it.

**Plainly:** G3b is the best result so far, it passes the bar, and it does not change his face. The face is cleaner, not dramatically sharper. The lock keeps the original's lowest band (below σ 1.0 at 2x), and that is where much of the softness of the lashes, brows and freckles lives. So this approach is near its ceiling for the face. If the owner looks at the face at 2x and still calls the lashes, brows and freckles smudged, he will be right. Another notch of redraw strength will not fix that safely: E showed what happens when the redraw is allowed to draw.

## How the tally was done

- **Rater scores:** decoded with the key. "Original" is `original_lanczos2x` on the same crop, and gain is the method's crisp score minus the original's for the same rater.
  - Script: `judge_G3/score/tally_G3.py` (round 2's `tally_G.py` with only the key path and method list changed).
  - Raw scores: `judge_G3/score/raters.json`.
  - Output: `judge_G3/score/tally.json`.
- **Means over 15 scores** (crisp / faithful / artefacts):

  | Method | Crisp | Faithful | Artefacts |
  |---|---|---|---|
  | **G3b** | **8.07** | 9.00 | 8.53 |
  | G3a | 7.93 | 9.00 | 8.67 |
  | G2 | 7.93 | 8.73 | 8.40 |
  | original | 5.20 | 10.00 | 6.67 |

- **Ship picks:**

  | Crop | Rater 1 | Rater 2 | Rater 3 |
  |---|---|---|---|
  | c1 face | G3a | **G3b** | **G3b** |
  | c2 ears and choker | G3a | G3b | G2 |
  | c3 hand and cuff | G3a* | G3a* | G3a* |
  | c4 belt and navel | G3a* | G3a* | G3a* |
  | c5 boot | G3b* | G3b* | G3b* |

  \* On c3 to c5 the three methods are byte-identical, so the pick is just whichever came first. All three raters said "any of them".
- **Rater notes worth keeping:**
  - **Rater 1** chose G3a on c1 and c2 as "closest to the original". It said G3b (its option 4 on c1) "has a little more high-frequency edge noise", and still scored its artefacts 8.
  - **Rater 2** found G3b "the sharpest eyes, lashes and freckles", and found G2 "reshapes the hoop earring" (the doubled rim that G3 fixed).
  - **Rater 3** found G3b "the crispest eyes, lash flick, fangs and nose stud, with no visible halos".
  - **All three** said the jaw-line specks in c2 are in the original too, which is right: G3 keeps them as they are.
- **All three raters found the original** by softness. Its artefact scores are 6 to 7 (mean 6.67), below the cleaned versions, as before.

## How (d) was measured

I ran the judge's own script, `clean/judge_G/score/measure_d.py` (round 2's copy of `clean/final_judge/measure_d.py`), with only the method list and output paths changed.
- Copy: `judge_G3/score/measure_d.py`. Colour by region means: `judge_G3/score/regmean.py`.
- The diff is three lines in each.
- Thresholds, background seeds, Canny settings, k-means regions and the invented-structure rules are unchanged.
- I did not reuse trial G3's own numbers. Mine agree with them to the last digit, and G2's agree with `JUDGE_G.md` to the last digit.

- **Original:** the crop of `final_E2_MB.png`, in the boxes from `clean/crops/crops.json`. Each method is compared through its own 1x output, and silhouette is also compared at 2x against a Lanczos 2x of the original.
- **Control:** the Lanczos 2x of the original passes (d) on all five crops (IoU 0.9986 or more, shift 0.054 px or less, worst region ΔE 0.94).
- **Diagnostic maps:** `judge_G3/score/look/diag_<crop>_<method>.png` (magenta = new edge, yellow = new blob, cyan = lost edge, red = silhouette change). None shows a new chain or blob.
- **As in round 2, the invented-structure rule cannot catch a new line drawn within about 2 px of a faint original edge.** I checked for exactly that by eye at 4x (above) and found none.

## Tables

### Raters, by method and crop (rater 1, 2, 3)

| Method | Crop | Crisp (3 raters) | Original crisp | Gain | Faithful | Artefacts | a | b | c |
|---|---|---|---|---|---|---|---|---|---|
| G3b | c1_face | [8, 8, 9] | [5, 5, 5] | [3, 3, 4] | [9, 9, 9] | [8, 9, 8] | pass | pass | pass |
| G3b | c2_ears_choker | [8, 8, 8] | [5, 4, 5] | [3, 4, 3] | [9, 9, 9] | [8, 9, 8] | pass | pass | pass |
| G3b | c3_hand_cuff | [8, 8, 8] | [6, 5, 5] | [2, 3, 3] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G3b | c4_belt_navel_hem | [8, 8, 8] | [6, 5, 6] | [2, 3, 2] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G3b | c5_boot_jeanshem | [8, 8, 8] | [6, 5, 5] | [2, 3, 3] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G3a | c1_face | [8, 7, 8] | [5, 5, 5] | [3, 2, 3] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G3a | c2_ears_choker | [8, 8, 8] | [5, 4, 5] | [3, 4, 3] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G3a | c3_hand_cuff | [8, 8, 8] | [6, 5, 5] | [2, 3, 3] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G3a | c4_belt_navel_hem | [8, 8, 8] | [6, 5, 6] | [2, 3, 2] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G3a | c5_boot_jeanshem | [8, 8, 8] | [6, 5, 5] | [2, 3, 3] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G2 | c1_face | [8, 7, 8] | [5, 5, 5] | [3, 2, 3] | [8, 8, 9] | [8, 8, 8] | pass | pass | pass |
| G2 | c2_ears_choker | [8, 8, 8] | [5, 4, 5] | [3, 4, 3] | [8, 8, 9] | [8, 8, 8] | pass | pass | pass |
| G2 | c3_hand_cuff | [8, 8, 8] | [6, 5, 5] | [2, 3, 3] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G2 | c4_belt_navel_hem | [8, 8, 8] | [6, 5, 6] | [2, 3, 2] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |
| G2 | c5_boot_jeanshem | [8, 8, 8] | [6, 5, 5] | [2, 3, 3] | [9, 9, 9] | [9, 9, 8] | pass | pass | pass |

For comparison, round 2's G2 c1 (the same pixels) scored crisp [5, 6, 4] against an original of [4, 4, 3], and artefacts [7, 7, 5].

### Numbers for (d), measured here

| Method | Crop | IoU 1x / 2x | Edge shift px (p95) | Edges kept / new edges near old | dE00 worst region: per-pixel mean / of region means | New edge chains / new blobs (px) | (d) |
|---|---|---|---|---|---|---|---|
| original_lanczos2x | c1_face | 0.9999 / 1.0 | 0.039 (0.0) | 0.992 / 0.998 | 0.78 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c2_ears_choker | 0.9993 / 1.0 | 0.042 (0.0) | 0.992 / 0.997 | 0.94 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c3_hand_cuff | 0.9986 / 1.0 | 0.026 (0.0) | 0.999 / 0.998 | 0.86 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c4_belt_navel_hem | 0.9991 / 1.0 | 0.046 (0.0) | 0.984 / 0.993 | 0.33 / - | 0 / 0 (0) | pass |
| original_lanczos2x | c5_boot_jeanshem | 0.9992 / 1.0 | 0.054 (0.0) | 0.989 / 0.999 | 0.91 / - | 0 / 0 (0) | pass |
| G3b | c1_face | 0.9999 / 0.9999 | 0.120 (1.0) | 0.975 / 0.993 | 1.78 / 0.26 | 0 / 0 (0) | pass |
| G3b | c2_ears_choker | 0.9992 / 0.9998 | 0.148 (1.0) | 0.982 / 0.996 | 2.36 / 0.87 | 0 / 0 (0) | pass |
| G3b | c3_hand_cuff | 0.9979 / 0.9998 | 0.113 (1.0) | 0.989 / 0.994 | 2.02 / 0.95 | 0 / 0 (0) | pass |
| G3b | c4_belt_navel_hem | 0.9991 / 1.0 | 0.204 (1.0) | 0.962 / 0.978 | 1.68 / 0.44 | 0 / 0 (0) | pass |
| G3b | c5_boot_jeanshem | 0.9986 / 0.9999 | 0.120 (1.0) | 0.971 / 0.98 | 1.26 / 0.51 | 0 / 0 (0) | pass |
| G3a | c1_face | 0.9999 / 0.9999 | 0.109 (1.0) | 0.98 / 1.0 | 1.73 / 0.20 | 0 / 0 (0) | pass |
| G3a | c2_ears_choker | 0.9992 / 0.9998 | 0.144 (1.0) | 0.986 / 1.0 | 2.34 / 0.88 | 0 / 0 (0) | pass |
| G3a | c3_hand_cuff | 0.9979 / 0.9998 | 0.113 (1.0) | 0.989 / 0.994 | 2.02 / 0.95 | 0 / 0 (0) | pass |
| G3a | c4_belt_navel_hem | 0.9991 / 1.0 | 0.204 (1.0) | 0.962 / 0.978 | 1.68 / 0.44 | 0 / 0 (0) | pass |
| G3a | c5_boot_jeanshem | 0.9986 / 0.9999 | 0.120 (1.0) | 0.971 / 0.98 | 1.26 / 0.51 | 0 / 0 (0) | pass |
| G2 | c1_face | 0.9999 / 1.0 | 0.126 (1.0) | 0.971 / 1.0 | 2.00 / 0.39 | 0 / 0 (0) | pass |
| G2 | c2_ears_choker | 0.9992 / 0.9999 | 0.164 (1.0) | 0.983 / 0.997 | 2.65 / 1.02 | 0 / 0 (0) | pass |
| G2 | c3_hand_cuff | 0.9979 / 0.9998 | 0.113 (1.0) | 0.989 / 0.994 | 2.02 / 0.95 | 0 / 0 (0) | pass |
| G2 | c4_belt_navel_hem | 0.9991 / 1.0 | 0.204 (1.0) | 0.962 / 0.978 | 1.68 / 0.44 | 0 / 0 (0) | pass |
| G2 | c5_boot_jeanshem | 0.9986 / 0.9999 | 0.120 (1.0) | 0.971 / 0.98 | 1.26 / 0.51 | 0 / 0 (0) | pass |

On the face and ears, G3's colour is closer to the original than G2's (c1 worst region 1.78 against 2.00; c2 2.36 against 2.65), mostly because of the nose-stud and hoop fixes.

## What each method fails, and what would fix it

### G3b (winner)
- **Fails:** nothing in the bar.
- **Weak spot:** the face is only a little crisper than G2, by one rater point from two raters and +22 % against +15 % on the sharpness proxy. The lashes, brows, lower lids and freckle edges are still close to the original's softness at 2x.

### G3a
- **Fails:** nothing. It is one crisp point below G3b on the face from two raters, and is slightly the least changed from the original.
- **Use:** it is the fallback if the owner finds G3b's lash and lid lines too firm.

### G2
- **Fails:** nothing this round, although it failed c1 in round 2 on the same pixels (see the caveat).
- **Not chosen:** it scores below G3b on crisp and below both G3 options on faithful (8 on c1 and c2 from raters 1 and 2), and it keeps the doubled inner hoop rim that G3 fixed.

## Recommendation

1. **Build the full master from G3b.**
   - **Outside the head window: G2's settings.** G2 has only been run on the five crops so far, so a whole-image G2 redraw is needed. That is one queued pod job on the clean_G setup, track clean-G3 or the next one.
   - **Inside the head window: G3b.** Same window box (core 850, 232, 1086, 470; 16 px feather at 1x), the same lock and the same compose.
   - **1x:** held to the original as in `APPLY.md`.
   - **Where it goes:** into `clean/master_G3`, then the check and the owner's sheet into `clean/sheet_G3`.
2. **Show the owner the face at 2x, original next to G3b, and ask him directly whether the face still reads smudged.**
   - Do not oversell it: piercings, metal, hoops, fangs and line work off the face are clearly cleaner, and the face is cleaner but only modestly sharper.
3. **If he says the face is still smudged, stop turning the redraw up.** This approach is near its ceiling there, because it keeps the original's own low band. The most promising different approach is a **re-ink of the face's line work from the original's own lines**:
   - **Lines:** trace the centrelines of the lashes, the lid lines, the brow edges, the lip line and the fang outlines from the original at 1x. Fit clean strokes to them with the original's measured width and colour, render them crisp at 2x, and lay them over G3b's skin.
   - **Freckles:** do the same as clean discs, at their measured positions, sizes and colours.
   - **Why it is safe:** it is deterministic, so it cannot invent a line (every stroke comes from an existing one), and it is crisp by construction. (d) and the same blind panel would test it unchanged.
4. **For the next panel, let the raters make zoomed views in a scratch folder.** This round they could not, which weakens checks for small inventions. That is a panel procedure, not a bar change.

## Files
- `clean/judge_G3/score/raters.json`: the three raters' scores as given.
- `clean/judge_G3/score/tally_G3.py`, `tally.json`: the decoded tally.
- `clean/judge_G3/score/verify_opts_G3.py`: key hash check, option-to-trial identity check, pairwise differences, and the check that G2's options match round 2's.
- `clean/judge_G3/score/measure_d.py`, `regmean.py`, `metrics_d.json`: the (d) checks (the judge's script, with only the method list and paths changed).
- `clean/judge_G3/score/look/`:
  - diagnostic maps (`diag_*`);
  - the face at 2x (`c1_full_2x.png`) and in four 4x quarters (`c1_4x_q_tl/tr/bl/br.png`);
  - the mouth and nose at 4x (`c2_mouth_4x.png`);
  - each sheet shows orig, G2 and G3 side by side, and the scripts are `look_face.py` and `look_c2.py`.
  - I looked at all of them before writing this.
