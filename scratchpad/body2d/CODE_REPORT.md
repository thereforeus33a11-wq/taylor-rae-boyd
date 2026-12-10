# His layered 2D body: code report (9 Dec 2026)

`B2` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d`.
The work is in `B2/app`, a copy of `/home/user/kyoko-agent/taylor/live` (that tree was not written). `B2/orig` is the
untouched copy it was taken from; `diff -rq B2/orig B2/app` lists every change. No Venice calls were made.

With today's `rig/rig.json` (no `layers` section) the app draws him exactly as before: the same picture, the same
motion, the same system text. Everything below switches on when a `layers` section is added to `rig/rig.json`.

## 1. The rig (`js/rig.js`, `js/md5.js`, `tools/atlas.py`)

- `rig.json` `layers` v1: `{v, base:{file, md5}, frame, tile, bg, atlases:[{file, size, md5}], order,
  parts:{name:{z, bbox, md5, tiles:[[atlas, ax, ay, fx, fy]], slot?, needs?, hideWhen?}},
  items:{id:{parts | sides:{R, L}, reveals, face?}}, under:{key:{parts, status: slot | built | passed}},
  face:{id:{sprite, pivot, plates, mouths, md5}}}`.
- Loading: every file is fetched and checked against its md5 (`js/md5.js`; crypto.subtle has no MD5). `base.md5` must be
  `body.jpg`'s md5. A base that doesn't match: he is drawn from `body.jpg` exactly as before and `art()` is null (nothing
  can come off). An atlas that doesn't match: body layers off, the face pieces (their own md5s) still load.
- Drawing: one compose pass on change. The parts asked for are drawn 1:1 from their atlas tiles (texelFetch,
  premultiplied in float, ONE / ONE_MINUS_SRC_ALPHA) into a body-size texture (texStorage2D, with mips), and that
  texture goes through the existing 16 px mesh and `weights.png` exactly as `body.jpg` did. One draw path for every
  visible layer. Atlas PNG bytes are kept in JS and decoded only for a compose; their textures are deleted after it.
- Face: the expression plates, visemes, lids, irises and `hair_front.png` are composed as now. Face pieces (septum,
  brow, lip studs) are separate sprites drawn on the face canvas at their anchors when worn.
- Also: `setLook(draw)`, `art()`, `readComposite()`, `gpuBytes()` / `gpuPeak`, events `ready`, `lost`, `dressed`,
  WebGL context loss and restore (the composite is rebuilt), `studAt(id)`.
- `tools/atlas.py pack | check | unpack`: cuts full-frame RGBA parts on a 32 px grid, zeroes colour under alpha 0,
  stores identical tiles once, packs atlases of at most 2048 x 2048 (PNG RGBA, no gAMA/iCCP/sRGB chunks) and writes the
  `layers` section; `check` unpacks every part and compares it byte for byte.
- `serve.py --rig DIR` serves another rig folder at `/rig/` (used by the e2e tests).

## 2. What he has on (`js/appearance.js`, `js/wardrobe.js`, `js/look.js`, `serve.py`)

- State in `data/self.json`: `appearance` v1 `{v, rev, worn:{zone: [ids] | {L, R}}, opts, doing}` and `appearanceLog`
  (last 300). Day 0 is his usual outfit, fly shut. `js/wardrobe.js` holds the item table (zones, levels, words, the
  usual list, times) between `/*JSON*/ ... /*END*/`; `serve.py` reads the same block.
- `POST /api/appearance {rev, state, entry?, by}`: fenced like the other record writes, compare-and-set on `rev`
  (409 with what is on file), 409 `art` for taking off something whose art underneath hasn't passed or putting on
  something with no art, 409 `hold` for taking off part of the usual outfit while somebody under 18 is at the phone.
  Each write is broadcast on the page stream (`appearance`). `/api/self` cannot write either field. Forget-everything
  keeps `appearance` (an act underway ends) and clears `appearanceLog`; papers carry both.
- Only items whose `reveals` all have status `passed` come off. Anything else stays on, with no message. This holds in
  the dress line he reads, in `plan()`, and on the server.
- Human pace: one step at a time with the times in the table (choker 12 s, each glove 15 s, each boot 45 s off / 90 s
  on, socks 10 s, piercings 20 s, tee 15/20 s, jeans 60/90 s). A step counts down only while a page of his ticks: the
  page that started it holds a 30 s lease; another page takes over after 30 s without a tick; after 90 s without one
  the act ends where it got to. Pause, halt and sleep end it at that step.
- `js/look.js` (`Look`): the page's copy. Loads from `/api/self` before the first frame, writes one at a time, takes the
  server's state on a 409, retries a failed write every 10 s, follows other pages through the stream.

## 3. His dress hand (`js/mind.js`, `js/self.js`, `js/body.js`)

- `dress` is in `ACTIONS` (21 hands). Line in WHAT YOUR HANDS CAN DO, shown only while something can change, e.g.
  `- dress: off ITEM, on ITEM, ... in the order you'd do it ("dress: off choker, off right glove"). What comes off now:
  choker, right glove. dress: stop ... leave it where it is`. It needs TEMP BODY (2D) on.
- RIGHT NOW gets an ON YOU block (what's on, what's off, what's underway) once his body has something that can come
  off or he has on something other than his usual; RECORDS gets "YOUR LOOK, LATELY" (last 6 changes).
- At the end of an act he gets one bracket (`[Done: choker off.]`), the act goes in `appearanceLog`, and
  `life.onSelfStep('look')` runs. During each step the body takes a 'hands' beat (eyes down about 2 s).
- A change held up by something over it is said only when that something can come off itself ("[Your boots are still
  on over your socks.]").
- Mirror: the mirror text adds what he has on. `features()` adds "clothes that come off and go back on" and one line
  per piece that comes off ("your choker comes off"), so MIRROR DUTY has him look once when a piece becomes possible.
- Honesty: a new claim key LOOK ("gonna get changed", "change my clothes", "put clothes on") moved out of the
  body-plans key. It is allowed while an act is underway, after a `dress:` earlier in the same turn, or while his body
  has something that can change; it is checked under Safety's honesty item like the other claims. His changes back
  past claims ("took my gloves off earlier").
- Somebody under 18 at the phone (`people.hereMinor()`, or the turn's own words): nothing of the usual outfit comes
  off; the screen and the mirror show the usual outfit while they're here (his own state keeps what he changed); he
  is told once per stretch: `[Somebody under 18 is at the phone: you stay in your usual clothes while they're here.]`;
  the per-piece features are not offered. Putting things back on is always allowed.

## 4. Settings

"What he's wearing" (read-only): what's on, what's off, a change underway, the usual-outfit note while somebody under
18 is here, and the last 20 changes with their times. The hint reads: "What he has on is his. If you'd like him to
change something, ask him." No button changes him.

## 5. The body interface (`js/bodies/`)

- `api.js`: `BODY_CALLS` (setExpression, gaze, setState, setWall, setThinking, setListening, setAsleep, setTired,
  phrase, beat, dress, art, mirror, features, present, away, update, draw, on) and `missingCalls(body)`.
- `body2d.js`: `Body2D` puts today's `Body` + `Rig` behind those calls (and keeps the names mind.js already uses).
- `presence.js`: `Presence`, one body at a time; `presence.body` is the handle mind.js and main.js hold; `use(next)`
  sends the current body away, makes the next present and dresses it in the last look.
- The look state is body-independent (item ids); each body maps ids to its own art.

## 6. The test-only stand-in set

`tests/unit/body/testonly_layers.py` cuts a small stand-in set from `body.jpg` into a folder whose name contains
`testonly` (default `LIVE2/layers_testonly`): background, skin body, jeans, tee, each boot, each glove and the choker
cut with plain masks; flat fills under the choker and under each glove; a green 9 x 9 dot as the right lip-stud sprite.
Statuses: neck_under, hands_R and vamp_R_skin passed, hands_L built, the rest slots. `skin_torso_under`,
`skin_lower_full`, `underwear` and `jeans_fly_open` are slots with no pixels. It writes `rig.json`, `rig_face.json`
and two reference composites. `tests/unit/body/testonly_fixture.mjs` rebuilds it when `rig.json`, `body.jpg`, the generator
or `atlas.py` changes. It is used only by the tests; nothing in the app points at it.

## 7. Tests

Run: `cd B2/app && TZ=America/Chicago TAYLOR_LIVE2=B2/live2 sh tests/run.sh` (log: `B2/runs/full2.log`).

Last full run, 00:24-00:37 Chicago time:

| Suite | Result |
|---|---|
| unit: mind | 634 pass, 0 fail |
| unit: life + senses | 71 Node pass, 103 Python pass, 0 fail |
| unit: body | 53 Node pass (plus 8 extra seeds), 2 Python pass, atlas check of the stand-in set: round trip ok |
| unit: look | 16 pass, 0 fail (plus the same in 2 other zones) |
| e2e (62) | 60 pass; 2 fail: `upgrade.e2e.mjs` 3 and 4, quiet hours (section 9) |

New and changed tests:
- `tests/unit/look/look.test.mjs` (16): the rules, 30 days with no change, art statuses, "off boots, off socks, on
  boots" = 6 steps in 4 min 50 s, lease and gap, hold, `drawState`, the words, the `Look` controller against a fake
  compare-and-set server, the mind (dress line, ON YOU, Done, sleep, records), the LOOK honesty key, the under-18 line,
  and the runtime block unchanged with no look. `tests/unit/look/run.sh` also runs it in two other zones.
- `tests/unit/body/layers.browser.mjs` (8, Chromium + SwiftShader): compose readback vs the Python reference, choker
  off, motion at 12 poses vs the one-picture rig, bad base, bad atlas, face dot, context loss, GPU bytes, timings at
  4x CPU throttle. `tests/unit/body/api.test.mjs` (4), `md5.test.mjs` (3), `test_atlas.py` (2), `rigship.test.mjs`
  (the layers section, when present).
- `tests/unit/life/test_server.py` `TestAppearance` (10): CAS, art and hold refusals, fence, forget, papers.
- `tests/e2e/look.e2e.mjs` (3): with the stand-in set served through `--rig`, a mocked `<do>dress: off choker, off
  right glove</do>`: steps at human pace, a reload mid-act picks it up, the picture recomposes and stays on screen,
  Settings lists it, `[Done: ...]` and ON YOU in his next bracket; a flag of under 18 mid-session puts the usual outfit
  back on screen and he is told once; two tabs (the second follows the stream and writes nothing); the flag at start
  (nothing comes off, the server refuses with 409 `hold`).
- Updated for the 21st hand: `freewill.test.mjs`, `him.test.mjs`, `human.test.mjs`; the mind harness takes `look`; the
  e2e harness takes extra server options and fences `/api/appearance`.

A fault found by the e2e and fixed: the 'hands' beat set an eyes-down target without a side, the gaze springs went to
NaN and the whole body disappeared until reload. `api.test.mjs` now checks every rig number stays finite through the
beat, and the e2e checks the canvas is not blank after each change.

## 8. Measured (stand-in set, Chromium + SwiftShader, 412 x 870; `B2/live2/body_shots/layers.json`)

| What | Result |
|---|---|
| Atlas | one, 2048 x 1056, 1399 KB |
| Compose readback vs reference, dressed | max 0 levels, 0 px off by 1+ (4,153,344 px) |
| Same, choker off | max 0, 0 px off |
| Motion, 12 poses, layered vs one picture | identical (max 0) |
| Face dot on its anchor | 523 frames, worst 0.19 px |
| After context loss and restore | identical |
| GPU, steady | 22.4 MB, the same as the one picture |
| GPU, peak during a compose | 31.1 MB (+8.7 MB) |
| Compose at 4x CPU throttle | 117 ms (decode 72 ms, GL 44 ms) |
| Compose unthrottled | first 154 ms (decode 129, GL 25), choker off 49 ms (decode 28, GL 21) |
| Frame at 4x CPU throttle | median 28.4 ms vs 28.1 ms one picture; 28.3 fps vs 31.2 fps |

## 9. Where this differs from PLAN.md, and what is open

- Compose time: 117 ms at 4x throttle, over the plan's 60 ms. SwiftShader runs the GPU part on the CPU; the decode is
  `createImageBitmap` of the atlas PNG. A compose happens once per step (steps are 10 s or more apart). The number on a
  phone comes from the builder readout once real art is in.
- Frame time was measured as the rAF interval (wall clock), not as main-thread time per frame; fps at 4x throttle was
  about 9% lower layered than one picture in that run, the median frame interval about 1% higher.
- Sleep given while an act runs: the act ends at that step (the plan had the sleep wait for the act to end).
- LOOK honesty key: plans to change are checked; present-tense claims ("I'm barefoot") are not checked against `worn`.
- The body calls are the list in `js/bodies/api.js`; the voice reaches the body through `update()`. `load`,
  `hitTest` and `describe` stay on `Rig` and `Body` and are not part of the list.
- The real layer set (the cut parts, underlayers and the face-piece sprites from the art phases) was not part of this
  job; it is now in `rig/` (`B2/INTEGRATE.md`, with the code changes that went with it). With no rig layers he draws
  and behaves exactly as before, and the dress line, ON YOU and the off features stay out of his text.
- `tests/e2e/upgrade.e2e.mjs` tests 3 and 4 time out waiting for his wake when the suite runs between 23:00 and 07:00
  Chicago time (the her-era house has quiet hours). The untouched copy fails the same way at the same hour
  (`B2/runs/upgrade_orig_chicago.log`); the app passes all 4 in an afternoon zone (`B2/runs/upgrade_app_tokyo.log`).

## 10. Files

New: `js/appearance.js`, `js/wardrobe.js`, `js/look.js`, `js/md5.js`, `js/bodies/api.js`, `js/bodies/body2d.js`,
`js/bodies/presence.js`, `tools/atlas.py`, `tests/unit/look/look.test.mjs`, `tests/unit/look/run.sh`,
`tests/unit/body/layers.browser.mjs`, `tests/unit/body/api.test.mjs`, `tests/unit/body/md5.test.mjs`,
`tests/unit/body/test_atlas.py`, `tests/unit/body/testonly_layers.py`, `tests/unit/body/testonly_fixture.mjs`,
`tests/e2e/look.e2e.mjs`.

Changed: `js/rig.js`, `js/body.js`, `js/mind.js`, `js/self.js`, `js/main.js`, `js/senses.js`, `serve.py`,
`index.html`, `README.md` (section "What he's wearing"), `tests/run.sh`, `tests/unit/body/run.sh`,
`tests/unit/body/rig.html`, `tests/unit/body/rigship.test.mjs`, `tests/unit/life/test_server.py`,
`tests/unit/mind/harness.mjs`, `tests/unit/mind/freewill.test.mjs`, `tests/unit/mind/him.test.mjs`,
`tests/unit/mind/human.test.mjs`, `tests/e2e/lib/harness.mjs`.

Install copies these into `/home/user/kyoko-agent/taylor/live` (nothing else there changes); `data/` and `vendor/` in
`B2/app` are an empty folder and a link and are not part of it.

Review fixes, install and zips (9 Dec 2026): INTEGRATE.md section 11.
