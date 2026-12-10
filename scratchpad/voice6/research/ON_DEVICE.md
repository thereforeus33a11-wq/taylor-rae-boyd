# Taylor's voice on the phone: which engine can stay real-time and still sound alive (5 Dec 2026)

Scope: the phone side only. Which engine can run on a mid-range Android phone fast enough for her phrase-by-phrase
speech, keep the emotion the teacher data has, and plug into the app as it is today. No audio was generated or judged
for this note. No pod was started and no judge was called. Venice balance: 33.91.

Estimates are marked **(est.)**. Everything else is from a cited source or from reading the app's code.

---

## 0. The answer in brief

**Recommended engine: Piper/VITS "medium", multi-speaker, one speaker id per mood.** This is the engine the pipeline
already targets. Four cheap additions are what turn it from "a voice that changes speed" into "a voice that changes
mood":

1. Pick a mood speaker for every phrase from her `<feel>`, the wall and the snap. The `runtime_mood_patch.md`
   from voice2 already spells this out.
2. Blend mood embeddings, so a mood can be stronger or weaker (an export change plus about 20 lines of JS).
3. Play laughs, breath-laughs, sighs and her signature "Welp" from a bank of clips in her own voice, made by the
   teacher.
4. Let the brain supply the prosody hints a small engine can't work out on its own: mood, beats and nonverbals.

Why Piper:
- **It is the only expressive-capable engine with real-time headroom on a mid-range phone in Chrome.**
  - Raspberry Pi 4, 4 threads: a Piper medium voice runs at RTF about 0.36. Matcha runs at 0.41. Kokoro runs at
    2.8–3.2, and MeloTTS at 2.5.
  - Android, through sherpa-onnx: Piper low runs at a median RTF of 0.077, and Kokoro runs slower than real time
    (RTF 1.13–2.4).
  - The browser's WASM build adds further overhead on top of these numbers.
- **Moods as speakers is proven in Piper itself.** The official `de_DE-thorsten_emotional-medium` voice has 8 speakers,
  one per emotion (amused, angry, disgusted, drunk, neutral, sleepy, surprised, whisper). It was trained from 175
  minutes in total, about 22 minutes per emotion. I checked its `.onnx.json` for this note.
- **It already plugs in.** `live/js/piper.js` runs Piper in the existing speech worker. It reuses the vendored espeak-ng
  phonemizer and ONNX Runtime Web, so the only extra download is her voice file. The training scripts (`train.sh`,
  `export.sh`) are written and set up for 7 mood speakers.
- **The accent can be written in phonemes on the phone.** Piper reads phoneme ids. The E2a vowel rules
  (`voice5/e2c/texas_rules.mjs`) can run between the phonemizer and the ids, as long as training used the same rules.
  Engines that read plain text, such as Pocket TTS, can't do this.

**Expected ceiling (est.):**
- One recognisable woman in clearly different moods, at near-teacher fidelity. Fine-tuned Piper scored UTMOS 4.08
  against 4.12 for the original recordings on Expresso read speech (x-vits model card).
- Her liveliness will be **at most the teacher's, a bit evened out**: about 10–25 % less pitch range and timing
  contrast than the teacher clips of each mood **(est.)**.
- It will not decide on its own which word to stress (the brain can mark it; see §4), laugh inside a word, or whisper
  unless that is trained.
- **The phone can't add life the teacher data doesn't have.** If the teacher clips are judged flat, the phone voice
  will be flat. The go/no-go gate stays at the teacher.

**Upgrade path, not now:**
- **x-vits** (MIT) adds a style-strength dial, word emphasis and pitch/energy exaggeration on top of the same VITS core,
  and trains on the same dataset.
  - It is young (one author, 7 stars, Python-only runtime).
  - It needs a JS port of its roughly 200-line numpy runtime.
  - Its RTF is 0.24–0.6 on 4 desktop threads, so it may not hold real time on a mid-range phone **(est.)**.
  - Try it after Piper ships.
- **Kokoro fine-tuned with mood voicepacks** would sound richer and needs almost no engine change. It is too slow on
  mid-range phones. It is only worth a test as a "flagship quality mode" if her phone measures fast enough (§7).

**Not recommended for her phone now:** small LLM-style TTS (Pocket TTS, NeuTTS Nano/2E, Soprano, Chatterbox Turbo,
Kani-TTS-2). None is shown to run comfortably in real time on a mid-range phone CPU. Most read plain text, so the
accent can't be written in phonemes. Some come only with stock voices.

---

## 1. What the phone runs today (read-only)

Files read: `live/js/voice.js`, `live/js/speech-worker.js`, `live/js/piper.js`, the `<feel>` handling in
`live/js/mind.js`, and `live/serve.py`.

**The runtime is Chrome on Android, not a native app.**
- `serve.py` runs in Termux and serves the page.
- It sends COOP/COEP headers, so the page is cross-origin isolated and the worker gets WASM threads:
  `min(4, cores-1)`.
- The engines run in ONNX Runtime Web: `ort-wasm-simd-threaded.jsep.wasm` (21.6 MB). That build also has a WebGPU
  execution provider, which is not used today.
- NNAPI, QNN (Hexagon NPU) and LiteRT GPU can't be reached from Chrome. Every vendor NPU number below applies only if
  the voice moves out of the browser.

**speech-worker.js**
- It loads `vendor/voice/taylor.onnx` (Piper, via `piper.js`) if it exists. Otherwise it loads Kokoro-82M q8
  (`model_quantized.onnx`, 92 MB) with the blended voicepack `af_taylor.bin`.
