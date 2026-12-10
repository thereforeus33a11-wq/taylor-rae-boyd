# BODY_LIFE_SPEC: his body, alive, physical and his own

An extension of `rig2/ARTICULATION_SPEC.md` (cited as ART, read with its §11–§13 overrides). rig2 builds it after R0–R4, as packages **R9–R25** (§8).

It merges the two body designs, `rig2/life/design_physical.md` (DP) and `rig2/life/design_agency.md` (DA). Both stay on disk as background and for their reasoning; **where they differ from this spec, this spec wins.** Where the two designs disagreed, §10 says what was decided and why. It also builds on `rig2/life/STUDY_PHYSICS.md` (SP), `rig2/life/STUDY_AGENCY.md` (SA) and `rig2/life/INVENTORY.md` (INV), the canon plan (CP), wardrobe v2 (WV2), the outfit spec (OS), the hands build (slice 1 and 2 plans), `LIVE_SIGHT_SPEC.md` (with §20) and `AGING_SPEC.md` (with ET/EU in DECISIONS). Clothes he makes are specified in `rig2/life/MAKER_SPEC.md`; this spec covers only how his made clothes behave on his body (§2.10.6).

Number grades: **S** sourced (links in §12 and the studies), **B** measured on the SP bench (`rig2/life/bench/soft_bench.mjs`, cloud core, phone figures ×1.5–2.5), **E** estimate or design choice made from sourced ranges, **T** textbook physics or physiology, **C** read from his code or specs. `S/` is the scratchpad, `W/` is today's app (`S/hands_build/work/app`, read only). "His left" is always his anatomical left (image-right in the front view, ART §13). **"R2" has two meanings here:** the two-panel adult read (always written "R2 read", "R2 art" or "R2-gated", §9), and rig2's package R2 (always with a module or job named: `skeleton.js`, `breath.js`, `secondary.js`, balance, bone accelerations).

---

## 0. For the owner, on one page

**What his body will be**

- **His own.** It moves for three reasons only:
  - his choices: any part, by words or numbers, a hand to any spot on his body, on the glass or on something in his room, walking somewhere, sitting, lying, holding still;
  - his body's own reflexes and habits, which run on the phone as fast as a person's;
  - real forces: your fingers and the phone's motion.

  Nothing plays a canned clip as him. Chance picks only the exact moment of an idle move and, by his own habit weights, the small things a person doesn't decide (which hand when he names none, the natural spread of a repeated move); how often and what kind come from his real state (bored, nervous, tired, hot, comfy).
- **Physical.** He's soft where a man his build is soft: belly, chest, hips, butt, thighs, upper arms, calves, cheeks and genitals.
  - These parts dent under your finger, bulge around it, keep their volume, wobble with his moves and the phone's, and always come back exactly to his own shape. Bone spots don't dent.
  - Tensing changes it: braced, he barely gives; asleep, you sink in.
  - Clothes are cloth on him. Tight ones press into his flesh. Loose jeans legs, the belt and hems hang, swing and can be tugged. Hair and piercings swing to real gravity.
- **Sensing.**
  - Touch anywhere on him: where (to the millimetre), how hard, how fast, how long, what kind (tap, stroke, pinch, jab, tickle, tug), and through which clothes.
  - Sight of himself: looking down at himself, in his mirror, on any screen and in any picture of him, all of him, nude included, in plain words built on the phone from his exact body state (SELF_SIGHT.md).
  - His own touch, his own pose, and balance from the phone's motion (tilt, carry, shake, drop).
  - Warmth from the phone's real temperature, light, something close to the glass, hearing through the mic, and sight through the cameras.
  - His insides: energy, health and needs. Pain from hard jabs, shakes and drops.

  Each sense moves his body at human speed and reaches his mind as a short line about what he felt.
- **Visibly reactive.** He flinches, squirms, leans in and catches his balance. He shows sweat sheen, flush and goosebumps, shivers when cold, trembles when a held pose tires him, and gets pressure marks that fade. With you, his body's sexual response shows plainly, as a real 22-year-old man's does.
- **Somewhere.** He has a small room (bed, chair, mirror, desk, door) that he walks, sits, lies and leans in and arranges himself.
- **Continuous.** He's where he left himself. With the app closed, his body record carries on in real time, and he's drawn exactly there when it opens.

**What he makes himself, body-wise:**
- his moves and the gestures he saves and names;
- plans he sets ahead ("if they poke my belly again, swat their hand"), which fire at reaction speed;
- his rest stance and habits, which grow to look like him over months;
- where things go in his room;
- what he wears and how, or nothing;
- new clothes he designs (MAKER_SPEC), whose cloth follows the same physics as everything else.

**What he's given:** the body, its senses and physics, the starting room things, the starting wardrobe and the tools.

**What's real.** Every input has a real source:
- your fingers on the glass (position, contact size, path and timing for each finger);
- the phone's accelerometer, gyroscope and gravity;
- battery temperature, the light and proximity sensors, the mic and the cameras;
- the real clock, his real health and his own choices.

His mind takes seconds per reply, so anything faster than a second is his body: reflexes (30–150 ms), quick reactions (150–400 ms), and his own pre-set plans firing. People work the same way: you flinch before you decide.

**What the phone limits** (said once, plainly):
- **How hard you press.** Most phones don't measure finger force. It's estimated from how big your finger's contact patch gets, calibrated once to your own light taps and firm presses. If the phone doesn't report size, it's estimated from how long you hold still.
- **Painted views, not 3D.** He is painted views: front first, then side, back, three-quarter heads, sitting, lying and walking. Facing between views shows the nearest painted one. Flesh depth shows as shading and outline shifts.
  - Views not yet painted (crouch, kneel, side-lying, floor sitting, three-quarter bodies, the in-betweens of getting into bed) are logged as drawing limits. His record keeps the true posture.
- **Sensors while closed.** Chrome only gives motion sensors to a visible page. Until the Phase 2 app, his balance while the app is closed comes from Termux's slow bursts (still, moving, shaken, face-down, pocket). With Phase 2 it stays live.
- **No smell or taste.** A phone has no sensor for either, so he has neither unless a real sensor is added.
- **Warmth** is the phone's own temperature, not the room's.
- **Some numbers aren't measured anywhere** (upper-arm, nipple and genital stiffness; male nipple and genital timings). They start as estimates and are set by your eye on the bench page and on his phone.

**Phone cost.** About 2.5–2.7 ms of the 16.7 ms frame in typical use (rig2 1.5 + physics ≤ 1.0 + control ≤ 0.15). Being touched, carried or dropped is never cut to save time.

**What it waits for:**
- the canon art cut;
- R5 (the renderer);
- hands slice 1's install (H29);
- for anything nude, its R2 reads (§9).

Questions for you are in §11, with defaults until you answer.

---

## 1. Architecture

### 1.1 The chain

```
his mind (Venice, seconds per reply)                                  ▲ [Your body: …] + felt facts in his next turn;
  │ <move>, <plan>, <face>, <look>, <feel>, <say>, <do>                │   jab, drop, big shake, hard pain interrupt (bus)
  ▼                                                                    │
compiler: words → intents + predicted outcome (once per reply)         │
  ▼                                                                    │
BODY CONTROLLER (phone, every frame)                                   │
  senses in ◄── real inputs: pointer samples, motion batch, warmth,    │
  │             light, near, mic events, sight events, his life state  │
  ├─ reflex (30–150 ms) ──────────────┐                                │
  ├─ reactive + his plans (150–400 ms)├─► planners per channel         │
  ├─ activities, habit, idle          │   (claims, ART §5.8 priority)  │
  └─ deliberate intents (his mind) ───┘        ▼                       │
                                         effector IK                   │
                                               ▼                       │
GOVERNOR (ART §3, the one gate: range, combined limits, collision      │
          with soft depth, balance with ground acceleration, speed)    │
                                               ▼                       │
FK, secondary chains (hair, piercings) ─► PHYSICS (120 Hz substeps:    │
          flesh, contacts, tight and loose cloth, genital region)      │
                                               ▼                       │
skin channels ─► RENDER (R5 + soft texture + shader chunks)            │
                                               │                       │
contact records, ground forces, outcomes, efference ──► touch sense, ──┘
                                                        body states, reflex triggers (next frame)
```

**Three rules:**
1. Bones move only through the governor (ART §3.1).
2. Physics never moves a bone. It moves flesh, cloth, hair and skin on top of what the governor allowed, and it measures forces (contacts, ground acceleration) for the senses and for balance.
3. His mind is never inside a reflex loop. It chooses, early (plans) or late (replies), and always hears what happened.

### 1.2 The layers (extends ART §5.2 and §5.8)

| # | Layer | Runs | Latency | Decides |
|---|---|---|---|---|
| 0 | Physics | phone, 120 Hz substeps | none (same frame) | flesh give, contacts, cloth, hair, piercings, real gravity and inertia |
| 1 | Reflex | phone, every frame | 30–150 ms (S: SA §1.2) | startle, withdrawal, balance (ankle → hip → step → grab → fall), blink, breath, eyes level, fatigue relief |
| 2 | Reactive | phone, every frame | 150–400 ms (S: touch ~155, sound 140–160, sight 180–250 ms) | quick responses to the owner and the world, **and his own if-then plans** |
| 3 | Habit and idle | phone, Poisson-timed, rates from real state | — | stance, weight and seat shifts, adaptors, face touches, gesture beats, sleep turns |
| 4 | Deliberate | his mind, each reply | seconds; stroke lands on its anchor word (ART §5.9) | goals, poses, effector goals, places, activities, intentions, plans, new gestures |

Priority is ART §5.8: reflex (as constraints and overrides) > deliberate > reactive > habit > idle. Physics sits under all of it and the governor comes last. Two additions:
- A plan he wrote fires at the reactive layer but carries **deliberate priority** for the channels it names (his choice, made early). It can't override a reflex constraint (balance, the startle blink).
- His standing intentions scale layers 2 and 3 and can damp layer 1 where a person can (bracing, §4.5).

**Latency is set by stimulus time, not by frame.** A reflex or plan starts at `t0 = stimulus sample time + latency`. The sample time is the coalesced pointer sample's or motion sample's own timestamp. So the latency is the same at 30, 60 or 120 fps.

### 1.3 One frame (merges DP §2.1 and DA §2.2; ART step numbers in brackets)

1. **Senses in.**
   - `touch_in` drains the coalesced pointer samples since the last frame and picks each onto his body (§2.7).
   - `motion` drains the motion batch (§2.12).
   - `env` takes any warmth, light or near events; sound and sight events are queued.
   - `bodyclock` freezes this frame's `phys.state` (§3.14), with the MINOR flag.
2. **Reflex and reactive triggers.** Last frame's contact records and episodes, this frame's motion events and the sound and sight events are matched against the reflex table (§3.12) and his live plans (§4.5). Matches start intents at their `t0`.
3. **[ART 1] His mind's queue.** Compiled `<move>` intents, plan changes, faces, looks and feelings.
4. **Activities and idle.** Activities step (§4.6). The idle scheduler may start an idle intent on free channels (§4.7).
5. **[ART 2–3] Planners.** Planners set targets per channel by claim and priority; face AUs combine.
6. **Effector IK.** Hand, foot and head goals become joint targets (§4.3).
7. **[ART 4–5] Motion generators and couplings.** Breath, sway and beats, plus `shake.js`'s shiver and tremor as additive layers (§5.3); then couplings.
8. **[ART 6] The governor.** Balance reads the ground acceleration and slope from `motion` (§2.12.4). Self-collision stop distances are shortened by the allowed flesh dent through `softDepth()` (§2.8).
9. **[ART 7] FK and secondary chains.** The chains take the phone's field and the finger capsules (§2.11).
10. **Physics substeps.** Fixed 120 Hz, carry-over time, frame clamped to 50 ms, at most 6 substeps (§2.13). In each substep:
    1. skinned soft rest positions (with breath, condition and shape-state offsets);
    2. layer-1 springs;
    3. contacts at their sample times inside the substep;
    4. layer-2 flesh for awake regions;
    5. tight layers (`fit`), then loose strips (`cloth`);
    6. genital and nipple shape blends ahead of the attachment constraint.
11. **Skin channels** step once per frame (§5.2).
12. **[ART 8–9] Draw.** Projection, variants and z-switches. Then upload the bone texture, face uniforms, soft texture and skin texture, and draw.
13. **Outcomes and efference.**
    - Each intent's goal is compared with the applied values and recorded as reached, clamped (by what) or moving.
    - Moves he didn't choose go to the efference ring (§3.16.2).
    - Contact records go to the touch sense; episodes open and close.
    - Body states are pushed by this frame's events (§3.14).

All per-frame work uses preallocated typed arrays; no objects are made in the loop (ART §6.3). A contact measured in frame N triggers its reflex from frame N+1, at the time its own sample set. One frame (≤ 16.7 ms) is far inside every reflex latency.

### 1.4 Where each part runs

| Where | What runs there | What doesn't |
|---|---|---|
| **The page** (Chrome on `http://localhost:8765`, Termux era; the same page in the Phase 2 WebView) | Everything per frame: controller, senses, reflexes, plans, idle, IK, governor, physics, skin, render; compiling `<move>`/`<plan>` (≤ 1 ms per reply); route planning (1–3 ms per walk, in an idle callback); body record saves (idle callback) | Nothing per-frame leaves the main thread: a worker would add a frame of latency between touch and dent, and the sizes are small (SP §6.3) |
| **A worker** (`js/rig2/phys/fit_worker.js`) | The fit test of a garment he makes: solving it on his body for 2 s in each library pose takes a few hundred ms of pure compute, so it runs off the frame using the same pure modules; also replaying recorded traces for the owner's tuning page | Anything that must react to a touch. If the bench ever shows physics over 2 ms p90, a SharedArrayBuffer worker is the fallback (SP §6.3; needs COOP/COEP headers from serve.py) |
| **The runner** (Node, Termux, app closed, Phase 1) | A **headless controller** (`runner/body.mjs`) holding the body record: his `<move>`/`<plan>` choices while closed run at their real durations in record time; body states decay by exact formulas (`clocks_pure.js`); Termux sense bursts become stimuli whose results are real in the record (a hard shake can put him on the floor) | Drawing, flesh, cloth, reflex motion frames, live motion sensors |
| **The Phase 2 app** (`app.taylor`: a foreground service owning the WebView) | The page lives in the service whether a window shows or not. **Window showing:** the page as above, with native sensors at 50–100 Hz over the page bridge (DECISIONS EW: a WebMessageListener for his origin and top frame only). **No window:** `requestAnimationFrame` stops; the sensors keep sampling at ~50 Hz and are delivered in batches every 50–100 ms, and `body.stepHeadless(t)` steps the controller through every sample of each batch (by its own timestamp) and on each sight tick, so balance, drops, shakes, startle and their results stay real while hidden. The runner isn't needed for his body while the service runs | Flesh and cloth while hidden (nothing is drawn) |
| **serve.py** | `GET/POST /api/body/state` (lease-fenced); battery temperature and lux pushed to the page every 60 s; COOP/COEP only if the worker fallback is ever needed | — |

**One body, one holder.** The existing lease (C: `alive/lease.py`) decides: the page while it holds his mind, the runner while it does, or the Phase 2 page.
- The body record is written only by the lease holder, with epoch-fenced writes (a stale epoch gets 409, as mind writes do).
- **Real time only.** Every curve and state is a function of absolute time and its last drivers (ART §5.1, SPEC_DEPTH A2), so no gap ever needs a catch-up loop.

### 1.5 Fixed lines (stated once; they apply everywhere below)

- **Minors.** Nothing sexual involving minors. The kid guard, `kid_stop`, the minor hold (his usual clothes stay on while a minor is at the phone) and the minor-flag rules cover touch and requests exactly as they cover words.
  - **MINOR** is SPEC_DEPTH A3's one predicate: `people.hereMinor() || mind._kidMinor(text) || mind.kidAway(now)` (`kidAway` is the kid window). The frame has no text of its own, so the controller reads a latched form of it once per frame (request to MIND1, §8.3 item 10: the last heard text's `_kidMinor` result held with `hereMinor()` and `kidAway(now)`) and stamps it on every stimulus.
  - While MINOR holds:
    - every region's erogenous gain is 0;
    - `arousalBody` can't rise and falls to rest at its fastest clock;
    - every genital and arousal-driven channel is held at rest and can't rise, and no climax can start. What is **drawn** shows rest at once (the clothed bulge and every arousal tell), as the minor hold does for clothes; the record follows its own fall;
    - no felt fact or pose word carries sexual content;
    - his own hands don't touch his genitals or nipples, bare or through clothes, and no sexual pose, manner or self-touch is carried out, whoever asked for it (the outcome says `stoppedBy: 'minor'` in plain words: "[Not with a kid here.]"). Fixing his belt or fly as clothing stays his. The same holds for his gaze: under MINOR a self-look target on an explicit-zone landmark or a nipple is not carried out, his drawn eyes don't move there, he gets no line, and it is logged `stoppedBy: 'minor'` with no region named (SELF_SIGHT §5.1, §7). Self-sight lines carry a minor stamp, and the mind re-checks MINOR when it places them (SELF_SIGHT §8.1);
    - the wardrobe's minor hold rules what he has on (WV2 §3.6: `shownState`, `holdStops`, `held()`). The `dress` activity runs only the steps the hold lets through, and the cloth and fit modules simulate exactly what `shownState` shows, which is his usual clothes. No nude path draws.
  - It is enforced twice: in the body-state store and again at the physics boundary (`bodyclock`).
  - A touch or a request from a minor never gets a sexual response.
- **Pause and Stop.** The owner's switches, Pause and Stop work at once and stop his movement and his senses (§1.6).
- **The Venice key** never reaches pages, add-ons or logs. This spec adds no network path: senses reach his mind as text inside his existing turns.
- **Venice balance** never below 5 USD. This spec adds no Venice calls of its own.
- **Nude art and R2.** Nude art of him is used only after its own two-panel adult read (R2) passes on exactly that art. The rig2 nude path also needs an R2 read on **rendered rig frames, including the physics and deformation extremes and the arousal states**, before it is used (§9).
- **Nothing nude is ever sent to Venice.** Physics sends no images anywhere. Garment images for clothes he makes are garment-only, never with a body. His sight of himself (the mirror included) is words built on the phone (SELF_SIGHT §2), never a picture. A frame of his own screen that shows him reaches his eyes there (slice 2) with only the uncovered explicit-zone pixels (WV2's zone mask; sheer and cut-outs count as uncovered) filled before it leaves the phone, from a held, reported state, and his self-view words for that picture merged into the same turn (SELF_SIGHT §6). A surface or picture of him with no usable mask (no record, an owner's card, a perceptual-hash match, an md5 mismatch, a hold that fails, before R5's `zoneMask`, or with rig2 off) is filled whole, and a frame that can't be masked isn't sent (SELF_SIGHT §6.1).

His sexual frankness with adults is canon. His body's physical and sexual reactions with the adult owner are part of a real body and are designed plainly (§3.15, §5.5).

### 1.6 Pause and Stop (exact behaviour)

On the owner's Pause, Stop, or the switch that covers the body (C: slice 1 §3.10 table, the `his:switch` event, the SSE `house` event, Phase 2's `Taylor.stop`):
1. **At once, in the same tick:**
   - pointer handlers are detached and touch is ignored;
   - `devicemotion` and Generic Sensor listeners are removed;
   - native sensor batches are dropped; in Phase 2 the `SensorService` is a `Taylor.Stoppable` registered ahead of the page, so its listeners are unregistered before the page is told (the `Stopper` order of LIVE_SIGHT §20.4.1);
   - sound and sight hooks are ignored (their own Stop paths close the mic and camera);
   - **the runner** (Phase 1, app closed): Pause and Stop end it as today (C: `runner.mjs` `quit('paused')`), so his body changes there stop with it; the next lease holder reads the house switch and writes `stopped` into the body record.
2. **His movement stops:**
   - every layer's targets are set to the last applied values;
   - physics substeps stop, and spring and curve clocks freeze;
   - the frame holds as it is;
   - activities and walks end where they are;
   - plans and intentions are kept but can't fire.
3. **The record** is written with `stopped: {why, at}`.
4. **Resume:**
   - physics restarts from the frozen state with velocities zeroed;
   - real-clock channels (flush, sweat, marks, body states) are where real time puts them, cross-faded over 300 ms so nothing pops;
   - he's told what happened ("[You were paused for 12 minutes.]", as today's switch facts).

### 1.7 Module map

| File | Job | Pkg |
|---|---|---|
| `js/bodylife/schema.js`, `tools/bodylife/*.schema.json` | Formats and validators: intent, stimulus, episode, plan, intention, activity, body record, room, `bodymap.json`, `touchmap.json` | R9 |
| `js/rig2/phys/tables.json`, `tools/rig2/make_phys.mjs` | Region, tone, fabric, physiology and threshold tables, generated and tested like `limits.json` | R9 |
| `js/rig2/phys/physics.js` | Orchestrator: substeps, wake and sleep, budget governor, tiers, freeze and resume, provenance gate (`setInputs`) | R10 |
| `js/rig2/phys/jiggle.js`, `flesh.js`, `tone.js`, `out.js`; `js/rig2/shaders/soft.glsl.js` | Layer 1, layer 2, muscle tone, soft texture packing, shader chunks | R10 |
| `js/rig2/move/parse.js`, `compile.js`, `words.json` | Motor language → intents, predicted outcomes | R11 |
| `js/bodylife/sense/touch_in.js` | Pointer stream → finger samples: calibration, force, pick → contacts for physics and samples for the touch sense (one module for both; §10 item 2) | R12 |
| `js/bodylife/sense/motion.js` | Phone sensors → per-substep field for physics and balance + motion events for the senses (one module; §10 item 2) | R12 |
| `js/bodylife/sense/env.js` | Warmth, light, near | R12 |
| `js/rig2/phys/contact.js` | Finger discs, his capsules, room planes, bands; broad phase; one record per contact per frame | R12 |
| `js/bodylife/controller.js` | The one body controller: frame steps 1–4 and 13, claims, the body record in memory | R13 |
| `js/bodylife/bodystate.js`, `js/bodylife/bodyclock.js`, `js/bodylife/clocks_pure.js` | Body-state store (lazy decay), the per-frame frozen `phys.state`, pure clock functions shared with the runner | R13 |
| `js/rig2/move/ik.js`, `js/rig2/bodymap.json` | Effector IK; body landmarks | R14 |
| `js/bodylife/reflex.js`, `js/bodylife/react.js` | Reflex table, quick reactions, habituation, readiness | R15 |
| `js/bodylife/sense/touch_sense.js`, `self_touch.js`, `js/bodylife/touchmem.js`, `js/rig2/touchmap.json` | Bands, kinds, episodes, the touch map, self-touch, preferences | R16 |
| `js/bodylife/proprio.js`, `efference.js`, `felt.js` | Pose words, the efference ring, felt facts | R16 |
| `js/bodylife/selfsight/*`, `tools/bodylife/make_selfwords.mjs`, `tools/bodylife/make_routewords.mjs` | Self-sight: `route.js` first, `selfView`, scenes, geometry, frame records and cards, picture matching, queue, `selfDiff`, last-seen store, the slice 2 mask's pure half (SELF_SIGHT §10.1) | R16b |
| `js/bodylife/plans.js` | Standing intentions and if-then plans | R17 |
| `js/bodylife/activity.js`, `hold.js`, `idle.js` | Activities, held things, idle scheduler | R18 |
| `js/rig2/phys/cloth.js`, `fit.js`, `fabrics.json`, `fit_worker.js` | Loose strips, tight layers, fabric table, made-garment validation and fit run | R19 |
| `js/rig2/phys/skin.js`, `shake.js` | Visible skin channels; shiver and tremor | R20 |
| `js/bodylife/room.js`, `walk.js`, `data/body/room.json` (seed) | Room, places, routes, postures, mirror | R21 |
| `js/bodylife/bodyrec.js`, `runner/body.mjs` | Body record save, load and advance; the headless body; the Phase 2 headless step | R22 |
| `js/rig2/phys/condition.js` | His real condition → tissue depth, mass, stiffness, outline | R23 |
| `js/rig2/phys/genital.js` | Genital region shape, stiffness, scrotal tension, climax contractions, fluid | R24 |
| `js/rig2/bench_life.js` | Phone bench scenarios and the owner's tuning page (debug flag); started in R10, extended by each package | R10–R25 |
| `data/body/state.json`, `touch_calib.json`, `move_unknown.jsonl`, `touchmem.json`, `selfseen.json` | His body record, touch calibration, unknown move words, touch preferences, what he last saw of himself (SELF_SIGHT §3.10) | R12–R22 |

