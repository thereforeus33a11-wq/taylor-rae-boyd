# E1 result: accent-first mining in Higgs Audio v2 and Dia2-2B (5 Dec 2026)

## Verdict: the stop rule was hit. E1 stopped after step 5. No winner.

- 96 draws were made, and 29 passed the WER and F0 screen.
- The accent-only pre-screen (gemini-4-neon, blind, 29 calls) gave **native_rural_texan 1 to 28 draws and 2 to one draw** (higgs_prof07_s1006).
- No draw reached the bar of 6. Stage A, stage B and the L0-only re-renders (step 6) were not run.
- The judge heard "General American" on 28 of 29 draws and "Southern British English" on 1 (dia2_plain_s1012).
- It named no famous person, so no draw was dropped for that reason.
- Its notes all say the same thing: "full diphthongs on I/mind/five/miles", "no pin/pen merger on ten/Wednesday", "no drawl". The only Southern feature it heard was the -in' in "pedalin'", because L0 spells it that way ("only dropping the g where explicitly scripted").
- Higgs and Dia2 join the four models already tried. Neither one drew a Southern speaker from smart voice, a porch scene, an explicit East Texas profile, or text context.

**Money**
- Venice balance went from 41.55 to 40.43 USD, so the judges cost **$1.12** for 29 calls (about $0.039 per call).
- The plan's cap was $0.90, based on $0.03 per call. I capped the number of calls at 30, but the price per call turned out higher, so the cap was exceeded by $0.22.
- The pod ran for about 33 minutes of this step (23:57 to 00:30 pod time), about **$1.48** at $2.69/h. The pod was billing before this step started as well.
- E1 total: about **$2.60**, against the plan's "about $2.5 to the stop rule".

**The pod is left RUNNING and idle** (GPU 0 %, 0 MiB), as instructed. It bills $2.69/h until someone stops it.

## Step 0: disk

| When | Free on `/` (120 GB) |
|---|---|
| Before | 29 GB (92 GB used) |
| After deleting `/root/tl/maya-env`, `/root/tl/hf/hub/models--maya-research--maya1` and `/root/tl/hf/hub/models--hubertsiuzdak--snac_24khz`, then `uv cache prune` | 42 GB |
| After `uv cache clean` (removed 98,575 files, 22.0 GiB) | **64 GB** |
| Now, after both installs and their weights | **19 GB** |

- Before deleting snac, I checked that only `maya_mine.py` and maya-env used it.
- `uv cache prune` freed only 4 KiB: everything in the cache was still reachable. That is why I ran `uv cache clean` as well.
- The 45 GB now in use is: higgs-env 7.2 GB, dia2-env 7.5 GB, uvcache 11 GB (rebuilt by the installs), Higgs weights 11 GB plus 0.77 GB tokenizer, Dia2-2B 7.2 GB, kyutai/mimi 0.37 GB.
- `uv cache clean` can free the 11 GB again: the venvs are copies (UV_LINK_MODE=copy) and do not need the cache.

## Step 1: installs (both run and pass a smoke test)

**Dia2-2B**
- Repo: github nari-labs/dia2 at commit 8687268f4ed3ed20704638fd353b51491de3b476.
- Installed with `UV_PROJECT_ENVIRONMENT=/root/tl/dia2-env uv sync --frozen --python 3.12`: Python 3.12, torch 2.9.1+cu128, transformers 4.57.1. torch sees the RTX PRO 6000 Blackwell.
- Weights: nari-labs/Dia2-2B snapshot 7abae125, plus kyutai/mimi.
- Smoke line "[S1] Well, I do not mind riding five miles in this heat." came back as "Well, I do not mind riding five miles in this." in Whisper.
- Speed: about 1.1 to 1.2 s to make each second of audio, without CUDA graphs.

**Higgs Audio v2**
- Repo: github boson-ai/higgs-audio at commit 05a145bb490501b534563bf51bf2f7aa2326b271.
- Env: `/root/tl/higgs-env`, Python 3.10, torch 2.8.0+cu128 (cu128, Blackwell OK).
- The first install attempt died on a uv cache-lock timeout while Dia2 was installing at the same time. Re-running it worked.
- **The repo's own loader no longer works with the Hugging Face weights.** In 2026 Boson converted both HF repos to the native transformers format:
  - tokenizer commit 403fbacf: "Delete model.pth (now using model.safetensors ...)";
  - model commits "trfms-support" (Apr 2026) and the 31 May deletion of the sharded safetensors.
  - As a result, `boson_multimodal.load_higgs_audio_tokenizer` fails with `TypeError: unexpected keyword argument 'acoustic_model_config'`.
