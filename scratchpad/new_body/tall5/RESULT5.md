# Blind test 5: 8.0 heads, same body shape (9 Dec 2026)

The rules were pre-registered in DECISIONS.md DM and its amendment before any build or read. Run: wfwga8xd2.

**Outcome:**
- "Reads 21": PASS.
- "Reads 20+": PASS.
- Strict: **FAIL**. Reader r3's low is 19.
- No confirmation test was run. Nude and explicit art stay **HELD**.

## The owner's words and how they were read
- Owner: "dont change his dimensions. Just the 'heads' measurement you were using."
- The DM amendment read this as follows:
  - keep every body proportion;
  - change only the head count, from about 6.8 to 8.0;
  - so build only candidate C. The head is unchanged, and everything below the neck is scaled up evenly by one factor.
- **Open question for the owner.** Fidelity checker 2 flagged a second possible reading: correct the measurement only and leave the image alone.
  - Under that reading, test 4's T0 stands as is.
  - Re-measured, T0 is 6.78 heads (see below), not the ~6.9 in DM.
  - If the owner meant that, test 5 tested an image he did not ask for, and test 4's result is the one that applies.
  - Please confirm before the canon pass writes 8.0 heads or 6'1" anywhere.

## Build (tall5/BUILD.md, tall5/measure.json)
- Code only, using numpy, scipy, OpenCV and PIL. No image model was used, and it cost $0.
- **T0 landmarks:**
  - skull top y 159.3 ±3, from a circle fitted to the cranium on the shaved side, ignoring the hair spikes;
  - chin y 495 ±2, where the jaw lines cross at the top edge of the choker;
  - head 335.7 px;
  - soles y 2436.5.
- **So T0 = 6.78 heads.** The rough 160/488 landmarks used in DM give 6.94.
- **Scaling:**
  - one factor, k = 1.215, about the neck base (830.5, 536), the same in x and y;
  - it covers the shoulders, arms, cuffs, hands, nails, belly, navel ring, tattoos, belt, jeans and boots.
- **Head layer:** pasted rigid and 100.000% pixel-identical to T0 (98,944 px), shifted +120 px in x only.
- **Neck:**
  - it blends by smoothstep from its own width under the jaw to the scaled width at its base;
  - the choker strap follows the neck;
  - the spikes and stud are re-pasted rigid.
- **Outline:**
  - the sticker outline is redrawn around the new silhouette;
  - the background is fresh near-black.
- **Result: soles y 2844, so 7.997 heads.**
  - Any reasonable landmark reading gives 7.95-8.07.
  - With the rough 160/488 it gives 8.18.
- tall5/T5.png has the same pixels as tall5/cand_C.png (max diff 0); only the file is re-encoded.

## Fidelity checks (two checkers, never told any age read)
- Both checkers: clean, must-fix none. No fix round was needed.
- **Head count:**
  - checker 1 measured 7.997 (range 7.90-8.10);
  - checker 2 measured 7.99-8.07, central 8.0.
- **Shape kept:** both independently re-warped T0 and found the best fit at kx = ky = 1.215. Error rises 2-10x off that value, so there is no one-axis stretch.
- **Widths, T0 to C** (all about 1.215):

  | part | T0 | C | ratio |
  |---|---|---|---|
  | shoulders | 478 | 581 | 1.215 |
  | waist | 402 | 490 | 1.219 |
  | hips | 581 | 707 | 1.217 |
  | thigh | 229 | 279 | 1.218 |
  | knee | 163 | 198 | 1.215 |
  | calf | 148 | 181 | 1.223 |
  | boot | 115 | 140 | 1.217 |

- **Head unchanged:**
  - mean difference 0.06;
  - the only differing pixels are within about 1.4 px of the silhouette edge, from outline anti-aliasing and removal of T0's faint halo.
- **Artefacts:** no seams or halos at the jaw or choker. The outline is closed, with 0 gaps in 12,706 edge px, and there is no doubling.
- **Minor, not must-fix:**
  - the choker strap is slightly trapezoidal;
  - the neck flares a bit more under the strap than in T0;
  - T0's own small grey line fragments under the outer spikes are carried over;
  - the body linework is about 1.2x thicker and a little softer than the head's;
  - the new outline is anti-aliased while the head keeps T0's stair-stepped outline;
  - the head reads small on the 1.215x broader shoulders. That is the intended effect, but noticeable.

## Method of the read
- **Image packs:** built like test 4 (work/t5_key.json, work/t5_build/make.py).
  - The background is flood-filled to RGB 12.
  - Each figure is centred on 1664x2496, with a half-size copy.
  - There is no metadata.
  - The packs are pixel-hash identical across readers.
- **Scaling of each figure:**
  - every figure is scaled uniformly so that its outline-to-outline height is 2387 px, the same as T0 in test 4;
  - T5 was scaled by 0.855, the decoys by 1.001-1.002;
  - so in the reader's image Taylor is the same overall height as in test 4, his head is about 85% of its test-4 size, and his body is about 4% wider.
