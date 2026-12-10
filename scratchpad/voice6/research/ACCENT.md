# Taylor's accent, with emotion first: which teachers can carry it, can the phone hold it, and the fine-tune option (5 Dec 2026)

Scope: research only, for the accent. Emotion is now the first priority: the user heard our best clips as "flat, monotone, no life,
no emotion". The rural East Texas accent comes second. This note answers three questions:
1. Which teachers can take phonemes or IPA, which can be steered by a text description, and which only copy a reference clip.
2. Can a Piper/VITS (or Kokoro) phone voice trained on an expressive General American teacher speak the accent at runtime from
   rewritten phonemes, and what would make that reliable.
3. The fine-tune route on licensed Southern US speech: its cost, and how to prove her final timbre is no real speaker. This
   route needs the user's OK.

What this step did:
- About 20 web searches. Read the code or docs of Zonos v0.1 (`conditioning.py`), CosyVoice (`example.py`, `utils/common.py`),
  NeuTTS, StyleTTS2, KAtDial and the GLOBE dataset card.
- Reused the model cards, licences and ZONOS3 docs that the teacher survey had already saved in `voice6/research/raw/`.
  Companion notes: `TEACHERS.md` (emotion-first teacher ranking) and `ON_DEVICE.md` (phone engine).
- **One metadata scan of GLOBE_V2**, the CC0 cleaned subset of Common Voice 14 English. It read only the speaker, accent,
  duration, gender and age columns through HTTP range requests: no audio, no transcripts (§3.1).
- Ran the existing `texas_rules.py` (voice5/e2c) over the 3,605 phoneme strings of her line corpus, to count how often each
  rule fires (§2.4).
- Generated no audio. Called no judge. Did not touch the pod.
- **Venice balance: 29.25** (USD, about 01:40 UTC; read-only call).
- Hosts blocked from this session, so facts from them come from search excerpts only: arxiv.org, sail.usc.edu,
  datacollective.mozillafoundation.org (the new home of Common Voice), datasets-server.huggingface.co.

---

## 0. Bottom line

1. **Only a few teachers can carry our proven phoneme rewrite.** Of the 11 asked about:
   - **Natively, IPA per code point:** Zonos v0.1, StyleTTS2. ZONOS3-Mini (Nov 2026) takes IPA for single words inside normal text.
   - **Partly:** CosyVoice3 takes CMU (ARPAbet) phonemes for single words. ARPAbet has no fronted [aː] and no [ʉ], so it can only
     approximate.
   - **IndexTTS2 / 2.5** take CMU phonemes for single words, but their licence forbids using their output to improve any other AI model.
     They are out.
   - **Steered by a text description, but no phonemes:** Qwen3-TTS (VoiceDesign), Parler-TTS and Higgs v2 (scene and speaker text).
     None of them has a trained Southern US accent (Qwen and Higgs were judged General American; Parler has no accent attribute at all).
   - **Reference clip only:** Chatterbox, CSM, VibeVoice and Orpheus. Orpheus otherwise offers only stock voices or fine-tuning.
   - **Outside the list:** MOSS-TTS / v1.5 (Apache-2.0) takes inline `/IPA/` mixed with text and clones from our own clip.
     It is a second per-word route.
2. **The emotion-first teachers mostly read plain text.** TEACHERS.md ranks Chatterbox, ZONOS3-Mini, Higgs v2, VoxCPM2 and
   Ming-3.0. Of these, only ZONOS3-Mini takes phonemes. So:
   - **If ZONOS3-Mini wins the "alive" bake-off**, the accent can be written into every line: emotion and accent come from one
     teacher. This is the best case.
   - **If a text-only teacher wins** (Chatterbox, Higgs, Ming, VoxCPM2), the accent has to come from somewhere else:
     a "bridge" subset rendered by a phoneme teacher in the same timbre (§2.3 C), or a fine-tune (§3).
3. **The phone can hold the accent only if its training audio really contains it.** Piper reads one token per IPA code point.
   Every symbol the rules write is in its phoneme map (a, ː, ɪ, ʉ, ɵ, ɨ: checked in `default_cfg.json`; Kokoro drops ʉ and ɵ).
   But if Piper is trained only on a General American teacher, then [aː] after "m" is a pair it has never heard.
   - Runtime rewriting alone would then likely give a weaker accent than E2a's 5.00, with a risk of mushy vowels.
   - A 2026 study on Kokoro found that the voice's speaker embedding "can attenuate or overwrite" rewritten phonemes.
   - The reliable designs are:
     - **"baked":** accented teacher audio with standard labels, and no rules at runtime;
     - **"explicit":** accented audio with the rewritten labels, and the same rules on the phone.
   - Either way, a CTC phoneme recognizer should check every word, so that each label matches what was actually said (§2.3–2.5).
4. **The fine-tune route is possible, but Common Voice accent tags alone are far too thin.**
   - In GLOBE_V2 (CC0, 503 h, 23,408 Common Voice speaker ids) I read every row's metadata. Only **44 speaker ids, 630 clips and
     0.61 h** carry a Southern US label, and two New Orleans women hold 29 minutes of that. The 44 ids share just 6 label texts,
     so there are probably fewer real people than that.
   - The 10 h / 50-speaker bar from DECISION2 can only be met by **mining** the untagged "United States English" speakers with an
     automatic Southern detector (monophthong [aː] and pin/pen rates, §3.2). A larger CC0 Common Voice release (Scripted Speech 25.0,
     on Mozilla Data Collective) would also help; the expressive, CC BY 4.0 Emilia-YODAS (92k h of English) is a third pool.
   - Excluded on licence: CORAAL (NC-SA), Santa Barbara Corpus (ND), EARS and Expresso (NC), Speech Accent Archive (NC-SA) and
     TIMIT (paid LDC licence).
   - **Cost to a go/no-go on the teacher: about $10–15** of pod time and judges, plus a day of work. The dataset and Piper run
     follow as in RUN.md (about $13–18).
   - **Timbre guarantee:**
     - Her voice is designed, never one of the training speakers.
     - No speaker may make up more than 3 % of the data.
     - Her final voice, both the teacher's and the phone's, must score below the same-person bar against **every** training
       speaker, on two independent speaker-verification models (§3.5).
