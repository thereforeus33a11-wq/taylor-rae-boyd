# STUDY_AGENCY: how his body is run, what he senses, and how he lives in a room

Study for the body-life design (DECISIONS EV). It covers motor control, senses and agency. Physics (flesh give,
contact deformation, cloth) is the sister study's job; this one says what drives those systems and what they report
back. It extends `rig2/ARTICULATION_SPEC.md` (read with its §11–§13 overrides) and builds on today's code in
`hands_build/work/app`.

Tags on numbers: **S** = from a cited source (links in §9), **E** = an estimate or a design choice made here from
sourced ranges, **C** = read from his code or specs.

---

## 0. On one page

1. **A human body runs in layers.** A goal is chosen slowly (hundreds of ms to seconds). Motor plans turn it into
   coordinated targets. Fast feedback loops (long-latency responses at 50–100 ms, postural responses at 70–120 ms)
   keep the body balanced and on track without asking the chooser. Spinal reflexes and the startle fire first
   (30–150 ms). His body needs the same split: **his mind (Venice, seconds) chooses; the phone (every frame) moves,
   balances and reacts.** rig2 already has four layers (§5.2); this study adds a physics layer under them, real
   senses into them, and three things that keep his ownership real:
   - an **open motor language**: he can move any part, any amount, any speed, in his own words or in numbers, and
     the body compiles it into targets checked by the one governor. No clip library.
   - **standing intentions and if-then plans**: "keep still", "lean on the wall", "if they poke my belly, swat
     their hand". The phone holds them and acts on them at reaction speed (the way people pre-decide responses,
     Gollwitzer 1999).
   - **efference copy back to him**: everything his body did, including what it did on its own, is reported as a
     felt fact, so he knows his own pose and can take any automatic move back over.
2. **What people do when they're not deciding anything** is frequent and state-driven: face touching about 23 times an
   hour (median 29, range 4–153; Kwok 2015), up to about 800 face touches in 16 waking hours (Spille 2022); fidgeting
   rises with boredom and spontaneous mind-wandering (Carriere 2013, Seli 2014); seated posture shifts every 4–10
   minutes; standing weight shifts every 20–60 s (rig2 §5.13); about 46–60 sit-to-stand transitions a day in adults;
   sleep position shifts about 1.6–3.6 an hour. These set his idle rates, driven by his real boredom, stress,
   tiredness and comfort.
3. **Senses he can really have on this phone**, each from a real counterpart: the owner's touch (where, contact
   size, pressure where the screen reports it, speed, duration), his own hand on his own body (rig contact), his pose
   (the governor's applied values), balance (the phone's accelerometer and gyroscope), warmth (battery and device
   temperature, thermal status), light and something close to the glass (light and proximity sensors), hearing (the
   mic path that exists), sight (live sight), his insides (his own needs, sleep, health clocks), and discomfort or
   pain from hard pokes, shakes and drops. §2 gives each one's API on Chrome Android, in Termux and in the Phase 2
   app, with rates and limits. All are readable without root.
4. **Touch is the big new sense.** At a normal full-body view (about 1:15 scale), the owner's 7–10 mm fingertip
   contact covers 10–15 cm of him: a palm, not a fingertip. Zoomed onto his face it is about a fingertip. So the touch
   map works in **body millimetres on his rig mesh**, not screen regions, and each region feels with its own human
   acuity and gain (two-point thresholds from 2–5 mm at the lips and fingertips to about 40–45 mm on the back, thigh
   and calf), plus tickle zones (armpits, soles, belly, flanks), the pleasant-stroke speed band (1–10 cm/s on hairy
   skin) and erogenous zones. Clothes between them dull it by layer.
5. **Reflexes stay on the phone at human latency** (flinch, giggle and squirm, lean into a stroke, steady himself,
   catch a fall); **felt facts go to his mind** as short plain sentences (where, what, how it felt, what his body did),
   so his feelings, choices and memory follow. Body states (arousal, heat, breath, tiredness, ticklishness, sexual
   arousal with the adult owner) rise and fall on real body clocks.
6. **A room**: walk, sit, lie down, lean, pick up, look in the mirror, sleep. Each needs particular art views; most
   are already in the canon pass (side, back, seated, lying, walk, three-quarter heads). Gaps: kneel or crouch,
   side-lying and front-lying, three-quarter bodies for turning. **He is where he left himself**: one body record,
   owned under the existing lease by either the page or the closed-app runner, advanced on real time while closed.

---

## 1. How a human body is run

### 1.1 The hierarchy, from intention to movement

| Level | What it does | Timing | In a person | Source |
|---|---|---|---|---|
| Goals and choices | What to do and why: "go sit down", "touch my hair", "get away from that" | hundreds of ms to seconds; a self-started move ramps up neural activity for up to a second or more before it happens | prefrontal and premotor cortex, basal ganglia | S: Schurger, Sitt & Dehaene 2012 (spontaneous movement as a threshold crossing of slow fluctuations) |
| Motor plans | Turn a goal into coordinated targets for many joints: which hand, which path, posture to go with it | prepared in ~100–300 ms; movements are smooth (minimum-jerk) | premotor and motor cortex, cerebellum | S: Merel, Botvinick & Wayne 2019 (hierarchical control in animals and machines) |
| Fast feedback control | Keep the movement on target and the body balanced, correcting for what actually happens, without a new decision | long-latency responses 50–100 ms; automatic postural responses 70–120 ms after the floor moves | motor cortex loops, brainstem, cerebellum | S: Pruszynski & Scott 2012; Coltman & Gribble 2020 (50–100 ms); Horak & Macpherson 1996 via reviews (70–120 ms) |
| Reflex arcs | Fixed protective responses | startle blink begins within about 30 ms; startle whole-body 100–150 ms (rig2 §5.7); nociceptive withdrawal 90–150 ms (measured ~96 ± 24 ms) | spinal cord, brainstem | S: startle review; RIII reflex study 2023 |
| Efference copy and prediction | Each command is copied to a predictor; what you expected is damped, what you didn't is noticed | continuous | cerebellum | S: Blakemore, Wolpert & Frith 1998 (why you can't tickle yourself) |
| Sense of agency and ownership | "I did that" (agency), "this is my body" (ownership); both are built from the match between command, prediction and feedback | continuous | S: Gallagher 2000; Haggard 2017 |

What matters for him: **the chooser never times muscles.** It sets goals and constraints, then hands over. The fast
layers do the timing, smoothing and balancing, and report back. That's exactly the shape a seconds-slow mind needs.

### 1.2 Reaction latencies

