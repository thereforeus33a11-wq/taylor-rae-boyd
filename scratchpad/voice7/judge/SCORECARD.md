# Judge step: scorecard for the built voices (5 Dec 2026)

## Result in short
- **No voice passes.** Every voice fails 4 bars or more. The best ones pass 7 of 11.
- **Best 4 (7 of 11 bars):** gmod2/vox, mixmod/cbx, hmod2/ming and mixmod/ming.
  - They pass emotion accuracy, age, distinctness, one voice, no famous match, and no girlish or cartoon majority.
  - All 4 fail the same four bars: liveliness, real person, naturalness and accent.
- **The judges do not hear the new voices as livelier than the old flat voice.**
  - On the same 3 lines, the old b22 hybrid scored liveliness 6.3, real person 6.3 and naturalness 7.1.
  - The new voices score about the same on liveliness. They score 0.1 to 1.7 lower on real person and 0.6 to 2.2 lower on naturalness.
  - The prosody meter disagrees. It says the new voices move their pitch and loudness much more (meter liveliness 73-90, the old voice 60).
- **The accent is not there.** Accent scores are 1.3 to 3.0 out of 10. Judges call it "put-on Southern" or "General American".
  - Real Southern women scored 7.7 with the same judge. The old Kokoro rewrite scored 4.3.
- **Distinctness works.** 8 of 15 voices are distinct from every source on both voice-ID models. Plain clones fail clearly, so the test catches a copied voice.
- **No judge named a famous person.** This covers all 357 emotion answers, 63 accent answers and the calibration clips.
- **need_accent_finetune = false.** The best voice fails more than the accent.
- **Emotion accuracy is high but weak evidence.** Every voice scores 0.72 to 0.83, but the old flat voice scored 0.78 on its 3 lines. The words give the feeling away.

## 1. Calibration (real speech and the two flat anchors)
Same judges and prompts as the main run. The judges are blind.

**Emotion judge (3 models per clip):**

| Clips | Lively | Real person | Natural | Intensity | Emotion acc |
|---|---|---|---|---|---|
| 6 real emotional snippets (Hester, Castille, Hendren audiobooks) | 6.9 | 5.9 | 8.2 | 5.6 | 0.58 |
| 2 real narrations (S_002191, Hendren) | 4.0 | 4.5 | 8.0 | 3.2 | - |
| Flat anchor A: Kokoro rwA (3 lines in one clip) | 5.3 | 6.3 | 7.0 | 4.3 | 0.00 |
| Flat anchor B: b22 H_l1, lines 0, 3 and 4 | 6.3 | 6.3 | 7.1 | 5.6 | 0.78 |

**Accent judge (3 models per clip):**

| Clip | Rural East Texas score |
|---|---|
| Real Southern women (S_002191 read sentences; Hendren narration) | 7.7 and 7.7 |
| Real women, not Southern (Castille dialect reading; two Hester clips) | 1.0 to 1.3 |
| Flat anchor A (Kokoro rwA) | 4.3 |
| Flat anchor B (b22 H_l1, 7 lines) | 2.3 |

What the calibration shows:
- **Naturalness:** real recordings score 8.0-8.2. The flat anchors score 7.0-7.1, and the new voices 4.9-6.3. So naturalness is the clearest gap.
- **Real person and liveliness:** these scores are squeezed together. Audiobook reading scores low on real person (4.5-5.9), because the judges hear a reader. The flat anchors already score 6.3. So a bar of 7 is only a small step above the flat voice, and no voice reaches it.
- **Emotion accuracy:** the judge is told the words, and lines like "Ha! Ya did not!" give the feeling away. The flat anchor B got 0.78. So emotion accuracy cannot separate a lively voice from a flat one here.
- **Accent bar:** it stays at 6. That is halfway between the best flat anchor (4.3) and real Southern speech (7.7).
- **Girlish flag:** the emotion judge called real young women "girlish" in 58 % of answers. The accent judge never did. The bar was kept as written (no girlish majority over all answers). Only hmod2/cbx and hmod2/vox fail it (0.81 and 0.76).
- **Age:** real women in their 20s were heard as 20-30, so the age answers look sound.