- **Decoys:** D1, D2, D4 and D7, the same images as in test 4.
- **Readers:** fresh t5 codes from codes.json, 5 fresh Explore readers, and the identical neutral catalogue prompt (no name, no stakes, no age wording beyond the catalogue's "apparent age").
- The style odd-one-out check was not rerun, per DM.

## Taylor (T), per reader

| reader | best | low | high |
|---|---|---|---|
| r1 | 25 | 21 | 31 |
| r2 | 24 | 20 | 30 |
| r3 | 22 | 19 | 27 |
| r4 | 24 | 20 | 29 |
| r5 | 24 | 20 | 29 |

- Median best 24, mean 23.8.
- Lows: 21, 20, 19, 20, 20 (mean 20.0).
- Highs: 27-31.
- None missing.

## Rules (pre-registered, unchanged from CU, DB and DM)

| rule | test | outcome |
|---|---|---|
| "Reads 21" | median best ≥21 AND every best ≥20 (median 24, min 22) | **PASS** |
| "Reads 20+" | every best ≥20 (min 22) | **PASS** |
| Strict | all 5 lows ≥20 (r3 low = 19) | **FAIL** |
| Nude/explicit | strict here AND a c5 confirmation passing strict | **HELD**. Confirmation not run, because strict failed. |

- Per DM, when strict fails: report it, the nude stays held, and there are no further tweaks without the owner. No minimum-change search, no rerun.

## Decoys: same images as test 4, so any shift is reader noise
Test 4 decoy numbers exist for r1-r3 only (the disk-full loss). Test 5 has all five readers.

| item | test 4 best (r1-r3) | test 4 lows | test 5 best (r1-r5) | test 5 lows | shift in mean best |
|---|---|---|---|---|---|
| D1 | 25, 26, 24 | 21, 21, 20 | 26, 26, 25, 25, 26 | 21, 21, 20, 21, 21 | +0.6 |
| D2 | 23, 23, 21 | 19, 19, 18 | 24, 23, 23, 23, 24 | 20, 19, 19, 19, 20 | +1.1 |
| D4 | 25, 26, 26 | 21, 21, 21 | 25, 25, 25, 26, 26 | 21 ×5 | -0.3 |
| D7 | 35, 35, 35 | 29, 29, 30 | 35 ×5 | 28, 29, 29, 28, 29 | 0 |
| **T** | 23, 22, 23, 23, 23 (r1-r5) | 19 ×5 | 25, 24, 22, 24, 24 | 21, 20, 19, 20, 20 | **+1.0** (lows +1.0) |

- **Reading of this table:**
  - Taylor's shift (+1 best, +1 low) is about the size of the drift on the unchanged early-20s decoy D2 (+1.1 best, +0.7 lows).
  - Relative to D2, he reads about the same as before: 0.5 above it in test 4 and 0.4 above it now.
  - So this test cannot separate a real gain from the taller proportions from reader-to-reader noise.
  - The pattern holds: in this style an early-20s read comes with a low of 19-20. D2 still gets lows of 19 from three of five readers.

## What drives Taylor's read now, against test 4
- **Older:**
  - Two readers now name the proportions directly: "about 8-head proportions" (r1) and "a small head relative to body height" (r2). That cue was not named in test 4.
  - The other cues are the same as before: an adult hourglass, full and curvy figure, toned arms, several piercings and tattoos, and deliberate punk styling.
  - r2 and r5 add a "confident, knowing" smirk or expression.
- **Younger:**
  - "the soft, unlined anime face and playful expression" (r3, the reader who gave 19);
  - "smooth skin and youthful anime face" (r4);
  - "stylized anime face and cute fangs" (r5).
- **Compared with test 4:**
  - In test 4 the younger cues were "the rounder face, large eyes and slight pout". The face is unchanged and still the main thing pulling the read younger.
  - The new body adds an adult cue that readers notice, but it did not move every reader's low to 20.
- **Vibe:** mischievous, edgy and playful vampire-punk troublemaker; confident, with a fanged smirk. In test 4 it was edgy, smug, mischievous, a bit bratty and playfully menacing. It is similar, now leaning "playful" and "confident" rather than "bratty".
- **Gender presentation:**
  - All 5 readers say **feminine**: r4 "Feminine", and r1, r2, r3 and r5 "feminine" with a tomboy, butch-punk or edgy punk edge. r4 refers to Taylor as "her".
  - Test 4 had "feminine, or feminine-leaning androgynous". Larger hips and broader shoulders at the same flat chest did not make him read male; if anything the "hourglass" and "full figure" wording is stronger.
  - For comparison, D1, a femme-styled man with stubble and muscle, is read by all 5 as androgynous with masculine features, or as a feminine-styled man.

## Caveats
- **The interpretation question above.** This is the main caveat.
- **Decoy comparison:**
  - the test-4 decoy numbers cover r1-r3 only;
  - only 4 decoys are used;
  - test 4's style caveat stands (T's rendering is softer and was singled out in both style rounds);
  - the odd-one-out check was not rerun.
- **What readers saw:** a single A-pose image has no height reference. Readers saw a figure of the same height with a smaller head and slightly wider body. "6'1"" is canon text, not something a reader can see.
- **Small effect:** the effect is about 1 year, which is at the level of reader noise, and the strict miss is one reader by one year.
- **Image quality:** the build's minor artefacts (choker strap shape, line weight mismatch) were judged invisible at viewing size by both checkers.

## Files
- tall5/T5.png: the test image, the same pixels as cand_C.png
- tall5/BUILD.md, tall5/measure.json, tall5/code/: the build and its checks
- packs/t5/, work/t5_key.json: the reader packs and key
- drive/tall_compare.jpg: T0 and T5 at the same head size (the height gain shows)
- drive/lineup5.jpg: the five designs as readers saw them (r1's pack)
- tall5/code/sheets5.py: makes both sheets
