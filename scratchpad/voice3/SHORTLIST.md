# Taylor's drawl: open TTS shortlist, Qwen levers, respelling guide (4 Dec 2026)

Scope: open-weights models that can make a native-sounding rural (East) Texas / Southern US accent for a young woman
from a text description, inline tags or respelled text. No reference recording of a real person is used anywhere. Nothing
was generated or judged for this note. I made two read-only calls to the pod: one read the installed `qwen_tts`
source and one checked the Python, torch and disk versions. At those moments the GPU was idle (0 %, 0 MiB) and the pod
was still billing at $2.69/h.

## 0. Bottom line

1. **No open model has any published evidence of a good Southern US accent.** I found no model card, paper, demo or
   community test showing one. The only "Southern" text is a prompt example in a Qwen3-TTS docs mirror ("Female,
   Southern US accent, warm and hospitable tone"), with no listening result. Every claim below is about what makes an
   accent *likely*: the training data, how the voice captions were written, and how accent is controlled. Only a cheap
   bake-off can settle it (section 3).
2. **Shortlist, best first:** (1) MOSS-VoiceGenerator, (2) VoxCPM2, (3) Maya1, (4) Higgs Audio v2. The first two are
   clean Apache-2.0. Maya1 says Apache-2.0, but its weights look like a Llama-3.2-3B derivative. Higgs has a
   Llama-style community license with conditions.
3. **Round 5 was partly an artifact of how it was run, not only of Qwen.** `generate_voice_design` draws a **new random
   voice for every line in a batch**, so each 7-line audition was 7 different women ("inconsistent-speaker" x6 on almost
   every audition). The instructs were about 1,100 characters of phonetic rules the model was never trained to read. And
   they were full of words that pull pitch up: 21, young, sunny, bright, grin, laughs easily, cheerful, sassy. Section 4
   gives the fixes. They are free to try because Qwen is already installed.
4. **We only need one great 6–10 s Southern clip from a license-clean model.** The 3,600-line dataset can still be made
   by the existing Qwen3-TTS Base ICL clone (`dataset.py`), which conditions on the reference's speech codes. Accent rides
   on those codes (Chatterbox's own card warns that a reference's accent carries over). Before committing, check that
   the accent survives cloning onto standard text (section 3, step 5).

## 1. Shortlist (max 4, best first)

### 1. MOSS-VoiceGenerator (OpenMOSS / Fudan, Feb–Mar 2026)
- **HF:** `OpenMOSS-Team/MOSS-VoiceGenerator`. Code: github.com/OpenMOSS/MOSS-TTS.
- **License:** Apache-2.0 (model card and family README). It is built on Qwen3 (Apache) and has no output clause, so
  its audio may train her Piper voice.
- **Size:** 1.7B in the release table (HF metadata says 2B, BF16). About 4–6 GB to download with its audio tokenizer.
  24 kHz output.
- **How accent is controlled:** a free-form `instruction` string goes beside the text, with no reference audio. The
  card's own English examples end in "...in American English" or "...in standard American English", so an accent clause
  in plain words is the native form.
- **Why it is likely (evidence, none of it Southern-specific):**
  - Training data: about 25k h in total, of which 7,047 h are English, taken mostly from movies, TV dramas and series
    (paper arXiv 2603.28086, via the HF papers page).
  - Captions came from **Gemini-2.5-Pro**, rewritten into timbre instructions by Qwen3. Gemini routinely names regional
    US accents in captions (inference), and **our judges are Gemini models**, so its idea of "Southern" should line up
    with what the judges reward.
  - In the authors' pairwise test it was preferred over Qwen3-TTS-VoiceDesign, MiniMax Voice Design and
    MiMo-Audio-7B-Instruct for overall quality, instruction following and naturalness.
- **Risks:**
  - On InstructTTSEval-EN it scored *below* Qwen3-VD on APS, the explicit-attribute subset that includes accent
    (68.2 vs 78.4), and above it on DSD (82.0 vs 78.8).
  - Film and TV Southern accents are often actors' accents, which risks the "cartoon" verdict.
  - The data is mostly Chinese (18k h).
- **Install (pod):**
  ```sh
  . /workspace/taylor/env.sh; export UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy
  cd /root/tl && git clone -q https://github.com/OpenMOSS/MOSS-TTS.git
  uv venv -q -p 3.12 /root/tl/moss-env
  uv pip install -q --python /root/tl/moss-env/bin/python --extra-index-url https://download.pytorch.org/whl/cu128 -e /root/tl/MOSS-TTS soundfile
  ```
  The repo pins torch 2.9.1+cu128, which is fine on Blackwell.
- **Call** (keyword names taken from the repo's `clis/moss_voice_generator_app.py`; defaults from its UI):
  ```python
  import torch, soundfile as sf
  from transformers import AutoModel, AutoProcessor
  torch.backends.cuda.enable_cudnn_sdp(False)                      # the card disables cuDNN SDPA
  N = "OpenMOSS-Team/MOSS-VoiceGenerator"
  proc = AutoProcessor.from_pretrained(N, trust_remote_code=True, normalize_inputs=True)
  proc.audio_tokenizer = proc.audio_tokenizer.to("cuda")
  m = AutoModel.from_pretrained(N, trust_remote_code=True, attn_implementation="sdpa",
                                torch_dtype=torch.bfloat16).to("cuda").eval()
  INS = ("Young woman in her mid-twenties from rural East Texas, speaking with a thick, natural Southern drawl. "
         "Low, warm alto voice with full chest resonance, relaxed unhurried pace, confident and dryly amused, in Southern American English.")
  torch.manual_seed(seed)
  with torch.no_grad():
      b = proc([[proc.build_user_message(text=LINE, instruction=INS)]], mode="generation")
      out = m.generate(input_ids=b["input_ids"].to("cuda"), attention_mask=b["attention_mask"].to("cuda"),
                       max_new_tokens=4096, audio_temperature=1.5, audio_top_p=0.6, audio_top_k=50,
                       audio_repetition_penalty=1.1)
  a = proc.decode(out)[0].audio_codes_list[0]
  sf.write(path, a.float().cpu().numpy().reshape(-1), int(getattr(proc.model_config, "sampling_rate", 24000)))
  ```
  The card warns the model is sensitive to decoding settings. For seed mining, also try `audio_temperature` 1.2 and 1.8.

### 2. VoxCPM2 (OpenBMB, 2026; `voxcpm` 2.0.3 on PyPI, May 2026)
- **HF:** `openbmb/VoxCPM2`.
- **License:** Apache-2.0, "free for commercial use" (model card and README). The base is MiniCPM (Apache). The card's
  only conditions are no impersonation or fraud and labelling AI content. Outputs may train Piper.
- **Size:** 2B, tokenizer-free diffusion-autoregressive model, 48 kHz output. About 8 GB VRAM. RTF about 0.3 on an
  RTX 4090. Weights are about 5 GB.
- **How accent is controlled:**
  - Voice design: put the description in parentheses at the start of the text: `"(description)words to say"`.
  - Controllable cloning: `reference_wav_path` plus a parenthesised style note. Its card says the style note steers
    emotion, pace and expression "while preserving timbre". So a **Qwen-designed Taylor timbre clip** (our own synthetic
    audio) can be re-styled with "(thick East Texas Southern drawl)". Whether accent counts as "style" here is untested.
- **Why it is likely:**
  - Trained on more than 2M hours in 30 languages, so the English share alone is huge and certainly includes many real
    Southern speakers (inference).
  - Continuous, tokenizer-free audio tends to keep fine vowel quality.
  - Two independent routes: design from scratch, or re-style the voice we already like.
- **Risks:**
  - Nothing documents English accents, and how the design captions were built is not described.
  - The card says voice-design results vary run to run ("generate 1–3 times").
- **Install (pod):**
  ```sh
  uv venv -q -p 3.12 /root/tl/voxcpm-env
  uv pip install -q --python /root/tl/voxcpm-env/bin/python torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
  uv pip install -q --python /root/tl/voxcpm-env/bin/python voxcpm==2.0.3 soundfile
  ```
- **Call:**
  ```python
  from voxcpm import VoxCPM; import soundfile as sf
  m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
  D = "A woman in her mid-twenties with a thick Southern drawl from rural East Texas, low warm alto voice, relaxed and confident"
  wav = m.generate(text=f"({D}){LINE}", cfg_value=2.0, inference_timesteps=10, seed=seed)
  sf.write(path, wav, m.tts_model.sample_rate)
  # re-style our own designed timbre clip (synthetic, not a person):
  wav = m.generate(text=f"(thick Southern drawl from rural East Texas, unhurried, low and warm){LINE}",
                   reference_wav_path="/workspace/taylor/accent/timbre.wav", cfg_value=2.0, inference_timesteps=10)
  ```
  Also try `cfg_value` 2.5–3.0, which should follow the description more strictly. CLI equivalent:
  `voxcpm design --text "..." --control "..." --output out.wav`.

### 3. Maya1 (Maya Research, Nov 2025)
- **HF:** `maya-research/maya1`.
- **License:** the repository says Apache-2.0. **Caveat:** its config is exactly Llama-3.2-3B: LlamaForCausalLM, 28
  layers, hidden size 3072, BOS 128000, Llama-3 RoPE scaling 32, theta 5e5, 131,072 positions. The card names no base
  model, but it was very likely initialised from Llama-3.2-3B, possibly via Orpheus, which uses the same token scheme.
  If so, the Llama 3.2 Community License also attaches. Under it, an AI model trained on its outputs that is
  *distributed or made available* must have a name beginning with "Llama", and a "Built with Llama" notice is needed.
  For a private phone voice that is never distributed, this does not bite; it is still not a clean Apache chain.
- **Size:** 3.3B in BF16, about 6.6 GB, plus the SNAC 24 kHz decoder (about 80 MB). English only.
- **How accent is controlled:**
  - Prompt format: `<description="..."> text`. The card's descriptions follow a fixed schema: "Realistic female voice
    in the 20s age with a(n) X accent. Low pitch, warm timbre, conversational pacing, playful tone at medium
    intensity." Accent is one slot of it.
  - About 20 inline tags: `<laugh> <chuckle> <giggle> <sigh> <sarcastic> <mischievous> <excited> <angry> <whisper>`
    and others. These map well onto her moods.
- **Why it is likely:**
  - An English-only model whose fine-tuning set has "human-reviewed voice descriptions" with "variation in accent".
  - An accent slot that the model was trained on.
- **Evidence against:**
  - The card's accent examples are only American, British and Middle Eastern. Data curation was "India-first".
  - A hands-on review (Medium) says accent descriptions "often fail to render accurately".
  - The only "Southern US" claim is from a reseller page (jaiportal), unverified.
- **Install (pod):**
  ```sh
  uv venv -q -p 3.12 /root/tl/maya-env
  uv pip install -q --python /root/tl/maya-env/bin/python torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
  uv pip install -q --python /root/tl/maya-env/bin/python transformers==4.57.1 accelerate snac soundfile numpy
  ```
- **Call:** the model card's script, unchanged, with these settings:
  - Description: `"Realistic female voice in the 20s age with a southern american accent. Low pitch, warm timbre, relaxed pacing, playful tone at medium intensity."`
  - Also try the accent words "texan", "american southern" and "thick southern drawl".
  - Prompt: `build_prompt(tok, desc, text)`, which gives `<SOH><BOS><description="..."> text<EOT><EOH><SOA><SOS>`.
  - Generation: `model.generate(..., max_new_tokens=2048, min_new_tokens=28, temperature=0.4, top_p=0.9, repetition_penalty=1.1, do_sample=True, eos_token_id=128258)`.
  - Decoding: unpack the 7-token SNAC frames and call `SNAC.from_pretrained("hubertsiuzdak/snac_24khz")`.
  - For seed mining use temperature 0.6, which is the default in `generation_config.json`.
  - A vLLM script (`vllm_streaming_inference.py`) is on the card if we need batch speed.

### 4. Higgs Audio v2 (Boson AI, 2025) — only if 1–3 fail
- **HF:** `bosonai/higgs-audio-v2-generation-3B-base` with tokenizer `bosonai/higgs-audio-v2-tokenizer`.
  Code: github.com/boson-ai/higgs-audio (v2 docs in `README_V2.md`).
- **License:** "Boson Higgs Audio 2 Community License", Llama-3 style. Commercial use is free under 100,000 annual
  active users. There are two conditions to note:
  - §1.b.i: using the Higgs Materials to "create, … train, fine tune, or otherwise improve an AI model … which is
    distributed or made available" requires naming it "Higgs Audio 2 …", with attribution.
  - §1.b.v: outputs may not improve "any other large language model". Piper is not an LLM.

  So it is usable for a private phone voice, but not Apache/MIT/CC-BY. Do not use **v3**
  (`bosonai/higgs-audio-v3-tts-4b`): it is research/non-commercial.
- **Size:** about 5.8B (a 3.6B LLM plus a 2.2B audio DualFFN), about 12 GB in BF16, roughly 24 GB VRAM.
- **How accent is controlled:**
  - A scene description and per-speaker text descriptions inside `<|scene_desc_start|> … <|scene_desc_end|>`.
  - In `examples/generation.py`, `--ref_audio profile:<name>` inserts `SPEAKER0: <description>` from
    `examples/voice_prompts/profile.yaml`. The shipped profiles include "male_en_british" and "female_en_british"
    described in words.
  - "Smart voice" (no `--ref_audio`) picks a voice that suits the transcript, so dialect text alone may draw out a
    Southern speaker.
- **Why it is likely:**
  - The largest pool of real in-the-wild American speech of the four: AudioVerse, 10M hours annotated by their in-house
    audio-understanding model.
  - Strong expressiveness.
- **Risks:** no Southern example anywhere, the license, and it is heavier.
- **Install (pod):**
  ```sh
  cd /root/tl && git clone -q https://github.com/boson-ai/higgs-audio.git
  uv venv -q -p 3.12 /root/tl/higgs-env   # repo is documented on 3.10; use -p 3.10 if a pin refuses 3.12
  uv pip install -q --python /root/tl/higgs-env/bin/python torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
  uv pip install -q --python /root/tl/higgs-env/bin/python -r /root/tl/higgs-audio/requirements.txt -e /root/tl/higgs-audio
  ```
- **Call:**
  1. Add one entry under `profiles:` in our clone's `examples/voice_prompts/profile.yaml`:
     `taylor_tx: "Feminine voice in her mid-twenties with a thick, natural Southern drawl from rural East Texas; low, warm alto; relaxed, unhurried pace; confident and dryly amused. Very clear audio."`
  2. Run:
     ```sh
     cd /root/tl/higgs-audio/examples && /root/tl/higgs-env/bin/python generation.py \
       --transcript /workspace/taylor/accent/l1.txt --ref_audio profile:taylor_tx \
       --scene_prompt /workspace/taylor/accent/scene.txt --temperature 0.7 --seed 11 \
       --out_path /workspace/taylor/accent/higgs/s11.wav
     ```
     `scene.txt` is a short text file, e.g. "Audio is recorded on a quiet front porch in rural East Texas." The
     `--scene_prompt` flag must be an existing file path; any other value silently disables it.
  3. Also run smart voice by dropping `--ref_audio`. The docs use temperature 0.3 for stability; use 0.7–1.0 for
     variety while mining seeds.

## 2. Considered and rejected

| Model | Why not |
|---|---|
| Qwen3-TTS VoiceDesign | Not rejected. It stays the baseline; see section 4 for the levers. |
| Parler-TTS large v1 (Apache, 2.2B) | Descriptions cover gender, pitch, rate, noise and reverb; **accent is not a trained attribute**. The ParaSpeechCaps fine-tune has accents only as nationalities (american, british, irish…), and its dataset is CC-BY-NC-SA. |
| OmniVoice (k2-fsa, Apache) | Voice design takes a **fixed attribute list**. Its English accents are american, british, australian, canadian, indian, chinese, korean, japanese, portuguese and russian. **No Southern.** |
| Orpheus 3B (Llama 3.2 license) | Eight fixed General American voices plus emotion tags; no description. A fine-tune on one speaker would imitate that real person. |
| Dia / Dia2 (Apache, 1.6B/2B) | Dialogue model: a random voice per seed, or an audio prompt. No description, so the accent cannot be steered except by luck. |
| Chatterbox (MIT, 0.5B) | A clone engine: its accent comes from the reference (its card says so). No design. Only useful to clone a clip that is already Southern, which Qwen Base already does. |
| Spark-TTS 0.5B | **CC-BY-NC-SA-4.0** (changed from Apache). Gender, pitch and speed only, no accent. |
| IndexTTS2 | Needs a speaker reference clip and has a custom bilibili license. No accent control. |
| VibeVoice (MIT) | Needs voice prompts; the repo was pulled after misuse in 2025. No design. |
| CosyVoice 3 (Apache, 0.5B) | Every mode takes prompt audio. Instruct covers Chinese dialects, not English accents. |
| Step-Audio-EditX (Apache code) | Edits emotion, style and speed of an existing clip (needs prompt audio). Its dialects are Sichuanese and Cantonese; no English accent edit. Could later add moods to *our* clip. |
| Fish Audio S2 Pro | Free-text tags, including "[with strong accent]", but under the **Fish Audio Research License (non-commercial)**. |
| Breeze TTS 2 (BreezeBlue, Aug 2026) | Tops vendor voice-design charts, but weights *and self-hosted outputs* are under a **research/non-commercial** license. |
| Higgs Audio v3 | Research/non-commercial. |
| Voxtral TTS (Mistral) | CC-BY-NC weights. |
| VoTSpeech (Oct 2026) | CC-BY-NC-4.0; tags list Chinese only. |
| VoiceSculptor | Built on LLaSA-3B (a Llama derivative trained on NC data); mostly Chinese. |
| MiMo-V2.5-TTS VoiceDesign | API only; the open MIT release covers the LLMs and ASR, not TTS. |
| Kyutai TTS | Voices come from embeddings of real donated recordings, which breaks the no-real-voice rule. |
| Zonos3-Mini (Apache, Nov 2026) | Too new to verify; no voice design or accent control documented. |
| Fine-tuning on a Southern corpus (e.g. Common Voice CC0 accent tags) | Possible last resort, but it moves toward learning from specific real speakers. It needs the user's explicit OK and costs GPU hours. |

## 3. Bake-off plan (cost-capped: about 45 min pod ≈ $2, judges ≈ $3)

1. **Install MOSS, VoxCPM2 and Maya1 in parallel** with `setsid nohup … &`, one log each under
   `/workspace/taylor/accent/logs/`. That is about 20 min and about 17 GB of weights into `/root/tl/hf`. Add Higgs only
   if all three fail.
2. **Two diagnostic lines** in standard spelling. They are accent-dense with no slang crutch, so a General American
   voice cannot hide:
   - L1 (hers): "Well, I don't mind ridin' five miles in this heat, but my tire's been flat twice since Wednesday."
   - L2 (plain prose): "I told him to meet me at ten by the side door, but he was late again."

   Together they cover /aɪ/ before voiced sounds and at word ends (I, mind, ride, five, my, tire, side), the same
   vowel before voiceless sounds (twice, late), pin/pen (Wednesday, ten, again), -in', fronted /oʊ/ (told, door) and
   the "well" glide.
3. **Seed mining, not prompt-polishing.** Accent is a tail attribute. Per model, run 3 descriptions × 16 seeds × 2
   lines (about 100 clips, a few minutes). Do the same for Qwen with the section 4 instructs. Locally, keep a seed
   only if:
   - both lines have a median F0 of 170–230 Hz (librosa pyin or `blandness.py`), and
   - Whisper WER ≤ 0.2.
4. **Accent-only pre-screen.** One call to the cheapest judge model (gemini-3-5-flash, about $0.03) per surviving
   seed, on L1+L2 joined, capped at 12 per model:
   - Which regional accent is this?
   - Would a local believe she is a native rural Texan? (1–10)
   - Which features do you hear: Ah for I, -in', pin/pen, drawl glides?
   - Pitch: low, mid or high? Girlish: yes or no?

   About 60 calls ≈ $1.8.
5. **Finalists.** For the top 2 per model:
   - Make the 7 `lines.json` lines **from that single voice**, using the model's own clone mode or, better, Qwen Base
     ICL from the L1 clip. That way one woman is judged, and we test the path the dataset will take.
   - Run `judge3.py` on them: 8 auditions × 6 calls ≈ $1.5.
   - Keep the winner only if accent ≥ 6 **after cloning**.
6. Stop the pod as soon as the clips are copied off.

## 4. Qwen3-TTS VoiceDesign levers (free to try: already installed)

**A. Fix the method first.**
- One instruct plus one line per draw: `generate_voice_design(text=[L1]*16, instruct=[I]*16, language=["English"]*16)`
  gives 16 different voices. Judge each draw as its own candidate.
- Then make the other lines by Base ICL clone from the chosen draw, which is the README's "design then clone"
  workflow. Do not judge 7 independent draws as one voice.
- Sampling: the defaults are temperature 0.9, top_k 50, top_p 1.0, repetition_penalty 1.05, and the same for the
  subtalker (generation_config and `_merge_generate_kwargs` on the pod). While mining, also try `temperature=1.0`
  for a wider spread of voices. Keep the defaults for the dataset.

**B. Shorter, caption-like instructs.**
- The model learned from captions describing how speech *sounds*, so rules like "'I' and 'my' flatten to 'ah' and
  'mah'" are noise to it (inference).
- Lead with gender, then accent, then pitch, then manner. Keep each instruct to 1–3 sentences.
- Run every instruct below on the same 16 seeds so they can be compared:

| id | instruct |
|---|---|
| Q1 docs | `Female, Southern US accent, warm and hospitable tone.` |
| Q2 short TX | `Female, mid-twenties, strong Texas accent, low-pitched, relaxed and confident.` |
| Q3 medium | `A woman in her mid-twenties with a thick Southern American drawl from rural East Texas. Low-pitched alto voice, warm and full, with chest resonance. Slow, relaxed pace with long, stretched vowels. Confident, easygoing and dryly amused.` |
| Q4 accent-first | `Thick East Texas Southern drawl. Female voice, mid-twenties, low and warm, unhurried, confident, a little teasing.` |
| Q5 background | `Female, 24, born and raised in a small country town in East Texas and has never lived anywhere else; her Southern accent is strong and completely natural. Low, warm voice; unhurried; sure of herself.` |
| Q6 pitch-explicit | `Female, 25 years old, low-pitched alto voice, deeper than most young women, full chest voice. Heavy Southern US drawl from the East Texas countryside. Slow, lazy, stretched vowels; relaxed and confident.` |
| Q7 ZH short | `女性，二十多岁，浓重的美国南方口音（德克萨斯州乡村口音），音调偏低，中低音，声音温暖饱满，语速偏慢，从容自信。` |
| Q8 ZH detailed | `一位二十四五岁的年轻女性，来自美国德克萨斯州东部的乡村小镇，说英语时带有浓重而自然的美国南方拖腔：元音拉长，尾音拖曳，语调起伏懒洋洋。中低音区，音调偏低，胸腔共鸣，声音温暖、结实、饱满。语速从容偏慢，语气自信随和，带一点调侃和幽默。` |
| Q9 ZH + EN terms | `女性，二十多岁，美国南方口音（Southern US drawl, rural Texas），中低音，慢悠悠，自信随和。` |
| Q10 archetype | `A country woman in her twenties from rural Texas, talking easy on a hot afternoon: deep Southern drawl, low warm voice, unhurried, amused and confident.` |

- Chinese terms worth swapping in:
  - Accent: 美国南方口音 (Southern US accent), 德克萨斯口音 / 德州口音 (Texas accent), 南方拖腔 (Southern drawl),
    乡村口音 (country accent).
  - Pitch: 音调偏低 (lower pitch), 中低音 (mid-low register), 胸腔共鸣 (chest resonance).
  - Pace and manner: 语速偏慢 (slower pace), 慵懒 (lazy), 从容 (unhurried).
  - Keep `language="English"` even when the instruct is Chinese.
- Leave out of the *voice* description: 21, young, girl, sunny, bright, cheerful, bubbly, sweet, sassy, grin, smile,
  giggle, laughs easily, lively, energetic, singer, twang. Every round-5 audition was flagged girlish-giggly or shrill.
  Also leave out husky, raspy and 沙哑 (husky): "honey" drew breathy-sultry x4–6. Her personality comes from the line
  text and the mood references, not the timbre caption.
- Avoid negations ("not girly"). State the positive instead ("deeper than most young women").

**C. Pitch.**
- Filter draws at a median F0 of 170–230 Hz *before* any judge call. All 24 round-5 auditions were 240–340 Hz.
- If the best-accented draw sits high, shift that one reference clip down 1–3 semitones with PSOLA, keeping formants
  (`parselmouth` is in the pod env). Base ICL then clones the lower register. Re-measure the clone with
  `blandness.py`.

**D. Hybrid accent donor.**
- If the strongest drawl comes from a draw with the wrong timbre (older, lower or more nasal), build one
  `VoiceClonePromptItem`:
  - `ref_code` from the drawl clip (the codes carry accent and melody), with `ref_text` = that clip's text,
  - `ref_spk_embedding` from the Taylor-timbre clip,
  - `x_vector_only_mode=False, icl_mode=True`.

  This is exactly what `dataset.py` already does for moods. Expect some blending, then check speaker similarity
  (WavLM-SV) and run the accent screen.

**E. Text steering.** The README says the line's text also steers delivery. Use the Tier A respellings below in the
audition lines and the reference lines. Make the reference (ICL) clip from a respelled line so that every clone
inherits its vowels.

## 5. Respelling guide (eye dialect for the TTS input only)

**Principles**
1. **Two texts per line.** `text` is standard spelling and is what Piper trains on and what the phone's phonemizer
   reads. `say` is respelled and is what Qwen (or any TTS) speaks. `dataset.py` currently passes `r[2]` to
   `generate_voice_clone`. Add a `say` column and pass it there. The ICL reference's `ref_text` must be the exact text
   that the reference audio was generated from.
2. **Deterministic.** The same word always gets the same respelling, in every line, plain Tatoeba prose included.
   Piper then learns one stable phoneme-to-sound map (/aɪ/ → [aː]). A respelling applied only sometimes teaches a blur.
3. **Change vowels and endings, not words or syllable counts.** Never insert y'all, gonna or ain't where the standard
   text has none. Never delete words.
4. **ASR check.** Score `min(WER(text, heard), WER(say, heard))` with the existing `wer_norm`. Whisper large-v3 mostly
   writes Southern speech in standard spelling, and the `say` path covers the cases where it writes "tin" or "git".
   No new WORDS entries are needed.

**Tier A: always on, every line**

| standard | say | feature |
|---|---|---|
| -ing on words of 2+ syllables (riding, morning, something, nothing, anything, going) | -in' | g-dropping (keep thing, king, ring, sing, bring, spring, everything) |
| I · I'm · I'll · I'd · I've | Ah · Ah'm · Ah'll · Ah'd · Ah've | /aɪ/ → [aː] |
| my · myself | mah · mahself | same |
| time(s) · fine · mine · nine · line(s) · mind | tahm(s) · fahn · mahn · nahn · lahn(s) · mahnd | before a nasal |
| ride · side · wide · five · drive · alive · tired | rahd · sahd · wahd · fahv · drahv · alahv · tahrd | before a voiced consonant |
| keep: like, right, nice, white, twice, light, bike | (unchanged) | before voiceless sounds the glide stays in her resting voice; "raht"/"bahk" only in flare lines |

**Tier B: her own lines (sunny, tease, firm, flare, sleepy) plus pin/pen everywhere; check the WER pass rate**

| standard | say | feature |
|---|---|---|
| ten · pen · men · when · them · again · remember · Wednesday | tin · pin · min · whin · thim · agin · rimember · Winsday | pin/pen merger before nasals |
| get · gets · getting | git · gits · gittin' | raised /ɛ/ (very common in Texas) |
| fire · tire(s) | fahr · tahr(s) | keep the r; may come out as "far": test |

**Tier C: at most one per line, dialect lines only**

| standard | say | feature |
|---|---|---|
| isn't · wasn't · doesn't | idn't · wadn't · dudn't | z → d before n |
| can't | cain't | rural Texas |
| thing (stressed, end of phrase) | thang | pre-velar raising |
| you (unstressed, in "you know", "see you", "thank you") | ya | already her spelling; never "ye", which reads "yee" |

**Never**
- r-dropping (ovah, heah, fo').
- thar or whar, dawg, hyar.
- "Ah" for "oh".
- Hyphenated stretches (bay-ad, we-ell) or doubled vowels in dataset lines. Keep those only in flare lines such as
  "onnn", where the normalizer already folds them.
- ALL CAPS.
- An apostrophe on most words.
- Respellings that read as another common word to a reader: bye/buy/by → "bah", hi → "hah", eyes → "ahs", like → "lahk".

These spellings are the gap between a native drawl and the "cartoon / hillbilly / Southern belle" tags the judges hand
out.

**How far**
- Plain prose: Tier A plus the pin/pen row only. Her dialect lines: A + B, plus at most one C.
- Ceiling: about 1 respelled content word per 6–8 words beyond the I/my set, and never more than about 25 % of tokens.
- A/B check before the full run: 24 lines (12 plain, 12 hers) × {standard, A, A+B}, one clone take each.
  - Measure the Whisper pass rate.
  - Run one accent-only judge call per condition on its 24-line concatenation, about $0.10 in all.
  - Keep the strongest tier whose WER pass rate drops by 5 points or less.
- Listen for Qwen reading "Ah" as an interjection (a pause or "ah!" melody) at the start of a sentence. If it does,
  respell only "Ah'm/Ah'll/mah" there and leave a sentence-initial "I" alone.

**Sketch** (for `dataset.py` and the audition lines; case-preserving, word-boundary safe)
```python
import re
A = {"i": "Ah", "i'm": "Ah'm", "i'll": "Ah'll", "i'd": "Ah'd", "i've": "Ah've", "my": "mah", "myself": "mahself",
     "time": "tahm", "times": "tahms", "fine": "fahn", "mine": "mahn", "nine": "nahn", "line": "lahn", "lines": "lahns",
     "mind": "mahnd", "ride": "rahd", "side": "sahd", "wide": "wahd", "five": "fahv", "drive": "drahv", "alive": "alahv",
     "tired": "tahrd"}
PINPEN = {"ten": "tin", "pen": "pin", "men": "min", "when": "whin", "them": "thim", "again": "agin",
          "remember": "rimember", "wednesday": "Winsday"}
B = {"get": "git", "gets": "gits", "getting": "gittin'", "fire": "fahr", "tire": "tahr", "tires": "tahrs"}
KEEP_ING = {"thing", "things", "everything", "king", "ring", "sing", "bring", "spring", "string", "wing", "swing", "sting"}
def say(text, tiers=("A", "pinpen")):            # tiers: "A" always; "pinpen" everywhere; "B" in her own lines
    m = dict(A); m.update(PINPEN if "pinpen" in tiers or "B" in tiers else {}); m.update(B if "B" in tiers else {})
    def cap(src, r): return r if src.lower() == "i" or not src[0].isupper() else r[0].upper() + r[1:]
    def w(mt):
        s = mt.group(0); lo = s.lower()
        if lo in m: return cap(s, m[lo])                          # I'm, I'll ... and whole words
        base, _, tail = s.partition("'"); bl = base.lower()       # riding's -> ridin''s is wrong: handle the base
        if bl in m: return cap(base, m[bl]) + ("'" + tail if tail else "")
        if bl.endswith("ing") and bl not in KEEP_ING and re.search(r"[aeiouy].*[aeiouy]", bl[:-3] + "i"):
            return base[:-1] + "'" + ("s" if tail == "s" else ("'" + tail if tail else ""))
        return s
    return re.sub(r"[A-Za-z]+(?:'[A-Za-z]+)?", w, text)
```

## Sources
- MOSS-VoiceGenerator card: https://huggingface.co/OpenMOSS-Team/MOSS-VoiceGenerator ; paper summary:
  https://huggingface.co/papers/2603.28086 ; repo: https://github.com/OpenMOSS/MOSS-TTS (`clis/moss_voice_generator_app.py`)
- VoxCPM2: https://huggingface.co/openbmb/VoxCPM2 , https://raw.githubusercontent.com/OpenBMB/VoxCPM/main/README.md , https://pypi.org/project/voxcpm/
- Maya1: https://huggingface.co/maya-research/maya1 (README and config.json); Space presets: https://huggingface.co/spaces/maya-research/maya1 ;
  review: https://medium.com/@sonublaze24/maya1-tts-by-mayaresearch-free-voice-model-complete-review-and-guide-63f8f00a5a89 ;
  reseller claim: https://www.jaiportal.com/model/maya1-tts
- Higgs Audio v2: https://huggingface.co/bosonai/higgs-audio-v2-generation-3B-base (and its LICENSE),
  https://github.com/boson-ai/higgs-audio (README, README_V2.md, examples/README.md, examples/generation.py)
- Qwen3-TTS: https://raw.githubusercontent.com/QwenLM/Qwen3-TTS/HEAD/README.md , https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign
  (generation_config.json), https://huggingface.co/papers/2601.15621 ; the Southern prompt example is from the docs
  mirror https://www.mintlify.com/QwenLM/Qwen3-TTS/guides/voice-design (search snippet only; host blocked here);
  installed source on the pod (`qwen_tts/inference/qwen3_tts_model.py`, read only)
- Rejected models: https://huggingface.co/parler-tts/parler-tts-large-v1 , https://huggingface.co/datasets/ajd12342/paraspeechcaps ,
  https://raw.githubusercontent.com/k2-fsa/OmniVoice/main/docs/voice-design.md , https://huggingface.co/SparkAudio/Spark-TTS-0.5B ,
  https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512 , https://huggingface.co/stepfun-ai/Step-Audio-EditX ,
  https://huggingface.co/ResembleAI/chatterbox , https://huggingface.co/nari-labs/Dia2-2B , https://huggingface.co/fishaudio/s2-pro ,
  https://huggingface.co/BreezeBlue/Breeze-TTS-2 (license discussion), https://huggingface.co/Ywbn16/VoTSpeech ,
  https://mimo.mi.com/docs/en-US/news/latest/v2.5-tts-release
- Hosts blocked from this session (facts from search snippets only): arxiv.org, mintlify.com, mindstudio.ai, aiwiki.ai, cdn.jsdelivr.net.
