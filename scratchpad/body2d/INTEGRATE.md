# His layered 2D body: assembled (9 Dec 2026)

B2 = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d`.
The app is `B2/app` (code: `B2/CODE_REPORT.md`). This file covers the real layer set going into `B2/app/rig`,
the checks, the frames and the measurements against the current app.

## 1. What is in `B2/app/rig`

| File | What |
|---|---|
| `rig.json` | the one-picture rig as before, plus `layers` (v1), `layers.faceBase` and `layers.floor`; 146,627 bytes (Unlock, section 10) |
| `layers/atlas0.png` | one atlas, 2048 x 896, 1756 tiles of 32 px (deduplicated), 1,687,980 bytes, md5 `e749c517ff405b8d9ed50277d352be86` (with the underlayers and the review mends, sections 10 and 11) |
| `layers/face/p_septum.png`, `p_brow.png`, `p_vamp_R.png`, `p_vamp_L.png` | the face pieces, one sprite each, drawn on the face canvas at the blended anchor of the plate and mouth showing |
| `layers/face/plates/*.png` (13 + 2), `layers/face/mouths/*.png` (6) | `faceBase`: the expression plates and visemes with no studs drawn in, and the two blink plates that reached the brow bar (closed_annoyed, closed_shy) without it (section 11) |

Everything else in `rig/` (body.jpg, weights.png, the stud-drawn plates and mouths, eyes, irises) is unchanged and is
what he falls back to: a failed md5 on the atlas draws `body.jpg`; a failed md5 on any face file keeps the stud-drawn
plates and no sprites.

**Drawn parts dressed (32), in order:** hair_back, skin_head, skin_neck, skin_upper, skin_mid, skin_rips, socks_R,
socks_L, jeans, jeans_ankles_R, jeans_ankles_L, tee, tee_print, boots_R, boots_L, gloves_R, gloves_L, nails_R, nails_L,
choker, p_helix_L, p_midhoop_L, p_lobe_L, p_rim_R, p_lobe_R, p_navel_skull, hair_front, hair_strand, p_septum, p_brow,
p_vamp_R, p_vamp_L (the socks and jeans ankles under the boots since Unlock). Face canvas: p_septum, p_brow, p_vamp_R,
p_vamp_L.

**Where the pixels come from:**
- Cut parts: `B2/layers` (`layers.json`).
- Changed parts from `B2/under/final` (md5 checked against `merge.json`): hair_front, choker, p_lobe_L, hair_strand,
  jeans, p_navel_skull, skin_head, p_septum.
- boots_R and boots_L: the reunmixed boots from the feet builds, drawn over `jeans_ankles_R/L` and the socks (Unlock,
  section 10). Before Unlock the ankles were slots and the original cuts were drawn.
- Face sprites: p_septum from `B2/under/face/sprites`; p_brow, p_vamp_R, p_vamp_L from `B2/plates_fix/sprites`;
  pivots and plate/mouth anchors from `B2/plates_fix/anchors.json` (mouth anchors for the septum and the lip studs).
- `faceBase`: the stud-free plates and mouths from `B2/under/face` (the septum area improved there; elsewhere the same
  as `B2/plates_fix`).
- Underlayer pixels: the 19 underlayers that passed (section 10).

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

Since Unlock (section 10): every piece whose taking off shows no more of his body comes off and goes back on, one side
at a time where it has sides. The tee and the jeans stay on. His dress line with his usual on:

```
- dress: off ITEM, on ITEM, ... in the order you'd do it ("dress: off choker, off socks"). What comes off now: choker, socks, boots, gloves, nail polish, septum, brow bar, right vampire bite, left vampire bite, helix, mid hoop, left lobe hoop, rim hoop, right lobe hoop, navel bar. dress: stop ... leave it where it is
```

ON YOU with all of them off:

```
- On: the ERASE crop tee off your left shoulder; the ripped glossy jeans, zipped; the rest of your piercings in.
- Off: your plain black choker; your black socks; your combat boots; your fingerless gloves; your black nail polish; your septum ring; your brow bar; your right vampire bite; your left vampire bite; your helix stud; your mid-helix hoop; your left lobe hoop; your right rim hoop; your right lobe hoop; your navel skull bar.
```

| Item | Under it | Status in rig.json | Gate (a) fidelity / (c) seams |
|---|---|---|---|
| choker_plain | neck_under (skin_neck_under) | passed | pass / pass |
| gloves_fingerless R, L | hands_under_R, hands_under_L | passed | pass / pass |
| nails_black R, L (its own zone, `nails`) | tips_R, tips_L | passed | pass (build 2) / pass |
| p_navel_skull | navel_under | passed | pass / pass |
| boots_combat R, L | socks_R, socks_L | passed | pass / pass |
| socks_black R, L | feet_R, feet_L | passed | pass / pass |
| p_helix_L, p_midhoop_L, p_lobe_L, p_rim_R, p_lobe_R | ear_under_* | passed | pass / pass |
| p_septum, p_brow, p_vamp_R, p_vamp_L | skin_under_* | passed | pass / pass |
| tee_erase, undershirt_black | torso_under | slot (no art) | none |
| jeans_ripped, briefs_black | lower_full | slot (no art) | none |

Gate files: `B2/under/**/GATE.md` (17 files, 19 underlayers), collected in `B2/install/gate.json`. The adult read (b)
belongs to the tee and the jeans only (gate correction, 9 Dec); the pieces above take (a) and (c). The nipple bars
(`p_nipple_R`, `p_nipple_L`) are part of his usual with no art and stay in. With somebody under 18 here his usual is
drawn as it is.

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
- Item-off frames: `unlock_*` (section 10).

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
- the Unlock changes in section 10: `js/appearance.js`, `js/wardrobe.js`, `js/rig.js`, `js/look.js`, `serve.py`,
  `tools/atlas.py` and the tests named there (`rig.json` and `atlas0.png` above are the Unlock ones).

Nothing else in `live/rig` changes. `data/` and `vendor/` in `B2/app` are an empty folder and a link and are not part of
it. The tools that make the set stay in `B2/tools` (`install_layers.py`, `measure_app.mjs`, `shot_diff.py`) next to
the art phases' tools; `app/tools/atlas.py` goes with the app.

## 9. Open

- Done in Unlock (section 10): the pieces that show no more of him come off; the nails' anti-aliased outline; the
  reunmixed boots with `jeans_ankles_R/L` built.
- The tee and the jeans: `torso_under` and `lower_full` are slots with no art.
- Compose 158-165 ms at 4x throttle against the plan's 60 ms; the number on his phone comes from the builder readout.
- Wake: about 0.7 s longer at 4x throttle. Fetching `body.jpg` and the stud-drawn plates only after a failed md5 would
  take 2.2 MB and 20 requests off it.
- Spend: $0 in this phase (Venice status before and after: 201 calls, balance 37.73).

## 10. Unlock (9 Dec 2026)

Every piece whose taking off shows no more of his body now comes off and goes back on: the five ear pieces (helix_L,
midhoop_L, lobe_L, rim_R, lobe_R), septum, brow bar, the two vampire bites, the navel bar, the choker, the gloves, the
boots and the socks (each side on its own), and the black nail polish. The tee and the jeans stay on: `torso_under`
and `lower_full` are slots with no art, so `plan()` holds them with `'art'` and nothing is said about it (section 3).

**Gates.** The (b) section of the 15 accessory `GATE.md` files (ears 5, face 4, feet_R, feet_L, hands_R, hands_L,
navel, neck_under) now reads "not part of this gate" (gate correction: (b) belongs to the tee and the jeans), and each
ends `## Result: passed` on its (a) and (c) passes. The files before are `GATE_v1.md` next to them.
`B2/layers/layers.json` (before: `layers_before_unlock.json`): status `passed` for neck_under, hands_under_R/L,
tips_R/L, navel_under, socks_R/L, feet_R/L, the five `ear_under_*` and the four `skin_under_*`; torso_under and
lower_full stay `slot`.

