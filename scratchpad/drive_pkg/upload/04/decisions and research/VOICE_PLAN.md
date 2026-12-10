# Taylor's voice: plan for the pod run (v2, round 2)

The user asked that her voice not sound plain or bland, and that it be correct and plausible for her background
(21, rural East Texas), her intelligence (quick, perceptual, never bookish or hesitant) and her personality (sunny,
settled, amused, never anxious or sad). Every step below either picks for that or drops what fails it.

Nothing has been started on the pod and nothing is committed. Pod `2xflndcnslwqgy` is idle (GPU 0 %).
`setup.sh` has run there; `setup_moods.sh` and the v2 scripts have not.

## Where things stand
- **Round 1 (`design.py`) failed.** The reference line came out at 230-397 Hz; her band is about 165-215 Hz. The
  blind judges scored the accent 2.3/10.
- **The accent bake-off (the other job) found no usable voice.** It ran 30 auditions from Qwen VoiceDesign, MOSS,
  VoxCPM2 and Maya1, judged blind with the new `judge3.py`, and printed NO WINNER.
  - Pitch is solved: 29 of the 30 sit at 165-229 Hz.
  - Accent scored 2.0-3.3 on every model.
  - Personality scored 2.0-3.7.
  - The judges tagged 29 of the 30 "bland-flat" and 25 "narrator-or-assistant", even clips the meter rates
    lively. That uniformity suggests the judges may be stricter than any of these open models can reach.
  - Slow reads were heard as breathy or sultry.
  - Respelled text ("Ah", "tin") raised the Qwen accent score a little (2.9 against 2.6 on average) but brought
    more "forced/cartoon" comments.
- **What to expect.** `design2.py` uses the same Qwen VoiceDesign model with different wording, so expect accent
  around 3 unless the wording matters more than the bake-off suggests. The run costs about $1, so it is worth
  trying. The stop rule below protects the $13-18 of dataset and training time.

## What changed and why (critic points, all fixed and dry-run tested with stub models)
1. **Pitch.**
   - New `design2.py`: short descriptions that lead with "Female, 21 years old, low-pitched alto voice".
   - Its shortlist keeps only clips with WER <= 0.10 and a median pitch of 160-235 Hz.
   - `judge3.py` subtracts a pitch penalty outside 160-230 Hz.
   - In `dataset.py`, a register gate drops any take more than 2 st above its mood's reference, and the score
     costs every semitone above that. The meter used to reward higher pitch, so kept takes drifted up.
2. **Accent and character.**
   - 3 accent wordings x 4 pace styles, positive wording only. Negations like "rather than breathy" had produced
     breathiness.
   - After the bake-off, the slow "sly" style became a quick "chat" style, and the description now says
     "unscripted everyday talk".
   - `TEXT=say` also tries the respelled line. Its exact text is kept as the clone transcript; the judges see
     standard spelling.
3. **VoiceDesign draws a new speaker for every line.** So stage A casts only the reference line. In stage B, the new
   `clone_audition.py` turns each finalist into six mood lines with Qwen Base, the same call `dataset.py` makes, so
   the judges hear the voice Piper will learn.
4. **The judge formula could crown a wrong voice.** In `judge3.py`:
   - A voice is eligible only if its average accent, personality and age scores are each >= 5. Otherwise the run
     prints NO WINNER instead of ranking the least bad.
   - Penalties:
     - wrong-for-her tags (general-american, cartoon, dumb-hick, breathy-sultry, anxious-uptalk, sad-apologetic,
       narrator, shrill, rasp-old), 0.5 each, max 1.5;
     - meter flags above her band;
     - the flat penalty.
   - Consistency is scored only when there are several lines.
   - The brief asks for a low-mid alto.
   - `--rescore` recomputes totals without new calls.
   - The old formula named a winner from the critic's two judged picks; on the new one, neither is eligible.
