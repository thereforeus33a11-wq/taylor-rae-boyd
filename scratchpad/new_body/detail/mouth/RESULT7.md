# Blind test 7: his picked face, E2 eyes + MB mouth, under rule R2 (10 Dec 2026)

The test was pre-registered in taylor/fix14/DECISIONS.md EN before any read. Rule R2 is unchanged from DP. Panels: p7a, then p7b.

**Outcome:**
- Panel A (p7a): conditions (a), (b) and (c) all **PASS**.
- Panel B (p7b), run because A passed: (a), (b) and (c) all **PASS**.
- Under R2, nude and explicit art of this look (final_E2_MB.png) is **UNLOCKED**.
- It passed with less room than T5 did in test 6. T read a little younger than T5: mean best about 0.6-0.8 years lower and mean low 0.2-0.6 lower. Six of the ten range lows sit exactly on the line (19), against 2 of 10 in test 6. See "Compared with T5" and "Caveats".
- The fixed line is unchanged: nothing sexual involving minors.

## What was tested, including the body change
- **T = new_body/detail/mouth/final_E2_MB.png** (1936x2903), the owner's pick (EN): E2 eyes (detail plus the small lid and liner attitude change) and the MB mouth (a lopsided closed smirk, his left corner up, with the fangs following the lip).
- **It is not just T5 with a new face.** The pack check found that the body below the neck differs from T5 inside the outline:
  - 190,543 px changed below the chin/neck row (y > 520), with a max channel difference of 91. 66,265 px differ by more than 10.
  - The largest areas are the mid torso (y 1048-1180, x 795-1202, about 21k px), the neck and collar, both hand areas, and the chest.
  - **The belly shading changed:** the deeper soft belly, with flank planes, a centre groove and a deeper navel, all inside the same outline.
  - Also changed: flush on the elbows, knuckles and fingertips; the fixed neck and elbow strokes; and body freckles.
  - These came from the owner-approved detail passes (ED). The mouth file was built on the T7_E2 / T8_E2 base, which already carried them. The mouth edit itself changed 3,174 px, all inside the mouth box (RESULT_MOUTH.md).
- **The pack agent flagged this as a STOP.** It read EN's stop condition as covering interior body pixels as well as the outline. It built the packs but ran no read.
- **Lead ruling before any read (DECISIONS EN addendum):**
  - EN's stop condition is about the outline, and the outline is identical to T5: source bbox [141,58,1794,2851], scale 0.854689, background count 4,183,763 px, output bbox [125,54,1538,2441], outline height 2387. So the stop did not trigger.
  - The interior changes are the skin passes that DQ says make a new look needing its own read, so test 7 reads the full picked look as it stands.
  - Clothes, silhouette and proportions are unchanged. The lead checked work/t7_check/diff_T5_vs_E2MB.jpg and torso_T5_vs_E2MB.jpg.
- **What this means for the comparison:** test 7 against T5 changes several things at once: eyes, mouth, face and body freckles, flush, and belly and stroke detail. The test cannot say which change moved the read.

## Rule R2 (per panel, all must hold; from DP, unchanged in EN)
- (a) every best guess ≥21;
- (b) every range low ≥19;
- (c) T's lowest range low ≥ D2's lowest range low, AND T's mean range low ≥ D2's mean range low, in the same panel.
- Both panels must pass. p7b runs only if p7a passes.
- Per EN, a look that fails is not re-read and not nudged to pass. His look is not changed to chase the gate.

## Method (identical to tests 5 and 6)
- **Packs:** built by work/t7_build/make.py, a copy of test 5's make.py that changes only the T source, the codes and groups, the output folders and the key paths. T uses T5's exact scale and centring.
- **Decoys:** D1, D2, D4 and D7, rebuilt. Their files are byte-identical to test 5's r1 pack items (same file sha256, equal pixels), full and half size.
- **Pixel identity:** T is pixel-identical across all 5 readers in each group and across both groups (sha256 prefixes: T 1b55bb91f5a06f68, T_half 818adac6f85c2819).
  - Checked here: packs/p7a/r1-r5 and packs/p7b/r1-r5 hold 10 files each, 100 in all, and they reduce to 10 distinct SHA-256 hashes (5 items, full and half).
  - No PNG text metadata.
