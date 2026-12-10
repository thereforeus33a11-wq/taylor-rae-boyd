# Build step: "distinctly hers" timbre variants (5 Dec 2026)

## Result in short
- **5 variants delivered:** hmod2, gmod2, ghblend, ghcblend and mixmod.
- **3 teachers each:**
  - Chatterbox 0.5B (MIT, Perth watermark kept).
  - VoxCPM2 (Apache-2.0).
  - Ming-3.0-tts-0.5B (MIT).
- **285 takes kept:**
  - The aim was 2 per line, per variant, per teacher. 15 slots are empty.
  - Every take passed the screen. All are 16 kHz mono wav, plus the full-rate original and a recipe.json.
- **Quick distinctness pre-check:**
  - 4 variants are distinct from every source on both voice-ID models: mixmod, ghcblend, hmod2 and gmod2.
  - ghblend is borderline.
  - 4 other variants were tried. They failed or were replaced, and were not downloaded.
- **Which to judge first:** mixmod and ghcblend.
  - Both take the accent source's performance for calm moods and Hester's emotional performance for lively moods.
  - Both are clearly not any one source.
- **No judges here:** no judge calls were made and Venice was not used. The famous-person question is left to the judge step.
- **Pod:** 30uguitjn0lb2h is RUNNING and idle (GPU 0 MiB, no jobs).
  - This step used about 1.65 h of pod time (06:53 to 08:32 UTC), about 4.4 USD.

## The delivered variants

ECAPA and WavLM numbers are cosine similarities. Each compares the centroid of the variant's kept takes (all 3 teachers) with the centroid of the closest source's clean clips. "rel" is explained in the distinctness section. 0 means "as far away as a different real woman", 1 means "as close as a plain clone".

| Variant | Type | Recipe | Closest source: ECAPA / WavLM | Worst rel | Verdict |
|---|---|---|---|---|---|
| **mixmod** | V-mod+blend | Timbre blend S_002191 40 % + S_007685 30 % + Hester 30 %, then Praat Change gender: formant x1.08, pitch +1.5 st, range x1.15 | S_002191 0.50 / Hester 0.929 | 0.36 | distinct |
| **ghcblend** | V-blend (3 sources) | S_002191 40 % + Hester 35 % + Castille 25 % | S_002191 0.58 / S_002191 0.933 | 0.33 | distinct |
| **hmod2** | V-mod | Hester only. WORLD: formant x1.12, pitch -0.5 st, aperiodicity^0.7 | Hester 0.43 / Hester 0.840 | 0.34 | distinct |
| **gmod2** | V-mod | S_002191 only. WORLD: formant x1.11, pitch +2 st, range x1.3, aperiodicity^0.7 | S_002191 0.56 / S_007685 0.913 | 0.28 | distinct |
| **ghblend** | V-blend | S_002191 50 % + Hester 50 % | S_002191 0.64 / S_002191 0.937 | 0.52 | borderline |

The performance used in the references is the same for all four mixed variants (mixmod, ghcblend, ghblend):
- S_002191's reading for sunny, firm and soft. This carries her accent.
- Hester's own emotional clips for the other moods: teasing, exasperated (flare), delight (bright) and wry-tired (sleepy).
- Both are converted into the blended timbre.

hmod2 uses Hester's clips for every mood. gmod2 uses S_002191's reading for every mood.

## How the variants were built

1. **Sources** (all from the shortlist, all public domain or CC0): lv_hester, globe:S_002191, globe:S_007685 and lv_castille.
   - lv_hendren is in none of the variants. She was only a comparison speaker in the checks.
   - Provenance for every source is in SOURCES.json. A new `build_usage_2026_12_05` block per source says which variant uses it and at what weight.
   - CREDITS.md has a new section "Sources inside the build variants".
2. **Timbre change (V-mod)** is applied to the reference clips only. The teachers then re-perform from them, so no processed audio is in any take.
   - hmod2 and gmod2 use WORLD (pyworld; MIT, WORLD modified BSD). The envelope's frequency axis is scaled (formant), log-F0 is shifted and widened, and aperiodicity is raised a little (a light dry grain).
   - mixmod uses Praat "Change gender" through parselmouth. Praat is GPL-3.0, but it only touched the references.
3. **Blend (V-blend):**
   - Each source gets two speaker vectors from its own clips: the Chatterbox VoiceEncoder vector (256-d) and the CAMPPlus x-vector (192-d).
   - The blend is a weighted mean of the unit vectors.
   - The S3Gen prompt is 10 s of the sources' audio, joined in proportion to the weights, with the dominant source last.
   - ChatterboxVC (MIT) converts each performance clip into that blended timbre. This gives the blended reference for VoxCPM2 and Ming.
   - For Chatterbox itself, the interpolated VoiceEncoder vector and x-vector replace the reference's own vectors in its conditionals.
4. **Pitch caps on mood references:**
   - A reference whose median was above a cap was lowered in pitch only (formant 1.0). The caps are sunny 225 Hz, tease, firm and soft 212, flare and bright 245, sleepy 200.
   - Reason: Hester's exasperated clip sits near 280-325 Hz after the change, and the screen allows only 165-260 Hz.
   - The changes are listed in each recipe under `pitch_caps`.
