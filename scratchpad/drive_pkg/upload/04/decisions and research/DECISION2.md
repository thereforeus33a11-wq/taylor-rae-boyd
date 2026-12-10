# Taylor's accent: decision 2 (5 Dec 2026)

## Verdict: NO WINNER. Do not build the dataset.

- E2a passed its own stop rule, but only just, and it is not her voice.
- E2b failed. The vowels did not carry over onto her timbre (b22).
- E1 hit its stop rule. Higgs Audio v2 and Dia2-2B drew no Southern speaker in 96 draws.
- Nothing reached the bar: accent at least 6, with personality and age at least 5.
- So `dataset.py` stays untouched, and nothing was written to `/workspace/taylor/accent/win/`.
- **The pod is stopped.** It was idle (GPU 0 %, no jobs). I stopped it at 00:32 UTC, and a GET confirms `status: EXITED`.
- The user decides the next step (section 5). Both options need the user's OK. Nothing is running or billing GPU time.

## 1. Scorecard: every audition judged this round

Two judges were used, and their scores do not compare directly:
- **Accent-only judge:** a blind prompt that is told the exact text. It scores "native rural Texan" from 1 to 10. It does not score personality and gives no total. Its "age" is an estimate in years.
- **judge3 stage B:** the full rubric, 1 to 10 for each measure. Its "age" is the age-fit score.

No judge named a famous person anywhere (judge3 does not ask about famous people).

| # | Audition | Step | Model and recipe | Judge | Accent | Personality | Age | Total | Flags | Licence |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **rwA** | E2a | Kokoro-82M ONNX (`model_quantized.onnx`), CPU, stock voice af_heart, speed 1.0. Phonemes come from the phone's own path (`normText`, then kokoro-js `phonemize` with espeak-ng en-us, then `dropG`). The rewrite then sets /aɪ/ to [aː] at word end and before voiced sounds, and /ɛ/ to [ɪ] before n or m. Text: L0 + SHORTLIST L1 + L2, joined with 0.45 s gaps. | accent-only, 3 judges, REPS 1 | **5.00** (8, 3, 4) | not asked | est. 30, 30, 35 yrs | n/a | cartoon 1 of 3 | Kokoro-82M and kokoro-js: Apache-2.0. espeak-ng: GPL-3.0-or-later (phoneme strings only) |
| 2 | rwB | E2a | rwA plus /æ/ breaking (stressed closed-syllable /æ/ becomes [æɪə]) | the same | 4.33 (3, 2, 8) | not asked | est. 30, 30, 28 yrs | n/a | **cartoon 2 of 3** (fails), breathy 1 | the same |
| 3 | std | E2a | The same Kokoro render with no rewrite (the control) | the same | 1.33 (2, 1, 1) | not asked | est. 28, 30, 30 yrs | n/a | none | the same |
| 4 | **H_l1** | E2b | Qwen3-TTS-12Hz-1.7B-Base hybrid prompt. `ref_code` and `ref_text` come from rwA_l1 (5.97 s). `ref_spk_embedding` comes from b22's L0. `icl_mode=True`. It speaks the 7 standard lines with seeds 8100-8103, and per line the take is picked by the WER, F0 and WavLM-SV gates. | judge3 stage B, 3 judges, REPS 2 | **2.00** | **2.50** | 5.00 | **0.80** | bland-flat 6/6, general-american 6/6, narrator 6/6 | Qwen3-TTS: Apache-2.0, and its outputs are ours. Kokoro reference codes: Apache-2.0 |
| 5-33 | 29 E1 draws | E1 | Higgs Audio v2 3B base and Dia2-2B, generated speakers with no reference audio (table below) | accent-only, gemini-4-neon, REPS 1 | 1 to 2 | not asked | est. 16-35 yrs | n/a | girlish 2 | Higgs: Boson Higgs Audio 2 Community License. Dia2: Apache-2.0 (Mimi codec CC-BY-4.0) |

E2b's per-judge accent was flash 2 and 2, neon 3 and 3, pro 1 and 1. It also scored overall 2.17, expressiveness 2.17, naturalness 3.67 and consistency 7.17. All 6 answers heard "General American".

E2b made three more prompts, but they were not judged:
- **H_full** (the whole 22 s rwA clip) came out as Kokoro's voice. Its similarity was 0.979 to Kokoro and 0.913 to b22.
- **H_l0** came out mixed.
- **C_b22** was the control.

