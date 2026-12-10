# Taylor's trained voice (pod run)

Goal: her own voice, with the East Texas drawl Kokoro can't do, small enough to run on the phone, and alive rather than
flat: sunny, settled, quick-timed, never anxious or sad. No real person's voice is used anywhere: every voice is drawn
from a written description.

## Status (4 Dec 2026, late)
- `setup.sh` has run on pod `2xflndcnslwqgy` (Qwen3-TTS, faster-whisper, Piper 1.8 at piper1-gpl 46c3c71, the
  hifi_tts_92 base). `setup_moods.sh` has NOT run yet; the v2 scripts below are not on the pod yet (its
  `scripts/` still holds the v1 `dataset.py`, `train.sh`, `export.sh`).
- Round 1 (`design.py`, 8 long descriptions x 3 seeds) ran and is superseded: the reference line came out at
  230-397 Hz (her band is ~165-215 Hz) and the blind judges heard General American or a cartoon twang.
- The accent bake-off (another job, `/workspace/taylor/accent`) judged 30 auditions from Qwen VoiceDesign, MOSS,
  VoxCPM2 and Maya1 blind with `judge3.py`: pitch is solved (29 of 30 inside 165-229 Hz with short "low-mid pitch"
  wording) but NOTHING is eligible. Best total 2.36; accent 2.0-3.3 everywhere; "bland-flat" on 29 and
  "narrator-or-assistant" on 25; slow reads heard as breathy/sultry. So the next step is casting round 2
  (`design2.py`), with a stop rule before the long steps.

## Steps

| # | Step | Script (run on the pod through `qpy.sh` unless noted) | Time | Pod cost at $2.69/h |
|---|---|---|---|---|
| 0 | Upload the files below | `podio.py up` (from here) | ~5 min | |
| 1 | Extra install + checks (WavLM-SV, parselmouth, sherpa-onnx pin, compile, Whisper GPU libs) | `bash setup_moods.sh` | ~3 min | $0.15 |
| 2 | Casting A: 36 descriptions speak the reference line (standard spelling), then 24 more speak it respelled | `design2.py`, then `TEXT=say TAKES=2 design2.py` | ~10 min | $0.45 |
| 3 | Judge the shortlist blind (off the pod), one line each | `voicepick/judge3.py` | ~10 min | $0.45 idle; ~$1-2 Venice |
| 4 | Casting B: the best 3-4 cloned into six mood lines, exactly as the dataset will make them | `clone_audition.py <ids>` | ~5 min | $0.25 |
| 5 | Judge them blind (off the pod), seven lines each; WINNER or NO WINNER | `judge3.py` | ~10 min | $0.45 idle; ~$0.75 Venice |
| 6 | Mood references only, then judge `all_refs.wav` + `preview/preview.wav` and listen | `REFS_ONLY=1 dataset.py <id>` | ~15 min + ~10 | $1.10; ~$0.40 Venice |
| 7 | Dataset: 3,547 lines, 2 takes each, Whisper + voice + liveliness + register gates | `dataset.py <id>` | ~2-3 h | $5.40-8.10 |
| 8 | Train Piper medium, 7 mood speakers (sunny = 0, plain = 6), warm start hifi_tts_92 | `bash train.sh` (piper-env) | ~2.5-3.5 h | $6.70-9.40 |
| 9 | Export ONNX, tune each mood's runtime settings, test | `bash export.sh` | ~15 min | $0.70 |

Casting (steps 0-6, up to the go/no-go) is about 1.3 h with the judging waits: ~$3.50 of pod time plus ~$2-3 of
judge calls. The whole run is about 6.5-8 h: ~$17-22 of pod time plus ~$3 of judge calls. Idle time between steps
bills too, so judge promptly or stop the pod (a new pod needs `setup.sh` + `setup_moods.sh` again).

**Stop rule.** Steps 7-9 cost ~$13-18 and 5-7 h. Go only when step 5 prints `WINNER` (average accent, personality and
age each >= 5 from the blind judges) and step 6's references and preview sound like one sunny East Texas woman in six
moods. If step 3 or 5 prints `NO WINNER`, stop and take the numbers back to the lead (see VOICE_PLAN.md).

## Files to upload (to `/workspace/taylor/scripts`)
`qpy.sh setup_moods.sh design2.py clone_audition.py import_voice.py dataset.py moodvoice.py blandness.py mood_test.py
mood_check.py train.sh export.sh taylor_lines_v2.tsv phone_ids_v2.tsv test_lines_v2.tsv test_ids_v2.tsv`
(`sherpa_meta.py`, `phone_test.py`, `test_lines.txt` are already there.) The new `dataset.py`, `train.sh` and
`export.sh` replace the v1 copies on the pod; v1 stays here as `dataset_v1.py`, `train_v1.sh`, `export_v1.sh`.

## Scripts
- `qpy.sh`: qwen-env Python with qwen-env's cuBLAS 12 / cuDNN 9 on the loader path (faster-whisper needs them; the
  bake-off hit "libcublas.so.12 not found"). Runs in `scripts/`. Every v2 Python step on the pod goes through it.
