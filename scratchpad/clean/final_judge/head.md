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
  | B | passes all five | fails all five | fails c2 | fails on all five (colour, invented lines; IoU fails c3) |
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

