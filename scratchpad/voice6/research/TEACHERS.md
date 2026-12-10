# Taylor's voice: open expressive TTS "teachers" (5 Dec 2026)

Goal of this note: pick the open models most likely to give Taylor a **natural, emotional, alive** voice (a 21-year-old
woman, warm but firm, teasing, quick, lively), with a believable rural East Texas accent as the **second** priority. The
chosen model is the "teacher" that speaks her dataset; the phone voice (Piper/VITS via sherpa-onnx, one speaker id per
mood) learns from it.

What this step did:
- Read 65 Hugging Face model cards and API records, 6 licence files, and the GitHub docs of ZONOS3-Mini, ZONOS2,
  Ming-3.0-tts, AuK and VoxCPM. Ran about 25 web searches. The raw files are in `research/raw/` (cards, licences, docs).
- No audio was generated or judged. The pod was not contacted. No judge calls were made.
- **Venice balance: 39.1601** USD (01:07 UTC).
- Hosts blocked from this session (facts from search excerpts only): zyphra.com, artificialanalysis.ai.

Every number below says where it comes from. "Vendor" means the model's makers measured it themselves.

---

## 0. Bottom line

**No open model has published evidence of a Southern US accent.** That is unchanged from SHORTLIST.md. What *has*
changed since then is emotion. Several permissive models now have real, documented emotion controls that keep the
speaker's timbre. Some of them also take phonemes as input, and phonemes are the one accent lever that has ever moved our
judges (E2a).

**Ranked shortlist (top 5)**

