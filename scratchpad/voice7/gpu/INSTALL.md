# voice7 GPU step: pod, teachers and helper tools

Written 5 Dec 2026, 03:25 UTC.

## Result in short

- The pod is **30uguitjn0lb2h** ("taylor-voice-2"). It is new and it is RUNNING.
- The old pod 2xflndcnslwqgy could not start. Its host had no free GPU on all 8 tries (02:42 to 02:51 UTC). I did not change it. It stays EXITED.
- All four teachers install and work: Chatterbox (0.5B, Turbo and VC), VoxCPM2, Ming-3.0-tts-0.5B and ZONOS3-Mini.
- ZONOS3's fast CUDA server does not run on this GPU. Its plain-PyTorch reference generator does, in-process, at 0.3 s per second of audio. It takes every control.
- Higgs Audio v2 was not needed and was not installed (it was the reserve if two teachers failed).
- The helper venv works: faster-whisper large-v3 and turbo, ECAPA, WavLM-SV, Praat, pyworld, librosa, and the espeak wav2vec2 phoneme model.
- Every smoke line was cloned from **our own generated clip**, never a real person and never a built-in voice.
- Every teacher said the line correctly (Whisper WER 0 to 0.11).
- Pod time used by this step: about 35 min, about 1.6 USD.

## The pod

| Item | Value |
|---|---|
| Pod id | 30uguitjn0lb2h (in `voice7/POD.txt`) |
| GPU | NVIDIA RTX PRO 6000 Blackwell Server Edition, 96 GB, compute capability 12.0 (sm_120) |
| Cost | 2.69 USD per hour, SECURE cloud |
| Data centre | EUR-IS-1 |
| Volume | network volume pzgwdzite9 at /workspace (the same volume as 2xflndcnslwqgy) |
| Image | runpod/pytorch:2.1.0-cu1320-torch280-ubuntu2404, driver 595.112.07, CUDA 13.2 in the image |
| Container disk | 120 GB. 93 GB used now, 28 GB free |
| Started | 2026-12-05 02:51:21 UTC |

The exec call works on the new pod (`podio.py exec 30uguitjn0lb2h ...`).

## Files

On the pod (persist on the volume):

- `/workspace/taylor/voice7/inst/`: all install scripts, run wrapper, smoke tests.
- `/workspace/taylor/voice7/logs/`: one log per install and per smoke run.
- `/workspace/taylor/voice7/smoke/`: `ref_ours.wav` (the reference), `out/` (smoke audio), `res/` (one JSON per engine).

Local copies:

- Scripts: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/gpu/inst/`
- Smoke audio, results and logs: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/gpu/smoke/` (`smoke/out`, `smoke/res`, `logs`)

The venvs and model weights live on the container disk (`/root/tl`, HF cache `/root/tl/hf`). A stop wipes them.

## How to rebuild after a stop

```sh
P=$(cat /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/POD.txt)
python3 /home/user/kyoko-agent/taylor/voice_pod/podio.py exec $P "cd /workspace/taylor/voice7/inst && setsid nohup sh inst_base.sh > ../logs/inst_base.log 2>&1 < /dev/null &"
# after BASE-DONE (about 15 s): all installs in parallel, each with its own uv cache
python3 /home/user/kyoko-agent/taylor/voice_pod/podio.py exec $P 'cd /workspace/taylor/voice7/inst && for n in cbx vox ming z3 help cuda128; do setsid nohup sh inst_$n.sh > ../logs/inst_$n.log 2>&1 < /dev/null & done'
```

- Each install ends with `INSTALL-DONE` (`CUDA128-DONE` for the CUDA compiler).
- Measured times: Chatterbox, VoxCPM2, Ming and helper about 2 min each; ZONOS3 about 11 min.
- `inst_cuda128.sh` adds the CUDA 12.8 compiler. Only the ZONOS3 server needs it, and that server does not run on this GPU.
- `fix1.sh` was a one-off repair on this pod. Both repairs are now in `inst_help.sh` and `inst_ming.sh`.
- Run Python in a venv with `sh /workspace/taylor/voice7/inst/run7.sh <cbx|vox|ming|z3|help> script.py`. It sets HF_HOME and the cuDNN/cuBLAS path that faster-whisper needs.