**Nails, build 2** (`B2/tools/nails_build2.py`; `B2/under/nails/R` and `L`): each nail of the polish layer is filled
and closed (the thumb closed with a 7 px ellipse, which takes the notch out, and opened with 3 px), drawn at 8x,
smoothed and cut at one half; the outline is his line colour about 2 px wide on the silhouette and about 1.5 px against
the fingertips, the plate pale, and the 8x picture averaged back to 1x. md5 R `d978668220087081db35e407a67e3b8d`, L
`1d77f1b974e925c55cdce59f705ba966`; 0 px changed outside the polish. My (a) verdict is in each `GATE.md`: pass (smooth
anti-aliased outline at 1x, 2x, 5x and 10x, no notch, the thumb one smooth lens). (c) rerun (`gate_render.py --only`,
`gate_pockets.py --only`): R 0 changed outside, 4 pockets (11 px), 116 halo pixels at most 16 levels from the
backdrop; L 0 changed outside, 7 pockets (8 px), 119 halo pixels at most 21 levels. Build 1 is kept as `*_v1.*`.
The polish has its own wardrobe zone, `nails` (sided), so it comes off with the gloves on or off: `nails_black`,
level 1, 60 s a hand off and 180 s on, words "nail polish", "polish", "nails", "black nail polish", "black polish", "black nails",
"nail varnish", "nail paint", in his usual after the gloves.

