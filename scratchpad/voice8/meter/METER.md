# Youth meter (voice8): does she sound like a young adult?

Built 8 Dec 2026 for round 8. The user rejected all three round-7 voices: "Those are old lady voices." This meter is calibrated so that those voices count as old. It is then used to screen new source voices before the user listens.

**Bottom line**
- On the user's own verdict: all 3 round-7 voices come out **old**. That holds for all 13 files (montages, the 9 "best line" clips, and the A mp3). Their 3 source speakers also come out old (15 of 15 files).
- On labelled adult women, scored with each speaker left out of the fit:
  - VCTK speakers aged 20-24: 12 of 12 young.
  - Women in their 40s-70s: 27 of 29 old (93 %).
  - When the meter says **young**, the speaker is from the young group 98.6 % of the time.
- The age model does most of the work. Pitch does not explain the user's verdict. The round-7 voices are pitched higher than typical young women. The model hears them as 43-46 years old. They are also raspy (low HNR) and pressed (low H1-H2).
- The LLM judge and the speaker-embedding probe were not reliable enough to use (see section 5).

## 1. How to run it

```
PY=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/venv/bin/python
M=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/meter
$PY -I $M/youth_meter.py clip1.wav clip2.flac ...    # one JSON object per file (JSON lines)
$PY -I $M/youth_meter.py --pretty clip.wav           # indented
$PY -I $M/youth_meter.py --no-dnn clip.wav           # acoustic measures only (low confidence, never says "young")
```

- **Needs:** numpy, scipy, praat-parselmouth, and ffmpeg. Both voice7 `find_acting/venv` and `find_globe/venv` have them. The script reads any format ffmpeg can decode.
- **Network:** the age model's weights (363 MB) stream from huggingface.co into RAM on each run. This takes about 15-25 s, and nothing is written to disk. `--age-weights path` uses a local copy instead.
- **Speed (4 CPUs):** about 7-20 s per 40 s clip, depending on load.
- **Input:** give it at least 20 s of the speaker's own clean speech. Two or three clips per speaker are better; take the median score.

**Output per file:**
- `youth_score`: 0 to 10.
- `verdict`: young, borderline or old.
- `points`: each part of the score, 0 to 10.
- `weights`.
- `reason`: the strongest cues, in words.
- `flags` and `exclude_candidate`.
- `key_measures`.
- `quality`: SNR and clipping.
- `dnn`: the age model's outputs.
- `features`: every acoustic measure.
- `sha256` of the file.

## 2. How the score works

Each cue is mapped to 0-10 points. The mapping is linear between an "old" anchor (0 points) and a "young" anchor (10 points), and it is clipped at both ends. The score is the weighted mean of the points.

| Cue | Measure | 0 points (old) | 10 points (young) | Weight |
|---|---|---|---|---|
| Age-model estimate | `dnn_age_years` (median over 8 s speech chunks) | 40 years | 24 years | 0.755 |
| Clear, non-raspy tone | HNR in her home pitch register, `hnr_db_central` | 15.7 dB | 18.0 dB | 0.097 |
| Light, not pressed, phonation | H1-H2 in her home register, `h1h2_db_central` | -0.06 dB | 1.89 dB | 0.148 |
| Without the age model only | F0 20th percentile, `f0_p20` | 157 Hz | 177 Hz | (acoustic mode only) |

**Verdicts:**
- **young:** score of 6.5 or more.
- **borderline:** 5.0 to 6.5.
- **old:** below 5.0.

The old cut at 5.0 is above the fitted 50 % point (3.1). It was set there so that every round-7 file, including the short single lines, comes out old. The young cut at 6.5 keeps the young verdict 98.6 % precise.

**How it was fitted:**
- The age-model anchors are fixed by hand. The user's "old" voices measure 39-52 years. VCTK 20-24-year-olds measure about 20.
- The acoustic anchors are group medians. The young anchor is the median of the young group. The old anchor is the median of the older women plus the user's set.
- The weights are non-negative logistic-regression coefficients on the points, normalised to sum to 1. The fit is young (117 speakers) against older plus the user's set (29 + 6). The user's speakers get 4 times the weight.
- Pitch (F0 p20) got a negative coefficient next to the age model, so it was dropped from the main score.

**Acoustic-only mode (`--no-dnn`, or if the download fails):**
- It uses HNR 0.55, H1-H2 0.27 and F0 p20 0.18.
- Its leave-one-out balanced accuracy is only 0.65. Its "young" verdict is wrong too often: 21 % of women over 40 pass.
- So in this mode the verdict is capped at **borderline**. It can still say **old**: all round-7 voices are old in this mode too.

