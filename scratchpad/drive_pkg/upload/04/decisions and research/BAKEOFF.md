# Accent bake-off (4 Dec 2026): what ran

**Result.** 30 auditions are ready to judge blind, each one voice speaking the 7 round-5 lines:
- 16 from Qwen3-TTS VoiceDesign (method A),
- 4 from MOSS-VoiceGenerator, 6 from VoxCPM2 and 4 from Maya1 (method B).

Higgs Audio v2 was not tried: it was the fallback if the other three failed, and all three ran. No judge calls were made, so no Venice money was spent.

- **Pod time:** 23:12 to 23:30 pod clock, about 18 min, roughly $0.80 at $2.69/h. The pod is now idle: none of my processes are running and the GPU is at 0 % and 0 MiB.
- **Pitch:** every audition except one has a median F0 of 174-229 Hz. The exception is b02 at 241 Hz. In round 5, all 24 auditions were 240-340 Hz.

## Files
- **Blind set:** `voice3/blind/` holds b00..b29. Each has `bNN.wav` (7 lines joined with 0.45 s gaps, as design.py does), `bNN_l0..l6.wav`, and one `lines.json` (standard spelling, the round-5 lines, moods and order). It is all 16 kHz mono 16-bit, so `judge3.py` runs on it unchanged.
- **Key:** `voice3/key_blind.json` maps each blind id to the absolute wav path. Run `python judge3.py voice3/key_blind.json out.json`.
- **Unblinding:** `voice3/unblind.json` maps each blind id to the audition, method, model, variant, seed or draw, text kind and instruct. It also records how lines 1-6 were made, the L0 draw's F0, BLANDNESS and WER, any PSOLA shift, the per-line WERs, and `meter` (blandness.py: F0, BLAND, SPREAD, per-line F0). `voice3/meter.json` holds the same meter results.
- **Named copies:** `voice3/bake/aud/<audition>.wav` and `_l<i>.wav`, with `lines.json` beside them (16 kHz).
- **Mined draws:** every mined L0 draw (200 in all) is in `voice3/bake/mine/mine16/<model>/` at 16 kHz. These are for an accent-only pre-screen of more seeds. For each model, `voice3/bake/mine/mine/<model>/` holds:
  - `meta.json`: instruct, text and seed,
  - `asr.json`: Whisper,
  - `measure.json`: F0, BLANDNESS, WER,
  - `picks.json`.
- **Pod copies:** scripts and pod logs are in `voice3/pod/`, and also in `voice3/bake/x/`, extracted from the archive. Full-rate originals stay on the pod: `/workspace/taylor/accent/aud` (24 or 48 kHz) and `/workspace/taylor/accent/mine`.

## Method (the same for every model)
1. **Mine seeds on one line.** Each draw speaks only L0, the warm-hello reference line, so each draw is one voice.
2. **Screen on the pod before any judge call:**
   - Whisper large-v3 WER, taken as the lower of WER against the standard text and WER against the respelled text, using moodvoice's `wer_norm`. A draw must score 0.2 or less.
   - Median F0, which must be 170-230 Hz.
   - Among the draws that pass, the lowest single-line BLANDNESS (livelier) is preferred. The meter is blandness.py, run on the pod in its own small env.
   - PSOLA (lever C, Praat "Change gender" with formants kept) applies only when every passing draw sits above the band. No pick needed it.
3. **Make lines 1-6 from that draw**, so the judges hear one woman:
   - Qwen VD, MOSS and Maya1: Qwen3-TTS Base ICL clone. The reference is the L0 draw, `ref_text` is the exact text it was spoken from, and lines 1-6 use the same text kind. This is the path dataset.py takes. There are 2 takes per line; take 0 is kept unless it fails the dataset's WER limit and take 1 is better. Clone seeds are 7000+n.
   - VoxCPM2: its own "ultimate cloning" (prompt_wav + prompt_text + reference_wav = the L0 draw), one take per line, seeds 4000+.
4. **L0 in each audition is the native draw itself.** So line 1 always shows the model's own accent, and lines 2-7 show what survives cloning.

Respelled ("say") text, Tier A + pin/pen + Tier B from SHORTLIST §5, deterministic. It is model input only; `lines.json` keeps the standard text:
```
Heya. Yeah, that's yours right there. Napkins is already in the bag. Took me tin minutes into a headwind, felt like Ah was pedalin' through gravy. Ya have a good one, now.
Ya keep lookin'. Go on, Ah'm in no hurry. Lookin's free, sugar. Ah'll tell ya whin it starts costin'.
Hon, that boy ain't busy. He just don't wanna. Ya been waitin' on him like rain in August. Now eat yer fries.   (unchanged)
Oh, come onnn! Bad bike! You, sir, are very, very annoyin'! Third tahm this month! Welp. Least the gas station's got corndogs.
Ha! Ya did not! In front of his mama? Oh, that's the best thing Ah heard all week. Tell it agin, slower.
Welp. Sun's goin' down slow as molasses tonight. Ah ain't movin' 'til it's done. Hand me that sweet tea, hon.
Mah eyes? Been like this since Ah was a kid, sugar. Supposably it's the humidity, keeps 'em shiny. Ma's whole sahd had 'em. Ain't no mystery to it.
```