## Teachers

Speed is for one line of 5 to 7 s, measured warm, one job at a time on the GPU. "RTF" is seconds of compute per second of audio. VRAM is the PyTorch peak inside the process.

| Teacher | Works? | VRAM peak | Seconds per line (RTF) | Load time | Rate | Licence (weights / code) |
|---|---|---|---|---|---|---|
| Chatterbox 0.5B (`ResembleAI/chatterbox` @5bb1f6e, chatterbox-tts 0.1.7) | Yes | 3.9 GB | 6.9 to 8.3 s (RTF 1.2 to 1.3) | 76 s, first time | 24 kHz | MIT / MIT. Perth watermark present (checked 1.0) |
| Chatterbox-Turbo 350M (`ResembleAI/chatterbox-turbo` @749d1c1) | Yes | 3.4 GB | 6.2 s (RTF 1.0) | 68 s | 24 kHz | MIT / MIT. Watermark 1.0 |
| ChatterboxVC (in chatterbox-tts, uses the `ResembleAI/chatterbox` weights) | Yes | 1.8 GB | 4.9 s (RTF 0.8) | 57 s | 24 kHz | MIT / MIT. Watermark 1.0 |
| VoxCPM2 (`openbmb/VoxCPM2` @7936080, voxcpm 2.0.3) | Yes | 5.7 GB | 2.6 to 2.9 s (RTF 0.5); the first call 4.9 s | 90 s | 48 kHz | Apache-2.0 / Apache-2.0 |
| Ming-3.0-tts-0.5B (`inclusionAI/Ming-3.0-tts-0.5B` @ffd36ab, GitHub @c88c023) | Yes, with a short prompt | 2.8 GB | 4.4 to 6.2 s (RTF 0.9); the first call 10.5 s | 1.4 s (+ warm-up on first call) | 44.1 kHz | MIT / MIT |
| ZONOS3-Mini (`Zyphra/ZONOS3-Mini`, GitHub @aaa1a98) | Yes, reference generator only | 7.3 GB | 1.9 to 3.8 s (RTF 0.3 to 0.7); the first call 37 s | 10 s | 44.1 kHz | Apache-2.0 / MIT |
| Higgs Audio v2 | Not installed (reserve, not needed) | | | | | Boson community licence (conditional) |

Speaker similarity of each smoke output to our reference clip (helper models; an install check, not a verdict):

| Output | ECAPA cosine | WavLM-SV cosine | WER |
|---|---|---|---|
| Chatterbox neutral (exag 0.5) | 0.79 | 0.97 | 0.06 |
| Chatterbox hot (exag 1.0) | 0.69 | 0.98 | 0 |
| Chatterbox-Turbo with [laugh] | 0.76 | 0.97 | 0.11 |
| ChatterboxVC (hot line into the ref timbre) | 0.74 | 0.97 | 0 |
| VoxCPM2 controllable clone (style note) | 0.47 | 0.90 | 0.06 |
| VoxCPM2 ultimate clone | 0.68 | 0.96 | 0.06 |
| VoxCPM2 design, no reference | -0.07 | 0.75 | 0 |
| Ming TTS clone | 0.72 | 0.98 | 0 |
| Ming TTS with [Laughter] | 0.62 | 0.97 | 0 |
| Ming EMOTION happy | 0.61 | 0.95 | 0 |
| Ming EMOTION angry | 0.50 | 0.91 | 0 |
| ZONOS3 reference clone | 0.64 to 0.66 | 0.96 to 0.98 | 0 |
| ZONOS3 reference + emotion controls | 0.26 | 0.94 | 0.06 |
| ZONOS3 embedding + controls, cfg 1.5 | 0.17 | 0.96 | 0 |