5. **Order** (§4). The same pod session as the "alive" bake-off should also run a cheap phoneme-fusion test, about $3–4 and no
   OK needed. It tests whether each phoneme teacher realises [aː] and pin/pen in her timbre with her mood intact. The fine-tune
   waits for the user's yes.

---

## 1. The teachers: phonemes, description or reference (question 1)

"IPA per code point" means the model's input is a string of IPA symbols, one token per symbol: the same as Piper, so our
`texas_rules` output can be fed in unchanged. "Per word" means IPA (or ARPAbet) for chosen words inside normal text; the rest of
the sentence keeps the model's text-driven prosody, which is good for emotion.

| Teacher | Phonemes / IPA in? | Text description? | Voice from | Emotion controls | Licence: may its audio train her phone voice? | Accent verdict |
|---|---|---|---|---|---|---|
| **Chatterbox** 0.5B / **Turbo** 350M (Resemble) | **No**: its own English text tokenizer | No | Reference clip; the card says the output "may inherit the accent of the reference clip" | `exaggeration` 0.25–2 with `cfg_weight` (original); `[laugh]`, `[chuckle]`, `[cough]`, … tags (Turbo) | **MIT: yes** (Perth watermark in the audio) | Only through an accented reference (untested) or a fine-tune |
| **Zonos v0.1** transformer / hybrid (Zyphra, 1.6B) | **Yes, IPA per code point.** `conditioning.py` turns text into espeak IPA and then into one id per symbol (the same symbol table as Piper/StyleTTS2). Call `tokenize_phonemes([our_ipa])` instead of `phonemize()`. Trained on en, ja, zh, fr and de, so the pair a+ː is a learned sequence from German and French | No | Speaker embedding from a 10–30 s clip, or none; or an audio prefix | **8-value emotion vector** (happiness, sadness, disgust, fear, surprise, anger, other, neutral), `pitch_std` (the code says 60–150 is "expressive"), `speaking_rate` | **Apache-2.0: yes** | **Strong candidate:** phonemes plus emotion, a clean licence and a timbre from our own clip |
| **ZONOS3-Mini** (Zyphra, Nov 2026; 800M total, about 100M active) | **Yes, IPA per word**: `U+E000 IPA U+E001` groups, one token per code point, 136-symbol inventory. A word written in IPA "was said as written 95 % of the time" (18 % if the same IPA was typed as plain text) | No free text, but persona sliders on the speaker embedding (gender, age, 7 regional accents, voice quality, pitch, range). The accents are british, american, scottish, irish, australian, indian and welsh: **no US South** | Reference clip (up to 60 s) or a 192-d speaker embedding | Steering directions: mood axes, 22 EARS emotions, expressiveness, conversational vs read, word emphasis | **Weights Apache-2.0, code MIT: yes.** Licence flag: the shipped emotion, style and emphasis directions were fitted on EARS and Expresso (both CC BY-NC 4.0) and on ParaSpeechCaps tags. For a fully clean chain, refit those directions on our own generated audio; the repo ships `build_emotion_directions.py` for ZONOS2 | **Strong candidate** if it wins on emotion. Confirm that `a` and `ː` are both in its inventory (`/v2/capabilities`) |
| **Orpheus** 3B (Canopy) | No: Llama text tokenizer | No | Fine-tuned model: 8 stock voices (not hers). Pretrained model: prompt or fine-tune | `<laugh> <chuckle> <sigh> <cough> <sniffle> <groan> <yawn> <gasp>` | Card says Apache-2.0, but it is fine-tuned from Llama-3.2-3B-Instruct, so the **Llama 3.2 Community Licence** also applies: attribution, plus a "Llama…" name on any distributed model trained on its outputs. Gated on HF | Only by fine-tuning |
| **CSM-1B** (Sesame) | No: Llama-3 text tokenizer | No | Context audio (our own clip), otherwise a random voice | None explicit: prosody follows the conversation context | **Apache-2.0: yes** (gated on HF) | Only by fine-tuning |
| **VibeVoice** 1.5B / Realtime-0.5B (Microsoft) | No: Qwen2.5 text tokenizer | No | 1.5B: a voice prompt (Microsoft pulled its inference code after misuse in 2025). Realtime-0.5B: stock voices only; the acoustic tokenizer was removed "to avoid users creating embedding on their own" | Spontaneous, from context | **MIT: yes** | No accent route |
| **IndexTTS-2 / 2.5** (bilibili) | 2.5: **CMU phonemes per word** as `<word\|reading>` | Emotion as text (`emo_text`) | Speaker clip, required | 8-value emotion vector, emotion reference clip, emotion text | **No.** The bilibili Model Use Licence §4.1(c) says you may not use the model "or any Derivative Work" to improve any AI model except itself or non-commercial ones, and §1.5 counts **model outputs** as Derivative Works | **Excluded** |
| **CosyVoice3** (Fun-CosyVoice3-0.5B-2512) | **Partly**: "pronunciation inpainting" of English CMU phonemes per word, bracketed like the repo's pinyin hotfix `[j][ǐ]`. ARPAbet can give "Ah" (AA) for I/my and IH for pin/pen, but has no fronted [a], no [ʉ] and no length marks | `instruct2` text: happy, sad and angry; speed; volume; dialects are Chinese only | Prompt audio, required (our own clip) | instruct2 plus `[breath]`, `[laughter]` | **Apache-2.0: yes**; official training scripts are released | Partial; the exact English bracket syntax is unverified until a first run |
| **Qwen3-TTS** VoiceDesign / Base / CustomVoice | No (BPE text) | **Yes** (VoiceDesign), but a Southern description gave General American in rounds 5 and 6 | Description, clip, or 9 stock voices | CustomVoice instruct | **Apache-2.0: yes** | Tried; E2b showed its ICL clone does not carry the reference's vowels |
| **Higgs Audio v2** (Boson) | No | Scene and speaker text in the system prompt | Optional reference | Strong: EmergentTTS-Eval Emotions 75.7 % win rate vs gpt-4o-mini-tts (vendor) | **Boson Higgs Audio 2 Community Licence: yes, with conditions** ("Higgs Audio 2" name on a distributed derived model; may not improve another LLM) | E1: 0 Southern voices in 96 draws |
| **Parler-TTS** large v1 | No (T5 text) | **Yes**, but only gender, pitch, rate, noise, reverb and monotone/expressive. Accent is not a trained attribute; the accent fine-tunes use ParaSpeechCaps (CC BY-NC-SA) | Description | "expressive" / "monotone" words | **Apache-2.0: yes** | No accent route |
| **StyleTTS2** (LibriTTS checkpoint) | **Yes, IPA per code point** (espeak symbols; the E5 smoke test `voice5/e5/st2.py` already feeds IPA directly) | No | Style vector from a reference clip (any audio, including our own emotional takes) or sampled by diffusion | Through the reference's style; `alpha`/`beta` blend the reference style with the text-predicted one | Code MIT. Checkpoint terms: tell listeners the speech is synthetic unless you have the voice's permission (no training ban). LibriTTS is CC BY 4.0. **Yes** | **Strong candidate for fusion:** an emotional take as the style reference plus rewritten IPA |