5. **Ming prompts:** Ming takes a 4-8 s cut of each reference. Whisper word times set the cut.
   - Ming's vocoder hard-clipped (flat tops at 1.0) on the converted references.
   - Its cuts were lowered to -23 LUFS and the clipped takes were re-rendered with the same seed and settings. Ming's pass rate on ghcblend went from 8/30 to 27/30.
6. **Emotion, per mood** (moods and words from lines10.json):
   - **Chatterbox:**
     - Takes 0 and 1 use the drive table's `cbx` exaggeration and cfg_weight.
     - Take 2 uses `cbx_hot` for the lively drives. Temperature 0.8.
   - **VoxCPM2:**
     - Takes 0 and 2 are "ultimate clone": the mood reference plus its words.
     - Take 1 is "controllable clone", with the drive's style note.
   - **Ming:**
     - Take 0 is TTS with its inline tags ([Laughter], [Sigh], [Dissatisfaction-hnn]), greedy.
     - Take 1 is the EMOTION task: 高兴 (happy) for bright, 愤怒 (angry) for flare. Other drives get TTS at temperature 0.6.
     - Take 2 is TTS with tags at temperature 0.6.
   - **Fill takes 3-5:** made only for lines with fewer than 2 passing takes. They use the variant's calmer sunny reference and are marked `fill` in the recipe.
7. **Seeds:** seed = 10000 + 1000 x variant index + 300 x teacher index + 10 x line + take.
   - Variant indexes: mixmod 4, ghblend 5, hmod2 11, gmod2 12, ghcblend 13.
   - Teacher indexes: cbx 0, vox 1, ming 2.
   - Every take's seed and settings are in its recipe.json.

## Screen (on the pod)

The rules:
- faster-whisper large-v3 WER of 0.25 or less. Dialect spellings (pedalin', ya, 'til, onnn) and laughs are normalised.
- F0 median between 165 and 260 Hz.
- No clipping, meaning flat tops: 3 or more identical samples at 95 % of the peak.
- No internal pause over 1.0 s, and no lead or trail silence over 1.5 s.
- No warble. A pitch-jump rate above 0.15 fails; that bar is set from the sources' own clips.
- A speaking rate of 7 to 24 characters per second.