## A. Qwen3-TTS VoiceDesign (16 auditions)
- **Draws:** 4 instructs x {std, say} x 16 draws of L0 (one batch of 16 per condition, `torch.manual_seed(1000+variant)`, default sampling 0.9/50/1.0/1.05). That is 128 draws in 76 s, and all 128 passed WER. The 2 best per condition were cloned.
- **Pitch:** 86 of 128 draws fell in 170-230 Hz. The median per condition was 188-239 Hz.
  - Adding an explicit "low-mid pitch" brought most draws into the band.
  - 'med' was the highest (median 219-239 Hz, only 7-8 of 16 in band).
  - 'zh' and 'docs' were the lowest (188-205 Hz).
- **Instructs:**
  - docs: `Female, Southern US accent, low-mid pitch, warm and hospitable tone.`
  - short: `Female, mid-twenties, strong Texas accent, low-mid pitch, relaxed and confident.`
  - zh: `女性，二十多岁，浓重的美国南方口音（德克萨斯州乡村口音），音调偏低，中低音，声音温暖饱满，语速偏慢，从容自信。`
  - med: `A woman in her mid-twenties with a thick Southern American drawl from rural East Texas. Low-mid pitch alto voice, warm and full, with chest resonance. Relaxed pace with long, stretched vowels. Confident, easygoing and dryly amused.`
- **Time:** mining 76 s, Whisper 50 s, cloning 16 auditions 306 s (while sharing the GPU).

## B. Open models
| model | license (checked) | install | draws | auditions |
|---|---|---|---|---|
| MOSS-VoiceGenerator (`OpenMOSS-Team/MOSS-VoiceGenerator` @702ec46, with `MOSS-Audio-Tokenizer` @3cd226b) | Apache-2.0 on both HF repos and the MOSS-TTS code (LICENSE: Apache 2.0). No clause on outputs. | 8 min. The first try failed: uv refused `tqdm==4.67.1` because the cu128 index was searched first, and torch is only in the `[torch-runtime]` extra. The README's form, `uv pip install --torch-backend cu128 -e ".[torch-runtime]"`, worked: torch 2.9.1, transformers 5.0. Weights load in 130 s (the tokenizer is fetched at first load). | 2 instructs x {std, say} x 6, batch 6, card decoding (1.5/0.6/50/1.1). 20 of 24 passed WER; 14 of 24 in band. | 4: b28 b14 b13 b21. Lines 1-6 are Qwen Base clones. |
| VoxCPM2 (`openbmb/VoxCPM2` @7936080, voxcpm 2.0.3) | Apache-2.0 ("free for commercial use"). The README forbids impersonation and fraud and asks for AI content to be labelled. | 4 min, no problems. Loaded with `optimize=False` (no torch.compile). | 2 descriptions x {std, say} x 6, cfg 2.0, 10 steps. 23 of 24 passed WER; only 7 of 24 in band (164-517 Hz; v_texas+say had none in band, median 270, so the 165 Hz draw was used as is). | 6: 4 by design then own clone (b10 b00 b20 b26), plus 2 by the re-style route (b04, b12). |
| Maya1 (`maya-research/maya1` @b1b9b38, SNAC `hubertsiuzdak/snac_24khz` MIT) | Apache-2.0 declared. Caveat from SHORTLIST: the config is Llama-3.2-3B, so the Llama 3.2 licence probably also attaches. That only matters if a model trained on its outputs is distributed. Its own description vocabulary lists accents as american, indian, middle_eastern, asian_american and british only, with no Southern. | 4 min, no problems. | 2 descriptions x {std, say} x 6, temperature 0.6, top_p 0.9, rep 1.1, left-padded batch of 6. 24 of 24 passed WER; 23 of 24 in band. | 4: b25 b06 b15 b03. Lines 1-6 are Qwen Base clones. |