**The E1 draws** (text: L0 + L1 in standard spelling; seeds 1001-1016; the Higgs draws used the same settings, with only the condition changing)

| Draw | Model, condition | Texan 1-10 | Accent heard | Heard as | Pitch heard | Flags | F0 Hz | Licence |
|---|---|---|---|---|---|---|---|---|
| higgs_prof07_s1006 | Higgs v2, profile text, temp 0.7 | **2** | General American | female, 32 | mid | - | 195.1 | Boson Higgs 2 Community |
| dia2_ctx_s1003 | Dia2-2B, [S2] question + [S1] | 1 | General American | male, 35 | low-mid | - | 190.4 | Apache-2.0 |
| dia2_ctx_s1006 | Dia2-2B, [S2] question + [S1] | 1 | General American | male, 32 | mid | - | 168.4 | Apache-2.0 |
| dia2_plain_s1002 | Dia2-2B, [S1] plain | 1 | General American | female, 30 | mid | - | 203.1 | Apache-2.0 |
| dia2_plain_s1012 | Dia2-2B, [S1] plain | 1 | Southern British English | female, 28 | mid | - | 200.8 | Apache-2.0 |
| dia2_plain_s1015 | Dia2-2B, [S1] plain | 1 | General American | female, 24 | mid | - | 172.4 | Apache-2.0 |
| higgs_porch_s1006 | Higgs v2, porch scene, temp 0.8 | 1 | General American | male, 35 | mid | - | 176.1 | Boson Higgs 2 Community |
| higgs_prof07_s1002 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 30 | mid | - | 189.3 | Boson Higgs 2 Community |
| higgs_prof07_s1003 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 35 | low-mid | - | 174.8 | Boson Higgs 2 Community |
| higgs_prof07_s1004 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 32 | mid | - | 189.5 | Boson Higgs 2 Community |
| higgs_prof07_s1005 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 30 | mid | - | 207.7 | Boson Higgs 2 Community |
| higgs_prof07_s1007 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 28 | low-mid | - | 215.0 | Boson Higgs 2 Community |
| higgs_prof07_s1008 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 16 | mid-high | girlish | 208.4 | Boson Higgs 2 Community |
| higgs_prof07_s1011 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 30 | mid | - | 175.2 | Boson Higgs 2 Community |
| higgs_prof07_s1013 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 30 | mid | - | 181.0 | Boson Higgs 2 Community |
| higgs_prof07_s1015 | Higgs v2, profile text, temp 0.7 | 1 | General American | male, 25 | low-mid | - | 166.0 | Boson Higgs 2 Community |
| higgs_prof07_s1016 | Higgs v2, profile text, temp 0.7 | 1 | General American | female, 25 | mid-high | - | 218.6 | Boson Higgs 2 Community |
| higgs_prof10_s1001 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 30 | mid | - | 222.0 | Boson Higgs 2 Community |
| higgs_prof10_s1002 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 19 | mid-high | - | 186.5 | Boson Higgs 2 Community |
| higgs_prof10_s1003 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 28 | mid-high | - | 206.9 | Boson Higgs 2 Community |
| higgs_prof10_s1004 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 22 | mid-high | - | 216.1 | Boson Higgs 2 Community |
| higgs_prof10_s1006 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 28 | mid | - | 187.4 | Boson Higgs 2 Community |
| higgs_prof10_s1008 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 26 | mid-high | - | 197.1 | Boson Higgs 2 Community |
| higgs_prof10_s1009 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 18 | mid-high | girlish | 220.9 | Boson Higgs 2 Community |
| higgs_prof10_s1010 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 22 | mid-high | - | 215.6 | Boson Higgs 2 Community |
| higgs_prof10_s1011 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 28 | mid | - | 198.4 | Boson Higgs 2 Community |
| higgs_prof10_s1013 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 32 | mid | - | 182.0 | Boson Higgs 2 Community |
| higgs_prof10_s1015 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 24 | mid | - | 177.8 | Boson Higgs 2 Community |
| higgs_prof10_s1016 | Higgs v2, profile text, temp 1.0 | 1 | General American | female, 27 | mid | - | 210.9 | Boson Higgs 2 Community |

The other 67 E1 draws failed the screen on pitch, not on WER. The "smart voice" and "porch" conditions mostly drew men, at 113-120 Hz median.

