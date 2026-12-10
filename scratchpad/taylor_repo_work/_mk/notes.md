# Taylor (him): repo code manifest notes

## Layout
- `app/`: the phone app, from `taylor/live` (BUILD_ID `alive2-b`). `persona/Taylor_ID.txt` is copied byte for byte (sha256 `8d12d74c...`, pinned in `js/config.js` `expectedSha256`).
- `tools/venice/`: `vimg.py` (Venice image client with a spend ledger, balance floor 5.00 and cap 1000) and `balance.py`.
- `tools/rig/`: builds his 2D phone rig and the icons.
- `tools/images/turnaround/`: measures, aligns and builds sheets for the turnaround.
- `tools/layers/`: route A, 2D body and clothing layers.
- `tools/model3d/proxy/`: route B, the 3D proxy and the anchor table.
- `tools/piercing/`: his piercing recipe.
- `tools/doc/`: checks his doc against the Venice prompt.
- `tools/ship/`: builds the phone install and update zips.
- `tools/voice/pod/`: Runpod control.
- `tools/voice/round12/`: the latest voice kit: render, build_nat, build_gruff, judge, verify.
- `tools/voice/round11_mix/`: the MX base mix.
- `tools/voice/lib/`: svemb, blandness, vjudge_common.
- `tools/voice/meter/`: the youth meter and age model.
- `tools/voice/piper/`: trains the on-phone Piper voice.
- Top level: `README.md`, `CLAUDE.md`, `HANDOFF.md`, `.gitignore` (the assembler writes these).

## Goal: his body and clothes
His clothes are always separate, removable layers over his full skin body, pubic hair included. They are never baked into his skin. In the user's words: "he has pubic hair, he wears clothing like that for a reason (his personality and identity) and he does have skin underneathe them. I really hope you dont bake the clothes onto his skin."

His look is the OG look: open fly V, pubic tuft, bulge, midriff. The closed-fly and soft-chest pictures, including `app/rig` and the phone avatar, are display versions only.

The route to that is layers/RECOMMENDATION:
- a hybrid of route A layers (`tools/layers`) and the route B anchor table (`tools/model3d/proxy`)
- paste a layer, never regenerate it
- a checker for each item
- the piercings come from `tools/piercing`

## Install and run (phone, Termux)
1. `pkg install python unzip`, then copy `app/` to `~/taylor-live`.
2. `python setup.py` fetches the 7 engine files and checks their SHA256: Kokoro onnx + ort wasm, 2 MediaPipe wasm + face_landmarker.task, 2 Moonshine onnx.
3. Put the Venice key in `venice_key.txt`. This file is private and gitignored.
4. Run `termux-wake-lock && python serve.py`. Open Chrome at `http://localhost:8765` and tap **Wake him up**. Add to Home screen.
5. Optional: Termux:API (`pkg install termux-api`) for the battery reading.

The app's README covers Settings, Free will, Safety, People, Privacy, "Updating to him" (her-era data is set aside, and `serve.py --put-back` undoes it) and licences.

## Tests
`sh app/tests/run.sh` runs:
- the unit suites: mind, life + senses, body
- `node --check` over `js/*.js`
- 15 e2e files in Chromium at 412x870 with a mocked brain

This needs no network and no key.

`sh app/tests/run.sh --live` also runs 4 live smokes that cost Venice credits: smoke_him, smoke_freewill, smoke_safety, smoke_alive2 with `TZ=America/Chicago`. `tests/live/a9_head.mjs` is run by hand. The smokes write `venice_key.txt = "dummy"` for the run, because the cloud network proxy adds the real key on the wire.

Needs:
- Node 22 (22.23.5 used)
- python3
- Playwright with Chromium (`require('playwright')`, falling back to `/opt/node-tools/node_modules/playwright`, 1.63.0)

Scratch output goes to `TAYLOR_LIVE2`. Its default must become a repo-local ignored folder.

`him.test.mjs`'s Venice-prompt check skips when the 04_prompt (kept on Drive, 07 mind) is not present. Use `TAYLOR_VENICE_PROMPT`.

`KIDGUARD_SCAN_EXTRA` adds files to the kidguard false-alarm scan.

