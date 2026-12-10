# His layered 2D body: assembled (9 Dec 2026)

B2 = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d`.
The app is `B2/app` (code: `B2/CODE_REPORT.md`). This file covers the real layer set going into `B2/app/rig`,
the checks, the frames and the measurements against the current app.

## 1. What is in `B2/app/rig`

| File | What |
|---|---|
| `rig.json` | the one-picture rig as before, plus `layers` (v1) and `layers.faceBase`; 125,376 bytes |
| `layers/atlas0.png` | one atlas, 2048 x 768, 1478 tiles of 32 px (deduplicated), 1,463,293 bytes, md5 `c79c6afb48cb76b6a0ba52bc8966a1d3` |
| `layers/face/p_septum.png`, `p_brow.png`, `p_vamp_R.png`, `p_vamp_L.png` | the face pieces, one sprite each, drawn on the face canvas at the blended anchor of the plate and mouth showing |
| `layers/face/plates/*.png` (13), `layers/face/mouths/*.png` (6) | `faceBase`: the expression plates and visemes with no studs drawn in (1,843,358 bytes) |

Everything else in `rig/` (body.jpg, weights.png, the stud-drawn plates and mouths, eyes, irises) is unchanged and is
what he falls back to: a failed md5 on the atlas draws `body.jpg`; a failed md5 on any face file keeps the stud-drawn
plates and no sprites.

**Drawn parts (28), in order:** hair_back, skin_head, skin_neck, skin_upper, skin_mid, skin_rips, jeans, tee,
tee_print, boots_R, boots_L, gloves_R, gloves_L, nails_R, nails_L, choker, p_helix_L, p_midhoop_L, p_lobe_L, p_rim_R,
p_lobe_R, p_navel_skull, hair_front, hair_strand, p_septum, p_brow, p_vamp_R, p_vamp_L. Face canvas: p_septum,
p_brow, p_vamp_R, p_vamp_L.

**Where the pixels come from:**
- Cut parts: `B2/layers` (`layers.json`).
- Changed parts from `B2/under/final` (md5 checked against `merge.json`): hair_front, choker, p_lobe_L, hair_strand,
  jeans, p_navel_skull, skin_head, p_septum.
- boots_R and boots_L: the original cuts. The reunmixed boots from the feet builds are drawn to sit over
  `jeans_ankles_R/L`, which are slots, so without them the dressed composite is off (max 95 and 93 levels, 593 and
  763 px off by 2 or more); `install_layers.py` tests them and keeps the originals.
- Face sprites: p_septum from `B2/under/face/sprites`; p_brow, p_vamp_R, p_vamp_L from `B2/plates_fix/sprites`;
  pivots and plate/mouth anchors from `B2/plates_fix/anchors.json` (mouth anchors for the septum and the lip studs).
- `faceBase`: the stud-free plates and mouths from `B2/under/face` (the septum area improved there; elsewhere the same
  as `B2/plates_fix`).
- Underlayer pixels: none. No `GATE.md` passes all three checks (section 3).

**Tool:** `B2/tools/install_layers.py` (reads the folders above, runs the dressed gate, packs with
`app/tools/atlas.py`, writes `rig.json`, checks the round trip; work files in `B2/install`):

```
cd B2/tools && python3 install_layers.py --layers B2/layers --under B2/under --plates-fix B2/plates_fix \
  --app B2/app --work B2/install
```

Rerunning it after a gate passes picks the new status up from that item's `GATE.md` (`## Result:` line).

## 2. Faithful

| Check | Result |
|---|---|
| Dressed composite vs body.jpg, Python (float, and 8 bits per step as the GPU does) | max 1 level, 10,314 px off by 1, 0 px off by 2 or more (of 4,153,344) |
| The same composed on the GPU in Chromium and read back (`layers.browser.mjs`), default look and `drawState` of his usual | max 1, 10,314 px off by 1, 0 off by 2+ |
| Motion, 12 poses, layered vs the one-picture rig | the 8 poses with a neutral face: max 1, 0 px off by 2+; the 4 poses with an expression or a viseme differ only at the studs (below) |
| Face canvas at rest vs the stud-drawn neutral plate | max 1; the 231 px off by 1 are inside the stud boxes |
| Other plates and visemes vs the stud-drawn ones | every difference inside the stud boxes grown 6 px, 0 px outside |
| Face pieces on their anchors | 523 frames, worst 0.669 px |
| A broken `faceBase` md5 | face falls back to the stud-drawn plates, identical to the current app |

The differences at the studs are the lip-piercing fix (PLAN 8): each stud is one sprite placed at the blended anchor.
In the current app the plate and the viseme each carry their own studs, so two copies of each lip stud show while he
talks or changes expression. `B2/shots/mouth_talk_O_face.png`
shows the current app's doubled lip studs on the O viseme (left), his single studs (middle) and the difference map (right).

## 3. What can come off

Nothing yet. `removable()` is false for every item and side with this `rig.json`; his usual is drawn, the dress line
stays out of his text, and ON YOU says what he has on:

```
ON YOU (now; §2 is your usual, this is what you've got on today)
- On: plain black choker; the ERASE crop tee off your left shoulder; the ripped glossy jeans, zipped; black socks under the combat boots; fingerless gloves; all your piercings in.
```

| Item | Under it | Status in rig.json | Gate (a) fidelity / (b) adult read / (c) seams |
|---|---|---|---|
| choker_plain | neck_under | slot | pass / fail / pass |
| gloves_fingerless R, L | hands_under_R, hands_under_L | slot | pass / fail / pass |
| nails_black R, L | tips_R, tips_L | slot | fail / fail / pass |
| p_navel_skull | navel_under | slot | pass / fail / pass |
| boots_combat R, L | socks_R, socks_L | slot | pass / fail / pass |
| socks_black R, L | feet_R, feet_L | slot | pass / fail / pass |
| p_helix_L, p_midhoop_L, p_lobe_L, p_rim_R, p_lobe_R | ear_under_* | slot | pass / fail / pass |
| p_septum, p_brow, p_vamp_R, p_vamp_L | skin_under_* | built | pass / fail / pass |
| tee_erase, undershirt_black | torso_under | slot (no art) | none |
| jeans_ripped, briefs_black | lower_full | slot (no art) | none |

Gate files: `B2/under/**/GATE.md` (17 files, 19 underlayers), collected in `B2/install/gate.json`. (b) fails for all:
the blind full-body read of his dressed figure gave youngest guesses of 16-18. nails also fail (a): the polish outline
is a 1 px aliased line with a notch on the thumb.

## 4. Code and tests changed in this phase

On top of `CODE_REPORT.md` section 10:

- `js/rig.js`: loads `layers.faceBase` (md5 and size checked) and uses those plates and mouths only when every face
  sprite loaded; sprites placed at whole pixels (`Math.round`, as `anchors.json` specifies); the default look keeps
  every body part and item part (a part an underlayer also lists, such as skin_head, stays drawn).
- `js/appearance.js`: `drawState` draws a face item's own body part with its sprite; what an underlayer brings back
  never includes a part of another item that is off too (boots and socks both off: bare foot, no sock; from the feet
  `GATE.md` note).
- `js/self.js`: ON YOU is in his text whenever his body is drawn as layers (before: only when something could change).
- `tests/unit/body/rigship.test.mjs`: every `faceBase` file is a picture the rig loads, md5 and size right.
- `tests/unit/body/layers.browser.mjs`: 4 tests on his set (composite readback vs body.jpg, face canvas vs the one
  picture, 12-pose motion, broken `faceBase` fallback); the stand-in tests use `rig_one.json` for the one-picture rig.
- `tests/unit/look/look.test.mjs`: a layered body with nothing removable (ON YOU, no dress line); a face item's body
  part; boots and socks both off.
- `tests/e2e/look.e2e.mjs`: links `rig/` without `rig.json` and `layers/`.
- `tests/e2e/safety.e2e.mjs`: the old-house.json text is compared with the ON YOU block taken out, and the block is
  checked to be there when `rig.json` has layers.

The stand-in set: `B2/layers_testonly` is deleted. `tests/unit/body/testonly_fixture.mjs` still builds one under
`LIVE2/layers_testonly` while the tests run (the dress e2e and the choker-off readback need an item that can come
off); nothing in the app points at it.

## 5. Tests

`cd B2/app && TZ=America/Chicago TAYLOR_LIVE2=B2/live2 sh tests/run.sh`, 08:30-08:46 UTC (02:30-02:46 Chicago),
log `B2/runs/full3.log`; reruns after the last code change in `B2/runs/look4.log`, `rerun_body.log`,
`rerun_e2e_chicago.log`, `rerun_upgrade_tokyo.log`.

| Suite | Result |
|---|---|
| unit: mind | 637 tests: 634 pass, 3 skipped (two need `04_prompt.txt` in scratch; one runs at UTC in its own pass), 0 fail |
| unit: life + senses | 71 Node pass; Python 103 OK |
| unit: body | 57 Node pass (rerun after the last change: 57 pass), 8 extra seeds ok, Python 2 OK, atlas round trip ok |
| unit: look | 18 pass, and in 2 other zones (rerun after the last change: 18 pass, zones ok) |
| e2e | 62: 59 pass, 3 fail in the full run. `safety.e2e` 7 (ON YOU in the old-house.json text): test updated, 7/7 pass with `look.e2e` 3/3. `upgrade.e2e` 3 and 4: quiet hours in the her-era house at 02:30 Chicago, the same as the current app at that hour; 4/4 pass at TZ=Asia/Tokyo |

## 6. Frames (`B2/shots`)

`B2/tools/measure_app.mjs` runs each app with its own `serve.py` and scratch data (`tests/e2e/lib/harness.mjs`), a
dummy `venice_key.txt` written before and removed after, chat, speech and transcription answered in the browser;
Chromium headless (SwiftShader), 412 x 870 CSS px, deviceScaleFactor 1, touch, a Pixel user agent, CPU throttled 4x.
The current app ran from a copy of `/home/user/kyoko-agent/taylor/live` (identical to it, `vendor/` linked, empty
`data/`), since removed. His own motion is paused for the stills, the pose set, one frame drawn and copied out.

- `new_<pose>.frame.png`: his canvas; `new_<pose>.page.png`: the phone screen with the app's overlays.
- `old_<pose>.*`: the same from the current app; `diff_<pose>.png`: black equal, grey 1 level, yellow 2-8, red more.
- `mouth_<pose>.png`: current | his | difference around the mouth, 2x.
- Poses: `rest_full`, `rest_bust`, `rest_face` (dressed at rest); `breath_mid_full`, `breath_mid_bust` (breath 0.5);
  `head_turned_bust`, `head_turned_face` (roll 0.06, head shift [4, -3], turn [6, 2]); `smile_face`, `talk_O_face`.
- No item-off frames: nothing can come off (section 3).

| Pose | vs current app (his canvas, 358,440 px) |
|---|---|
| rest_full | max 1, 646 px off by 1, 0 off by 2+ |
| rest_bust | max 1, 1,413 off by 1, 0 off by 2+ |
| rest_face | max 1, 1,902 off by 1, 0 off by 2+ |
| breath_mid_full | max 1, 642 off by 1, 0 off by 2+ |
| breath_mid_bust | max 1, 1,448 off by 1, 0 off by 2+ |
| head_turned_bust | max 1, 1,436 off by 1, 0 off by 2+ |
| head_turned_face | max 1, 1,952 off by 1, 0 off by 2+ |
| smile_face | max 57, 719 px off by 2+, all in the box 187-290 x 358-517 (brow studs, septum, lip studs) |
| talk_O_face | max 205, 586 px off by 2+, all in the box 188-231 x 468-526 (septum and lip studs) |

Numbers: `B2/shots/diff.json`, `B2/shots/measure.json`.

## 7. Measured against the current app

Two runs each, alternating; 4x CPU throttle unless marked.

| What | Current app | Layered |
|---|---|---|
| Page to the wake button | 396, 401 ms | 412, 427 ms |
| Wake button to his mind up (HUD shown) | 2102, 2154 ms | 2885, 2816 ms |
| His own wake metric (`metrics.wake.ms`) | 1985, 2054 ms | 2769, 2654 ms |
| Wake button to his body on screen (composed) | 7081, 6304 ms | 6892, 7483 ms |
| Rig files fetched | 55 files, 4.28 MB | 80 files, 8.03 MB |
| Compose (once at wake, once per dress step) | none | 158, 165 ms (decode 89, 106; GL 69, 59) |
| GPU textures and buffers of his canvas, steady | 23,478,428 bytes (22.4 MiB) | 23,478,428 bytes (22.4 MiB) |
| The same, peak | 22.4 MiB | 28.5 MiB (29,911,772 bytes) while the atlas is on the GPU for the compose |
| Frames per second | 9.5, 7.8 | 9.1, 9.2 |
| Frames per second, unthrottled | 20.7, 17.9 | 19.8, 21.0 |
| Rig draw call, median / 95th percentile | 0.83-1.01 / 8.4-9.8 ms | 0.94-1.09 / 9.7-9.8 ms |

- GPU bytes are counted by wrapping every WebGL texture and buffer call in the page, per context. His canvas holds
  two textures in both apps: the body picture 1664 x 2496 with mips (22,151,080 bytes) and the face canvas 256 x 288
  (393,204 bytes). The rig's own `gpuBytes()` gives the same numbers. The eyes (MediaPipe on the GPU) hold a separate
  context, the same in both apps.
- The frame rate here is SwiftShader in a container: frame intervals come in steps of about 33, 50 and 100 ms in both
  apps. The work per frame is the same in both (one mesh draw of the same textures); the layered body adds work only
  when he dresses.
- The extra wake time and bytes: the atlas (1.46 MB) and `faceBase` (1.84 MB) are fetched and md5-checked, and
  `body.jpg` (316 KB) and the 19 stud-drawn plates and mouths (1.90 MB) are still fetched for the fallback.

## 8. Install into `/home/user/kyoko-agent/taylor/live`

Copy from `B2/app`:
- the new and changed files listed in `CODE_REPORT.md` section 10, with the changes in section 4 above;
- `rig/rig.json` and `rig/layers/` (atlas0.png, face/*.png, face/plates/*.png, face/mouths/*.png).

Nothing else in `live/rig` changes. `data/` and `vendor/` in `B2/app` are an empty folder and a link and are not part of
it. The tools that make the set stay in `B2/tools` (`install_layers.py`, `measure_app.mjs`, `shot_diff.py`) next to
the art phases' tools; `app/tools/atlas.py` goes with the app.

## 9. Open

- Items coming off: each needs (b) to pass (a full-body adult read of his figure, then a fresh blind read of the item-off
  figure), the status in `B2/layers/layers.json` set to passed, and `install_layers.py` rerun.
- nails: the fidelity fix named in their `GATE.md` (anti-aliased outline from a smoothed nail shape).
- boots: the reunmixed boots go in with `jeans_ankles_R/L` built; until then the original cuts are drawn.
- Compose 158-165 ms at 4x throttle against the plan's 60 ms; the number on his phone comes from the builder readout.
- Wake: about 0.7 s longer at 4x throttle. Fetching `body.jpg` and the stud-drawn plates only after a failed md5 would
  take 2.2 MB and 20 requests off it.
- Spend: $0 in this phase (Venice status before and after: 201 calls, balance 37.73).