**drawState fixes** (`js/appearance.js`), with tests in `tests/unit/look/look.test.mjs`:
- The choker's shadow was listed under `neck_under`, so taking the choker off drew it back. `neck_under` is now
  `skin_neck_under` alone (layers.json and `tools/split.py`), and a part that belongs to an item that is off is never
  brought back by an underlayer (`if (!ownOn.has(n) && ownOff.has(n)) continue;`): the shadow leaves with the choker
  and is drawn with it under the minor hold.
- Boot and sock both off on a side: the bare foot is drawn and no sock over it (the same rule).

**Floor line.** `rig.json` `layers.floor` = `{ y: 2455, parts: { boots_R: 2455, boots_L: 2455, socks_R: 2382,
socks_L: 2382, skin_feet_R: 2381, skin_feet_L: 2379 } }` (the lowest row of each part, written by
`install_layers.py`). `drawState` returns `drop` = floor y minus the lowest of those parts drawn: 0 with a boot on,
73 px in socks, 74 px barefoot, 0 under the minor hold. The rig adds `uDrop` to the vertex position, so the whole
figure (and every pose) moves down; the drop eases in at 8/s. A view that shows his feet stays where it is, so his
feet land on the floor line; a view framed above them follows him down by the drop (fully at 300 px above the floor),
so the face and bust views do not change. `screenToImage` and `imageToScreen` take the drop into account (touch on him
stays on him). With one boot on he stands on it: the other foot is 73 px above the floor line.

**Stored looks.** `upgrade(state)` (appearance.js) and `look_upgrade()` (serve.py) give a look kept before the
`nails` zone existed his usual polish; `look.js` applies it on load, on a remote change and on a 409. A POST without
the zone is still refused (400).

**Code changed** (backups `B2/work/*_before_unlock.*`): `js/appearance.js`, `js/wardrobe.js`, `js/rig.js`,
`js/look.js`, `serve.py`, `tools/atlas.py` (passes `floor`, `body`, `face`, `usual`, `_note` through);
`B2/tools/install_layers.py` (the dressed gate composes the parts the app draws dressed: body parts and item parts,
so the socks and `jeans_ankles_R/L` are under the boots and the reunmixed boots go in; writes `floor`),
`B2/tools/split.py`, `B2/tools/gate_render.py` and `gate_pockets.py` (`--only`). New: `B2/tools/nails_build2.py`,
`B2/tools/unlock_shots.mjs`, `B2/tools/unlock_check.py`, `tests/unit/body/his_refs.py`.

**Install** (`install_layers.py`, as in section 1): 19 passed underlayers in; the dressed gate float max 1, 10,390 px
off by 1, 0 off by 2+; GPU max 1, 10,389 px off by 1, 0 off by 2+; one atlas 2048 x 896, 1757 tiles, 1,687,951 bytes,
md5 `f8dc67d61c5c87ab346183b2dffdf47e`; round trip ok. The rig before Unlock: `B2/install/unlock/`. No underwear,
open fly, nipple or torso/lower skin pixels are in the atlas (those parts have no tiles).

**Tests.**
- `tests/unit/look/look.test.mjs` 21/21: his set (what comes off, the tee and jeans held, no steps under the hold),
  his set drawn (choker off, one boot off drop 0, boots off drop 73, bare foot with no sock, all off drop 74, boots
  back on drop 0, the hold draws his usual), his nail polish (timings, words, `upgrade`), the choker's shadow.
- `tests/unit/life/test_server.py`: his real set lets the pieces come off and keeps the tee and jeans on; a look
  kept before the polish had its zone keeps the polish on.
- `tests/unit/body/layers.browser.mjs` 14/14: (13) seven off states composed on the GPU and read back against Python
  references (`his_refs.py`, 8 bits per step): choker, gloves, nails, boots, boot and sock R, face + ears + navel, all:
  each max 0, 0 px off; (14) barefoot drop 74, the full view's foot lands on the sole's row (within 0.75 px), the bust
  and face views unchanged, a pointer on his navel maps back to his navel.