## Tools
Python dependencies:
- images and models: numpy, Pillow, opencv-python, scipy, scikit-image
- voice, on the pod: torch, transformers, librosa, soundfile, praat-parselmouth, pyworld, pyloudnorm, jiwer, faster-whisper, speechbrain, huggingface_hub, onnx, onnxruntime, sherpa-onnx, chatterbox, voxcpm

### venice
- `vimg.py`: generate, edit or upscale through Venice. It logs each call to a spend ledger, refuses below the balance floor (5.00), and warns on a blurred (filtered) result.
- `balance.py`: prints the balance. The smokes call it.

### rig
- `build_rig_him.py`: builds the rig from the face pictures: plates, brows and lids, irises, mouth sprites, weights, `rig.json` with subject `taylor-him`.
- `post_rig_him.py`, `preview_rig_him.py`, `rimcheck_him.py`, `flatten_bg_him.py`: post-processing, previews and edge checks.
- `icons_him.py`: makes `icon-192.png` and `icon-512.png`.
- `body_masks.py`, `body_regions.py`, `body_register.py`: body masks and registration for `body.jpg`.
- `gen_face.py`, `prompts.py`, `register.py`, `pin.py`, `finalize.py`, `sheet.py`: make the expression and mouth pictures through Venice, register them, pin the nose and septum, finalise the picks, build the sheets.
- `ROOT` is the folder above `tools`, so each tool needs a work-dir argument.

### images/turnaround
`bands.py`, `measure2.py`, `align.py`, `sheet.py`: measure body bands per view, align the views to one frame, build the comparison sheet. `VH` and `FIN` are path constants.

### layers (route A)
- `seg.py`: label map.
- `build_layers.py`: RGBA layers, bottom to top, with an exact recomposite.
- `proof.py`: recomposite proof.
- `kit.py`: per-view placement rules for the piercings and bites.
- `impression.py`: the shirt nipple impression at three strengths.
- `layer_sheet.py`: the layer sheet.
- `A` is a path constant.

### model3d/proxy (route B)
`register.py`, `hull.py`, `mesh_and_measures.py` (binary PLY), `render.py`, `turntable.py`, `anchors.py`, `final_anchors.py`, `overlays.py`, `guides34.py`, `nipple_test.py`, `head_policy_test.py`, `verify_picks.py`, `gridcrop.py`. `run_all.sh` rebuilds everything in about 2 minutes on CPU. `SP` in `common.py` is a path constant.

### piercing
- `make_view.py` with `views/*.json` is the recipe for each view.
- `paintlib`, `balls`, `render`, `model_layer`, `fixes`, `transplant` paint and transplant the pieces.
- `check.py` is a PASS/FAIL checklist.
- `measure`, `find_changes`, `zoom`, `sheets` measure the result and build sheets.
- `rig_apply`, `rig_body`, `rig_preview` put the piercings on the rig plates, mouth sprites and `body.jpg`.
- `model_call.sh` makes a Venice call through `tools/venice/vimg.py`.
- `pd_common` holds the paths, the piece table and the input guard.

### doc
- `check_doc.mjs <doc> <04_prompt.txt> <linemap.json> [js dir]`: checks the 11 em dashes, the Venice line map (`linemap.json`) and that no old-canon strings remain. Update its asserts when the doc changes.
- `asm_size.mjs`: sizes the assembled prompt.

### ship
`build_zips.py` builds the phone zips from `app/`. It skips data, tests/clips, persona/archive, venice_key.txt, voice-cands.html, af_taylor.bin and canon names, and asserts the voice subject is `taylor-him`.

### voice
- `pod/podio.py`: exec, up and down to a Runpod pod. The key file path comes from the environment.
- `pod/pod_status|start_any|start4|stop_pod12`: pod status, start and stop.
- `round12/pod/inst`:
  - venvs `cbx`, `vox`, `help` and `dl` under `/root/tl`
  - `env12`, `launch12`, `run12`, `smoke12`
  - `inst_*`: installers