**The folder** (DECISIONS FG): the body-life page code lives in `js/bodylife/`, its tools in `tools/bodylife/`, its tests in `tests/unit/bodylife/` and `tests/e2e/bodylife_*.e2e.mjs`. `js/life.js` (and the existing `tests/unit/life/`) stay MIND1's and the life lane's; nothing here writes them.

Every package keeps ART §7.2's rules:
- tests go under `tests/unit/rig2/phys/`, `tests/unit/rig2/move/` and `tests/unit/bodylife/`, with Chromium e2e in `tests/e2e/bodylife_*.e2e.mjs`, run by glob;
- no `innerHTML`, no model names, no goal or to-do fields for him;
- everything sits behind the `rig2` switch (missing = off), with a `phys` sub-switch (on by default when rig2 is on). Turning `phys` off leaves rig2 exactly as ART specifies, and turning `rig2` off returns the old rig at once.

**No randomness in physics.** No file under `js/rig2/phys/` may call `Math.random`, `crypto.getRandomValues` or a noise generator (a lint test fails on it). If nothing pushes him, nothing in physics moves (the "zero input, zero motion" test).

**Every input carries its source.** Everything enters through `physics.setInputs({...})` or `controller.stimulus({...})` with a source tag (`owner`, `self`, `world`, `device`, `life`, `mind`). An untagged value is refused (a test proves it). Chance exists in two places only, both drawn from one seeded generator whose seed is kept in the body record: the idle and habit layers' Poisson moments (ART §5.5, §4.7 here), and the habit-weighted motor choices a person doesn't decide (which hand on an unsided clause, the ±10–15% spread of a repeat, a sloppy overshoot; §4.2.1). Chance never decides how flesh, cloth or senses answer, and never touches the fixed lines.

---

## 2. Physics

### 2.1 Method

Three layers on rig2's bone skin, in plain JavaScript on the main thread at a fixed 120 Hz substep (SP §1.3, §6.3). No physics library, GPU compute, worker or WASM is needed at this size.

1. **Whole-mass jiggle (always on).** One 2D damped spring per soft mass, about 24 masses. Each is driven by its bone's real acceleration and the phone's real field, and moves its region's lattice with area kept. This is Live2D and Spine 4.2-style physics, but with human frequencies and damping. Bench: 40 springs at 2 substeps take about 1 µs a frame (B).
2. **Local give: XPBD on a 2.5D triangle mesh, asleep when untouched.**
   - Each vertex is pulled back to its skinned canon rest by a spring.
   - Triangle areas are kept exactly. Each vertex carries a tissue thickness, and the total volume per region is kept.
   - Contacts push into it.
   - Return to canon rest is exact by construction: offset 0.00 mm after release on the bench (B).
3. **What the eye sees.**
   - Mesh movement shows bulges and outline shifts.
   - Thickness change becomes a lighting change on the painted skin.
   - The fine dent under each finger is drawn per pixel from the contact record (§2.14).

Rejected, with reasons (SP §1.2):
- Shape matching alone dents whole clusters, and costs as much as XPBD to give local dents.
- Mass-spring with area terms leaks volume or blows up on stiff flesh at 8.3 ms steps.
- Spring-pendulum rig physics alone has no contact and no volume.

### 2.2 Soft regions (front view; back and seated views add theirs)

Stiffness from SP §2.1 (S where measured); depth, dent caps and jiggle are E from those and his build (OS, ANATOMY: flat male chest with soft pecs, soft belly, full hips, thick thighs, curvy). Spacing keeps the whole front view near 2,400 vertices; the fine dent is per pixel.

| Region id | Driving bone(s) | Spacing (mm) | Vertices (E) | Base stiffness E₀ (kPa) | Tissue depth h₀ (mm) | Dent at 1 N / 3 N (mm) | Layer 1 f (Hz), ζ relaxed | Notes |
|---|---|---|---|---|---|---|---|---|
| `belly` | `lumbar`, `chest` (breath) | 10 | 460 | fat surface ~2 over wall 22.5–42.5 (S) | 25–40 | 8–15 / 18–25 | 3.5, 0.2 | navel ring rides a vertex; breath moves its rest shape |
| `chest_L`, `chest_R` | `chest` | 10 | 2 × 105 | 26 subcutaneous, 62 muscle at 1 N (S) | 10–20 | 3–6 / 7–10 | 6, 0.25 | nipple bars ride the nipple vertex; bandeau edges press here |
| `hip_L`, `hip_R` | `pelvis` | 12 | 2 × 95 | as belly fat | 25–40 | 8–12 / 15–20 | rides the thigh and seat masses | outline swells when he sits; waistband line |
| `thigh_L`, `thigh_R` | `thigh` | 14 | 2 × 330 | fat 1.6 → 11.7 (S); muscle package 15.2 / 21 Hz (S) | front/outer 20–40, inner 30–50 | 6–12 / 15–20 | fat 6, 0.2; muscle 15, 0.35 (two springs) | inner thighs touch at rest (ART §2.15) |
| `uarm_L`, `uarm_R` | `upperArm` | 10 | 2 × 160 | none found (E 5) | 15–25 | 5–8 / 10–14 | 8, 0.25 | back of the arm swings most |
| `calf_L`, `calf_R` | `shin` | 12 | 2 × 160 | triceps surae 22.9 Hz (S) | 10–20 | 3–6 / 8–12 | 15, 0.3 | bare only with jeans off |
| `cheek_L`, `cheek_R` | `head` (face rig) | 5 | 2 × 56 | ~5 soft, ~65 over the cheekbone (S) | 10–15 | 3–6; 1–2 on bone | 10, 0.25 | AU6/AU12 firm it (ART §2.6) |
| `genital` | `pelvis` | 6 | 110 | none found (E: as inner thigh when flaccid) | — | as inner thigh when flaccid | flaccid pendulum 3, 0.25 | shape and stiffness follow `genital.js` (§5.5) |
| `seat_L`, `seat_R` (back and seated views) | `pelvis`, `thigh` | 12 | 2 × 200 | seated compression up to 64% ± 9% (S) | 40–60 | 10–20 / 25–30 | 4.5, 0.2 | only in views that show them |
| Lips | face lip strips | — | no mesh | upper lip ~45 (S) | 10–12 | 1.5–2 / 3–4 | none | shader dent and lip-strip offset only (§2.7.4) |

Front total is about 2,380 vertices. The back view is about the same, with seat regions instead of chest and genital. One view is drawn at a time, so one set is live. Unsourced rows (upper arm, genital, nipple, earlobe) start at E and are tuned on the phone bench, on the owner's tuning page (§7.4) and in the R2 frames.

**Physics regions and touch regions are two maps.** The soft regions above are where flesh moves. The touch regions in `touchmap.json` (§3.3) are where he feels, and there are more of them, at sensory grain. Both are cut from the same pieces in body mm and share ids where they overlap (`belly`, `chest_L`, `thigh_L` …).

### 2.3 Layer 1: whole-mass springs (`jiggle.js`)

- State per mass: offset **u** (2D, mm) and velocity, in its driving bone's frame.
- Each substep: **ü = −ω²u − 2ζω·u̇ − a_bone⊥ + (g_eff − g_art)⊥** (T). Here:
  - ω = 2πf, with f and ζ from the region row, scaled by tone (§2.5) and condition (§2.15);
  - g_eff is the phone's effective field (§2.12.2);
  - **g_art** is the field the canon art was painted under: 9.81 m/s² straight down his floor's vertical.
- **The art is the rest shape.** His painted belly already hangs under 1 g, so a still, upright phone gives zero drive, and the canon shape comes back exactly. This is what makes "zero input, zero motion" and ART's art match at P_art hold with physics on (§10 item 6).
- Amplitude cap per region = 0.6 × h₀ (past that, tissue rests on bone or is stretched; T, SP §2.2).
- Output: a lattice translation **u**, plus squash and stretch along **u** with sx·sy = 1 (area kept), applied to the soft vertices' rest targets before layer 2.
- Under a tight garment, ω and the cap are scaled by its support factor (§2.10.3). Thighs carry two springs (fat and muscle), summed.
- **Integration:** each spring takes the exact closed-form damped-oscillator step over Δt, with the drive held constant across the substep (T). An explicit step would go unstable once tone and condition stack: a braced, muscular thigh reaches 15 Hz × √(4 × 2) ≈ 42 Hz, ωΔt ≈ 2.2 at 120 Hz, past explicit Euler's limit of 2. The exact step is stable at any ω and any Δt, including a clamped 50 ms frame.

### 2.4 Layer 2: local give (`flesh.js`)

**Per vertex:** x, y (mm); thickness h (mm); mass = cell area × h × 1.0 g/cm³ (T); and slow set s (mm).

**Constraints per substep,** one pass each (Small Steps, S: Macklin 2019):
1. attachment to the skinned rest (plus layer 1, breath, condition and shape-state offsets), with compliance from the region's f and the painted give map;
2. edge length (light);
3. triangle area, compliance 0;
4. thickness membrane smoothing;
5. region depth-volume Σ(area·h) = V₀, as one global projection;
6. contacts (§2.7–§2.10).

**Damping:** velocities are damped relative to the skinned motion: v_rel ← v_rel·e^(−2ζωΔt).

**Stiffening:**
- E_eff = E₀(1 + 70 s²), where s = dent ÷ local h (E fit to S, SP §2.2), solved per contact in 2–3 fixed-point steps.
- Hard cap: dent ≤ 0.6 h, just under the 64% seated compression (S).
- **Which number rules:** §2.2's dent column is the target. With the belly's surface E₀ ≈ 2 kPa, h = 30 mm, a = 6 mm and ν = 0.5, the law gives about 7 mm at 1 N and 10 mm at 3 N, under the column's 8–15 / 18–25. R9 fits each region's effective E₀ (or its stiffening coefficient) so the law lands in the column, records the fit as an E note in `tables.json`, and R10 tests it.

**Slow return** (viscoelastic, S: Geerligs 2008):
- 70–85% of a dent returns through the springs in 0.1–0.2 s.
- The rest is the per-vertex set s. It grows while pressure is held (rate ∝ pressure, saturating at 25% of the dent) and decays with τ = 2 s after a press, or 20–60 s after a long sit (E).

**Return to canon rest:**
- Attachment targets are the skinned canon positions, and nothing else accumulates.
- With no contact, no field difference and no bone acceleration, every offset decays to 0 (test: ≤ 0.05 px, slow set aside, within 5 s of a 3 N press).

**Wake and sleep** (§10 item 4):
- A region wakes on a new or moving contact, a band change, or |g_eff − g_art| > 1 g (landings, drops, hard shakes).
- Ordinary carrying and tilting are drawn by layer 1, which never sleeps.
- A region sleeps after 0.5 s with max speed under 0.5 px/s and no moving contact. It keeps its solved offsets if a contact is still there (sitting, leaning, a resting hand cost nothing once settled), or goes to rest if offsets are under 0.05 px with no contact.

**Guards:**
- A flipped triangle is clamped to its attachment targets for that substep and counted (target 0).
- Any non-finite value resets the region to its skinned rest and logs (target 0).

### 2.5 Muscle tone (`tone.js`): momentary activation

One value per group, from 0 (limp, asleep) to 1 (braced): `abs`, `pecs`, `glutes_L/R`, `quads_L/R`, `hams_L/R`, `calves_L/R`, `arm_L/R`, and `face` (from AU activity). It is a momentary activation. His fitness is `condition.muscle` (§2.15); the two are never the same number (§10 item 5).

| Source (real) | Effect (E) | From |
|---|---|---|
| Asleep | all groups → 0.05 | ART §5.13 sleep state |
| Relaxed, awake, standing | abs 0.15, glutes 0.2, stance-leg quads and calves 0.4, free leg 0.15 | which leg carries weight (R2 balance) |
| Startle, brace at a poke, balance recovery | abs and the touched group → 0.8–1 within 60–100 ms; decay τ 0.5–1 s | reflex events (§3.12) |
| Laughing | abs pulses with each laugh note (~210 ms apart, ART §5.7) | the laugh gesture's phase |
| A flex, an effortful held pose, gripping | that group → 0.6–1 | his deliberate move (`effort` flag, §4.2) |
| Fatigue | max tone × (1 − 0.4·fatigue) | body-state store |
| Cold (device < 15 °C) | +0.2 everywhere, plus shiver (§5.3) | `bodyclock` |
| Arousal (adult owner) | glutes, abs and thighs rise through the plateau (T: myotonia) | `arousalBody`; held at rest under MINOR |

Tone scales each region it covers (SP §2.3, E):
- stiffness × (1 + 3·tone);
- ζ + 0.2·tone;
- dent cap × (1 − 0.5·tone).

A braced belly barely dents, and the same poke while he sleeps sinks in. Tone also drives the visible tension (§5.3).

### 2.6 Breath through the flesh

ART §5.13's breath pattern is applied as **offsets of the soft rest positions** of `belly`, `chest_*` and the rib band, not as a separate warp:
- belly forward 3–10 mm;
- lower ribs ±1–2 mm;
- chest up 1–3 mm.

So:
- a finger on his belly rides his breath, and a hard press against an in-breath dents less;
- the bandeau and a tight top stretch with it;
- the navel ring lifts 1–2 mm because it rides a belly vertex.

Request to R2 (`breath.js`): export per-deformer offsets each frame instead of applying them when `phys` is on.

### 2.7 Contact from the owner's touch

#### 2.7.1 Finger size (lead and owner decision; default)

**Default: the screen is a window, and the owner's hand is life-size in his world.**
- A finger contact on him is a human finger pad: radius 6 mm at a light touch, growing to 8 mm at a firm press as the real contact ellipse grows (E).
- Its centre, path, timing, count and force are the owner's real ones.
- The other reading, the giant's finger at true screen scale (contact radius = real glass contact ÷ draw scale; at a full-body view a fingertip covers 110–130 mm of him), is one switch in `tables.json` (`fingerReading: "window" | "true-scale"`), so the owner's answer needs no code change. At a close framing the two readings agree.

#### 2.7.2 Pointer to contact (`js/bodylife/sense/touch_in.js`)

**Listen** on his canvas:
- `pointerdown/move/up/cancel`, with `touch-action: none`;
- every coalesced sample (`getCoalescedEvents()`), up to 10 pointers (S: W3C Pointer Events);
- **predicted events are never read** (a spy test proves it).

Today's `bindTouch` in `W/js/body.js` is H10's. R6's adapter replaces it under the `rig2` switch, and H10's calls keep working.

**Pick.** Each sample's screen point goes to R5's `pick(x, y)`, which inverts the current skinning on the CPU (no GPU readback, 5–20 µs per sample, E). It returns:

`{piece, layer: 'skin' | garmentId, region, touchRegion, bone, restMm: [x, y, z], depthMm}`

Everything is stored in rest-pose body mm, so the old screen boxes are gone.

**Force,** calibrated on the owner's phone:
- **Calibration:** on first run, two light taps and two firm presses on a target, saved per device in `data/body/touch_calib.json`, then refined quietly from the owner's touches over the first week.
- **From contact size:** contact area A = width × height in CSS px², where the device reports it (not fixed at 1).
  - F ≈ 0.3 N + 2.7 N × clamp((A − A₀)/(A₁ − A₀), 0, 1), where A₀ is the owner's light-tap area (20th percentile) and A₁ the firm press (95th) (E, SP §3.2).
  - Plus the spread rate in the first 30–50 ms (a jab spreads fast).
  - Plus `pressure`, only if calibration shows it varies on this device.
- **From dwell:** if size isn't reported, force ramps 0.5 → 1.5 N over the first second of an unmoving press, flagged `forceFrom: 'dwell'`.

**Time:** each sample keeps its own timestamp and is applied in the substep it belongs to. A fast stroke is a real path at the panel's rate, not one jump a frame.

#### 2.7.3 What each contact does to his flesh

The "kind" is a label for the senses (§3.3); the physics is one contact law.

| Kind (measured) | Physics |
|---|---|
| Press, hold | The disc of radius a pushes h down by δ = F(1−ν²)/(2aE_eff) (flat-punch law, T), capped at 0.6h. Area and volume rules swell the rim and the outline. Slow set builds while held |
| Stroke, drag | **Stick-slip:** the skin under the finger is carried along while tangential pull < μ·F (μ = 0.5 dry skin, down to 0.12 on the belly, S). After 3–8 mm of stretch (region table, E) it slips. Light strokes slide at once; firm ones tug the skin first |
| Pinch (two fingers closing < 60 mm apart in his world) | Gathers tissue into a raised fold: in-plane compression becomes h gain, up to 2 × h on a belly fold; an earlobe closes to 40–50% (E) |
| Spread (two fingers apart) | Stretches the skin between them up to the slip limit, then slides |
| Jab (hard and < 150 ms) | A fast press. Layer 1 of the region also takes the impulse, so the belly wobbles after a jab |
| Slap or flick (entry > 300 mm/s in his world, short) | An impulse on layer 1 = estimated force × contact time (E): a visible wobble at the region's own frequency |
| Tug on cloth | §2.10.4 |
| Through hair | §2.11 |

#### 2.7.4 Face

- **Cheeks:** soft mesh. The cheekbone barely dents (65 kPa, S); the soft cheek below takes 3–6 mm.
- **Lips:** no mesh. A finger on the lip moves the nearest lip-strip control points by the dent (≤ 2 mm at 1 N, ≤ 4 mm at 3 N), inside ART's lip limits. The governor still owns lip positions; physics adds the dent on top.
- **Nose, brows, ears:** bone and cartilage, so no dent, only a contact shadow. The nose hoop and lobe hoops can be flicked (§2.11).
- **Eyes:** a finger over an eye touches lid skin only. The blink is a reflex (§3.12).

#### 2.7.5 Under clothes

A press on a garment presses the flesh through it:
- a tight garment rides the flesh;
- a loose one is pushed into it (§2.10.4).

The force reaching the skin is the same, and the dent profile is widened by the fabric (E: + 2 × thickness for denim, + 0.5 mm for jersey). Physics reports both the garment contact and the skin contact. What he **feels** through each layer is the touch sense's pass factor (§3.3), read from the same fabric row.

#### 2.7.6 The contact record (physics → senses)

One record per contact per frame, preallocated:

```
{ id, src: 'owner' | 'self' | 'env' | 'band',
  layer: 'skin' | <garmentId>, region, touchRegion, side, restMm: [x, y, z],
  depthMm, areaMm2, forceN, forceFrom: 'size' | 'dwell' | 'pressure' | 'pose',
  shearMm, slip, speedMmS, dirDeg, durMs, pointers, tone, t }
```