**Also phoneme-capable, outside the list**
- **MOSS-TTS / MOSS-TTS-v1.5** (OpenMOSS, Apache-2.0):
  - Inline `/IPA/` mixed with text, written in the DeepPhonemizer CMUdict-IPA style.
  - Zero-shot clone from our clip, with token-level duration control.
  - Risk: its English IPA looks CMUdict-derived, so `aː` may be an unseen pair for it too. Test before relying on it.
- **NeuTTS Air** (Apache-2.0): espeak phonemes in, cloning, no emotion control. Low value for emotion.
- **Kokoro-82M** (Apache-2.0): phonemes in, but judged flat; dropped as her voice.
- **NVIDIA Magpie TTS multilingual**: inline IPA, but only 5 stock voices, one of them a named LibriVox reader. Not her.
- **GLM-TTS** (MIT): a hybrid phoneme+text mode documented for Chinese polyphones; English is unknown.

**Can a text-only teacher take the accent from its reference?** This is cheap to test and has a low prior.
- Chatterbox's card says a reference's accent carries over across languages.
- E2b found the opposite for Qwen Base ICL: it kept the speaker and dropped the reference's vowels on new words.
- One test settles it: an accented reference rendered by Zonos or StyleTTS2 in her timbre, then Chatterbox on the 3 diagnostic
  lines, then one accent-only judge call per take (§4 step P1d).

---

## 2. Can the phone voice speak the accent from rewritten phonemes? (question 2)

### 2.1 How the tokens work
- Piper (and Kokoro) map **each IPA code point to one id**. The rule PRICE /aɪ/ → [aː] turns ids `a ɪ` into `a ː`.
  pin/pen turns `ɛ` into `ɪ` before n or m.
- Her `default_cfg.json` (espeak en-us, 166 symbols) contains every symbol the e2c rules write: a, ː, ɪ, ʉ, ɵ, ɨ, ɐ, ɜ, ɝ.
  Kokoro's vocabulary lacks ʉ and ɵ, which is why e2c used ɨː as a stand-in for GOOSE. Piper can use the real symbols.
- I counted over her 3,605 phone-path strings. `a` is followed only by `ɪ` (3,169 times) or `ʊ` (1,023), and `ː` only follows
  i, ɑ, u, ɔ, ɜ and o. So in a voice trained only on standard labels, **`a ː` is a sequence the model has never seen**. pin/pen is safer: `ɪn` and `ɪm` are
  everywhere in training.

### 2.2 What happens with a General American teacher alone (runtime rewrite only)
- **Evidence for:** E2a. Kokoro (StyleTTS2 family, per-code-point tokens) rendered the rewritten `aː` and `ɪn` well enough that
  all three judges heard "Ah for I" and pin/pen. Accent went from 1.33 to 5.00.
- **Evidence against:** the same judges heard "put-on Southern features" and a "caricature". The base vowels and cadence stayed
  General American.
- **Outside evidence:** Lertpetchpun et al. (ICASSP 2026, "KAtDial", MIT code) applied US→UK rules on Kokoro (flapping,
  rhoticity, vowels). They define a *phoneme shift rate* and find that the speaker embedding "can attenuate or overwrite"
  rule-driven phonemes. Rules work best when the embedding agrees with them. (The paper's numbers are behind arxiv.org, which is
  blocked here.)
- **What to expect from Piper:** each mood is a speaker embedding trained only on General American audio. So expect the
  **embedding to pull [aː] back toward [aɪ]**, especially in strongly styled moods, which have the least data each. Kokoro had an
  advantage here: it was trained on many voices and accents.
- **Verdict:** runtime rewrite on a GA-only Piper is the **weakest** option. Use it only as a fallback, and measure it before
  trusting it.

### 2.3 Three designs, best first