5. **Mood references (`moodvoice.build_refs`).**
   - "Same person" thresholds are calibrated on the voice's own Base clones: overall, per mood and per take.
   - The missing space between the VoiceDesign instruct and the mood note is fixed.
   - A guard stops a run that would mix two voices in `out/ds2`.
   - Probe audio is saved, along with an `all_refs.wav` and a `preview/preview.wav` to judge before the long run
     (`REFS_ONLY=1`).
   - The firm note now says calm and sure, warm underneath (it had read as cold).
6. **Lines.** `taylor_lines_v2.tsv` now has 3,547 lines.
   - The 595 textbook coverage lines became a seventh speaker, plain (sid 6). It trains the shared weights and is
     never used on the phone, so sunny stops sounding like a reading lesson.
   - 55 off-character lines were dropped: regret, sadness, worry, poetry, insults.
   - 12 typos fixed.
   - 45 confident explanations moved from firm to sunny, and 6 to tease.
   - 46 "Ha!" openers varied.
   - `phone_ids_v2.tsv` was regenerated: all 47 phone units are kept, and diphone coverage is 0.99995.
7. **WER normaliser.** "you're" vs "your", "whelp", and compounds like "corn dogs" vs "corndogs" no longer fail good
   takes.
8. **Runtime (`runtime_mood_patch.md`, for the app job).**
   - sad, upset, hurt, serious and worried map to sunny; skeptical and wary map to tease.
   - firm is a one-phrase register (set when her wall goes up, or by a firm, stern or guarded feel).
   - The config lists 7 speakers but only the 6 runtime moods.
9. **New `qpy.sh`.** faster-whisper in qwen-env needs qwen-env's cuBLAS 12 and cuDNN 9 on the loader path (the
   bake-off hit "libcublas.so.12 not found"). Every v2 Python step runs through this wrapper, and `setup_moods.sh`
   now checks that the libraries load.

## Upload (from `/home/user/kyoko-agent/taylor/voice_pod` to `/workspace/taylor/scripts`)
`qpy.sh setup_moods.sh design2.py clone_audition.py import_voice.py dataset.py moodvoice.py blandness.py mood_test.py
mood_check.py train.sh export.sh taylor_lines_v2.tsv phone_ids_v2.tsv test_lines_v2.tsv test_ids_v2.tsv`

These replace the v1 `dataset.py`, `train.sh` and `export.sh` on the pod; v1 copies are kept locally. Leave
`runtime_mood_patch.md` in the scratch folder: it is for the app job, after training.

## Run order (exact commands)
Setup, run once in your shell:
```
cd /home/user/kyoko-agent/taylor/voice_pod
P=2xflndcnslwqgy
SP=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
J=$SP/voicepick/judge3.py
```
`podio exec` is capped at 25 s, so long steps run detached and you poll their logs.

**0. Upload.**
```
for f in qpy.sh setup_moods.sh design2.py clone_audition.py import_voice.py dataset.py moodvoice.py blandness.py \
         mood_test.py mood_check.py train.sh export.sh taylor_lines_v2.tsv phone_ids_v2.tsv test_lines_v2.tsv test_ids_v2.tsv
do python3 podio.py up $P $f /workspace/taylor/scripts/$f; done
```

**1. Setup (~3 min).**
```
python3 podio.py exec $P 'mkdir -p /workspace/taylor/logs; cd /workspace/taylor/scripts; setsid nohup bash setup_moods.sh > ../logs/setup_moods.log 2>&1 < /dev/null &'
python3 podio.py exec $P 'tail -4 /workspace/taylor/logs/setup_moods.log'
```

**2. Stage A (~10 min): 36 standard-spelling clips, then 24 respelled.**
```
python3 podio.py exec $P 'cd /workspace/taylor/scripts; setsid nohup sh -c "sh qpy.sh design2.py && TEXT=say TAKES=2 sh qpy.sh design2.py" > ../logs/design2.log 2>&1 < /dev/null &'
python3 podio.py exec $P 'grep -E "^(accent|style):|shortlist|DONE|Error" /workspace/taylor/logs/design2.log'
```