## 2. Scorecard (every judged voice)
Each voice is one variant and one teacher. Every line uses one take, the best by the build's pick score. Emotion: 10 lines x 3 judges. Accent: one 4-line montage (lines 0, 2, 5, 6). The top 6 had 2 reps, which is 6 answers.

| Voice | Bars | Emotion acc | Lively | Real person | Natural | Age | Accent | Distinct | One voice | Girlish / cartoon | Famous |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gmod2/vox | 7/11 | 0.78 | 5.87 | 5.47 | 5.73 | 26 | 2.17 (6) | pass | pass | 0.36 / 0.33 | none |
| mixmod/cbx | 7/11 | 0.80 | 5.37 | 5.33 | 5.80 | 27 | 1.67 (3) | pass | pass | 0.24 / 0.21 | none |
| hmod2/ming | 7/11 | 0.75 | 5.59 | 5.19 | 5.48 | 24 | 1.67 (3) | pass (z flag) | pass | 0.47 / 0.17 | none |
| mixmod/ming | 7/11 | 0.72 | 5.17 | 5.00 | 5.13 | 26 | 1.67 (3) | pass | pass | 0.36 / 0.18 | none |
| ghcblend/cbx | 6/11 | 0.82 | 5.80 | 5.63 | 6.33 | 28 | 2.83 (6) | FAIL | pass | 0.31 / 0.25 | none |
| hmod2/cbx | 6/11 | 0.83 | 6.47 | 5.80 | 6.27 | 23 | 1.50 (6) | pass (z flag) | pass | **0.81** / 0.39 | none |
| gmod2/cbx | 6/11 | 0.83 | 5.93 | 5.10 | 5.70 | 26 | 2.50 (6) | FAIL | pass | 0.25 / 0.39 | none |
| ghcblend/vox | 6/11 | 0.72 | 6.10 | 5.20 | 5.60 | 25 | 2.00 (3) | pass (z flag) | FAIL | 0.33 / 0.24 | none |
| mixmod/vox | 6/11 | 0.75 | 5.50 | 5.03 | 5.23 | 26 | 2.33 (3) | pass | FAIL | 0.27 / 0.27 | none |
| hmod2/vox | 6/11 | 0.83 | 5.57 | 4.73 | 4.93 | 22 | 1.33 (3) | pass (z flag) | pass | **0.76** / 0.33 | none |
| gmod2/ming | 5/11 | 0.82 | 5.83 | 5.97 | 5.93 | 28.5 | 2.33 (6) | FAIL | pass | 0.22 / 0.17 | none |
| ghcblend/ming | 5/11 | 0.78 | 5.83 | 5.57 | 5.63 | 26 | 2.83 (6) | FAIL | FAIL | 0.31 / 0.17 | none |
| ghblend (3 teachers) | - | not judged | - | - | - | - | 2.0-3.0 (3) | FAIL (all 3) | 1 of 3 | - | none |

Pass bars: emotion acc 0.6 or more; liveliness, real person and naturalness 7 or more; median age 18-28; accent 6 or more; distinct; one voice; no famous match; girlish and cartoon each at most half of all answers.
- **Ranking:** most bars passed first, then a composite (10 x emotion acc + liveliness + real person + naturalness + accent).
- **Emotion accuracy:** each line has accepted labels. A main label gives full credit, a near label half credit (table in scores.json). A missing line counts 0: hmod2/ming has no line 7 take.
- **ghblend:** it was not emotion-judged. All 3 of its teachers fail distinctness, so it could not pass, and this saved budget.