| Design | Teacher audio | Piper labels | Runtime | Pros | Cons |
|---|---|---|---|---|---|
| **A. Baked accent** | Accented, from any teacher that can do it: a phoneme teacher, or a fine-tuned one (§3) | **Standard** espeak (as `ids_v2.mjs` writes them today) | Nothing changes on the phone | The usual way a Piper voice gets an accent (every Piper voice is "speaker realisation of standard labels"). The model learns context rules such as /aɪ/ → [aː] before voiced sounds | Needs the accent in **all** the audio; there is no strength dial |
| **B. Explicit accent** | Rendered **from the rewritten phonemes** by a phoneme-input teacher (Zonos, ZONOS3, StyleTTS2, MOSS) | The **same rewritten** phonemes (`texas_rules` R1/R2) | `texas_rules.mjs` between `phonemize()` and the ids (ON_DEVICE §4.7) | Labels equal the teacher's input, so they match by construction. A dial (presets std / rwA / R1 / R2) and an off switch. | The teacher must realise the rewrite. Needs the recognizer check (2.5) |
| **C. Hybrid bridge** | Most lines from the most *emotional* teacher (labels standard), plus a **bridge** share rendered by a phoneme teacher **in the same timbre and mood** (labels rewritten) | Mixed, each line labelled with what it really says | `texas_rules` on | Keeps the best emotion teacher for most lines. Piper has *heard* `a ː` in her voice in every mood | Two engines under one speaker id must sound like one woman (WavLM-SV/ECAPA same-speaker gate). If not, Piper learns a blur |

Notes:
- With C, the phone applies the rules to every line, but Piper learned [aː] only from the bridge lines. So the bridge must be
  big enough in **every mood** (see 2.4) and close enough in prosody that the moods don't split into "bridge style" and
  "teacher style".
- A and B can be combined: rewritten labels on lines the recognizer confirms, standard labels elsewhere.

### 2.4 How much bridge data the corpus gives for free
I ran `texas_rules.py` over the 3,605 phone-path phoneme strings in `voice5/e2c/test_corpus.json` (her lines):

| Preset | Lines changed | Lines per rule (word hits) |
|---|---|---|
| rwA (PRICE + PINPEN, the E2a winner) | 2,101 of 3,605 (58 %) | PRICE 1,679 (2,295) · PINPEN 780 (885) |
| R2 (adds MOUTH, GOAT, GOOSE, FACE) | 3,336 of 3,605 (93 %) | GOAT 1,293 · FACE 1,613 · MOUTH 871 · GOOSE 989 |

- So under B, Piper hears thousands of `a ː` tokens.
- Under C with a 25 % bridge, PRICE still fires in about 420 lines, about 60–150 per mood (moods are 350–896 lines).
  - Rule of thumb (an estimate): at least about 100 bridge lines with PRICE per speaker id, so that each mood embedding learns the
    vowel.
  - Raise the bridge share for the small moods (firm, flare, sleepy, tease).

### 2.5 Making the labels match what was really said
A per-word check with a CTC phoneme recognizer. **Do not** use its free transcription as the labels.

- **Model:** `facebook/wav2vec2-lv-60-espeak-cv-ft` (Apache-2.0; the XLSR-53 twin is also Apache-2.0).
  - Its 392-token vocabulary has **separate tokens `aɪ` and `aː`**, plus `ɪ`, `ɛ`, `ɑː`, `ɚ`, `ɹ` and `ɾ`, so it can tell the
    PRICE variants apart. I checked its `vocab.json`.
- **Method (variant selection, like a pronunciation-variant forced aligner):**
  1. For each word the rules touch, build both candidates (standard and rewritten) in the recognizer's tokens, by longest match on
     the espeak string.
  2. Score both against the take's CTC emissions with forced alignment.
  3. Label the word with the winner, but only if it wins by a clear margin. Otherwise drop the take, or keep it with the
     standard label.
  - This keeps every label inside the set the phone's phonemizer and rules can produce. Free recognizer output would add noise
    and symbols the phone never sends.
- **Caveat: lexical bias.** This recognizer was fine-tuned on Common Voice with **espeak G2P labels**, so it learned dictionary
  pronunciations. It may hear [aː] as `aɪ` in English words. I found no study measuring this.
  - **Calibrate before use** on E2a's pairs: `std` against `rwA`, same voice and text, a known difference.
  - **Cross-check acoustically:** the e2c formant probe measures the F2 rise across the vowel. A monophthong has a small ΔF2, a
    diphthong a large one.
  - Accept a word only if the recognizer and ΔF2 agree.
- **Gate on the teacher's takes (design B or C):**
  - Keep a take if at least 80 % of its rewritten words are confirmed.
  - Log the rate per mood. A mood where the teacher keeps "un-drawling" shows up at once.
- **Whisper caveat (E2a):** Whisper heard "My eyes" as "My ass" and "side" as "sad". A WER gate fights the accent, so score
  `min(WER(text), WER(respelled))` as SHORTLIST §5 already says, and list the words to avoid.

### 2.6 What the phone cannot get from phonemes
- The profile's drawl is **pitch movement inside one long vowel** (VOICE_PROFILE: "we-ell", "Bay-ad"), plus uneven tempo
  (stretched peaks, quick swallowed small words). That is prosody.
- Piper learns prosody only from the teacher's audio, per mood. A GA teacher gives GA melody however good the vowels are.
- Writing breaking as segments (rwB, æ → æɪə) was judged **cartoon** by 2 of 3 judges, because the segments came without the
  glide-in-pitch.
- So **design A or B with an accented, emotional teacher is the only way to the full accent.** Phonemes alone top out around
  E2a's "Southern features on a General American voice".

### 2.7 If the student is Kokoro instead of Piper
- A fine-tuned Kokoro (StyleTTS2 family) also reads one token per code point, and E2a shows that its stock model already
  composes `a ː` audibly. So the runtime rewrite starts from a better place than with Piper.
- But its vocabulary drops ʉ and ɵ. GOOSE needs the ɨː stand-in from e2c, and GOAT fronting must use `əʊ`.
- Its mood comes from a style vector per voicepack, and KAtDial's finding (the embedding attenuates the rules) applies to
  those vectors directly.
- Designs A, B and C and the recognizer check carry over unchanged.
- ON_DEVICE.md rates Kokoro too slow on mid-range phones, so this is the "flagship mode" case only.