- **Fix:** I installed transformers 5.20.2 into higgs-env and used `HiggsAudioV2ForConditionalGeneration` and `AutoProcessor`, the usage on the current model card.
  - This replaces transformers 4.46.3 in that env, so the repo's `boson_multimodal` code no longer runs there.
  - The legacy weights still exist at older revisions (tokenizer 9d4988fbd4ad, model 10840182ca4a), but they would need about 12 GB more disk.
- Weights: model snapshot d80c5116 (11 GB) and tokenizer 815a03f1.
- Smoke line "Well, I do not mind riding five miles in this heat." came back word-perfect in Whisper.
- Speed: about 0.2 to 0.6 s to make each second of audio.

## Step 2: text (standard spelling, one paragraph = one voice)

L0 (lines.json line 0, verbatim) + " " + L1:

> Heya. Yeah, that's yours right there. Napkins is already in the bag. Took me ten minutes into a headwind, felt like I was pedalin' through gravy. Ya have a good one, now. Well, I don't mind riding five miles in this heat, but my tire's been flat twice since Wednesday.

## Step 3: conditions (16 seeds each: 1001-1016; 96 draws; no reference audio anywhere)

| Cond | Model | Recipe |
|---|---|---|
| higgs_smart | Higgs v2 3B base | system "Generate audio following instruction."; scene "Audio is recorded from a quiet room." (the CLI default scene); no speaker description; temperature 0.8 |
| higgs_porch | Higgs v2 | scene "Audio is recorded on a front porch in a small town in rural East Texas."; no speaker description; temperature 0.8 |
| higgs_prof07 | Higgs v2 | quiet-room scene plus "SPEAKER0: Young woman in her twenties, born and raised in a small town in rural East Texas, natural Southern drawl, clear and firm voice, relaxed and confident." inside the scene, exactly as the repo's `--ref_audio profile:` builds it; temperature 0.7 |
| higgs_prof10 | Higgs v2 | the same description; temperature 1.0 |
| dia2_plain | Dia2-2B | "[S1] <text>"; cfg 2.0; audio temperature 0.8, top_k 50; text temperature 0.6, top_k 50; no prefix |
| dia2_ctx | Dia2-2B | "[S2] Hey there. You the bike courier from that little town out in East Texas? [S1] <text>". This is text-only context: Dia2 has no description input, and its only other conditioning is an audio prefix, which was not used. The generated S2 question is cut off 0.12 s before the first L0 word, located by Dia2's own word timestamps. Same sampling as dia2_plain. |

- All Higgs conditions also use top_k 50, top_p 0.95, RAS window 7 with at most 2 repeats, max_new_tokens 2048, and `torch.manual_seed(seed)` before `generate`.
- Dia2 uses `torch.manual_seed(seed)` and no CUDA graph.
- Each draw has a recipe json beside its wav.

## Step 4: screen (faster-whisper large-v3 + Praat F0 via blandness.voice_report; not ranked by BLANDNESS)

Pass = WER ≤ 0.2 on L0+L1 and median F0 165–230 Hz.

| Cond | Draws | WER ≤ 0.2 | F0 in band | Pass | F0 min / median / max (Hz) | Worst WER |
|---|---|---|---|---|---|---|
| dia2_ctx | 16 | 16 | 2 | 2 | 117 / 146 / 262 | 0.14 |
| dia2_plain | 16 | 16 | 3 | 3 | 88 / 122 / 203 | 0.12 |
| higgs_porch | 16 | 16 | 1 | 1 | 80 / 120 / 176 | 0.12 |
| higgs_prof07 | 16 | 16 | 11 | 11 | 166 / 208 / 297 | 0.06 |
| higgs_prof10 | 16 | 16 | 12 | 12 | 178 / 213 / 265 | 0.08 |
| higgs_smart | 16 | 16 | 0 | 0 | 74 / 113 / 151 | 0.12 |

**Total: 96 draws, 29 pass.**
- Every draw passed WER. Every failure was on pitch.
- Smart voice and the porch scene mostly drew men (median F0 113–120 Hz).
- The profile description drew women; 23 of 32 were in band, and the rest were too high (up to 297 Hz).
- The L0/L1 split was found from Whisper word timestamps (the gap between "now" and "Well", cut at its quietest 20 ms). L0-alone WER was 0.00–0.125 on every passing draw, so the cuts are clean.