## 2. What came closest (ranked)

1. **rwA (E2a)**, accent 5.00.
   - This is the only time any judge heard Texas features: all three heard "Ah for I" and the pin/pen merger.
   - But it is Kokoro's stock voice, not hers.
   - The judges split 8, 3 and 4, at REPS 1. Neon heard "General American with put-on Southern features", and pro heard a "caricature" and tagged it cartoon.
   - What still sounds wrong is the General American base vowels and Kokoro's flat cadence.
2. **rwB (E2a)**, accent 4.33.
   - The /æ/ breaking reads as cartoon to 2 of 3 judges ("nayapkins", "flay-at"), so it fails.
3. **H_l1 (E2b)**, her b22 timbre: accent 2.00, personality 2.50, age 5.00, total 0.80.
   - It is still b22's voice: WavLM-SV 0.971, and all 7 lines are closer to b22 than to Kokoro.
   - But the vowels went back to General American.
   - It is no better than b22's own bake-off audition (accent 2.67).
4. **higgs_prof07_s1006 (E1)**, 2 of 10 from one judge. It is General American.

The rest of E1 scored 1.

## 3. What this round shows

- **The vowels can be written in.** Phoneme control moved the accent score from 1.33 to 5.00 on the same voice. It is the only lever that has moved the judges so far.
- **Qwen's ICL prompt does not carry an accent.**
  - With a short reference, Qwen keeps the speaker but says new words with its own General American pronunciation.
  - With a long reference, Qwen copies the reference's voice instead.
  - No length in between gave her voice with those vowels.
  - So the accent has to live in the model's weights, not in the prompt. That is what E3 changes.
- **Large in-the-wild models did not sample a Southern speaker.** Higgs and Dia2 were tried with a description, a scene and text context, 96 draws in all. That makes six open models with no Southern voice.
- **The judges are noisy at REPS 1.** On near-identical clips, flash gave 8 and then 3, and pro gave 4 and then 8. A single 5.00 means "at the bar", not "above it".
- **Judge price is about $0.025 per call:** 44 calls cost $1.120. The $0.03 planning figure is a safe upper bound.

## 4. Spend this round

| Item | Cost |
|---|---|
| Venice judges, 44 calls: 41.5457 down to 40.4255 (at most; see the notes) | **$1.120** |
| of which E2a (9 calls) | $0.206 |
| of which E2b (6 calls) | $0.151 |
| of which E1 (29 calls, by difference) | about $0.763 |
| Pod, 23:57 to 00:32 UTC, about 35 min at $2.69/h | about **$1.58** |
| **Total this round** | **about $2.70** |

Notes on the spend:
- **The workers' own figures add up to $3.32.** That double counts, for two reasons:
  - E1's balance window (41.55 to 40.43) also covers the E2a and E2b calls.
  - E2b's 8 pod minutes fall inside E1's pod window.
- **So E1 did not overspend its judge cap.** Its own 29 calls cost about $0.76, against a cap of $0.90.
- **Not counted above:** the pod idled from 23:42 to 23:57, before E1 started, which cost about $0.67.
- **This decide step** made no judge calls. It made 5 read-only pod calls, stopped the pod and read its status twice.
- **The judge figure is an upper bound.** Other jobs in this session (live-app tests and art work) also use the same Venice balance, and they ran at the same time.
  - The balance was 40.4255 at 00:31:49 UTC. The last voice judge call had finished at 00:28:54.
  - It was **40.3641** at 00:35:57, with no voice judging in between, so that drop came from the other jobs.
  - So the voice judges cost at most $1.120, about $0.025 per call or less.
- **Venice balance now:** 40.3641 USD (00:35:57 UTC).

## 5. Next step: the user decides (both options need the user's OK)

### Option 1, first: calibrate the judges (about $0.15-0.38, no pod, about 10 min)

- **What:**
  - Send one CC0 clip of a native rural East Texas woman to the accent-only judge: 3 judges × REPS 2, 6 calls, about $0.15.
  - The clip is a test item for the judges only. It is never input to any generator.
  - Optionally add a CC0 General American woman as a negative control: 6 more calls, about $0.15.
  - Optionally add a REPS 2 repeat of rwA under the same judges: 3 calls, about $0.08.
