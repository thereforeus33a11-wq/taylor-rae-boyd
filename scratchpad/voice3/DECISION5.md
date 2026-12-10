# Taylor's voice: decision 5 (5 Dec 2026)

## Verdict: three candidates to listen to. None passes every bar yet.

- We built her voice from real, licence-clean recordings, then changed it so it is hers.
- Three voices are distinct from every source on two voice-ID models. No judge linked any of them to a famous person.
- But the judges do not hear them as more natural than the old flat voice. Naturalness is 5.1 to 5.8. The old b22 voice got 7.1.
- Liveliness is mixed. On the same 3 lines, voice A beat the old voice (6.7 against 6.3). B and C did not.
- The accent is not there yet. Accent scores are 1.7 to 2.2. The bar is 6.
- **Recommended pick: A (gmod2, VoxCPM2), for now.** Your ears decide. Please compare A, B and C with the two OLD clips.
- Do not render the phone dataset until you have listened. The phone voice can only be as alive as these clips.
- **Both pods are stopped and EXITED.** Nothing is billing GPU time.

## 1. What to listen to

All files are in `voice7/listen/`. The 14 mp3 files below were sent straight to you on 5 Dec 2026. Every clip is set to about the same loudness (-18 LUFS), so loudness does not bias you.

| File | What it is |
|---|---|
| `A_gmod2-mod_voxcpm2_all_moods.mp3` (and `.wav`) | Voice A: all 10 lines, 0.6 s gaps, 97 s |
| `A_..._best1_line2_teasing`, `best2_line4_bad-bike-flare`, `best3_line5_gossip-laugh` | A's 3 best lines |
| `B_mixmod-blend-mod_chatterbox_all_moods.mp3` (and `.wav`) | Voice B: all 10 lines, 100 s |
| `B_..._best1_line10_soft-caring`, `best2_line2_teasing`, `best3_line4_bad-bike-flare` | B's 3 best lines |
| `C_mixmod-blend-mod_ming_all_moods.mp3` (and `.wav`) | Voice C: all 10 lines, 103 s |
| `C_..._best1_line10_soft-caring`, `best2_line4_bad-bike-flare`, `best3_line5_gossip-laugh` | C's 3 best lines |
| `OLD_b22_hybrid_7lines.mp3` | The old b22 voice you called flat (7 lines) |
| `OLD_kokoro_vowel_rewrite_3lines.mp3` | The old Kokoro accent test (3 lines) |

- The montages use the exact takes the judges heard, at the engine's full sample rate.
- "Best lines" are the top 3 by the blind judges (liveliness, real person, naturalness and emotion read correctly), one per mood.
- Line order: 1 warm hello, 2 teasing, 3 blunt but sweet, 4 bad bike, 5 gossip laugh, 6 lazy porch, 7 confident and wrong, 8 funny story with a laugh, 9 annoyed at a customer, 10 soft and caring.
- Only gain was changed. A light peak limiter caught a few loud peaks (C needed it most). The Chatterbox watermark in B stays in.
- The build list is in `voice7/decide/listen_manifest.json`.

## 2. The three voices

### A. gmod2 on VoxCPM2 (recommended for now)
- **Source:** one woman, GLOBE speaker S_002191 (from Mozilla Common Voice, CC0). She is the most Southern clean voice we found.
- **What was changed:** her reference clips only. WORLD vocoder: formants x1.11, pitch +2 semitones, pitch range x1.3, a little more breath grain. Then VoxCPM2 re-performed every line in each mood. No source audio is in any take.
- **Engine:** VoxCPM2 (Apache-2.0), "ultimate clone" and "controllable clone" with a style note per mood.
- **Scores (blind, 3 judges, 10 lines):** emotion read correctly 0.78, lively 5.87, real person 5.47, natural 5.73, age 26, accent 2.17.
- **On the same 3 lines as the old voice:** lively 6.67 (old 6.33), real person 6.22 (old 6.33), natural 6.56 (old 7.11).
- **Prosody meter:** liveliness 84.7 (old 59.9). Mood contrast 3.5 semitones, just under the 4 target. Her flare line is not higher than her sleepy line.
- **Distinctness:** passes on both models, with the strict outlier rule too. ECAPA 0.466 to S_002191, against a stranger bound of 0.512. WavLM 0.890, against 0.960.
- **Weak points:** heard as "put-on Southern" or General American. A third of answers called it a bit cartoonish. The timbre is only distinct on VoxCPM2: the same recipe on Chatterbox and Ming stayed too close to S_002191. So the dataset must be rendered with VoxCPM2, and re-checked.