| # | Model | Role | Why it is here | Licence (may its audio train her phone voice?) |
|---|---|---|---|---|
| 1 | **Chatterbox** (Resemble AI): English 0.5B, plus **Turbo** 350M | Renderer: speaks every line in one designed voice | The best-proven expressive open cloner with a clean licence. It has an `exaggeration` knob from flat to dramatic, and Turbo adds native `[laugh]`, `[chuckle]` and `[sigh]` tags. When the Artificial Analysis Controlled Voice arena opened (Jul 2026), it was the top open model whose licence allows our use. Small, fast and mature. | **MIT: yes.** Outputs carry an inaudible Perth watermark. |
| 2 | **ZONOS3-Mini** (Zyphra, Nov 2026), with **ZONOS2** (Jun 2026) as its heavier sibling | Designer and renderer in one | The richest emotion controls of any open model, all keeping the timbre: mood axes (valence, arousal, dominance), 22 emotions, liveliness, a "conversational vs read" axis (the direct opposite of the judges' "narrator" verdict), per-word emphasis, hesitation. A voice is built from sliders (gender, age, pitch, texture) with no real person's reference. **It takes IPA phoneme input** (95 % of words said as written), so E2a's drawl vowels can be written into every line. Its runtimes are built for phones. | **Apache-2.0** weights and MIT code: **yes.** ZONOS2 is also Apache-2.0: **yes.** |
| 3 | **Higgs Audio v2**, now called Higgs TTS 2 (Boson AI) | Renderer | The strongest published emotion score of any permissive open model: on EmergentTTS-Eval Emotions it wins 75.7 % against gpt-4o-mini-tts, with a Gemini judge (and our judges are Gemini models). Its weakness is that it has no knobs: mood comes from the prompt, the scene and the reference. | **Boson Higgs Audio 2 Community Licence: yes, with conditions.** Any distributed model trained on its audio must be named "Higgs Audio 2 …". The audio may not improve any other LLM. A free tier runs to 100k annual users. |
| 4 | **VoxCPM2** (OpenBMB) | Designer, plus style-guided cloning | Best open score for following English voice and acting instructions. On InstructTTSEval-EN it scores APS 84.2, DSD 83.2, and **RP (role-play) 71.4**, above Qwen3 VoiceDesign's 68.4 (vendor table). It designs a **new** timbre from text, then re-styles that voice's emotion "while preserving timbre". | **Apache-2.0: yes.** |
| 5 | **Ming-3.0-tts** (Ant Group, Oct 2026): 0.5B dense, and "tiny", a 7.9B MoE with 1.3B active | Renderer (clone with emotion and tags) | **#1 open-weights on the Artificial Analysis Controlled Voice arena (1069 Elo)**, where every model clones the same 8 voices. It is also the top permissively licensed model on the Provider Voice board. It has an EMOTION task that works with a reference clip, 14 inline tags (`[Laughter]`, `[Sigh]`, `[Breathing]`, `[Uhm]` …) and free-text English delivery instructions. | **MIT: yes.** |

**A pipeline helper, not a teacher on its own:** **Step-Audio-EditX** (StepFun, Apache-2.0 code). It edits the emotion,
speaking style and nonverbals (laughs, breaths, sighs) of a clip we already have, keeping the voice. Each pass makes the
change stronger. Use it to lift a flat take into its mood, or to make the six mood reference clips from one neutral
designed clip.

**Worth one listen, but conditional:**
- **Dramabox** (Resemble AI, built on LTX-2.3). This is probably the most "acted" model of all: stage directions, laughs and
  a voice made from a description. Its licence lets the phone voice train on its audio only for non-commercial use, and the
  phone voice would then fall under the LTX-2 licence too. That is the user's call.
- **MOSS-TTS 8B / v1.5** (Apache). It takes inline `/IPA/` input, a second accent lever.

**One change of method matters as much as the model** (section 1). The last voices were flat partly because we asked for
flat:
- the casting descriptions deliberately removed every lively word, to fix the pitch;
- the dataset's Qwen clone has no emotion input at all.

The fix:
- Keep **timbre** (low-mid, warm, pitch-filtered) apart from **performance**.
- Put the life in a renderer's emotion control and in the mood reference clips.

---

## 1. Why the clips the user heard were flat, and what the new teacher must do

What we know from our own runs:
1. **The descriptions asked for calm on purpose.**
   - SHORTLIST §4B says to leave out of the voice description: young, sunny, bright, cheerful, bubbly, lively, energetic,
     laughs easily, grin, giggle. This was a fix for round 5's girlish, shrill pitch.
   - The instructs that replaced them said "relaxed, unhurried, confident, dryly amused".
   - The casting round that followed was judged "bland-flat" on 29 of 30 auditions and "narrator-or-assistant" on 25
     (RUN.md status).
2. **The dataset path has no emotion input.**
   - `dataset.py` speaks every line with Qwen3-TTS Base ICL cloning. That mode takes a reference clip and text, and
     nothing else.
   - It copies the reference's prosody, so each mood is only as alive as its reference clip.
   - E2b showed it does not even carry the reference's vowels.
3. **Kokoro's cadence is flat by design.** It is one style vector per voice. E2a's judges named "flat Kokoro cadence" as
   what still sounded wrong after the vowels were fixed.

So the teacher must:
- **(a)** take an emotion or style input that keeps one speaker's timbre;
- **(b)** sound conversational, not read;
- **(c)** keep the pitch in her band (median F0 about 170–230 Hz). Do that by filtering the *timbre* clip, not by banning
  lively words from the *performance*;
- **(d)** ideally, accept phonemes, so the drawl can be written in.

Section 2 checks each candidate against (a)–(d).

---

## 2. The top five in detail

### 2.1 Chatterbox (English 0.5B) and Chatterbox-Turbo (350M): Resemble AI

- **What it is.**
  - The English model (Apr 2025) has a 0.5B Llama-style backbone trained on 0.5M hours.
  - Turbo (Dec 2025) has 350M parameters and a speech-token-to-mel decoder distilled to one step.
  - The latest family release is Multilingual V3 (card updated Jun 2026).
  - Resemble no longer sells Chatterbox as a paid product (a secondary source dates the retirement to Aug 2026). The
    MIT weights are unchanged.
- **Emotion control.**
  - `exaggeration` (default 0.5) and `cfg_weight` (default 0.5).
  - The card: for expressive speech, use "exaggeration around 0.7 or higher" with cfg_weight about 0.3. Higher
    exaggeration speeds speech up; a lower cfg_weight slows it back down.
  - Turbo: paralinguistic tags are native, e.g. `[cough]`, `[laugh]`, `[chuckle]`; Resemble's page also lists sigh and
    gasp.
  - The emotion *type* comes from the text and the reference clip's delivery. The knob sets intensity.
- **Naturalness evidence.**
  - **Artificial Analysis Controlled Voice arena, July 2026 launch** (every model clones the same 8 voices):
    - Chatterbox scored 930 Elo, third among open weights.
    - The two above it were Fish S2 Pro (1034) and Voxtral (1024). Both have non-commercial licences, so Chatterbox was
      the top open model we may use.
    - Ming-3.0-tts later passed it (1069, Oct 2026).
  - Vendor Podonos tests:
    - 63.75 % of blind listeners preferred it over ElevenLabs.
    - Turbo's "Emotion" comparison: 65.3 % Turbo, 24.5 % ElevenLabs Turbo v2.5, 10.2 % neutral.
- **Her voice without a real person.**
  - Every call clones a reference clip. Turbo's card says it "requires a reference clip".
  - Do **not** use the built-in default voice: it is a recording of someone.
  - The reference should be our own designed clip (VoxCPM2 design, a ZONOS3 persona, or MOSS-VoiceGenerator), never a
    person.
- **Accent.**
  - No Southern evidence.
  - The card warns that in cross-language cloning, outputs "may inherit the accent of the reference clip's language". That
    is indirect evidence that accent rides on the reference.
  - So a reference already carrying the drawl, written in through phonemes by ZONOS3 or MOSS, might carry it over.
    Untested. E2b showed that Qwen's cloning did **not** carry it.
  - No phoneme input.
- **Licence.**
  - MIT, both weights and code. Its audio may train the phone voice.
  - Every output carries the Perth watermark. It is inaudible; leave it in.
- **GPU and speed.** The smallest and fastest of the five. A few GB of VRAM.
- **Install (pod).**
  - `chatterbox-tts` 0.1.7 (PyPI, Mar 2026) pins `torch==2.6.0` on Python below 3.14. Torch 2.6 has no Blackwell
    (sm_120) kernels.
  - So on the RTX PRO 6000, either:
    - install it with `--no-deps` into a torch 2.8 cu128 venv, then add its other pins: librosa 0.11.0, s3tokenizer,
      transformers 5.2.0, diffusers 0.29.0, resemble-perth, conformer 0.3.2, safetensors 0.5.3, pyloudnorm, omegaconf;
    - or use Python 3.14, where its metadata allows torch 2.9 or later.
  - Neither route is tested yet.
  - API: `ChatterboxTTS.from_pretrained(device="cuda").generate(text, audio_prompt_path=ref, exaggeration=…, cfg_weight=…)`.
    Turbo: `ChatterboxTurboTTS`.
- **Her moods (starting points, untested).**

  | Mood | exaggeration | cfg_weight | Turbo tags |
  |---|---|---|---|
  | sunny | 0.6–0.7 | 0.4 | |
  | tease | 0.5 | 0.3 (slower) | `[chuckle]` |
  | bright | 0.9–1.1 | | |
  | flare | 1.2–1.5 | 0.3 | `[laugh]` at the end |
  | firm | 0.35 | 0.5 | |
  | sleepy | 0.25 | 0.3 | `[sigh]`, plus a sleepy reference clip |

  Give each mood its own reference clip, in the same timbre, already performed in that mood.
- **Risks.**
  - Intensity is not emotion type, so the six mood references matter.
  - High exaggeration rushes and can wobble.
  - The English model is from 2025.

### 2.2 ZONOS3-Mini (Nov 2026) and ZONOS2 (Jun 2026): Zyphra

- **What it is.**
  - ZONOS3-Mini: an 886M latent-MoE model with about 100M active parameters per token, 44.1 kHz, 43 languages.
  - Its makers say it runs in real time on phones, laptops and in the browser (WebGPU, ggml, MLX).
  - Its default steering bundle holds 14 sets of directions, served with every request.
- **Emotion control** (all are directions added to the voice, built to keep the speaker):
  - `mood.valence`, `mood.arousal`, `mood.dominance`;
  - 22 EARS emotions; six ship as studio moods: angry, happy, sad, calm, scared, confused. The rest include content,
    ecstatic, interested, proud, relieved and cute;
  - `expressive` (livelier vs flatter readings, doses up to ±16; `pitch_range` is the cleaner control);
  - **`conversational`**: "+4 sounds spontaneous rather than read", with natural pauses, less enunciation and louder speech;
  - disfluency (hesitation without inserted filler words);
  - whisper, loud and tempo;
  - **word emphasis on a single word** (about +6 semitones, +65 ms, +1.6 dB on that word);
  - `control_spans`, which paint any of these on a character range of the line.
  - "Steer then hold" stops stacked liveliness from climbing into shouting.
  - Doses Zyphra gives for the release model: angry and happy ×2–3, sad ×4–6, calm ×4, confused ×2.
- **Naturalness evidence: weak so far (vendor and secondary only).**
  - Vendor: ZTTS2-Eval, a WER and speaker-similarity index.
  - A secondary review: its clean-set quality score trails Fish S2 Pro and Qwen3-TTS 1.7B, and reference-clip mode scores
    below speaker-embedding mode.
  - No independent test of expressiveness was found. Its predecessor Zonos v0.1 is the 1000-Elo anchor of the Artificial
    Analysis board.
- **Her voice without a real person.**
  - Zonos Voice Studio (`/studio`) **rolls** a voice, or starts from a library voice.
  - The voice then moves on a "Who map" of gender and age with measured positions, plus pitch, pitch range, texture
    (deep, husky, soft, raspy, authoritative, shrill) and room.
  - It offers "voices near this one" and saves the result as a steered speaker embedding.
  - Zyphra's own wording: "A persona is a different speaker by design."
  - Do not use the 27 default voices (Savannah, Sakura, Willow …). Their origin is not stated.
- **Accent.**
  - Its English accent directions are british, american, scottish, irish, australian, indian and welsh: **no US
    regional**.
  - But the release ships trained **IPA phoneme tokens**: a word written as IPA was "said as written 95 % of the time", with
    plain-text WER unchanged. Groups are `U+E000 IPA U+E001` in the text; in the studio they are `[[X-SAMPA]]`.
  - So E2a's two rules can be written into every dataset line, deterministically: /aɪ/ becomes [aː] at word ends and
    before voiced sounds, and ɛ becomes ɪ before nasals. They raised Kokoro's accent score from 1.33 to 5.00.
  - LoRA "accent adapters" are also supported. Training one needs Zyphra's training stack and real accented speech, so it
    would be the same user decision as E3.
- **Licence.**
  - Weights Apache-2.0 (model card); code MIT. Its audio may train the phone voice.
  - The optional espeak-ng phonemizer is GPL-3.0. We only need its phoneme strings, or our own.
- **GPU and speed.** Tiny. 80 ms to first audio on an H100 (vendor).
- **Install (pod).**
  ```sh
  git clone https://github.com/Zyphra/ZONOS3-Mini && cd ZONOS3-Mini && uv sync --locked --all-packages
  servers/sgl/scripts/serve.sh        # http://127.0.0.1:1919 ; studio at /studio ; POST /v2/generate {"text":..., "controls":{...}}
  ```
  - The CUDA server (Mini-SGLang with CUDA graphs) is tested on an H100, not on Blackwell. The C++/ggml server (CUDA or
    Vulkan) is the fallback.
  - It is the newest code of the five: expect some setup friction.
- **Her moods (starting points, untested).**

  | Mood | Controls |
  |---|---|
  | sunny | valence +2, arousal +1, conversational +2, expressive +4 |
  | tease | valence +1.5, arousal −0.5, tempo −1, emphasis span on the punch word |
  | bright | happy ×2, arousal +2 |
  | flare | angry ×2, loud, tempo +1 (comic, not real anger), emphasis on the complaint word |
  | firm | dominance +2, expressive 0, conversational −1 |
  | sleepy | calm ×4, tempo −1.5, arousal −2 |

  Raise `pitch_range`, not `pitch`.
- **ZONOS2: the heavier sibling.**
  - Apache-2.0. An 8B MoE with 0.9B active, trained on 6M+ hours, 44.1 kHz. The Q8 GGUF is 8.5 GB.
  - Emotion sliders: happy, sad, angry, surprised. Also valence and arousal, `emotion_strength`, and `emotion_cfg_scale`
    (about 1.5 "strongly amplifies emotion", at about twice the compute) in **expressive mode** (`accurate_mode: false`).
  - The speaker comes from an ECAPA embedding of a clip, which would be our own designed clip.
  - No IPA input and no design are documented.
  - Use it if the Mini sounds thin.
- **Risks.**
  - Brand new; quality numbers are vendor-only.
  - Strong doses trade away voice identity.
  - The server is untested on Blackwell.

### 2.3 Higgs Audio v2, now Higgs TTS 2 (`bosonai/higgs-tts-2-3b-base`): Boson AI

- **What it is.** A 3.6B LLM plus a 2.2B audio DualFFN, about 24 GB of VRAM. Trained on AudioVerse (10M hours). We already
  ran it in E1, and the install notes are in `voice4/e1/RESULT.md`.
- **Emotion control.** No knobs. Delivery follows the text, the scene description (`--scene_prompt` file), the
  speaker's profile text and the reference's style. Sampling temperature adds variety.
- **Naturalness evidence: the best published emotion number for an open model we may use.**
  - EmergentTTS-Eval, against gpt-4o-mini-tts ("alloy") as the 50 % baseline, judged by Gemini 2.5 Pro:
    - **Emotions 75.71 %**;
    - Questions 55.71 %;
    - for comparison, gpt-4o-audio-preview scored 61.64 % and Hume 61.60 % on Emotions.
  - Boson made both the model and the benchmark.
  - The judge family matches ours, which favours it in our bake-off.
- **Her voice without a real person.** Any of:
  - a profile text description (`--ref_audio profile:<name>` in `profile.yaml`);
  - "smart voice" (no reference);
  - our own designed clip.

  E1's profile and smart-voice draws were stable women only in the profile mode. The porch scene mostly drew men.
- **Accent.** 0 Southern speakers in E1's draws (all General American). No phoneme input.
- **Licence: Boson Higgs Audio 2 Community Licence, built on the Meta Llama 3 Community Licence.**
  - Commercial use is free under 100k annual active users.
  - If a model trained with it is *distributed or made available*, that model's name must begin with "Higgs Audio 2", with
    the Boson and Llama 3 attribution.
  - Its outputs may not "improve any other large language model". The phone voice is not an LLM.
  - So it is usable for her private phone voice, but not clean if the voice is ever shared.
  - Do not use v3 (`higgs-tts-3-4b`): it is research and non-commercial only.
- **Her moods.** One scene file per mood, e.g. "She is laughing at a friend on a porch, teasing him", plus the mood
  reference clip. Temperature 0.7–1.0, 3–4 takes per line, keep the best.
- **Risks.**
  - The licence conditions.
  - No explicit control, so holding each mood steady across 3,600 lines is harder.
  - Heavier than the others.

### 2.4 VoxCPM2: OpenBMB (`openbmb/VoxCPM2`, `voxcpm` 2.0.3)

- **What it is.** 2B parameters, tokenizer-free diffusion-autoregressive, 48 kHz, about 8 GB of VRAM, RTF about 0.3 on an
  RTX 4090 (SHORTLIST).
- **Emotion control.** It has three modes:
  - **Voice design** from a text description in parentheses before the line: gender, age, tone, *emotion*, pace.
  - **Controllable cloning**: a reference clip plus a style note in parentheses. The style note steers "emotion, pace, and
    expression while preserving timbre", e.g. `"(slightly faster, cheerful tone)…"`.
  - **Ultimate cloning**: a reference clip plus its transcript. It continues from the reference and keeps its timbre,
    rhythm and emotion.
- **Naturalness and acting evidence.**
  - InstructTTSEval-EN (VoxCPM README, vendor table): APS 84.2, DSD 83.2, **RP 71.4**.
  - That is first in the table, ahead of Qwen3-TTS VoiceDesign (82.9 / 82.4 / 68.4), MiMo-Audio-7B-Instruct (80.6 / 77.6 /
    59.5) and Hume (83.0 / 75.3 / 54.3).
  - RP (role-play: speaking as a character in a described scene) is the published number closest to "alive".
- **Her voice without a real person.** Design from text. **This is the recommended designer of her new timbre.** Its clip
  then feeds #1, #3 and #5. That way neither Qwen's b22 nor Kokoro is involved.
- **Accent.**
  - Description only.
  - In the earlier bake-off its accent scored 2–3.3 and the auditions were judged flat. But those descriptions had every
    lively word removed (section 1), so it has not been tried as a performer.
- **Licence.** Apache-2.0, "free for commercial use". Its audio may train the phone voice.
- **Install.** `uv pip install voxcpm==2.0.3` on a torch 2.8 cu128 venv (recipe in SHORTLIST §1.2).
- **Her moods.** Design one timbre, then run controllable cloning with one style note per mood. Use the moodvoice.py notes
  in short form, e.g. "(teasing someone she likes, low and amused, lazy sliding pitch)".
- **Risks.**
  - Its card: design and style results "may vary between runs", so generate 1–3 times.
  - It can be unstable on very long or very expressive inputs.

### 2.5 Ming-3.0-tts: Ant Group inclusionAI (Oct 2026)

- **What it is.** Two checkpoints:
  - 0.5B dense, on a Qwen2.5-0.5B backbone, 44.1 kHz;
  - "tiny": a 7.9B MoE with 1.3B active.
- **Emotion control.**
  - An `EMOTION` task **with a reference clip**. Its labels are Chinese: 高兴 happy, 悲伤 sad, 愤怒 angry, 恐惧 fearful,
    厌恶 disgusted, 惊讶 surprised, 中性 neutral.
  - 14 inline tags: `[Laughter]`, `[Sigh]`, `[Breathing]`, `[Cough]`, `[Uhm]`, `[Surprise-ah]`, `[Surprise-oh]`,
    `[Dissatisfaction-hnn]`, `[Question-huh]` and others.
  - A `FREEFORM` English delivery instruction, e.g. "energetic and firm without shouting". It cannot be combined with the
    other controls.
  - `BASIC`: speed, pitch and volume.
- **Naturalness evidence: the best independent arena result of any open model we may use.**
  - Artificial Analysis **Controlled Voice** arena (same 8 cloned voices for every model): **1069 Elo, #1 open-weights,
    13th overall** (Oct 2026, from secondary sources; the board itself is blocked here).
  - **Provider Voice** board: #4 open-weights at 1180. The three above it (Drama 3, Drama 3 Preview, Breeze TTS 2) all ban
    training on their audio or are non-commercial.
  - Vendor CV3 emotion accuracy averages 72–74 %, against 66 % for CosyVoice3-0.5B.
  - Its own card admits that emotion is weak when the words carry no emotional cue.
- **Her voice without a real person.**
  - `VOICE_DESIGN` from a description, or clone our designed clip.
  - The built-in voices (US_Emma, UK_George, UK_Charlotte and 100+ Chinese voices) are stock voices: do not use them.
- **Accent.** No English accent control; its dialect control is Chinese only.
- **Licence.** MIT. Its audio may train the phone voice.
- **Install.**
  - `git clone https://github.com/inclusionAI/Ming-3.0-tts`, then `pip install -r requirements.txt`.
  - pynini is optional (or pass `--no_text_normalization`).
  - Tested by its makers on H800 and H20. flash-attn is optional.
- **Her moods.**

  | Mood | Ming controls |
  |---|---|
  | bright | `EMOTION` 高兴 (happy) |
  | flare | 愤怒 (angry) plus `[Laughter]` at the end |
  | firm | 中性 (neutral) plus `BASIC` speed 慢速 (slow) |
  | sleepy | `[Sigh]` and a sleepy reference |

  Tease and sunny have no emotion label. They need FREEFORM, without a reference, or a mood reference clip.
- **Risks.**
  - Chinese-first controls and documentation.
  - English expressiveness has only the arena behind it.
  - Open-ended English voice design trails the best systems (its own card).

### 2.6 Helper: Step-Audio-EditX (StepFun, Nov 2025, updated Jan 2026)

- **What it does.**
  - A 3B model (its own Step1 architecture, about 7 GB, plus a tokenizer and a CosyVoice flow decoder).
  - It edits an existing clip, keeping the voice:
    - **emotion**: happy, angry, sad, excited, fearful, surprised, disgusted, humour, coldness, admiration, embarrass and
      others;
    - **speaking style**: warm, chat, vivid, generous ("hearty, outgoing, straight-talking"), sister ("mature, confident
      feminine"), act_coy, whisper, exaggerated, serious and others;
    - **nonverbals**: `[Laughter]`, `[Breathing]`, `[Sigh]`, `[Uhm]`, `[Surprise-oh]`, `[Dissatisfaction-hnn]`,
      `[Confirmation-en]`, `[Question-ei]` and others.
  - Repeated passes make the change stronger.
- **Evidence.** A third party (the Fish Drama 3 report) re-measured it: emotion accuracy rose from 53.6 to 69.3 over three
  edit iterations.
- **Licence.** The repository's licence file is Apache-2.0. The card says "the code … is licensed under Apache 2.0" and
  the weights have no separate tag. Treat them as Apache-2.0, with that caveat noted.
- **Caveats.** English is supported, but its benchmarks lean Chinese.
- **Where it fits.**
  - Turn one designed neutral clip into six mood references in the same voice.
  - Rescue flat takes.
  - Test it on English first.

---

## 3. Conditional and also-rans worth knowing

- **Dramabox** (Resemble AI, Apr 2026)
  - **How it works.** An IC-LoRA on the LTX-2.3 3.3B audio-only model, with Gemma 3 12B text embeddings.
    - The prompt is a scene: stage directions outside quotes ("She sighs deeply.", "Her voice cracks."), dialogue inside
      them, and phonetic laughs ("Hahaha").
    - With no reference, "the model picks a voice that fits the description".
    - Outputs carry the Perth watermark.
  - **Licence: LTX-2 Community Licence.**
    - Free for entities under $10M revenue.
    - Use-restriction 18: "For commercial use only: To train, improve, or fine-tune any other machine learning model".
    - Any model created through "synthetic data … for training the other model" is a *Derivative of LTX-2* and must be
      distributed only under that licence.
    - Gemma's terms also cover the text encoder.
  - **Verdict.** For a private, non-commercial phone voice, training is allowed, but her voice would become an LTX-2
    derivative. The user decides. It is likely the most theatrical option.
- **MOSS-TTS 8B, v1.5 (May 2026)** (Apache)
  - Strong cloning, with inline `/IPA/` pronunciation; the card's example is `/həloʊ, meɪ aɪ æsk …/`.
  - A second phoneme route for the accent, with our designed clip as the reference.
  - **MOSS-TTSD v1.0** (8B, Apache) is the expressive dialogue model. Vendor subjective tests put it above Gemini 2.5 Pro
    and Doubao.
  - No emotion knob.
- **CosyVoice 3** (`Fun-CosyVoice3-0.5B-2512`, Apache)
  - `inference_instruct2` with a reference clip: emotion, speed, volume, dialect. The examples are Chinese; English
    instructions are not shown.
  - The README promises English **CMU-phoneme inpainting**: "AA" would give "Ah" for I/my, and "IH" would give pin/pen. The
    exact markup for this checkpoint is not confirmed.
  - CV3 emotion average 66 %.
  - An RL-tuned variant exists.
- **dots.tts** (Jun 2026, Apache, 2B, 48 kHz): clone-only.
  - The base checkpoint scores **72.7 % on EmergentTTS Emotions** (Gemini judge, from its report). That is the most
    expressive *cloner* with a published number; the SOAR variant scores 63.9 %.
  - No controls.
- **Dia2-2B** (Apache; Mimi codec CC-BY-4.0)
  - A lively two-speaker dialogue model with nonverbals in the text.
  - The voice is held with a prefix of our own audio.
  - E1 tested it for accent only.
  - No emotion knob.

---

## 4. Survey: every model asked about, plus newer ones

How to read the licence column: **OK** means the licence allows training her phone voice on its audio. **Cond.** means
allowed with conditions. **No** means it is non-commercial or bans training other models on its audio.

| Model (date) | Emotion control | Naturalness evidence | Voice without a real person | English accent | Licence (her voice may train on it?) | Size, install | Verdict |
|---|---|---|---|---|---|---|---|
| **Chatterbox** / Turbo / Multilingual V3 (2025–26) | `exaggeration`, cfg; Turbo `[laugh]` `[chuckle]` `[sigh]` | AA Controlled Voice 930, top permissive at launch; vendor Podonos | Our designed reference | Rides on the reference (indirect) | MIT, Perth watermark: **OK** | 0.35–0.5B; pip, torch pin needs a workaround | **#1** |
| **ZONOS3-Mini** (Nov 2026) | Mood axes, 22 emotions, liveliness, conversational, emphasis, spans | Vendor only; review says below Qwen3 on clean quality | Rolled voice plus persona sliders | IPA groups (95 % as written); no US regional direction | Apache weights, MIT code: **OK** | 0.9B MoE (0.1B active); new uv/SGLang stack | **#2** |
| **ZONOS2** (Jun 2026) | Happy, sad, angry, surprised; valence and arousal; emotion CFG | Vendor claims only | Embedding of our clip | None documented | Apache: **OK** | 8B MoE (0.9B active); Q8 8.5 GB | Folded into #2 |
| Zonos v0.1 (Feb 2025) | 8-dim emotion vector | AA anchor (1000); known unstable | Embedding | No | Apache: OK | 1.6B | Superseded |
| **Higgs Audio v2 / Higgs TTS 2** (2025) | Prompt, scene, reference | **EmergentTTS Emotions 75.7 %** (Gemini judge) | Profile text, smart voice, our clip | E1: 0 Southern | Boson Community: **Cond.** | ~5.8B, ~24 GB; installed in E1 | **#3** |
| **VoxCPM2** (Apr 2026) | Description and style-guided clone | InstructTTSEval-EN best, RP 71.4 (vendor) | Text design | Description only | Apache: **OK** | 2B, ~8 GB; pip | **#4** (designer) |
| **Ming-3.0-tts** 0.5B / tiny (Oct 2026) | 7 emotions with a reference; 14 tags; freeform | **AA Controlled Voice #1 open (1069)**; Provider 1180 | Voice design or our clip | None | MIT: **OK** | 0.5B; or 7.9B MoE | **#5** |
| **Step-Audio-EditX** (Nov 2025) | Edits emotion, style and nonverbals of a clip | +15.7 emotion accuracy over 3 passes (third-party) | Edits our clip | No (Chinese dialects only) | Apache (code; weights untagged): **OK** | 3B | Helper |
| **Dramabox** (Apr 2026) | Stage directions, laughs, description | No numbers found | Description, no reference | Description | LTX-2 Community: **Cond.** (no training other models commercially; student becomes a derivative) | 3.3B plus Gemma 3 12B | User's call |
| **MOSS-TTS 8B / v1.5**, **MOSS-TTSD v1.0** | Via the reference and text; TTSD for dialogue | Vendor subjective wins | Our clip; MOSS-VoiceGenerator designs | **IPA** in `/…/` | Apache: **OK** | 8B | Accent route |
| MOSS-VoiceGenerator (Feb 2026) | Instruction | Vendor arena | Text design | Text | Apache: OK | 1.7B | Already tried (flat prompts) |
| **CosyVoice 3** (Dec 2025) | instruct2 (emotion, speed) with a reference | CV3 emotion 66 % | Our clip | CMU-phoneme inpainting (unconfirmed for this checkpoint) | Apache: OK | 0.5B | Maybe |
| **Qwen3-TTS** (Jan 2026) | Instruct emotion only for 9 stock CustomVoice voices; VoiceDesign draws a new voice per call; **Base clone has no emotion input** | InstructTTSEval-EN 82.9/82.4/68.4 | Design | No | Apache: OK | 1.7B | Drop as renderer (the source of the flat clones). No newer open Qwen TTS found |
| **IndexTTS2** / 2.5 (2025/Aug 2026) | Best-in-class: emotion reference, 8-dim vector, text | Strong (AAAI paper) | Needs a speaker clip (ours would do) | No | bilibili licence: "may not use … to improve any AI model" except itself or non-commercial ones: **No** | 1.5B | Excluded by licence |
| **Orpheus 3B** (2025) | `<laugh>` `<chuckle>` `<sigh>` `<gasp>` and others | Community favourite | 8 stock voices (tara, leah …, real speakers of unstated origin); the pretrained model clones | No | Card says Apache, but it is built on Llama-3.2-3B, so the **Llama 3.2 licence**: Cond. | 3B | No (stock voices; weak cloning) |
| **Sesame CSM-1B** (2025) | Context-driven only | No published tests | Random speaker without context, or our clip as context | No | Apache, plus the Llama-3.2-1B tokenizer: Cond. | 1B | Low |
| MisoTTS 8B (May 2026) | Context and continuation (Sesame-style) | No benchmarks | Prompt audio (ours) | No | Modified MIT ("Miso Labs" credit above 50M MAU); uses the Llama 3.2 tokenizer | 8B (32.7 GB fp32) | Unproven |
| **VibeVoice** 1.5B / Realtime 0.5B | Spontaneous emotion and singing, from the reference | Tech report | Needs a voice prompt | No | MIT, but the card limits it "to research purpose use" and describes an audible AI disclaimer: Cond., not advised | 1.5B | No (7B weights were pulled; mirrors exist) |
| **Dia2-2B** (Nov 2025) | Nonverbals in the text | Demos | Random per seed; prefix of our audio | E1: General American | Apache: OK | 2B; installed in E1 | Also-ran |
| **Maya1** (Nov 2025) | 20+ tags (`<laugh>` `<sarcastic>` `<mischievous>` …), description | Reviews mixed | Description | Accent slot, unreliable | Apache tag, but a Llama-3.2-3B lineage: Cond. | 3.3B | Also-ran (judged flat with calm prompts) |
| **Kyutai TTS 1.6B** (2025) | None | Good | **Voices are embeddings of real recordings**; no free cloning | No | CC-BY-4.0, but the real-voice rule excludes it | 1.6B | Excluded |
| Kyutai Pocket TTS (Jan 2026) | None (copies the reference) | Fine for its size | Clones a wav (ours) | Reference | CC-BY-4.0: OK | 100M, CPU | Student candidate, not a teacher |
| **Spark-TTS 0.5B** | Gender, pitch, speed | | Attributes | No | CC-BY-NC-SA: **No** | | Excluded |
| **StyleTTS2** (LibriTTS) | Random style by diffusion; little emotion | Strong MOS (2023) | Sampled style | No | MIT code; the weights require telling listeners the speech is synthetic | | Better as a student |
| **Parler-TTS** large v1 | Text description (pitch, rate, noise) | Weak expressiveness (InstructTTSEval) | Description | Not trained | Apache: OK (its Expresso fine-tunes use 4 real speakers and non-commercial data) | 2.2B | Low |
| **Llasa** 1B/3B/8B | Via the reference | | Reference | No | CC-BY-NC: **No** | | Excluded |
| **OuteTTS** 1.0 | Via the reference | | Reference | No | 0.6B Apache: OK; 1B CC-BY-NC-SA: **No** | | Low |
| **Fish/OpenAudio** S1-mini, S2 Pro, Drama 3 | S2/Drama 3: free-text tags; Drama 3 tops the open board (1282) | Best open arena scores | Reference | `[with strong accent]` tag | S1-mini CC-BY-NC-SA; S2 Pro research only; Drama 3 Community Licence **bans** training "any speech, audio, or voice generation model" on its audio: **No** | Drama 3: 35B MoE | Excluded |
| **F5-TTS / E2-TTS** | Via the reference | | Reference | No | Code MIT, **weights CC-BY-NC**: **No** | | Excluded |
| OmniVoice (k2-fsa) | Attributes, `[laughter]` | | Attribute design | 10 nationality accents, no Southern | **Weights CC-BY-NC** (card): **No** | | Excluded (correction) |
| AuK (Tencent, Sep 2026) | Instruct TTS; emotion, nonverbal and timbre editing | Vendor | Description | "De-accent" only | MIT weights, but it needs **Qwen2.5-Omni-3B (Qwen Research Licence, non-commercial)**: **No** | 1.5B plus 3B | Excluded |
| GLM-TTS (Dec 2025) | RL for emotion and laughter (GRPO) | Seed-TTS CER 0.89 | Reference | Phoneme mode (Chinese focus) | MIT: OK | | Chinese-first |
| Audio8-TTS-Realistic-Air (Oct 2026) | Via the reference | Vendor "improved realism" | Reference, or none | No | Apache: OK | 0.6B | Unproven |
| Breeze TTS 2, Voxtral 4B, Higgs v3, Reverb-TTS, phonon-40m, MiraTTS | Various | Breeze is high on the arena | | | Non-commercial or research: **No** | | Excluded |
| Small on-device models: phonon-31m-en, tiny-voca, Kitten-TTS-2, Supertonic-3, Kokoro | Fixed voices | | | | Apache (phonon-31m, tiny-voca, Kokoro); Kitten community licence; OpenRAIL | ≤100M | Students, not teachers |

---

## 5. Updates to SHORTLIST.md (voice3)

These correct or extend it. Nothing above repeats its accent-design content.
1. **OmniVoice: drop it.** Its card says "the pre-trained model is licensed under the CC-BY-NC" because of its training
   data. SHORTLIST had it as Apache.
2. **Zonos3-Mini is no longer "too new; no voice design or accent control".** Its docs now cover persona design, mood and
   liveliness steering, and IPA input.
3. **Chatterbox is more than a "clone engine".** It is the clean, expressive *renderer* for a designed reference.
   SHORTLIST rejected it only for accent design.
4. **IndexTTS2: the stronger reason is its licence.** It forbids using its outputs to improve any other AI model except
   non-commercial ones.
5. **Fish:** Drama 3 (Oct 2026) moved to a community licence, but it still bans training speech models on its audio.
6. **Higgs v2 is renamed Higgs TTS 2.** The licence is the same (it incorporates Llama 3's terms). v3 is non-commercial.
7. **New since SHORTLIST:** ZONOS2, ZONOS3-Mini, Ming-3.0-tts, dots.tts, Dramabox (conditional), AuK (blocked by its Qwen
   dependency), MisoTTS 8B (unproven).
8. **No newer open Qwen TTS** than the Jan 2026 Qwen3-TTS release was found.

---

## 6. Suggested next step: an "alive" bake-off (needs the pod; about $6)

1. **Design** (VoxCPM2, plus 3 ZONOS3 personas).
   - Make 3–4 **new** timbres from text or sliders. No b22, no Kokoro, no stock voices.
   - Keep pitch control *in the timbre*: median F0 170–230 Hz, measured before any judge call.
   - Use **lively** performance lines in the design clips. Pitch is filtered, not suppressed by wording.
   - One judge call each for age fit and any famous-person link.
2. **Mood references.**
   - For the chosen timbre, make one reference per mood with VoxCPM2 style-guided cloning.
   - Where a reference comes out flat, add one Step-Audio-EditX pass.
3. **Render** the same 7 audition lines (`lines.json` moods) with each renderer's own mood controls:

   | Renderer | Mood control |
   |---|---|
   | Chatterbox and Turbo | exaggeration and tags |
   | ZONOS3-Mini | steering, plus IPA on the Tier A/pin-pen words |
   | Higgs v2 | scene prompts |
   | Ming-3.0 | EMOTION task and tags |
   | VoxCPM2 | style notes |

   That makes 5 auditions, 2 takes per line, keeping the best.
4. **Judge.**
   - Run judge3 stage B at REPS 2 and rank by **expressiveness and naturalness first**, accent second. Drop anything a
     judge links to a famous person.
   - The user listens to the top two. The user's ear decides, not the judges.
5. **Cost.**
   - Pod about 1.5 h for installs and renders: about $4.
   - Judges: about 5 × 6 × $0.025 ≈ $0.75, plus design checks of about $0.3.
   - Total about $5–6.
6. **Pass bar.** Expressiveness ≥ 6, naturalness ≥ 6, age fit ≥ 5, no famous-person link, and the user hears life in it.
   Accent counts after that.

Install order by risk: VoxCPM2, Chatterbox (torch pin workaround), Ming-3.0, ZONOS3-Mini (new stack). Higgs is already
known from E1.

---

## 7. A note on the phone end (outside this step; flagged, not researched in depth)

- **Piper and its limit.** Piper (VITS) with one speaker id per mood learns each mood's *average* delivery, so line-level
  liveliness will flatten. The teacher's emotion is necessary, but it may not be enough on its own.
- **Two options to check later:**
  - **(a) ZONOS3-Mini itself.** It ships ggml, WebGPU and MLX runtimes and is claimed to run in real time on phones.
    That would keep its mood steering live on the device. Android memory for an 886M MoE is unverified.
  - **(b) A StyleTTS2 / Kokoro-type student.** sherpa-onnx already runs Kokoro, which carries a style vector per line.
- **Synthetic training data works.** tiny-voca (Apache, 4.5M parameters) was trained on 18 h of synthetic speech.

---

## Sources

Model cards and API records (huggingface.co/<id>, read via `/api/models/<id>` and `/raw/main/README.md`):
- Chatterbox and Turbo: ResembleAI/chatterbox, ResembleAI/chatterbox-turbo; PyPI `chatterbox-tts` 0.1.7 metadata. Pages:
  https://www.resemble.ai/learn/models/chatterbox-turbo , https://www.resemble.ai/learn/models/chatterbox
- ZONOS3-Mini: Zyphra/ZONOS3-Mini (card and `gguf/voices/README.md`); GitHub docs:
  https://raw.githubusercontent.com/Zyphra/ZONOS3-Mini/main/README.md , `docs/guide.md`, `docs/features.md`,
  `studio/README.md`; report summary https://hyper.ai/papers/2611.16525 ; review excerpt
  https://www.mindstudio.ai/blog/zonos-3-mini-tts-review/
- ZONOS2: Zyphra/ZONOS2; https://raw.githubusercontent.com/Zyphra/ZONOS2/main/README.md ; https://gigazine.net/news/20260615-tts-zonos2-amd-zyphra
- Higgs TTS 2: bosonai/higgs-tts-2-3b-base (card and LICENSE); EmergentTTS numbers:
  https://huggingface.co/bosonai/higgs-tts-2-3b-base , https://arxiv.org/pdf/2505.23009 ; v3 licence: bosonai/higgs-tts-3-4b
- VoxCPM2: openbmb/VoxCPM2; https://raw.githubusercontent.com/OpenBMB/VoxCPM/main/README.md (InstructTTSEval table)
- Ming-3.0-tts: inclusionAI/Ming-3.0-tts-0.5B; https://raw.githubusercontent.com/inclusionAI/Ming-3.0-tts/main/README.md ,
  `cookbooks/instruction_en.md`; arena excerpts: https://x.com/ModelScope2022/status/2112191301957345541 ,
  https://kie.ai/blog/what-is-ming-3-0 , https://aireiter.com/blog/ming-3-0-tts-review-local-deployment
- Artificial Analysis boards (excerpts only; host blocked): https://x.com/WesRoth/status/2075248621797384271 ,
  https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice/open-weights , https://getleadwave.io/blog/best-ai-voice-generators
- Step-Audio-EditX: stepfun-ai/Step-Audio-EditX (card and config); https://github.com/stepfun-ai/Step-Audio-EditX (LICENSE);
  https://arxiv.org/abs/2511.03601 ; Drama 3 report re-measure: https://arxiv.org/pdf/2610.18010
- Dramabox: ResembleAI/Dramabox (card and LICENSE, LTX-2 Community Licence)
- Fish Drama 3: fishaudio/drama-3 (card and LICENSE); S2 Pro and S1-mini cards
- IndexTTS2 and 2.5: IndexTeam/IndexTTS-2, IndexTeam/IndexTTS-2.5 (LICENSE); https://raw.githubusercontent.com/index-tts/index-tts/main/LICENSE
- AuK: tencent/AuK; https://raw.githubusercontent.com/Tencent-Hunyuan/AuK/main/README.md ; Qwen/Qwen2.5-Omni-3B LICENSE (Qwen Research)
- MOSS: OpenMOSS-Team/MOSS-TTS, MOSS-TTS-v1.5, MOSS-TTSD-v1.0, MOSS-VoiceGenerator
- dots.tts: dots-studio/dots.tts-soar; https://arxiv.org/pdf/2606.07080 (EmergentTTS results, via search excerpt)
- Others: canopylabs/orpheus-3b-0.1-ft (API record; gated), sesame/csm-1b (and discussion #2 on the Llama licence),
  MisoLabs/MisoTTS (card and LICENSE), microsoft/VibeVoice-1.5B, microsoft/VibeVoice-Realtime-0.5B, nari-labs/Dia2-2B,
  maya-research/maya1, kyutai/tts-1.6b-en_fr, kyutai Pocket TTS (https://github.com/kyutai-labs/pocket-tts), SparkAudio/Spark-TTS-0.5B,
  yl4579/StyleTTS2-LibriTTS, parler-tts/parler-tts-large-v1, HKUSTAudio/Llasa-3B, OuteAI/OuteTTS-1.0-0.6B,
  OuteAI/Llama-OuteTTS-1.0-1B, SWivid/F5-TTS, k2-fsa/OmniVoice, FunAudioLLM/Fun-CosyVoice3-0.5B-2512 (and
  https://raw.githubusercontent.com/QwenAudio/CosyVoice/main/README.md for CMU phonemes), Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice
  and -VoiceDesign, zai-org/GLM-TTS, Edge0/Audio8-TTS-Realistic-Air, HumeAI/tada-1b (Llama 3.2 licence), BreezeBlue/Breeze-TTS-2,
  mistralai/Voxtral-4B-TTS-2603, software-mansion/Reverb-TTS, gradium/phonon-31m-en, n4ze3m/tiny-voca, YatharthS/VelvetVoice,
  YatharthS/MiraTTS, KittenML/kitten-tts-2, Supertone/supertonic-3, hexgrad/Kokoro-82M.
- Chatterbox's retirement as a paid product: https://www.assemblyai.com/blog/free-open-source-text-to-speech (search excerpt).
- Our own history: voice3/SHORTLIST.md, voice3/DECISION2.md, voice4/e2a/RESULT.md, voice_pod/RUN.md, voice_pod/moodvoice.py.