**Flags:**
- `short clip (<10 s)`.
- `little voiced speech`.
- `noisy recording (SNR < 30 dB)`: noise lowers HNR and raises the model's age estimate, so the score leans old.
- `little energy below 300 Hz` (phone-band or low-cut audio): the score is not valid.
- `little energy above 4 kHz` (band-limited audio).
- `clipping`.
- `age model hears a male voice`.
- `POSSIBLE MINOR`: the model's child probability is above 0.3 in any chunk, or its age estimate is under 18. This sets `exclude_candidate: true`.
  - The flag is deliberately cautious. It fires on 16 of 198 labelled adult files, including VCTK p303 (24), p306 (21) and p310 (21). The age model hears some 21-year-olds as 15-17.
  - Under the brief ("anyone any check flags as possibly a minor" is excluded), a flagged voice is not a candidate, whatever its labels say.
- The score does not reward sounding very young. The age points stop rising at 24 years.

## 3. What separates young voices from the user's "old" set

Medians per speaker are shown. AUC is the chance that a random young speaker has the higher value. 0.5 means no separation; values near 0 or 1 mean strong separation.

| Measure | Young 20s (n=117) | 30s (n=29) | 40s+ (n=29) | Round-7 A / B / C | Sources S_002191 / Hester / Castille | AUC young vs 40+ | AUC young vs user's set |
|---|---|---|---|---|---|---|---|
| Age-model estimate (years) | 27.6 (VCTK 20-24: 20.0; GLOBE 20s: 28.2) | 30.5 | 55.0 | 45.6 / 43.1 / 43.9 | 40.7 / 38.6 / 52.2 | 0.05 (strong) | 0.06 (strong) |
| HNR, home register (dB) | 18.0 | 16.5 | 16.6 | 14.1 / 14.3 / 11.2 | 15.3 / 16.1 / 11.4 | 0.73 | 0.96 |
| H1-H2, home register (dB) | 1.89 | 1.70 | 0.55 | -1.8 / -3.5 / -2.0 | -2.9 / 1.5 / -0.8 | 0.68 | 0.87 |
| F0 20th percentile (Hz) | 177 | 167 | 150 | 183 / 176 / 169 | 157 / 177 / 160 | 0.81 | 0.65 |
| F0 median (Hz) | 199 | 189 | 168 | 235 / 222 / 208 | 182 / 225 / 186 | 0.77 | 0.38 (user's set is higher) |
| H1-A3 (dB, spectral tilt) | 28.6 | 26.5 | 27.3 | 12.5 / 17.8 / 12.1 | 17.8 / 23.7 / 10.5 | 0.61 | 0.98 |
| Alpha ratio (dB) | -10.2 | -8.6 | -10.7 | -1.4 / -4.4 / -2.4 | -6.3 / -8.1 / -2.4 | 0.55 | 0.04 |
| F0 range (semitones, p5-p95) | 8.6 | 9.3 | 10.7 | 17.4 / 14.6 / 12.5 | 14.7 / 13.5 / 11.6 | 0.22 | 0.02 |
| Shimmer, jitter, CPPS, creak, formants / vocal-tract length, speaking rate | | | | | | 0.36-0.68 | weak or mixed |

How to read this:
- **The age model fits the user's ear.** The round-7 voices measure 43-46 years and the sources 39-52. Earlier LLM judges had guessed 25-27.
- **Rasp and pressed phonation** (low HNR, negative H1-H2) are the acoustic cues.
  - Both cues are lower in labelled older women than in women in their 20s.
  - The round-7 voices are far below both groups. That suggests the heavy processing (WORLD formant and pitch shifts, blends, TTS re-performance) added rasp and tension.
- **Pitch is not the problem.** The round-7 voices are pitched higher than typical young women. Raising pitch did not make them sound young.
- **Spectral brightness and tilt** (H1-A3, alpha ratio, Hammarberg index, centroid) separate the user's set almost perfectly, but they do not separate labelled older women from young ones.
  - So they mostly reflect the TTS or vocoder chain and the recording setup, not age.
  - They were left out of the score, so bright studio recordings are not called old. They are still in `features` for reference.
- **F0 range** is wide in the round-7 voices because the lines were acted. It was left out, so lively young voices are not penalised.

## 4. Calibration set and accuracy

All calibration voices are licensed adult recordings, used for measurement only. None of them is a candidate.

| Group | Speakers (files) | Label evidence | Licence |
|---|---|---|---|
| User's "old" set: round-7 voices A, B, C | 3 (12 + the A mp3) | user verdict 2026-12-05 | our own renders |
| Their sources | 3 (15): GLOBE S_002191, LibriVox Allyson Hester, Pam Castille | sources of voices the user called old | CC0 / public domain |
| Young: VCTK | 12 (24), aged 20-24 per VCTK speaker-info | stated age | CC BY 4.0 ([licence](https://creativecommons.org/licenses/by/4.0/); VCTK 0.92 card: "license:cc-by-4.0"; https://datashare.ed.ac.uk/handle/10283/3443) |
| Young: GLOBE "twenties" | 105 (105) | self-reported band in Common Voice, via GLOBE_V2 (weak: some labels are predicted) | CC0 ([licence](https://creativecommons.org/publicdomain/zero/1.0/); card: "license: cc0-1.0"; https://huggingface.co/datasets/MushanW/GLOBE_V2) |
| 30s: GLOBE "thirties" + VCTK 25+ | 29 | as above | as above |
| 40s-70s: GLOBE | 29 | as above | CC0 |
| Dropped | 7 GLOBE "female" speakers | the age model hears them as male (p_female < 0.01 for 6 of them); probably mislabelled | |

No teen-labelled speaker was used. Every file is listed in `work/calibration_set.json` with:
- id, group and label evidence;
- licence and source URL;
- retrieval date (2026-12-05);
- sha256.

Most VCTK and GLOBE audio was deleted after measuring, because the disk was full. Their sha256 and source rows are kept, so they can be fetched again.

**Accuracy: age model plus acoustic cues, each speaker left out of the fit (identity level)**

| Group | young | borderline | old |
|---|---|---|---|
| VCTK 20-24 (n=12) | **1.00** | 0.00 | 0.00 |
| GLOBE twenties (n=105) | 0.57 | 0.12 | 0.30 |
| All young (n=117) | 0.62 | 0.11 | 0.27 |
| 30s (n=29) | 0.38 | 0.24 | 0.38 |
| 40s-70s (n=29) | 0.03 | 0.03 | **0.93** |
| User's "old" set (n=6) | 0.00 | 0.00 | **1.00** |

- **Two-way split (old vs not old):**
  - Young are not called old 72.6 % of the time.
  - Older and the user's set are called old 94.3 % of the time.
  - Balanced accuracy is 0.835.
  - At the fitted 50 % point the figures would be 86.3 % / 94.3 %. The stricter old cut trades some young recall for the user's set.
- **Precision of the "young" verdict** against 40+ women and the user's set: 0.986 (1 of 29 older women passed: GLOBE S_022842, labelled forties).
- **GLOBE twenties:**
  - The band covers 20-29.
  - The audio is crowd-recorded.
  - The age model puts their median at 28.
  - So a "twenties" woman called old is often a real 27-29-year-old who sounds older. The meter is meant to be strict here.
- **Files (full fit):**
  - User's set: 27 of 27 old.
  - Young files: 84 young, 13 borderline, 32 old.
  - Older files: 27 old, 1 borderline, 1 young.
- **The round-7 files, scored with the CLI** (`work/cli_check.jsonl`):

| File | Score | Model age (years) |
|---|---|---|
| A_all_moods.wav | 0.0 | 46.7 |
| A_all_moods.mp3 | 0.0 | 46.6 |
| B_all_moods | 0.0 | 46.4 |
| C_all_moods | 0.0 | 43.9 |
| Single "best lines" | 0.0-2.5 | |
| B best2 "teasing" | 4.86 | 29.7 |

  - All are old.
  - B best2 "teasing" is the closest call. It is a 6 s clip with under 4 s of voicing, and it is flagged as a short clip.
- **For reference:**
  - The earlier OLD_b22 hybrid voice scores 5.6, borderline (model age 32.9).
  - VCTK p306 and p310 (age 21) score 10.0 and 8.5, young, but they carry the minor flag.
  - GLOBE twenties S_000180 and S_004467 score 8.1 and 8.4, young.
  - GLOBE sixties S_002195 and S_003582 score 0.7 and 0.2, old.
- **Age model against labelled age:** Pearson r = 0.74 (175 labelled speakers, with GLOBE bands at their midpoints). VCTK 20-24 come out at median 20.0 (p10 17.5). GLOBE bands come out as follows:

| GLOBE band | Model median (years) |
|---|---|
| twenties | 28 |
| thirties | 32 |
| forties | 51 |
| fifties | 46 |
| sixties | 58 |
| seventies | 60 |

**Robustness** (`work/robust.json`; 5 clips, degraded in memory; score and verdict with the age model)

| Clip | Original | -12 dB level | 4 kHz low-pass | Noise at 30 dB SNR | Noise at 20 dB SNR | Phone band 300-3400 Hz |
|---|---|---|---|---|---|---|
| VCTK p310 (21) | 8.5 young | 8.5 | 8.5 | 8.5 | 7.6 young | 8.5 (model age 9.9!) |
| GLOBE 20s S_000180 | 8.1 young | 8.1 | 7.5 | **5.5 borderline** | **4.4 old** | 8.1 (model age 18.6) |
| GLOBE 20s S_004467 | 8.4 young | 8.4 | 9.8 | 6.9 | 5.8 borderline | 8.5 (model age 17.4) |
| Round-7 A montage | 0.0 old | 0.0 | 0.6 | 0.0 | 0.0 | **5.8 borderline** (model age 27.8) |
| GLOBE 60s S_002195 | 0.7 old | 0.7 | 0.9 | 0.6 | 0.0 | 1.0 |

- **Level** makes no difference. A **4 kHz low-pass** changes scores by under 1.5 points.
- **Noise biases the score toward old.** The model age rises 3-7 years and HNR falls. The meter flags SNR under 30 dB. Compare candidates only on clean clips.
- **Phone-band or low-cut audio breaks the meter.** H1-H2 becomes meaningless, and the age model reads far too young: it moved a round-7 voice from old to borderline. The meter now flags audio with little energy below 300 Hz. On the calibration files that energy measure is -12 to 0 dB, and on phone-band audio it is -17 to -26 dB. Do not trust a score that carries this flag.


## 5. Other methods tested

**Age model: audeering `wav2vec2-large-robust-6-ft-age-gender`**
- Licence: **CC BY-NC-SA 4.0** (https://huggingface.co/audeering/wav2vec2-large-robust-6-ft-age-gender).
- **Used only as a measuring tool.** It is never used to make, train, adapt or condition a voice. It is not shipped in any app, and its outputs are not training targets.
- There is no torch in this container and no disk space for it. So `agemodel.py` re-implements the network in plain numpy: the conv feature encoder, 6 pre-LN transformer layers and the age/gender heads. The safetensors weights stream into RAM.
- Checks that the re-implementation is right:
  - Its age estimates track the labels (r = 0.74).
  - Gender is "female" at a median p of 0.96 on labelled women.
  - The gender head picks out 7 probably mislabelled speakers.
- It was trained on aGender, Common Voice, TIMIT and VoxCeleb2. Common Voice overlaps GLOBE, so its GLOBE accuracy may be a little optimistic. That does not apply to VCTK or to the user's set.

**LLM judge (Venice gemini-3-5-flash, forced choice "18-24 / 25-34 / 35+")**
- Run in the first, partial run of this step (5 Dec). Total cost **0.33 USD**. Nothing was spent in this run.
- Two prompts were tried:
  - plain: a strict casting director;
  - anchored: one calibration clip of a 21-year-old (VCTK p306) and one of a voice the user called old (Castille).
- Results ("18-24" counts as young):

| Prompt | Young correct | Old correct | Cost |
|---|---|---|---|
| Plain | 5 / 7 | 3 / 5 | 0.078 USD |
| Anchored (two batches) | 11 / 14 | 11 / 12 | 0.249 USD |

- Every round-7 clip was called "35+", with confidence 4-5, in both prompts.
- Errors:
  - Hester was called "18-24" in 2 of 3 runs.
  - S_002191 was called "18-24" in the plain prompt.
  - 20-24-year-old VCTK women were called "25-34" or "35+" (p240, p297, p300, p303, p339).
  - The same speaker (p339) got "35+" in one prompt and "18-24" in the other.
- Verdict: the judge catches the obvious old voices but misjudges about 1 in 4 young ones and is inconsistent. **Do not rely on it.** The meter is cheaper and more accurate. Files: `llm/`, `tools/llm_age_judge.py`.

**Speaker-embedding probe (CAM++, Apache-2.0)**
- A logistic regression on voice-ID embeddings, young against 40+ women. Its leave-one-out balanced accuracy was 0.81.
- But it called the round-7 voices young (p_young 0.59-0.70). It fails the user's verdict and is not used. Files: `work/emb_probe.json`, `tools/emb_probe.py`.

## 6. Limits

- **The user's ear has been sampled only once.** There are 3 voices and 1 verdict. The meter is a pre-filter, and the user's ear decides. Re-check the meter against every new verdict from the user, and add those voices to the calibration set.
- **Labels are real age, not how old a voice sounds.** GLOBE bands are coarse, self-reported, and sometimes predicted.
- **Speaking style.**
  - The young calibration voices read sentences. The user's set is acted TTS and narration.
  - The model and the HNR / H1-H2 cues held up on the acted round-7 lines.
  - But no expressive young-adult speech with age labels was available under CC0 or CC-BY, so the meter has not been checked on lively young speakers.
  - CREMA-D (ODbL) and RAVDESS, TESS and Expresso (non-commercial) were left out because of their licences.
- **Recording quality.** Noise, phone bandwidth and heavy compression lower HNR and can bias the score toward old (see section 4). Check the `noisy` flag, and compare candidates recorded under similar conditions.
- **Short clips** (under 10 s) are noisy. Use 20 s or more, and the median over clips.
- **Accent.** Few Southern US speakers are in the calibration set (VCTK p301 North Carolina, p310 Tennessee, some GLOBE US). A Southern accent's effect on the score is untested.
- **Women only.** Male voices are flagged and not scored meaningfully.
- **The minor flag is cautious, not proof.** It cannot show that a speaker is an adult. Adult age must come from the source's own metadata. A voice that sounds young with no age evidence must be excluded under the brief.
- **Model licence.** The age model's weights are CC BY-NC-SA 4.0, so they are for measuring only. The meter's verdict can be reproduced without them (acoustic mode), but less accurately.

## 7. By-product: round-7 voices already screened that the meter calls young

These are from the unheard round-7 finder samples, scored once (median score). **None has age evidence.** Under the brief, each stays excluded until a finder confirms both the licence and adult age (20+).

| Voice | Score | Model age (years) |
|---|---|---|
| lv_savannah | 9.0 | 23 |
| ia_es_ashleyf | 8.6 | 26 |
| lv_andi | 8.4 | 27 |
| fs_ame | 8.4 | 27 |
| fs_pyro | 8.1 | 28 |
| lv_jarmard | 8.1 | 22 |
| ia_es_maegan | 7.6 | 28 |

- Borderline: fs_shadowisp 6.3, ia_naiomi 6.0, lv_hendren 5.6.
- All other unheard round-7 voices score old (the full list is in `work/eval_report.txt`).

## 8. Files

All files are under `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/meter/`.

**Code**
- `youth_meter.py`: the CLI.
- `vfeat.py`: the acoustic measures (Praat via parselmouth).
- `agemodel.py`: the numpy age model.

**Tools**
- `tools/calibrate.py`: fit and leave-one-out.
- `tools/evaluate.py`: verdict tables.
- `tools/analyze2.py`: the feature screen.
- `tools/run_dnn.py`, `tools/run_feats.py`: the calibration runs.
- `tools/robust.py`: the robustness test.
- `tools/provenance.py`.
- `tools/llm_age_judge.py`, `tools/emb_probe.py`: the methods that were rejected.

**Results**
- `work/calibration_set.json`: provenance and sha256.
- `work/manifest.json`.
- `work/feats2.jsonl`, `work/dnn.jsonl`: per-file measures.
- `work/calib_fit.json`, `work/calib_report.txt`: the fit and leave-one-out scores.
- `work/eval.json`, `work/eval_report.txt`.
- `work/feature_screen.txt`.
- `work/cli_check.jsonl`: the CLI run on the round-7 and check files.
- `work/cli_final.jsonl`: a re-run with the final flags (A, B and C montages 0.0 old; B best2 4.86 old).
- `work/robust.json`, `work/robust_report.txt`.

**Data kept**
- `data/vctk/*.json` and `data/globe/*.json`: provenance for every fetched speaker.
- Audio kept as a small regression set:
  - `data/vctk/vctk_p306_a.flac`
  - `data/vctk/vctk_p310_a.flac`
  - `data/globe/globe_S_002195.flac`
  - `data/globe/globe_S_003582.flac`

**Spend:** LLM judge 0.33 USD in total (all from 5 Dec, nothing new). No GPU. CPU only.