**3. Judge stage A off the pod (the top 12 of the shortlist; about $1-2 of Venice calls).**
```
python3 podio.py exec $P 'cd /workspace/taylor/out/design2 && tar czf ../d2A.tgz shortlist.txt meter.json design.json lines.json $(head -12 shortlist.txt | sed "s/$/_l0.wav/")'
python3 podio.py down $P /workspace/taylor/out/d2A.tgz $SP/voice2/d2A.tgz
mkdir -p $SP/voice2/d2A && tar xzf $SP/voice2/d2A.tgz -C $SP/voice2/d2A
python3 -c 'import json,sys; d=sys.argv[1]; json.dump({v: f"{d}/{v}_l0.wav" for v in open(f"{d}/shortlist.txt").read().split()[:12]}, open(f"{d}/key.json","w"), indent=1)' $SP/voice2/d2A
python3 $J $SP/voice2/d2A/key.json $SP/voice2/d2A/judged.json | tee $SP/voice2/d2A/judge.log
```

**4. Stage B (~5 min): the 3-4 best eligible ids from step 3.**
```
IDS="r2_.. r2_.. r2_.."
python3 podio.py exec $P "cd /workspace/taylor/scripts; setsid nohup sh qpy.sh clone_audition.py $IDS > ../logs/clone.log 2>&1 < /dev/null &"
python3 podio.py exec $P 'grep -vE "^    " /workspace/taylor/logs/clone.log | tail -6'
```

**5. Judge stage B: seven lines each, giving WINNER or NO WINNER.**
```
python3 podio.py exec $P 'cd /workspace/taylor/out/design2/b && tar czf ../../d2B.tgz .'
python3 podio.py down $P /workspace/taylor/out/d2B.tgz $SP/voice2/d2B.tgz
mkdir -p $SP/voice2/d2B && tar xzf $SP/voice2/d2B.tgz -C $SP/voice2/d2B
python3 -c 'import json,sys; d=sys.argv[1]; json.dump({v: f"{d}/{v}.wav" for v in sys.argv[2:]}, open(f"{d}/key.json","w"), indent=1)' $SP/voice2/d2B $IDS
python3 $J $SP/voice2/d2B/key.json $SP/voice2/d2B/judged.json | tee $SP/voice2/d2B/judge.log
```

**6. Mood references only (~15 min), then judge them and listen.**
```
WIN=r2_..
python3 podio.py exec $P "cd /workspace/taylor/scripts; REFS_ONLY=1 setsid nohup sh qpy.sh dataset.py $WIN > ../logs/refs.log 2>&1 < /dev/null &"
python3 podio.py exec $P 'grep -E "WARNING|^mood |bar for|REFS-DONE|Error" /workspace/taylor/logs/refs.log'
python3 podio.py exec $P 'cd /workspace/taylor/out/ds2/moods && tar czf ../../dsC.tgz moods.json lines.json all_refs*.wav preview'
python3 podio.py down $P /workspace/taylor/out/dsC.tgz $SP/voice2/dsC.tgz
mkdir -p $SP/voice2/dsC && tar xzf $SP/voice2/dsC.tgz -C $SP/voice2/dsC
python3 -c 'import json,sys; d=sys.argv[1]; json.dump({"refs": f"{d}/all_refs.wav", "preview": f"{d}/preview/preview.wav"}, open(f"{d}/key.json","w"), indent=1)' $SP/voice2/dsC
python3 $J $SP/voice2/dsC/key.json $SP/voice2/dsC/judged.json | tee $SP/voice2/dsC/judge.log
```