- `round12/pod/tools`: ChatterboxVC and VoxCPM2 renders, WORLD shifts, melody flattening (`flat12`), acoustics, the speaker-embedding gate (`sv12`), recipes.
- `round12/build_nat` and `round12/build_gruff`: the stage scripts for the natural and gruff deliveries, plus the local pull, wait, compose and screen helpers.
- `round12/judge`: blind Venice audio judges.
- `round12/verify`: the F0, WER, provenance, not-in-pack and similarity gates.
- `round11_mix/pod`: the MX base-mix recipe. This is the lever for round 13.
- `lib`: `svemb` (ECAPA/WavLM), `blandness`, `vjudge_common`.
- `meter`: `youth_meter`, `vfeat`, `agemodel`. These are measurement only; the age model is CC BY-NC-SA, and its weights stream in at run time.
- `piper`:
  - `setup.sh` + `mos_patch.py`
  - `train.sh`: Piper medium, warm-started from hifi_tts_92, one speaker id per mood
  - `export.sh`: ONNX export and quantization
  - `ids_v2.mjs` + `phone_norm.mjs`: training ids from the phone's own phonemizer
  - `sherpa_meta.py`, `phone_test.py`, `mood_test.py`
  - The output goes to `app/vendor/voice/taylor.onnx` + `.json`, which must carry `"subject":"taylor-him"`.

## Path constants to replace when copying
Several tools hard-code scratchpad or project paths. Replace each with an environment variable or an argument:

| File | Constant | Points at |
|---|---|---|
| `gen_face.py` | `VIMG` | |
| turnaround tools | `VH` | |
| layers tools | `A` | |
| proxy `common.py` | `SP` | |
| `pd_common.py` | `VH`, `SCR`, `CANON` | |
| `pd_common.py` | `PROTECTED` | `live`, `rig_him` |
| piercing `views/*.json` | input/output | |
| `build_zips.py` | `LIVE` | |
| `podio.py` | key path | |
| voice12 pod tools | `sys.path` | `voice_pod` |
| voice12 | `POD.txt` | |
| `compose.py`, `mk_variant.py`, `mkplan.py`, `fetch_packs.sh`, `pexec.sh`, `pwait.sh`, `pull.sh`, `waitpod.sh` | `B`, `L` | |
| voice12 judge tools | `S`, `J` | |
| `vscreen12`, `judge12_venice` | voice7 `sys.path` | |
| verify tools2 | `S` | |
| `ids_v2.mjs` | imports | `live` |
| app tests | `LIVE2` default | |
| smokes | `BALANCE` | |

Paths on the pod (`/workspace/taylor/voice12`, `/root/tl`) stay as they are.

## Current app state (9 Dec)
- `alive2-b` is installed in `taylor/live`. `js` (mind, people, self, senses), `serve.py` and `README.md` were last written at 03:40 on 9 Dec, so alive2 may still be updating live. Re-sync before you commit.
- Features: Venice brain, Kokoro TTS with `am_puck` as his interim voice, Moonshine ASR, MediaPipe eyes, the 2D rig, the Free will switch, the owner Safety switch (master plus a toggle per item, on by default), people and relationships from zero, kidguard, and the her-to-him upgrade with put-back.
- His trained Piper voice is not in `vendor/voice` yet.

## Open issues
1. Free will must-fix items (task #44). The reviewers page says "Fixes applied", but the code shows they are not.
   - (a) Quiet cue. `mind.js` `_finish` fires `U.quiet()` for a free addressed turn when `!rec.spoke`, even when the reply was only a lookup, or a gate cut its say. A probe showed this: search-only gave quietCue=1, and a gate-cut say gave quietCue=1.
   - (b) Answer-then-search. Says are held back only when the ask matches `LOOKUP_ASK`, through `lookupAsk`. "what's the weather in Tucson today?" was caught. "when does the hardware store open" spoke "Opens at 9 sharp." before the lookup.
   - (c) Lip piercing while talking. `rig.js` `composeFace` draws mouth sprites at `globalAlpha` 0.35-1.0, so the studs on the plate and the studs on the sprite both show. There is no stud overlay. The rig art has not changed since 8 Dec 15:20.
2. Test paths. The `LIVE2` and `BALANCE` defaults and `him.test`'s Venice-prompt path point at the scratchpad.
3. smoke_him's wording check failed in its last live run. Recheck it with `--live`.
4. His voice has not passed yet. Round 12 (gruff, smooth put-on and blend deliveries) ended without a passing voice. Round 13 needs a lever on the base mix (`round11_mix`) and a way past the gate 4 ambiguity wall. Until then the phone uses `am_puck`.
5. His body is not yet built as layers (task #34, Canon v3). `app/rig` is still a single clothed display picture.