B instructs:
- MOSS m_drawl: `Woman in her mid-twenties from rural East Texas, speaking with a thick, natural Southern drawl. Low-mid pitch, warm alto voice with full chest resonance, relaxed unhurried pace, confident and dryly amused, in Southern American English.`
- MOSS m_texas: `Female voice in her mid-twenties with a strong Texas country accent, low-mid pitch, warm and relaxed, easygoing and confident, in Southern American English.`
- VoxCPM2 v_drawl: `(A woman in her mid-twenties with a thick Southern drawl from rural East Texas, low-mid pitch, warm alto voice, relaxed and confident)` + line.
- VoxCPM2 v_texas: `(Female, mid-twenties, strong Texas accent, low-mid pitch, warm, unhurried, amused and confident)` + line.
- VoxCPM2 restyle:
  - All 7 lines use controllable cloning with `reference_wav_path` set to a Qwen VD draw: our own synthetic audio of a designed voice, not a real person.
  - Every line is prefixed with the style note `(thick East Texas Southern drawl, unhurried, low and warm, confident and amused)`. Whisper shows the note was not read aloud.
  - b04 uses qa_med_say_k12 with say text; b12 uses qa_short_std_k00 with std text.
- Maya1 y_south: `Realistic female voice in the 20s age with a southern american accent. Low pitch, warm timbre, conversational pacing.`
- Maya1 y_texan: `Country woman character from rural Texas, Female voice in her 20s with a thick southern drawl. low pitch, warm timbre, conversational pacing, dry tone at medium intensity.`

## Local meter (blandness.py on the 7 per-line wavs; lower BLAND = livelier; round 5's livelier ones were 21-30)
BLANDNESS by model (min / median / max):
- VoxCPM2: 23.8 / 31.2 / 54.6
- Qwen VD: 23.0 / 36.0 / 47.2
- MOSS: 43.1 / 51.5 / 55.3 (flat)
- Maya1: 44.1 / 53.5 / 66.5 (flat)

| blind | audition | model | variant | text | L0 F0 (Hz) | audition F0 (Hz) | BLAND | SPREAD | max line WER |
|---|---|---|---|---|---|---|---|---|---|
| b29 | A_qa_docs_say_k05 | qwen3-tts-vd-1.7b | docs | say | 206.6 | 213 | 30.9 | 51.1 | 0.19 |
| b18 | A_qa_docs_say_k14 | qwen3-tts-vd-1.7b | docs | say | 208.7 | 202 | 47.2 | 33.9 | 0.143 |
| b24 | A_qa_docs_std_k06 | qwen3-tts-vd-1.7b | docs | std | 229.8 | 222 | 29.8 | 51.3 | 0.095 |
| b22 | A_qa_docs_std_k11 | qwen3-tts-vd-1.7b | docs | std | 207.9 | 206 | 36.4 | 32.7 | 0.095 |
| b23 | A_qa_med_say_k01 | qwen3-tts-vd-1.7b | med | say | 204.5 | 195 | 39.3 | 65.0 | 0.19 |
| b05 | A_qa_med_say_k12 | qwen3-tts-vd-1.7b | med | say | 204.0 | 194 | 35.4 | 50.6 | 0.214 |
| b08 | A_qa_med_std_k06 | qwen3-tts-vd-1.7b | med | std | 170.6 | 177 | 35.9 | 24.5 | 0.107 |
| b17 | A_qa_med_std_k10 | qwen3-tts-vd-1.7b | med | std | 220.5 | 219 | 36.0 | 70.6 | 0.143 |
| b09 | A_qa_short_say_k00 | qwen3-tts-vd-1.7b | short | say | 184.3 | 196 | 30.1 | 69.5 | 0.214 |
| b02 | A_qa_short_say_k13 | qwen3-tts-vd-1.7b | short | say | 227.9 | 241 | 23.0 | 27.6 | 0.095 |
| b16 | A_qa_short_std_k00 | qwen3-tts-vd-1.7b | short | std | 217.8 | 198 | 36.8 | 58.3 | 0.095 |
| b19 | A_qa_short_std_k03 | qwen3-tts-vd-1.7b | short | std | 197.2 | 200 | 35.7 | 61.2 | 0.095 |
| b27 | A_qa_zh_say_k11 | qwen3-tts-vd-1.7b | zh | say | 171.2 | 179 | 40.8 | 36.0 | 0.107 |
| b01 | A_qa_zh_say_k15 | qwen3-tts-vd-1.7b | zh | say | 216.9 | 218 | 39.6 | 40.8 | 0.19 |
| b11 | A_qa_zh_std_k00 | qwen3-tts-vd-1.7b | zh | std | 193.8 | 204 | 32.2 | 37.7 | 0.095 |
| b07 | A_qa_zh_std_k03 | qwen3-tts-vd-1.7b | zh | std | 203.0 | 206 | 37.3 | 36.7 | 0.091 |
| b25 | B_my_y_south_say_k02 | maya1 | y_south | say | 197.9 | 186 | 62.1 | 28.9 | 0.19 |
| b06 | B_my_y_south_std_k00 | maya1 | y_south | std | 175.7 | 179 | 66.5 | 51.6 | 0.095 |
| b15 | B_my_y_texan_say_k02 | maya1 | y_texan | say | 212.9 | 215 | 44.9 | 32.6 | 0.143 |
| b03 | B_my_y_texan_std_k02 | maya1 | y_texan | std | 228.2 | 216 | 44.1 | 38.3 | 0.095 |
| b28 | B_ms_m_drawl_say_k05 | moss-voicegenerator | m_drawl | say | 182.3 | 182 | 51.5 | 26.3 | 0.273 |
| b14 | B_ms_m_drawl_std_k02 | moss-voicegenerator | m_drawl | std | 175.0 | 179 | 43.1 | 23.7 | 0.13 |
| b13 | B_ms_m_texas_say_k00 | moss-voicegenerator | m_texas | say | 208.6 | 197 | 55.3 | 56.9 | 0.143 |
| b21 | B_ms_m_texas_std_k03 | moss-voicegenerator | m_texas | std | 198.7 | 205 | 51.5 | 38.3 | 0.095 |
| b04 | B_vxrestyle_qa_med_say_k12 | voxcpm2 | restyle | say | - | 187 | 33.8 | 67.3 | 0.095 |
| b12 | B_vxrestyle_qa_short_std_k00 | voxcpm2 | restyle | std | - | 229 | 32.1 | 65.9 | 0.095 |
| b10 | B_vx_v_drawl_say_k04 | voxcpm2 | v_drawl | say | 178.5 | 190 | 30.4 | 27.8 | 0.13 |
| b00 | B_vx_v_drawl_std_k01 | voxcpm2 | v_drawl | std | 187.9 | 207 | 54.6 | 64.7 | 0.095 |
| b20 | B_vx_v_texas_say_k01 | voxcpm2 | v_texas | say | 165.1 | 174 | 30.4 | 53.0 | 0.13 |
| b26 | B_vx_v_texas_std_k03 | voxcpm2 | v_texas | std | 196.9 | 203 | 23.8 | 32.9 | 0.13 |

