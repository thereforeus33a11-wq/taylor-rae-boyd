# Taylor's accent: decision (4 Dec 2026)

## Decision: no voice yet. Do not build the dataset.

None of the 30 bake-off auditions, and none of the 24 from round 5, can become her voice.

- **The target:** overall, accent and expressiveness each at least 6, no cartoon or girlish tags, and pitch inside her band.
- **What we got:** the best audition reached 3.3 on overall, 3.3 on accent and 4.0 on expressiveness.
- **How far the judges went:** across all 90 judge answers, not one judge gave a 6 or more on accent, overall or expressiveness.

So:
- Do not run `dataset.py` and do not change it yet.
- Do not spend more money on the four models already tried (Qwen VoiceDesign, MOSS, VoxCPM2, Maya1). This includes new descriptions, more seeds and more respelling.
- Run the next steps below instead, in this order: E2a (about $0.18), then E1 (about $4.4 at most), with a stop rule after each.
- The user then decides on E3, which needs their OK.

**The pod is idle and billing $2.69/h.** At 23:42 pod time the GPU showed 0 % and 0 MiB. Stop it now unless E1 will start within about 15 minutes. While writing this I made only 3 read-only calls to the pod and no judge calls.

## 1. Scorecard against the target

| Target | Best reached | Which audition |
|---|---|---|
| overall ≥ 6 | 3.33 | b22 A_qa_docs_std_k11 (Qwen VD) |
| accent ≥ 6 | 3.33 | b05 A_qa_med_say_k12, b23 A_qa_med_say_k01 (Qwen VD); b14 B_ms_m_drawl_std_k02 (MOSS, heard as an older man) |
| expressiveness ≥ 6 | 4.0 | b12 B_vxrestyle_qa_short_std_k00 (VoxCPM2 re-style; consistency 5.7) |
| no cartoon or girlish tag (from 2+ judges) | 23 of 30 pass | the passing ones still score 3.3 or less on accent |
| pitch in band (160–230 Hz) | 30 of 30 pass on the meter | the judges still heard Qwen as "mid" or "mid-high" in 46 of 48 answers |

How the 90 judge answers were spread (score: number of answers):

| Measure | 1 | 2 | 3 | 4 | 5 | 6 or more |
|---|---|---|---|---|---|---|
| accent | 10 | 23 | 42 | 11 | 4 | 0 |
| overall | 16 | 23 | 40 | 10 | 1 | 0 |
| expressiveness | 13 | 17 | 45 | 13 | 2 | 0 |

In 56 of the 90 answers, the accent the judge reported hearing was "General American".

## 2. Methods compared (unblinded)

All averages are over 3 judges with REPS=1. In each "a / b" cell, a is the mean over that model's auditions and b is its best audition.

| Model | n | Total | Overall | Accent | Expressiveness | Consistency (mean) | BLANDNESS (mean / min) | F0 (mean) | Pitch the judges heard | Problem mentions |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-TTS VoiceDesign | 16 | 1.45 / 2.36 | 2.69 / 3.33 | 2.75 / 3.33 | 2.96 / 3.67 | 6.6 | 35.4 / 23.0 | 204 Hz | mid 33, mid-high 13, low-mid 2 | general-american 32, cartoon 13, breathy 5 |
| VoxCPM2 | 6 | 1.09 / 1.80 | 2.44 / 3.0 | 2.83 / 3.00 | 2.61 / 4.00 | 6.4 | 34.2 / 23.8 | 198 Hz | mid 12, mid-high 4 | general-american 10, cartoon 5 |
| MOSS-VoiceGenerator | 4 | 0.22 / 1.15 | 2.25 / 3.0 | 2.83 / 3.33 | 2.42 / 3.00 | 6.3 | 50.4 / 43.1 | 191 Hz | low 5, low-mid 2, mid 4 | general-american 6, rasp-old-motherly 5 |
| Maya1 | 4 | 0.24 / 0.56 | 2.25 / 2.7 | 2.42 / 2.67 | 2.17 / 2.33 | 7.1 | 54.4 / 44.1 | 199 Hz | mid 8, mid-high 4 | general-american 9, cartoon 3 |