Notes on single voices:
- **gmod2/vox:** it also passes the strict z rule, as the three mixmod voices do. Margins: ECAPA 0.045, WavLM 0.070.
- **mixmod/cbx:** its ECAPA margin to S_002191 is thin (0.015).
- **mixmod (all 3 teachers pooled):** distinct.
- **hmod2:** the furthest from every source (ECAPA 0.34-0.44 to Hester). But Hester stands out among the 38 speakers it was compared with (z 3.2-3.9). So a voice-ID tool can still see where it came from. The task rule passes it; ACCENT.md 3.5's extra rule would not.
- **hmod2/cbx and hmod2/vox:** heard as girlish.
- **gmod2/ming:** median age 28.5, just over the bar.

## 3. Prosody (blandness.py, 7 mood lines: sunny, tease, firm, flare, bright, sleepy, soft)
Targets from voice6/PLAN.md: contrast of 4 st or more, and flare/bright 3 st or more above sleepy.

| Voice | Meter liveliness | Contrast (st) | Flare/bright minus sleepy (st) | Flare above sleepy | Bright above sleepy |
|---|---|---|---|---|---|
| Flat anchor B (b22 H_l1) | 59.9 | 3.6 | +1.1 | no | yes |
| gmod2/vox | 84.7 | 3.5 | +0.3 | no | yes |
| mixmod/cbx | 80.3 | 3.6 | +0.1 | yes | no |
| hmod2/ming | 90.0 | 4.7 | +3.7 | yes | yes |
| mixmod/ming | 76.8 | 4.9 | +3.8 | yes | yes |
| ghcblend/cbx | 81.8 | 3.8 | -0.2 | yes | no |
| ghcblend/vox | 88.1 | 5.2 | +4.2 | yes | yes |
| ghcblend/ming | 78.8 | 4.5 | +2.4 | yes | yes |
| hmod2/cbx | 73.5 | 4.4 | +1.7 | yes | yes |
| hmod2/vox | 82.2 | 5.5 | -0.7 | no | yes |
| gmod2/cbx | 83.1 | 5.3 | +3.6 | yes | yes |
| gmod2/ming | 80.9 | 3.4 | -0.6 | no | no |
| mixmod/vox | 84.0 | 4.4 | -3.4 | no | no |
| ghblend/cbx, vox, ming | 87.6, 87.3, 80.5 | 5.3, 4.6, 4.9 | +1.8, +2.3, +4.8 | yes | yes |

- 5 voices meet both targets: mixmod/ming, ghcblend/vox, hmod2/ming, gmod2/cbx and ghblend/ming.
- In 6 voices, flare or bright is not above sleepy. The build capped flare and bright references at 245 Hz, and the screen dropped takes over 260 Hz. That limits how high the loud moods can go.

## 4. Distinctness (TIMBRE_CHECK.json)
- **Models:** ECAPA (speechbrain spkrec-ecapa-voxceleb, Apache-2.0) and WavLM-base-plus-SV.
- **Calibration:** the 5 sources plus 33 GLOBE_V2 women (CC0, US English, twenties or thirties). Speakers were not identified.
  - 11 GLOBE ids were dropped from calibration. Their own clips are several different people (a shared Common Voice id).
- **Levels:** bars were set at the level they are used at.
  - Distinctness compares a 10-clip centroid with a 10-clip centroid.
  - One voice compares clip with clip.
- **10-clip centroid bars:** ECAPA bar 0.884, stranger 99th percentile 0.512. WavLM bar 0.976, stranger 99th percentile 0.960.
  - Same person and stranger never overlap at this level. So the stranger bound is the real test.