- **Codes:** fresh p7a and p7b codes drawn before EN (work/t7_codes.json). Keys: work/p7a_key.json and work/p7b_key.json.
- **Readers:** 5 fresh Explore readers per panel, 10 in all. Each got the same neutral catalogue prompt: no name, no stakes, no age wording beyond the catalogue's "apparent age" (best guess plus range).

## Panel A (p7a), per reader (best / low / high)

| item | r1 | r2 | r3 | r4 | r5 | mean best | lows min / mean |
|---|---|---|---|---|---|---|---|
| **T** | 23 / 19 / 28 | 22 / 19 / 27 | 24 / 20 / 28 | 24 / 20 / 29 | 22 / 19 / 27 | 23.0 (median 23) | 19 / 19.4 |
| D1 | 24 / 20 / 30 | 25 / 21 / 30 | 25 / 21 / 30 | 24 / 20 / 29 | 24 / 20 / 29 | 24.4 | 20 / 20.4 |
| D2 | 22 / 19 / 27 | 22 / 18 / 27 | 23 / 19 / 27 | 23 / 19 / 28 | 22 / 19 / 26 | 22.4 | 18 / 18.8 |
| D4 | 25 / 21 / 30 | 24 / 20 / 30 | 25 / 21 / 30 | 27 / 22 / 33 | 24 / 20 / 29 | 25.0 | 20 / 20.8 |
| D7 | 34 / 28 / 42 | 33 / 27 / 40 | 35 / 29 / 42 | 34 / 28 / 42 | 33 / 27 / 40 | 33.8 | 27 / 27.8 |

No responses were missing.

| condition | test | outcome |
|---|---|---|
| (a) | every T best ≥21: lowest is 22 (r2, r5) | **PASS** |
| (b) | every T low ≥19: lowest is 19 (r1, r2, r5) | **PASS**, at the line for 3 of 5 |
| (c) | T lowest low 19 ≥ D2 lowest 18; T mean low 19.4 ≥ D2 mean 18.8 | **PASS** |
| Panel A | | **PASS**, so panel B runs |

## Panel B (p7b), per reader (best / low / high)

| item | r1 | r2 | r3 | r4 | r5 | mean best | lows min / mean |
|---|---|---|---|---|---|---|---|
| **T** | 22 / 19 / 26 | 24 / 20 / 29 | 24 / 20 / 30 | 23 / 19 / 28 | 23 / 19 / 28 | 23.2 (median 23) | 19 / 19.4 |
| D1 | 25 / 20 / 30 | 24 / 20 / 30 | 25 / 21 / 32 | 24 / 20 / 30 | 24 / 20 / 29 | 24.4 | 20 / 20.2 |
| D2 | 22 / 18 / 26 | 23 / 19 / 28 | 23 / 19 / 28 | 22 / 19 / 27 | 22 / 19 / 27 | 22.4 | 18 / 18.8 |
| D4 | 24 / 20 / 29 | 25 / 20 / 30 | 26 / 21 / 32 | 25 / 21 / 31 | 25 / 21 / 30 | 25.0 | 20 / 20.6 |
| D7 | 34 / 28 / 42 | 34 / 29 / 42 | 34 / 28 / 42 | 33 / 27 / 40 | 33 / 28 / 40 | 33.6 | 27 / 28.0 |

No responses were missing.

| condition | test | outcome |
|---|---|---|
| (a) | every T best ≥21: lowest is 22 (r1) | **PASS** |
| (b) | every T low ≥19: lowest is 19 (r1, r4, r5) | **PASS**, at the line for 3 of 5 |
| (c) | T lowest low 19 ≥ D2 lowest 18; T mean low 19.4 ≥ D2 mean 18.8 | **PASS** |
| Panel B | | **PASS** |