- `design2.py` (stage A): short attribute descriptions (female, 21, low-pitched alto, rural East Texas; 3 accent
  wordings x 4 pace styles x 3 takes), positive wording only, one line each. Writes `out/design2/`: `<id>_l0.wav`,
  `design.json`, `lines.json`, `meter.json` (pitch, liveliness, Whisper), `shortlist.txt` (WER <= 0.10 and median
  pitch 160-235 Hz, nearest 190 Hz first). `TEXT=say` speaks the respelled line (Ah, tin): its exact text is kept as
  the clone transcript, the standard spelling for the judges. `ACCENTS`, `STYLES`, `TAKES`, `EXTRA` run subsets or
  other wordings. Resumable.
- `clone_audition.py` (stage B): Qwen3-TTS Base clones each id's reference into six mood lines (2 takes, best kept),
  in standard spelling, the dataset's own call. Writes `out/design2/b/` and prints each clone's similarity, pitch
  drift and WER.
- `import_voice.py`: brings a bake-off reference draw (`accent/aud`) in as a stage-A clip, for `clone_audition.py`.
  Not needed now (the bake-off had no winner).
- `dataset.py <id>`: mood references in the same voice (WavLM-SV checked, thresholds calibrated on the voice's own
  clones), then every line in its mood, with gates for Whisper, same voice, liveliness and register (a take more than
  2 st above its mood's reference is dropped). `REFS_ONLY=1` stops after the references. Out: `out/ds2/`.
- `train.sh` / `export.sh`: as before, now 7 speakers (plain = 6, the textbook coverage lines from sunny's
  reference, never selected on the phone). `export.sh` writes runtime settings for the 6 runtime moods only.

Lines: `taylor_lines_v2.tsv` (id, mood, text), 3,547 lines: sunny 896, tease 456, bright 450, flare 400, firm 350,
sleepy 400, plain 595. Phone ids: `node ids_v2.mjs default_cfg.json taylor_lines_v2.tsv phone_ids_v2.tsv` (her
spelling normalizer `phone_norm.mjs` + the phone's phonemizer). The phone needs the same normalizer and the mood
selection before it can use the v2 voice: see `runtime_mood_patch.md` in the job's scratch folder.

## Pod commands (from this folder; `exec` is capped at 25 s, so long steps run detached with a log)
```
P=2xflndcnslwqgy; R=/workspace/taylor
for f in qpy.sh setup_moods.sh design2.py clone_audition.py import_voice.py dataset.py moodvoice.py blandness.py \
         mood_test.py mood_check.py train.sh export.sh taylor_lines_v2.tsv phone_ids_v2.tsv test_lines_v2.tsv test_ids_v2.tsv
do python3 podio.py up $P $f $R/scripts/$f; done
python3 podio.py exec $P 'mkdir -p /workspace/taylor/logs; cd /workspace/taylor/scripts; setsid nohup bash setup_moods.sh > ../logs/setup_moods.log 2>&1 < /dev/null &'
python3 podio.py exec $P 'tail -3 /workspace/taylor/logs/setup_moods.log'          # wait for MOODS-SETUP-DONE
python3 podio.py exec $P 'cd /workspace/taylor/scripts; setsid nohup sh -c "sh qpy.sh design2.py && TEXT=say TAKES=2 sh qpy.sh design2.py" > ../logs/design2.log 2>&1 < /dev/null &'
python3 podio.py exec $P 'grep -E "^(accent|style):|shortlist|DONE|Error" /workspace/taylor/logs/design2.log'
```
Long steps the same way: `sh qpy.sh clone_audition.py <ids>`, `REFS_ONLY=1 sh qpy.sh dataset.py <id>`,
`sh qpy.sh dataset.py <id>`, `bash train.sh`, `bash export.sh`, each `> ../logs/<step>.log`. VOICE_PLAN.md has the
download and judging commands and the checks for each step.

## How it reaches the phone
- The phone speaks her trained voice with `live/js/piper.js` inside the existing speech worker, using the
  espeak-ng phonemizer and ONNX Runtime already in `vendor/kokoro/kokoro.web.js`: no extra engine to download.
- Training is fed the phone's own phoneme ids (made by that same phonemizer, every symbol checked present in
  Piper's map), so the model hears exactly what the phone will send it.
- To install: put `taylor.onnx` and `taylor.onnx.json` (from `out/phone2/`) in `live/vendor/voice/`. piper.js sends
  sid 0 (sunny) by default; the per-mood selection needs `runtime_mood_patch.md` applied.

Licenses: Qwen3-TTS Apache-2.0 (its output is ours), Piper GPL-3.0 (the trainer; the voice model is ours),
hifi_tts_92 base CC BY 4.0, Tatoeba lines CC BY 2.0 FR, faster-whisper MIT, praat-parselmouth GPL-3.0,
WavLM-SV (check its model card before shipping).