### B. mixmod on Chatterbox
- **Sources:** a blend of three women. S_002191 40 % and S_007685 30 % (both GLOBE, CC0), and Allyson Hester 30 % (LibriVox, public domain).
- **What was changed:** ChatterboxVC (MIT) turned each reference into the blended timbre. Then Praat moved formants x1.08, pitch +1.5 semitones, range x1.15. Then Chatterbox re-performed every line.
- **Engine:** Chatterbox 0.5B (MIT). Its inaudible Perth watermark stays in.
- **Scores:** emotion 0.80, lively 5.37, real person 5.33, natural 5.80 (best of the three), age 27, accent 1.67.
- **On the same 3 lines as the old voice:** lively 5.67, real person 5.67, natural 6.00. All below the old voice.
- **Prosody meter:** 80.3. Contrast 3.6 semitones. Her bright line is not higher than her sleepy line.
- **Distinctness:** passes, strict rule too. But the ECAPA margin is thin: 0.497 against the 0.512 bound. WavLM 0.917 against 0.960.
- **Good point:** the mixmod recipe is distinct on all three engines, so it is the most robust "hers".

### C. mixmod on Ming
- **Sources and changes:** the same mixmod references as B.
- **Engine:** Ming-3.0-tts-0.5B (MIT), with its laugh and sigh tags and its happy and angry modes.
- **Scores:** emotion 0.72, lively 5.17, real person 5.00, natural 5.13, age 25.5, accent 1.67.
- **Prosody meter:** 76.8. It meets both mood targets: contrast 4.9 semitones, and flare and bright 3.8 semitones above sleepy. So it has the widest mood range by the meter, but the judges heard it as the least natural.
- **Distinctness:** passes, strict rule too. ECAPA 0.471, WavLM 0.919.

### Left out, and why
- **hmod2 on Ming** ranked third on the judges' score. But a voice-ID model still singles out Hester as its source (outlier z 3.8; the rule in ACCENT.md 3.5 allows at most 3). It also has no take for line 8. You asked for a voice that is distinctly hers, so C took its place.
- **hmod2 on Chatterbox** was the liveliest (6.47) and quite natural (6.27). But judges called it girlish in 81 % of answers, and it has the same Hester outlier flag.
- **ghcblend on Chatterbox** was the most natural (6.33) and among the most Southern (2.83). But it stays too close to S_002191, so it is not hers.
- A weak pattern: the voices closer to a real source sounded a bit more natural. The change costs some naturalness. The plan says it must not, so the next round works on this.

## 3. Proof that the voice is hers

- **Models:** ECAPA (speechbrain spkrec-ecapa-voxceleb, Apache-2.0) and WavLM-base-plus-SV (check only).
- **Compared against:** the 5 sources (S_002191, S_007685, Hester, Pam Castille, Annie Hendren) plus 33 other GLOBE women (CC0). Nobody was identified.
- **Method:** a 10-clip average of each voice against a 10-clip average of each person, 200 random draws.
- **Bars, set at that same level:**
  - Same person: ECAPA 0.884 or more, WavLM 0.976 or more.
  - Two different real women, 99th percentile: ECAPA 0.512, WavLM 0.960. This is the binding test.
  - Pass means: below both, on both models, against every person, and the nearest person is not an outlier (z 3 or less).