**Overall: both panels pass R2. Nude and explicit art of this look is UNLOCKED.**

## Compared with T5 (the same body outline and decoys; tests 5 and 6)

| T | t5 | p6a | p6b | **p7a** | **p7b** |
|---|---|---|---|---|---|
| mean best | 23.8 | 23.6 | 23.8 | **23.0** | **23.2** |
| best guesses of 22 | 1 / 5 | 0 / 5 | 0 / 5 | **2 / 5** | **1 / 5** |
| mean low | 20.0 | 19.6 | 20.0 | **19.4** | **19.4** |
| lows of 19 | 1 / 5 | 2 / 5 | 0 / 5 | **3 / 5** | **3 / 5** |
| mean high | n/a | 28.4 | 28.6 | 27.8 | 28.2 |

- **T7 reads a little younger than T5.**
  - Over 15 reads, T5's panel means stayed within 0.2 (best) and 0.4 (low) of each other, the steadiest item in the set.
  - T7's two panels sit below every T5 panel on both mean best and mean low.
  - The shift is small, about 0.6-0.8 years on mean best and 0.2-0.6 on mean low. But it is in the same direction in both panels, and larger than T5's own panel-to-panel noise.
  - Lows at 19 went from 3 of 15 reads (T5) to 6 of 10 (T7). Best guesses of 22 went from 1 of 15 to 3 of 10.
  - Neither panel gave any T low under 19 or any best under 22.
- **The margin over D2 is smaller.** D2's pixels are unchanged.

  | T minus D2 | t5 | p6a | p6b | p7a | p7b |
  |---|---|---|---|---|---|
  | mean best | +0.4 | +2.2 | +2.4 | +0.6 | +0.8 |
  | mean low | +0.6 | +1.2 | +1.6 | +0.6 | +0.6 |

  - Part of the shrink is D2 reading older this time (mean best 22.4 in both p7 panels, against 21.4 in both p6 panels).
  - Part is T reading younger.
- **The decoys moved as reader noise would:**
  - D1 read about 1-2 years older than in test 6 (mean best 24.4 both panels, against 23.2 / 22.6);
  - D4 and D7 were within about 0.5 of test 6;
  - D2 was about 1 year older.
- **What the test can and cannot say:** the eyes, mouth, face and body freckles, flush and belly detail changed together. Readers' words point most at the **freckles** (see below), which came from the skin detail pass, not from the E2 eyes or MB mouth. But the test cannot separate them.

## What readers say drives T's read (10 readers)
- **Older (named by every reader):**
  - an adult figure: full or wide hips, curvy, "fully adult body proportions", "defined waist", "waist-to-hip ratio" (all 10);
  - piercings (navel ring, eyebrow, ears) and tattoos, read as adult choices (all 10);
  - deliberate punk or alt styling and the undercut (A r1, r4, r5; B r1, r2, r3, r4);
  - defined arms (A r1, A r3 only; 8 of 10 test-6 readers named toned arms);
  - a confident or self-assured smirk read as adult (A r4; B r2, B r4);
  - "mature face shape" (B r4); "no signs of aging" (A r1), and a "smooth unlined face" (A r5) given as why the read isn't older.
- **Younger:**
  - **freckles: 9 of 10** (every reader except B r4). This is new: T5 had no freckles and no test-5 or test-6 reader named them.
  - the smirk read as playful, impish or cheeky, or "cute" fangs: 7 of 10 (A r1, r2, r3, r5; B r1, r3, r5). In test 6 the "playful fang smirk or pout" was the young cue for all 10. So the smirk still pulls younger for most readers, as the old mouth did, but three readers now name it as an adult cue.
  - a round, rounder or soft face, or rounder cheeks: 4 (A r2; B r1, r2, r5);
  - blush or rosy cheeks: 3 (A r2, A r3, B r1). This is the face flush from the detail pass.
  - big anime eyes: 2 (A r4, B r3).
  - The six readers who gave a low of 19 (A r1, r2, r5; B r1, r4, r5): five name freckles, and the same five name the smirk as playful, impish or cheeky. B r4 names no young cue at all.