**By text kind**

| Text | n | Total | Accent | Expressiveness | Cartoon mentions | General-American mentions |
|---|---|---|---|---|---|---|
| standard | 15 | 1.18 | 2.67 | 2.84 | 4 | 36 |
| respelled ("say") | 15 | 0.92 | 2.80 | 2.58 | 20 | 21 |

Respelling buys about 0.1 of accent and costs five times as many cartoon tags.

**By Qwen instruct (mean total; accent)**
- med: 1.75; 3.08. It was the most Southern, but the judges heard it as breathy or sultry and too slow.
- short: 1.54; 2.58.
- docs: 1.28; 2.58. This was the most natural, with naturalness up to 5.3.
- zh: 1.23; 2.75.

## 3. What came closest, and why it still fails

The table gives each one's recipe. The recipe of record is the saved wav. Qwen draws were made 16 to a batch, so the seed reproduces a draw only with the same batch, software and GPU.

| Audition | Recipe | Strength | Why it fails |
|---|---|---|---|
| **b22** A_qa_docs_std_k11 | Qwen3-TTS-12Hz-1.7B-VoiceDesign; instruct `Female, Southern US accent, low-mid pitch, warm and hospitable tone.`; standard L0 text; `torch.manual_seed(1000)`, batch of 16, draw k=11, default sampling (0.9/50/1.0/1.05). Lines 1–6: Qwen3-TTS-12Hz-1.7B-Base ICL from that draw, clone seeds 7000+n. | Best overall (3.33), naturalness (5.33) and age (6.0). F0 207 Hz, the middle of her band. | General American (3 of 3 judges) and a narrator read: accent 2.67. |
| **b24** A_qa_docs_std_k06 | Same as b22, but draw k=6. | Won the tie-break (2.18 at REPS=2). Age 5.8–6. | General American in 6 of 6 answers. L0 sits at 229.8 Hz, the top edge of her band (the meter flags it HIGH). |
| **b05** A_qa_med_say_k12 (b23 is k01) | Qwen VD with the "med" instruct (BAKEOFF.md, section A), respelled text, `torch.manual_seed(1003)`, draw k=12. | Most accent (3.33). | Breathy or sultry and too slow. The judges heard the "Ah" respelling as a glitch. |
| b14 B_ms_m_drawl_std_k02 | MOSS-VoiceGenerator m_drawl, seed 6000, draw 2. | Accent 3.33. | All three judges heard a man: age 1.67, "older Southern male". |
| b12 B_vxrestyle_qa_short_std_k00 | VoxCPM2 controllable clone of a Qwen draw, plus a drawl style note. | Most expressive (4.0). | Inconsistent speaker (5.7); accent 3.0. |