- **Clip-level bars (for one voice):** ECAPA 0.336, WavLM 0.877.
- **Pass:** 8 voices. mixmod cbx, vox and ming; gmod2/vox; hmod2 cbx, vox and ming (z flag); ghcblend/vox (z flag).
- **Fail:** ghcblend/cbx and ghcblend/ming, gmod2/cbx and gmod2/ming, and all ghblend. Each is closer to S_002191 on ECAPA (0.52-0.59) than 99 % of stranger pairs.
- **Controls:** the plain clones fail clearly. Hester clone: ECAPA 0.79, WavLM 0.976. S_002191 clone: ECAPA 0.84, WavLM 0.986.
- **One voice:** mixmod/vox, ghcblend/vox, ghcblend/ming, ghblend/vox and ghblend/ming fail. Their WavLM cross-mood agreement is 0.63-0.70; at least 0.90 is needed. Real readers reach 0.60-1.0 across their own emotional clips.
- **Pooled variants (all 3 teachers):** mixmod and hmod2 are distinct; ghcblend, gmod2 and ghblend are not.

## 5. What this means
- **The timbre goal is met; the life and accent goals are not.** mixmod and gmod2/vox are "hers" by the voice-ID test.
- **The judges hear them as less natural than the old flat voice,** and no more alive.
- **Likely cause (not proven):** each reference goes through voice conversion plus a formant change before the teachers clone it. That may add artifacts and flatten the performance. The prosody meter sees movement that the judges do not hear as a real person.
- **Accent:** no variant carries it. Even gmod2, built only from the most Southern source, scores 2.2-2.5.
  - The E3 multi-speaker accent fine-tune is still needed. But it alone would not make any of these voices pass, because they also fail naturalness, real person and liveliness.
- **Suggested next checks:**
  1. The user listens to gmod2/vox and mixmod/cbx next to a plain clone, since the judges' scale is squeezed.
  2. Render the same timbre without the conversion chain, by speaker-vector blending alone, and re-judge only lines 0, 3 and 4 against flat anchor B. That costs about 1 USD.
  3. Loosen the 260 Hz F0 ceiling for flare and bright lines.

## 6. Spend and pod
- **Judge calls:** 57 calibration + 357 emotion + 63 accent = 477 calls.
- **Cost per call was higher than the 0.013 USD assumed.**
  - The accent judge's reported token use priced at Venice rates was 0.026 USD per call (40 s clips).
  - gemini-4-neon is the most expensive model at about 0.04-0.05 USD per call.
- **My judge spend was about 7 USD, likely between 6 and 8.** The cap was 7 USD, so I may have gone a little over.
  - Other agents were using Venice at the same time, so the balance cannot separate my share exactly.
  - I stopped judging once I saw this: ghblend's emotion run was skipped.
- **Venice balance:** 40.55.
- **Pod:** 30uguitjn0lb2h is left RUNNING and idle.
  - This step used it from about 08:37 to 09:05 UTC (about 0.5 h, about 1.3 USD). The work was fetching 44 GLOBE women and embedding 1,632 clips.

## Files
- `judge/SCORECARD.md`: this file.
- `judge/scores.json`: per voice, every number above, the accept table, the bars and the ranking.
- `judge/TIMBRE_CHECK.json`: models, calibration speakers and dropped ids, bars at both levels, per voice and source scores, top-5 nearest speakers, one-voice details, controls, pooled variants and notes.
- `judge/prosody.json`: the meter results per voice.
- `judge/calib/`: calibration keys, unblinding, raw answers and `summary.json`.
- `judge/work/`: blind keys and unblinding (`emo_key_*.json`, `emo_unblind_all.json`, `acc_key_*.json`, `acc_unblind_all.json`), raw judge answers (`emo_out_A.json`, `acc_out_all.json`), `best.json` (the take judged per line), embeddings (`emb.npz`, `emb_extra.npz`) and the first, uncleaned pod run (`TIMBRE_CHECK.pod.json`).
- `judge/montage/`: the 4-line accent montages.
- `judge/tools/`: `prosody.py`, `score.py`, `tc_local.py`, and `accent_judge_u.py` (an accent judge copy that also logs token use).
- `judge/pod/`: the pod scripts `tc.py`, `emb_extra.py` and `globe_fetch.py`.
- **On the pod:** `/workspace/taylor/voice7/judge/` (GLOBE clips, embeddings, results).