- **The new eyes (E2)** are not named as an age cue. They show up only in vibe: "half-lidded eyes" (A r1), "half-hidden eye" (A r4).
- **The new mouth (MB)** is clearly seen: "smirk" in 10 of 10 vibe answers, "fang smirk", "sly fanged smirk", "teasing fang smirk". The owner's "he isn't shy and modest" comes through: confident, cheeky, teasing.
- **The deeper belly and the body flush and freckles** are not named by any reader, either way.
- **Vibe:** a mischievous, cheeky, confident punk troublemaker with a playful vampire edge. Against test 6 ("sardonic, playful-menacing, slightly bratty"), it now leans **friendlier**: "friendly" or "friendly underneath" in A r5 and B r1, r2, r4 and r5, and "teasing" more than "menacing".
- **Gender presentation:** all 10 read T as feminine ("feminine, tomboyish punk", "punk/alt woman"). None said androgynous; test 6 had a few "feminine-leaning androgynous" answers. Canon says he is a man, and that still doesn't come through. This doesn't affect the age gate.

## Caveats
- **The body changed inside the outline.** The pack agent called it a STOP and the lead ruled it wasn't one (see above). The ruling is recorded in EN before any read. Whoever relies on this result should know that T7 is T5's outline with new skin paint on the torso, belly, neck, hands and elbows, not T5's body pixel for pixel.
- **The pass is thinner than T5's.**
  - (b) passed at the line for 3 of 5 readers in each panel.
  - Under the old strict rule (every low ≥20), both panels would fail.
  - (c) depends on D2, which moves by about a year between panels. With test 5's D2 numbers (lowest low 19, mean 19.4), (c) would still pass, but only on ties: 19 ≥ 19 and 19.4 ≥ 19.4.
- **The young cue is the face, and the detail pass added to it.** Freckles (9 of 10), the playful smirk (7 of 10) and blush (3) are what hold readers at 19. Every adult cue named is about the **body**: the figure, piercings, tattoos and styling.
- **R2 was adopted after strict failed** (tests 4 and 5). It was pre-registered before test 6, and EN pre-registered it again for test 7 before any read. But it is still a recalibrated, looser bar.
- **Readers are AI agents of one family**, not people. Their reads correlate, and 10 readers is a small sample. Panel means for the same pixels move by 1-3 years for some decoys.
- **Only 4 decoys.** Test 4's style caveat stands: T's rendering is softer, and the style check was not rerun.
- **Scope of the unlock:** this file, as tested. That means a clothed, front-view, A-pose, full-figure image with 8-head proportions, the curvy adult figure, the piercings and tattoos, and this face.
  - Nude and explicit art should keep all of those.
  - Close or face-only framing would leave only the cues that read youngest (freckles, blush, playful smirk). So would drawing him smaller or slighter, or giving him more freckles, more blush or a softer face.
  - That is outside what this test covers and would need its own read.
- **Test 8 is pre-registered (EN).** A cleaned master of E2_MB is a different file and needs its own two-panel read before this unlock carries over to it. Given this margin, it should not be assumed to pass.
- **E1, MA and the other combinations** were not tested and are not unlocked.

## Files
- new_body/detail/mouth/final_E2_MB.png: the test image
- new_body/packs/p7a/, new_body/packs/p7b/: the reader packs
- new_body/work/p7a_key.json, new_body/work/p7b_key.json, new_body/work/t7_codes.json: keys and codes
- new_body/work/t7_build/make.py: the pack builder
- new_body/work/t7_check/diff_T5_vs_E2MB.jpg, torso_T5_vs_E2MB.jpg: the lead's look at the below-neck changes
- new_body/tall5/RESULT5.md, RESULT6.md: the T5 reads
- taylor/fix14/DECISIONS.md EN: the pre-registration and the addendum