---

## 3. The fine-tune route on licensed Southern US speech (question 3, needs the user's OK)

### 3.1 What licensed data exists (measured where possible)

**GLOBE_V2** (`MushanW/GLOBE_V2`, **CC0-1.0**):
- A cleaned, enhanced subset of Common Voice 14 English: 535 h, 23,519 speakers, 164 accents in the paper. V2 has 542,670
  clips, upsampled to 44.1 kHz.
- I read its accent and speaker columns in full (no audio downloaded). I got 542,261 rows; the card says 542,670.

| Measure | Result |
|---|---|
| All rows | 23,408 speaker ids, 542,261 clips, **502.6 h** |
| Label contains "United States English" | 16,247 ids, 314.5 h |
| Label is exactly "United States English" (the **mining pool**) | women 4,520 ids, **89.6 h**; men 11,222 ids, 215.5 h; other 173 ids, 6.8 h |
| **Label names the US South** (Texas, Georgia, New Orleans, "southern draw", "southern United States"), checked by hand | **44 ids, 630 clips, 0.61 h**: 11 women (0.51 h), 33 men (0.10 h) |
| Of those, ids with more than 1 minute | 2 (two "New Orleans dialect" women in their twenties, 14.5 and 14.3 min) |
| Distinct Southern label texts | 6, each shared by 5–14 ids, e.g. "A Savage Texas Gentleman" on 7 ids aged teens to forties. GLOBE "populated missing speaker metadata", so these ids are probably not 44 different people |

**So tags alone give about 1/16 of the 10 h bar**, and only one usable dialect (New Orleans, which is not East Texas). The route
works only if mining (§3.2) finds Southern speakers among the 89.6 h of untagged US women and 215.5 h of US men.
- If 5–10 % of them are Southern (my estimate, not measured), that is about 225–450 women and 4.5–9 h of female speech.
- The 10 h / 50-speaker bar then becomes reachable with men included.
- Run the detector on a 500-speaker sample first, so the yield is measured before the full run.

**Common Voice Scripted Speech 25.0 English** (Mar 2026, CC0, now distributed by Mozilla Data Collective):
- 10,918 speakers labelled "United States English" (22.2 % of clips).
- The accent field is free text, self-described and optional. Most Southern speakers simply pick "United States English".
- The raw release has more clips per speaker and more tagged speakers than GLOBE, but its host is blocked here.
- The user would download it, or allow the host. Its terms are listed as CC0 with no restrictions on the datasheets (search
  excerpt); read the click-through before use.

**Pools that need mining, with no accent tags:**
- **LibriTTS-R** (CC BY 4.0, about 585 h, 2,456 readers) and MLS English (CC BY 4.0): read speech.
- **Emilia-YODAS** (amphion, **CC BY 4.0**, 92.2k h of English, spontaneous YouTube speech).
  - It is the only large permissive pool that is *expressive*, which matters for emotion first.
  - Caveats: it was relicensed from YouTube's CC BY 3.0, and it contains public figures, so the timbre checks of §3.5 must
    include them. Do not confuse it with the original Emilia, which is CC BY-NC 4.0.

**Excluded on licence:**
- CORAAL: CC BY-NC-SA 4.0, plus separate terms for ATL/PRV/VLD. It is also African American Language, not her variety.
- Santa Barbara Corpus: CC BY-ND 3.0.
- EARS and Expresso: CC BY-NC 4.0.
- Speech Accent Archive: CC BY-NC-SA.
- Buckeye: non-commercial.
- TIMIT (it has a "Southern" dialect region): paid LDC licence.
- Dialect archives (LAGS, DARE, SLAAP): restricted access.

### 3.2 Finding Southern speakers without tags (the mining step)
Run a cheap automatic detector over every "United States English" speaker with enough audio. It reuses the tools in §2.5:

1. **Align** each clip's transcript to phonemes (espeak en-us).
2. **PRICE:** for /aɪ/ before voiced sounds or at the end of a word, find the share realised as [aː]. Score it with the CTC
   variant comparison plus ΔF2.
3. **pin/pen:** for /ɛ/ before n or m, find the share heard as [ɪ].
4. **Speaker score:** combine both shares. Calibrate the cut on the self-tagged Southern speakers against a random GA sample.
   Accept a speaker only with at least 15 PRICE tokens.
- On the pod this costs about 20 min of GPU for about 50 h of sampled audio (an estimate), plus the download time.
- It only *finds* speakers. It never makes anyone a voice reference.

### 3.3 What to fine-tune (ranked for emotion first)
The goal is **accent in the weights, timbre and emotion from elsewhere**: learn Southern pronunciation and melody from many
speakers, then speak her lines in her designed timbre with the teacher's own emotion controls.