- **Controls:** plain clones fail clearly. Hester clone: ECAPA 0.79, WavLM 0.976. S_002191 clone: ECAPA 0.84, WavLM 0.986. So the test does catch a copied voice.

| Voice | Nearest on ECAPA | ECAPA score (bound 0.512) | Nearest on WavLM | WavLM score (bound 0.960) | Outlier z (ECAPA / WavLM) | One voice across moods |
|---|---|---|---|---|---|---|
| A gmod2/vox | S_002191 | 0.466 | another GLOBE woman, then Hester | 0.890 | 2.58 / 1.46 | pass |
| B mixmod/cbx | S_002191 | 0.497 | Hester | 0.917 | 2.41 / 1.51 | pass |
| C mixmod/ming | S_002191 | 0.471 | Hester | 0.919 | 2.76 / 1.60 | pass |

- **Famous person:** no judge named anyone. That covers 357 emotion answers, 63 accent answers and the calibration clips.
- **Still to do:** run this check again on the phone dataset and on the final phone voice. A student model can drift.
- Full numbers: `voice7/judge/TIMBRE_CHECK.json`.

## 4. Licences and credits

- **Sources (all clean under the licence rule):**
  - GLOBE S_002191 and S_007685: CC0-1.0, from Mozilla Common Voice. The speakers are anonymous. We never try to identify them.
  - Allyson Hester: LibriVox, public domain ("LibriVox recordings are in the public domain ... chop them up, remix them").
- **Engines:** VoxCPM2 Apache-2.0; Chatterbox 0.5B and ChatterboxVC MIT (watermark kept); Ming-3.0-tts-0.5B MIT. All allow training her phone voice on their output.
- **Reference tools:** WORLD/pyworld (MIT, modified BSD); Praat through parselmouth (GPL-3.0; it only touched references).
- **Not used:** ZONOS3-Mini (open flag that some steering data may be non-commercial). IndexTTS, Fish and F5 are out under the licence rule (their terms limit training other models).
- **Credits:** none are legally required, because every source is public domain or CC0. Courtesy lines are in `voice7/CREDITS.md`, section "Sources inside the build variants". They can go on an About page. Never link a source name to Taylor in marketing.
- **Provenance** for every source (URL, licence quotes, published speaker label, retrieval date, sha256, duration): `voice7/SOURCES.json`.

## 5. Recommended pick

**A, gmod2 on VoxCPM2, as the lead. B is the backup.**
- A has the best overall judge score, and it is the only one livelier than the old voice on the shared lines.
- It passes distinctness with the widest ECAPA margin of the three, and holds together best across moods.
- VoxCPM2 is the fastest engine (about 2 times real time) and Apache-2.0. That makes the phone dataset cheaper.
- Choose B if you prefer its sound. Its blend of three women makes it the most robustly "hers".
- Choose none if all three still sound flat to you next to the OLD clips. Then we do the fix round first (step 2 below).

## 6. Next steps, with time and cost

Pod prices are at 2.69 USD per hour. Judge calls cost about 0.013 to 0.05 USD each, depending on the model and clip length. Estimates are marked (est.).

1. **You listen** (free). Tell us: which of A, B, C sounds most like Taylor? Is it livelier than OLD? Anything to change (pitch, age, grit)?
2. **Fix round, recommended before the dataset** (est. 1 to 1.5 h of pod, 3 to 4 USD, plus 1 to 2 USD of judges).
   - Restart the pod and reinstall the engines: 15 to 20 minutes.
   - Render the chosen timbre with less processing in the chain, which may be what costs naturalness.
   - Let the loud moods go higher: raise the 260 Hz pitch ceiling for the flare and bright lines.
   - Re-judge lines 1, 4 and 5 against the old voice, and redo the distinctness check.
   - Go on only if naturalness and liveliness reach the old voice's level and distinctness still passes.