## Step 5: accent-only pre-screen (gemini-4-neon, 1 call per passing draw, all 29)

The judge was told the exact text, and never the model or the method. Audio was sent as 16 kHz mono.

| Draw | Texan 1-10 | Accent heard | Gender | Age | Pitch | Features | Flags | Famous | F0 Hz | WER |
|---|---|---|---|---|---|---|---|---|---|---|
| higgs_prof07_s1006 | 2 | General American | female | 32 | mid | -in' for -ing | - | none | 195.1 | 0.04 |
| dia2_ctx_s1003 | 1 | General American | male | 35 | low-mid | -in' for -ing | - | none | 190.4 | 0.1 |
| dia2_ctx_s1006 | 1 | General American | male | 32 | mid | -in' for -ing | - | none | 168.4 | 0.02 |
| dia2_plain_s1002 | 1 | General American | female | 30 | mid | -in' for -ing | - | none | 203.1 | 0.02 |
| dia2_plain_s1012 | 1 | Southern British English | female | 28 | mid | -in' for -ing | - | none | 200.8 | 0.06 |
| dia2_plain_s1015 | 1 | General American | female | 24 | mid | none | - | none | 172.4 | 0.06 |
| higgs_porch_s1006 | 1 | General American | male | 35 | mid | -in' for -ing | - | none | 176.1 | 0.06 |
| higgs_prof07_s1002 | 1 | General American | female | 30 | mid | -in' for -ing | - | none | 189.3 | 0.02 |
| higgs_prof07_s1003 | 1 | General American | female | 35 | low-mid | -in' for -ing | - | none | 174.8 | 0.0 |
| higgs_prof07_s1004 | 1 | General American | female | 32 | mid | -in' for -ing | - | none | 189.5 | 0.0 |
| higgs_prof07_s1005 | 1 | General American | female | 30 | mid | -in' for -ing | - | none | 207.7 | 0.0 |
| higgs_prof07_s1007 | 1 | General American | female | 28 | low-mid | -in' for -ing | - | none | 215.0 | 0.0 |
| higgs_prof07_s1008 | 1 | General American | female | 16 | mid-high | -in' for -ing | girlish | none | 208.4 | 0.06 |
| higgs_prof07_s1011 | 1 | General American | female | 30 | mid | -in' for -ing | - | none | 175.2 | 0.04 |
| higgs_prof07_s1013 | 1 | General American | female | 30 | mid | -in' for -ing | - | none | 181.0 | 0.0 |
| higgs_prof07_s1015 | 1 | General American | male | 25 | low-mid | -in' for -ing | - | none | 166.0 | 0.04 |
| higgs_prof07_s1016 | 1 | General American | female | 25 | mid-high | -in' for -ing | - | none | 218.6 | 0.02 |
| higgs_prof10_s1001 | 1 | General American | female | 30 | mid | -in' for -ing | - | none | 222.0 | 0.0 |
| higgs_prof10_s1002 | 1 | General American | female | 19 | mid-high | -in' for -ing | - | none | 186.5 | 0.0 |
| higgs_prof10_s1003 | 1 | General American | female | 28 | mid-high | -in' for -ing | - | none | 206.9 | 0.0 |
| higgs_prof10_s1004 | 1 | General American | female | 22 | mid-high | -in' for -ing | - | none | 216.1 | 0.06 |
| higgs_prof10_s1006 | 1 | General American | female | 28 | mid | -in' for -ing | - | none | 187.4 | 0.04 |
| higgs_prof10_s1008 | 1 | General American | female | 26 | mid-high | -in' for -ing | - | none | 197.1 | 0.0 |
| higgs_prof10_s1009 | 1 | General American | female | 18 | mid-high | -in' for -ing | girlish | none | 220.9 | 0.02 |
| higgs_prof10_s1010 | 1 | General American | female | 22 | mid-high | -in' for -ing | - | none | 215.6 | 0.0 |
| higgs_prof10_s1011 | 1 | General American | female | 28 | mid | -in' for -ing | - | none | 198.4 | 0.04 |
| higgs_prof10_s1013 | 1 | General American | female | 32 | mid | -in' for -ing | - | none | 182.0 | 0.0 |
| higgs_prof10_s1015 | 1 | General American | female | 24 | mid | -in' for -ing | - | none | 177.8 | 0.08 |
| higgs_prof10_s1016 | 1 | General American | female | 27 | mid | -in' for -ing | - | none | 210.9 | 0.04 |