| Option | Why | Risk | Licence |
|---|---|---|---|
| **1. The bake-off winner's own fine-tune**, if it is Chatterbox: T3 LoRA, multi-speaker, with the reference clip as the speaker | Accent learned in the model that already has the best emotion; the knobs are kept. Community T3 LoRA recipes exist (e.g. a 111 h multi-speaker Uzbek LoRA, r=128) | Read speech (Common Voice) can flatten `exaggeration`: guard with a self-distillation mix (below) | MIT |
| **2. CosyVoice3 LLM SFT/LoRA** | Official training scripts; instruct emotions; CMU phonemes stay available | Emotion range smaller than Chatterbox's | Apache-2.0 |
| **3. Qwen3-TTS Base** (DECISION2's E3) | Already installed and scripted | E2b/E3 risk: Qwen's ICL keeps the prompt's timbre but its emotion is the prompt's. That was the flatness problem | Apache-2.0 |
| **4. ZONOS3-Mini accent LoRA** | Zyphra's own "accent adapters keep identity" mechanism | Its training code (Zyphra "lingua") is not confirmed public | Apache/MIT |
| **4b. ZONOS3 speaker-embedding "southern" direction** (no training) | Fit mean(Southern) − mean(GA) on MECT embeddings within one corpus, with gender and age projected out, exactly as Zyphra fitted british/irish/…. Costs minutes | Zyphra: strong doses "trade voice identity for accent". Mostly timbre-level, so vowels may not move | Apache/MIT |
| Not recommended: adding Southern speakers to **Piper** as extra speakers | In VITS the accent stays with each speaker's embedding; little transfers to her moods | n/a | n/a |

**Keeping the emotion:**
- Train with a **mix**: about 50 % Southern multi-speaker clips, and about 50 % of the base teacher's *own* expressive outputs in
  designed voices (self-distillation, our own audio).
- Use low LoRA rank, and stop early.
- Judge expressiveness before and after on the same 7 lines. **Stop if expressiveness drops by more than 1 point.**

### 3.4 Cost (pod at $2.69/h; judges about $0.025 a call)

| Step | Time | Cost |
|---|---|---|
| Restart the pod and reinstall (`/root/tl` is wiped on stop) | 15–20 min | $0.70–0.90 |
| Fetch GLOBE (123 GB of parquet; audio only for chosen speakers by row group, otherwise all) and/or a Common Voice 25.0 download; resample | 30–45 min | $1.35–2.00 |
| Mining detector (§3.2) | 20–30 min | $0.90–1.35 |
| Fine-tune (LoRA or SFT, 10–20 h of data, 3–5k steps) | 2–3 h | $5.40–8.10 |
| Render 3 diagnostic lines plus the 7 audition lines in 2 designed timbres; timbre checks | 20 min | $0.90 |
| Judges: accent-only pre-screen, then judge3 stage B at REPS 2 | n/a | $1.0–1.5 |
| **To the teacher go/no-go** | **about 4–5 h of pod plus a day of work** | **about $10–15** |
| Then the dataset and Piper as in RUN.md steps 7–9 | 5–7 h | $13–18 |

**Stop rules:**
1. **Before any pod time:** count tagged Southern speakers and hours from metadata.
   - Done for GLOBE: 0.61 h, so it fails on tags alone.
   - For Common Voice 25.0, the count needs the host or the user's download.
   - Then measure the mining yield on a 500-speaker sample (about 10 min of pod). Stop if the yield projects to less than 10 h.
2. **After mining:** need at least 10 h from at least 50 speakers, with no speaker above 3 % of the hours, and at least 15
   female speakers. Otherwise stop. (The target is a young woman; a male-heavy set pulls the melody and timbre.)
3. **After the fine-tune:** judge3 stage B accent at least 6 (or the calibrated bar, DECISION2 Option 1), **and** expressiveness
   and naturalness no worse than the un-tuned teacher on the same lines, **and** personality and age at least 5.

### 3.5 Guaranteeing her timbre is no real speaker
1. **Source of her timbre:**
   - A voice designed from text, or sampled on persona sliders (ZONOS3 embedding, VoxCPM2 design), or our own generated clip.
   - **Never** a clip of a training speaker, and never a centroid of training speakers.
   - Record the seed, the slider values and the description.
2. **Speaker balance in training:**
   - Each speaker contributes at most 3 % of the hours. Below about 30 speakers, a model can start to memorise individual voices
     (a rule of thumb).
   - Do not fine-tune any speaker-embedding table toward a single speaker.
3. **Two speaker-verification models**, because WavLM-SV separated designed women poorly in E2b:
   - `microsoft/wavlm-base-plus-sv` (code MIT; check only);
   - an ECAPA-TDNN (`speechbrain/spkrec-ecapa-voxceleb`, Apache-2.0) or CAM++ / ERes2NetV2 (3D-Speaker, Apache-2.0).
4. **Calibrate the same-person bar on the training data itself.** For each model:
   - *same-speaker* cosines: pairs of clips from one training speaker;
   - *different-speaker* cosines: pairs from different training speakers, same gender.
   - **Bar** = the larger of the EER threshold and the 1st percentile of the same-speaker scores.
5. **Test her against every training speaker.**
   - Compare her centroid (20 clips across moods) with each training speaker's centroid on both models.
   - **Pass only if:**
     - every score is below the bar on both models;
     - her nearest training speaker is no closer than the 99th percentile of different-speaker pairs (she is no nearer to anyone
       than strangers typically are to each other);
     - her nearest-neighbour score is not an outlier (z ≤ 3 against her scores to all speakers).
6. **Run the test three times:**
   - on the fine-tuned teacher's output in her timbre;
   - on the **dataset** that will train Piper;
   - on the **final Piper voice**, because a student can drift.
7. **If any speaker fails:**
   - Drop that speaker, retrain the LoRA, and re-check.
   - If the same timbre keeps landing near people, re-design the timbre.
8. **Add the usual judge question** ("does this voice remind you of a famous person?"). Drop anything a judge links to a famous
   person. Emilia-YODAS contains public figures, which makes this step matter.
9. **Store the evidence** in a `TIMBRE_CHECK.json` next to the voice: the models, the bars, the top-5 nearest training speakers
   and their scores, and the pass/fail.

### 3.6 What the user is deciding (plain words)
"To make her drawl sound born-in rather than put-on, a speech model can learn Southern pronunciation from recordings that Southern
volunteers gave away for anyone to use (public-domain Common Voice, and CC-BY collections). The model learns *how Southerners say
their vowels*, from at least 50 different people, no one person more than 3 %. **Her own voice stays the one we design.** We check
it against every one of those speakers with two voice-ID tools and keep it only if it matches none of them. Cost: about $10–15 and
a day to know whether it works, then about $13–18 to build the phone voice. Say yes or no."

---

## 4. Recommended order (each step has a stop rule)

**P0. The "alive" bake-off (TEACHERS.md §6).** Emotion decides the teacher. Run in the same pod session as P1 so installs are
shared.

**P1. The phoneme-fusion test** (no OK needed; about $3–4: about 40 min of pod plus about $0.75 of judges). One designed timbre
(from the bake-off), 3 diagnostic lines plus the 7 audition lines, rwA and R2 presets, in each mood:
- a. **Zonos v0.1:** our IPA through `tokenize_phonemes`; speaker embedding from the designed clip; emotion vector and
  `pitch_std` per mood.
- b. **ZONOS3-Mini:** IPA groups on the rule-touched words only; same timbre; mood steering. Use only the base LM and
  self-fitted or no NC-derived directions if the licence flag matters to the user.
- c. **StyleTTS2:** the best emotional take from the bake-off winner as the style reference, with rewritten IPA. This is the
  E5 smoke path on CPU, so it costs no pod time.
- d. **Chatterbox** (only if it won P0), with an accented reference made by (a) or (c): does the accent carry? (1 call per take.)
- e. Optional: **MOSS-TTS** `/IPA/` and **CosyVoice3** CMU, one line each to check the syntax works. Install only if a–c fail.

Measure:
- the recognizer and ΔF2 confirmation rate (§2.5);
- WavLM-SV and ECAPA similarity to the designed timbre;
- accent-only judge, 3 judges at REPS 1 (about 12 calls);
- then judge3 stage B at REPS 2 on the top 2 (12 calls).

**Pass:** accent ≥ 5 **and** expressiveness and naturalness within 0.5 of the bake-off winner's own clip, same timbre (≥ the
calibrated bar). Two outcomes:
- **If P1 passes**, its engine (alone, or as the bridge in design C) makes the dataset.
- **If P1 fails on accent** while emotion holds, that is the case for §3.

