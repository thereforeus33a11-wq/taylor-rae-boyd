# Taylor's trained voice (pod run)

Goal: her own voice, with the East Texas drawl Kokoro can't do, small enough to run on the phone.
No real person's voice is used anywhere: it's designed from a written description.

| Step | Script | Time on one RTX PRO 6000 (estimate) |
|---|---|---|
| Setup (Qwen3-TTS, faster-whisper, Piper 1.8) | `setup.sh` | ~20 min |
| Audition 18 designed voices | `design.py` | ~5 min |
| Blind listening judges pick one (off the pod) | judge.py | ~5 min |
| Speak 3,638 lines in that voice, ASR-check each | `dataset.py <id>` | ~1-1.5 h |
| Train Piper medium, 600 epochs | `train.sh` | ~2-3 h |
| Export for the phone (sherpa-onnx, int8) + test | `export.sh` | ~5 min |

About 4-5 hours at $2.69/h ≈ $11-14. Files live under `/workspace/taylor` only.

Licenses: Qwen3-TTS Apache-2.0 (its output is ours), Piper GPL-3.0 (the trainer; the voice model is ours),
hifi_tts_92 base CC BY 4.0, Tatoeba lines CC BY 2.0 FR, faster-whisper MIT.

## How it reaches the phone
- The phone speaks her trained voice with `live/js/piper.js` inside the existing speech worker, using the
  espeak-ng phonemizer and ONNX Runtime already in `vendor/kokoro/kokoro.web.js`: no extra engine to download.
- Training is fed the phone's own phoneme ids (`phone_ids.tsv`, made by that same phonemizer, every symbol
  checked present in Piper's map), so the model hears exactly what the phone will send it. Piper's own espeak
  is a newer version and disagreed on 22% of lines ("ɔːɹ" vs "oːɹ" and similar), which this avoids.
- Tested in Chromium with a public Piper voice: 0.17-0.48x real time on a slow 4-core box (Kokoro: 2.5x),
  and speech recognition heard the exact sentence back.
- To install: put `taylor.onnx` and `taylor.onnx.json` (from `out/phone/`) in `live/vendor/voice/`. The app
  switches to her own voice by itself; without them it stays on Kokoro.

## v2: her moods (expressive dataset, one voice, six mood speakers)
The v1 files stay as they were (`dataset_v1.py`, `train_v1.sh`, `export_v1.sh`, `taylor_lines.tsv`, `phone_ids.tsv`).

| Step | Script | Estimate |
|---|---|---|
| Extra install: WavLM speaker verification, parselmouth, sherpa-onnx pin | `setup_moods.sh` (after setup.sh) | ~3 min |
| Upload: dataset.py, moodvoice.py, blandness.py, mood_test.py, mood_check.py, train.sh, export.sh, taylor_lines_v2.tsv, phone_ids_v2.tsv, test_lines_v2.tsv, test_ids_v2.tsv | to `/workspace/taylor/scripts` | |
| Mood references (same voice, speaker-checked) + 3,602 lines, 2 takes each, Whisper + voice + prosody gates | `dataset.py <design id> [ref line]` | ~2-3 h |
| Train, moods as speakers (sunny = 0), warm start from hifi_tts_92 | `train.sh` (`MOODS=0` single speaker, `GIN`, `EPOCHS`, `RESUME`) | ~2.5-3.5 h |
| Export, per-mood runtime settings by Whisper + meter | `export.sh` | ~15 min |

Lines: `taylor_lines_v2.tsv` (id, mood, text). Phone ids: `node ids_v2.mjs <voice cfg> taylor_lines_v2.tsv phone_ids_v2.tsv`
(her spelling normalizer `phone_norm.mjs` + the phone's phonemizer). The phone needs the same normalizer and the mood
selection before it can use the v2 voice properly: see `runtime_mood_patch.md` (in the job's scratch folder, to apply later).