- Messages are `{type:'synth', id, text, voice, speed}`. There is **no mood field**.
- Phrases are made one at a time, in order. `cancel` empties the queue.

**voice.js**
- Phrases are synthesized as soon as the mind produces them and played back to back.
- `stop()` estimates how much of the phrase you heard.
- The mouth reads loudness and spectrum from the played audio, so any audio, clips included, gets lip-sync for free.
- `LocalSpeech.rtf` keeps a running real-time factor. Settings shows it through `describe()` ("x× faster/slower than she
  talks"). **Her phone's real Kokoro RTF is already visible in Settings: a free measurement (§7).**
- The fallback is `/api/speech`, which `serve.py` forwards to the cloud. This route is also the natural place to plug in
  a *native* on-phone engine running in Termux (§4.6).

**piper.js**
- It phonemizes per clause the way Piper does and sends ids plus `scales [noise_scale, length_scale/speed, noise_w]`.
- If the model has a `sid` input, it always sends sid 0.

**How feelings reach the voice today**
- Only speed changes. In `mind.js` `_act('feel')`, angry and annoyed give 1.06× speed, sad and worried give 0.94×.
- The wall gives 0.9×, and the snap gives 1.15× for one word.
- There is nothing else: no pitch, no timbre, no mood.

**Stage directions are thrown away.** `cleanForSpeech()` strips `*laughs*` and `(…)`. A laugh the brain writes is
never heard.

**Faces the brain can name:** neutral, smile, grin, laugh, angry, annoyed, sad, shy, smug, surprised, think, worried,
pout.

**What the speed bar means for her**
- Each phrase is synthesized before it plays, so the gap before the first phrase is RTF × the phrase's length.
- At RTF 0.3, a 2.5 s phrase starts after about 0.75 s.
- At RTF 1.0 or above, she stalls between phrases.
- **The target is RTF ≤ 0.5 in the browser on her phone** **(est.)**. That leaves headroom for the face tracker, the
  mic/ASR and thermal throttling, which all share the CPU.

---

## 2. Speed evidence

| Engine | Size | Measured speed | Where measured | Source |
|---|---|---|---|---|
| Piper (VITS) low | smaller than medium | median RTF **0.077** (ryan-low), 0.076 (amy-low) | Android, sherpa-onnx, 8 GB phone | VoicePing offline TTS eval |
| Piper (VITS) medium | ~16M (x-vits README: "Piper medium's 16M"); 63-75 MB fp32 | RTF 0.79 (1 thread), **0.357 (4 threads)** (libritts_r-medium) | Raspberry Pi 4, sherpa-onnx | sherpa-onnx RTF table (via DeepWiki) |
| Piper (VITS), NPU | 37M incl. its T5 g2p | encoder 7.4 ms, flow 3.7 ms, decoder 4.4 ms, sdp 3.0 ms per chunk | Snapdragon 8 Elite Gen 5, QNN (not reachable from Chrome) | qualcomm/PiperTTS-EN |
| Matcha-TTS (+ vocoder) | ~18M + vocoder, 71 MB | RTF 0.94 / 0.56 / 0.45 / **0.41** (1-4 threads) | Raspberry Pi 4 | sherpa-onnx (via search) |
| Matcha on Android | – | 16 tok/s (Piper low 39, system TTS 42) | Android, sherpa-onnx | VoicePing |
| Kokoro-82M | 82M; 92 MB q8 | RTF 6.63 / 3.87 / 3.00 / **2.77** (en v0.19); multi-lang v1.0 7.64 → **3.19** | Raspberry Pi 4 | sherpa-onnx Kokoro docs |
| Kokoro-82M on Android | – | median RTF **1.13** (en v0.19), **2.42** (int8 multi-lang v1.1), 1.40 (int8 v1.0) | Android, sherpa-onnx, 8 GB phone | VoicePing |
| MeloTTS (VITS2 + BERT) | ~43M + 94.5M BERT | RTF 6.73 → **2.52** (4 threads, zh_en) | Raspberry Pi 4 | sherpa-onnx (via search) |
| x-vits (Piper + prosody models) | ~25M, 5 graphs ~100 MB fp32 | RTF **0.60** (16 steps), 0.42 (8), **0.24** (4 steps) | 4 CPU threads, desktop, onnxruntime | femelo/x-vits README |
| Pocket TTS | 100M | ~6× real time (2 cores, MacBook Air M4); **~1× real time on a Pixel 8a** (LiteRT GPU) | as stated | kyutai-labs/pocket-tts README |
| NeuTTS Nano | 117M active / 229M total | **45 tok/s** at Q4_0 (codec needs **50 tok/s** for real time, so about 0.9× before decoding) | Galaxy A25 5G CPU, llama.cpp, 6 threads | NeuTTS GitHub README (via search) |
| NeuTTS-2E | 125M active / 236M total | decode 17.3-21.4 ms/token on 8 Elite-class NPUs (~47-58 tok/s), 36.8 ms on 8 Gen 1 (~27 tok/s) | QNN NPU | qualcomm/NeuTTS-2E |
| Soprano 1.1 | 80M | "20× real time on CPU" (vendor claim, desktop) | – | ekwek/Soprano-1.1-80M |
| Chatterbox Turbo | 350M | "up to 6× faster than real time on a GPU"; no CPU or phone figures | – | Resemble AI |
| Kani-TTS-2 | ~400M | RTF ~0.2 on an RTX 5080 (GPU) | – | nineninesix/kani-tts-2 |

**Turning this into her phone in Chrome (est.):**
- A mid-range phone's big cores are roughly 2-3× a Pi 4 core.
- ONNX Runtime Web (SIMD, 4 threads) is usually 1.5-2.5× slower than native ONNX Runtime on the same cores.
- Piper medium in her browser: **RTF ≈ 0.2-0.45**. It passes.
- Kokoro q8: **≈ 1.5-3.5**. It fails on a mid-range phone, and only a flagship with WebGPU might pass.
- Matcha: about 0.25-0.5. It passes, but slower than Piper.
- x-vits at 4 steps: about 0.4-0.9. Borderline.
- **These ranges are estimates. §7 measures them on her phone, cheaply.**

---

## 3. The options, one by one

### 3.1 Piper/VITS multi-speaker, moods as speakers (current plan) — RECOMMENDED

**How emotion is held**
- In VITS each speaker id selects a learned embedding `g`. In inference it conditions the stochastic duration
  predictor (rhythm), the flow (pitch, energy, timbre in the latent) and the HiFi-GAN decoder (voice quality).
- The text encoder is shared, and that is what lets one voice speak in several moods.
- The stochastic duration predictor plus the sampled prior give every phrase a slightly different delivery. That
  variety is something Kokoro lacks (§3.3).

**Runtime controls per phrase (already in `scales`)**
- `noise_scale`: prior variance. Higher means more pitch and timbre movement and more risk of artefacts. Default
  0.667. About 0.75-0.85 suits lively moods **(est.)**.
- `noise_w`: duration variance, which gives livelier rhythm. Default 0.8.
- `length_scale`: tempo.
- `export.sh` + `mood_check.py` already tune these per mood.

**What it can't do by itself**
- No explicit pitch input, so no "say this one word higher".
- No contextual understanding: prosody comes from phonemes and punctuation only.
- Laughs inside speech only if they are in the data.

**Evidence that it holds emotion**
- `thorsten_emotional` (8 emotions as speakers, ~22 min each, the same 300 sentences in every emotion) ships in the
  official Piper voice set.
- x-vits fine-tuned a plain Piper on Expresso ex02 (2.2 h, 6 styles). That plain Piper scored UTMOS 4.08, against 4.12
  for the recordings, with a pitch correlation of 0.37 against the real takes. x-vits' prosody models raised the pitch
  correlation only to 0.38-0.40. **So a plain Piper trained on styled data already carries most of the style. The
  extra modules mainly add control.**

**Training:**
- The pipeline is ready: piper1-gpl 46c3c71, warm start from hifi_tts_92 (CC BY 4.0), GIN 256, 7 speakers, about
  2.5-3.5 h on the pod (RUN.md).
- The warm start zeroes the new speaker-conditioning layers, so every mood starts as the base voice and learns to
  diverge from it.

**License:**
- Piper trainer: GPL-3.0. The trained model is ours.
- Base checkpoint: CC BY 4.0.
- ONNX Runtime Web: MIT.
- espeak-ng: GPL-3.0. It is already vendored inside kokoro-js.

### 3.2 x-vits: Piper plus prosody models (MIT code) — the upgrade, later

What it adds to a Piper voice:
- A 7.8M flow-matching predictor of per-phoneme pitch, voicing, energy and vocal effort.
- A style-aware duration model.
- A 1.2M prominence model that picks the stressed word, or obeys `*word*` marks.
- Per-style embeddings.
- Runtime dials:
  - `style_strength` (0 = no style, 1 = default, 2 = double);
  - per-feature `guidance` "timing,pitch,energy,effort" (default 1,2,4,1);
  - `emphasis_scale` (default 1.5);
  - `temperature`;
  - `pitch_ceiling`.

Strengths: these are exactly the anti-flat controls a small engine lacks. The brain could mark the word she leans on.

Data and training: the same LJSpeech-style data with style labels in the ids (`--style-regex`). The examples use 2.2 h
in 6 styles (English) and 2.9 h in 8 emotions (German). The recipe runs in about 3 h of stages.

Risks:
- Young: one author, 7 stars, no releases.
- Single speaker only, so moods become its "styles". That is fine for her, since she is one woman.
- The runtime is about 200 lines of Python and needs porting to JS.
- 5 ONNX graphs at about 100 MB fp32 (memory on a phone that also runs ASR and the face tracker).
- WER went up from 1.7 % (plain Piper) to 3.6-4.5 %.
- The published voice is CC BY-NC because of Expresso. Ours would be trained on our own data, so only the MIT code
  carries over.

Verdict: **plan the data so it can train this too** (style ids = mood speakers, the same phoneme ids). Try it after
Piper ships, if her phone measures RTF ≤ 0.5 at 4 steps.

### 3.3 Kokoro fine-tuning (StyleTTS2-family): can moods be style vectors? Yes, but it is too slow on mid-range phones

**Architecture**
- Kokoro is StyleTTS2 + iSTFTNet, released inference-only: "decoder only: no diffusion, no encoder release".
- A voicepack is `[510, 1, 256]`: one 256-d style vector per input length.
  - Dims 0-127 condition the decoder (timbre).
  - Dims 128-255 condition the prosody predictor (pitch, energy, duration).
- Kokoro dropped StyleTTS2's diffusion style sampler. So within one voice, **the style is fixed per utterance length
  and does not vary with meaning or mood**. That is a structural reason the af_* voices sound like "the same arch
  every sentence".

**Community training code (status, Dec 2026)**
- `hidude562/kokoro-finetune`: rebuilds the training graph around the released weights.
  - It always learns one 256-d vector per speaker, and by default also fine-tunes the prosody predictor and decoder at
    a small learning rate. ALBERT and the text encoder stay frozen.
  - Losses: mel, STFT, durations, F0/N teacher forcing, plus an optional MPD discriminator.
  - Data is untranscribed 24 kHz WAVs (Whisper, then misaki, then the MMS aligner).
  - First run: 83 min of clips, 4,000 steps, 47 min on an 8 GB RTX 5060. Later runs used 236 min and about 12k clips.
  - Starts from a stock voice (`--init-voice`). That is acceptable as a starting point, but the end result must not
    still sound like the stock voice.
  - No ONNX export: a re-export for kokoro-js would be our job.
  - Small and young: 4 stars.
  - Known problems: a learned noise floor (buzz) and Qwen-clone reference leakage at clip starts. Both have fixes.
- `Ming-Kokoro-82M`: a full open recipe on that harness. About 24 h of teacher audio, 6,000 steps on one H200,
  "~$35 of GPU", Apache-2.0.
- `kikiri-tts` (semidark): German and Turkish fine-tunes. Thorsten-Voice had 12,283 sentences; Turkish had 53 h.

**So moods can be style vectors.** Train a multi-speaker fine-tune with one "speaker" per mood. The result is one
voicepack per mood, blendable at runtime by plain vector arithmetic.

**Plug-in:** almost free. kokoro-js already loads `voices/<name>.bin`, so voice.js only has to send
`taylor_<mood>` as `deviceVoice` per phrase.

**But speed rules it out as the default.**
- Pi 4: RTF 2.8-3.2.
- Android sherpa-onnx: 1.13-2.42.
- In her browser: about 1.5-3.5 **(est.)**.
- On a mid-range phone she would stall between phrases.

**Ceiling if it were fast enough:** higher fidelity than Piper (24 kHz, cleaner vocoder). Expressiveness is limited to
what the per-mood vector plus the fine-tuned predictor can learn. Within-mood variety is lower than VITS.

**License:** Apache-2.0 (weights and the finetune outputs).

Verdict: **flagship-only "quality mode"**, and only if §7 shows Kokoro at RTF ≤ 0.6 on her phone (for example with
WebGPU). Not the base plan.

### 3.4 Matcha-TTS (OT-CFM) — workable, no advantage over Piper for her

- About 18M parameters plus a HiFi-GAN or Vocos vocoder. MIT. Supported by sherpa-onnx, WASM included.
- Speed: about Piper's on a Pi 4 (0.41 vs 0.36 at 4 threads). On Android it was clearly slower (16 vs 39 tok/s).
- Multi-speaker is supported, so moods can be speakers. The precedent is EmojiVoice, an expressive robot voice on a
  multi-speaker Matcha fine-tuned with style labels.
- Its duration predictor is **deterministic**. Rhythm comes out more even than VITS's stochastic durations, which
  pushes the wrong way for "monotone".
- Plug-in: a new engine in the worker (encoder, ODE loop of 2-10 steps, vocoder), or the sherpa-onnx WASM build
  (an extra ~10-20 MB of wasm).

Verdict: not chosen.

### 3.5 MeloTTS / Bert-VITS2 / Style-Bert-VITS2 — rich prosody, too heavy for her browser

These are VITS2 cores with a BERT text model feeding contextual prosody, so stress and intonation follow meaning.
Style-Bert-VITS2 adds style vectors with a continuous strength.

Why not for her:
- The BERT is 94.5M in MeloTTS-EN. In Style-Bert-VITS2 English, DeBERTa-v3-large is bigger still.
- MeloTTS runs at RTF 2.5 at 4 threads on a Pi 4. That is fine on a Snapdragon NPU through QNN
  (Qualcomm MeloTTS-EN: decoder 30-52 ms, flow 26-51 ms), but QNN is unreachable from Chrome.

Licenses: MeloTTS is MIT. Style-Bert-VITS2 code is AGPL-3.0/LGPL-3.0, and its English path is less mature than its
Japanese one.

Verdict: not for her phone in Chrome. If the app ever goes native with the NPU, MeloTTS (MIT) is the one to revisit.

### 3.6 Kitten TTS v0.8 (14M / 40M / 80M) and Supertonic 3 (~99M) — fast, but no way to make HER voice

- **Kitten:** Apache-2.0, tiny and fast, StyleTTS2-lite. It has 8 stock voices and **no official training code**
  (fine-tuning is unofficial). Kitten 2 is a 1.7B cloning model under its own license, which is not a phone model.
- **Supertonic 3:** ONNX, CPU, expression tags (laugh, breath, sigh). Weights are OpenRAIL-M. It has fixed stock
  voices and no voice creation in the open release. Mirror pages report the company dissolving and its hosted services
  ending on 2026-08-31.
- Stock voices are presumably real voice talent, which our rules don't allow as her voice.

Verdict: both out as her voice. A trainable successor would be worth another look.

### 3.7 Small LLM-style TTS on phones — not real-time on a mid-range phone yet

**The rule to check:** an autoregressive codec TTS must produce codec frames faster than they play.
- NeuCodec runs at 50 frames/s. Mimi (Pocket TTS) runs at 12.5 frames/s with a heavier per-frame head.
- Neither family has a published mid-range phone result with headroom.

| Model | Params | Phone evidence | Voice / emotion | License | Fit |
|---|---|---|---|---|---|
| **Pocket TTS** (Kyutai) | 100M (English: 6 layers); new 18.2M / 6.9M / 1.9M English variants (Oct 2026, no quality or speed published) | ~1× real time on Pixel 8a (LiteRT GPU); a Rust Android app on CPU (no figure) | Voice and style come from a **prompt clip**, which could be our own generated audio; no tags | weights CC BY 4.0, gated; prohibited-use list (no cloning without consent: ours is a synthetic voice, so it is fine) | Too slow on mid-range at 100M; reads plain text, so the phoneme accent can't be applied; fine-tuning needs 100-1000+ h. **Worth one speed and quality check of the 18M variant later** |
| **NeuTTS Nano** | 117M / 229M | 45 tok/s vs 50 needed on a Galaxy A25 CPU (Q4) | Clones from 3-15 s of reference; input is espeak phonemes, so accent rules could apply | "NeuTTS Open License" (card says "other": read it first); watermarked output | Just under real time on mid-range CPU; runs in llama.cpp, not the browser |
| **NeuTTS-2E** | 125M / 236M | NPU decode ~47-58 tok/s on 8 Elite-class, ~27 on 8 Gen 1 | **7 emotions** (angry, disgusted, fearful, happy, sad, surprised, neutral), but **only 4 fixed stock speakers, no cloning**; no intensity control | apache-2.0 on the card | Stock speakers can't be her; NPU-only speed |
| Soprano 1.1 | 80M | "20× real time on CPU" (vendor, desktop); no phone or ONNX path published | One voice, no cloning; Soprano-Factory fine-tuning | Apache-2.0 | Promising size; unproven on phones; trained on only 1,000 h |
| Chatterbox Turbo | 350M | GPU figures only; official ONNX q4/q8 | Tags [laugh] [sigh] [chuckle] [gasp]…; clones from reference | MIT; PerTh watermark | Too big for real time on a mid-range phone **(est.)**. **Useful as a teacher for nonverbal clips** (§4.3) |
| Kani-TTS-2 | ~400M | GPU only | Cloning by speaker embedding; basic emotion | Apache-2.0 per press, plus a responsible-use clause on the card | Too big |

Verdict: none of these is her phone engine in 2026. They lose on speed on a mid-range CPU, on stock voices, or on
plain-text input (no phoneme accent). Revisit Pocket TTS 18M and Soprano once someone publishes a phone RTF.

---

## 4. Hybrid ideas: making a small engine sound alive

The brain is a 26B model that already knows what she means. The phone engine doesn't. So the brain supplies the
"performance" and the phone carries it out.

### 4.1 Mood per phrase (needed; the code is already written as a patch)

- Map her `<feel>`, the wall, the snap and the daypart to a mood speaker. Send its `sid` plus the per-mood
  `noise_scale`/`noise_w`/`length_scale` with every phrase. `voice2/runtime_mood_patch.md` has the code, including
  `firm` as a one-phrase register.
- Suggested face mapping:
  - neutral, smile, think, shy, sad, worried → sunny. She has no sad or worried register, and the data must not teach
    one (VOICE_PROFILE §4).
  - smug → tease.
  - grin, laugh, surprised → bright.
  - angry, annoyed, pout → flare.
  - Wall trigger line and snap → firm.
  - Asleep, quiet hours or late night → sleepy.
- Feelings stop going only to `speedMul`.

### 4.2 Mood intensity and blends (small export change)

- Export the Piper ONNX with the speaker embedding `g` (size GIN = 256) as an **input** instead of `sid`, and ship the
  7×256 embedding table in `taylor.onnx.json`.
- piper.js computes g = Σ wᵢ·Eᵢ:
  - "tease at 70 % over sunny";
  - "flare at 1.2×" = sunny + 1.2·(flare − sunny);
  - a mood that eases back to sunny over a few phrases, the way `_valence()` already decays.
- The strength the brain writes in `<feel name s>` maps straight onto it.
- Extrapolating past 1.0 can create artefacts, so cap it at about 1.3 and listen **(est.)**.
- This is our own export code; nothing is licensed differently.

### 4.3 Nonverbals and signature words as clips (high value, no model change)

A small TTS laughs badly. VOICE_PROFILE §3 names her real ones:
- the whole-mouth "HA!";
- chest "ha-ha"s;
- the nose breath-laugh "hmh" inside a tease;
- "Welp" in three versions (settle, idle, launch);
- the content porch sigh;
- the groggy "ugh";
- "Oh come onnnn!".

How:
- **Clip bank:** generate these with the teacher in her designed voice, 8-15 takes per type, tagged by mood. Judge and
  keep the best, then ship them as short compressed .ogg files, about 150-250 clips in all (a few MB **(est.)**).
- **Routing:**
  - The brain's `*laughs*`, `*snorts*`, `*sighs*` (today stripped by `cleanForSpeech`) map to a clip.
  - A phrase that is only "Welp." or "Ha!" plays a clip, not TTS.
- **Variety:** pick takes at random without repeats.
- Lip-sync works because the mouth reads the played audio.
- `stop()` treats a clip as no words heard.
- Teacher candidates for laughs: Chatterbox Turbo's [laugh]/[chuckle] tags (MIT). Speaker reference must be our own
  generated voice, never a real person.

### 4.4 Pitch lift per phrase without a pitch input (cheap DSP trick)

- Synthesize with `length_scale × 2^(c/1200)`, then play with `AudioBufferSourceNode.detune = c` cents.
- Tempo comes out unchanged and pitch moves by c cents. Formants move slightly too, so keep |c| ≤ about 150 cents
  **(est.)**.
- Use it for "bright" lifts and tease drops on top of the mood speaker.
- It is a one-line change in `voice._play()` and one in `_synth()`.

### 4.5 Beats, emphasis and phrasing from the brain

- Her timing ("Third time. Just sayin'...") is carried by phrase boundaries. Each `<say>` phrase is already synthesized
  separately, and piper.js adds 0.12 s between sentences.
- Let the voice honour "…" and line breaks as a 0.3-0.7 s beat (VOICE_PROFILE §3), as silence between queue items.
- Word emphasis needs x-vits (§3.2), which reads `*word*`. Today `*…*` means a stage direction in `cleanForSpeech`, so
  emphasis would need a different mark, for example `_word_`.

### 4.6 A native engine in Termux (only if the browser is too slow)

- `serve.py` already runs in Termux and already has a `/api/speech` route that voice.js calls as its fallback. A native
  engine behind that route (a sherpa-onnx or ONNX Runtime build for Termux) would run the *same* model at native CPU
  speed, about 1.5-2.5× faster than WASM **(est.)**, with no change to voice.js.
- It is still on the phone and still private.
- Unverified: I found no Termux-specific sherpa-onnx guide. It likely means building from source inside Termux
  (clang + cmake).
- Keep this as the fallback if §7 shows Piper above RTF 0.5 in Chrome.

### 4.7 Accent on the phone

- Piper reads phonemes, so the E2a/E2c vowel rules (`texas_rules.mjs`) can run between `phonemize()` and `ids()`.
- **Train and run on the same rewritten ids**, as `ids_v2.mjs` already does for `normText`/`dropG`.
- Every symbol written must exist in Piper's `phoneme_id_map`. Piper's map is broader than Kokoro's tokenizer, which
  silently drops ʉ, ɵ, ɝ and others, but check it with a `vocab_check`.

---

## 5. How each option plugs into `voice.js` / `speech-worker.js`

| Option | speech-worker.js | voice.js | mind.js | New files on the phone |
|---|---|---|---|---|
| **Piper + moods (recommended)** | Forward `m.mood` (and optional `m.blend`) to `PiperVoice.synth(text, speed, mood)` | `say(text, meta)` passes `meta.mood` into `_synth(clean, gen, mood)` and the worker message | `_speak()` sends `{rec, part, mood: this._voiceMood()}`; `_voiceMood()` = the §4.1 map | `taylor.onnx` (~63 MB fp32, ~20 MB int8 **(est.)**), `taylor.onnx.json` with `moods` + `speaker_id_map`, `phone_norm.js` (+ `texas_rules.js` if the accent is rewritten) |
| + mood blends (§4.2) | – | – | Send feel strength | Export with `g` input; embedding table in json; ~20 lines in piper.js |
| + clips (§4.3) | – | Queue items can carry a decoded clip `AudioBuffer` (preloaded bank) in place of synth | Map stage directions to clip names before `cleanForSpeech` | `vendor/voice/clips/*.ogg` + `clips.json` |
| + pitch lift (§4.4) | – | `_play()`: `src.detune.value = c`; `_synth()`: length × 2^(c/1200) | Optional per mood | – |
| x-vits (later) | New engine: 5 ONNX graphs + JS port of `xvits.runtime` (~200 lines) | Same as Piper; plus `style_strength`, `emphasis` | Emphasis markup | ~100 MB fp32 graphs |
| Kokoro mood packs (flagship only) | None (kokoro-js) | Send `deviceVoice = 'taylor_' + mood` | Same mood map | Re-exported `model_quantized.onnx` + `voices/taylor_<mood>.bin` |
| Matcha | New engine or sherpa-onnx WASM | Same as Piper | Same | encoder/decoder/vocoder ONNX |
| LLM TTS (Pocket, NeuTTS) | Not in the browser | Use the `/api/speech` path | Same | A native runtime in Termux (Rust or llama.cpp) behind `serve.py` |
| Native Termux engine | Unused | None (it is the `/api/speech` path) | – | A `serve.py` route to the local engine instead of the cloud |

---

## 6. Recommendation in full

**Engine:** Piper/VITS medium, 22.05 kHz, 7 speakers (6 runtime moods + plain), GIN 256, warm start from hifi_tts_92.
Run in the existing worker through piper.js, with the four §0 additions. Priority order:
1. §4.1 mood per phrase;
2. §4.3 clips;
3. §4.2 blends;
4. §4.4 pitch lift.

**Why this one, in short**
1. It is the only option that is both clearly real-time on a mid-range phone in Chrome and proven to hold separate
   emotions as speakers.
2. Mood, rhythm variation and voice quality are all learned per mood, and the stochastic durations keep repeated
   phrasing from sounding identical.
3. It reads phonemes, so the believable accent can be written in.
4. It is already integrated and the training scripts exist, so the only open variable is the teacher data.

**Training data it needs**

The current line list (`taylor_lines_v2.tsv`, 3,547 lines, 36,812 words) is about 3.9 h of speech at 2.6 words/s
**(est.)**:

| Mood | Lines | Est. minutes |
|---|---|---|
| sunny | 896 | ~66 |
| tease | 456 | ~31 |
| bright | 450 | ~36 |
| flare | 400 | ~28 |
| firm | 350 | ~20 |
| sleepy | 400 | ~23 |
| plain | 595 | ~32 |

That sits at the proven floor: thorsten_emotional had ~22 min per emotion, and x-vits used 2.2-2.9 h. Recommended,
counting accepted audio after the dataset gates:

| Mood speaker | Floor (works) | Target (robust) | Notes |
|---|---|---|---|
| sunny | 60 min | **2 h** | Her default; most of what she says |
| tease | 30 min | 1 h | Lower, slower, sliding falls, breath-laugh *before* the line (clip) rather than inside it |
| bright (delight + mischief) | 30 min | 1 h | Higher peaks, faster; stretched "good thing" vowels |
| flare (irritated at objects) | 30 min | 1 h | Many short, loud, clipped lines; resets fast |
| firm (bossy, blunt, wall trigger, snap) | 20 min | 45 min | Short imperatives, flat falls |
| sleepy (porch, groggy) | 25 min | 1 h | Lowest, slowest, end creak; content, never sad |
| plain / practical (coverage) | 30 min | 1.5 h | Phoneme coverage. Suggestion: speak it in her calm "practical help" register (VOICE_PROFILE §4) so it can also be selected at runtime for technical help |
| **Total** | **~3.9 h** | **~8 h** (about 7,000 accepted lines) | Piper fine-tune time grows roughly with data; still a few hours on the pod |

Rules for the data, which matter more than the hours:
- **Each mood must be consistently that mood.** A small model averages its data. If half the "tease" takes are flat,
  tease comes out half-flat. Keep the liveliness gate, and pick takes from the lively end of each mood. The student
  evens things out, so the teacher should be a little bigger than the target **(est.)**.
- **Put about 15-20 % of the sentences in every mood (parallel text).** thorsten_emotional and ESD do this: the same
  words in each mood teach the model that the mood, not the text, changes the sound.
- **Unique lines are worth more than second takes.** Keep the second take only when its prosody clearly differs.
- **Lengths should match how she talks on the phone:** one-word phrases ("Welp." "Nope." "Ya, I know."), short
  sentences, and 2-3-sentence turns with beats. The brain emits phrase by phrase.
- **The ids must match runtime exactly:** `normText`, then the phone phonemizer, then `dropG`, then the accent rewrite
  if used. Same symbols, same order. `ids_v2.mjs` already enforces the first three.
- **Nonverbals are not training data.** They go to the clip bank (§4.3). Leave laughs out of the training lines or trim
  them, so the model doesn't learn smeared half-laughs.
- **One timbre across all moods:** the WavLM-SV gate, as `dataset.py` already does.

**Expected quality ceiling (be clear with the user)**
- **Timbre and clarity:** close to the teacher. UTMOS about 3.9-4.1 if the teacher audio is clean **(est., from the
  x-vits table)**. Medium at 22.05 kHz can have a faint vocoder sheen next to the teacher.
- **Mood:** distinct, recognisable moods (the thorsten_emotional precedent). Intensity and blends are adjustable with
  §4.2.
- **Liveliness inside a phrase:** follows mood and punctuation, at most the teacher's, with extremes softened
  **(est. 10-25 % less pitch range)**. `mood_check.py` should report per-mood pitch range (semitones) and tempo
  variation for teacher vs phone, so this is measured, not guessed.
- **Will not do:** pick the meaningful word to stress (needs x-vits plus brain markup), laugh mid-word, whisper,
  sing, or keep a long intonation arc across several phrases.
- **Hard limit:** the phone voice is a copy of the teacher's performance. The user's verdict ("flat, monotone, no
  emotion") must be passed at the teacher stage. The phone can't fix it.

---

## 7. Measure first on her phone (free, no pod)

1. **Today's Kokoro speed:** open Settings on her phone after she has spoken a few phrases and read "Voice on this
   phone: … N× faster/slower than she talks". That is today's Kokoro q8 RTF in her browser. If it already says slower,
   Kokoro is ruled out as her engine.
2. **Piper speed:** put any public Piper `en_US-*-medium` voice (speed test only, never shipped as her voice) at
   `vendor/voice/taylor.onnx` + `.json` on her phone. The worker prefers it automatically. Read the same Settings line
   after a dozen phrases, then remove the files.
   - Pass: RTF ≤ 0.5. Comfortable: ≤ 0.3.
   - If it fails, consider §4.6 (native in Termux) or the int8 export.
3. Optional: the same check with an x-vits voice once a JS runtime exists, and with Kokoro on WebGPU (`device:
   'webgpu'`, fp32) if her phone is flagship-class.

This changes no app code, because it uses the existing fallback order. It does mean putting files on her phone, so it
is the user's call.

---

## 8. Licenses (everything named above)

| Component | License | OK to train her model / use outputs? |
|---|---|---|
| Piper trainer (piper1-gpl) | GPL-3.0 | Yes; the trained voice is ours |
| hifi_tts_92 base checkpoint | CC BY 4.0 | Yes, with attribution |
| ONNX Runtime / ORT Web | MIT | Yes |
| espeak-ng (inside kokoro-js) | GPL-3.0 | Yes (already shipped) |
| x-vits code | MIT | Yes; its demo voice is CC BY-NC (Expresso), so don't use that voice |
| Kokoro-82M weights, Ming-Kokoro | Apache-2.0 | Yes |
| hidude562/kokoro-finetune | No license stated in the README: **ask or check before use** | Unclear |
| Matcha-TTS | MIT | Yes |
| MeloTTS | MIT | Yes |
| Style-Bert-VITS2 | AGPL-3.0 / LGPL-3.0 code | Usable; copyleft on the code |
| Kitten TTS v0.8 | Apache-2.0 (Kitten 2: Stellon Labs Community License) | Stock voices only, so not her voice |
| Supertonic 3 | Code MIT, weights OpenRAIL-M (use restrictions) | Stock voices only, so not her voice |
| Pocket TTS | Weights CC BY 4.0, gated, prohibited-use list; code license not stated on the README | Our own synthetic prompt only |
| NeuTTS Nano | "other" (NeuTTS Open License 1.0): **read before use** | Unclear until read |
| NeuTTS-2E / NeuCodec | apache-2.0 (card) / Apache-2.0 | Stock speakers can't be her |
| Soprano 1.1 | Apache-2.0 | Yes |
| Chatterbox Turbo | MIT (watermarked output) | Yes, as a nonverbal-clip teacher with our own voice reference |
| Kani-TTS-2 | Apache-2.0 per press; responsible-use clause on the card | Check the card |
| Thorsten emotional dataset/voice | not checked (precedent only) | Not used for her |

---

## 9. Addendum to `voice3/SHORTLIST.md` (on-device engines; the teacher survey there still stands)

SHORTLIST.md surveyed teacher models that could make the accent. This adds the phone side:
- **Phone engine:** Piper/VITS medium with moods as speakers (keep). Upgrade candidate: x-vits. Flagship-only
  candidate: Kokoro mood voicepacks (via kokoro-finetune). Rejected for the phone: Matcha (more even rhythm, slower on
  Android), MeloTTS/Style-Bert-VITS2 (BERT too heavy in the browser), Kitten and Supertonic (no way to make her voice),
  LLM-style TTS (not real-time on mid-range, stock voices or plain-text input).
- **New teacher-side lead (for the clip bank only):** Chatterbox Turbo (MIT) has [laugh]/[chuckle]/[sigh] tags. It
  could make her nonverbals from our own generated voice as the reference. Not tested.
- **New since the earlier survey:** Pocket TTS small English variants (18.2M / 6.9M / 1.9M, Oct 2026), NeuTTS-2E (7
  emotions, stock speakers, July 2026), Soprano 1.1 (Jan 2026), Supertonic 3 (status uncertain), Kitten 0.8. None
  changes the phone recommendation today.

---

## Sources

- Piper emotional voice config (8 emotions as speakers): https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0/de/de_DE/thorsten_emotional (config downloaded to `voice6/research/dl/thorsten_emotional.json`)
- Thorsten emotional dataset (300 phrases × 8 emotions, 175 min): https://openslr.org/110/
- VoicePing offline TTS eval, Android/iOS via sherpa-onnx (Piper-low RTF 0.077, Kokoro 1.13-2.42, Matcha 16 tok/s): https://voiceping-landingpage-prod.pages.dev/en/blog/research-offline-tts-eval/ (read through search snippets; the host wasn't reachable from this session)
- sherpa-onnx Kokoro Pi 4 RTF: https://k2-fsa.github.io/sherpa/onnx/tts/pretrained_models/kokoro.html (search snippets) and the RTF summary at https://deepwiki.com/k2-fsa/sherpa/7.3-performance-optimization
- sherpa-onnx model list (VITS, Piper, Matcha, Kokoro, Kitten, ZipVoice, Supertonic, PocketTTS): https://deepwiki.com/k2-fsa/sherpa-onnx
- x-vits: https://huggingface.co/fdemelo/x-vits and https://github.com/femelo/x-vits
- Qualcomm PiperTTS-EN NPU timings: https://huggingface.co/qualcomm/PiperTTS-EN
- Qualcomm MeloTTS-EN NPU timings: https://huggingface.co/qualcomm/MeloTTS-EN
- Qualcomm NeuTTS-2E NPU timings: https://huggingface.co/qualcomm/NeuTTS-2E
- kokoro-finetune harness: https://github.com/hidude562/kokoro-finetune
- Ming-Kokoro-82M recipe: https://huggingface.co/akhaliq/Ming-Kokoro-82M
- Kokoro architecture note (decoder only, no diffusion, no encoder release): https://huggingface.co/LoreBoy/Kokoro-82M and https://huggingface.co/hexgrad/Kokoro-82M
- kikiri-tts fine-tunes: https://huggingface.co/Thorsten-Voice/Kokoro, https://huggingface.co/duxx/kikiri-turkish-base
- KVoiceWalk (voicepack search): https://github.com/RobViren/kvoicewalk
- Pocket TTS: https://github.com/kyutai-labs/pocket-tts, https://huggingface.co/kyutai/pocket-tts, training README in the same repo
- NeuTTS: https://github.com/neuphonic/neuTTS, https://huggingface.co/neuphonic/neutts-nano, https://huggingface.co/neuphonic/neutts-2e, https://huggingface.co/neuphonic/neucodec
- NeuTTS-2E announcement: https://www.voiceaispace.com/articles/v3-neuphonic-launch-neutts-2e-a-controllable-emotional-speech-in-a-125m-paramete
- Soprano 1.1: https://huggingface.co/ekwek/Soprano-1.1-80M
- Chatterbox Turbo: https://huggingface.co/ResembleAI/chatterbox-turbo, https://huggingface.co/ResembleAI/chatterbox-turbo-ONNX, https://www.resemble.ai/learn/models/chatterbox-turbo
- Kani-TTS-2: https://huggingface.co/nineninesix/kani-tts-2-pt, https://www.marktechpost.com/2026/02/15/meet-kani-tts-2-a-400m-param-open-source-text-to-speech-model-that-runs-in-3gb-vram-with-voice-cloning-support/
- Kitten TTS: https://github.com/KittenML/KittenTTS, https://huggingface.co/KittenML/kitten-tts-2, https://www.offlinetts.com/blog/voice-cloning-offline-tts-kokoro-kitten-piper/
- Supertonic 3 (mirror cards): https://huggingface.co/mlx-community/supertonic-3
- Style-Bert-VITS2: https://github.com/litagin02/Style-Bert-VITS2
- Matcha / EmojiVoice: https://arxiv.org/pdf/2506.15085
- WebGPU on Chrome Android (121+) and small-workload guidance: https://developer.chrome.com/blog/io24-webassembly-webgpu-1
- Piper in the browser on Android via sherpa-onnx WASM: https://github.com/rhasspy/piper/issues/352
- Hosts not reachable from this session (allow them in the network settings to read them in full): voiceping-landingpage-prod.pages.dev, soniqo.audio, k2-fsa.github.io.