**P2. A Piper mini-check before the full run** (about $3.5: about 1 h of pod plus 6 judge calls). Fine-tune Piper from
hifi_tts_92 on about 600 lines of one mood, twice:
- (i) standard labels only, with the runtime rewrite;
- (ii) with 25 % bridge lines.

Compare PRICE ΔF2 and recognizer rates on held-out lines with the rules on, and one accent-only judge round. This tells whether
design C is needed or the runtime rewrite is enough.

**F. The fine-tune (§3), only on the user's yes,** and only if P1 cannot reach the accent bar without losing emotion.

**Not worth money:**
- more respelling;
- more /æ/ breaking as segments;
- hybrid Qwen ICL prompts;
- Higgs or Dia2 seed mining for accent;
- IndexTTS (licence).

---

## 5. Licences (everything named here)

| Component | Licence | May its outputs train her phone voice? |
|---|---|---|
| Zonos v0.1 | Apache-2.0 | Yes |
| ZONOS3-Mini weights / code | Apache-2.0 / MIT | Yes. Flag: shipped emotion, style and emphasis directions derive from EARS and Expresso (CC BY-NC 4.0) and ParaSpeechCaps tags |
| StyleTTS2 code / LibriTTS checkpoint | MIT / usage terms (disclose that the voice is synthetic); LibriTTS CC BY 4.0 | Yes |
| MOSS-TTS, v1.5 | Apache-2.0 | Yes |
| CosyVoice3 (Fun-CosyVoice3-0.5B-2512) | Apache-2.0 | Yes |
| Chatterbox / Turbo | MIT (Perth watermark) | Yes |
| CSM-1B | Apache-2.0 (gated) | Yes |
| VibeVoice | MIT | Yes |
| Orpheus 3B | Apache-2.0 on the card; Llama 3.2 Community Licence via its base | Conditional (attribution; "Llama" naming if distributed) |
| Higgs Audio v2 | Boson Higgs Audio 2 Community Licence | Conditional (naming; not to improve another LLM) |
| Qwen3-TTS | Apache-2.0 | Yes |
| Parler-TTS large v1 | Apache-2.0 | Yes (no accent) |
| NeuTTS Air | Apache-2.0 | Yes |
| IndexTTS-2 / 2.5 | bilibili Model Use Licence | **No** (§4.1(c); outputs are "Derivative Works") |
| Kokoro-82M | Apache-2.0 | Yes (dropped as her voice) |
| espeak-ng | GPL-3.0-or-later | Phoneme strings only (already shipped in the app) |
| Piper trainer / hifi_tts_92 | GPL-3.0 / CC BY 4.0 | Yes; the voice model is ours |
| wav2vec2-lv-60 / xlsr-53-espeak-cv-ft | Apache-2.0 | Check tool only |
| WavLM-SV / ECAPA (speechbrain) / 3D-Speaker | MIT code (no card licence) / Apache-2.0 / Apache-2.0 | Check tools only |
| KAtDial rules | MIT | Reference only |
| GLOBE_V2 / Common Voice | CC0-1.0 | Yes (fine-tune route, user's OK) |
| LibriTTS-R, MLS English | CC BY 4.0 | Yes, with attribution (fine-tune route) |
| Emilia-YODAS | CC BY 4.0 (from YouTube CC BY 3.0) | Yes, with attribution (fine-tune route); not original Emilia (NC) |
| CORAAL, SBCSAE, EARS, Expresso, Speech Accent Archive, Buckeye, TIMIT | NC-SA / ND / NC / NC / NC-SA / NC / LDC | **No** |

---

## 6. Addendum to `voice3/SHORTLIST.md`
- **New accent lever: phoneme input with emotion.** Zonos v0.1 (8-value emotion vector, IPA per code point), ZONOS3-Mini (IPA
  groups per word, mood steering) and StyleTTS2 (IPA plus an emotional style reference) can each carry `texas_rules` R1/R2.
  SHORTLIST's survey looked only for *description* control of accent.
- **Corrections:**
  - IndexTTS-2 is rejected on licence (outputs may not improve other models), not only for lacking accent control.
  - CosyVoice3 has English CMU inpainting, not just Chinese dialect instructs.
  - Zonos3-Mini is no longer "too new; no accent control": it has IPA groups and a regional-English accent mechanism, though
    no US South.
- **Fine-tune route data:** Common Voice tags are thin (GLOBE count, §3.1). Mining untagged US speakers by PRICE/pin-pen rates
  is required; Emilia-YODAS (CC BY 4.0) is the expressive pool.

---

## Sources
- Zonos v0.1: https://github.com/Zyphra/Zonos (README, `zonos/conditioning.py`: symbol table, `tokenize_phonemes`, `make_cond_dict`
  emotion/pitch_std/speaking_rate); model card `voice6/research/raw/cards/Zyphra_Zonos-v0.1-transformer.md`