"max line WER" is over cloned lines 1-6, or over all 7 for re-style. Every line is intelligible; the worst single line is 0.27 (b28, line 3).

## What failed or was fixed along the way
- **MOSS install, first attempt:** a uv index-resolution error. Fixed as described above, and it cost about 1 min.
- **faster-whisper:** it could not find `libcublas.so.12` in qwen-env. Wrapper `qpy.sh` adds qwen-env's `nvidia/cublas` and `nvidia/cudnn` libs to `LD_LIBRARY_PATH`; nothing was installed into qwen-env.
- **Wrong PSOLA shift, caught before judging:** the first selection rule shifted one VoxCPM2 draw *up* 3.3 st, from 165 to 200 Hz. The rule now shifts only above-band draws, down to 205 Hz, or draws below 160 Hz up to 175. The audition was re-rendered from the unshifted draw. No final audition is PSOLA-shifted.
- **Clone jobs and `aud/meta.json`:** two clone jobs would have written the same file at once. Each Qwen clone job now writes its own `aud/meta_<model>.json`; this was fixed before it lost anything.

## Pod state left behind (nothing running)
- **New environments in `/root/tl/`:** `moss-env` 7.3 GB, `voxcpm-env` 7.7 GB, `maya-env` 6.5 GB, `acc-env` 0.2 GB (parselmouth and jiwer for measuring), plus the `MOSS-TTS` clone.
- **New weights in `/root/tl/hf`:** MOSS-VoiceGenerator and MOSS-Audio-Tokenizer, VoxCPM2, maya1 and snac_24khz.
- **Disk:** the `/` overlay is at 92 of 120 GB, 76 %. The uv cache at `/root/tl/uvcache` is now about 23 GB or more and could be pruned if space is needed.
- **Volume:** `/workspace/taylor/accent/` is 589 MB: scripts, logs, `mine/`, `aud/` and `pack/` (bake.txz and mine.txz). Nothing else on the pod or volume was touched.

## Suggested next step (not done here: costs Venice money)
- **Cheapest first step:** an accent-only pre-screen with gemini-3-5-flash, about $0.03 per call. It can run on the 30 auditions, or on L0 draws from `bake/mine/mine16`.
- **Full judge:** judge3.py on the shortlist, 6 calls or about $0.18 per audition, so about $5.40 for all 30.
- **If one model's native L0 clearly beats its cloned lines,** the Qwen clone is losing the accent. Then try lever D, the hybrid donor (ref_code from the drawl draw, speaker embedding from the timbre draw), or VoxCPM2's own cloning as the dataset engine.