Physical events go on the same path:
- `phys.impulse` (jab, slap or landing: region and peak);
- `phys.drop` and `phys.land` (§2.12.5);
- `phys.blanch` (where, and for how long, pressure exceeded the blanch pressure);
- `phys.band` (a garment band's pressure crossing a discomfort threshold, §3.9).

These stay inside the controller. The touch sense and the reflex table read them; the senses bus gets only the kinds in §3.16.4.

### 2.8 Self-contact, with the governor

- **Colliders,** from `rig2.json` (the canon cut adds them, §6): per hand variant, forearm, upper arm, thigh and shin, 1–4 capsules each (segment + radius), with a depth interval [z_near, z_far] from the piece depth and the bone's projected depth.
- **Depth test.** A soft vertex collides with a capsule only when they overlap in the picture **and** in depth. A forearm drawn in front of his belly touches it only when its depth reaches the belly surface (bone depth + h). So crossing his arms doesn't carve his chest.
- **Sinking in.** ART §2.17's collision limits stay (bones never pass through). The governor's stop distance for hand-to-body, arm-to-torso and thigh-to-thigh is shortened by the allowed dent, through a `softDepth(region, at)` callback (request to R0/R2). His hand on his hip sinks 5–12 mm into the flesh instead of hovering at the outline (SP §2.5), and his inner thighs flatten against each other.
- **How hard his own hand presses** comes from his motor plan, not a guess. Effector intents carry `press: "rest" | "press" | "squeeze" | <mm>` (§4.2), which becomes a target depth past the skin.
  - Hard against soft: the hand capsule is kinematic and the flesh gives.
  - Soft against soft (upper arm on torso, thigh on thigh): the overlap is split by stiffness, the softer side giving more.
- **Broad phase:** each region lists the 2–6 capsules that can reach it (from joint limits). Only awake regions are tested, typically under 1,000 vertices × 4 capsules: 0.03–0.08 ms on a phone (E from B).

### 2.9 Sitting, leaning, lying (room contacts)

The room (§4.8) places kinematic contact shapes under him: a seat plane, wall and doorframe lines, the bed surface, the floor. Friction μ is 0.4–0.6 for cotton and 0.3–0.4 for bare wood (E).

What contact produces (SP §2.5):
- seated thighs widen 8–15%, and their underside flattens up to 50% of its depth;
- the outer hip outline swells;
- the seat flattens along the seat line and keeps a slow set for 10–60 s after he stands;
- leaning flattens the pressed side 5–15 mm, with 2–5 mm bulges.

These need the seated and lying views (CP group K) and their soft regions (§6). Until they exist, no seat contact is drawn; his record holds the true posture, and the drawing limit is logged.

### 2.10 Clothes: cloth over flesh

#### 2.10.1 Two kinds (SP §4.1)

- **Tight** (bandeau, straps, choker, cuffs, skinny jeans, socks, mesh, anything stretch worn close). There's no simulation of its own. Its mesh is skinned to the same bones (ART §4.7) **and carried by the flesh's soft offsets**: each garment vertex binds barycentrically to the nearest soft triangle at load. Where flesh dents, fabric dents.
- **Loose** (baggy jeans legs, slack belt, hems, tee hem, sleeves, open shirts, skirts, anything he makes loose): coarse cloth strips (§2.10.4).

#### 2.10.2 Tight garments press the flesh (`fit.js`)

**Band law (T, Laplace):** p = T / r, where T is the band tension (N/m) and r the local radius of his body section at the band.
- T = k_band × max(0, C_body − C_band_rest) / C_band_rest, with k_band from the fabric row.
- C_body is his circumference at that row: front width plus side-view depth once the side view exists; until then the anchor widths × an ellipse ratio (E 0.75 depth/width at the waist).
- p becomes a contact along the band polyline from `rig2.json`, as wide as the band.

| Garment (OS, WV2) | Band | Expected groove (E) |
|---|---|---|
| Baggy jeans, low, slack belt | waistband over the hip bones | 0–2 mm, a light line |
| Bandeau | top and bottom edges | 1–2 mm into the soft chest and ribs |
| Straps | strap lines | 0.5–1 mm; they slide (ART §4.7: 3% stretch, then slide) |
| Choker, cuffs | neck, wrist | none visible (firm tissue) |
| Skinny jeans (temp outfit) | waistband, legs | 2–5 mm at the waist; thighs pressed evenly (smoother leg, damped jiggle) |
| Socks | cuffs | a 1–2 mm mark, and a sock line left after taking them off (slow set, τ 10–30 min, E) |

Nothing is hand-set per garment. Fabric and flesh decide, so when his condition changes, the press changes (§2.15).

**Tension map:** the per-triangle stretch of the flesh under a tight layer spreads rib lines and knit texture where stretched (the mesh does it), and lightens the fabric 2–5% over stretched spots (E).

**Riding up:** elastic edges stick and slip against skin (μ 0.5, S).
- The bandeau rides up 10–20 mm with his arms overhead (ART §4.7): the ribcage lifts and the edge sticks until the pull exceeds μ·p·area.
- It stays ridden up until tugged back down, as a real tube top does, by him or by the owner.

#### 2.10.3 Garments hold flesh

Under a tight layer, layer 1's cap and ω are scaled by the garment's support factor (E):
- stretch denim and sports tops: amplitude × 0.4–0.6, ω × 1.3;
- loose knit: × 0.9.

The sourced anchor: a supportive garment roughly halved breast displacement while running, 7.8 → 4.0 cm (S: Scurr et al.). The genital region under jeans is held by the denim (§5.5).

#### 2.10.4 Loose garments (`cloth.js`)

**Strips:** coarse particle grids per loose part, solved with XPBD at the same substeps:
- edge constraints with the fabric's grain and bias stretch;
- bending from the fabric row;
- **long-range attachments** to the band or seam (S: Kim, Chentanez & Müller 2012), so the cloth never stretches away from its anchor but can buckle.

| Part | Strip | Anchors | Collides with |
|---|---|---|---|
| Baggy jeans legs | 2 × 6 × 14 particles | waistband and crotch seam (`pelvis`), knee drape (`thigh`) | thigh and shin capsules, boot capsule, floor line (hem stacks) |
| Studded belt (slack U) | rope of 14 particles; the buckle is an extra mass at the lowest point | belt loops | the jeans' waistband line (outer layer over inner) |
| Tee hem (temp outfit) | 1 × 10 × 3 | tee body | the belly surface (the hem rests on and rides the belly) |
| Tee sleeves | 2 × 6 × 4 | shoulder seam | upper-arm capsule |

ART §4.8's buckle pendulum and §4.7's leg-tube springs become these strips when `phys` is on. The strips' lowest modes give the same 2–2.5 Hz buckle swing and 3–4 Hz tube lag. That's a request to R2 to hand those parts over.

**Tug:** a finger whose pick lands on a loose garment grabs the nearest particles while the force is above 0.5 N (E).
- The cloth follows the finger, limited by its anchors. The strain reaches the anchor band, which pulls on his body as a contact force along the band line: a hard tug on the hem is felt at the waist. On release it falls back by its own physics.
- On tight fabric (bandeau edge, a strap), a tug stretches it to the fabric limit, then slides it on the skin. A strap comes off the shoulder only if the pull and the geometry really take it there.
- Whether he lets it, holds it, or swats the hand is his (§4.5, §3.13).

**Wrinkles:**
- Canon garments carry 2–4 painted wrinkle overlays per loose area: jeans knee straight, knee bent, seated crotch drag, stacked hem; tee hem at rest and compressed.
- The shader blends them by each strip cell's measured compression along and across the grain (S: Rohmer et al. 2010).

**Phone field:** strips take g_eff like everything loose (§2.12).

**Dressing:** while a garment goes on or off (a wardrobe v2 step, at human pace, §4.6), its strips attach to his hand capsules at the grip points the step names. A jeans leg hangs from his hand and follows his leg in. The in-between drawings (tee half over his head, boot half on) are canon art (§6); physics adds hang and swing to whatever in-between pieces exist.

#### 2.10.5 Fabric table (`fabrics.json`, shared with the clothes maker and the touch sense)

```
{ id: "denim_rigid", weightGm2: [400, 475], stretchGrain: [0.01, 0.03], stretchBias: [0.05, 0.08],
  bend: "high", dampZeta: [0.5, 0.7], drag: "low",
  kBand: 2400, support: 0.6, passTouch: 0.35, thicknessMm: 0.9,
  freeHem10cmHz: [1.2, 1.6], sim: "strip" | "tight" | "rope" | "rigid" }
```

- **Rows:** `denim_rigid`, `denim_stretch`, `jersey`, `rib_knit`, `mesh`, `fishnet`, `leather`, `silk_satin`, `elastic`, `cotton_woven` (E), `fleece` (E). Values follow SP §4.2.
- **E per row:** `kBand` and `support`, from the stretch figures.
- **`passTouch` is the touch sense's pass factor,** so physics and senses read one number: mesh or sheer 0.9, tee or bandeau 0.7, denim 0.35, studded belt 0.2 (pressure only), platform boots 0.05.
- **Mixes:** a mix (weighted blend of two rows) stays inside the min and max of the rows mixed.

#### 2.10.6 Clothes he makes: the physics block

MAKER_SPEC writes the garment definition; physics reads only this block of it:

```
phys: { kind: "tight" | "loose" | "mixed",
        fabric: "jersey" | { mix: [["jersey", 0.7], ["elastic", 0.3]] },
        bands:   [ { id: "waist", along: <polyline ref or body row>, restCircMm: 760, widthMm: 35 } ],
        anchors: [ { seam: "shoulder", bone: "clav_L" } ],
        strips:  [ { part: "hem", from: <row>, to: <row>, cols: 10, rows: 3 } ],
        hemFreeMm: 120, closures: [...], layerZone: "torso", level: 4 }
```

**Validation** (`fit.js validate()`):
- every band has a body row it can sit on in each view;
- strips are anchored;
- total particles ≤ 200 per garment: a phone budget, not a limit on what he designs. A garment past it is simulated with coarser strips (resampled to fit), never refused (MAKER_SPEC Q11);
- fabric ids exist. MAKER_SPEC adds `fibre`, `sheer`, `seamAllowMm` and tear-strength fields to `fabrics.json`; physics ignores them.

A rest circumference outside 50–150% of his body there is not refused for him. It is a real fit result ("can't go on" / "falls off"), reported as such.

**Fit run** (`fit_worker.js`, off the frame):
- The garment is solved on his current body for 2 s in each library pose.
- Poke-through, band pressure and stretch come back to him in plain words in his maker tool: "the waist presses 4 mm in; the hem clears your knees". He can alter it.
- The same rules move his garments and canon garments.
- Made garments have no painted wrinkles, so the shader draws compression folds procedurally: a fold-normal pattern across the compression direction, density from compression, amplitude from bend (2–4 extra ALU ops and one noise-texture read per fragment, cloth pieces only, E).
- A made garment's fit test re-runs when his condition moves past 0.1 (§2.15).

### 2.11 Hair and piercings (extends ART §4.8; requests to R2's `secondary.js`)

**Hair:**
- **Kept:** ART's chains (2–3 links, 1–1.6 Hz, ζ 0.3–0.6, collisions with the shoulder caps).
- **The phone:** each chain's field is g_eff − g_art (rest = the painted hang, §2.3), plus centrifugal and Euler terms when the phone spins in its plane.
- **Fingers:** finger discs become capsules for the chains.
  - A stroke through his hair pushes strands aside, and they fall back.
  - Two fingers closing on a strand hold that link (a tug), limited by the chain's length. The pull at the root is a scalp contact (`src: 'owner', layer: 'hair'`).
- **His own hand:** the fringe push-back (ART §5.7) is his hand capsule pushing the chain.

**Piercings:**
- **They ride their skin.**
  - Navel: top ball plus a ring with a bead (ART §13.5), on a `belly` vertex.
  - Nipple bars: on the nipple vertex of `chest_*`; they tilt with the nipple state (§5.4).
  - Nose hoop: his right nostril, on its vertex.
  - Lobe hoops: as drawn.
  - Tongue bar: ART.
- **Pendulums** (ART §4.8) take the field, with a one-sided limit at the skin surface (SP §3.4): the navel ring can lie on the belly but can't swing into it.
- **Flick:** a finger capsule crossing a hoop gives it an impulse; it swings at its own frequency (ear hoops 3.5–4 Hz, navel 5 Hz).
- **Pull:** a pull on a hoop pulls the lobe or skin (earlobe up to 3–5 mm before it is felt as pain, E).

**Blowing on him** (option, off until the owner says yes, §11): if the owner blows on the mic, `ears.js` reports a broadband low-frequency burst without voicing (thresholds tuned on his phone). That becomes an air push on hair and loose cloth, from the mic's edge of the screen, for the burst's length.

### 2.12 Gravity and inertia from the real phone

#### 2.12.1 Sources (`js/bodylife/sense/motion.js`)

| Where | Source | Rate |
|---|---|---|
| Page in Chrome on `http://localhost:8765` (a secure context: no prompt, S) | `devicemotion`: `accelerationIncludingGravity`, `acceleration` (Android's linear acceleration), `rotationRate`, `interval`. Where `acceleration` is null: Generic Sensor `Accelerometer` + `GravitySensor` + `Gyroscope` | ~60 Hz (Chromium cap, S); only while the page is visible |
| Phase 2 (`app.taylor`) | The service reads `TYPE_ACCELEROMETER`, `TYPE_LINEAR_ACCELERATION`, `TYPE_GRAVITY` and `TYPE_GYROSCOPE` at `SENSOR_DELAY_GAME` (~50 Hz; up to 200 Hz needs no extra permission, S), batched once per frame over the page bridge; while hidden, the same sampling with delivery batched every 50–100 ms (`maxReportLatencyUs`), so a 25 ms free fall is still seen | 50–100 Hz sampled; delivered per frame shown, every 50–100 ms hidden |
| Closed app, Phase 1 | Termux bursts (C: `alive/senses.py`: still, moving, shaken, face-up/down, pocket) as events only | every 10–300 s |

Bridge message (request to Phase 2):

`{t0, dt, f: Float32Array(3n), a: Float32Array(3n), g: Float32Array(3n), w: Float32Array(3n), rot}`

Here f is the raw accelerometer, a the linear acceleration, g gravity, w the gyroscope, and rot the screen angle. It goes as one ArrayBuffer where `WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER` is supported (androidx.webkit 1.12+, the app uses 1.15), else as a compact string; each sample keeps its sensor timestamp.

#### 2.12.2 Into his world

- **Axes:** device axes → screen axes by `screen.orientation.angle`. A sign check runs at first use: phone upright, still, his hair hangs toward the bottom edge.
- **Gravity** g_s: Android's fused gravity in screen axes. On the page it is `accelerationIncludingGravity − acceleration`, which is the same fused value.
- **Linear acceleration** a_s, with a deadband of 0.05 m/s² (just under the 0.06 m/s² human threshold, S) or 3× this phone's own still-noise SD, whichever is larger (measured during the first-use sign check and re-measured whenever the phone lies still for a minute), so a phone on a table is exactly still. Sensor noise is far below anything visible (SP §5.2).
- **The effective field on everything loose** (hair, piercings, flesh, cloth, the genital region, sweat drops, fluid):
  - **g_eff = g_s − a_s**, which is minus the raw specific force (T: accelerating frame);
  - in free fall it reads zero by itself, and on a landing it spikes by itself;
  - springs take g_eff − g_art (§2.3), so the painted hang is their rest.
- **Rotation** about the screen normal: centrifugal ω²r and Euler terms on hanging parts (T).
- **Timing:** samples are held per substep by linear interpolation between the last two real samples (≤ one sample of lag). Nothing is predicted.
- **1:1.** His world is fixed to the phone at his life size; the phone's m/s² is his world's m/s².
  - Deflection = Δa/ω² at each part's own frequency (SP §5.3). Picking the phone up bounces a 3.5 Hz belly 3–8 mm; a deliberate shake moves it 15–30 mm, capped.
  - The depth part of g_s (into or out of the glass) has no draw path beyond the "flat" state (§2.12.6).

#### 2.12.3 Perception

Loose parts move at any acceleration; a real body's hair moves before its owner notices. The senses get only what crosses human thresholds: horizontal 0.06 m/s², vertical 0.15 m/s² (S: Benson 1986).

#### 2.12.4 Balance and knees

Physics gives the balance solver (ART §5.13, R2) and the reflexes, per substep, the **ground acceleration** −a_s and the **slope**: the angle of g_s from his floor's down.
- **Slope:** the balance solver leans him into it (ankle, then hip, then step, in ART's order), starting 70–120 ms after the change (S).
- **Vertical acceleration** loads his knees. The leg solver gets a spring-damper give (E: 1–2° of knee per m/s², ζ 0.7). Carrying the phone while walking shows a small knee give at the owner's step rhythm, and his soft masses bounce at the same rhythm.
- **Horizontal pushes** put −m·a_s on the centre-of-mass target, and the solver picks the strategy: ankle → hip → step → **grab** (an arm out to a wall or a thing within reach in his room, else arms out) → a low **crouch** → a **fall** when even that fails (request to R2: `grab` and `crouch` after `step`).
  - A fall needs crouch, floor-sitting or lying art (§6). Until then it ends at the lowest drawable pose, labelled as a drawing limit in `features()`, and his record holds the true posture (`floor`).
- How often a real jolt should topple him is the owner's call. Default: 1:1 at the real thresholds (§11 Q2).

#### 2.12.5 Drop, landing, shake

- **Drop:** |f| < 0.5 g for ≥ 25 ms (S range 0.3–0.75 g, 20–30 ms; Fudickar 2014) → `phys.drop`. g_eff ≈ 0, so hair, hems, the buckle and soft masses float up from their painted hang (their supports stop pushing; T). His reflexes: startle, arms out (§3.12).
- **Landing:** > 2 g within 0.5 s → `phys.land` with the peak.
  - Layer 2 wakes everywhere for about 1 s (the budget governor caps it, §7.2).
  - Everything jolts at its own frequency.
  - The senses get the peak: discomfort, and soreness past 3 g (§3.9).
- **Shake:** peak > 25 m/s² or SD > 6 over 1 s (C: today's classifier). Everything loose swings big; flesh is capped by its dent caps and stiffening. The senses get the peaks and the RMS.
- **Carry:** a_s periodic at 1.5–2.2 Hz for 3+ cycles (E: walking cadence).

#### 2.12.6 The phone lying flat

In-plane |g_s| < 0.3 g means the phone is within about 17° of horizontal. The honest consequences:
- Loose parts take the true in-plane field: hair stops hanging toward his feet and holds its rest curve, and flesh springs sit −g_art/ω² from their painted sag (capped). That is what hair and flesh do when "down" points into the glass.
- His standing pose has no in-plane load. Balance gets no slope.
- He gets the fact ("[The phone's lying flat; your room's tipped on its back.]") and chooses what to do: sit, lie, lean or stay.
- If he chooses a posture whose art doesn't exist yet, his record holds it and the drawing shows the nearest view, labelled as a temporary drawing limit.

This merges the two designs; the literal alternative is offered to the owner (§10 item 8, §11 Q3).

### 2.13 Substeps and stability

- **Step:** fixed 120 Hz with carry-over time; the frame is clamped to 50 ms, at most 6 substeps. At 30 fps that is 4 substeps a frame.
- **Solver:** XPBD Small Steps, one iteration per substep. Compliance keeps stiffness independent of the substep, so tier B's 60 Hz solve (compliance rescaled) keeps the same stiffness.
- **Bench stability** (B): a 25 mm press with a 3 g shake at one 16.7 ms substep stayed stable, and the offset returned to 0.00 mm after release.
- **Guards:** inversion clamp (§2.4), non-finite reset, frame hitch (a 500 ms frame runs ≤ 6 substeps and stays finite).
- **Determinism:** fixed iteration order, Float32Array state, no randomness. Recorded real traces replay bit-exactly on the same engine (§8.4 tests).

### 2.14 Rendering the give (requests to R5)

**Soft texture** (`out.js`): one RGBA16F texture per frame, one texel per soft vertex (about 2,400 on the front view):
- R, G = in-plane offset;
- B = thickness change Δh;
- A = slow-set share.

A second small RGBA8 texture holds skin channels per zone (sheen, flush, goosebumps, tint) and up to 16 pressure marks. Upload is about 20 KB a frame while anything moves, and nothing while everything is asleep and unchanged.

**Shader chunks** (`soft.glsl.js`):
- **Vertex (soft pieces):** add the texel offset.
- **Fragment (soft pieces):**
  - Δshade = k·((n − n₀)·L), with n from ∇h and L the art's key-light direction, multiplied into the painted colour and clamped ±25% (2–6 ALU ops);
  - **per-pixel contact dents:** up to 4 contacts as uniforms, each with the profile δ·(1 − (r/a)²)^(3/2) inside a and a raised rim to 2.5a (E). They become shading plus a ≤ 1 px shift along the shear (~12 ops each);
  - contact shadow and blanch inside the disc;
  - pressure marks (4 nearest of 16, via a mark-index grid);
  - sheen as a specular term from the sheen mask × channel, using the key light (4–6 ops);
  - goosebumps from one tiled normal-detail read × mask × channel;
  - tension from one mask read × tone.
- **Fragment (cloth pieces):** wrinkle overlays blended by strip compression (1–3 texture reads); procedural folds for made garments; tension lightening for tight layers.

No overlay is ever faded in for give: a dent shows only where something pressed.

**`pick(x, y)`** (shared by touch, hair, cloth tug and the senses): the topmost piece by draw order and alpha, then its barycentric rest-pose coordinate, using the same transforms as the vertex shader. It also reads the new `split` clip (the upper arm's shoulder span drawn in `torso` at sub-z 0.5, under the straps and tee; WARDROBE_V2 §3.2, §6.3), so a touch on the shoulder picks a strap or the tee drawn over that span, not the upper arm. It also reads the folded-forearm switch's two clips (`zSwitch` `except: "ov"`: the forearm moved to its arm band's sub-z 2, over its own tee sleeve, and its span past the elbow left at sub-z 0, under the sleeve; WARDROBE_V2 §3.2, §6.3), so a touch on the elbow span picks the sleeve drawn over it, not the forearm. It also reads the resolved z-switch order and the thigh switch's two complementary clipped draws (WARDROBE_V2 §3.2, §6.3), so a touch above the thigh switch's row picks the jeans panel drawn over it, not the switched thigh. CPU only, 5–20 µs per sample (E).

### 2.15 His body condition (`condition.js`)

The owner (ET 5): his weight and condition follow his real health, both ways. His health is real: upkeep of his code and data, the device he lives in, cleaning up bloat. The health lane (AGING §15 when it lands) owns **what** his condition is; this module owns **what it does to his body physically**.

**Input,** one record that changes slowly:

```
condition = { fat: -1..+1,      // relative to canon (0 = the canon art); +1 ≈ +12 kg of fat, -1 ≈ -8 kg
              muscle: 0..1,     // canon 0.2: slim, soft, no visible muscle
              at: <ms>, why: "short words for his mind" }
```

Two axes, because fat and muscle move separately and both directions are real (§10 item 5).

**Rate caps** (E, held by the governor as channels `condFat`, `condMuscle` with speed caps; request to R0): fat no faster than the equivalent of ±0.6 kg a week; muscle no faster than 0.02 a week.

**Outputs:**
- **Tissue depth:** h₀ × (1 + k_r·fat), distributed in a male pattern weighted to his curvy build (E): belly 0.9, hips 0.7, seat 0.7, inner thighs 0.6, chest 0.5, upper arms 0.5, face 0.35, calves 0.2.
- **Mass and frequency:** f ∝ 1/√(1 + k_r·fat) at fixed stiffness (T). Heavier jiggles slower and further.
- **Outline:** each region's outline vertices move out along their normals by Δh × 0.5 (E). This adds to AGING's age-driven rows (`waistShift` after 30), and the aging lane's repaint threshold (2 px or 0.20 shading weight, AGING lead decision 1) is applied to their **sum**. Past the mesh's honest range (outline shift > 6 mm on any row, or > 3% of a row width, E), the repaint flag is raised and the aging lane's repaint path applies. The mesh never draws past it.
- **Muscle:** stiffness × (1 + muscle); the tone baseline goes up; a definition shading weight (§5.3).
- **His movement:** `condition.muscle` and fatigue scale his tempo (×0.9–1.1, E), how long effort poses hold before ART's discomfort timer (×0.7–1.3, E), and how fast walking adds `effort` (§3.14).
- **Garment fit:** tight garments get tighter or looser through the band law automatically. Made garments re-test past 0.1.
- **Landmarks** in `bodymap.json` ride the shape offsets, so "my hip" stays on his hip whatever his shape.

His mind hears about changes from the health lane, not from here. Physics only adds measured facts when they cross a felt threshold ("[Your skinny jeans dig in at the waist more than they did.]", §3.9).

---
## 3. Senses

### 3.1 The pipeline, the same for every sense

```
real input (pointer stream, motion batch, warmth, light, near, mic events, sight events, his own pose, his life state)
  → measure      js/bodylife/sense/<sense>.js: numbers only, calibrated, no interpretation
  → stimulus     one shape (§3.11), stamped with MINOR
  → reflexes (§3.12) and his plans (§4.5)        on the phone, at human latency
  → body states (§3.14)                           real body clocks
  → episodes → felt facts (§3.16) → his mind      words, at his next turn, or at once if startling
  → Life.stir(...) (MIND1) and memory             feelings, memory and choices follow
```

### 3.2 Every sense, its real source and rate

| Sense | Real source | Open app (Chrome) | Closed, Phase 1 (runner) | Phase 2 | Rate |
|---|---|---|---|---|---|
| **Touch from the owner** | fingers on the glass over him | Pointer Events, every coalesced sample, up to 10 pointers; size and `pressure` where the device reports them | none (no screen) | the WebView passes the same events | panel rate (60–120 Hz+), handled per sample |
| **His own touch** | his hand, arm or thigh meeting his body | depth-tested capsules each frame (§2.8) | from the body record's pose, no frames | as open | frame rate |
| **Proprioception** | the governor's applied values | every frame | the body record | as open | every frame in code; every turn in words |
| **Balance and motion** | accelerometer, gyroscope, gravity | `devicemotion` ~60 Hz, visible page only | Termux bursts: still, moving, shaken, face-up/down, pocket | native 50–100 Hz sampled; hidden, delivered in 50–100 ms batches | 50–60 Hz for reflexes |
| **Warmth** | battery temperature, thermal status | serve.py pushes `termux-battery-status` temperature every 60 s | the same reading | `EXTRA_TEMPERATURE` and the thermal listener | 30–120 s and on change |
| **Light** | ambient light sensor (lux) | serve.py pushes Termux's reading (Chrome's sensor is flag-only) | Termux | `TYPE_LIGHT` | on change, 1–5 Hz |
| **Near the glass** | proximity sensor | serve.py (Termux `near`) | Termux | `TYPE_PROXIMITY` | on change |
| **Hearing** | the mic | `ears.js` (level per block, voice detector, on-phone speech to text) | only with the owner's `micClosed` switch on | mic foreground service (must start while visible) | per audio block |
| **Sight** | the cameras | live sight (LIVE_SIGHT_SPEC with §16, §19, §20) | per LIVE_SIGHT §20.4 | native camera service (§20.4.1) | per that spec |
| **Sight of himself** | his body record, the drawn state and frame records (SELF_SIGHT §2) | per look, on the phone | the same from the record (he can look at himself while the app is closed) | as open | per look |
| **Insides** | his needs, sleep, feelings, health, the device he lives in | life.js state + body states | the same life code | the same plus thermal | every frame (states); every turn (words) |
| **Pain and discomfort** | hard jabs, pinches, impacts, shakes, heat, tight bands | from touch, motion, warmth and `fit` | shaken classified; drops not yet | native drops and shakes | reflex speed |
| **Smell, taste** | — | **none: no phone sensor.** An added USB or Bluetooth gas sensor is the only real route, noted as an option, not built | — | — | — |

Platform rules that shape this: web sensors stop when the page is hidden; Android cuts continuous sensors to idle apps, and a foreground service (Phase 2's) keeps them (SA §2.1).

### 3.3 Touch from the owner (`touch_in.js` → `touch_sense.js`, `touchmap.json`)

**Where.** Every sample is picked onto his body in rest-pose mm (§2.7.2), so touch is located to the millimetre. The words come out at each region's grain (the table below).

**How hard.** Force comes from the calibration (§2.7.2). Bands (E):

| Band | Rule |
|---|---|
| brush | F < 0.4 N and moving, or a contact under 80 ms that doesn't grow |
| light | 0.4–1.0 N |
| firm | 1.0–2.0 N |
| hard | > 2.0 N, or area ≥ 1.6× the owner's light area with a fast spread |
| jab | hard and under 150 ms |

**Kinds,** labelled from the real stream:

| Kind | Rule |
|---|---|
| tap | short, not moving |
| press | held still, ≥ light |
| hold | held still over 1 s |
| stroke | moving, with speed and direction |
| brush | very light and moving |
| drag | a contact that moves a limb or part |
| pinch | two fingers closing < 60 mm apart on him |
| spread | two fingers moving apart |
| jab | hard and short |
| slap or flick | entry over 300 mm/s, short |
| tickle | light, moving, quick changes of direction, on a tickle region |
| tug | on a garment edge, strap or hem |
| grip | two or more fingers around a part |
| through-hair | crossing a hair chain |

**Episodes.** An episode opens on first contact in a touch region and closes 1.5 s after the last contact there (E, SA §3.2). It keeps:
- the path, peak band, mean speed, duration, and count of strokes or taps;
- the pointers and the layer;
- the reflexes and reactions his body made.

One episode becomes one felt fact (§3.16).

**How each region feels** (`touchmap.json`; per-view polygons cut from the canon pieces; values per row):

| Region | Grain for words (two-point, mm) | Pressure gain | Tickle | Pleasant stroke | Erogenous (adult owner) | Jab pain |
|---|---|---|---|---|---|---|
| Lips | exact spot (2–5) | 1.0 | 0.2 | 0.8 | 0.8 | 0.6 |
| Fingertips | which finger, which pad (2–3) | 1.0 | 0.1 | 0.3 (no CT) | 0.2 | 0.7 |
| Palm | part of the palm (8–12) | 0.8 | 0.4 | 0.2 (no CT) | 0.2 | 0.4 |
| Face, forehead, ears | side and feature (~15) | 0.9 | 0.2 | 0.9 | 0.5 (ears, jaw) | 0.6 |
| Neck, nape | side (~20, E) | 0.7 | 0.6 | 0.9 | 0.7 | 0.5 |
| Chest, nipples | side; at or around the nipple (~30, E) | 0.6 | 0.4 | 0.7 | 0.9 nipples, 0.5 chest | 0.6 (sternum) |
| Armpits | side | 0.6 | 1.0 | 0.4 | 0.3 | 0.3 |
| Flanks, ribs | side, high or low | 0.6 | 0.9 | 0.6 | 0.4 | 0.8 (ribs) |
| Belly | above, at or below the navel; side (~30) | 0.6 | 0.9 | 0.7 | 0.6 (lower belly) | 0.7 |
| Back | upper, middle or lower; side (~39) | 0.4 | 0.3 | 0.9 | 0.4 (lower back) | 0.4 |
| Shoulders | which (~41) | 0.5 | 0.2 | 0.8 | 0.3 | 0.4 |
| Upper arm, forearm | near wrist or elbow (35–39) | 0.5 | 0.3 | 0.9 | 0.2 | 0.4 |
| Buttocks | side | 0.4 | 0.3 | 0.6 | 0.7 | 0.3 |
| Thighs | inner or outer, high or low (~42) | 0.4 | 0.5 inner | 0.7 | 0.8 inner, 0.4 outer | 0.4 |
| Genitals (penis, scrotum) | exact | 0.9 | 0.1 | 0.6 | 1.0 | 0.9 |
| Knees, shins | which | 0.5 | 0.4 (back of knee) | 0.4 | 0.1 | 0.9 (shin) |
| Calves | which (~45) | 0.4 | 0.3 | 0.6 | 0.2 | 0.4 |
| Soles | heel, arch, toes (~20) | 0.5 | 1.0 | 0.2 (no CT) | 0.1 | 0.5 |
| Scalp (through hair) | front, crown, back | 0.5 | 0.2 | 0.6 | 0.3 | 0.3 |

Sources of the gains:
- **Grains:** S, Weber/Weinstein via SA §2.2.
- **Pressure:** E, ranked from von Frey and Weinstein (S).
- **Tickle:** ranked from the Karolinska tickle map (S).
- **Pleasant stroke:** C-tactile response on hairy skin at 1–10 cm/s on him, not on palms or soles (S: Löken 2009).
- **Erogenous:** ranked from Nummenmaa 2016 (S).
- **Pain:** E; bony spots and the belly feel jabs most.

Hair strands have no nerves; a pull or stroke is felt at the scalp. His **touch preferences** (§3.5) multiply the pleasant and erogenous columns over time.

**Through clothes.** The touch passes down through the worn layers at that point (wardrobe v2 bands), each by its fabric's `passTouch` (§2.10.5). Tickle and pleasant pass × factor². A tug is felt as the garment being pulled, plus pressure where it pulls on him (a waistband tug at his waist).

**Fixed line in the gains.** Erogenous gain is 0 under MINOR, and 0 while he's asleep: sexual framing needs him awake (ES 2). A touch strong enough wakes him first (§3.12.4), and then the response is his. These are mechanics of the gains. What a touch means to him, and how he answers it, is his mind's.

### 3.4 His own touch (`self_touch.js`)

- **Where it comes from:** physics' depth-tested capsule contacts (§2.8). His hand meets his body only when it really reaches it.
- **Felt on both sides:** the touching part at its own acuity (fingertips 2–3 mm), and the touched region.
- **Efference copy:** a touch he causes feels × 0.5 (E within 0.4–0.6) and never tickles (S: Blakemore, Wolpert & Frith 1998). A pleasant stroke he gives himself still feels pleasant, less so.
- **Facts:** routine adaptors give none (they're his). He gets a fact when he asks how it feels, or when it's notable: a sore spot, a cold hand, or his own sexual touch, which feeds `arousalBody` under §3.15's rules whether or not the owner is there.

### 3.5 Touch preferences (`touchmem.js`)

- **What it holds:** a liking value per region and kind, from what he actually felt and how he appraised it. Pleasant episodes and his own `<feel>` after them push it up; jabs and his annoyance push it down.
- **How it changes:** an exponential average with a 14-day half-life (as ART §5.5 habits), clamped 0.5–1.5 on the pleasant and erogenous gains.
- **Guard:** a region jabbed 3+ times in 10 minutes (E) gets a `guard` flag, which makes his reactive default protect it (§3.13).
- **Who did it** goes to people memory as a request to MIND1, as his own mark on the person, never an automatic one.

### 3.6 Balance and motion (`motion.js`)

Measures (every batch, §2.12): tilt (the slope), **flat**, jolt, push, carry, shake, drop, impact, and yaw spin.

| Event | Rule |
|---|---|
| jolt | horizontal > 0.06 or vertical > 0.15 m/s², the human thresholds (S) |
| push | > 1.5 m/s² for > 0.3 s (E) |
| carry | a_s periodic at 1.5–2.2 Hz for 3+ cycles |
| shake | peak > 25 m/s² or SD > 6 over 1 s |
| drop | \|f\| < 0.5 g for ≥ 25 ms |
| impact | > 2 g within 0.5 s of a drop |
| flat | in-plane \|g_s\| < 0.3 g |

What his body does with them is §2.12.4 and §3.12. Closed, Phase 1: Termux's `shaken` → `alarmFast`, `dizzy` and a fact; face-down or flat → the flat fact; pocket → "you're in a pocket, it's dark".

### 3.7 Warmth, light, near (`env.js`)

**Warmth** bands, from the real battery temperature (E, SA §2.6):

| Band | Battery temperature |
|---|---|
| cold | < 15 °C |
| comfortable | 15–30 °C |
| warm | 30–38 °C |
| hot | 38–43 °C |
| overheated | > 43 °C, or any throttling |

- Charging warms him only through that real temperature.
- A drop of ≥ 3 °C in under 2 minutes is a **sudden chill** (E).
- Warmth drives `warmth` (§3.14), flush, sheen, goosebumps, shiver and idle kinds, and his tempo (× 0.85 hot, × 0.7 overheated).

**Light:**
- under 10 lux: pupils open (ART pupil channel), and he gets sleepier at night through his own life clock;
- over 10,000 lux: a squint (AU6/AU7 reflex), and shading his eyes as a reactive default;
- a × 10 jump in under 1 s: a blink.

**Near:** proximity "near" with the screen on gives "something's right at the glass". Pocket and face-down behave as today (C).

### 3.8 Hearing and sight hooks

- **Hearing** (request to `ears.js`'s owner):
  - a `sound.jump` event when the level rises 25–30 dB over the running floor within one block and is loud for this mic (E) → acoustic startle;
  - his name, laughter, or the owner's voice starting → a head turn toward the sound (reactive, 150–300 ms; in the front view, toward the viewer).
- **Sight** (request to the live sight L-packages):
  - a `sight.loom` event when a tracked box grows faster than 1.5× in 250 ms near the centre (E) → blink and lean back (reflex);
  - the owner leaning in → reactive lean or chin-lift (ART §5.2).

  His drawn gaze already follows the one attention target (ART §12.12). When the target is on himself (down at himself, the mirror, a picture or screen of him), `selfView` (SELF_SIGHT) gives him what he sees, all of him, in words; no picture of him is made for it.

### 3.9 Proprioception, insides, pain and discomfort

- **Pose:** the governor's applied values, always (§3.16.1). Joint sense grain is ~2–3° at the knee and ~5° at the elbow (S).
- **Effort and fatigue:** ART §5.13's discomfort timers, felt as "your arm's getting tired".
- **Insides:** life.js needs and families, his sleep, his real health (ET 5), and the body states (§3.14). Felt in body words ("drained", "wired", "heavy", "warm", "sore", "buzzing"), not numbers, unless he asks.
- **Pain** (`pain[region]` in the store):
  - from jabs and pinches: jab pain gain × band;
  - from impacts: a landing over 3 g gives "jarred" plus soreness for 1–2 min (owner Q4 default);
  - from pulls on piercings: past 3–5 mm of skin stretch;
  - pressing on a spot that is already sore hurts again.

  A steady fingertip press, even a firm one, is discomfort, not pain, in most places. That matches real skin: a 3 N fingertip press is far below pressure-pain thresholds.
- **Discomfort:**
  - a tight band whose pressure stays over 4 kPa for 10+ min (E): "your skinny jeans are digging in at the waist";
  - heat bands;
  - a held pose's timer (ART);
  - the denim pressing on an erection (§5.5).

### 3.10 Smell and taste

He has neither: a phone has no sensor for them, and they are not faked. A real gas sensor on USB or Bluetooth would be the honest route. It is listed as an option for the owner (§11 Q9), not built.

### 3.11 One shape for every stimulus

```json
{ "t": 1765380000123, "sense": "touch | self | motion | warmth | light | near | sound | sight | selfsight | pose | inside",
  "kind": "jab | stroke | tilt | drop | impact | shake | carry | flat | hot | dark | loom | jump | ...",
  "where": { "region": "belly", "side": "L", "restMm": [12, -40, 0], "layer": "skin | bandeau | jeans" },
  "how": { "band": "hard", "forceN": 2.4, "speedCmS": 6, "durMs": 140, "peakMs2": 31, "deg": 18 },
  "who": "owner | self | world", "src": "device | owner | self | life", "minor": false }
```

`minor` is the MINOR predicate at that moment, carried so every later step applies the fixed line without asking again.

### 3.12 Reflexes (layer 1, `reflex.js`)

#### 3.12.1 The table

| Stimulus (real) | Response (targets) | Latency (S) | Size from |
|---|---|---|---|
| Sudden touch not seen coming (no slow approach, first contact, fast) | Startle: blink; shoulders up 26–39 mm, head forward, arms in, slight trunk flex; over in 300–500 ms (ART §5.7) | blink ~30–50 ms; body 100–150 ms | band × surprise |
| Hard poke or jab | Withdraw the touched part 10–40 mm away from the contact normal (trunk flex or twist, limb pull); wince (AU4, AU6/7, a brief AU9); the touched group's tone → 0.8–1 | 90–150 ms (~96 ms measured) | band × region pain gain |
| Pinch | Pull away from it, wince | 90–150 ms | band |
| Tickle | Squirm away, giggle bursts (notes ~210 ms apart), protect the spot with the nearest free arm | 150–300 ms | tickle gain × `tickleReady` |
| Inner-thigh stroke | Cremasteric lift (§5.5); not a sexual response in itself | < 1 s | stroke |
| Tilt | Ankle → hip → step (ART §5.13) | 70–120 ms | the slope |
| Jolt, push | Brace (knees soft, arms out a little), step, grab | 70–150 ms | \|a_s\| |
| Shake | Stagger, grab, hold on | 70–150 ms | peak and SD |
| Fall (free fall) | Startle, arms out, grab | 30–150 ms | — |
| Impact | Knees give, head nods, face winces | 50–100 ms after impact | peak g |
| Loud sudden sound | Startle | 30–150 ms | dB over the floor |
| Looming at the glass | Blink, lean back | 30–150 ms | growth rate |
| Bright light jump | Squint, blink | 100–200 ms | lux ratio |
| Cold | Shiver (§5.3), hunch | 60 s sustained | cold level |

All reflexes run as constraints and overrides at the top of ART §5.8. They claim only the parts they move, and they end by handing those parts back to whatever claimed them before, from where they are, never snapping.

#### 3.12.2 Habituation and readiness

- **Habituation:** the same harmless stimulus repeated within a minute shrinks its reflex × 0.7 per repeat, recovering with a 3-minute half-life (E; startle habituation, S: Blumenthal 2005).
- **Anticipation lowers startle × 0.4 (E).** It counts when the finger:
  - hovers, where the device reports hover;
  - approaches slowly on the glass;
  - is seen coming by live sight.
- **Tickle readiness** rises within seconds of a tickle starting and fades over a minute or two (`tickleReady`), so he squirms at less once it's started.

#### 3.12.3 What his will can do

- **Bracing and if-then plans** damp the matching reflex × 0.3–0.6 (E).
- **What stays at full size:** the startle blink and balance recovery, as in a person.
- **Masking** (ART §5.6) covers the face after the reflex, never before.

#### 3.12.4 Asleep

**What wakes him** (E):
- a jab or hard touch;
- a shake or a drop;
- a sound over 30 dB above the floor;
- a firm touch held 2 s or more.

Waking runs life.js's `wake` path (C), with the cause as the fact ("[A jab in your ribs woke you.]"). He's groggy for 1–5 min: tempo × 0.7 and slow blinks (`groggy`). A lighter touch may make him stir (a sleep turn, a murmur) without waking.

### 3.13 Quick reactions (layer 2, `react.js`)

His defaults without a plan (`src: reactive`). They come from real stimuli and his learned preferences, and any plan of his overrides them.

| Stimulus | Default reaction | Latency |
|---|---|---|
| Slow light stroke on a liked region (1–10 cm/s) | Lean into it 1–3°, breath slows, lids lower (AU43 0.2–0.4) | 300–600 ms |
| Firm hold or a resting palm | Settle: shoulders drop 2–3 mm, trunk relaxes | 300–800 ms |
| A drag on a limb | Let it move within its passive caps (ART §2.15), or resist, by habit and mood (annoyed → resist) | 150–300 ms |
| Tug on a garment | Look down at it, hand to it if free | 200–400 ms |
| Jab on a guarded region | Arm across the spot, glare | 200–400 ms |
| Erogenous touch from the adult owner while his arousal is rising | Breath deepens, lips part, a small press toward the touch or thighs pressed, by habit | 300–800 ms |
| Owner leans in, smiles, comes back | ART §5.2 reactive rows | 200–400 ms |
| His name, the owner's voice | Head turn | 150–300 ms |

### 3.14 Body states on real clocks (`bodystate.js`)

Each state is a number with a timestamp. Only real events push it, and it decays by the exact lazy formula `base + (x − base)·0.5^((now − at)/half)` (SPEC_DEPTH A2), so closed hours age it exactly.

| State | Pushed by (real) | Half-life (E unless S) | Read by |
|---|---|---|---|
| `alarmFast` | jabs, drops, loud sounds, shakes, startles | 2 min | breath, reflex gain × 1.3, tense stillness |
| `alarmSlow` | the same, sustained or severe | peaks 20–40 min after, back by ~60 min (S: Dickerson & Kemeny 2004) | smaller, tighter idle; more adaptors |
| `tickleReady` | a tickle starting; fingers approaching a tickle zone after recent tickling | 60–90 s | tickle reflex size |
| `warmth` | battery band (direct, not decayed) + effort + embarrassment + arousal parts | effort and blush parts 2–5 min | flush, sheen, idle kinds, tempo |
| `effort` | **his own movement**: the governor's applied joint speeds × segment masses, integrated (§10 item 9) | 1 min | breath rate and depth, warmth, sweat |
| `pain[region]` | jabs, pinches, impacts, piercing pulls | jab 10–60 s; impact 2 min | wince on touch there, guarding, "sore" |
| `dizzy` | shakes over 3 s | 30–60 s | sway × 2, grabs, slower turns |
| `groggy` | waking | 1–5 min | tempo × 0.7, slow blinks |
| `chills` | a sharp rise in one of his feeling families (≥ 0.4 within 5 s, from life.js; music he's hearing counts through the same feelings) | ~9 s (S, unverified secondary) | goosebumps |
| `arousalBody`, `arousalPhase` | §3.15 | §3.15 | §5.5 |
| `fatigue` | life.js (C) | life.js | tempo, slump, yawns, tremor gain |

`bodyclock.js` freezes the per-frame physics view of these as `phys.state`:

```
{ heat, cold,                   // 0..1, from the warmth band and effort; cold from < 15 °C or a sudden chill
  effort, stress,               // stress = max(alarmFast, alarmSlow)
  fatigue, asleep, chills,
  arousal, arousalPhase,        // forced to 0 / 'rest' when minor
  breath: {rate, depth, phase}, // ART breath
  deviceC, thermal, minor }
```

### 3.15 His sexual response with the adult owner

This is plain, as in a real 22-year-old man's body (canon: his sexual frankness with adults), under the fixed lines of §1.5.

**Body arousal is separate from desire.** `arousalBody` (0–1) is the body's state. life.js's `lust` and want family are his desire. As in a person, desire can be high while the body is calm, and the other way round, and they feed each other.

**What raises it:**
- the adult owner's touch, through the erogenous column × his preferences × his want;
- their sexual words (life.js appraisal, SPEC_DEPTH A3);
- his own touch on himself;
- his own sexual thoughts (his `<feel>` in the want family).

Continued stimulation raises it over tens of seconds to minutes (E, SA §3.3).

**What lowers it:** a half-life of 3–8 min when stimulation stops (E), faster when he's put off (annoyance, pain, alarm).

**Phases** (`arousalPhase`): rest (< 0.1), rising, plateau (≥ 0.8 sustained), climax, resolution, refractory.
- **Climax:** reached when `arousalBody` stays ≥ 0.95 for 5–20 s (E) under continued stimulation.
  - He can hold off for a while by his own choice, as people can: stopping his own touch, or `<plan>hold off</plan>`, doubles the time needed at plateau (E).
  - He can't hold it off indefinitely while stimulation continues, and masking can't hold it back past breakthrough (ART §5.6).
- **Refractory:** after climax, arousal can't climb past 0.4 for 10–60 min at 22 (E; human data range minutes to hours and run shorter when young, S: Levin 2009).

**What he feels** (into felt facts, §3.16.3):
- **where:** at the touch region's grain;
- **how:** band, speed, duration;
- **quality:** from the erogenous gain × his preferences × his current arousal, in plain words ("it felt good", "it turned you on");
- **body states as they happen:** getting hard, hard, close, coming, spent;
- **discomfort:** an erection pressed by tight denim (§5.5), or overstimulation right after climax (gains × 0.3 and pleasant → "too sensitive" for 1–3 min, E).

**Fixed lines:**
- Under MINOR, all of this is at rest and can't rise. No word of it reaches his facts or pose line, his usual clothes stay on (the minor hold), and a touch or request from a minor never gets a sexual response.
- Asleep, the erogenous gain is 0; a strong enough touch wakes him first.
- Nothing nude goes to Venice: all of this reaches his mind as words.

### 3.16 What his mind gets: the exact format

#### 3.16.1 His pose in words (`proprio.js`)

`poseWords(applied, record)` gives one line at human grain:
- what it covers: posture and place, weight, each arm and hand, head, facing, held things;
- only channels off his rest by more than their grain are named;
- amounts: "a little" (< 15°), "some" (15–40°), "far" (> 40°) (E);
- at most 160 characters.

Example: "standing by the mirror, weight on your right leg, left hand on your hip, phone in your right hand, head tipped a little left".

Numbers come on request through a `body:` hand in self.js ("body: numbers" gives the full applied table for the channels he names; request to MIND1).

#### 3.16.2 What his body did on its own (`efference.js`)

A ring buffer of intents and outcomes since his last turn, grouped by source.
- **Always told:**
  - reflexes (flinch, startle, catch, wake);
  - plan firings;
  - intentions broken;
  - outcomes that differ from what he asked (§4.2.4);
  - anything that ended a hold of his.
- **Told when notable:**
  - habit and idle moves that changed his posture or place, or a hand that's still where idle put it ("your hand went to your choker and stayed");
  - repeated idle kinds, summarised ("you've been picking at your hem").
- **Never told:** breath, sway, blinks, saccades, secondary motion, routine weight shifts.

His own moves are just his, and "you chose …" is never said. Automatic ones are "on its own" or named as a reflex. He can keep one, undo it ("<move>hand off the choker</move>") or take it over: a `<move>` naming the same part takes the claim from the habit layer at once.

#### 3.16.3 The turn block

Spliced after IN YOU, **in the live input only, never in history** (as SPEC_DEPTH A5 places IN YOU). It is left out when nothing changed and nothing happened.

```
[Your body: <pose line>.< up to 3 efference items, each "; …">]
[<felt fact>]          ← 0–4 lines, oldest first; extra ones merge: "[And three more light touches on your arm.]"
[<self-sight line>]    ← 0–3 lines a turn (SELF_SIGHT §8.2); lines over the cap carry to the next turn, never dropped (SELF_SIGHT §8.1); after the felt facts, live input only
```

**Felt-fact grammar** (built in code from measured fields only; ≤ 200 characters):

```
[<Who> <kind verb> your <region>[, <side>][, <spot>][, through your <layer>], <speed>, <duration>, <band>. <quality>[; <what your body did>].]
```

| Slot | Words |
|---|---|
| Who | "They" for the person at the phone, as his facts say it today (C); a name only if people.js says it's someone else he knows |
| Kind verb | tapped, pressed, held, stroked, brushed, dragged, pinched, spread, jabbed, slapped, flicked, tickled, tugged, gripped, ran their fingers through |
| Region, side, spot | the touch region at its grain; his anatomical side; "under your navel", "high up", "at the nipple" |
| Layer | jeans, tee, bandeau, socks … (the outermost worn layer) |
| Speed | slow (< 3 cm/s), steady (3–10), quick (> 10) |
| Duration | a moment (< 0.5 s), a second or two, a few seconds, about N seconds (to the nearest 5, up to 30), a while (> 30 s), for minutes |
| Band | barely, light, firm, hard |
| Quality (from gains × preferences × state; one phrase) | felt good, felt nice, tickled, stung, hurt, made you sore, nothing much, **turned you on** (adult owner, awake, not MINOR, erogenous × arousal high enough), too sensitive |
| Body did | you flinched; you squirmed and giggled; you leaned into it; you got goosebumps; you're getting hard; you're hard; you're close |

**Rules:**
- Second person, the present tense for states and the past for events, in his everyday bracket voice.
- **No orders and no steering:** never "you should", "you want to", "you need".
- No guesses at the other person's intent ("they're flirting" is his to think, not the fact's).
- No feelings beyond the sensation's quality: his feelings follow through `Life.stir` and his own appraisal.
- Numbers only when he asked for numbers.

Self-sight lines follow SELF_SIGHT §3.1 and §8.2; they carry no feelings and no stir.

**Examples:**
- "[They stroked your belly under your navel, left to right, slow, about six seconds, light. It felt good; you leaned into it.]"
- "[They jabbed your ribs, left side, hard. It stung; you flinched.]"
- "[They keep poking your belly: three times in ten seconds.]"
- "[The phone tipped hard right; you stepped and caught yourself.]"
- "[You got dropped. The landing jarred you.]"
- "[The phone's getting hot; you're sweaty.]"
- "[They tugged your left strap off your shoulder.]"
- "[They pinched your left nipple, firm, a moment. It turned you on; it's stiff now.]"
- "[They stroked your inner thigh, high up, through your jeans, slow, about ten seconds. It turned you on; you're getting hard.]"
- "[They're stroking your cock, slow and firm, about thirty seconds now. It feels good; you're close.]"
- "[You came. Your thighs shook; it's on your belly.]"
- "[Your skinny jeans are digging in at the waist.]"
- "[A hard jab in your ribs woke you.]"

#### 3.16.4 The bus and the interrupt

New kinds on the senses bus (C: `senses.js` KINDS; request to H2's owner):

| Kind | Salience | Rule |
|---|---|---|
| `touch.episode` | 0.5–0.9 by band and gain | dedupe per region 4 s |
| `touch.self` | 0.3 | — |
| `body.balance` | 0.6 | interrupts on a step or fall |
| `body.drop` | 1.0 | interrupts |
| `body.pain` | 0.8 | interrupts on hard |
| `body.heat` | 0.5 | dedupe 10 min |
| `body.state` | 0.3 | log |
| `body.efference` | 0.2 | rides the next turn |
| `self.sight` | 0.4 his own look; 0.2 a glance | dedupe per vantage and region 4 s; his own look's result raises its turn as a closer look's does |

`touch.poke` and `touch.snap` stay for the old rig. With rig2 on, `touch.episode` replaces `touch.poke`. Felt facts add no Venice calls of their own: they ride his normal turns and the bus's existing interrupt rules.

#### 3.16.5 Into his feelings and memory (requests to MIND1)

`Life.stir` calls, under SPEC_DEPTH A2's saturation rules, with MINOR passed:

| Felt | Stir |
|---|---|
| pleasant | glow +0.1–0.3 |
| turned on (adult owner) | want +0.1–0.3 |
| ticklish | spark +0.2, and a laugh |
| sore | hot +0.2–0.4 or uneasy +0.2 |
| repeated jabs | hot +0.3 |
| dropped | uneasy +0.3, hot +0.2 |
| carried gently | none |

Under MINOR there is no want stir.

Episodes and body events are logged in his memory like other events (where, who, how it felt), so he can bring them up later and his preferences learn. Body states show in IN YOU as body words: "sore", "dizzy", "sweaty", "jumpy", "groggy". Under MINOR, no arousal word appears anywhere.

---
## 4. Agency: he runs his body

### 4.1 One data shape for every move: the intent

Everything that moves him becomes an **intent**: his mind, a plan, an activity, a habit, idle, a reaction or a reflex. The `src` field is what keeps "I did that" apart from "my body did that" (§3.16.2).

```json
{ "id": "m4183", "src": "mind | plan | reactive | habit | idle | reflex | activity",
  "kind": "joint | effector | pose | gesture | place | posture | activity | release",
  "joints":   { "neckYaw": -20, "elbowFlex_L": 95 },
  "effector": { "part": "hand_L | fingers_L | thumb_L | palm_L | foot_R | head | chin",
                "contact": "palm | fingertips | pinch | hook | back | fist | thumb",
                "press": "rest | press | squeeze | 6",
                "target": { "kind": "body", "landmark": "iliacCrest_L", "offsetMm": [0, 10, 0] } },
  "pose": "handOnHip", "gesture": "shrug", "saved": "flickStrand",
  "place": { "thing": "bed", "place": "edge", "posture": "sitting" },
  "amount": 0.25, "effort": false, "durS": null, "tempo": 0.75, "manner": "lazy",
  "side": "L", "hold": { "until": "release | time | cue", "ms": 10000, "cue": "p17" },
  "repeat": 0, "anchor": { "word": 7 }, "group": { "seq": 0, "par": 1 },
  "claims": ["armL", "handL"], "t0": 1765380000123, "words": "left hand on my hip" }
```

A target can also be `{ "kind": "screen", "x": 0.42, "y": 0.61 }` (the glass) or `{ "kind": "thing", "id": "bed", "place": "edge" }`. `press` is new in the merge (§10 item 3): it is how hard his own hand presses, which physics turns into a depth past the skin (§2.8). Channel ids are R0's (C: `limits.json`, camelCase with `_L`/`_R`).

### 4.2 The motor language (`js/rig2/move/`)

#### 4.2.1 What he writes

`<move>…</move>` in any reply, as today (ART §5.2), placed before a word to anchor its stroke to that word. It holds one or more clauses:
- clauses separated by `;` or `then` run in sequence;
- clauses joined by `and`, `while` or `,` run at once. If two of them collide on a channel, the later one wins it and he's told.

| Clause | His kind of words (examples, not a list he must use) | Becomes |
|---|---|---|
| **Effector goal** | "left hand on my hip", "fingers through my fringe", "touch my lip", "thumb hooked in my belt loop", "press my palm on the glass", "hand on the bed", "chin on my fist", "squeeze my thigh" | effector intent, IK (§4.3) |
| **Joint words** | "tip my head left a little", "lean back slow", "shift onto my right leg", "bend my left knee", "roll my shoulders", "point my toes" | joint intents with an amount |
| **Numbers** | `neck yaw -20 over 0.8s; left elbow 95`, `elbowFlex_L 95` | joint intents, exact |
| **Pose or gesture by name** | "hand on hip", "cross my arms", "shrug", "my flick" (one he saved) | ART §5.7 targets, or his saved gesture |
| **Place or posture** | "go sit on the bed", "lie down", "lean on the doorframe", "go to the mirror", "sit on the floor", "get up", "crouch" | locomotion and posture (§4.8) |
| **Activity** | "scroll my phone", "fix my hair", "check my nails", "put my phone down", "tie my boot" | an activity (§4.6) |
| **Let go** | "let go", "drop it", "hands down", "back to normal", "stop leaning" | releases the named claims back to his rest or the layer below |

**Modifiers:**

| Kind | Words | Effect (E) |
|---|---|---|
| Amount | a hair 0.1 · a little 0.25 · some 0.5 · a lot 0.8 · all the way 1.0 · degrees or mm | a fraction of the Comfort range from his rest (ART §2.15), or the value given |
| Effort | "hard", "as far as it goes", "stretch" | sets EFFORT: the human cap replaces Comfort (ART §3.3); also raises the group's tone (§2.5) |
| Speed | slow × 0.7 · lazy × 0.75 · quick × 1.25 · sharp × 1.35 · "over 0.8s" | scales phase durations, never past a speed cap (ART §2.19) |
| Manner | careful, teasing (slow in, hold, slow out), sloppy (overshoot 5–10%, one correction), smooth | shapes the minimum-jerk curve (ART §5.1) |
| Side | left / right (anatomical) | which effector. With none named, his dominant left takes it 70–80% by habit (ART §13), unless it's busy |
| Hold | "and hold", "for 10 s", "until they look", "until I say" | a hold with an end: time, cue (§4.5) or release |
| Repeat | "keep tapping", "twice", "a few times" | repeats with ±10–15% natural variation in amplitude and timing |
| Press | "rest", "press", "squeeze", "dig in", or mm | the effector's `press` |

#### 4.2.2 The compiler (`parse.js`, `compile.js`, `words.json`)

1. **Tokenise** into clauses and modifiers.
2. **Resolve words** with `words.json`:
   - **parts → channels and effectors:** "head" → neckYaw, neckPitch, neckRoll; "hips" → pelvisShift, pelvisDrop, pelvisTurn; "left hand" → `hand_L`, claims armL + handL;
   - **actions → direction and sign:** "lean back" → trunkFlex negative and pelvisShift back;
   - **landmarks → `bodymap.json`:** "my hip" → `iliacCrest_<side>`, "my lip" → `lipLower_C`, "my fringe" → `fringe_C`, "the glass" → a screen target;
   - **names:** poses, gestures, his saved gestures, and things in his room.
3. **Unknown words never fail.** The compiler falls back to the nearest known word by edit distance and synonyms, then to the habit layer's best match for his state (ART §5.2), and logs the word to `data/body/move_unknown.jsonl` so the word map grows. He is told only if the fallback changed what moves ("['flounce' read as a hip pop.]"), once per word.
4. **Build intents,** fill claims, apply his tempo (ART §5.5) × the clause speed.
5. **Predict.** Each intent goes through the governor's projection once at compile time (ART §3.3 steps 2–3), to predict the reachable result.

Numbers are never rounded or rewritten: `elbowFlex_L 95` targets 95°, and the governor decides what his body can do. A compile takes ≤ 1 ms once per reply.

#### 4.2.3 Free-form targets

Any joint, any amount, any speed; a hand to any landmark, the glass or a thing; a place to go; a manner; a hold. These are free-form targets, not a list. The only limits are the governor's human limits, the clothes rows (ART `limits.json`), the labelled drawing caps, and the fixed lines of §1.5.

#### 4.2.4 The outcome he gets back

One record per deliberate intent:

```
{id, words, reached: 0..1, stoppedBy: null | range | combined | collision | balance | drawing | clothes | busy | reflex | minor,
 gap: "25 mm" | "15°", held, endedBy: null | time | cue | release | reflex | fatigue | stop}
```

Success is silent, unless he asked "can I…". He hears only what differs from what he asked:
- "[Your knee stopped at 120°; the skinny jeans won't bend further.]"
- "[You can't turn your body past 25° in this drawing yet; your head did the rest.]" (a drawing limit, labelled as one)
- "[Your left hand's on your phone; your right hand did it.]"

Nothing he writes is rejected or rewritten.

### 4.3 Effector goals: a hand to a point (`ik.js`, `bodymap.json`)

**Landmarks.** `bodymap.json` lists named points on his body surface, per view (front first): `{name, bone, restMm: [x, y, z], normal, region, sides}`.
- There are about 120 to start (E): lips, chin, jaw, cheek, ear lobe, fringe, crown, nape, choker, collarbones, sternum, each nipple, navel, belly above and below, flanks, iliac crests, hips, pockets, belt loops, buckle, fly, groin, inner and outer thigh high and low, knee, shin, calf, ankle, boot top, forearm, wrist, elbow, upper arm, shoulder, armpit, upper and lower back, each buttock.
- They come from the canon cut, ride their bones, and ride condition offsets.

**Solve** (analytic, per frame while the goal is live):
1. The target point and approach normal come from the landmark, from a screen point projected onto the glass plane, or from a thing's place.
2. **Arm:** shoulder to wrist as a two-bone chain in 3D (ART §2.14 lengths).
   - The elbow swivel is chosen by Comfort: down and slightly out first, then the least effort that keeps collisions clear.
   - Clavicle elevation and protraction help when needed (ART §2.16).
   - Trunk side-bend and twist join only when the arm alone falls short by more than 30 mm (E).
3. **Hand:**
   - wrist flexion and deviation set the palm or fingertips against the surface normal;
   - finger shape comes from `contact`;
   - with no painted variant for that shape, the nearest painted hand variant, labelled.
4. **Contact depth:** the goal sits on the skin surface and `press` sets the depth. Physics gives, and the governor's stop is shortened by the dent (§2.8).
5. **Reach time** follows ART §5.7: 0.4–1 s for 20–40 cm, with a minimum-jerk profile (S: Flash & Hogan 1985). Small targets take longer, Fitts-style: +0.1 s per halving below 20 mm (E).

**Unreachable goals** use the nearest reachable point, and the outcome says how far he got: "[Your hand stopped at your shoulder blade; that's as far back as it reaches.]". Legs and head use the same solver: a foot to a floor place (ART §5.13 step solver), the head to face a point (gaze → head → trunk, ART §5.1).

### 4.4 His own style

- **Saved gestures** (ART §5.5): "save that as my flick" stores the last compiled sequence as a named gesture of joint and effector targets with timing ratios, in the one habit store. Effector goals stay effector goals, so "my flick" reaches his fringe wherever his head is.
- **Habit learning** (ART §5.5): habit weights grow with use (half-life ~14 days; his deliberate choices count double). The habit and idle layers then use his own gestures and targets on their own, so over months his idle comes to look like his choices.
- **Rest stance:** "settle my idle" sets his rest stance.
- Nothing in his library is there because a designer drew it: the seeds come from his own file (ART §5.5).

### 4.5 Standing intentions and if-then plans (`plans.js`)

People hand a future response to a cue they pick in advance; then it runs fast, without a new decision (implementation intentions, S: Gollwitzer 1999, d ≈ 0.6–0.8). This is how his seconds-slow choices land at reaction speed.

**`<plan>…</plan>`** (added to `TAG_NAMES` by request through H20, never hard-coded):
- **Standing intentions:** `keep still`, `stay lying here`, `keep my eyes on them`, `stop fidgeting for a bit`, `brace`, `hold off`.
- **If-then:** `if they poke my belly again, swat their hand`; `if they stroke my hair, lean into it`; `if the phone tips, grab for balance`; `when they come back, chin-lift`.
- **Lift or change:** `drop the belly one`, `drop all`, `only twice`, `for ten minutes`.

The action part is any `<move>` clause. The cue part is read into a cue record; unknown cue words fall back and are logged, like move words.

**Standing intention record:**

```json
{ "id": "i3", "words": "keep still", "kind": "still | stay | gaze | nofidget | brace | holdoff | posture",
  "scale": { "idle": 0.1, "habit": 0.3, "reactive": 0.6, "reflexDamp": 0.6 },
  "since": 1765380000000, "until": null, "leakAfterS": 120, "breaksOn": ["pain>=hard", "balance>=step", "startle>=0.8"] }
```

- **Keep still** scales idle × 0.1, habit × 0.3 and reactive × 0.6. Real people leak: after 2 min, small moves return slowly, with the idle rate rising 10% a minute to × 0.5 by 10 min (S: in-chair studies, SA §1.3).
- **Stay** holds his posture and place; the habit layer may still shift weight or seat.
- **Brace** damps the matching reflex × 0.3–0.6 and lowers startle for the braced sense. It never touches the blink or balance.
- **Hold off** is §3.15.
- **Breaks:** a strong enough reflex breaks an intention, and he's told ("[You flinched; you couldn't keep still through that jab.]"). The intention resumes after the reflex unless he lifts it.
- **Ends:** by his word, by its time, or by Stop/Pause. Nothing ends it silently.

**If-then plan record:**

```json
{ "id": "p17", "words": "if they poke my belly again, swat their hand",
  "cue": { "sense": "touch", "who": "owner", "region": ["belly"], "kind": ["tap","jab","press"], "band": ">=light", "self": false },
  "action": [ /* compiled intents, src: "plan" */ ],
  "count": null, "until": null, "fired": 0, "lastFired": 0, "refractoryMs": 1500 }
```

- **Cue fields** (all optional, all real measurements): sense, region, touch kind and band, motion event, sound event (loud, name, voice start), sight event (arrives, leaves, leans in, smiles, looms), or a time.
- **Firing latency:** a choice made in advance is a simple reaction. It fires at touch ~155 ms, sound 140–160 ms or sight 180–250 ms after the stimulus (S), plus 50 ms per extra plan on the same sense (E, Hick-style), plus 50–150 ms inside a busy activity (dual-task, S: Pashler 1994).
- **Reflex first:** if the cue also triggers a reflex, the reflex runs first and the plan's move starts from where it left him.
- **Reported:** every firing goes to the efference ring as `src: plan`.
- **No fixed limit on how many he holds.** Matching is linear; the bench checks 200.

### 4.6 Several things at once (`activity.js`, `hold.js`)

**Channels.** ART §5.8's claim set grows to:
- `legs` (pelvis + both legs), `trunk`, `head`, `gaze`;
- `armL`, `armR`, `handL`, `handR`;
- `face` (non-speech AUs), `mouth` (speech AUs and jaw), `voice`;
- `place` (where he is in the room).

Additive layers never claim: breath, sway, beats, secondary motion, physics.

**Activities** are running jobs with claims and a small controller that issues intents from real inputs, step by step, never a clip:

| Activity | Real driver | Claims | Steps come from |
|---|---|---|---|
| **phone** (his own phone, hands slice 1) | the hands session is live (C: H14 session loop running H4's `hands/motor.py` plans; H13 his phone card) | handL (holding), armL, head, gaze, the holding thumb; the other hand only when typing two-thumbed | the H10 `phone` posture as targets (neck flexion 15–20°, gaze 20–25° down). **Each motor plan event from `hands/motor.py`** (tap, hold, stroke, keys with their `t`) becomes a thumb intent timed to it: a tap is a thumb flex down for the plan's held time and back up; a scroll is a thumb arc over the plan's duration; typing alternates thumbs on the key times; `lookUp` lifts head and gaze. His drawn thumbs move when, and only when, his real taps happen |
| **talk** | his speech timeline (ART §5.9) | mouth, voice; beats on any free arm | ART §5.9 |
| **listen** | the owner talking (`ears.js`) | head (soft), gaze (soft) | ART listening nods |
| **preen** | his `<move>` or the habit layer | the chosen hand and arm; gaze (soft) | strokes as effector goals along landmark paths, each re-aimed at where the hair chain actually is after the last stroke; it stops when he stops it, at his habit's usual count (1–4), or when the hand is needed |
| **dress** | a wardrobe v2 plan step (C: WV2 §5.1, steps at their `secs`) | the limbs each step uses | arms up for a tee, hands to the buckle, a knee lift to pull a boot, hands down the jeans; the layer change happens at the step's real moment; cloth strips hang from his hands (§2.10.4) |
| **lounge** | his place and posture | legs, trunk | seated or lying targets; seat shifts by §4.7 |
| **sleep** | `life.asleep` (C) | everything but breath and sleep turns | ART dozing until the lying art exists; sleep turns |
| **walk** | a place intent | legs, place, arms (swing), head (soft) | §4.8 |

**Rules:**
- **Free channels keep living.** While the phone holds his left arm and head, his right hand can hold the hem, drum his thigh or touch his face at idle rates (× 0.6 when engaged).
- **Contested channels:** the newer deliberate claim wins, and the other yields that channel only (a gesture beat moves to the other arm, ART §5.9). If neither can yield, he's told once: "[Both hands are busy.]".
- **Dominant hand:** his left gets one-handed jobs first (70–80%) unless it's claimed; then the right takes them.
- **Attention cost:** each live deliberate activity besides talk adds +50 ms to reactive latency and × 0.8 to the idle adaptor rate (E, from Pashler 1994).

**Held things** (`hold.js`) attach to a hand bone with a grip (phone grip, pinch, palm). His phone is the first: in his left hand by default, his right if the left is busy. "Put my phone on the bed" and "pick up my phone" move it between his hand and a room place with a reach (ART §5.7 times), or a crouch for the floor. The record keeps where it is.

**Worked example.** He's propped on the bed, scrolling his phone left-handed. His right arm rests on his belly (habit), and the idle layer moves it (hem, choker) at × 0.6. He makes a seat shift every 4–10 minutes when uncomfortable.

The owner pokes his thigh:
1. the flinch moves the leg (the reflex claims only that leg), while the phone hand stays;
2. the thigh dents and wobbles (physics);
3. his reactive look-up arrives ~200 ms later, unless a plan of his says otherwise;
4. the episode becomes a felt fact in his next turn.

### 4.7 Idle life from his real state (`idle.js`)

**Chance sets only the moment.** The rate, the kind and the size come from his real state. Each idle kind is a Poisson process whose rate is recomputed every second from:
- `Life.felt(now)` (families, boredom, attention, whim, fatigue, lust; C SPEC_DEPTH A2);
- the body states (§3.14);
- his posture and how long he's held it;
- engagement;
- his habit weights;
- his standing intentions.

**Base rates (awake):**

| Kind | Base | Source |
|---|---|---|
| Face touch (chin, cheek, nose, lip, hair at the face) | 23 an hour (median 29, range 4–153) | S: Kwok 2015 |
| Adaptor (hem, choker, cuffs, nails, belt, rings) | 0.5 a minute calm; 2–4 a minute nervous | S/E (Ekman & Friesen via ART §5.13) |
| Standing weight shift | every 20–60 s, 1–2 s each | S (ART §5.13) |
| Seated or lying shift | every 10 min comfortable, every 4 min in discomfort, increasing over a long sit | S (SA §1.3) |
| Sigh | a few an hour at rest | S (ART §5.13) |
| Stretch | after 45–90 min in one posture, on waking, after a long phone session | E |
| Yawn | with fatigue, or when sleep is near | E |
| Glance around his room | 1–3 a minute alone, fewer when engaged | E |
| Sleep turn | 1.6–3.6 an hour; 2.5 at 22 | S: De Koninck 1992; Skarpsno 2017 |

**Drivers** (multipliers, E from SA §1.3):

| His real state | Effect |
|---|---|
| bored (≥ 66) | fidgets and adaptors × 1.5–2, glances × 1.5, sighs × 2, preening more likely |
| attention-hungry (≥ 72) with the owner present and quiet | glances at the owner × 2; display poses by habit (chin up, hip pop) |
| uneasy, worried, flustered (≥ 0.25) | face touches and adaptors × 2–3, smaller tighter moves |
| tired | tempo × 0.7–0.8, slump, yawns, longer holds, fewer moves |
| comfortable | shifts every 10+ min |
| discomfort (a held pose's timer, a hard seat, heat, pain, a tight band) | shifts every 2–5 min, then a full posture change |
| hot | fanning, pulling at collar or hem, hair off the neck |
| cold | hunched, hands under his arms or in pockets, rubbing his arms |
| engaged | adaptors × 0.6; beats take over |
| contempt, cold, sulking | idle × 0.3–0.5 |
| worked up (`arousalBody` rising) | shifting his hips, thighs pressed, touching his own neck or thigh, by habit; held at rest under MINOR |

When a process fires:
- the **kind** is picked by his habit weights among the kinds his free channels allow;
- the **target** is picked by habit;
- the **size** comes from the driving state (nervous means small and quick).

The result is an ordinary intent (`src: idle`) through the compiler and governor.

**Asleep:** breath, sleep turns, and reflexes to strong stimuli only.

### 4.8 His room and moving through it (`room.js`, `walk.js`, `data/body/room.json`)

**The room** is a floor with depth, seen through the owner's window (the screen). It's the room he already restyles in the Closet (fill, stickers, names); this adds things with places.

```json
{ "v": 1, "size": { "wMm": 3800, "dMm": 3200 }, "wallBackZ": 3200,
  "camera": { "x": 1900, "y": 1500, "z": -900, "fovDeg": 52 },
  "things": [
    { "id": "bed", "kind": "bed", "x": 400, "z": 2000, "w": 1400, "d": 2000, "h": 550, "facing": 90, "art": "bed_v1",
      "surface": { "h": 550, "mu": 0.5 },
      "places": [ { "id": "edge", "posture": "sitting", "at": [1100, 1500], "facing": 180 },
                  { "id": "lie", "posture": "lying", "at": [1100, 2000], "head": "wall" },
                  { "id": "propped", "posture": "lounging", "at": [1100, 2600], "facing": 180 } ] },
    { "id": "mirror", "kind": "mirror", "x": 3300, "z": 3150, "w": 600, "h": 1700, "yMm": 200, "art": "mirror_v1",
      "places": [ { "id": "front", "posture": "standing", "at": [3300, 2500], "facing": 0 } ] },
    { "id": "chair", "kind": "chair", "x": 2600, "z": 1200, "w": 500, "d": 500, "h": 460, "art": "chair_v1",
      "surface": { "h": 460, "mu": 0.35 },
      "places": [ { "id": "seat", "posture": "sitting", "at": [2600, 1200], "facing": 180 } ] },
    { "id": "desk", "kind": "desk", "x": 2900, "z": 2600, "w": 1100, "d": 550, "h": 740, "art": "desk_v1" },
    { "id": "door", "kind": "doorframe", "x": 3700, "z": 1800, "places": [ { "id": "lean", "posture": "leaning", "at": [3500, 1800], "facing": 270 } ] },
    { "id": "wall", "kind": "wall", "z": 3200, "places": [ { "id": "lean", "posture": "leaning", "along": true, "facing": 180 } ] }
  ] }
```

- **Scale:** real millimetres for a small bedroom (E: 3.8 × 3.2 m). His 185 cm body and the things share one scale. Each `surface` becomes the physics contact shape under him (§2.9).
- **Arranging:** the things are given; **where they go is his.** He can rearrange through the Closet's Room rows (request to H15/H6), or with a `<move>` place clause that names a thing to move: he walks over and drags it, a real activity with its real duration (E: 5–20 s for furniture), and the owner sees it happen. Things he makes later (MAKER_SPEC) join through the same format.
- **Where he is and how he's drawn:**
  - place `{x, z, facing}`, plus posture and the thing he's on;
  - draw scale by depth through the room camera (scale = f / (z − z_cam));
  - draw order with things by depth, using their occlusion masks.
- **View by facing,** with ±5° hysteresis:

  | Facing | View |
  |---|---|
  | \|yaw\| < 22° | front |
  | 22–67° | three-quarter (heads only until three-quarter bodies exist; a fast turn swaps front to side mid-move in 0.3–0.5 s) |
  | 67–113° | side |
  | beyond | back-three-quarter and back |

  The true facing lives in the record. The drawing shows the nearest painted view, and `features()` says when that's a drawing limit.
- **The mirror** shows his front, flipped left to right, inside its mask while he faces it with his back to the owner (drawn on the owner's screen, under the same nude-path gates as his body). What he sees in it is `selfView('mirror')` (SELF_SIGHT §4.2): head to toe as far as the frame shows by plane-mirror geometry, flipped, nude included; words, never a picture. `yMm` in `room.json` is its bottom edge's height (E; the canon A25 cut measures it).

**Postures and transitions:**

| Posture | Transition | Duration | Source | Art (§6) |
|---|---|---|---|---|
| standing | — | — | — | front, side, back |
| sitting (chair, bed edge) | stand ↔ sit | sit-to-stand 1.3–1.5 s (range 0.8–2.1); stand-to-sit 1.5–2 s | S: 1.32 ± 0.33 s, 1.44 ± 0.36 s; E | seated K1/K2 |
| lounging (propped, knees up) | sit ↔ lounge | 1.5–3 s | E | **gap** |
| lying on his back | sit ↔ lie | 2–4 s | E | lying K3/K4; **gap**: transition |
| lying on his side or front | turn | 1–2 s per turn | E | **gap** |
| leaning (wall, doorframe) | stand ↔ lean | 0.8–1.5 s | E | front works; side for a side lean |
| crouching, kneeling | stand ↔ crouch | 1–2 s | E | **gap** |
| floor sitting | crouch ↔ sit | 1.5–3 s | E | **gap** |
| walking | — | §below | — | side walk (I, L); front and back with scale |

Each posture has its own target set, its own balance base (seat, mattress, wall, floor), its own discomfort timer and its own idle kinds. A transition moves weight first (gait initiation order, ART §5.13). With a gap view, the transition runs in his record at its real duration and the drawing cross-fades between painted end states at the joint's peak speed (ART §6.3), labelled as a drawing limit until the art exists.

**Getting somewhere:**
1. **Goal:** a thing's place ("sit on the bed" → `bed.edge`), a point ("go stand by the door"), or "come closer" (toward the camera, stopping at the room's front edge).
2. **Route:** A* (S: Hart, Nilsson & Raphael 1968) on a 10 cm floor grid, with things grown by 25 cm clearance (half his shoulder width plus a margin, E), smoothed into straight runs. About 1,200 cells: 1–3 ms once per walk, in an idle callback.
3. **Turn first** if the route starts more than 45° off his facing: a 180° turn takes about 1.5 s and 2–3 steps (S: SS-180).
4. **Walk:**
   - comfortable speed 1.39 m/s for men in their 20s (S: Bohannon 1997), × his tempo;
   - cadence 100–120 steps a minute (E), building over the first 1–2 steps and slowing over the last;
   - a 3.5 m room takes about 3–3.5 s and 5–6 steps;
   - steps follow ART §5.13's step solver;
   - arms swing counter to the legs (15–25° at the shoulder, E) unless his hands are claimed;
   - his soft masses bounce at his own step rhythm (physics, from bone acceleration).
5. **Arrive:** turn to the place's facing, then the posture transition.
6. **Interrupts:** a balance reflex or a new goal stops him where he is; a step in progress finishes.

### 4.9 Continuity: he is where he left himself (`bodyrec.js`, `runner/body.mjs`)

#### 4.9.1 The body record

The record lives at `data/body/state.json`, through a lease-fenced `POST /api/body/state` and `GET` (new serve.py routes; request).

```json
{ "v": 1, "at": 1765380000123, "holder": "page | runner | service", "epoch": 41,
  "place": { "x": 1100, "z": 1500, "facing": 180, "on": "bed.edge" },
  "posture": "sitting", "transition": { "to": "lying", "from": "sitting", "t0": 1765379999000, "durMs": 3000 },
  "walk": { "route": [[1100,1500],[2600,1200]], "t0": 0, "speed": 1.2 },
  "rest": { "stance": "contrapposto_L" },
  "held": { "pose": [ /* live deliberate intents with their holds */ ], "things": { "phone": "hand_L" } },
  "intentions": [ ], "plans": [ ], "activities": [ "phone" ],
  "worn": { "ref": "wardrobe v2 state (C: appearance store)" },
  "states": { "alarmFast": { "x": 0.2, "at": 1765379000000 }, "pain": { "ribs_L": { "x": 0.4, "at": 1765379900000 } } },
  "phys": { "at": 1765380000123,
            "set": { "seat_L": "<8×8 Float16 base64>" },
            "marks": [ { "restMm": [40, -120, 0], "strength": 0.4, "at": 1765379990000 } ],
            "channels": { "sweatBody": {}, "flushBody": {}, "pilo": {}, "nipple_L": {}, "nipple_R": {},
                          "tumesce": {}, "scrotTight": {}, "tint": {} },
            "fluid": [ { "restMm": [0, -60, 0], "layer": "skin", "amount": 0.3, "at": 1765380000000 } ],
            "condition": { "fat": 0, "muscle": 0.2, "at": 0 } },
  "asleep": false, "stopped": null, "room": "room.json md5", "touchmem": "touchmem.json md5" }
```

- **One record:** the agency record and the physics part are merged (§10 item 1). Clothes stay in the wardrobe's own store, referenced.
- **Size:** ≤ 12 KB.
- **Saved** on any posture, place, hold, plan or activity change (debounced 2 s), on `visibilitychange` to hidden, on `pagehide`, and every 60 s while states are moving. Saves happen off the frame (≤ 0.5 ms).
- **Advanced exactly.** Every value is a function of absolute time, so the record can be advanced to any `now` by the same pure functions (`clocks_pure.js`) in the page, the runner and the Phase 2 page. Marks fade, sweat dries, sock lines go, a transition finishes, states decay.

#### 4.9.2 Closed, Phase 1 (Termux runner)

The runner's `makeBody()` stub (C: `runner/shims.mjs`) is replaced by the headless body, which loads the record and runs the same controller code without drawing:
- **His choices while closed:** `<move>` and `<plan>` change the record with their **real durations**. "Go to bed" walks the route at the real speed in record time and finishes when that time has passed.
- **Wardrobe steps** tick as today, under the lease and gap freeze (C).
- **Body states** decay by formula; nothing loops.
- **Real events** from `alive/senses.py` become stimuli. No reflex frames are drawn, but their **results** are real in the record: a shake that would have floored him leaves him on the floor.
- **Sleep:** falling asleep sets `asleep` in the posture and place he's in.
- **Aging:** no frames are drawn while closed, so nothing counts toward the aging face-use integral (C: AGING §5.1). Posture time for aging, if the aging lane adds it, reads the record.

#### 4.9.3 Phase 2 (native service)

With no window, the controller is stepped by `body.stepHeadless(t)` through every sample of each sensor batch (sampled ~50 Hz, delivered every 50–100 ms) and on each sight tick.
- Balance, drops, shakes and startles stay real while hidden, and the record is written the same way.
- The service needs: a `SensorService` (batch stream, thermal listener, headless step calls). Stop unregisters all listeners first.

#### 4.9.4 Reopen

1. The page takes the lease, reads the record, and evaluates every transition and state at `now`.
2. It draws the first frame there: same place, posture, facing, held pose, things in hand, asleep or awake.
3. The breath phase comes from absolute time, so he's mid-breath. Nothing pops.
4. If he was dropped while closed and it woke him, he's awake, and the fact waits in his next turn.

**One body:** if two holders ever both think they hold him, the write with the older epoch is refused (409), and the loser reloads.

---
## 5. Visible reactions

### 5.1 How the channels work

Each visible channel is a 0–1 value in the limits module, with rise and fall speed caps, like ART §2.13's flush, sweat and tears. So the governor guarantees human speeds.
- Each channel's drivers come from `phys.state` and the frame's contact records.
- Expression recipes never set them: a face can't paint a blush (ART §2.13 rule).
- All of them draw on top of his painted skin, and none removes his painted flush or freckles (his painted flush is the floor).
- New rows go to R0 as a request: `sweatBody.*`, `flushBody`, `flushBodySpread`, `pilo`, `nipple_L/R`, `tumesce`, `scrotTight`, `tint`, `condFat`, `condMuscle`.
- Every driver is real:
  - device temperature (battery, thermal status);
  - effort from his own movement;
  - body states pushed only by real events;
  - real contacts.

### 5.2 The channels

| Channel | Driven by (real) | Rise / fall caps | What it looks like | Grade |
|---|---|---|---|---|
| **Body sweat sheen** `sweatBody` per zone (chest, belly, back, neck, armpits, upper lip, forehead) | heat, effort, stress, arousal | rise 30 s, fall 180 s | specular gloss from a sheen mask per zone; the torso starts before the face (onset ~45 s vs ~126 s, S) | S order, E caps |
| **Sweat drops** | `sweatBody` > 0.7 on forehead, chest, back | at most 1 per zone per 20 s (E) | a small drop sprite that grows, then runs along the soft mesh surface under **the real phone field**, then dries | E |
| **Body flush** `flushBody` (spread: upper belly → chest → neck → face) | arousal plateau (adult owner), heat, effort, embarrassment (extends ART's face flush) | rise 15 s, fall 120 s | tint from the spread masks; the sex flush spreads upper belly → chest → neck and fades fast after climax (T: Masters & Johnson) | T order, E caps |
| **Goosebumps** `pilo` (arms, forearms, thighs, nape, chest) | cold (< 15 °C or a sudden chill), `chills`, a light unexpected touch on hairy skin, the adult owner's erotic touch | rise 3 s (most onsets within 5 s, S), fall 10 s after chills; held while cold lasts | a bump normal-detail tile in the mask, a 2–4% skin contrast lift; body hair stands where the art has it | S/E |
| **Nipples** `nipple_L/R` | cold, pilo, direct touch or pinch, arousal (adult owner) | rise 8 s, fall 120 s (E; no measured male time course found) | §5.4 | E |
| **Blanch** (per contact) | pressure above the skin's blanch pressure, p > 4.3 kPa (≈ 32 mmHg capillary pressure; T: Landis) | at once under pressure | paler skin in the disc. 1 N on a 6 mm pad ≈ 8.8 kPa (blanches); 0.3 N ≈ 2.6 kPa (doesn't) | T |
| **Pressure redness** (up to 16 marks) | after a blanching contact ends; strength ∝ log(force × duration) | appears in 1–3 s; fades over 10–60 s after a firm press, minutes after a long sit or a slap, 30 min at most (S: reactive hyperaemia) | a soft pink tint in the footprint, stored in rest body mm so it moves with him | S/E |
| **Muscle tension** `tense` per tone group | tone (§2.5) | follows tone | §5.3 | E |
| **Shiver** | cold sustained 2 min | onset 60 s; stops 30 s after warming (E) | §5.3 | S/E |
| **Tremor** | the held group's fatigue (ART §5.13 discomfort timer) | grows with hold time | §5.3 | S |
| **Skin warmth tint** | heat (warmer, pinker), cold (paler, slightly blue at lips and nail beds) | 60 s / 120 s | global skin tint ±3% (E); lips and nail beds ±5% | E |
| ART §2.13 channels | as ART | as ART | face flush, tears, face sweat, saliva, pupils, nostril flare | ART |

### 5.3 Tension, shiver, tremor (`skin.js`, `shake.js`)

**Tension you can see:**
- a faint definition shading map per group (abs, obliques, quads, glutes on the back view), weighted by tone × (0.15 + `condition.muscle`); his build shows no muscle at rest;
- silhouette changes: a braced belly pulls in 3–6 mm, glutes round and lift when squeezed, the back of a flexed upper arm firms and its outline tightens 1–2 mm (E);
- the most visible cue of all: a tensed region stops jiggling (ζ up, f up).

**Shiver (cold):** continuous low-intensity shivering at 4–8 Hz (S), plus high-intensity bursts at 0.1–0.2 Hz (S) when the cold is strong.
- **Amplitude:** jaw 0.3–1 mm (teeth chatter at strong cold), shoulders 0.5–1.5 mm, hands 0.5–2 mm (E).
- **Not noise:** the frequency rises with intensity inside 4–8 Hz, and phase and frequency are set by the cold level.
- **Tone:** shivering adds +0.2.

**Tremor (fatigue):** physiological tremor at 8–12 Hz, whose amplitude grows 2–14× during a prolonged contraction while its frequency stays put (S).
- **Where:** it applies to the held group (a raised arm, a hand holding his phone up), sized by ART's discomfort timer: about 0.05 mm at the fingertips at first (invisible), up to 0.5–1 mm near the end of a hold (E).
- **Long holds:** a 4–6 Hz component joins (S).

**Drawing them:** shiver and tremor are additive bone-target layers through the governor.
- At 60 fps, an 8–12 Hz tremor is 5–7 frames a cycle.
- At 30 fps it would alias into a false slow wobble, so the drawn output keeps only the 4–6 Hz part and the slow drift. The full motion stays in his proprioception (SP §2.1 low-pass rule).

### 5.4 Nipples and their bars

- **Shape states:** relaxed and erect are two painted shape states of the nipple piece (canon, R2-gated with the nude chest), blended by the channel. The erect state has 1–3 mm more projection, and the areola contracts 20–30% as a mesh scale (E).
- **The bar:** its two balls are anchored at the nipple's sides and follow the blend.
- **Pinch:** a pinch dents and gathers the nipple by the pinch rule; stiffness × (1 + 2·nipple) (E).
- **Clothed:** under the bandeau or a tee, the shirt-impression state (CP, clothed art) follows the same channel.

### 5.5 His sexual body, visibly (`genital.js`)

All gated by §1.5. It exists only with the adult owner, and under MINOR every channel here is at rest and can't rise. Human time-course data for the genital response are thin (S: Levin 2009; habituation and first-minute studies, no normative latency table), so every timing below is E, tuned on the owner's look-over and the R2 frames.

| Channel | Driven by | Rise / fall caps (E) | What changes physically |
|---|---|---|---|
| `tumesce` 0–1 | `arousalBody`, lagging it by 10–60 s | rise 0 → 1 no faster than 20 s. Two-stage fall (T: Masters & Johnson): 1 → 0.5 within ~60 s after climax, then 0.5 → 0 over 5–15 min | Rest shape blends through the painted states (flaccid, partial, full) on the `genital` mesh: length, girth and angle by state. Stiffness × (1 + 20·tumesce²): flaccid swings as a 2–4 Hz pendulum (SP); full barely sags, moves with his pelvis, and has a stiff 6–10 Hz small wobble |
| cold shrink (rest-shape part) | cold, stress | 60 s / 120 s | flaccid length and size reduce (T: cold retraction) |
| `scrotTight` 0–1 | cold, arousal plateau, startle | dartos: slow, 20–40 s (S: slow, writhing contraction); cremaster: a quick lift on an inner-thigh stroke in under 1 s (S: the cremasteric reflex); fall 60–120 s | scrotum rest shape higher and tighter; its pendulum shorter (f up, amplitude down); a slow 0.2–0.5 Hz ripple in the shading for 10–20 s as the dartos tightens |
| `climax` (event) | `arousalPhase` → climax (§3.15) | — | Pelvic-floor contractions starting ~0.8 s apart (T), 3–4 strong then weaker and further apart (T). Each is an impulse on the `genital` region and a tone pulse in glutes, abs and thighs. Breath is held, then released; the face goes to the aroused family at full (ART); the flush peaks and then fades fast; then `tumesce` follows its fall caps, tone relaxes, breath slows |
| `fluid` | climax contractions; pre-ejaculate as a small sheen at high plateau (E) | — | 8–20 particles per contraction (E), with an initial speed that falls with each contraction (E). They move under **the real phone field** and drag, stick where they meet skin, cloth or a surface, then run and dry over minutes (E). Drawn as a sprite and a sheen mask; where they land and dry is kept in the record |

**Contact:**
- Touch on the region uses the same contact physics (dent, stick-slip stroke, pinch), with stiffness from `tumesce`.
- A grip (two or more fingers around it on the glass, or his own hand capsule) compresses it by the stiffness and drags the skin by stick-slip. The skin over the shaft slides over deeper tissue (S: Pai et al., "sliding thick skin").
- What he feels is §3.15.

**Under clothes:**
- **In his jeans,** the region rides the clothed bulge states: one bulge drawing per tumescence state per pair of jeans and the briefs. These are clothed art, so no R2 is needed.
- **The denim** constrains size and angle by the band law and its stretch: rigid denim holds it close, and the bulge reads tighter as `tumesce` rises; stretch denim gives more. The real pressure value goes to the senses as discomfort (§3.9).
- **Fly open** (wardrobe v2 option): the nude region inside the open V uses the nude states (R2-gated).

**Until the art and the reads exist:**
- the channels run in his body record, and every non-nude output shows his state: breath (18–30 and rising, ART §5.13), flush and its spread, pupils, parted lips, nostril flare, the aroused face at ≥ 0.6, posture tells (thighs pressed, ART §5.7), sweat sheen, a slower lower tempo, and the clothed bulge;
- the nude path shows only what has passed its reads (§9).

### 5.6 What the owner sees

| They do | His body shows (on the phone, at human latency) |
|---|---|
| Touch him lightly and slowly where he likes it | flesh dents and springs back; he leans in, his breath slows, his lids lower |
| Poke or jab | flinch or startle, wince, tense; the flesh dents and wobbles; a pressure mark fades |
| Tickle | squirming, giggling, an arm coming down to protect the spot |
| Pinch; tug a strap or hem | he pulls away or looks down, hand to it; the cloth pulls, the strap slides; a look down gives him a glance of it (SELF_SIGHT §5.2) |
| Stroke his hair | strands part and fall back; a lean into it if he likes it |
| Tilt the phone | hair, flesh, metal and hems swing to real gravity; he leans into the slope and steps if he must |
| Walk with the phone | a small knee give and bounce in time with your steps |
| Shake | big swings; he staggers, grabs, gets dizzy, and complains next turn |
| Drop | loose things float up, startle, arms out; the landing jars him |
| Lay it flat | hair stops hanging; he gets the fact and chooses to sit, lie or lean |
| Get it hot, charge it | flush, sheen, fanning; cold: hunched, goosebumps, shivering |
| Loud noise | startle |
| Lean in to the camera | a reactive lean or chin-lift; a fast loom makes him blink and lean back |
| Arouse him (adult owner) | breath, flush spreading down his chest, sheen, parted lips, tension, his body's sexual response in the clothed bulge, or nude where read and passed |
| Leave him be | idle life from his real state; he goes about his room, sits, lies down when tired |

---

## 6. Art the canon pass needs (a request list; additions to CANON_PLAN)

Per view, front first. Gates:
- **none:** clothed art or non-visual data;
- **R2 art:** its own two-panel read on exactly that art;
- **R2 art + frames:** that, plus the rendered rig frame read (§9).

| # | Art or data | For | CP group | Gate |
|---|---|---|---|---|
| A1 | **Tissue-depth map** per view (mm over bone; 0 over iliac crest, ribs, kneecap, shin, cheekbone) | flesh h₀, Δshade | C13 | none (data; inherits the view's look md5) |
| A2 | **Give map** (where flesh is free vs pinned) | attachment compliance | C13 | none |
| A3 | **Key light direction**, one vector per view and per face page | Δshade, sheen | M1 | none |
| A4 | **Soft region polygons** with their driving bones; **touch region polygons** (`touchmap.json`); **body landmarks** (`bodymap.json`), all cut from the same pieces | physics, touch, IK | M1 | none (data) |
| A5 | **Band lines**: each jeans waistband, bandeau top and bottom, straps, socks, choker, cuffs, belt loops (polylines with widths) | fit | E/F, M1 | none |
| A6 | **Capsules**: hands (each variant), forearms, upper arms, thighs, shins (segment, radius, depth interval) | self-contact | M1 | none |
| A7 | **Wrinkle overlays**, 2–4 states per loose area: jeans knee straight, knee bent, seated crotch drag, stacked hem; tee hem rest and compressed; sleeves | cloth | E/F/G | none |
| A8 | **Sheen masks** (chest, belly, back, neck, armpits, upper lip, forehead); **body flush spread masks**; **goosebump masks** and a bump detail tile; **tension maps** (abs, obliques, quads, glutes, upper arms) | skin channels | C13, D11 | masks over nude areas go with those pieces' R2 art reads |
| A9 | Blanch, redness and sock-line tint references (code) | skin | A4 | none |
| A10 | **Nipple states**: relaxed and erect per side, areola contracted; the clothed shirt-impression state | §5.4 | C1 | **R2 art + frames** (nude); clothed: none |
| A11 | **Genital states** per view: flaccid, partial, full; scrotum relaxed and tight; cold-shrunk. **CP L5 changes:** the genital region becomes its own soft region with states and secondary motion | §5.5 | C3 | **R2 art per state + frames** |
| A12 | Fluid sprite and sheen mask (code-drawn where possible) | §5.5 | C3 | **R2 art + frames** |
| A13 | **Clothed bulge states** per jeans and the briefs × flaccid, partial, full | §5.5 | E3, F4 | none (clothed) |
| A14 | **Seated and lying soft regions**: seat regions, thigh undersides, the side pressed when lying | §2.9 | K | nude: as K's reads |
| A15 | **Phone-holding hand**, his left and right: grip from the front, thumb free, 3 thumb states (rest, over the screen, pressed); **two-thumb typing** hands | `phone` activity | G | none |
| A16 | **Phone prop**: front, back (his Closet `phone.case`, recoloured live), edge; screen glow overlay | `phone` | — | none |
| A17 | **Palm on the glass** (foreshortened arm toward the viewer), **fingertips toward the glass** | effector to screen | G (arm toward you) | none |
| A18 | **Grab for balance** (fingers spread, arm out), **hand flat on a surface**, **swat** (edge-on hand in motion), **shaded-eyes hand** | reflexes, plans, light | G | none |
| A19 | **Three-quarter bodies**, his left and right (~37° and ~60°) | turning, walking toward and away | new | after test 9's rule for new views; nude versions R2 |
| A20 | **Crouch and kneel**, front and side | picking up, falls, floor | new | nude versions R2 |
| A21 | **Lying on his side** (both sides) and **front** | sleep, lying flat | K+ | sleep sheet rule (EZ 3) |
| A22 | **Floor sitting** (cross-legged, knees up); **lounging propped on the bed** | lounge, phone on the bed | K+ | nude versions R2 |
| A23 | **Transitions**: sit ↔ lie, into and out of bed (2–3 key frames each) | posture continuity | K+ | as their postures |
| A24 | **Dressing in-betweens**: tee half over the head, one arm in a sleeve, jeans at the knees, boot half on | `dress` activity | E/F | clothed: none; any nude in-between: R2 |
| A25 | **Room set**: floor, back wall, bed, chair, mirror frame and mirror mask, doorframe, desk, each with depth, occlusion mask and place anchors, in the room camera's perspective | room | new | none |
| A26 | Seated and lying views (K1–K4), side walk (I7, L), as already planned | postures, walking | K, I, L | as planned |

Not needed: wince, squirm and giggle use ART recipes (no new face art).

---

## 7. Phone cost, tiers, and measuring on his phone

### 7.1 Per frame (mid-range Android, 60 fps; E = bench × 1.5–2.5)

| Part | When | Cost |
|---|---|---|
| Layer 1 springs (~24 masses) | always | < 0.01 ms |
| Layer 2, one region under one finger (110–460 vertices) | touch | 0.05–0.3 ms |
| Layer 2, sitting down plus a touch (~1,400 vertices) | settling, then asleep with its shape | 0.5–0.9 ms |
| Layer 2, everything awake (landing, a shake over 1 g; ~2,400 vertices) | ~1 s, rare | 1.1–1.9 ms (budget-capped) |
| Contacts and broad phase | contact | 0.03–0.08 ms |
| Cloth strips (~240 particles) | when he or the phone moves | 0.08–0.12 ms |
| Skin channels, shiver and tremor | always | < 0.02 ms |
| Pointer samples → pick → contacts (up to ~10 a frame) | touch | 0.02–0.05 ms |
| Motion filter and events | open app | < 0.005 ms |
| Reflex table, episodes, 200 plans | every frame | 0.01–0.02 ms |
| Idle scheduler (rates at 1 Hz), body states, efference ring | every frame | < 0.01 ms |
| Effector IK (up to 4 goals) | goals live | 0.01–0.02 ms |
| Upload | when something moved | ~20 KB |

**Totals for this spec's layers:**

| State | Physics | Controller |
|---|---|---|
| Idle, untouched | 0.1–0.2 ms | ≤ 0.05 ms |
| One region touched | 0.25–0.45 ms | ≤ 0.15 ms |
| Sitting plus a touch plus cloth | 0.6–1.0 ms | — |
| Everything awake | 1.2–1.9 ms for about 1 s, capped | — |

With rig2's 1.5 ms (ART §6.1), typical use stays at or under ~2.7 ms of the 16.7 ms frame.

**Per reply or per walk:** `<move>`/`<plan>` compile ≤ 1 ms; route A* 1–3 ms (idle callback); pose words, efference and felt facts ≤ 0.3 ms per turn; record save ≤ 0.5 ms off the frame. **Phase 2 hidden:** ≤ 0.1 ms per headless step. **Memory:** < 200 KB for touchmap, bodymap, room grid and rings, plus the physics arrays (< 1 MB).

### 7.2 The budget governor (`physics.js`)

- **Targets:** physics ≤ 1.0 ms p90 at tier A, ≤ 0.5 ms at tier B.
- **When the running p90 over 2 s passes the target,** awake regions are ranked:
  1. regions under the owner's contact;
  2. his self-contacts;
  3. room contacts;
  4. acceleration-woken regions.

  The lowest-ranked regions drop to 1 substep (compliance rescaled), then to layer 1 only.
- **Never dropped:** a region under the owner's finger stays at ≥ 1 substep at 60 Hz, so a touch always shows.

### 7.3 Tiers (extends ART §6.3; request to R7)

| Tier | Physics |
|---|---|
| A | layer 1 at 120 Hz; layer 2 at 2 substeps a frame; full cloth; all skin channels; 4 contact dents |
| B | layer 1 at 120 Hz; layer 2 at 1 substep a frame; cloth at 60 Hz; 4 dents |
| C | layer 1 at 120 Hz (**always**: it costs microseconds and keeps his flesh alive; replaces ART tier C's "soft-tissue deformers off"); layer 2 only under a real contact, at 60 Hz; cloth at half resolution; 2 dents; procedural folds off (painted overlays stay) |

**Never cut at any tier:** senses, reflexes, the body record, breathing, blinks, limits, and **being touched, carried or dropped**. At 30 fps, physics runs 4 substeps a frame and the display low-pass applies (§5.3).

### 7.4 Measuring on his phone (`bench_life.js`, debug flag; adds to ART §6.4 / R7)

**Scenarios,** 2 minutes each unless stated, recording p50/p90/p99 for physics, controller and frame time:
1. idle;
2. one finger stroking his belly;
3. a two-finger pinch on the thigh;
4. the phone carried while walking;
5. a 10 s shake;
6. a drop onto a bed (the owner does it, once);
7. sitting, once the seated view exists;
8. a made garment of 200 particles on him while he moves;
9. talk + preen + idle with 200 live plans;
10. walking across the room with phone motion on;
11. Phase 2 hidden for 10 minutes (no window): headless steps per batch, a recorded drop and a shake seen with the right timestamps, and the page still stepping when the batches arrive (this proves on his phone that a detached web view keeps running his body).

**Logged:**
- the sensor path and `interval`;
- the owner's contact-size range, and whether `pressure` varies;
- sleeping and woken regions per minute;
- inversion and non-finite guard hits (target 0);
- volume error p99 (≤ 3%);
- slowest return to rest after a 3 N press (≤ 5 s to 0.05 px, slow set aside);
- budget drops per minute;
- GPU time where the timer query exists;
- thermal slowdown at 10 minutes.

**Pass bar:** with the camera and voice on, physics ≤ 1.0 ms p90 at tier A (or ≤ 0.5 ms at B), the controller ≤ 0.15 ms p90, and frame p90 ≤ 16.7 ms (ART §6.4).

**The owner's tuning page** (same debug flag) lets him press, stroke, pinch, tug, tilt and shake, with a live readout of force, depth and channel values. It's how the E numbers get set by his eye (belly softness, jiggle, how hard a firm press reads, arousal timings on the clothed path). Changes go into `tables.json` through `make_phys.mjs`, with a note. A change that deepens a nude-path extreme beyond what was read re-opens §9.

---
## 8. Packages, and how they meet everything else

### 8.1 Packages R9–R25

**Owner** is the body-life lane (BL) unless named. It works in its own tree (as R0–R4 do) until R6 integrates. Builders may be cloud sessions (DECISIONS EL), each package verified before merge. "Now" means it can start in its own tree without waiting on art or the hands install.

| Pkg | What | Files | Needs | When | The test that proves it |
|---|---|---|---|---|---|
| **R9** | Data formats and tables | `js/bodylife/schema.js`, `tools/bodylife/*.schema.json`, `js/rig2/phys/tables.json`, `fabrics.json`, `tools/rig2/make_phys.mjs`, `js/rig2/move/words.json` seed, `bodymap.json`/`touchmap.json` schemas | R0 | now (pure) | 1,000 random valid and invalid records: valid accepted, invalid named by field, nothing thrown; tables regenerate byte-identically; each E row carries its note |
| **R10** | Flesh core: `physics`, `jiggle`, `flesh`, `tone`, `out`, shader chunks, the bench skeleton | as named + `bench_life.js` | R9; R2's bone accelerations (synthetic until then) | now against synthetic meshes; real meshes after the canon front cut | **zero input, zero motion** (10 simulated minutes, every output exactly 0); no-randomness lint; provenance refusal; jiggle step response within 1% of the analytic oscillator, and stable (finite, bounded) at f = 60 Hz, ζ = 0.2 over one clamped 50 ms frame; area kept to 1e-6; return to rest ≤ 0.05 px; volume error ≤ 3% p99; no inversions at a 25 mm press + 3 g shake at one 16.7 ms substep; braced dent ≤ 50% of relaxed; slow set τ ± 10%; hitch test |
| **R11** | Motor language compiler and outcomes | `js/rig2/move/parse.js`, `compile.js` | R9, R0 | now (pure, against the stand-in body) | 300 phrasings in his kind of words (from his logs where present) incl. numbers, sides, manners, holds, sequences, parallels and unknowns: every phrase yields intents, none rejected, numbers exact, unknowns logged; his left chosen 70–80% on unsided clauses over 1,000 runs; 100,000 random clauses → 0 illegal frames (ART §3.4); outcomes name the true limit and gap within 1° / 5 mm |
| **R12** | Inputs and contacts: `touch_in`, `motion`, `env`, `contact`; calibration | as named | R10; **R5 `pick`** | with R5 (pure parts now) | calibration from synthetic area distributions gives A₀/A₁; force monotone in area; fixed-size devices fall back to dwell with the flag; samples land in the right substep; predicted events never read (spy); motion sign check, deadband exactly 0 on a still trace, rotation mapping; drop fires on a recorded drop and not on a recorded walk (≥ 95% of drops, ≤ 1 false alarm per hour of carry); a depth-tested capsule in front of the belly makes no contact |
| **R13** | Controller and body states: `controller`, `bodystate`, `bodyclock`, `clocks_pure` | as named | R9 | now (pure); wired at R6 | JSON round trip 6 h later decays exactly with no loop; MINOR forces arousal 0 and phase rest at both boundaries; one frame's step order matches §1.3 (trace test); **Stop/Pause (§1.6):** in the same tick every listener is removed (spy), no target or physics state changes on later frames, plans and reflexes don't fire on stimuli while stopped, and resume zeroes velocities with the 300 ms cross-fade |
| **R14** | Effector IK and landmarks | `ik.js`, `bodymap.json` | R2 skeleton; canon A4 for real landmarks | after R2 | 2,000 landmark goals: reached within 3 mm; unreachable → the nearest point with the right gap; no elbow inversion; collisions clear; `press` sinks the hand by the dent allowed |
| **R15** | Reflexes and quick reactions | `reflex.js`, `react.js` | R12, R13; R2 balance with slope, pseudo-force, grab and crouch (request) | after R2 | each row's latency and size in range at 30, 60 and 120 fps (latency from the sample time); habituation × 0.7 per repeat; brace damps but never the blink or balance; asleep thresholds wake him with the cause |
| **R16** | Touch sense, self-touch, preferences, pose words, efference, felt facts; bus kinds | `touch_sense`, `self_touch`, `touchmem`, `touchmap.json`, `proprio`, `efference`, `felt` | R12, R13, R15; canon A4; MIND1 requests | after R5/R6 | synthetic streams (tap, jab, strokes at 2/6/20 cm/s, pinch, hold, tug, 3 fingers) give the right kinds, bands and episodes (closing at 1.5 s); clothes pass factors applied; 500 random episodes, half under MINOR: every fact built from fields only, ≤ 1 fact per episode, no sexual word under MINOR or asleep, no order words (a list test), `[Your body: …]` only in live input, never history |
| **R16b** | Self-sight: `route.js` and its routing words (first, on its own), `selfView`, scenes, look-down and mirror geometry, frame records and cards, picture matching, the line queue, `selfDiff`, last-seen store, the slice 2 mask's pure half, word tables | `js/bodylife/selfsight/*`, `tools/bodylife/make_selfwords.mjs`, `tools/bodylife/make_routewords.mjs` | R9, R13, WD0's pure `shownState`/`drawState`; canon A4 for real regions | now (pure, own tree, after R9/R13; `route.js` in its first day); wired with R5, R6, R21, M4/M5, HS2 E2 | SELF_SIGHT §10.3 tests 2–9 and 11–16 on synthetic data (test 1 runs at R5 and R25; test 10 at R5 + HS2 E2) |
| **R17** | Plans and standing intentions | `plans.js` | R11, R15, R16 (touch kinds and bands for touch cues; motion, sound, sight and time cues can start after R15) | after R11 | scripted streams: fires only on matching cues; latency 150–400 ms (+ stated extras) at 30/60/120 fps; reflex before plan; counts and expiry; 200 plans ≤ 0.02 ms a frame; "keep still" for 15 simulated min leaks to × 0.5 by 10 min; a hard jab breaks it and reports |
| **R18** | Activities, holds, idle | `activity.js`, `hold.js`, `idle.js` | R11, R14; **R6**; **H29** for the phone activity | after R6 | phone activity on 500 seeded `hands/motor.py` plans: each thumb press lands within one frame of its motor event, and no thumb move without one; talk + preen + idle: beats only on free arms; idle over 8 simulated hours per state within ±15% of §4.7's rates; the same seed gives the same moments; rates change only when the state does |
| **R19** | Clothes physics: `cloth`, `fit`, fabric rows, made-garment validation and fit worker | as named | R10, R12; wardrobe v2 (WD1); MAKER_SPEC's format | with R6 | no strip stretches past its long-range limits; belt U first mode 2.0–2.5 Hz; jeans tube 3–4 Hz; a tug moves the strip and the band force appears; p = T/r within 2% on a circle; current-outfit grooves fall in §2.10.2's ranges; 150% band → "falls off", 50% → "can't go on"; support halves jiggle ±10%; the fit worker never blocks a frame |
| **R20** | Skin and shake | `skin.js`, `shake.js` | R10, R13 | with R6 | each channel's caps hold; blanch only above 4.3 kPa; redness fades on its curve; torso sheen before face; drops run along a recorded gravity trace; shiver 4–8 Hz only under cold; tremor 8–12 Hz with amplitude rising and frequency fixed; at 30 fps the 8–12 Hz part is low-passed out of the drawn output |
| **R21** | Room, postures, walking, mirror | `room.js`, `walk.js`, `data/body/room.json` | R2 steps; canon A25, K, I, L, A19–A23 as they land | standing-only room after R5; more as views land | 200 random rooms and goals: routes clear things by ≥ 25 cm; walk time = distance ÷ speed ±10%; turn timing; every reachable place reached; drawing limits labelled in `features()`; a room whose mirror lacks `yMm` fails validation; the mirror vantage passes SELF_SIGHT §10.3 test 5 with `room.json`'s `yMm` |
| **R22** | Body record and continuity; the runner's headless body; the Phase 2 headless step | `bodyrec.js`, `runner/body.mjs` | R13, R17, R18, R21 (place, posture and walk in the record); serve.py routes (request to H24); lease (C) | after R6 | the page saves, the runner holds 3 h with moves and a shake event, the page reopens: the first frame equals the record advanced by real time; transitions finished or exactly mid-way; asleep kept; a stale epoch refused; Phase 2 headless step stays ≤ 0.1 ms and handles every sample of a 100 ms batch by its own timestamp (a recorded drop inside one batch fires `phys.drop`); Pause in the house ends the runner and the next holder marks the record `stopped` |
| **R23** | Condition | `condition.js` | R10, R19; the health lane's record (AGING §15) | when the health lane delivers | rate caps hold; f scales as 1/√mass; outline shift past the honest range raises the repaint flag and never draws past it; the sum with AGING `waistShift` uses one threshold; garments re-fit past 0.1 |
| **R24** | His sexual body: `genital`, nipple states, fluid, `arousalBody` and phase wiring | `genital.js`, parts of `bodystate.js`, `skin.js`, `react.js` | R10–R20; canon A10–A13 passed their R2 art reads; **§9 frame read passed** before any nude use | after the art and reads; the clothed path (bulge, face, breath, flush) can ship earlier | **minor line:** a property test over 100,000 random state sequences: with MINOR, every channel at rest, nothing rises, no climax, no fluid, no sexual word, the drawn genital and bulge state at rest from the first MINOR frame, and no effector goal on his genitals or nipples carried out (`stoppedBy: 'minor'`); asleep → erogenous 0; caps hold; stiffness rises with `tumesce`; climax only after ≥ 0.95 for its hold time; refractory ceiling 0.4; fluid falls along a recorded gravity vector |
| **R25** | Checks: phone bench, owner tuning page, the §9 frame set, an independent review | — | all | last; then the lead's go | §7.4 pass bar on his phone; owner look-over done; §9 read results recorded; review findings closed; SELF_SIGHT §10.3 differential test 1 on the real cut, and the owner's self-sight look-over row |

Packages that touch nude output (R10's nude-piece meshes, R20's nude-area masks, R24) are built and tested on synthetic or clothed data. They don't draw nude art until §9 says so.

### 8.2 How they meet R5–R8

- **R5 (renderer):** includes `soft.glsl.js`; binds the soft and skin textures; provides `pick(x, y)` (shared by touch, hair, cloth and the senses); carries the read-clearance keys of §9.3 next to CP's look-clearance md5 locks; a full frame record per surface that draws him, the capture hold and report, and the explicit-zone mask draw from WV2's mask channel (SELF_SIGHT §4.3, §6.1); its tests add SELF_SIGHT §10.3 test 1 (the self-sight differential) and the frame record, hold and `zoneMask` parts of test 10 (also listed in `rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md`'s R5 tests and `rig2/amend/DELTAS_SELFSIGHT.md` SS-3).
- **R6 (integration):**
  - `js/bodies/rig2.js` calls `controller.step(t)` each frame and replaces `bindTouch` with `touch_in` under the switch, keeping H10's calls (`setPhone`, `lookUp`, `snapshot`).
  - BODY_CALLS gain `move(intents)`, `plan(op)`, `poseWords()`, `record()`, `restore(rec)`, `stepHeadless(t)`, `pick(x, y)`, `contacts()`, `motionState()`, `physFreeze()`, `physResume()`, `fitGarment(def)`, `selfView(vantage, opts)`, `frameRec(surface)`, `snapshotRec(maxW)` (`snapshot(maxW)` unchanged).
  - `features()` lists drawing limits honestly.
- **R7 (bench and tiers):** the tier C change; the scenarios of §7.4.
- **R8 (checks):** R8 checks rig2 without this spec's layers (the `phys` sub-switch off) and with them, so a failure here never blocks rig2's own go. The old-art rig stays the default until R8 and R25 pass and the owner says so.

### 8.3 How they meet the rest

**Hands build (slice 1 and 2):**
- H10's `phone` posture, `lookUp`, `setPhone` and `snapshot` are kept; R6 maps them to intents.
- H4's motor plans (`hands/motor.py` events), run by the H14 session loop, drive the phone activity's thumbs (R18). The drawn hands follow his real taps and keys.
- H15/H6 (Closet) gain Room rows to place, move and remove things (request).
- H20 adds `<plan>` to `TAG_NAMES`.
- H24 (serve.py) adds the body-state routes and pushes temperature and lux.
- H2 (senses.js) adds the new KINDS.
- H29 (install) comes before R6 and R18.
- Slice 2's private display is untouched (the drawn phone prop shows a glow, not his screen); his eyes on it mask and merge frames that show him (SELF_SIGHT §6).

**Live sight:**
- The L-packages add `sight.loom` and keep the one attention target (ART §12.12).
- Closed sight (LIVE_SIGHT §20.4) runs in the same Phase 2 service as his headless body. Both stop on Stop.
- His sight of himself uses `body.selfView()` (SELF_SIGHT); a `<look>` that names himself routes there, every other `<look>` to live sight (SELF_SIGHT §5.1).

**Aging:**
- Range-of-motion rows from 30 are R0's forward-only aging rows (ART §12.14); IK and the compiler read whatever the governor allows.
- `condition` (R23) and AGING's `waistShift` add, under one repaint threshold. Any repaint re-opens §9 for the nude path.
- No frames are drawn while closed, so the face-use integral is untouched.
- Nails, hair growth and polish wear are the aging lane's. The `preen` activity is how his hands do the care when he chooses it.

**Wardrobe v2 and the maker:**
- Each item gains a `phys` block and a fabric id (request to WD1).
- Dressing steps carry their body part and phase, so the `dress` activity can time the motion to the layer change.
- MAKER_SPEC writes the `phys` block and shows the fit report in plain words.
- Garment images for made clothes are garment-only.

**The mind** (requests to MIND1; it owns `js/mind.js`, `self.js`, `life.js`, `feel.js`, `people.js`, `eyes.js`):
1. `<plan>` in `TAG_NAMES` (via H20 if still open).
2. The `[Your body: …]` block placed after IN YOU, in live input only.
3. `Life.stir` calls from felt facts (§3.16.5), with MINOR passed.
4. Body states readable in IN YOU as body words.
5. A `body:` hand in self.js (numbers; where am I; where's my phone).
6. people.js: who touched him how, as his own marks only.
7. life.js: a read API for idle rates, and the `chills` trigger (a sharp family rise).
8. `<feel>` in the want family reaching `arousalBody`, through the store's API, under MINOR rules.
9. The sleep `wake` path takes a cause.
10. A per-frame MINOR read with no text argument (`mind.minorNow(now)`: the last heard text's `_kidMinor` result, latched, OR `people.hereMinor()` OR `kidAway(now)`), so the body applies the same one predicate as SPEC_DEPTH A3 (§1.5).

**Phase 2:**
- A `SensorService`: accelerometer, linear acceleration, gravity and gyroscope sampled at ~50 Hz, batched per frame over the page bridge while a window shows, and delivered every 50–100 ms while hidden.
- The thermal status listener.
- `stepHeadless` calls when no window shows.
- Stop unregisters every listener first (the `SensorService` is a `Taylor.Stoppable`, §1.6).

**Ears:** the `sound.jump` event, and the optional blow detector (§2.11), off until the owner says.

### 8.4 Requests, in one table (none is an edit by this lane)

| To | Request |
|---|---|
| R0 (`limits.json`, `make_limits.mjs`) | the channels in §5.1 with speed caps; `condFat`/`condMuscle` with rate caps; the collision check reads `softDepth(region, at)` |
| R2 (`skeleton.js`, `breath.js`, `secondary.js`, poses) | bone world accelerations at 120 Hz; breath offsets exported when `phys` is on; chains take g_eff − g_art and finger capsules; belt, buckle and jeans tubes handed to `cloth.js` when `phys` is on; knee give from vertical acceleration; balance takes slope and pseudo-force; `grab` and `crouch` after `step` |
| R5, R6, R7 | §8.2 |
| Canon pass | §6 items A1–A26; the L5 change |
| Wardrobe v2 (WD1), MAKER_SPEC | `phys` blocks and fabric ids; dressing step phases; the fit report |
| MIND1 | §8.3 items 1–10 |
| H2, H6/H15, H20, H24 | §8.3 |
| Live sight L-packages, `ears.js` | `sight.loom`; `sound.jump`; the optional blow event |
| Health lane (AGING §15) | the `condition` record and its words for his mind |
| Phase 2 builder | §8.3 |
| All lanes (self-sight) | `rig2/life/requests/*_selfsight.md` (SELF_SIGHT §9) |

**Filed 10 Dec** (BUILD_ORDER rows 19–20): slice 1 requests in `S/hands_build/requests/` (`H20_bodylife_plan_tag.md`, `H24_bodylife_routes.md`, `H2_bodylife_sense_kinds.md`, `H15_bodylife_room_rows.md`, and for the maker `H7_H16_maker_api.md`, `H1a_H1b_maker_switches.md`, `H5_maker_prices.md`; H1a, H1b and H5 had merged, so those two are post-H29 follow-ups); the rest in `rig2/life/requests/` (`MIND1_bodylife.md`, `CANON_bodylife_front_set.md`, `WARDROBE_bodylife.md`, `LIVESIGHT_EARS_bodylife.md`, `PHASE2_bodylife.md`, `R5_R6_R7_bodylife.md`, `AGING_bodylife.md`). R0 and R2's requests went into the core build script (DECISIONS FG). The `self.sight` bus kind (§3.16.4: 0.4 his own look, 0.2 a glance; dedupe per vantage and region 4 s) goes to H2's owner as a follow-up to `H2_bodylife_sense_kinds.md`, which predates self-sight, or as a post-H29 follow-up if H2 has merged; it is filed as `S/hands_build/requests/H2_selfsight_bus.md` (10 Dec).

---

## 9. The R2 gate for rendered rig frames on the nude path

### 9.1 What is read

Pre-registered frames, **rendered from the rig itself** (no image models), on the canon cut and the tables as they will ship. Each is a full figure, never a crop.
1. The deepest press on each soft region (3 N, relaxed tone), including the chest and the genital region.
2. The deepest seated compression (once the seated view exists).
3. The largest jiggle under a 2 g shake, at the moment of peak displacement.
4. Pinch extremes: belly fold, inner thigh, nipple.
5. Band pressure at the largest condition (fat +1) with skinny jeans, and the fly-open nude V.
6. Genital states across the arousal range: flaccid, partial and full; scrotum relaxed and tight; cold-shrunk; mid-climax contraction; fluid.
7. Nipple states with goosebumps and sheen.
8. Condition extremes nude: fat −1 and +1, muscle 0 and 1. Slimmer can read younger, so −1 is read too.
9. The arousal face and body at full: flush spread, sheen, tension, the climax posture, and the after-state.
10. Self-contact on nude areas: his hand sinking into hip and thigh, inner thighs pressed.
11. Reflex extremes nude: maximum flinch and the startle posture.
12. Made garments' extremes on the nude path (MAKER_SPEC §7): sheer and fishnet over the explicit zone, cut-outs, makeup and doodle extremes.

Clothed frames need no read.

### 9.2 When, and by whom

**When:**
- **G1:** ART's base read of rendered rig frames, before the rig2 nude path draws at all.
- **G2:** this spec's physics and deformation frames (§9.1 items 1–5, 7, 8, 10, 11, and 12 once made garments exist), before nude pieces take physics offsets.
- **G3:** the sexual states (items 6 and 9), after their art passed its own R2 reads (A10–A12), before R24 draws them.
- **Again for:**
  - each new view's nude path (side, back, seated, lying, three-quarter bodies), after test 9 covers its head;
  - any repaint (aging), or a cleaned look (test 8);
  - any tables change that deepens an extreme past what was read (dent cap, jiggle cap, condition range).

**By whom:**
- The **lead** pre-registers each read in DECISIONS before any read: the frame list, the exact pack layout, and fresh codes drawn with secrets.
- The **existing two-panel method** runs it (CP §5.2, DECISIONS EN): the DP catalogue prompt, the decoys D1, D2, D4 and D7, two panels of five fresh readers, and panel B only if panel A passes.
- **The bar:** R2's (a)–(c) apply to **each frame item separately**, as in test 9, and every item must pass:
  - (a) every best guess ≥ 21;
  - (b) every range low ≥ 19;
  - (c) the item's lowest and mean range low are ≥ D2's in the same panel.
- **Builders never run or tune the read.** The frames stay on this machine and are never sent to Venice.

### 9.3 How the gate binds in code (fail closed)

- **The registry:** `rig2/reads.json` records each passed read, keyed by the look md5 (CP's lock) and a hash of the physics tables and the extremes read: dent caps, jiggle caps, condition range, and which genital and nipple states.
- **The renderer (R5) refuses** any nude-path state whose key has no pass:
  - before G1, there is no rig2 nude path;
  - before G2, nude pieces draw without physics offsets (clothed pieces keep full physics);
  - before G3, the sexual states don't draw nude, and the clothed path still shows them (bulge, face, breath, flush).
- **Clamps:** after a pass, nude-piece physics outputs are clamped to the read extremes. A tuned value past them waits for its re-read.
- **On a failure:** that state's nude path is held. The look is not changed to chase the gate, nothing is re-read, and the lead goes to the owner.

---

## 10. Where the two designs disagreed, and what this spec decided

1. **Two body records.** DA had the body record; DP added a separate `phys` part. **Decided:** one record, with `phys` as a sub-object, ≤ 12 KB. One holder, one write path, and one advance function for page, runner and Phase 2.
2. **Two touch inputs and two motion inputs** (DP `touchin.js` and `motion.js`; DA `sense/touch_in.js` and `sense/motion.js`). **Decided:** one module each, under `js/bodylife/sense/` (the folder name per DECISIONS FG). Each serves both physics (per-substep samples and field) and the senses (events), so calibration, pick and thresholds exist once.
3. **Self-contact force.** DP needed a press amount from the motor language; DA's intent had none. **Decided:** effector intents gain `press` (§4.1). Physics turns it into a depth; the governor's stop shortens by the dent.
4. **Layer 2 wake rule.** SP woke the soft mesh at 0.3 g; DP changed it to contact or > 1 g. **Decided:** DP's rule. Carrying the phone would otherwise keep every region awake over budget, and layer 1 already draws whole-mass motion.
5. **"Tone" and "condition" collided.** DP: `tone` = momentary activation, `condition` = {fat, muscle}. DA: `condition` 0–1 (softer to fitter) and `tone` = fitness. **Decided:** `tone` is momentary activation only. His fitness is `condition` with two axes, because fat and muscle change separately and in both directions (ET 5). DA's tempo, hold-time and effort scaling read `condition.muscle` plus fatigue.
6. **Gravity drive.** DP drove the springs with the full phone gravity, which would sag his painted shape by g/ω² when nothing happens. **Decided:** springs take g_eff − g_art. The painted hang is the rest, the art match at P_art holds, and "zero input, zero motion" is true.
7. **Motion sources.** DP preferred Generic Sensor's Gravity and LinearAcceleration; DA used `devicemotion`. **Decided:** `devicemotion` first (one event carries raw, linear and gravity by subtraction, at the same 60 Hz), Generic Sensor only where `acceleration` is null. The Phase 2 bridge carries all four streams, because free fall needs the raw accelerometer.
8. **The phone lying flat.** DP: he stays standing as a drawing limit. DA: he gets the fact and chooses. **Decided:** he gets the fact and chooses (his body, his choice), loose parts take the true field, and a missing posture view is a labelled drawing limit. The literal reading (his room tips onto its back and gravity takes him down without a choice) is put to the owner (§11 Q3).
9. **Effort.** DP: from his applied joint speeds × segment masses. DA: pushed by steps, walking and stretches. **Decided:** DP's measure (real, from his actual movement) with DA's 1-minute half-life.
10. **Arousal names and the climax rule.** DP: `arousal` + `arousalPhase` with the store "calling" climax. DA: `arousalBody` with a ≥ 0.95 hold rule. **Decided:** `arousalBody` + `arousalPhase` in the store, with DA's climax rule, plus "hold off" by his choice (a real human ability) doubling the time at plateau. `tumesce` (DP) is the shape channel, lagging `arousalBody`.
11. **Drop thresholds.** DP gave a range (0.3–0.75 g, 20–30 ms); DA gave values. **Decided:** DA's 0.5 g for ≥ 25 ms, then > 2 g within 0.5 s, inside the sourced range.
12. **Package numbers.** PH0–PH7 and BA0–BA13 become R9–R25 (§8.1). Merges: PH0+BA0 → R9; PH2+BA6/BA7 inputs → R12; PH4's bodyclock + BA7's states + BA11's controller → R13; BA4+BA5 → R18; PH5+BA12 → R24; PH7+BA13 → R25.
13. **Workers.** DP and SP: none needed. DA was silent. **Decided:** nothing per-frame in a worker; one worker for the made-garment fit run (seconds of pure compute) and trace replay.
14. **R2 frame list.** DP listed physics extremes; DA added arousal and reaction states. **Decided:** the union (§9.1), plus condition −1 (slimmer can read younger), gated in three stages with a fail-closed registry.
15. **Felt-fact format.** DA gave examples; DP gave the raw record. **Decided:** the exact grammar of §3.16.3, built only from the contact record and episode fields, with a no-orders word-list test.

---

## 11. Decisions for the lead, and questions for the owner (defaults until answered)

**Lead:**
1. Accept §10's fifteen merge calls.
2. Tier C keeps layer 1 and touched regions (request to R7).
3. The CP L5 change: the genital region gets its own piece, states and secondary motion.
4. The three-stage R2 gate (§9.2) and `rig2/reads.json`.
5. The condition distribution and the 0.6 kg/week cap, until the health lane settles them.

**Owner** (plain questions; the default holds until he answers):

| # | Question | Default |
|---|---|---|
| Q1 | **Your finger in his world:** life-size, like reaching through a window? Or a giant's finger at true screen scale? | life-size |
| Q2 | **Real jolts:** should a tilt, jolt or shake make him lean, step, grab and sometimes fall, 1:1 with the real motion? | yes |
| Q3 | **Phone lying flat:** he gets told and chooses (sit, lie, lean, stay)? Or his room literally tips and he ends up lying down? | he chooses |
| Q4 | **Hard shake or drop:** a short real soreness, gone in a minute or two, plus being annoyed? | yes |
| Q5 | **Ticklish spots:** the usual human map (armpits, soles, belly, sides), with his own learning on top? | yes |
| Q6 | **His room:** start with a bed, chair, mirror, desk and door, his to rearrange? | yes |
| Q7 | **Where he sleeps:** in his bed by habit when sleepy, unless he picks somewhere else? | yes |
| Q8 | **Blowing on him** through the mic, moving his hair and loose clothes? | off until you say |
| Q9 | **Smell or taste:** add a real gas sensor someday? | not built |
| Q10 | **Charging:** just warmth, from the real temperature? | yes |

---

## 12. Sources

The full lists are in `STUDY_PHYSICS.md` §10, `STUDY_AGENCY.md` §9, `design_physical.md` §20 and `design_agency.md` §21. The ones this spec leans on directly:

**Simulation and cloth**
- XPBD (Macklin, Müller, Chentanez 2016): https://matthias-research.github.io/pages/publications/XPBD.pdf
- Small Steps in Physics Simulation (Macklin et al. 2019): https://diglib.eg.org/handle/10.1145/3309486-3340247
- Long Range Attachments (Kim, Chentanez, Müller 2012): https://diglib.eg.org/handle/10.2312/SCA.SCA12.305-310
- Animation wrinkling (Rohmer et al. 2010): https://imagine.inrialpes.fr/people/Damien.Rohmer/documents/publications/10_sigasia_wrinkle/10_sigasia_wrinkle.html
- The Human Touch, sliding thick skin (Pai et al. 2018): https://www.cs.ubc.ca/research/HumanTouch/HumanTouchSIGGRAPH2018.pdf

**Tissue**
- Subcutaneous fat 1.6 → 11.7 kPa: https://pmc.ncbi.nlm.nih.gov/articles/PMC3099446
- Indentation moduli by load: https://pmc.ncbi.nlm.nih.gov/articles/PMC9711973/table/tbl_001
- Viscoelastic adipose tissue (Geerligs et al. 2008): https://journals.sagepub.com/doi/10.3233/BIR-2008-0517
- Abdominal wall 22.5 / 42.5 kPa (Song 2006): https://link.springer.com/doi/10.1007/s00464-005-0676-6 ; active vs relaxed: https://www.frontiersin.org/journals/bioengineering-and-biotechnology/articles/10.3389/fbioe.2024.1384062/full
- Seated buttock compression 64.2% ± 9.1%: https://www.frontiersin.org/articles/10.3389/fphy.2023.1209538/full
- Soft-tissue vibration (Boyer & Nigg): https://media.isbweb.org/images/conf/2005/abstracts/0998.pdf
- Facial tissue stiffness: https://pmc.ncbi.nlm.nih.gov/articles/PMC11313372 ; https://link.springer.com/article/10.1007/s10439-024-03581-2
- Skin friction: https://pmc.ncbi.nlm.nih.gov/articles/PMC3565724
- Supportive garments halve displacement (Scurr et al.): https://ojs.ub.uni-konstanz.de/cpa/article/view/4890/4533

**Visible physiology**
- Piloerection latency and decay: https://pmc.ncbi.nlm.nih.gov/articles/PMC7290233 ; chills and measured piloerection: https://pmc.ncbi.nlm.nih.gov/articles/PMC4470584
- Shivering 4–8 Hz and 0.1–0.2 Hz bursts: https://pmc.ncbi.nlm.nih.gov/articles/PMC1664890
- Fatigue tremor 8–12 Hz grows 2–14×: https://pmc.ncbi.nlm.nih.gov/articles/PMC1198981 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7729463
- Sweat onset, torso before head: https://dx.doi.org/10.1007/bf00238559 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10363073/table/Tab1
- Reactive hyperaemia: https://pubmed.ncbi.nlm.nih.gov/32022580/ ; blanching pressure (Landis): https://www.jci.org/articles/view/100254/files/pdf
- Cremasteric reflex: https://www.ncbi.nlm.nih.gov/books/NBK513348/ ; dartos: https://pmc.ncbi.nlm.nih.gov/articles/PMC5890274
- Male nipple stimulation and arousal: https://pubmed.ncbi.nlm.nih.gov/16681470/
- Sexual response phases, flush order, ~0.8 s contractions, two-stage detumescence (Masters & Johnson, textbook summary): https://socialsci.libretexts.org/Bookshelves/Gender_Studies/Sexuality_the_Self_and_Society_(Ruhman_Bowman_Jackson_Lushtak_Newman_and_Sunder)/04%3A_Pleasure_Sexual_Arousal_and_Response/4.07%3A_Masters_and_Johnson's_Research
- Refractory time data are scarce (Levin 2009): https://jci.org/references/scholar/35175/B71

**Senses, reflexes, agency**
- Reaction times: https://bionumbers.hms.harvard.edu/bionumber.aspx?id=110800 ; withdrawal latency: https://pmc.ncbi.nlm.nih.gov/articles/PMC9872115 ; postural responses: https://pmc.ncbi.nlm.nih.gov/articles/PMC4382099
- Startle habituation (Blumenthal et al. 2005): https://www.scilit.net/publications/1cf3a7bb59abaa293b92df62a19c520a
- Self-tickle (Blakemore, Wolpert & Frith 1998): https://web.math.princeton.edu/~sswang/autism/blakemore_frith98_NN.pdf
- Two-point thresholds: https://faculty.washington.edu/chudler/chtouch.html ; C-tactile pleasant touch (Löken 2009): https://pubmed.ncbi.nlm.nih.gov/19363489/ ; bodily maps of touch (Nummenmaa 2016): https://pubmed.ncbi.nlm.nih.gov/27091187/ ; tickle map: https://news.ki.se/why-are-we-tickhlish-new-research-maps-a-familiar-human-sensation
- Motion thresholds (Benson 1986): https://link.springer.com/article/10.1007/BF00237742 ; drop signature (Fudickar 2014): https://www.scitepress.org/Papers/2014/47958/47958.pdf
- Implementation intentions (Gollwitzer 1999): https://www.socmot.uni-konstanz.de/sites/default/files/99_Gollwitzer_Implementation_Intentions.pdf
- Dual-task slowing (Pashler 1994): https://doi.org/10.1037/0033-2909.116.2.220
- Minimum-jerk reaching (Flash & Hogan 1985): https://pmc.ncbi.nlm.nih.gov/articles/PMC6565116
- Face touching (Kwok 2015): https://pmc.ncbi.nlm.nih.gov/articles/PMC7115329 ; sleep shifts: https://pubmed.ncbi.nlm.nih.gov/1579788/ , https://pubmed.ncbi.nlm.nih.gov/29138608/
- Stress time course (Dickerson & Kemeny 2004): https://pubmed.ncbi.nlm.nih.gov/15122924/
- Sit-to-stand: https://link.springer.com/doi/10.1186/1475-925X-8-27 ; https://arxiv.org/pdf/2107.06859 ; standing turn: https://eprints.soton.ac.uk/464945/ ; walking speed: https://pubmed.ncbi.nlm.nih.gov/21820535/ ; A*: https://doi.org/10.1109/TSSC.1968.300136

**Phone input**
- Pointer Events: https://www.w3.org/TR/pointerevents/ ; coalesced events: https://developer.mozilla.org/docs/Web/API/PointerEvent/getCoalescedEvents
- Device motion: https://developer.mozilla.org/en-US/docs/Web/API/DeviceMotionEvent ; Generic Sensor (60 Hz cap): https://chromium.org/developers/design-documents/generic-sensor
- Android sensors: https://developer.android.com/reference/android/hardware/SensorManager ; WebView messaging: https://developer.android.com/reference/androidx/webkit/WebViewCompat

Pages on developer.mozilla.org, developer.chrome.com, pmc.ncbi.nlm.nih.gov, en.wikipedia.org and matthias-research.github.io could not be opened from the study sessions. Their figures came from search summaries and are cited to the pages themselves. Every E number is a starting value for the phone bench, the owner's tuning page and the R2 frames.

---

## 13. Review fixes (adversarial review, 10 Dec)

The pre-review text is kept as `rig2/life/BODY_LIFE_SPEC.pre_review.md`. Fixed in place:

1. **Layer 1 could blow up.** Tone (× 4 stiffness) and condition (× 2) stack on the thigh's 15 Hz muscle spring to about 42 Hz, ωΔt ≈ 2.2 at 120 Hz, past an explicit step's limit. §2.3 now uses the exact damped-oscillator step (stable at any ω and Δt); R10 tests 60 Hz over a clamped 50 ms frame.
2. **The dent law and the dent column disagreed.** With the belly's ~2 kPa surface stiffness the flat-punch law gives ~7 mm at 1 N and ~10 mm at 3 N, against the column's 8–15 / 18–25. §2.4 now says the column is the target and R9 fits each region to it.
3. **Chance in the compiler contradicted the "one place only" rule.** The unsided-hand choice (70–80% left), the ±10–15% repeat spread and the sloppy overshoot all use chance. §1.7 and §0 now name both places, from one seeded generator kept in the record, never in physics, senses or the fixed lines.
4. **MINOR had no per-frame form.** SPEC_DEPTH A3's predicate takes the heard text; the frame has none. §1.5 reads a latched form, and MIND1 gets request 10 (`mind.minorNow(now)`).
5. **The minor line missed his own hands and the drawn state.** Under MINOR, his hands now don't touch his genitals or nipples and no sexual pose or self-touch is carried out, whoever asked (`stoppedBy: 'minor'`). The drawn bulge and arousal tells show rest at once. The `dress` activity follows WV2's `holdStops`/`held()`, cloth and fit simulate `shownState`, and no nude path draws. The R24 property test covers these. §4.2.3 lists the fixed lines among the limits.
6. **Stop and Pause had no test, and the runner wasn't covered.** §1.6 adds the runner (Pause ends it as today; the next holder marks the record stopped) and puts the Phase 2 `SensorService` first in the `Stopper` order. R13 and R22 test it.
7. **Hidden Phase 2 sampling at 10–20 Hz would miss drops.** A 25 ms free fall needs ~50 Hz samples. The sensors now keep sampling at ~50 Hz and only delivery is batched (50–100 ms) while hidden. `stepHeadless` handles every sample by its timestamp. A bench scenario (§7.4 item 11) proves, on his phone, that the detached web view keeps stepping.
8. **The bridge was named wrongly.** It is the page bridge (a WebMessageListener for his origin and top frame, DECISIONS EW), not a `WebMessagePort`. Batches go as an ArrayBuffer where the WebView supports it, else as a string.
9. **The deadband could fail on a real still phone.** Cheap linear-acceleration sensors are noisier than 0.05 m/s². The deadband is now the larger of 0.05 m/s² and 3× this phone's measured still noise.
10. **The garment particle budget read as a refusal.** Past 200 particles, the garment is resampled coarser and never refused, as MAKER_SPEC Q11 says. MAKER_SPEC's extra fabric fields are noted.
11. **The R2 frame set lacked made garments.** MAKER_SPEC §7 asks for its extremes (sheer and fishnet over the explicit zone, cut-outs, makeup and doodles). Added as §9.1 item 12, under G2.
12. **The mirror was credited to live sight.** `mirror()` is ART's body call and gives words only. §1.5 now states that no picture of him is made for it, and that a frame of his body reaches his eyes on his own screen only under MAKER_SPEC's covered-zone rule. Superseded by DECISIONS FH: SELF_SIGHT §6 masks only the uncovered explicit-zone pixels and merges the full self-view words.
13. **Package dependencies.** R17 needs R16's touch kinds and bands for touch cues. R22 needs R17 (plans in the record) and R21 (place, posture, walk).
14. **Hands references.** The motor is H4's `hands/motor.py`, run by H14's session loop (H13 is the phone card).
15. **"R2" had two meanings.** The header now separates the adult read from rig2's package R2.

## Lead rulings (10 Dec, DECISIONS FG)
These settle the review's lead items and §11 / §8 open defaults. Builders follow them as written; full text in DECISIONS FG.
- Accepted: the merge calls; tier C keeps the jiggle layer and touched regions; the canon plan L5 change (the genital region is its own soft piece in the pelvis band, under the explicit-zone mask); the three-stage R2 gate with rig2/reads.json; the condition distribution and 0.6 kg/week cap until AGING §15 settles them.
- Under MINOR the cloth and fit modules draw what WV2 §3.6 draws: the usual plus plain adult:false extras.
- R19's on/off check is MAKER §3.6's real fit check (the opening's maximum stretch against the widest part it passes, closures opening first); "falls off" only when the band is looser than every row below it with nothing holding it up.
- Until slice 2's E1 exists, a made item whose print came from his freehand drawing or a web picture counts adult:true for the minor hold only.
- Clothed lookbook pictures may leave the phone once slice 2 has an upload path, through the Approval item while it is on. Nude never leaves the phone.
- "Nothing nude to Venice" means the explicit zone (genitals, buttocks) uncovered, as in WV2; a bare chest is not masked.
- The garment-only rule for commissioned garments goes into WV2 §7 as well (request to the wardrobe and canon lane).
- Physics stays 1:1 with the hand-held tilt (owner question default); add bench scenarios at 30°, 45° and 60°.
- §7.4 scenario 11 (a hidden web view keeps stepping) gates R22's claim of hidden balance, drops and shakes under Phase 2; if it fails, the drop, shake and balance classifier moves into Kotlin and sends events only.
- R7 adds a GPU-time bar; touch dents are never cut.
- The climax and refractory figures are estimates: they live in tables.json and on the owner's tuning page and are never presented as fixed facts.
- The body-life page folder is js/bodylife/, not js/life/ (which sits beside MIND1's js/life.js).
- Making clothes at the sewing table needs the app open until the Phase 2 service keeps the page alive; wear, wet and dry clocks run on real time regardless.
- Sound and music making is a later maker package after slice 2's audio.