- ZONOS3-Mini: https://huggingface.co/Zyphra/ZONOS3-Mini ; https://github.com/Zyphra/ZONOS3-Mini (`docs/guide.md`: Pronunciation input,
  Accent adapters, Accent directions, Regional English accents, Emotion, Persona presets; saved in `voice6/research/raw/gh/zonos3_*.md`)
- MOSS-TTS: https://huggingface.co/OpenMOSS-Team/MOSS-TTS (IPA input section) ; https://huggingface.co/OpenMOSS-Team/MOSS-TTS-v1.5
- CosyVoice3: https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512 ; https://github.com/FunAudioLLM/CosyVoice (`example.py` hotfix
  syntax, `cosyvoice/utils/common.py` instruct list) ; paper https://arxiv.org/abs/2505.17589 (pronunciation inpainting, via search excerpt)
- IndexTTS-2.5: https://huggingface.co/IndexTeam/IndexTTS-2.5 and its LICENSE (saved `voice6/research/raw/lic/indextts25_LICENSE.txt`)
- Chatterbox / Turbo: https://huggingface.co/ResembleAI/chatterbox , https://huggingface.co/ResembleAI/chatterbox-turbo ; community LoRA
  fine-tunes: https://huggingface.co/UAzimov/Uzbek-tts-chatterbox , https://github.com/stlohrey/chatterbox-finetuning
- Orpheus: https://huggingface.co/canopylabs/orpheus-3b-0.1-ft (API record: base_model Llama-3.2-3B-Instruct) ; CSM: https://huggingface.co/sesame/csm-1b
- VibeVoice: https://huggingface.co/microsoft/VibeVoice-1.5B , https://huggingface.co/microsoft/VibeVoice-Realtime-0.5B
- StyleTTS2: https://github.com/yl4579/StyleTTS2 (README licence and pre-trained model terms) ; NeuTTS: https://github.com/neuphonic/neutts-air
- Parler-TTS: https://huggingface.co/parler-tts/parler-tts-large-v1 ; Higgs v2: https://huggingface.co/bosonai/higgs-tts-2-3b-base
- NVIDIA Magpie: https://huggingface.co/nvidia/magpie_tts_multilingual_357m ; GLM-TTS: https://huggingface.co/zai-org/GLM-TTS
- Rule-based accents on Kokoro: Lertpetchpun et al., "Quantifying Speaker Embedding Phonological Rule Interactions in Accented Speech
  Synthesis", ICASSP 2026, https://arxiv.org/abs/2601.14417 (search excerpts; host blocked) ; code https://github.com/linguistylee/KAtDial
- Learning-free L2 accents by rules on a multilingual TTS: https://arxiv.org/abs/2603.07550 (search excerpt)
- Phoneme recognizer: https://huggingface.co/facebook/wav2vec2-lv-60-espeak-cv-ft , https://huggingface.co/facebook/wav2vec2-xlsr-53-espeak-cv-ft
  (vocab.json and licence read)
- GLOBE: https://huggingface.co/datasets/MushanW/GLOBE_V2 (card, parquet metadata) ; paper https://arxiv.org/abs/2406.14875
- Common Voice 25.0 English datasheet: https://prod.datacollective.mozillafoundation.org/datasets/cmndapwry02jnmh07dyo46mot (search excerpt;
  host blocked) ; accent field analysis: https://arxiv.org/abs/2506.04364 (search excerpt)
- Emilia-YODAS licence and hours: https://huggingface.co/datasets/amphion/Emilia-Dataset ; https://arxiv.org/abs/2501.15907
- CORAAL licence: https://oraal.uoregon.edu/CORAAL ; SBCSAE licence: https://linguistics.ucsb.edu/research/santa-barbara-corpus-spoken-american-english
- EARS licence: https://arxiv.org/abs/2406.06185 (search excerpt)
- Vox-Profile accent classifiers (no Southern class found): https://huggingface.co/tiantiaf/wavlm-large-narrow-accent
- Local: `voice4/e2a/RESULT.md`, `voice4/e2b/RESULT.md`, `voice3/DECISION.md`, `voice3/DECISION2.md`, `voice3/SHORTLIST.md`,
  `voice2/VOICE_PROFILE.md`, `voice5/e2c/texas_rules.py`, `voice6/research/TEACHERS.md`, `voice6/research/ON_DEVICE.md`,
  `taylor/voice_pod/default_cfg.json`, `RUN.md`

Working files of this step (all under `voice6/research/`):
- `accent_tools/globe_meta.py` (metadata-only parquet reader over HTTP ranges) and `accent_tools/globe_count.py` (the Southern
  filter and counts). Rerun with a throwaway venv: `uv venv v && uv pip install --python v/bin/python pyarrow requests`.
- `accent_dl/globe/all.tsv` holds the metadata rows only (split, speaker id, accent, duration, gender, age). `count.txt` is the
  output, with every Southern-labelled id.
- `accent_dl/` also holds the downloaded docs and code that were read: Zonos `conditioning.py`, CosyVoice `example.py` /
  `common.py`, the wav2vec2 vocabularies, and the NeuTTS, StyleTTS2 and KAtDial READMEs.