- **Why first:** we have never shown that these judges give a 6 to anyone, and every bar in this plan assumes they can.
- **What it would show:**
  - If the native speaker scores 7-9, the bar of 6 stands. Everything we made is truly short, and E3 is the remaining route.
  - If she scores about 5, the bar sits above what these judges give anyone, so it should be reset just below her score. rwA's 5.00 would then be at native level on accent. That still would not make rwA her voice, because E2b showed that the vowels do not move onto b22 through a prompt.
  - Either way, the result sets E3's pass bar.
- **Why it needs the user's OK:** it uses a real person's recording, even though only as a test item.

### Option 2: E3, an accent adapter (about $11-14 and a day of work, needs the user's explicit OK)

- **What:**
  - Fine-tune Qwen3-TTS-12Hz-1.7B-Base on CC0 Common Voice English clips whose free-text accent names the US South or Texas: at least 10 h from at least 50 speakers.
  - Then speak her lines by ICL from b22's designed L0, with a short reference, as in H_l1.
  - Check that the final voice is below the same-person bar against every training speaker, so it is no one in the data.
- **Why it might work:** E2b showed that with a short reference, Qwen keeps b22's timbre and uses the model's own pronunciation. E3 changes exactly that pronunciation. This is the usual way a TTS model learns an accent.
- **Cost:**
  - Restarting the pod and reinstalling: about 15-20 min, $0.70-0.90. Expect `/root/tl` (the envs and the HF cache) to be gone after the stop. `/workspace` keeps everything.
  - Data preparation: about 1 h, $2.69.
  - Training: 2-3 h, $5.40-8.10.
  - Judges: about $1.0-1.5.
  - Note: a stopped pod is not guaranteed to get its GPU back on restart.
- **Stop rules:**
  - Count the matching clips first, from metadata only, before any pod time. Stop if there are fewer than 10 h or fewer than 50 speakers.
  - Pass: judge3 stage B accent at least 6 (or the calibrated bar), with personality and age at least 5.
- **Risks:**
  - Qwen's official fine-tune recipe is single-speaker, so this needs a custom script.
  - Common Voice accent tags are self-reported.
  - Access now goes through Mozilla Data Collective; check its terms.
  - It learns from real people's recordings, which is why the user must decide.
- **Licences:** Qwen3-TTS is Apache-2.0. Common Voice is CC0.

### A free stopgap, separate from both options (the user's call; it would change the app)

- The live app falls back to Kokoro with her blended voice file `af_taylor` (`live/js/speech-worker.js`).
- E2a's two rules (/aɪ/ to [aː] and /ɛ/ to [ɪ] before nasals) worked on that same phonemizer path. They lifted Kokoro from 1.33 to 5.00.
- They could be tried on `af_taylor` locally first. That costs no pod time, and 3 judge calls, about $0.08, would check it.
- Caveats:
  - 2 of 3 judges heard rwA as put-on.
  - Whisper heard "My eyes" as "My ass", so check that word.
  - This does not give her a trained voice.
- I changed nothing in the app.

### Not worth more money

- More Higgs or Dia2 draws.
- More hybrid ICL prompt variants.
- More respelling or /æ/ breaking.
- More seeds for the four models of the earlier round.

## 6. Files

Listening copies (16 kHz mono), in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice4/listen/`:
- `1_E2a_kokoro_vowel_rewrite_rwA_accent5.0.wav`: the closest on accent, in Kokoro's stock voice.
- `2_E2a_kokoro_vowel_rewrite_plus_breaking_rwB_accent4.3_cartoon.wav`: the same, plus breaking. Hear why it reads as cartoon.
- `3_E2b_her_b22_timbre_hybrid_H_l1_7lines_accent2.0.wav`: her timbre, where the vowels are lost.
- `4_E1_best_draw_higgs_prof07_s1006_accent2_HIGGS_LICENSE.wav`: E1's best draw. It is under the Higgs licence, for testing only.
- For an A/B with clip 1, the unrewritten control is `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice4/e2a/aud_diag/std.wav`.

Full reports:
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice4/e2a/RESULT.md`
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice4/e2b/RESULT.md`
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice4/e1/RESULT.md`

On the pod's volume (kept while the pod is stopped):
- `/workspace/taylor/accent/e1/`: all 96 draws and their recipes.
- `/workspace/taylor/accent/e2b/`: 112 takes, refs and picks.
- `/workspace/taylor/accent/logs/`.

No real person's voice was used as a reference or input anywhere this round. Nothing was committed or written to tracked files.