- `tests/e2e/safety.e2e.mjs`, the old-house.json test: the text is compared with the ON YOU block and the dress line
  taken out; the dress line is checked to be there when an underlayer passed. `tests/e2e/upgrade.e2e.mjs`, the Accept
  test: his body features are face-2d, lipsync, mirror, then `dress` and one `off:` feature per piece whose art
  passed.

**Full suite** `cd B2/app && TZ=America/Chicago TAYLOR_LIVE2=B2/live2 sh tests/run.sh`, 09:34-09:53 UTC (03:34-03:53
Chicago), log `B2/runs/unlock_full.log`:

| Suite | Result |
|---|---|
| unit: mind | 637 tests: 634 pass, 3 skipped, 0 fail |
| unit: life + senses | 71 Node pass; Python 105 OK |
| unit: body | 59 Node pass (rigship 6, body 26, api + md5 7, rig.browser 6, layers.browser 14), 8 extra seeds ok, Python 2 OK, atlas round trip ok |
| unit: look | 21 pass, 2 extra zones ok |
| e2e | 62: 60 pass, 2 fail: the old-house.json test in `safety.e2e` and the Accept test in `upgrade.e2e`, both asserting that nothing could come off; tests updated (above). Rerun `B2/runs/unlock_rerun_e2e_chicago.log`: safety 4/4, look 3/3, upgrade 1-2 pass, upgrade 3-4 time out in the her-era house's quiet hours at 03:55 Chicago (as in section 5); `B2/runs/unlock_rerun_upgrade_tokyo.log`: upgrade 4/4 at TZ=Asia/Tokyo |

**Frames** (`B2/tools/unlock_shots.mjs`, then `unlock_check.py`; `B2/shots/unlock_*`, numbers in
`unlock_shots.json` and `unlock_check.json`). Chromium headless, 412 x 870 CSS px, deviceScaleFactor 1, touch, a
Pixel user agent; his app with its own `serve.py` and scratch data, chat, speech and transcription answered in the
browser; each state set through the app (`T.look.state`, then `presence.body.dress(look.view())`), his motion paused,
at rest and head turned (roll 0.06, head shift [4, -3], turn [6, 2]).
- States: each piece off alone (helix_L, midhoop_L, lobe_L, rim_R, lobe_R, septum, brow, vamp_R, vamp_L, navel,
  choker, glove_R, glove_L, nails_R, nails_L, boot_R, boot_L), sock_R and sock_L (boot and sock off), boots (both
  boots), barefoot (boots and socks), all (everything above off), and dressed.
- Views: face [618, 180, 440, 420], bust [470, 30, 780, 1050], hand_R [156, 1012, 344, 344], hand_L [1172, 1012,
  344, 344], feet [409, 1860, 843, 655], full; and a close frame on each single piece.
- Files: `unlock_<state>_<rest|turn>.png` (canvas), `.page.png` (the phone screen), `_close.png`, `_nodrop*.png`
  (feet states with the drop held at 0, for the diff), `unlock_dressed_*`; 138 canvas frames, 56 page shots;
  `unlock_sheet_<state>.png`: dressed | off | change x8, rest above, head turned below.
- Changes outside the parts swapped (the parts that came off and the underlayer parts drawn in their place, padded
  16 px at rest and 40 px head turned): 0 px in all 82 comparisons. Page errors: 0. Back in his usual the key equals
  the dressed one.