- ECAPA separates voices much more than WavLM-SV here. WavLM-SV gives 0.90+ to almost everything.
- Strong ZONOS3 controls move the speaker a lot (ECAPA 0.65 to 0.17-0.26). Lower doses will be needed to keep one voice.

## Exact calls that work

The reference in every test: `REF = /workspace/taylor/voice7/smoke/ref_ours.wav`. It is our own generated audio (the voice6 test master, a copy of the Kokoro "rwA" line 0 clip, 10.75 s, 24 kHz, sha256 40221f1f9fffd835...). The test line: "Ha! Ya did not! In front of his mama? Oh, that's the best thing I heard all week."

### Chatterbox 0.5B (venv `cbx`)

```python
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device='cuda')
wav = m.generate(text, audio_prompt_path=REF, exaggeration=1.0, cfg_weight=0.3, temperature=0.8)   # torch [1, n], m.sr = 24000
```

- Emotion controls: `exaggeration` (intensity; 0.5 neutral, 1.0+ hot) and `cfg_weight` (lower is slower and freer). The mood itself comes from the reference clip and the words.
- Speaker embedding access: `m.prepare_conditionals(REF, exaggeration=0.5)`, then `m.conds.t3.speaker_emb` (1 x 256, VoiceEncoder) and `m.conds.gen` = `embedding` (1 x 192, CAMPPlus x-vector used by the vocoder), `prompt_token` (1 x 250), `prompt_feat` (1 x 500 x 80). These can be edited or blended before `generate` (it reuses `m.conds` when `audio_prompt_path` is not given).
- Never call `generate` without our reference: the package's built-in conditioning is a recording of a person.

### Chatterbox-Turbo (venv `cbx`)

```python
from chatterbox.tts_turbo import ChatterboxTurboTTS
mt = ChatterboxTurboTTS.from_pretrained(device='cuda')       # worked without a hub token
wav = mt.generate("[laugh] Ha! Ya did not! ...", audio_prompt_path=REF)   # reference must be longer than 5 s
```

- Emotion controls: inline tags `[laugh] [chuckle] [sigh] [groan] [cough]`. It ignores exaggeration and cfg.

### ChatterboxVC, voice conversion (venv `cbx`)

```python
from chatterbox.vc import ChatterboxVC
vc = ChatterboxVC.from_pretrained('cuda')
wav = vc.generate(audio=source_wav, target_voice_path=target_wav)   # vc.sr = 24000
```

- Keeps the performance of `source_wav` and moves it into the timbre of `target_wav`. This is a ready tool for the "change the timbre" step.

### VoxCPM2 (venv `vox`)

```python
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate                                     # 48000
w = m.generate(text='(delighted and laughing as she talks, big pitch swings)' + line,
               reference_wav_path=REF, cfg_value=2.0, inference_timesteps=10)        # controllable clone
w = m.generate(text=line, prompt_wav_path=REF, prompt_text=REF_TEXT, reference_wav_path=REF,
               cfg_value=2.0, inference_timesteps=10)                               # ultimate clone
w = m.generate(text='(voice description)' + line, cfg_value=2.0, inference_timesteps=10)   # design, no reference
```

- Emotion controls: the style note in brackets (controllable clone), or the reference's own delivery (ultimate clone).
- Speaker access: `m.tts_model.build_prompt_cache(...)`, `merge_prompt_cache(...)`, `generate_with_prompt_cache(...)` exist (reference features, not a fixed-size embedding). Not yet tried.

### Ming-3.0-tts-0.5B (venv `ming`)

```python
import os, sys; sys.path.insert(0, '/root/tl/Ming-3.0-tts'); os.chdir('/root/tl/Ming-3.0-tts')
from ming_tts import MingTTS
m = MingTTS(open('/root/tl/ming_model_path').read().strip(), text_normalization=True)   # pynini installed
m.synthesize(task='TTS', language_id='English', text=line, prompt_wav_path=CUT, prompt_text=CUT_TEXT,
             use_spk_emb=True, output_path=out)                                  # zero-shot clone, 44.1 kHz file
m.synthesize(task='EMOTION', text=line, controls={'emotion': '高兴'}, prompt_wav_path=CUT,
             use_spk_emb=True, output_path=out)                                  # 高兴 happy, 愤怒 angry, 中性 neutral
```