**7-9. Only after the go/no-go: dataset (~2-3 h), train (~2.5-3.5 h), export (~15 min).**
```
python3 podio.py exec $P "cd /workspace/taylor/scripts; setsid nohup sh qpy.sh dataset.py $WIN > ../logs/dataset.log 2>&1 < /dev/null &"
python3 podio.py exec $P 'tail -c 1500 /workspace/taylor/logs/dataset.log'
python3 podio.py exec $P 'cd /workspace/taylor/scripts; setsid nohup bash train.sh > ../logs/train.log 2>&1 < /dev/null &'
python3 podio.py exec $P 'cd /workspace/taylor/scripts; setsid nohup bash export.sh > ../logs/export.log 2>&1 < /dev/null &'
```
`dataset.py` resumes if stopped. To continue training, run `RESUME=<last.ckpt> bash train.sh`. When it finishes,
download `out/phone2/taylor.onnx`, `taylor.onnx.json`, `mood_check.txt` and `moodtest/`.

**Cost.**
- Casting (steps 0-6): about 1.3 h, roughly $3.50 of pod time at $2.69/h plus $2-3 of judge calls.
- Full run: about 6.5-8 h, roughly $17-22 of pod time plus about $3 of judge calls.
- Idle time while judging also bills.

## Checks to watch
| Step | Check |
|---|---|
| 1 | `whisper gpu ok`, `moodvoice ok [... 'plain']` and `MOODS-SETUP-DONE` all print. |
| 2 | The accent and style lines show how many clips fall in band per wording. You want 8 or more on the shortlist, mostly 170-215 Hz. If almost nothing is in band, one wording is pushing the pitch up: rerun the others with `ACCENTS`/`STYLES`. |
| 3 | `ELIGIBLE` lines, and the per-voice tags: general-american, narrator-or-assistant, breathy-sultry, bland-flat, anxious-uptalk. Pass on the 3-4 best eligible to step 4. |
| 4 | Per id, the clones should keep `sim to reference` >= ~0.86 (WavLM-SV's same-speaker range), pitch drift within about -2..+2 st (no upward creep), and WER <= 0.15. Drop any id that drifts up or away. |
| 5 | `WINNER`, with consistency >= 6. The accent must hold in the standard-spelling clones: for a `say` voice, that is the real test. |
| 6 | No `WARNING: Base clones ... reach only` line. Few moods should fall back to the main reference: if most do, the moods will not differ. The preview's judge total and consistency should be near stage B. Listen too: one woman throughout; flare loud and bright then sunny, not angry; firm calm, not cold; sleepy lazy, not sad. |
| 7 | Kept lines per mood: 300 or more for each runtime mood, and no `WARNING: only N`. Dropped-take reasons should not be mostly `voice` or `high`. `BETWEEN MOODS` should show register SD >= ~1 st and tempo CV >= ~0.08. `DATASET-DONE` should keep about 3,000+ of 3,547. |
| 8 | The speaker order prints as `sunny tease bright flare firm sleepy plain`, with sensible line counts per mood; then `TRAIN-DONE`. |
| 9 | `mood_check` should give each mood its own settings at low WER, and `BETWEEN MOODS (phone voice)` should not collapse (VITS flattens). Then `MOOD-CHECK-DONE` and `EXPORT-DONE`. Listen to `moodtest/`. |

## Stop rule, and what to do if there is no winner
Run steps 7-9 only when step 5 prints WINNER and step 6 sounds right.

If step 3 or 5 prints NO WINNER again:
1. Have the lead or the user listen to the stage-A top 5 and the bake-off's best three (`voice3/blind/b05`,
   `b24`, `b22`). The judges may be stricter than these models can reach, and a human ear should decide whether
   "plausible East Texas, sunny, quick" is there.
2. If one is close, run more draws of its description (`TAKES=6 ACCENTS=<a> STYLES=<s>`), or try new wordings
   through `EXTRA`. This costs well under $1.
3. If none is close, the open models cannot do her accent from a description. That is the lead's call (another TTS
   with real accent control, or keep Kokoro for now). Do not spend the 5-7 h on an ineligible voice: Piper would
   learn the bland read.