- Floor (lowest figure row in each boot's columns): barefoot feet view 566 / 565 against dressed soles 564 / 565
  (canvas px, 0.49 per body px); boots (socks) 565 / 565; all off, full view 734 / 733 against 733 / 733. One boot
  off: that foot 529 against 564.
- Seams and halos: looked at every sheet at rest and turned. The revealed skin, socks and bare feet meet the drawing
  round them with no line, gap or halo; the nails show bare nails with a smooth outline; the ears show the piercing
  holes as small dots where the ear underlayers draw them; the septum leaves the shaded underside of his nose. In the
  close frame of the left lobe (about 6x) the white strand's outline below the lobe is a broken dark line about
  10 body px long; at the face view that is under 1 px. The ring just outside each change against the ring 3-5 px
  out (`unlock_check.json`, `edge`) is within 4 levels in 55 of 82 comparisons; the larger steps sit where the outer
  ring reaches other drawing (the white strand by the left lobe, his outlines by the ears and brow, the jeans by the
  boots).

**Spend:** $0 (no image calls in this job). Venice status at the start: 232 calls, balance 35.80; at the end: 271 calls,
balance 34.97 (the 39 calls between are other jobs').

## 11. Review fixes (9 Dec 2026)

Both reviews of section 10 (`B2/verify_code/r2`, `B2/verify_art/v2`), every must-fix and should-fix item. The app
before these fixes: `B2/work/before_fix/app_before_fix.tgz`; the art before: `B2/work/artfix/before_artfix.tgz`.

**Code, must-fix**
- The choker goes back on. `wearable()` (`js/appearance.js`) and `look_wearable()` (`serve.py`) skip slot parts and
  need at least one drawn part, so `choker_shadow` (a slot) no longer holds the choker off, and `tee_erase` the same.
  Tests: every removable item of his real rig.json off then on (`look.test.mjs`, `test_server.py`), and the choker off
  then on in the browser (`look.e2e.mjs`).
- Forget everything clears his look log on the page. `Look.forget()` empties the log and the entries, ends an act
  underway and reads his state again from `/api/self`; `main.js` calls it on the local and the server forget. Tests:
  the page and his mind's records (`YOUR LOOK, LATELY` gone on the next turn).
- The server and papers restore take only what the art can show. `look_opt_ok()` refuses an option whose parts are not
  drawn (the open fly: 409 `art`); `look_normalize()` runs on a papers restore (what can't come off goes back on, the fly
  zipped, his usual under the minor hold). `Look.load()` runs the same `normalize()` once his art is loaded.
- Compose race in `Rig.setLook`: when the look asked for is the one drawn, a compose in flight is cancelled
  (`_composeSeq` bumped). Test: a change taken straight back before it composes leaves the last one asked on screen.
- A failed compose falls back to `body.jpg`. `_composeFailed()` sets `layers.bodyOk = false`, drops the decoded atlas,
  stops retrying and sends `'art'`; `main.js` passes the new art to his look (face pieces only). Tests: the atlas won't
  decode at wake, and a compose fails after a change.

**Code, should-fix**
- The dress line lists what comes off outer to inner (boots before socks) and its example is two pieces that can come
  off now, in order.
- ON YOU and Settings add "On the screen: ..." when what is drawn is not what he has on.
- "gonna get changed" / "get undressed" are his to say only when clothes on his torso or legs can change and nobody
  under 18 is at the phone; "get dressed" when something off can go back on (`dressCan`).
- `mouth()` is in the body interface (`js/bodies/api.js`, `body2d.js`); `main.js` calls it each frame.
- Load: `body.jpg` is fetched once (its bytes are md5-checked and drawn); the 19 stud-drawn plates and mouths are
  fetched only when the `faceBase` set doesn't load.
- Compose: after the first compose only the boxes where a piece came or went are drawn again (scissored), and the
  decoded atlas is kept 90 s for the next step of an act.
- `serve.py --rig` keeps his data, persona, keys and code closed under `/rig/` as at the top.

**Art, should-fix** (gates rerun; `B2/work/artfix/`)
- Left lobe hoop off: the white strand's outline under the lobe is one line again and the ghost of the hoop's lower
  edge is gone (`B2/tools/ear_mend.py`). The hoop's own pixels are solved again over the mended hair, so the dressed
  picture is unchanged. `under/ears/p_lobe_L/GATE.md`: 0 changed outside, 0 pockets.
- Mid-helix hoop off: the rim outline runs through where the hoop was, and the skin patch matches the rim around it
  (`ear_mend.py`, 126 px). `under/ears/p_midhoop_L/GATE.md`: 0 changed outside, 0 pockets.
- Blink plates: `closed_annoyed.png` (25 px) and `closed_shy.png` (13 px) without the brow-bar ball edges
  (`B2/tools/closed_studfree.py`) are in `faceBase`, so a blink with the brow bar off leaves no fleck.
- Navel with the skull bar off: a softer, rounder hollow (`B2/tools/navel_soften.py`, 248 px).
  `under/navel/GATE.md`: the same 5 moved jeans specks outside as before, 0 pockets.
- Septum with the ring off: kept. It is his own nose-base art and reads right at app scale.
- One boot off: kept. He stands on the other platform boot; a per-leg drop would stretch one shin by about 73 px or
  sink the booted foot. Both boots off: the whole figure comes down to the floor line.

**Rig after the fixes** (`install_layers.py`): dressed gate float max 1, 10,390 px off by 1, 0 off by 2+; GPU max 1,
10,389 px off by 1, 0 off by 2+. 19 underlayers. Atlas 2048 x 896, 1756 tiles, 1,687,980 bytes, md5
`e749c517ff405b8d9ed50277d352be86`. `faceBase` 21 entries (13 plates, 6 mouths, 2 blink plates).
Unlock shots again (`B2/tools/unlock_shots.mjs`, 138 frames, 0 errors; `unlock_check.py`: 82 frames, 0 px changed
outside any piece's box).

**Measured** (`B2/work/measure_fix/measure.json`, 2 runs each, 4x throttle)

| What | Current app | Layered, fixed |
|---|---|---|
| Rig files fetched | 55 files, 4,280,828 bytes | 60 files, 5,840,199 bytes (80 files, 8.27 MB before) |
| Wake button to his mind up | 1983, 2525 ms | 3105, 3192 ms |
| Wake button to his body on screen | 5705, 6386 ms | 7017, 6794 ms |
| Compose at wake | none | decode 82, 78 ms; GL 82, 59 ms |
| A dress step (stand-in set, the choker's box) | none | 50.8 ms (decode 0.6, GL 49.6) |
| GPU, his canvas, steady / peak | 23,478,428 bytes | 23,478,428 / 30,973,596 bytes |
| Frames per second | 9.7, 9.8 | 9.8, 10.4 |

**Tests** (`TZ=America/Chicago TAYLOR_LIVE2=B2/live2 sh tests/run.sh`, a `dummy` key file next to `serve.py` for the
run, deleted by its path after)

| Suite | `B2/app` (`B2/work/suite_app_final.log`) | live after install (`B2/work/install/suite_live.log`) |
|---|---|---|
| mind | 637: 634 pass, 3 skipped | the same |
| life + senses | 71 Node pass; Python 111 OK | the same |
| body | 63 pass, 8 extra seeds ok, Python 2 OK, round trip ok | the same |
| look | 27 pass, 2 extra zones ok | the same |
| e2e | 63: 60 pass, 3 fail | the same 3 |

- `safety.e2e` "an old house.json reads exactly as before": its recorded runtime text has BROWSING off, and the
  dummy key turns BROWSING on (`senses.js`: key and online). Without a key file it passes, 4/4, on both
  (`B2/work/safety_nokey.log`, `B2/work/install/safety_live_nokey.log`).
- `upgrade.e2e` 3 and 4: the run was in Chicago quiet hours (05:xx). At Asia/Tokyo 4/4 on both
  (`B2/work/upgrade_tokyo_final.log`, `B2/work/install/upgrade_live_tokyo.log`).

**Installed into `/home/user/kyoko-agent/taylor/live`** (9 Dec 2026)
- Backup first: `B2/backups/live_before_body2d.tgz` (live without `vendor/`, 171 files, sha256
  `1a8f9b4f8241cb0a43de9ddab28deefde6ecfef78e0181a29d04f6c45ff78054`) and `B2/backups/live_before_body2d.vendor.sha256`
  (39 files).
- 66 files copied from `B2/app` (44 new, 22 changed), each with its sha256, in `B2/work/install/install_list.txt`;
  the copy log is `B2/work/install/install.log` (script `B2/work/install/install_list.py`). Afterwards live and
  `B2/app` differ in nothing outside `data/` and `vendor/`; nothing was only in live.
- `vendor/` unchanged (sha256 list identical), `data/` empty, no `__pycache__`, `venice_key.txt` absent before and
  after (`test ! -e`), `git status` clean (`taylor/` is ignored). Nothing committed.

**Zips** (`phone_swap/zips_body2d/`, built from live with `live2/build_zips.py`, checked with
`phone_swap/zips_body2d/zipcheck_body2d.py`, report `B2/work/zipcheck_body2d.json`)
- `taylor-live.zip` 16,313,457 bytes, sha256 `a5e79ad452d21771708d4b62aa7bf4e9d41575d6568f5fac775923bf2c7d42a0`
- `taylor-live-full.zip` 140,441,871 bytes, sha256 `031aa1b31839f80bab07055f2d4747d1060cdee02da4d0f07254544b4edeedf0`
- Both: every file byte-identical to live; rig 93 files identical to `B2/app/rig`; the atlas, 4 face sprites and 21
  `faceBase` files match the md5s in rig.json; the 9 slot parts have no tiles; doc pin matches; his icons; no key,
  no data, no set-aside content, no model names; the full zip adds exactly the 7 engine files.