- **Keep the TTS prompt short.** Our 10.75 s clip with its full words gave 0.3 s of audio, every time. The first 4.6 s with its words ("Heya. Yeah, that's yours right there. Napkins is already in the bag.") works. Use prompts of about 4 to 8 s.
- `cache_prompts=True` is the default: a repeat call with the same prompt is reused (fast, and a bad result repeats too).
- Emotion controls: task EMOTION (no prompt text), inline tags in TTS text (`[Laughter] [Sigh] [Dissatisfaction-hnn] [Breathing] [Uhm] ...`), FREEFORM `instruction=` (not with a reference), BASIC speed/pitch/volume.
- Speaker embedding access: `spk_emb_path=` takes a saved embedding (.pt). The model has `m.spkemb_extractor` (campplus.onnx) and `m._speaker_embeddings`.
- Default sampling is greedy (`temperature=0.0`); pass `temperature` for varied takes.

### ZONOS3-Mini (z3 venv, in-process reference generator)

```python
# run with: cd /root/tl/ZONOS3-Mini && FLA_TILELANG=0 ZONOS3_USE_TRAINING_SONIC_EXPERTS=0 .venv/bin/python script.py
import torch, base64
from zonos3.reference.lm import Zonos3LM
from zonos3.reference.synth import ReferenceAssets, synthesize
from zonos3.utils import release
from zonos3.models.text_extra import TextExtraRows
dev, dt = torch.device('cuda'), torch.bfloat16
lm = Zonos3LM.load(release.RELEASE_LM, device=dev, dtype=dt)
assets = ReferenceAssets.load(steer_bundle='assets/steering/studio_bundle_mect60k_x10.json', accent_adapters=None, laci_heads={})
assets.grow(lm); lm.append_text_rows(TextExtraRows.load(release.RELEASE_TEXT_ROWS))
req = {'text': line, 'language': 'en_us', 'seed': 7,
       'speaker_audio_base64': base64.b64encode(open(REF, 'rb').read()).decode(),
       'controls': {'emotions.happy': 2.5, 'mood.arousal': 2.0, 'expressive.expressive': 4.0, 'delivery.conversational': 2.0}}
res = synthesize(lm, req, assets=assets, device=dev, dtype=dt)    # res.pcm float32 at 44100 Hz, res.seed
```