Picking: score = liveliness/100 (the blandness.py meter) + (ECAPA consistency with the variant's other takes - median) - 0.5 x WER. The best 2 passing takes are kept per line.

| Variant | Teacher | Pass / made | Kept | Mean WER | Liveliness | F0 median (Hz) | Lines short of 2 |
|---|---|---|---|---|---|---|---|
| mixmod | Chatterbox | 24/42 | 17 | 0.031 | 76 | 221 | 3, 4, 8 |
| mixmod | VoxCPM2 | 24/39 | 20 | 0.046 | 80 | 214 | none |
| mixmod | Ming | 25/36 | 19 | 0.081 | 65 | 209 | 4 |
| ghcblend | Chatterbox | 25/42 | 18 | 0.034 | 80 | 204 | 3, 8 |
| ghcblend | VoxCPM2 | 24/36 | 20 | 0.040 | 79 | 219 | none |
| ghcblend | Ming | 27/30 | 20 | 0.073 | 73 | 201 | none |
| hmod2 | Chatterbox | 29/42 | 19 | 0.028 | 73 | 216 | 3 |
| hmod2 | VoxCPM2 | 28/36 | 20 | 0.048 | 74 | 217 | none |
| hmod2 | Ming | 23/42 | 17 | 0.093 | 84 | 211 | 4, 7 |
| gmod2 | Chatterbox | 27/39 | 19 | 0.041 | 80 | 206 | 3 |
| gmod2 | VoxCPM2 | 22/42 | 19 | 0.050 | 78 | 230 | 3 |
| gmod2 | Ming | 26/33 | 20 | 0.090 | 74 | 209 | none |
| ghblend | Chatterbox | 21/45 | 18 | 0.045 | 80 | 224 | 3, 8 |
| ghblend | VoxCPM2 | 23/39 | 19 | 0.037 | 80 | 217 | 4 |
| ghblend | Ming | 30/36 | 20 | 0.074 | 67 | 203 | none |

- Almost every failure was F0 above 260 Hz on the lively lines: 3 and 8 (flare) and 4 and 7 (bright).
- The empty slots are the same lines. "Oh, come onnn! Bad bike!" goes above 260 Hz even on the calm reference.
- Each "Lines short of 2" line still has one passing take unless the recipe shows none for it.
- The plain clones for calibration: same teachers, unmodified Hester and S_002191 references, lines 0, 3, 4 and 9. They also failed lines 3 and 4 on F0. So the ceiling is the screen rule meeting Taylor's loud moods, not a fault of the variants.

## Distinctness pre-check (quick, on the pod)

Calibration (centroid against centroid):
- **Same woman, two halves of her own audio:** ECAPA 0.90-0.99, WavLM 0.988-0.999.
- **Plain clone by the same teachers:** Hester ECAPA 0.78, WavLM 0.967. S_002191 ECAPA 0.87, WavLM 0.990.
  - Per teacher, ECAPA runs from 0.57 (Ming on Hester) to 0.87 (Chatterbox on S_002191).
- **Different real women among the 5 sources:** ECAPA -0.01 to 0.44 (the two GLOBE women are the closest pair). WavLM 0.59 to 0.92.

The rule: rel = (score - closest stranger) / (plain clone - closest stranger), for each source and each model.
- Sources without a plain-clone control use their half-split self-similarity instead.
- Distinct means rel is under 0.5 for every source on both models. Borderline is 0.5 to 0.75. Not hers is 0.75 or more.

Results:
- **mixmod, ghcblend, hmod2, gmod2:** distinct. Their worst rel is 0.28 to 0.36.
  - On WavLM, hmod2 and gmod2 are no closer to their source than the other real women are.
- **ghblend:** borderline (worst rel 0.52 on Hester, ECAPA 0.52). Its push is ghcblend, made by adding Castille as a third partner.

The pushes that were done:
- hmod (Praat, formant 1.10, +1 st) was borderline (rel 0.58) and its takes ran high in pitch. It was replaced by hmod2, which has more formant shift and a slightly lower pitch.
- gmod (Praat, formant 1.09, +2 st) was distinct at rel 0.38. gmod2 brought it to 0.28.
- hcblend (Hester + Castille at 70/30 and 55/45) stayed on Hester: ECAPA 0.70, WavLM 0.982, rel 1.26. **Not hers.** It was dropped.
- S_002191 + S_007685 (60/40, 50/50, then 30/70) stayed close to both: ECAPA 0.75 and 0.70, WavLM 0.97, rel 0.79. **Not hers.** It was dropped, because the two GLOBE voices are already close to each other.

Caveats for the judge step:
- ACCENT.md 3.5's bar is set on clip pairs: ECAPA 0.369 (the EER threshold) and WavLM 0.892.
  - Applied to centroids, it would also fail two different real women (S_002191 and S_007685 score 0.44 against each other).
  - So the strict test should calibrate its bar at the level it tests. That means centroids against centroids, or clip pairs against clip pairs.
- Under the strict clip-pair bar applied to centroids, no variant passes ECAPA, because every one stays above 0.369 against S_002191 or Hester.
- Takes from S_002191's reading pull the blends toward S_002191. The fill takes, made on the sunny reference, raised ghblend's S_002191 score from 0.57 to 0.64.
- Teacher matters. VoxCPM2 takes are the most distinct, Chatterbox and Ming a little less. The per-teacher numbers are in TIMBRE_PRECHECK.json and in each recipe.json.

## Licences
- **Teachers:** Chatterbox 0.5B (MIT, watermark kept), VoxCPM2 (Apache-2.0) and Ming-3.0-tts-0.5B (MIT). ChatterboxVC (MIT) made the blend references.
- **ZONOS3-Mini was not used.** Its steering sets carry an open flag for possible CC BY-NC data, which rule 5 forbids.
- **Reference changes only:** pyworld/WORLD (MIT / modified BSD) and Praat via parselmouth (GPL-3.0).
- **Measurement only:** faster-whisper (MIT), ECAPA (Apache-2.0), WavLM-base-plus-SV (no licence tag) and the blandness meter.

## Files
- `voice7/build/<variant>/<teacher>/`:
  - `l<i>_t<k>.wav`: 16 kHz mono 16-bit.
  - `full/l<i>_t<k>.wav`: the original at the teacher's rate (Chatterbox 24 kHz, VoxCPM2 48 kHz, Ming 44.1 kHz).
  - `recipe.json`: sources with provenance links, changes, references per mood, teacher and licence, every take's settings and seed, screen metrics and per-teacher distinctness.
- `voice7/build/TIMBRE_PRECHECK.json`: calibration, rel values and verdicts for all 9 variants tried.
- `voice7/build/_pack/`:
  - The pod's `screen.json` (all takes, fail reasons, picks).
  - `sv_sources.json` (source baselines, clip-pair bars).
  - `refcheck.json` (reference-level checks of every candidate).
  - `pack/manifest.json`.
- `voice7/build/pod/`: every pod script. The order is mkrefs_blend.py, mkrefs_mod.py, world_mod.py, refcheck.py, capref.py, qcut.py, render_*.py, fill.py, screen.py, pack.py.
- `voice7/build/tools/`: local scripts (prep_sv.py, finalize.py, precheck.py).
- **On the pod (persists on /workspace):**
  - `/workspace/taylor/voice7/build/refs7/<variant>@<recipe>/`: the changed reference sets. `chosen.json` maps each variant to its set.
  - `/workspace/taylor/voice7/build/takes/`: all takes, including the failed variants and the controls.
  - `/workspace/taylor/voice7/build/res/`: metrics and embeddings.
  - Logs are in `/workspace/taylor/voice7/logs/b_*.log`.
- **Records updated:** `voice7/SOURCES.json` (backup in build/logs/SOURCES.before_build.json) and `voice7/CREDITS.md` (backup in build/logs/CREDITS.before_build.md).