3. **Accent** (est. about 40 minutes of pod plus 1 USD of judges, 3 to 4 USD in all).
   - The multi-speaker accent fine-tune (E3) needs at least 10 hours from 50 Southern speakers. The searches found only about 10 usable Southern women, and most are over 40 or only mildly Southern. So E3 cannot be done from these sources.
   - The cheaper route is the phoneme test (ACCENT.md P1): an engine that reads phonemes speaks the drawl in her timbre. Each engine's licence is checked first.
   - The phone voice can only keep an accent that is in its training audio.
4. **The phone dataset** (from ON_DEVICE.md; est. 2 to 3 h of pod with VoxCPM2).
   - The line list has 3,547 lines in 7 moods, about 3.9 h of speech. That is the proven minimum. About 8 hours (about 7,000 lines) is the robust target, which roughly doubles the render time.
   - Each line gets 2 to 3 takes. Takes are screened for word errors, pitch, one timbre and liveliness.
   - With Chatterbox (voice B) the render takes about 2.4 times longer.
5. **Piper phone voice training** (from ON_DEVICE.md and RUN.md; est. 2.5 to 3.5 h of pod).
   - Piper "medium", one speaker per mood, warm start from hifi_tts_92 (CC BY 4.0). It runs on the phone through the existing speech worker.
   - Then a check against the dataset: mood pitch range and tempo, the distinctness check, and a short judge round (est. 1 to 3 USD).
6. **Total for steps 4 and 5:** about 5 to 7 hours of pod, about 13 to 19 USD, plus about 1 to 3 USD of judges (est.). With the 8 h target: about 8 to 10 hours, about 22 to 27 USD.

## 7. Spend this round and pod states

- **Pod 30uguitjn0lb2h** (RTX PRO 6000, 2.69 USD/h): ran from 02:51 to 09:09 UTC, about 6.3 hours, about **16.9 USD**.
  - Active GPU work was about 2.75 hours: setup 0.6 h, build 1.65 h, distinctness check 0.5 h.
  - The rest was idle time while the source search and judging ran on the CPU side.
  - It was idle (GPU 0 MiB, no jobs) when I stopped it. **Final state: EXITED.**
- **Pod 2xflndcnslwqgy:** its host had no free GPU, so it never ran this round. **Final state: EXITED.**
- The other pod on the account (yume-range-3) was not used or touched.
- The network volume pzgwdzite9 keeps its files and a small storage charge.
- **Judges:** about **13.6 USD** in all: LibriVox search 1.0, GLOBE search 2.5, acting search 0.85, dataset search 1.7, shortlist 0.5, judge step about 7.
  - That is about 1.6 USD over the 12 USD cap. The search steps priced calls at 0.013 USD, but the judge step measured 0.026 to 0.05 USD per call. So the true total may be somewhat higher.
  - This decision step made no judge calls and no pod jobs.
- **Round total:** about 30.5 USD (pod 16.9 plus judges 13.6).
- **Venice balance:** 40.26. Credit was added during the round, so the balance cannot show spend directly.
- Pod record: `voice7/decide/POD_FINAL.json`.

## 8. Files

- Listening pack: `voice7/listen/` (montages and best lines as mp3 and wav, plus OLD clips).
- Scorecard: `voice7/judge/SCORECARD.md`, `voice7/judge/scores.json`, `voice7/judge/prosody.json`.
- Distinctness: `voice7/judge/TIMBRE_CHECK.json`.
- Build recipes: `voice7/build/RESULT.md`, and `voice7/build/<variant>/<engine>/recipe.json` (seeds and settings for every take).
- Sources and credits: `voice7/SOURCES.json`, `voice7/CREDITS.md`, `voice7/shortlist/SHORTLIST.md`.
- Engine installs: `voice7/gpu/INSTALL.md`.
- The listen build script: `voice7/decide/make_listen.py`.