- The request is the server's `/v2/generate` body. Everything in it works here: `controls`, `control_spans`, `speaker_mode: 'embedding'`, `controls_cfg_scale`, `speaker_embedding_base64` (.npy, 192-d), `speaker_blend_embedding_id_a/_b` with `speaker_blend_t` (slerp), seeds and sampling.
- Hidden-space controls (`emotions.*`, `mood.*`, `expressive.*`, `delivery.*`) work in reference mode. Raw controls (`pitch.pitch_range`, `identity.*`, `texture.*`) need `speaker_mode: 'embedding'`.
- Control sets in the bundle: identity, pitch, accents_en, accents_l1, mandarin, mandarin_hidden, texture, room, delivery, expressive, disfluency, mood, emotions, emphasis_nv_nodur. Emotions include happy, angry, sad, serene, content, ecstatic, interested, proud, relieved, cute and more.
- Speaker embedding: 192-d MECT (`lm.speaker_projection`; helpers `synth._speaker_embedding`, `synth.load_embedding_vector`, `synth.slerp`).
- The first call takes about 37 s (warm-up). Then 2 to 4 s per line.
- **Why not the server:** `serve.sh` fails on sm_120. Its default attention (FlashAttention-3 from sgl-kernel) has no sm_120 kernels ("no kernel image is available"). FlashInfer prefill stops with "Invalid configuration: NUM_MMA_D_QK=2" (ZONOS3's head size is 32). `z3_serve.sh` and `smoke_z3.py` are kept for a Hopper GPU (H100/H200).

## Helper venv (`help`)

| Tool | Works? | Call | Note |
|---|---|---|---|
| faster-whisper large-v3 (`Systran/faster-whisper-large-v3`) | Yes | `WhisperModel('large-v3', device='cuda', compute_type='float16').transcribe(wav, language='en', beam_size=5)` | WER 0.06 on the reference; 0.7 s per 11 s clip. Needs `av<16` |
| faster-whisper large-v3-turbo (`deepdml/faster-whisper-large-v3-turbo-ct2`) | Yes | `WhisperModel(<snapshot path>, ...)` | 0.2 s per clip, same WER |
| speechbrain ECAPA (`speechbrain/spkrec-ecapa-voxceleb`, speechbrain 1.0.3) | Yes | `EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb', savedir='/root/tl/hf/sb_ecapa', run_opts={'device':'cuda'}).encode_batch(wav16k[None])` | 192-d |
| WavLM-SV (`microsoft/wavlm-base-plus-sv`, transformers 4.57.6) | Yes | `WavLMForXVector.from_pretrained(...)(**AutoFeatureExtractor.from_pretrained(...)(wav16k, sampling_rate=16000, return_tensors='pt')).embeddings` | 512-d. Fails on clips under about 0.5 s |
| praat-parselmouth 0.4.7 | Yes | `parselmouth.Sound(f).to_pitch(...)` | reference median F0 194 Hz |
| pyworld 0.3.5 | Yes | `harvest`, `cheaptrick`, `d4c`, `synthesize` | arrays must be C-contiguous; a +1 st, 5 % envelope-stretch resynthesis was written (`out/world_shift.wav`) |
| espeak wav2vec2 phoneme CTC (`facebook/wav2vec2-lv-60-espeak-cv-ft`) | Yes | `Wav2Vec2ForCTC` + `Wav2Vec2Processor`, `batch_decode(logits.argmax(-1))` | Gives IPA phones; `phonemizer` + espeak-ng give the expected phones |
| librosa 1.0.1, soundfile, jiwer, pyloudnorm, scipy, pandas | Yes | | |

## Licences

| Component | Licence | Outputs usable to train her phone voice? |
|---|---|---|
| Chatterbox 0.5B, Turbo, VC | MIT (weights and code) | Yes. Keep the Perth watermark (it is in every output) |
| VoxCPM2 | Apache-2.0 | Yes |
| Ming-3.0-tts-0.5B | MIT (weights and code) | Yes. Do not use its built-in voices |
| ZONOS3-Mini | Weights Apache-2.0, code MIT | Yes. Flag from the plan: some steering sets were fitted on EARS / Expresso (CC BY-NC 4.0). The manifests on the pod do not list corpora, so this is not cleared here. Do not use its default voices |
| faster-whisper, Whisper weights | MIT | Measurement only |
| speechbrain ECAPA | Apache-2.0 | Measurement only |
| WavLM-base-plus-SV | No licence tag on its model card | Measurement only |
| wav2vec2-lv-60-espeak-cv-ft | Apache-2.0 | Measurement only |
| espeak-ng, phonemizer, Praat (parselmouth) | GPL-3.0 | Measurement only, never in any output |
| pyworld (WORLD) | MIT (WORLD: modified BSD) | Can be used for timbre change |

Not used: IndexTTS2/2.5, Fish S1/S2, F5 (licences forbid it). Higgs v2 was not installed.

## Things the next steps should know

- The pod is RUNNING and idle (GPU 0 MiB used). Nothing runs in the background.
- Disk: 28 GB free on `/`. Put big outputs on `/workspace`.
- Load times are long on first use (Chatterbox 76 s, VoxCPM2 90 s). Keep one process per engine for a batch.
- The CUDA compiler 12.8 is installed at `/usr/local/cuda-12.8`. It is only needed for the ZONOS3 server.
- Source finders may use `/workspace/taylor/voice7/dl` for downloads only.