Files:
- 16 kHz copies: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice3/bake/aud/<audition>_l0.wav`
- Full rate on the pod: `/workspace/taylor/accent/aud/<audition>_l<i>.wav` and `/workspace/taylor/accent/mine/qwen/qa_docs_std_k11.wav`

b22 is worth keeping as a timbre anchor, meaning a source for the speaker embedding (see E2b). It is not an accent source.

## 4. Why nothing works (evidence)

1. **These models cannot produce the accent we need.**
   - Four models, 200 mined draws, 30 auditions and 90 judge answers produced no accent score above 5. Round 5 (24 Qwen auditions) was no better.
   - Most answers were "General American" or "fake/robotic/forced Southern".
   - The three judges do not agree on which audition is most Southern. Spearman correlations on accent between pairs of judges are 0.13, −0.06 and 0.30. Judge means are flash 3.40, neon 3.03 and pro 1.77.
   - So the ranking inside the 30 is noise. No audition is a near miss that more seeds would push over 6.
   - This matches SHORTLIST section 0: none of these models has published evidence of a Southern US accent. Accent is their least reliable attribute, and Maya1's vocabulary has no Southern option at all.
2. **The bake-off picked on the wrong thing.**
   - The 30 auditions came out of 200 mined draws: Whisper WER first, then F0 band, then **lowest BLANDNESS** (`pod/msel.py`). Accent was never part of the choice.
   - The meter's liveliness is a weak stand-in for what the judges hear. Expressiveness vs BLANDNESS gives Spearman −0.36, and all 30 auditions were called bland-flat, including the ones the meter rated liveliest (b02 at 23, b26 at 24).
   - This does not change point 1. It does mean that the next mining run has to pick on accent first.
3. **Respelling backfires** (section 2): +0.13 accent, five times the cartoon tags, and glitch reads ("Ah" for I; "sod" and "tom" heard for side and time).
4. **The pitch wording has side effects.**
   - "low-mid pitch, warm, chest resonance, long stretched vowels" brought the F0 into her band (174–229 Hz, against 240–340 Hz in round 5).
   - But it pushed Qwen toward breathy, sultry and sleepy reads, and MOSS and VoxCPM2's drawl variants toward an older man.
   - The judges still heard Qwen's timbre as mid or mid-high: being in the F0 band is not the same as sounding low-mid.
5. **Unknown: does cloning lose the accent?** The judges heard the native L0 draw and lines 2–7 cloned from it as one clip, so we cannot separate the two. Every next step therefore judges L0 alone (stage A) first, then the clones (stage B).

## 5. Next experiments (ranked, each with a stop rule)

Everything below keeps the hard rules:
- No real person's voice is cloned, imitated, converted or used as a voice or style reference.
- Every model's license is stated.
- Judges cost about $0.03 per call and the pod $2.69/h.
- Nothing is left running idle.

### E2a. Can the vowels alone make the judges hear Texas? (local, about $0.18, no pod)

This tests the one route that does not depend on any model already knowing a Southern accent: write the accent as phonemes.

**How**
1. Take the 7 audition lines through the phone's own phonemizer: `phone_norm.mjs` plus espeak-ng from `live/vendor/kokoro`.
2. Apply a small, fixed IPA rewrite:
   - /aɪ/ becomes [aː] at the end of a word and before voiced sounds (I, my, time, ride, five, side). Keep [aɪ] before voiceless sounds (like, right, bike, twice).
   - Unstressed -ɪŋ becomes -ɪn.
   - /ɛ/ becomes [ɪ] before n and m (ten, when, again).
   - Breaking of /æ/ in stressed closed syllables ("bad" said as bay-ad) is optional: make one version with it and one without.
   - Keep every r.
3. Have Kokoro speak each version from phonemes, using the ONNX model already in the repo (`taylor/live/vendor/kokoro/models/kokoro/onnx/model_quantized.onnx`) on the local CPU, with the same voice and speed for both versions.

**Judging:** an accent-only prompt to all 3 judges on the standard clip and the rewritten clip. That is 6 calls, about $0.18.

**Stop rule:** go on to E2b only if all three hold for the rewritten clip:
- its accent average is at least 5,
- it beats the standard clip by at least 2,
- no 2 judges tag it cartoon.

**License:** Kokoro-82M weights and kokoro-js are Apache-2.0. Kokoro's stock voices are synthetic, of unstated origin, so here they only carry the phonemes; the timbre comes from our own designed voice in E2b.

### E2b. Move those vowels onto her timbre (pod about 10 min, about $0.45, plus judges about $0.18)

**How**
1. In qwen-env (already installed), use a Qwen3-TTS Base hybrid prompt, as RUN.md describes for lever D and dataset.py already uses:
   - `ref_code` from the rewritten Kokoro clip,
   - `ref_spk_embedding` from the b22 L0 draw,
   - `icl_mode=True`.
2. Speak the 7 lines in standard spelling.
3. Check with WavLM-SV that the result is still the b22 voice.
4. Run judge3 stage B with REPS=2.

**Pass:** accent at least 6, with personality and age at least 5.

Licenses: Qwen3-TTS is Apache-2.0, and its outputs are ours.

### E1. Accent-first mining in a new kind of model (at most about $4.4: pod about $2.05, judges about $2.3)

These are untested models that sample a speaker from very large real-speech corpora, where native Southern speakers exist. The voice is generated, not cloned.

**Models**
- **Higgs Audio v2** (`bosonai/higgs-audio-v2-generation-3B-base`). This is the fallback SHORTLIST planned for when models 1–3 failed, and they did.
- **Dia2-2B** (`nari-labs/Dia2-2B`), Apache-2.0.

**0. Free disk first.**
- `/` is at 92 of 120 GB, and Higgs plus Dia2 add about 30 GB of environments and weights.
- Prune `/root/tl/uvcache` (about 23 GB).
- Delete `/root/tl/maya-env` and the maya1 weights (about 13 GB). Maya1 came last and has a Llama-licence caveat.
- All of these are ours under `/root/tl`.

**1. Install both in parallel** with `setsid nohup`, logs under `/workspace/taylor/accent/logs/`. About 12 min.

**2. Text.** One draw is one paragraph of standard spelling, so one draw is one voice. Use L0 followed by SHORTLIST's diagnostic L1: "Well, I don't mind ridin' five miles in this heat, but my tire's been flat twice since Wednesday." Do not respell.

**3. Conditions, 16 seeds each, temperature 0.7–1.0:**
- Higgs smart voice with no description;
- Higgs smart voice plus a scene file ("recorded on a front porch in a small town in rural East Texas");
- Higgs `profile:` description: "Young woman in her twenties, born and raised in a small town in rural East Texas, natural Southern drawl, clear and firm voice, relaxed and confident." Leave out "low/warm/chest/alto/husky", which drew breathy and older reads;
- the same description at temperature 1.0;
- Dia2 × 2 conditions.

That is about 96 draws and about 10 min.

**4. Screen on the pod** with the existing `asr.py`, `wern.py` and `msel.py`: WER at most 0.2 and median F0 165–230 Hz. **Do not rank by BLANDNESS.**

**5. Accent-only pre-screen.** One call per passing draw, at most 30, which costs at most $0.90. Use gemini-4-neon: its accent scores agree best with the harshest judge (0.30, against −0.06 for flash).

It returns:
- the accent heard,
- a 1–10 score for "a native rural Texan",
- which features it hears (Ah for I, -in', pin/pen, drawl glides),
- pitch,
- girlish, cartoon or breathy (yes or no),
- age,
- **"sounds like a specific famous person? name or none"**. Drop any draw that names someone.

**Stop rule:** if no draw scores at least 6 with no flags, stop E1 here, at about $2.5 spent.

**6. Full judge.** Run judge3 stage A (L0 alone, REPS=2, 6 calls) on the top 4, about $0.72. Then run stage B on the top 2, comparing two ways of making lines 1–6: (a) Qwen Base ICL (the dataset path) and (b) the model's own reference-audio cloning from our own L0 draw. That is 4 auditions, about $0.72, plus about 10 min of pod, about $0.45.

**Licenses**
- **Dia2:** Apache-2.0.
- **Higgs Audio v2:** the Boson Higgs Audio 2 Community License. It allows this, with conditions:
  - commercial use is free under 100,000 annual active users;
  - if a model trained on its outputs is ever distributed or made available, it must be named "Higgs Audio 2 …" and credit Boson (§1.b.i);
  - its outputs must not improve another LLM, and Piper is not an LLM.

  This is fine for a private phone voice, but it is not Apache-clean. The user must accept it before a Higgs voice is used.

### E3. An accent adapter trained on many real Southern speakers (about $10–13, plus a day of work; needs the user's explicit OK)

Use this only if E1 and E2 fail. Of the routes here it has the best chance of producing a lived-in drawl, because fine-tuning on accented speech is the usual way a TTS model learns an accent. But it learns from real people's recordings, so the user has to decide whether that is acceptable.

**How**
1. Fine-tune Qwen3-TTS-12Hz-1.7B-Base on licensed multi-speaker Southern US speech: at least 10 h from at least 50 speakers.
2. Then use ICL from b22's designed L0, so the timbre is ours and the accent is learned from many speakers.
3. Check that the final reference is below the same-person bar against every training speaker, so it is no one in the data.

**Data:** Common Voice English (CC0) clips whose free-text accent names the US South or Texas.
- Count them for free first.
- Access now goes through Mozilla Data Collective; check its terms.

**Risk:** Qwen's official fine-tune recipe is single-speaker, so this needs a custom script.

**Cost:** about 1 h of data preparation ($2.69) + 2–3 h of training ($5.40–8.10) + judges (about $1.5).

### Optional: calibrate the judges (about $0.18; needs the user's OK)

We have never shown that these judges give a 6 or more to *any* voice, real or synthetic.
- **The test:** send one CC0 clip of a native rural East Texas woman, used only as a test item for the judges and never as input to a generator. That is 3 judges × REPS 2.
- **Reading it:** if a real native speaker scores 7–9, the bar stands. If she scores about 5, the bar of 6 is set above what these judges give anyone, and it should be reset against her score.

### Not worth more money

- More descriptions or seeds for Qwen VD, MOSS, VoxCPM2 or Maya1 (point 1 in section 4).
- Re-judging the 104 mined draws that passed the screens but were never auditioned: about $3.1, from the same distributions.
- More respelling.
- PSOLA pitch shifts: pitch is already in her band.
- Models whose licenses forbid training on their outputs: Higgs v3, Fish S2, Breeze TTS 2, Voxtral, and the commercial voice APIs.

### Budget

| Step | Pod | Judges | Total |
|---|---|---|---|
| E2a | $0 | $0.18 | $0.18 |
| E2b (only if E2a passes) | $0.45 | $0.18 | $0.63 |
| E1 to its stop rule | about $1.60 | at most $0.90 | about $2.50 |
| E1 to the end | about $2.05 | about $2.34 | about $4.40 |
| E3 (needs OK) | about $8–11 | about $1.50 | about $10–13 |

## 6. If a step finds a winner: making the 3,600 lines in ONE voice

1. **Reference:** use the winner's native L0 wav and the exact text it was spoken from. Write `/workspace/taylor/accent/win/design.json` as `{vid: {"lines": [...7 standard lines...], "ref_line": 0}}`, with `lines.json` (moods) and `{vid}_l0.wav` … `{vid}_l6.wav` beside it. That is the layout `dataset.py`'s `design_dir()` and `moodvoice.build_refs` read. Run with `DESIGN_DIR=/workspace/taylor/accent/win`.
2. **Engine:** stage B decides it.
   - Keep `dataset.py`'s Qwen3-TTS Base ICL path if the cloned lines score accent at least 6 and within 1 point of L0.
   - If not, put the winner model's own reference-audio cloning behind the same two calls (`create_voice_clone_prompt` and `generate_voice_clone`), taking our L0 as the reference.
3. **One voice:**
   - Keep the WavLM-SV gate already in the dataset (`ID_MIN`, calibrated on the winner's own clones).
   - Run `REFS_ONLY=1` and judge3 stage C on `moods/all_refs.wav` and `preview.wav` before the long run.
4. **Changes to `dataset.py` at that point:**
   - (a) Nothing else for the Qwen path, apart from `DESIGN_DIR`.
   - (b) Keep standard text (`r[2]`) and add no `say` column: respelling failed here.
   - (c) Add an accent-drift check, because the WER gate favours General American takes. After the first 300 kept lines, and again at the end, join about 1 % of each mood's kept lines and run one accent-only judge call per mood (about 6 calls, $0.18). Stop if accent falls more than 1 point below the reference.
   - (d) Log the WER-reject rate per mood.

## Files

All in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice3/`:
- **Inputs:** `judge.log`, `judged.json`, `judge_top.log`, `judged_top.json`, `unblind.json` and `BAKEOFF.md`.
- **Analysis:** `tools/methods.py`, the method breakdown in section 2.

Audio:
- Local: `bake/aud/` (named auditions) and `bake/mine/mine16/` (the 200 mined L0 draws, 16 kHz).
- On the pod: `/workspace/taylor/accent/aud/` and `/workspace/taylor/accent/mine/` (full rate).