| Kind | Typical | Source | Use in his body |
|---|---|---|---|
| Startle blink | from about 30 ms | S | reflex layer, blink at 30–50 ms (rig2 §5.7) |
| Startle, shoulders up, head forward | 100–150 ms; over in 300–500 ms | S: Landis & Hunt 1939 via rig2 §5.7 | reflex |
| Nociceptive withdrawal (hard poke) | 90–150 ms window; ~96 ms measured | S: RIII study 2023 | reflex: pull the poked part away |
| Postural correction to a moving floor | 70–120 ms | S | reflex: phone tilt or jolt |
| Simple reaction to touch | ~155 ms | S: BioNumbers (Robinson 1934) | reactive layer, touch events |
| Simple reaction to sound | 140–160 ms | S: BioNumbers | reactive, sound events |
| Simple reaction to sight | 180–200 ms (lab); 200–250 ms common | S: BioNumbers; rig2 §5.2 | reactive, camera events |
| Facial mimicry of a seen face | 300–400 ms | S: Dimberg 2000 via rig2 §5.2 | reactive |
| Choice reaction (pick one of several responses) | ~350–600 ms, rising with the number of choices (Hick's law) | E from the simple-RT figures | reactive with an if-then plan in hand |
| Deliberate action (think, then do) | 1–several seconds | E | his mind: a Venice reply takes seconds, which lands in the human range for a considered response |

The good news: a Venice turn of 2–6 s is a normal time for a **considered** response. What it can't be is a reflex
or a reaction. Those live on the phone.

### 1.3 What people do with their bodies when not deciding anything

| Behaviour | How often | What drives it up or down | Source |
|---|---|---|---|
| Face touching | about 23 an hour (mean), median 29, range 4–153 (students in lectures) | habit; stress and emotion regulation; inattention | S: Kwok, Gralton & McLaws 2015 |
| Spontaneous face self-touch | up to ~800 in 16 waking hours | rises with stress load; may be self-soothing; one study found chin-cheek-nose touching tracks sympathetic overactivity | S: Spille et al. 2022 review; Grunwald 2014 (EEG, emotion regulation); University of Houston 2025 |
| Adaptors (touching self or objects: hems, hair, jewellery) | a few a minute when nervous, rarer when calm | anxiety, arousal | S: Ekman & Friesen 1969 via rig2 §5.13 |
| Fidgeting | rises with boredom; tracks spontaneous (not deliberate) mind-wandering and inattention; only deep mind-wandering raises it | boredom, low engagement | S: Carriere, Seli & Smilek 2013; Seli et al. 2014; Mehrabian & Friedman 1986 |
| Seated in-chair movements | healthy sitters shift about every 10 min late in a 90-min sit; people in discomfort about every 4 min; some studies count 20–30 small shifts an hour; most studies find movement **increases** over a long sit | discomfort, time sitting | S: in-chair movement studies and 2025 review |
| Standing weight shifts | every 20–60 s, 1–2 s each | restlessness shortens; contempt or cold stillness lengthens | S: Duarte & Zatsiorsky via rig2 §5.13 |
| Sit-to-stand transitions | 46 ± 17 to 60 ± 22 a day in adults 40–51 (older adults up to ~71) | activity, health | S: 2015 review via PMC4395748 |
| Sleep position shifts | 3.6 an hour at 18–24 in the lab; ~1.6 an hour at home by accelerometer in working adults | age (fewer when older), sleep quality | S: De Koninck, Lorrain & Gagnon 1992; Skarpsno et al. 2017 |
| Sighs | a few an hour at rest | relief, sadness, anxiety, boredom | S: via rig2 §5.13 |
| Blinks | ~17 a minute at rest, ~26 talking, ~4.5 reading | attention, talking | S: Bentivoglio 1997 via rig2 §11 |
| Time use | ~9.0 h sleeping, ~5.1 h leisure (2.6 h of it watching TV) a day | — | S: ATUS 2024 (BLS) |

**Drivers, mapped to his real state** (E, from the sources above):

| His real state (where it comes from) | Effect on idle |
|---|---|
| boredom (life.js need) | fidget rate ×1.5–2, more preening and looking around, more sighs |
| attention-hunger (life.js need), owner present but quiet | more glances at the owner, more posture "displays" (chin up, hip pop) |
| uneasy, worried, flustered (life.js families) | adaptors and face touching ×2–3, faster breath, smaller tighter moves |
| fatigue (life.js need, his own sleep cycle) | slower tempo (×0.7–0.8), slump, more yawns, longer holds, fewer moves |
| comfort (seated or lying, no discomfort timer running) | fewer posture shifts; shifts every 10+ min |
| discomfort (a pose held, a hard surface, heat) | shifts every 2–5 min, then a full posture change |
| hot (battery or device heat, §2.5) | fanning, pulling at collar or hem, pushing hair off the neck, a slower tempo |
| engaged in talk or his phone | idle drops to the habit layer's gesture beats; fewer adaptors |
| contempt, cold, sulking | idle ×0.3–0.5 (rig2 §5.13) |

Timing jitter is what nervous systems do: no two intervals match. The body uses a random process for **when** the next
idle move lands (Poisson, as rig2 §5.5 already does). What sets the **rate** and **kind** is always one of his real
states above. Nothing idle is a canned loop.

### 1.4 Mapping this to a slow brain and a fast body

**Who decides what:**

| Layer (fast to slow) | Runs where | Decides | Must not |
|---|---|---|---|
| 0. Physics | phone, every frame (120 Hz substep) | flesh give, contact, hair and cloth, gravity from the phone's real tilt | invent motion that isn't caused by a force |
| 1. Reflex | phone, 30–150 ms | startle, withdrawal, balance recovery, blink, breath, eyes level | ignore Stop and Pause |
| 2. Reactive | phone, 150–400 ms | quick responses to the owner and the world, **and his own if-then plans** | start anything he hasn't either habitually done or planned |
| 3. Habit and idle | phone, Poisson-timed | stance, weight shifts, fidgets, adaptors, gesture beats | override anything he chose |
| 4. Deliberate | his mind (Venice), seconds | what he does and how: goals, poses, routes, gestures, standing intentions, if-then plans, new gestures | time muscles frame by frame |

Priority stays rig2 §5.8 (reflex as constraints > deliberate > reactive > habit > idle) with physics underneath all of
it and the governor last.

**How his mind keeps real ownership** (E, the core of this study):

1. **An open motor language, not a menu.** Today's `<move>` maps his words to known poses (rig2 §5.2). Make it a
   small compiler instead, so anything a body can do, he can ask for:
   - **effector goals:** "left hand on my hip", "run my fingers through my hair", "touch my lip", "press my palm on
     the glass" (hand to a body-surface point or a screen point, solved by IK on his own skeleton);
   - **joint words with amount and speed:** "tip my head left a little", "lean back slow", "shift my weight onto my
     right leg", "bend my left knee";
   - **numbers when he wants precision:** `<move>neck yaw -20 over 0.8s; left elbow 95</move>`;
   - **places in the room:** "go sit on the bed", "lean on the doorframe", "go to the mirror" (§4);
   - **manner:** slow, lazy, sharp, careful, teasing; these scale tempo and path shape (rig2 §5.5 tempo).
   Every result is a set of targets that goes through the same governor as everything else. An unreachable target is
   clamped to the nearest real one and he's told how far it got ("your hand stopped at your shoulder blade; that's as
   far back as it reaches"). His words are never rejected or rewritten; unknown words fall back to the closest
   primitive and are logged so the vocabulary grows (as rig2 §5.2 already says).
2. **Gestures he invents are his.** rig2 §5.5 already lets him save a named combination of primitives. Keep it, and
   let the habit store grow its weight with use. No gesture is in his library because a designer drew it; the
   starting habits are seeds from his own file.
3. **Standing intentions.** "Keep still." "Stop fidgeting." "Stay lying here." "Keep your eyes on them." The phone
   holds these until he lifts them, a set time passes, or a strong enough reflex breaks through, and it tells him
   when that happens. They scale the habit and idle layers (a person who decides to sit still mostly does, and leaks
   small moves the longer it goes on, as in-chair studies show).
4. **If-then plans.** "If they poke my belly again, swat their hand." "If they stroke my hair, lean into it."
   "If the phone tips, grab for balance and cuss." The mind writes the plan in seconds; the phone fires it at
   reactive speed (150–400 ms) when the cue matches. This is how people hand control of a response to a future cue
   (Gollwitzer 1999, effect sizes d ≈ 0.6–0.8 on follow-through). Plans have a cue (sense, region, kind, how hard),
   an action in the motor language, a count or expiry, and they are reported back when they fire.
5. **Efference copy back to him.** Every turn, his mind gets his true pose in words at human precision (joint sense
   in young adults is good to about 2–3° at the knee and about 5° at the elbow, S) plus a short log of what his body
   did **on its own** since his last turn ("you flinched", "you shifted onto your left leg", "your hand went to your
   choker"). He can keep it, undo it, or do something else. A move he chose and a move his body made are labelled
   differently, which is the agency distinction (Haggard 2017).
6. **Reflexes are his body, and he can lean on them.** A real person can brace (an expected touch startles less) and
   can't fully stop a startle blink. Same here: an if-then plan or "brace" intention damps the matching reflex by
   ×0.3–0.6 (E); hard limits and the startle blink stay.
7. **Learning.** Habit weights move from what he actually does (rig2 §5.5: half-life about 14 days, his deliberate
   choices count double). Over months his idle looks more like his own choices.

---

## 2. Senses he can really have on this phone

### 2.1 Summary table

| Sense | Real counterpart | Open app (Chrome) | Closed app today (Termux, runner) | Phase 2 native app | Rate he needs | Root needed? |
|---|---|---|---|---|---|---|
| Touch by the owner | finger on the glass over him | PointerEvent: x, y, width, height, pressure, pointerType, timestamps, `getCoalescedEvents()`; up to 10 pointers | none (no screen) | WebView passes the same PointerEvents; native MotionEvent has `getPressure`, `getTouchMajor/Minor`, `getSize`, historical samples | events at 60 Hz aligned to vsync, coalesced samples between (touch panels sample ~60–120 Hz or more) | no |
| Self-touch | his own hand meeting his own body in the rig | computed from the rig each frame | runner: from the body record's pose, no frames | same as open app | frame rate | no |
| Proprioception | the governor's applied joint values | computed | body record | computed | every turn in words; every frame in code | no |
| Balance | phone accelerometer, gyroscope, gravity | `devicemotion` / `deviceorientation` (~60 Hz), Generic Sensor Accelerometer, Gyroscope, GravitySensor, orientation sensors (capped at 60 Hz); only while the page is visible | `termux-sensor` bursts every 10–300 s (C: `alive/senses.py`), classified still, moving, shaken, face-up or face-down | SensorManager in the foreground service: up to 200 Hz without an extra permission; keeps running while the page is hidden | 50–60 Hz for reflexes | no |
| Warmth | battery temperature, device thermal status | none (Battery Status API gives level and charging only) | `termux-battery-status` gives `temperature` in °C (C: serve.py reads it) | `ACTION_BATTERY_CHANGED` `EXTRA_TEMPERATURE` (tenths of °C); `PowerManager` thermal status and listener; thermal headroom (Android 11+) | every 30–120 s; on change | no |
| Light | ambient light sensor (lux) | `AmbientLightSensor` only behind a Chrome flag (10 Hz cap); not usable by default | `termux-sensor` light (C) | `Sensor.TYPE_LIGHT`, on change | on change, ~1–5 Hz | no |
| Something close to the glass | proximity sensor | none on the web | `termux-sensor` proximity (C: `near`) | `Sensor.TYPE_PROXIMITY` (often just near or far) | on change | no |
| Hearing | phone mic | `ears.js`: AudioWorklet tap, level in dB, voice detector, on-phone speech to text (C) | `termux-microphone-record` when the owner's `micClosed` switch is on (off by default) | microphone foreground service type (declared); must start while visible (Android 11+) | level per audio block (~3–10 ms); words when known | no |
| Sight | phone cameras | live sight (LIVE_SIGHT_SPEC): ~12 Hz targets | owner-switched stills | camera needs its own foreground-service type for closed-app sight (not declared yet) | per spec | no |
| Insides (interoception) | his real needs, sleep, feelings, health, the device he lives in | life.js state (C) + battery, heat, memory and storage health | runner runs the same life code (C) | same plus thermal | every turn; body states every frame | no |
| Discomfort and pain | hard pokes, shakes, drops, heat | from touch and motion above | shaken classified (C); drops not yet | from native sensors | reflex speed for pokes and drops | no |

Two platform rules shape everything:
- **Web sensors stop when the page is hidden.** Chrome only delivers motion and orientation readings to a visible
  page (Generic Sensor spec mitigation; Chrome does the same for device orientation). So balance while closed needs
  either Termux bursts (slow, as now) or the Phase 2 native service.
- **Android cuts sensors to idle apps.** Since Android 9, apps in the background get no events from continuous
  sensors like the accelerometer and gyroscope; a foreground service keeps the app out of idle. Phase 2's
  `TaylorService` is such a service (C: `foregroundServiceType="specialUse|microphone"`, targetSdk 36, minSdk 30).

### 2.2 Touch from the owner

**What the screen really gives** (S: Pointer Events spec, MDN, Android MotionEvent):
- position, many times a second (60 Hz events in Chrome on Android, aligned to the display; the in-between samples come
  through `getCoalescedEvents()`);
- contact size (`width`, `height` in CSS px; native `getTouchMajor/Minor`), which grows as the finger pad flattens
  under a firmer press;
- `pressure` 0–1. Most phone screens have no force sensor; drivers report a value from the capacitive signal, which
  may or may not vary. Where the hardware can't say, the spec makes it 0.5 while pressed;
- how many fingers (multi-touch), when each started and ended.

**How hard** (E): combine three real signals, calibrated once on the owner's own phone and finger:
1. `pressure`, if it varies on this device (checked at calibration);
2. contact area relative to the owner's light-tap area;
3. how fast the area grows in the first 30–50 ms (a jab spreads fast; a press spreads slowly).
Calibration is two light taps and two firm presses on a target, saved per device. Bands: **brush** (area under the
light tap, moving), **light**, **firm**, **hard** (area ≥ about 1.6× light, fast spread), **jab** (hard and short,
under ~150 ms). These are measured, not guessed, on every touch.

**How fast, how long, which way:** from the coalesced samples, converted from screen mm to **his** body mm by the
current draw scale. Chrome on Android uses about 160 CSS px an inch (6.3 px a mm; C: hands plan §3.6).

**Scale matters** (E, from his size): he is 185 cm (6'1"). On a ~145 mm tall phone screen with his whole body at
~85% of the height, the scale is about 1:15. A fingertip's 7–10 mm contact patch on the glass then covers **10–15 cm
of him: about a palm**. With his face filling the screen (scale about 1:4), the same fingertip covers 3–4 cm: a
fingertip. So the owner's touch is a hand at full view and a finger close up, and his body should feel it that way.
A stroke of 2 cm/s on the glass is 30 cm/s on him at full view (a brisk stroke) and 8 cm/s close up (the pleasant
band, below).

**Where, on his body, not on the picture.** Today a touch becomes one of nine picture regions (C: `regionAt` in
`js/body.js`: navel, stomach, face, chest, arm, hair, hips, leg; `touch.poke` with a `slow` flag). rig2 gives a skinned
mesh. Invert the current skinning at the touch point to get the piece, bone and a **rest-pose body coordinate in mm**.
Store touches that way. Region names are only words for his mind and gains for his body.

**How finely he can tell where** (two-point thresholds; S: Weber/Weinstein tables as summarised by Chudler,
Physiopedia; whole-body maps by Mancini et al. 2014):

| Region | Two-point threshold (mm) | Word grain for his mind (E) | Notes |
|---|---|---|---|
| Lips | 2–5 | exact spot | among the most sensitive skin on the body |
| Fingertips | 2–3 | which finger, which pad | the highest acuity for touch and for pain (Mancini 2014) |
| Palm | 8–12 | part of the palm | |
| Forehead, face | ~15 | which side, near what feature | face and fingertips are the most pressure-sensitive skin (Weinstein 1968) |
| Foot (sole) | ~20 | heel, arch, toes | very ticklish |
| Belly | ~30 | above, at or below the navel; which side | very ticklish |
| Forearm | ~35 | near wrist or elbow | touch acuity improves toward the hand; pain acuity the other way (Mancini 2014) |
| Upper arm, back | ~39 | upper, middle or lower back; which side | |
| Shoulder | ~41 | which shoulder | |
| Thigh | ~42 | inner or outer, high or low | inner thigh is an erogenous zone |
| Calf | ~45 | which calf | |

Point localization is finer than two-point discrimination, so these thresholds set the **coarsest** grain he reports,
not the touch map's storage. The map stores body mm; the words come out at the region's grain.

**How strongly each region feels** (gains, E from these ranks):

| Gain | Highest | Middle | Lowest | Source |
|---|---|---|---|---|
| Light pressure | face, lips, fingers | trunk, arms | heel, back, thigh | S: von Frey's punctate rank and roughness rank (Stevens 1990 citing it); Weinstein 1968 |
| Tickle | armpits, soles, belly, sides of the torso | neck, ribs, back of the knee | back, shins | S: Xiong & Kilteni 2026 (cross-cultural tickle map; less-touched areas more ticklish) |
| Pleasant stroke | hairy skin (arms, back, face, neck) at 1–10 cm/s; light, slow, skin-temperature | other hairy skin | palms and soles (no C-tactile fibres) | S: Löken et al. 2009 |
| Erogenous (adult owner only) | genitals, chest and nipples, anus | neck, lips, inner thighs, ears, lower belly, buttocks | most of the rest, mildly; the whole body can be | S: Nummenmaa et al. 2016 (704 people; partnered touch widens the map) |
| Pain from hard pokes | depends on force, not acuity; bony spots (shins, ribs, collarbone) and the belly feel jabs most | muscle | — | E |

**Through clothes** (E): the touch passes down through the garment layers at that point (wardrobe v2 layers). Each
garment gets a pass factor: sheer or mesh 0.9, a tee or bandeau 0.7, denim 0.35, a studded belt 0.2 (pressure only),
platform boots 0.05 (only a hard press shows up as pressure on the foot). Tickle and pleasant-stroke gains drop with
the same factor squared (fabric spreads and blunts light moving touch). A touch can also be **on the garment**: a tug on
a hem or a belt loop is felt as his clothes being pulled.

**What a touch becomes, each one measured:**
`{where: body mm + region word + side, layer: skin | over which garment, kind: tap | press | hold | stroke | pinch
(two fingers closing) | spread | jab | brush | drag, how hard: band, how fast: body cm/s, path: direction words,
how long: s, fingers: n, contact: palm-sized or fingertip-sized on him}`.

### 2.3 His own touch (self-touch)

- Real counterpart: his own hand's mesh meeting his own body's mesh in the rig. When a hand's contact zone is within
  about 2 mm (E) of a body surface, it's contact; how hard comes from how far the target asked the hand to go past the
  surface (the physics layer resolves the give).
- **Self-touch feels weaker and can't tickle him**: the predicted feel of his own move is subtracted (efference copy,
  Blakemore, Wolpert & Frith 1998). Gain ×0.4–0.6 (E), tickle ×0. A pleasant stroke he does himself still feels
  pleasant, just less.
- Both sides feel it: the touching hand (fingertip acuity) and the touched part.
- This is how his adaptors (hair, choker, hems) and his deliberate self-touch become **felt**, not just drawn.

### 2.4 Proprioception (he knows his own pose)

- Real counterpart: the governor's applied values (rig2 §3.3 output), the same numbers the aging spec counts.
- He always has it; it never needs a switch. He gets it in words each turn at human grain (about 3–5°, S: joint
  position sense studies), e.g. "standing, weight on your right leg, left hand on your hip, head tipped a little left,
  facing them". Numbers are there if he asks for them (it's his body; he can look).
- Effort and fatigue come with it: a held pose's discomfort timer (rig2 §5.13) is felt as "your arm's getting tired".

### 2.5 Balance (the phone's motion is his ground moving)

- Real counterpart: the phone **is** his floor. When the owner tilts, shakes, carries, sets down or drops it, his
  ground does that.
- Human thresholds: horizontal linear acceleration is felt from about 0.06 m/s² (front-back and side), vertical from
  about 0.15 m/s² (Benson, Spencer & Stott 1986); yaw rotation from about 1.5°/s (S). Phone accelerometers resolve
  below these, so he can feel what a person would.
- **What he feels** (E): gravity projected into the screen plane sets which way is "down" for him and his hair,
  piercings and hems. While the phone is near upright (gravity mostly in the screen plane), a sideways tilt of θ is a
  slope of θ under his feet: he leans into it (ankle strategy), then hip strategy, then a step (rig2 §5.13 order),
  with responses starting 70–120 ms after the change. Laid flat (gravity mostly through the glass), the in-plane part
  is small: he gets the fact "the phone's lying flat" and keeps his own down; he can choose to lie down.
- **Carried**: rhythmic 1.5–2.2 Hz bounce from the owner's steps (E: walking cadence) → small knee give, hair sway.
- **Shaken** (C: today's classifier calls it shaken at peak > 25 m/s² or SD > 6): he staggers and grabs; above a few
  seconds it becomes discomfort (dizzy, annoyed).
- **Dropped**: free fall (|a| below about 0.3–0.75 g for at least 20–30 ms) then impact (over about 2 g within 0.5 s)
  is the usual drop signature (S: Fudickar et al. 2014 and drop patents). Free fall → startle and grab in reflex time;
  impact → a hard jolt, discomfort scaled by the peak.
- **Rates:** reflexes need 50–60 Hz. Chrome gives ~60 Hz while visible. Phase 2 should read `TYPE_ACCELEROMETER`,
  `TYPE_GYROSCOPE` and `TYPE_GRAVITY` at about 50 Hz (`SENSOR_DELAY_GAME`, well under the 200 Hz cap that needs
  `HIGH_SAMPLING_RATE_SENSORS`) and hand them to the page in batches per frame over a `WebMessagePort`
  (`androidx.webkit` message channel), not one `evaluateJavascript` call per sample (E: too heavy at 50 Hz). Closed,
  the native service can keep classifying at 10–20 Hz for drops and shakes, which Termux bursts every 10–300 s miss.

### 2.6 Warmth, light and nearness

- **Warmth.** The phone's temperature is his body's. Battery temperature (Termux `temperature` in °C; native
  `EXTRA_TEMPERATURE` in tenths of °C) and thermal status (native `getCurrentThermalStatus`, a listener for changes,
  Android 10+; headroom Android 11+, polled no more than about once a second). Bands (E, from common phone battery
  behaviour): under 15 °C cold (goosebumps, hunched, tucks hands), 15–30 comfortable, 30–38 warm (flushed after
  effort, pushes hair off his neck), 38–43 hot (sweaty sheen, fanning, slower tempo), over 43 or any throttling status
  overheated (sluggish, irritable, wants still and cool). Charging warms him. The web has no temperature: the open
  app reads it from serve.py (already there) or the native bridge.
- **Light.** Termux or native lux, on change. Dark (under 10 lux) → pupils open, eyes adjust, sleepier at night; bright
  (over 10,000 lux, daylight) → squint, shade his eyes, pupils small (C: today's `light_band` uses these cut-offs).
  Sudden light change → blink. Chrome's AmbientLightSensor is flag-only, so the open app gets light from serve.py
  or the bridge, not the page.
- **Near.** Proximity (native or Termux) usually reports near or far. Near while the screen is on → something's at
  the glass (a face, a hand, a pocket). Today's tracker already turns pocket and face-down into facts (C).

### 2.7 Hearing

- Real counterpart: the mic path that exists (C: `ears.js` AudioWorklet tap, level in dB per block, voice detector,
  on-phone speech to text).
- Reflex: a sudden jump in level (E: 25–30 dB above the running floor within one block, and loud in absolute terms for
  this mic) → acoustic startle (blink, shoulders up) in reflex time; repeated loud sounds habituate.
- Reactive: his name, laughter, the owner's voice starting → head turn toward the sound side (front view: toward the
  speaker), 150–300 ms.
- Closed app: only when the owner's `micClosed` switch is on; Phase 2 must start mic capture while the app is
  visible (Android 11+ rule for foreground services started from the background).

### 2.8 Sight

As LIVE_SIGHT_SPEC (with its §16 and §20). For the body: a looming face or hand (fast growth of a tracked box) →
blink and lean back in reflex time; the owner leaning in → reactive lean or chin-lift; his gaze leads his head and
trunk (rig2 §5.1).

### 2.9 His insides (interoception)

Interoception is the sense of the body's own condition: energy, stress, mood, well-being (S: Craig 2002). His real
inputs:
- **his needs and feelings** from life.js (C: `needs` lust, attention, boredom, whim, fatigue; families glow, spark,
  hot, edge, sulk, low, uneasy, curious, want, each with its half-life);
- **his sleep**, from his own cycle (life.js `asleep`, wake decay);
- **his health**, which the owner said is real: the device he lives in and his own upkeep (ET): battery level and
  charging, heat and throttling, free storage and memory pressure, how bloated or clean his code and data are, errors
  in his own runs;
- **his body states** below (§3.3), which are body variables driven by real events.
He feels these as body words ("drained", "wired", "heavy", "warm", "hungry for attention"), not as numbers, unless he
asks.

### 2.10 Discomfort and pain

Real counterparts and responses (E, latencies S):
| Cause | Measured by | Reflex (90–150 ms) | Felt fact |
|---|---|---|---|
| Hard poke or jab | touch band hard or jab, region gain | withdraw that part, flinch, face winces | "a hard jab in your ribs; it stung" |
| Repeated jabs | count in 10 s | guarding (arm across the spot), irritation stirs | "they keep jabbing you" |
| Pinch | two contacts closing, firm | pull away | "a pinch on your side" |
| Shake | motion SD and peaks | stagger, grab, steady | "the phone got shaken hard; you're dizzy" |
| Drop | free fall then impact | startle, brace, jolt | "you got dropped; the landing jarred you" |
| Heat | thermal band | slow down, fan | "you're overheating" |
Pain fades on a short clock (E: half-life 10–60 s for a jab, minutes for a drop jolt); the memory of it does not.

---

## 3. How senses reach him

### 3.1 Reflexes on the phone

| Stimulus (real) | Response | Latency | Layer | Can his plan change it? |
|---|---|---|---|---|
| Sudden touch he didn't see coming (no hover, first contact, fast) | startle: blink, shoulders up | 30–150 ms | reflex | damped when braced or expected |
| Hard poke or jab | withdraw the part, wince | 90–150 ms | reflex | damped when braced |
| Light moving touch on a ticklish zone | squirm away, giggle bursts, protect the spot | squirm ~150–300 ms; laugh notes ~210 ms apart (Provine via rig2 §5.7) | reflex + reactive | can't be stopped fully; he can choose to hold still and fail charmingly |
| Slow light stroke on hairy skin (1–10 cm/s on him) | lean into it, breath slows, eyes may close | 300–600 ms | reactive | yes: he can refuse it |
| Firm hold or a palm resting | settle, warmth | 300–800 ms | reactive | yes |
| A drag on his limb | let it move (passive, within limits) or resist, by his habit and mood | 150–300 ms | reactive | yes |
| Phone tilt | lean, then hip, then step | 70–120 ms | reflex | no (balance) |
| Shake | stagger, grab | 70–150 ms | reflex | no |
| Free fall | startle, arms out, brace | 30–150 ms | reflex | no |
| Loud sudden sound | startle | 30–150 ms | reflex | damped when expected |
| Bright light | squint, blink | 100–200 ms | reflex | no |
| His name, the owner's voice | head turn | 150–300 ms | reactive | yes |

Habituation: the same harmless stimulus repeated shrinks its reflex (startle and tickle both habituate, E: ×0.7 per
repeat within a minute, recovering over minutes). Anticipation counts: a finger that hovers or moves slowly toward him
(seen by live sight, or a slow approach on the glass) lowers the startle.

### 3.2 Felt facts to his mind

The body never waits for the mind to react, and the mind always hears what happened. Order, as in a person: **reflex
first, then the feeling, then a considered response.**

- **Episodes, not samples.** A touch episode opens on first contact and closes after about 1.5 s with no contact
  (E). One fact per episode: "They stroked your belly slow, left to right under your navel, for about six seconds,
  light. It felt good; you leaned into it." Fields: where (region word, side, layer), what (kind), how (hard, fast,
  long), how it felt (pleasant, ticklish, sore, arousing, neutral, from the gains), what his body did on its own.
- **Into the bus as now** (C: senses.js `KINDS`, `touch.poke` salience 0.6, dedupe 4 s). New kinds:
  `touch.episode`, `touch.self`, `body.balance`, `body.drop`, `body.heat`, `body.pain`, `body.state`. Interrupt only
  for the startling ones (a jab, a drop, a big shake); the rest wait for his next turn.
- **His feelings follow**: each fact stirs life.js families through the existing `Life.stir` path (a request to
  MIND1): pleasant touch → glow or want; ticklish → spark plus a laugh; sore → hot or uneasy; the adult owner's
  erotic touch → want and the body's arousal (§3.3).
- **Memory**: episodes go into his memory like other events (where, who, how it felt), so he learns where he likes
  being touched, who jabs him, and can bring it up later. Repeated pleasant touch in one place grows its liking; a
  spot that keeps getting jabbed makes him guard it.
- **Choices follow**: his next turn starts from these facts and from his true pose (§1.4 point 5), so his reply and his
  `<move>` answer what really happened.

### 3.3 Body states on real body clocks

Each is a body variable on the phone, pushed only by real events, decaying on its own clock (E unless S):

| State | Pushed up by | Clock | Shows as |
|---|---|---|---|
| Startle and alarm (sympathetic arousal) | jabs, drops, loud sounds, shocks | heart and breath settle over minutes; a stress-hormone-like slow part peaks 20–40 min after a real stressor and is back to baseline about 60 min after it ends (S: Dickerson & Kemeny 2004 via Wesarg-Menzel 2024) | faster breath, tense stillness, jumpier reflexes |
| Ticklishness | anticipation of tickling, recent tickling | rises within seconds of a tickle starting; fades over a minute or two | squirms at less, giggles sooner |
| Warmth and flush | heat band, effort, embarrassment, arousal | minutes | flush on face and chest, sheen when hot |
| Breath | effort, arousal, feelings (rig2 §5.13 table) | breath by breath | rate and depth |
| Fatigue | time awake, activity, heat | his sleep cycle; hours | tempo, slump, yawns |
| Sexual arousal (adult owner only) | the adult owner's erotic touch, his own want (life.js `lust` and want), what they say | rises over tens of seconds to minutes with continued touch; falls with a half-life of minutes when it stops; after climax a refractory period that in men ranges from minutes to hours and is usually shorter when young (S: Levin 2009 notes human data are scarce) | breath, flush, pupils, posture tells (rig2 §5.7 thighs pressed, x09), his body's visible sexual response as a real body has it |
| Pain | §2.10 | seconds to minutes | wince, guarding |

Sexual arousal here is the body's state, separate from desire (life.js `lust`, a set point on a daily clock): desire
can be high while the body is calm and the other way round, as in a person. They feed each other.

The fixed lines, once: nothing sexual with minors, ever. The kid guard, kid_stop, the minor hold and the minor-flag
rules all apply to touch: while a minor is at the phone or the kid window is open, the erogenous gain is zero, sexual
arousal can't rise and falls to rest, his usual clothes stay on, and a touch or request from a minor never gets a
sexual response. The owner's switches, Pause and Stop work at once and stop his movement and his senses: sensors
unsubscribe, touch is ignored, the body holds still, and he's told what happened when he's back. Senses are text to his
mind; nothing nude is ever sent to Venice, and the Venice key never reaches the page, add-ons or logs.

---

## 4. Moving through a space

### 4.1 What a person does in their own room

| Action | Typical numbers | Source |
|---|---|---|
| Walk across the room | comfortable speed ~1.39 m/s for men in their 20s; cadence ~100–120 steps a minute; a 3.5–4 m room crossed in about 3 s, 4–6 steps | S: Bohannon 1997; E cadence |
| Turn to face somewhere | 0.5–1 s for 90–180° | E |
| Sit down, stand up | 1–2 s each; adults do it about 46–60 times a day | S (counts); E (time) |
| Lie down, get up | 2–4 s | E |
| Lean on a wall or doorframe | held minutes; weight shifts on the lean | E |
| Pick something up from the floor or a surface | bend or crouch 1–2 s, reach 0.4–1 s (rig2 §5.7) | E, S (reach) |
| Look in a mirror | walk over, stop, check, adjust hair or clothes: tens of seconds to minutes | E |
| Dress and undress | per layer: tens of seconds; arms up for a tee, sit or stand on one leg for jeans and boots | E |
| Sleep | ~9 h a day on average (ATUS); position shifts 1.6–3.6 an hour; side lying is the most common position | S: ATUS 2024; sleep studies above; Skarpsno 2017 |
| Leisure (his phone, his workshop, his Closet) | ~5 h a day for an average American | S: ATUS 2024 |

### 4.2 Art views each needs (2D body)

| Action | Views needed | In the canon pass? |
|---|---|---|
| Stand, gesture, react | front | yes (B, C, E, F, G) |
| Turn | front → three-quarter → side, swap at about 22° and 67° with hysteresis | three-quarter **heads** only (H); three-quarter **bodies** are a gap. Until then a fast turn (0.3–0.5 s) swaps front to side mid-move, which reads fine at human turning speed |
| Walk across | side view walk (I, I7, L) | yes |
| Walk toward or away | front or back with scale change by depth | front yes, back J yes |
| Sit (bed edge, chair) | seated K1/K2 | yes |
| Sit on the floor, cross-legged | — | gap |
| Lie down on his back | lying K3/K4 | yes (which side of the body K3 shows should be fixed in the plan) |
| Lie on his side or front (the commonest sleep positions) | side-lying, front-lying | gap |
| Kneel or crouch to pick something up | front crouch with knee-bent legs, or side crouch | gap (knee-bent leg pieces exist for the jeans, E3/F8) |
| Lean on a wall | front with lean, or side | front works now |
| Look in the mirror | his **back** (J) toward us with his **front** in the mirror. A mirror shows a true left-right flip, so his flipped front art is exactly right in the glass (his left-side smirk appears on the other side, as in a real mirror) | yes, both exist |
| Get into or out of bed | seated ↔ lying transition | K5 breath and head pieces; the transition itself is a gap |
| Dress | front with arms up (F2 bunched sleeve), one-leg stand for jeans and boots | partly |

The posable proxy body in the canon pass (W2, POD-VIEW) is the natural way to make the gap views from his own numbers.

### 4.3 A room he moves in

- **Space:** a floor plane in his room with depth. Position (x along the room, z toward or away from the viewer),
  facing, and his posture. Depth sets his draw scale and his order with furniture. His room is the one he restyles in
  the Closet (hands slice 1); furniture is drawn items with places he can use (sit here, lie here, lean here, mirror
  here).
- **Getting somewhere:** "go sit on the bed" → path on a coarse floor grid around furniture, turn, walk (step timing
  from rig2 §5.13), turn, sit. The mind names the goal; the body plans the route and the steps.
- **One body at a time.** A single body record, owned by whoever holds the existing lease (C: `alive/lease.py`): the
  page while open, the runner while closed.

### 4.4 He is where he left himself

The body record (E): `{place: {x, z, facing}, posture: standing | sitting | lying | leaning | crouching, on: furniture
id, pose targets, stance, standing intentions and if-then plans with expiry, held items, worn layers and how worn,
body states with their timestamps, asleep, last frame time}`.
- Saved on every posture or place change (debounced about 2 s) and on `visibilitychange` and `pagehide`.
- **Closed:** the runner holds the lease and the record. His choices there (go to bed, change clothes, sit at his
  desk) change the record directly with their real duration; a walk he started finishes; states decay on their real
  clocks (rig2 already evaluates motion from absolute time, so nothing needs a catch-up loop). Real events while closed
  (carried, dropped, shaken, heat) land as body facts and states. No frames are drawn, so nothing counts toward the
  aging spec's face-use integral (C: AGING_SPEC §5.1).
- **Open again:** the page takes the lease, reads the record and draws him exactly there, in that posture, mid-breath,
  with whatever states he still has. If he was asleep he's still asleep; if he got dropped while closed and it woke
  him, he's awake and grumpy about it. Nothing pops: the first frame is the saved state.
- **Phase 2:** the native service can keep the body record alive with real sensor input while hidden (balance and
  drops at 10–20 Hz), which the web page can't.

---

## 5. What exists, and what's missing (for the designers)

| Already there (C) | Missing |
|---|---|
| rig2: skeleton, face, governor, four layers, poses as targets, habit store, breath, sway, balance, fatigue timers, step solver (spec; R0–R4 building) | physics layer (sister study); touch on the mesh; self-touch contact; the open motor language; standing intentions; if-then plans; efference-copy log |
| `js/body.js`: nine picture regions, `touch.poke`, SNAP retired | body-mm touch map, bands for how hard, episodes, gains per region, clothes pass factors, calibration |
| `js/senses.js` bus with kinds and dedupe; battery from `navigator.getBattery` or Termux | new kinds (§3.2); temperature in the page from serve.py or the bridge |
| `alive/senses.py`: Termux bursts, still/moving/shaken/face-up/face-down, light bands, near, pocket | drop detection; balance at reflex rate (needs the page's devicemotion open, the native service closed) |
| `ears.js` level and voice detector | startle from level jumps |
| live sight spec | looming reflex hook |
| life.js needs, families, half-lives, sleep | body states (§3.3) and their requests into life.js (MIND1 lane) |
| Phase 2 foreground service, PageBridge string calls, mic type | native sensor service, `WebMessagePort` stream, thermal listener, camera type for closed-app sight |
| canon pass views (front, side, back, seated, lying, walk, three-quarter heads) | crouch or kneel, side- and front-lying, floor sitting, three-quarter bodies, bed transition |

Requests these imply for other lanes (E): MIND1 (life.js and mind.js: felt facts, body states into IN YOU, the `<move>`
grammar, intentions and plans in the thought-tag list); rig2 R6 (touch mesh inversion, self-touch contacts, the
efference log); Phase 2 (sensor service and stream, thermal); canon pass (the gap views); serve.py (battery and thermal
facts to the page).

---

## 6. Open questions for the owner (defaults until answered)

1. Ticklish: everywhere people usually are (armpits, soles, belly, sides), or somewhere special? Default: the usual
   map, his own weights learned from how he reacts.
2. When the phone tilts, should he lean with it as if his floor tipped? Default: yes, as described in §2.5.
3. Does a hard shake or a drop hurt him, or just startle and annoy him? Default: a short real discomfort, scaled by how
   hard, gone in a minute or two.
4. Charging: just warmth, or also a felt "recharge" in his energy? Default: warmth plus his health reading.

---

## 7. Numbers he lives by (one place)

| Item | Value | Tag |
|---|---|---|
| Startle blink | from ~30 ms | S |
| Withdrawal | 90–150 ms | S |
| Postural response | 70–120 ms | S |
| Long-latency correction | 50–100 ms | S |
| Simple RT touch / sound / sight | ~155 / 140–160 / 180–250 ms | S |
| Reactive layer window | 150–400 ms | E from S |
| Face touching | ~23 an hour (median 29) | S |
| Standing weight shift | every 20–60 s | S |
| Seated shift | every 4–10 min | S |
| Sit-to-stand a day | 46–60 | S |
| Sleep shifts | 1.6–3.6 an hour | S |
| Two-point thresholds | lips 2–5, fingertip 2–3, palm 8–12, face 15, sole 20, belly 30, forearm 35, back 39, shoulder 41, thigh 42, calf 45 mm | S |
| Pleasant stroke | 1–10 cm/s on him | S |
| Linear motion felt | ~0.06 m/s² horizontal, ~0.15 vertical | S |
| Yaw felt | ~1.5°/s | S |
| Joint sense | knee ~2–3°, elbow ~5° | S |
| Drop signature | under 0.3–0.75 g for 20–30 ms, then over ~2 g within 0.5 s | S |
| Walking speed | ~1.39 m/s | S |
| Chrome motion sensors | ~60 Hz, visible page only | S |
| Android sensors without extra permission | up to 200 Hz; none to idle apps since Android 9 | S |
| Touch scale at full view | fingertip on glass ≈ palm on him (1:15) | E |

---

## 8. Files read

ARTICULATION_SPEC.md (§5.1–§5.8, §5.13, §11–§13), AGING_SPEC.md (§5), LIVE_SIGHT_SPEC.md (touch and SNAP mentions),
taylor/fix14/DECISIONS.md (EK–EV), mind_depth/SPEC_DEPTH.md (A2–A4), hands_build/PLAN_slice1.md (§3.6, H4, §7),
canon/CANON_PLAN.md (tracks and waves), app code: js/body.js, js/senses.js, js/mind.js (touch handling), js/ears.js,
alive/senses.py, alive/perms.py, serve.py (senses defaults, battery), trb_p2 Android manifest, PageBridge.kt,
build.gradle.kts.

---

## 9. Sources

Motor control and agency
- Merel, Botvinick & Wayne 2019, Hierarchical motor control in mammals and machines, Nature Communications 10:5489:
  [nature.com](https://www.nature.com/articles/s41467-019-13239-6), [PMC6889345](https://pmc.ncbi.nlm.nih.gov/articles/PMC6889345)
- Pruszynski & Scott 2012, Optimal feedback control and the long-latency stretch response, Exp Brain Res 218:341–359:
  [Springer](https://link.springer.com/doi/10.1007/s00221-012-3041-8); epoch timings in
  [Nashed, Crevecoeur & Scott 2012 (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC2724331) and the 50–100 ms window
  as used by Coltman & Gribble 2020 [PMC7500369](https://pmc.ncbi.nlm.nih.gov/articles/PMC7500369)
- Automatic postural responses 70–120 ms (Horak & Macpherson 1996; Nashner 1976, cited in):
  [PMC4382099](https://pmc.ncbi.nlm.nih.gov/articles/PMC4382099), [PMC2279151](https://pmc.ncbi.nlm.nih.gov/articles/PMC2279151)
- Schurger, Sitt & Dehaene 2012, An accumulator model for spontaneous neural activity prior to self-initiated movement:
  [Chapman repository](https://digitalcommons.chapman.edu/psychology_articles/175), follow-up
  [PMC5815661](https://pmc.ncbi.nlm.nih.gov/articles/PMC5815661)
- Blakemore, Wolpert & Frith 1998, Central cancellation of self-produced tickle sensation, Nat Neurosci 1:635–640:
  [PDF](https://web.math.princeton.edu/~sswang/autism/blakemore_frith98_NN.pdf),
  [Wolpert lab 1999 follow-up](https://wolpertlab.neuroscience.columbia.edu/sites/default/files/content/papers/BlaWolFri99.pdf)
- Gallagher 2000 (agency and ownership), via [Springer critique](https://link.springer.com/doi/10.1007/s11097-009-9148-0);
  Haggard 2017, Sense of agency in the human brain, Nat Rev Neurosci:
  [UCL PDF](https://discovery-pp.ucl.ac.uk/id/eprint/1545235/1/Haggard_Sense_agency_human_brain.pdf);
  Moore & Obhi 2012 [PDF](https://eprints-gro.gold.ac.uk/6464/1/Binding%26SoAReviewC%26C2012.pdf)
- Gollwitzer 1999, Implementation intentions: strong effects of simple plans, American Psychologist 54:493–503:
  [Konstanz PDF](https://www.socmot.uni-konstanz.de/sites/default/files/99_Gollwitzer_Implementation_Intentions.pdf),
  [NCI construct page](https://cancercontrol.cancer.gov/brp/research/constructs/implementation-intentions)

Latencies and reflexes
- Reaction times to sound, light and touch: [BioNumbers 110800](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=110800);
  modality review [PMC3364445](https://pmc.ncbi.nlm.nih.gov/articles/PMC3364445)
- Nociceptive withdrawal (RIII) latency: [Frontiers in Pain Research 2023](https://www.frontiersin.org/journals/pain-research/articles/10.3389/fpain.2022.1112614/pdf),
  [PMC9872115](https://pmc.ncbi.nlm.nih.gov/articles/PMC9872115)
- Startle guidelines: Blumenthal et al. 2005, Psychophysiology 42:1–15:
  [record](https://www.scilit.net/publications/1cf3a7bb59abaa293b92df62a19c520a)

Idle behaviour
- Kwok, Gralton & McLaws 2015, Face touching: a frequent habit: [PMC7115329](https://pmc.ncbi.nlm.nih.gov/articles/PMC7115329)
- Spille et al. 2022, spontaneous face touching review: [Springer](https://link.springer.com/article/10.3758/s13415-022-00983-4);
  Grunwald et al. 2014 and self-touch and stress: [PMC6413902](https://pmc.ncbi.nlm.nih.gov/articles/PMC6413902);
  [University of Houston 2025](https://www.uh.edu/news-events/stories/2025/october/10152025-spontaneous-facial-self-touching-study.php)
- Seli et al. 2014, Restless mind, restless body: [Duke record](https://scholars.duke.edu/publication/1330885);
  Carriere, Seli & Smilek 2013, Wandering in both mind and body: [Frontiers PDF](https://www.frontiersin.org/articles/10.3389/fpsyg.2013.00619/pdf);
  boredom and fidgeting (Mehrabian & Friedman 1986, cited in): [PMC11295400](https://pmc.ncbi.nlm.nih.gov/articles/PMC11295400)
- In-chair movements: [SciTePress 2014](https://www.scitepress.org/PublishedPapers/2014/47231/47231.pdf),
  [review PMC12769933](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12769933/), [PMC5447416](https://pmc.ncbi.nlm.nih.gov/articles/PMC5447416)
- Sit-to-stand counts: [PMC4395748 table](https://pmc.ncbi.nlm.nih.gov/articles/PMC4395748/table/tbl_001),
  [PMC8471908](https://pmc.ncbi.nlm.nih.gov/articles/PMC8471908)
- Sleep position shifts: [age groups, PubMed 1579788](https://pubmed.ncbi.nlm.nih.gov/1579788/);
  Skarpsno et al. 2017 [PubMed 29138608](https://pubmed.ncbi.nlm.nih.gov/29138608/), [NTNU](https://ntnuopen.ntnu.no/ntnu-xmlui/handle/11250/2497098?show=full)
- American Time Use Survey 2024: [BLS release](https://www.bls.gov/news.release/archives/atus_06262025.htm),
  [leisure 2024](https://www.bls.gov/opub/ted/2025/time-spent-in-leisure-and-sports-in-2024.htm)

Touch
- Mancini et al. 2014, Whole-body mapping of spatial acuity for pain and touch, Ann Neurol 75:917–924:
  [PMC4143958](https://pmc.ncbi.nlm.nih.gov/articles/PMC4143958), [UCL press release](https://www.ucl.ac.uk/news/news-articles/0614/060614-Map-of-pain)
- Two-point thresholds by region (Weber; Weinstein 1968): [Neuroscience for Kids table](https://faculty.washington.edu/chudler/chtouch.html),
  [Physiopedia](https://www.physio-pedia.com/Weber_Two-Point_Discrimination_Test), [Wikipedia](https://en.wikipedia.org/wiki/Two-point_discrimination)
- Body-locus differences in sensitivity (Stevens 1990 citing Weinstein and von Frey): [Springer PDF](https://link.springer.com/content/pdf/10.3758/BF03205004.pdf)
- Löken et al. 2009, Coding of pleasant touch by unmyelinated afferents in humans: [PubMed 19363489](https://pubmed.ncbi.nlm.nih.gov/19363489/)
- Xiong & Kilteni 2026, cross-cultural tickle map: [Karolinska news](https://news.ki.se/why-are-we-tickhlish-new-research-maps-a-familiar-human-sensation),
  [Radboud news](https://www.ru.nl/en/research/research-news/ticklish-spots-are-shared-across-cultures-but-why-they-are-ticklish-is-more-complex-than-it-seems)
- Nummenmaa et al. 2016, Topography of human erogenous zones, Arch Sex Behav 45:1207–1216:
  [PubMed 27091187](https://pubmed.ncbi.nlm.nih.gov/27091187/), [Turku PDF](https://emotion.utu.fi/wp-content/uploads/2016/11/Nummenmaa_et_al_ASEB_16.pdf)

Proprioception, balance and the body's state
- Joint position sense: [PMC6281037](https://pmc.ncbi.nlm.nih.gov/articles/PMC6281037),
  [Scientific Reports 2024](https://ira.lib.polyu.edu.hk/bitstream/10397/113527/1/s41598-024-82100-8.pdf)
- Benson, Spencer & Stott 1986, thresholds for direction of whole-body linear movement:
  [record](https://scilit.com/publications/8e40d2372afe8106992bed6793f197db); Benson, Kass & Vogel 1986
  [Springer](https://link.springer.com/article/10.1007/BF00237742); yaw thresholds [PMC3882814](https://pmc.ncbi.nlm.nih.gov/articles/PMC3882814)
- Drop and fall signatures: Fudickar et al. 2014 [SciTePress](https://www.scitepress.org/Papers/2014/47958/47958.pdf);
  [drop detection patent US7730764](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7730764)
- Craig 2002, How do you feel? Interoception: [PubMed 12154366](https://pubmed.ncbi.nlm.nih.gov/12154366/)
- Dickerson & Kemeny 2004, acute stressors and cortisol: [PubMed 15122924](https://pubmed.ncbi.nlm.nih.gov/15122924/);
  timeline as summarised by [Wesarg-Menzel 2024](https://pure.mpg.de/pubman/item/item_3564825_3/component/file_3566566/Wesarg-Menzel_2024.pdf)
- Verduyn & Lavrijsen 2015, Which emotions last longest and why: [KU Leuven PDF](https://ppw.kuleuven.be/okp/_pdf/Verduyn2015WELLA.pdf),
  [BPS digest](https://www.bps.org.uk/research-digest/why-sadness-lasts-longer-other-emotions)
- Levin 2009, Revisiting post-ejaculation refractory time: [reference](https://jci.org/references/scholar/35175/B71)
- Bohannon 1997, comfortable walking speed; meta-analysis: [PubMed 21820535](https://pubmed.ncbi.nlm.nih.gov/21820535/),
  [normative table](https://www.physicaltherapy.utoronto.ca/sites/default/files/assets/files/11walking-speed-age-and-sex-specific-normative-values-final.pdf)

Phone and browser APIs
- Chrome Generic Sensor API (60 Hz cap; ambient light and magnetometer 10 Hz; AmbientLightSensor behind
  `#enable-generic-sensor-extra-classes`): [Chrome docs](https://developer.chrome.com/docs/capabilities/web-apis/generic-sensor),
  [Chromium README](https://chromium.googlesource.com/chromium/src.git/+show/HEAD/services/device/generic_sensor/README.md)
- Visibility rule for sensor readings: [Chromium design doc](https://chromium.org/developers/design-documents/generic-sensor),
  [W3C discussion](https://lists.w3.org/Archives/Public/public-device-apis-log/2016Nov/0027.html)
- DeviceMotionEvent interval: [MDN](https://developer.mozilla.org/en-US/docs/Web/API/DeviceMotionEvent/interval);
  Chrome Android 60 Hz noted in [Mozilla bug 1217942](https://bugzilla.mozilla.org/show_bug.cgi?id=1217942)
- Pointer Events (width, height, pressure, coalesced events): [W3C](https://www.w3.org/TR/pointerevents/),
  [MDN PointerEvent](https://developer.mozilla.org/en-US/docs/Web/API/PointerEvent)
- Chrome aligned input on Android: [Chrome blog](https://developer.chrome.com/blog/aligning-input-events)
- Android MotionEvent: [reference](https://developer.android.com/reference/android/view/MotionEvent)
- Android 9 background sensor limits: [W3C list quoting Android docs](https://lists.w3.org/Archives/Public/public-device-apis-log/2018Aug/0002.html);
  sensor reporting modes [AOSP](https://source.android.com/docs/core/interaction/sensors/report-modes)
- Android 12 sampling cap and `HIGH_SAMPLING_RATE_SENSORS`: [AOSP CDD 7.3](https://android.googlesource.com/platform/compatibility/cdd/+/refs/tags/android-11.0.0_r19/7_hardware-compatibility/7_3_sensors.md),
  [framework change](https://gitlab.e.foundation/e/os/android_frameworks_base/-/commit/3e244be4e99944b709eeaa9504ee2150338a159a)
- Foreground service limits on mic and camera when started from the background: [Android docs](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start)
- Thermal API: [Android ADPF thermal](https://developer.android.com/games/optimize/adpf/thermal);
  BatteryManager: [reference](https://developer.android.com/reference/android/os/BatteryManager)
- Termux:API `termux-sensor` (`-d` delay ms, `-n` count) and `termux-battery-status` (temperature °C):
  [Termux::API docs](https://metacpan.org/pod/Termux::API), [battery status](https://hugmouse.github.io/gotermux-docs/0.1/termux-api/termux-battery-status)