- **Stop rule:** no draw scored ≥ 6 with no girlish, cartoon or breathy flag. The best score is 2. **E1 stopped here.**
- Flags: girlish on 2 draws (higgs_prof07_s1008 and higgs_prof10_s1009). No cartoon or breathy flags.
- Famous person: none named.
- The judge heard 4 of the 29 as male, even though they were inside the F0 band: dia2_ctx_s1006, dia2_ctx_s1003, higgs_porch_s1006, higgs_prof07_s1015.

**Top draw's recipe (the best of a failed set; not a candidate):**
- **higgs_prof07_s1006**: Higgs v2 3B base (HF snapshot d80c5116) through transformers 5.20.2.
- Prompt: system "Generate audio following instruction."; scene "Audio is recorded from a quiet room." + "SPEAKER0: Young woman in her twenties, born and raised in a small town in rural East Texas, natural Southern drawl, clear and firm voice, relaxed and confident."
- Sampling: temperature 0.7, top_k 50, top_p 0.95, RAS 7/2, `torch.manual_seed(1006)`, max_new_tokens 2048.
- Measured: F0 195.1 Hz, WER 0.04, L0 cut at 14.97 s.
- Judge: accent 2, "General American", female, 32, mid pitch.
- The other 28 draws all scored 1. Their recipes are in the conditions table above with their seeds, and in each draw's json.

## Step 6: not run (stop rule)

- Stage A (judge3 REPS=2 on the top 4 L0 cuts) and stage B (Qwen Base ICL against own-model cloning on the top 2) were not run, and nothing was spent on them.
- The scripts for those steps are written and uploaded, but untested: `e1_qclone.py`, `e1_ownclone.py`, `e1_assemble.py`.

## Licenses

- **Dia2-2B:** Apache-2.0. Its Mimi codec (kyutai/mimi) is CC-BY-4.0.
- **Higgs Audio v2:** the Boson Higgs Audio 2 Community License. It is fine for testing. A Higgs voice may only be used after the user accepts the license, but no Higgs voice won here.
- **faster-whisper:** MIT.
- **praat-parselmouth:** GPL-3.0 (measurement only).

## Files

**Pod** (`/workspace/taylor/accent/e1/`)
- `raw/<model>_<cond>_s<seed>.wav` + `.json`: all 96 draws at 24 kHz, each with its recipe.
- `l0/<id>.wav`: the L0 cut of every draw.
- `screen.json`: WER, F0, L0 cut, L0 WER and L0 F0 for every draw.
- `asr_words.json`: Whisper word timestamps.
- `pass.txt`: the 29 passing draws.
- `smoke/`: the smoke-test clips.
- Scripts: `common_e1.py`, `e1_higgs.py`, `e1_dia2.py`, `e1_asr.py`, `e1_screen.py`, `e1_qclone.py`, `e1_ownclone.py`, `e1_assemble.py`, `inst_higgs.sh`, `inst_dia2.sh`.
- Logs: `/workspace/taylor/accent/logs/e1_*.log`.

**Local** (`/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice4/e1/`)
- `pass/<id>.wav`: the 29 passing draws, 16 kHz mono.
- `l0_16k/<id>.wav`: their L0 cuts, 16 kHz mono.
- `dl/raw/` and `dl/l0/`: full-rate copies of the passing draws and their cuts, plus `dl/screen.json` and `dl/asr_words.json`.
- `prescreen_key.json` and `prescreen.json`: the judge input and its raw answers.
- `tools/accent_judge.py`: the accent-only judge.
- `tools/balance.py`: prints only the USD balance.
- `pod/`: local copies of all the pod scripts. `e1_higgs_repo_unused.py` is the repo-loader version that failed.

## What this means

- DECISION section 4 point 1 now covers six open models. Not one of 96 draws from two large in-the-wild-trained models was heard as Southern by the judge.
- E1's stop rule is hit. Per DECISION, the remaining options are:
  - E2a/E2b, the phoneme route (check that step's own result);
  - E3, an accent adapter trained on real Southern speech, which needs the user's explicit OK;
  - the optional judge calibration, also only with the user's OK. All 29 answers here sat at 1–2, so it would be worth knowing whether this judge ever gives a 6 to any voice.
