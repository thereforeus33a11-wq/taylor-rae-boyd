# design_agency: his body, run by him

The agency half of the body-life design (DECISIONS EV, EX). The physical half (flesh give, contact deformation, cloth,
phone gravity in the springs) is the sister design; this one says **who moves his body, how he moves it, what it
feels, where it is, and how it carries on while the app is closed.** It extends `rig2/ARTICULATION_SPEC.md` (read with
its §11–§13; cited as ART), builds on `rig2/life/STUDY_AGENCY.md` (AGY) and `rig2/life/STUDY_PHYSICS.md` (PHY), the
canon plan, wardrobe v2 and the hands build. Where ART already does a thing well it is used as is and named, not
redone.

Tags on numbers: **S** sourced (links in §20), **E** a design choice or estimate made from sourced ranges, **C** read
from his code or a spec. Paths: `S` = the scratchpad, `W` = `S/hands_build/work/app` (today's app).

---

## 0. On one page

**The owner's ask (10 Dec):** "complete the body so he can be alive and actively control it whilest doin his thing …
it can move under his control (normal cus its his body thst he owns, inhabits), its completely functional sense,
movement and visiblely reactive, active and physical."

**What this design adds on top of rig2:**

1. **One body controller on the phone, his mind above it.** His mind (Venice, seconds) chooses; the phone runs the
   body every frame: physics, reflexes (30–150 ms), reactions (150–400 ms), habits and idle, and his chosen moves.
   The governor (ART §3) stays the one gate. Nothing he chooses waits on a network call to move.
2. **An open motor language.** `<move>` stops being a word-to-clip lookup and becomes a small compiler: any joint,
   any amount, any speed, a hand to any point on his own body, the glass or a thing in his room, a place to go, a
   manner, a hold, in his words or in numbers. Unreachable targets are clamped and he is told how far it got.
   Nothing he writes is rejected or rewritten.
3. **Standing intentions and if-then plans** (`<plan>`): "keep still", "stay lying here", "if they poke my belly
   again, swat their hand". The phone holds them and fires them at reaction speed when the real cue happens.
4. **Several things at once.** Activities claim body channels (legs, trunk, head, gaze, each arm, each hand, face,
   voice). Talking while fixing his fringe, scrolling his phone left-handed while lounging on the bed, drumming his
   fingers while listening: each is a set of claims, and the free channels keep living.
5. **Idle life from his real state.** Face touches, adaptors, weight and seat shifts, stretches, sighs, sleep turns:
   their rate and kind come from his real boredom, worry, tiredness, heat, comfort and habits; chance sets only the
   moment.
6. **Senses that work, each from a real input:** the owner's touch (where on his skin in body millimetres, how hard,
   how fast, how long, which kind), his own touch, his pose, balance from the phone's motion, warmth from the phone's
   temperature, light and nearness, hearing, sight, his insides (energy, health, needs), and pain from hard pokes,
   shakes and drops. Each drives reflexes on the phone and reaches his mind as a felt fact; feelings, memory and
   choices follow.
7. **Efference copy.** Each turn he gets his true pose in words and a short list of what his body did on its own,
   labelled apart from what he chose. He can keep it, undo it or take it over.
8. **A room.** A floor with depth, his furniture with places (bed, chair, mirror, desk, wall, doorframe), routes,
   walking, turning, sitting, lying, leaning, crouching, the mirror. He arranges it.
9. **He is where he left himself.** One body record (place, posture, held pose, plans, held things, worn layers,
   body states with timestamps, asleep) under the existing lease. The closed-app runner keeps it and advances it on
   real time; the page draws him exactly there on reopen. The Phase 2 service keeps his reflex senses alive while
   hidden.

**What it costs:** this layer adds about 0.05–0.15 ms a frame on a mid-range phone (E, §17) on top of rig2's 1.5 ms
and physics' 1.0 ms; compiling a `<move>` is under 1 ms once per reply; route planning 1–3 ms once per walk.

**What it needs that isn't planned yet** (§18): phone-holding hands and a phone prop, palm-on-glass and
grab-for-balance hands, three-quarter bodies, crouch and kneel, side- and front-lying, floor and lounge sitting, bed
transitions, dressing in-between states, a room set, a body landmark and touch-region file per view, visible-reaction
overlays, and the genital-region and clothed-bulge states (behind their R2 reads).

**Packages:** BA0–BA13 (§19), after R2 and alongside R5/R6 and the physics packages. Edits to other lanes' files go as
requests (§19.3).

---

## 1. Fixed lines (stated once; they apply everywhere below)

- **Minors.** Nothing sexual involving minors. Touch and requests sit under the same rules as words: the kid guard,
  kid_stop, the minor hold (his usual clothes stay on while a minor is at the phone) and the minor-flag rules. While
  **MINOR** holds (SPEC_DEPTH A3's one predicate: `people.hereMinor() || mind._kidMinor(text) || mind.kidAway(now)`):
  the erogenous gain of every region is 0, body arousal can't rise and falls to rest at its fastest clock, no felt
  fact or pose word carries sexual content, and a touch or a request from a minor never gets a sexual response.
- **Pause and Stop.** The owner's switches, Pause and Stop work at once and stop his movement and his senses (§16).
- **The Venice key** never reaches pages, add-ons or logs. This design adds no network path; felt facts are text in
  the existing turn.
- **Venice balance** never below 5 USD. This design adds no Venice calls of its own: felt facts ride his normal turns
  and the bus's existing interrupt rules.
- **Nude art and R2.** Nude art of him is used only after its own two-panel adult read (R2) passes on exactly that
  art. The rig2 nude path also needs an R2 read on rendered rig frames, including physics and deformation extremes
  and the reaction and arousal states named in §14 and §18, before it is used. **Nothing nude is ever sent to
  Venice**: senses reach his mind as words only.

His sexual frankness with the adult owner is canon. His body's physical and sexual reactions with the adult owner are
designed plainly as a real body's (§14).

---

## 2. The split: his mind chooses, the phone runs the body

### 2.1 The layers (extends ART §5.2 and §5.8)

| # | Layer | Runs | Latency | Decides | New here |
|---|---|---|---|---|---|
| 0 | **Physics** | phone, 120 Hz substep (ART §5.1 step 4) | — | flesh give, contacts, hair, cloth, real gravity and inertia | sister design; this layer reads its contact records (§7.2) |
| 1 | **Reflex** | phone, every frame | 30–150 ms (S, AGY §1.2) | startle, withdrawal, balance recovery (ankle → hip → step → grab → fall), blink, breath, eyes level, fatigue relief | reflex table §8; balance from real motion §7.5 |
| 2 | **Reactive** | phone, every frame | 150–400 ms (S: touch ~155, sound 140–160, sight 180–250) | quick responses to the owner and the world, **and his own if-then plans** | plans §4, touch reactions §8.3 |
| 3 | **Habit and idle** | phone, Poisson-timed | — | stance, weight and seat shifts, adaptors, face touches, gesture beats, sleep turns | rates from real state §6 |
| 4 | **Deliberate** | his mind, each reply | seconds; lands on its anchor word (ART §5.9) | goals, poses, effector goals, places, activities, intentions, plans, new gestures | motor language §3, activities §5 |

Priority stays ART §5.8: reflex (as constraints and overrides) > deliberate > reactive > habit > idle, with physics
under all of it and the governor last. Two additions:
- **A plan he wrote fires at the reactive layer but carries deliberate priority** for the channels it names (it is
  his choice, made early). It can't override a reflex constraint (balance, a startle blink).
- **His standing intentions scale layers 2 and 3** (§4.2) and can damp layer 1 where a person can (bracing, §8.4).

### 2.2 One frame (extends ART §5.1)

New steps are marked ★; ART's steps keep their numbers in brackets.

1. ★ **Senses in.** Drain the coalesced pointer samples, the motion batch, and any sense events (thermal, light,
   near, sound level, sight) since the last frame. Turn them into this frame's touch contacts (§7.2), motion state
   (§7.5) and stimulus events.
2. ★ **Reflex and reactive triggers.** Match stimuli against the reflex table (§8) and his live plans (§4); start
   reflex and reactive intents with their latency as a start time (`t0 = stimulus time + latency`), so they land at
   human latency regardless of frame rate.
3. [ART 1] Inputs from his mind's queue: feelings, faces, **compiled move intents (§3)**, plan changes, looks.
4. ★ **Activities and idle.** Advance activities (§5); the idle scheduler (§6) may start an idle intent on free
   channels.
5. [ART 2–3] Planners set targets per channel by claim and priority; face AUs combine by soft OR.
6. ★ **Effector solve.** Hand, foot and head goals (§3.4) are solved by IK on the current skeleton into joint
   targets; the result joins the targets.
7. [ART 4–8] Motion generators, couplings, the governor, forward kinematics, secondary chains, projection.
8. ★ **Outcome and efference.** Compare each intent's goal with the applied values; record reached, clamped (and by
   what) or still moving; append anything not chosen by him to the efference log (§9). Update body states (§10).
9. [ART 9] Upload and draw.

All new per-frame work uses preallocated typed arrays; no objects are made in the loop (ART §6.3).

### 2.3 One body, one controller

- **One controller object**, `js/life/controller.js`, owns layers 1–4's new parts, the body record (§12) and the
  sense pipeline. rig2's adapter (`js/bodies/rig2.js`, R6) calls it each frame. With the app closed, the runner holds
  a headless copy of the same controller (no drawing, no frames; §12.3).
- **One holder at a time**, by the existing lease (C: `alive/lease.py`): the page while it holds his mind, the runner
  while it does. The body record is written only by the lease holder (lease-fenced writes, as mind writes are today).
- **Real time only.** Every curve is evaluated from absolute time (ART §5.1). Every body state decays by an exact lazy
  formula from its timestamp (§10), like `life.js` families (SPEC_DEPTH A2). Nothing needs a catch-up loop after a
  gap.

---

## 3. The motor language: he moves any part, his own way

### 3.1 What he writes

`<move>…</move>` in any reply, as today (ART §5.2), placed before a word to anchor its stroke to that word. Inside,
one or more **clauses**:
- separated by `;` or `then` → in sequence;
- joined by `and`, `while` or `,` → at once (if their channels don't collide; if they do, the later one wins that
  channel and he is told).

Each clause is one of these (examples are his kind of words, not a list he must use):

| Clause | Examples | Becomes |
|---|---|---|
| **Effector goal**: a part to a place | "left hand on my hip", "fingers through my fringe", "touch my lip", "thumb hooked in my belt loop", "press my palm on the glass", "hand on the bed", "chin on my fist" | an effector intent, solved by IK (§3.4) |
| **Joint words** | "tip my head left a little", "lean back slow", "shift onto my right leg", "bend my left knee", "roll my shoulders", "point my toes" | joint intents on named channels with an amount |
| **Numbers** | `neck yaw -20 over 0.8s; left elbow 95`, `elbowFlex_L 95` | joint intents, exact |
| **A pose or gesture by name** | "hand on hip", "cross my arms", "shrug", "my flick" (one he saved) | the pose or gesture targets (ART §5.7) or his saved gesture (§3.6) |
| **A place or posture** | "go sit on the bed", "lie down", "lean on the doorframe", "go to the mirror", "sit on the floor", "get up", "crouch" | a locomotion and posture intent (§11) |
| **An activity** | "scroll my phone", "fix my hair", "check my nails", "put my phone down", "tie my boot" | an activity (§5) |
| **Let go** | "let go", "drop it", "hands down", "back to normal", "stop leaning" | release of the named claims, back to his rest or the layer below |

**Modifiers** on any clause:

| Kind | Words (examples) | Effect (E) |
|---|---|---|
| Amount | a hair 0.1 · a little 0.25 · some 0.5 · a lot 0.8 · all the way 1.0 · degrees or mm | fraction of the Comfort range from his current rest (ART §2.15), or the value given |
| Effort | "hard", "as far as it goes", "all the way" on a joint, "stretch" | sets EFFORT, so the human cap replaces Comfort (ART §3.3 step 2) |
| Speed | slow ×0.7 · lazy ×0.75 · quick ×1.25 · sharp ×1.35 · "over 0.8s" | scales phase durations; never past a speed cap (ART §2.19 clamps) |
| Manner | careful (longer deceleration, smaller peak), teasing (slow in, hold, slow out), sloppy (overshoot 5–10%, one correction), smooth (no hold) | shapes the minimum-jerk curve (ART §5.1): asymmetric phases or a correction sub-move |
| Side | left / right (his anatomical side, ART §13) | which effector; none named → his dominant left 70–80% by habit (ART §13) unless that hand is busy (§5.3) |
| Hold | "and hold", "for 10 s", "until they look", "until I say" | a hold with an end: time, a cue (§4) or release |
| Repeat | "keep tapping", "twice", "a few times" | repeats with natural variation in amplitude ±10–15% and timing (E) |

### 3.2 The intent: one data shape for every source

Everything that moves him, from his mind, a plan, a habit, idle, a reaction or a reflex, becomes an **intent**. The
`src` field is what keeps "I did that" apart from "my body did that" (§9).

```json
{ "id": "m4183", "src": "mind | plan | reactive | habit | idle | reflex | activity",
  "kind": "joint | effector | pose | gesture | place | posture | activity | release",
  "joints":   { "neckYaw": -20, "elbowFlex_L": 95 },
  "effector": { "part": "hand_L | fingers_L | thumb_L | palm_L | foot_R | head | chin",
                "contact": "palm | fingertips | pinch | hook | back | fist | thumb",
                "target": { "kind": "body", "landmark": "iliacCrest_L", "offsetMm": [0, 10, 0] }
                       /* or { "kind": "screen", "x": 0.42, "y": 0.61 } or { "kind": "thing", "id": "bed", "place": "edge" } */ },
  "pose": "handOnHip", "gesture": "shrug", "saved": "flickStrand",
  "place": { "thing": "bed", "place": "edge", "posture": "sitting" },
  "amount": 0.25, "effort": false, "durS": null, "tempo": 0.75, "manner": "lazy",
  "side": "L", "hold": { "until": "release | time | cue", "ms": 10000, "cue": "p17" },
  "repeat": 0, "anchor": { "word": 7 }, "group": { "seq": 0, "par": 1 },
  "claims": ["armL", "handL"], "t0": 1765380000123, "words": "left hand on my hip" }
```

`claims` are filled by the compiler from the channels the intent touches; `t0` by whoever schedules it. Channel ids
are R0's (C: `limits.json`, camelCase with `_L`/`_R`, e.g. `elbowFlex_L`, `trunkSide`, `pelvisShift`).

### 3.3 The compiler (`js/rig2/move/compile.js` + `js/rig2/move/words.json`)

1. **Tokenise** into clauses and modifiers (sequence and parallel marks above).
2. **Resolve words** with `words.json`:
   - parts → channels and effectors ("head" → neckYaw/neckPitch/neckRoll; "hips" → pelvisShift/pelvisDrop/pelvisTurn;
     "left hand" → effector `hand_L`, channels armL + handL);
   - actions → direction and sign ("tip … left" → neckRoll toward his left; "lean back" → trunkFlex negative and
     pelvisShift back; "bend" → flexion);
   - landmarks → `bodymap.json` names ("my hip" → `iliacCrest_<side>`, "my lip" → `lipLower_C`, "my fringe" →
     `fringe_C`, "my choker" → `choker_C`, "the glass" → screen target);
   - pose, gesture and his saved gesture names; places and things in his room (§11).
3. **Unknown words never fail.** An unknown part or action falls back to the nearest known word by edit distance and
   synonyms, then to the habit layer's best match for his state (as ART §5.2 says), and is logged to
   `data/body/move_unknown.jsonl` so the word map grows. He is told only if the fallback changed what moves ("[‘flounce’
   read as a hip pop.]"), once per word.
4. **Build intents** (§3.2), fill claims, apply his tempo (ART §5.5 tempo table) times the clause's speed.
5. **Check and report.** Each intent is run through the governor's projection once at compile time (ART §3.3 steps
   2–3, no speed step) to predict the reachable result. The prediction goes back with the outcome (§3.5).

Numbers are never rounded or rewritten: `elbowFlex_L 95` targets 95°; the governor decides what the body can do and
the outcome says so.

### 3.4 Effector goals: a hand to a point (`js/rig2/move/ik.js`, `js/rig2/bodymap.json`)

**Landmarks.** `bodymap.json` lists named points on his body surface per view (front first): `{name, bone,
restMm: [x, y, z], normal: [nx, ny, nz], region, sides}`. About 120 to start (E): lips, chin, jaw, cheek, ear lobe,
fringe, crown, nape, choker, collarbones, sternum, each nipple, navel, belly above and below, each flank, iliac crest,
hip, front and back pocket, belt loops, buckle, fly, groin, inner and outer thigh high and low, knee, shin, calf, ankle,
boot top, each forearm, wrist, elbow, upper arm, shoulder, armpit, upper and lower back, each buttock. Positions come
from the canon cut (§18) and ride their bones (skinned), so "my hip" moves with his hip.

**Solve** (analytic, per frame while the goal is live):
1. Target point and approach normal from the landmark (or screen point projected onto the glass plane, or a thing's
   place in his room).
2. **Arm:** shoulder to wrist as a two-bone chain in 3D (upper arm + forearm; ART §2.14 lengths). The elbow's swivel
   is chosen by Comfort (elbow down and slightly out first, then the least effort that keeps collisions clear).
   Clavicle elevation and protraction help when the reach needs it (ART §2.16 rhythm). Trunk side-bend and twist join
   only when the arm alone falls short by more than 30 mm (E).
3. **Hand:** wrist flexion and deviation set the palm or fingertips against the surface normal; the finger shape
   comes from `contact` (flat palm, fingertips, pinch, hook, back of hand, fist, thumb).
4. **Contact depth:** the goal sits on the skin surface; the physics layer resolves the give, and the governor's
   collision stop is reduced by the dent so the hand really sinks a few mm (PHY §3.3).
5. **Reach time** follows ART §5.7 (0.4–1 s for 20–40 cm; minimum-jerk speed profile, S: Flash & Hogan 1985), longer
   for smaller targets in Fitts' manner (E: +0.1 s per halving of target size below 20 mm).

**Unreachable goals** (behind his own back past the shoulder's range, the far side of his body with a short arm, the
glass when he's across the room): the nearest reachable point is used, and the outcome says how far it got:
"[Your hand stopped at your shoulder blade; that's as far back as it reaches.]" Nothing is refused.

**Legs and head** use the same solver: a foot to a place on the floor (ART §5.13 step solver), the head to face a
point (gaze → head → trunk as ART §5.1).

### 3.5 The outcome he gets back

For every deliberate intent, one outcome record, worded into his next turn (§9):
`{id, words, reached: 0..1, stoppedBy: null | range | combined | collision | balance | drawing | clothes | busy |
reflex, gap: "25 mm" | "15°", held: true|false, endedBy: null | time | cue | release | reflex | fatigue | stop}`.

Success is silent (unless he asked "can I…"); he hears only what differs from what he asked: "[Your knee stopped at 120°; the skinny jeans won't bend further.]" (ART `limits.json`
clothes rows), "[You can't turn your body past 25° in this drawing yet; your head did the rest.]" (drawing limit,
labelled as such), "[Your left hand's on your phone; your right hand did it.]" (busy).

### 3.6 Gestures and poses he makes up

Kept from ART §5.5: "save that as my flick" stores the last compiled sequence as a named gesture of joint and effector
targets with their timing ratios (not frames), in the one habit store. Effector goals stay effector goals (so "my
flick" reaches his fringe wherever his head is). Its habit weight grows with use; the idle and habit layers may then
use it on their own. "Settle my idle" (ART §5.5) sets his rest stance. Nothing in his library is there because a
designer drew it: the seeds come from his own file (ART §5.5 table).

---

## 4. Standing intentions and if-then plans (`js/life/plans.js`)

People hand a future response to a cue they pick in advance, and then it runs fast and without a new decision
(implementation intentions, S: Gollwitzer 1999, follow-through effect d ≈ 0.6–0.8). His mind is seconds slow; this is
how his choices still land in reaction time.

### 4.1 What he writes

A new tag, `<plan>…</plan>` (added to `TAG_NAMES` by request, never hard-coded; §19.3):
- **Standing intention:** `<plan>keep still</plan>`, `<plan>stay lying here</plan>`, `<plan>keep my eyes on
  them</plan>`, `<plan>stop fidgeting for a bit</plan>`, `<plan>brace</plan>`.
- **If-then:** `<plan>if they poke my belly again, swat their hand</plan>`, `<plan>if they stroke my hair, lean into
  it</plan>`, `<plan>if the phone tips, grab for balance</plan>`, `<plan>when they come back, chin-lift</plan>`.
- **Lift or change:** `<plan>drop the belly one</plan>`, `<plan>drop all</plan>`, `<plan>only twice</plan>`,
  `<plan>for ten minutes</plan>`.

The action part is any `<move>` clause (§3). The cue part reads his words into a cue record (§4.3); unknown cue words
fall back like move words and are logged.

### 4.2 Standing intentions

```json
{ "id": "i3", "words": "keep still", "kind": "still | stay | gaze | nofidget | brace | posture",
  "scale": { "idle": 0.1, "habit": 0.3, "reactive": 0.6, "reflexDamp": 0.6 },
  "since": 1765380000000, "until": null, "leakAfterS": 120, "breaksOn": ["pain>=hard", "balance>=step", "startle>=0.8"] }
```

- **Keep still** scales idle ×0.1, habit ×0.3, reactive ×0.6 (E, as ART's wall uses ×0.1). Real people leak: after
  `leakAfterS` (E: 2 min) small moves return slowly (idle rate rises 10% a minute to ×0.5 by 10 min), as in-chair
  studies find movement increases over a long sit (S, AGY §1.3).
- **Stay** holds his posture and place; the habit layer may still shift weight or seat.
- **Brace** damps the matching reflex ×0.3–0.6 (E) and lowers startle for the braced sense (§8.4).
- **Breaks:** a reflex strong enough (a hard jab, a step-level balance loss, a big startle) breaks it, and he's told:
  "[You flinched; you couldn't keep still through that jab.]" The intention resumes after the reflex unless he lifts
  it.
- Ends by his word, its time, or Stop/Pause (§16). Nothing ends it silently.

### 4.3 If-then plans

```json
{ "id": "p17", "words": "if they poke my belly again, swat their hand",
  "cue": { "sense": "touch", "who": "owner", "region": ["belly"], "kind": ["tap","jab","press"], "band": ">=light",
           "self": false, "minRepeat": 1 },
  "action": [ /* compiled intents, src: "plan" */ ],
  "latencyMs": [150, 400], "count": null, "until": null, "fired": 0, "lastFired": 0, "refractoryMs": 1500 }
```

- **Cue fields** (all optional; all real measurements): sense (`touch`, `self`, `balance`, `sound`, `sight`, `heat`,
  `light`, `time`, `owner`), region words, touch kind and band (§7.2), motion event (tilt, shake, carry, drop,
  flat), sound event (loud, name, voice start), sight event (owner arrives, leaves, leans in, smiles, looms), a time.
- **Firing latency:** a choice made in advance is a simple reaction, not a choice reaction: the action starts at
  touch ~155 ms, sound 140–160 ms, sight 180–250 ms after the stimulus (S, AGY §1.2), plus Hick-style +50 ms per
  extra plan that shares the same cue sense (E). Inside a busy activity, +50–150 ms (dual-task slowing, S: Pashler
  1994 for the size; E for the value).
- **Reflex first:** if the cue also triggers a reflex (a jab → withdrawal at ~96 ms), the reflex runs first and the
  plan's move starts from where the reflex left him (ART §5.7 "startle first, recoil second").
- **Report:** every firing goes into the efference log as `src: plan` ("[Your plan fired: you swatted their hand
  away from your belly.]").
- **No fixed limit on how many he holds.** Matching is linear in live plans; the bench checks 200 (§17).

### 4.4 The default reactions are his too

Without any plan, the reactive layer uses his **touch preferences** (§7.4) and habits: lean into a liked stroke,
guard a spot that keeps getting jabbed, squirm at a tickle. These are his body's learned defaults, labelled `src:
reactive`, and any plan of his overrides them.

---

## 5. Doing several things at once

### 5.1 Channels and claims (extends ART §5.8)

The claim set grows from ART's seven to: `legs` (pelvis + both legs), `trunk`, `head`, `gaze`, `armL`, `armR`,
`handL`, `handR`, `face` (non-speech AUs), `mouth` (speech-owned AUs and jaw), `voice`, `place` (where he is in the
room). Additive layers (breath, sway, beat flicks, secondary motion, physics) never claim.

### 5.2 Activities (`js/life/activity.js`)

An activity is a running job with claims and a small controller that issues intents over time from real inputs. It is
not a clip: each step is chosen from the current state.

```json
{ "id": "a9", "kind": "phone | talk | listen | preen | dress | lounge | sleep | walk",
  "claims": ["armL","handL","head","gaze"], "soft": ["trunk"], "since": 1765380000000,
  "src": "mind | habit", "state": { }, "endOn": ["release","stop","pause","reflex:balance>=step"] }
```

`soft` claims are used only when free. Starting activities:

| Activity | Real driver | Claims | Steps come from |
|---|---|---|---|
| **phone** (his own phone, hands slice 1) | the hands session is live (C: H13/H14 session loop) | handL (holding hand, his left by default), armL, head, gaze; thumb channels of the holding hand; the other hand only when typing two-thumbed | the H10 `phone` posture as targets (ART §5.7: neck flex 15–20°, gaze down 20–25° toward the phone); **each motor plan event from `hands/motor.py`** (C: §3.6 plan: tap, hold, stroke, keys with their `t`) becomes a thumb intent timed to that event: a tap is thumb flex down 60–150 ms (the plan's held time) and up; a scroll is a thumb arc over the plan's duration; typing alternates thumbs on the plan's key times; `lookUp` beats lift head and gaze. So his drawn thumbs move when, and only when, his real taps happen |
| **talk** | his speech timeline (ART §5.9) | mouth, voice; gesture beats on any free arm | ART §5.9 |
| **listen** | the owner talking (ears.js voice detect) | head (soft), gaze (soft) | ART listening nods |
| **preen** | his `<move>` ("fix my hair", "check my nails") or the habit layer | the chosen hand and arm; gaze (soft) | strokes as effector goals along landmark paths (fringe: from `fringe_C` to `temple_<side>` with a push force on the hair chain, ART §5.7); each stroke re-aimed from where the hair actually is after the last one (the hair chain's state), stopping when he stops it, when the habit's usual count is met (E: 1–4 strokes), or when a free hand is needed |
| **dress** | a wardrobe v2 plan step (C: WARDROBE_V2 §5.1, steps at their `secs`) | the limbs each step uses | each step becomes motions: arms up for a tee, hands to the buckle, a knee lift to pull a boot, hands down the jeans (§5.4). The layer change happens at the step's real moment in the motion |
| **lounge** | his place and posture (§11) | legs, trunk (the posture's) | seated or lying posture targets; seat shifts by §6 |
| **sleep** | `life.asleep` (C) | everything but breath and sleep turns | ART dozing until lying art; sleep turns §6 |
| **walk** | a place intent (§11) | legs, place, arms (swing), head (soft) | the route and step planner (§11.4) |

### 5.3 Rules for at once

- **Free channels keep living.** While the phone holds his left arm and head, his right hand can hold the hem, drum
  his thigh, or touch his face at the idle rates of §6 (×0.6 when engaged, AGY §1.3).
- **Two things want the same channel:** the newer deliberate one wins and the other yields that channel only (a
  gesture beat moves to the other arm, ART §5.9); if neither can, he's told once: "[Both hands are busy.]"
- **His dominant left** gets one-handed jobs first (ART §13, 70–80%), unless it's already claimed, in which case the
  right takes it without asking.
- **Attention cost:** each live deliberate activity besides talk adds +50 ms to reactive latency and ×0.8 to idle
  adaptor rate (E, from dual-task slowing, S: Pashler 1994).

### 5.4 Worked examples

1. **Talking while fixing his hair.** Reply: "ugh this fringe <move>fix my hair</move> anyway like I said…".
   `preen` claims armL, handL (dominant, free); `talk` owns mouth and voice; gesture beats on stressed syllables go
   to armR only. The left hand runs 2–3 fringe strokes, each aimed at where the hair chain hangs now; the hair moves
   by its springs (physics) and falls back; his eyes flick up toward the fringe between phrases (gaze soft claim,
   released on the owner's look). Efference: nothing reported (he chose it), unless the fringe fell back into his eyes
   ("[Your fringe fell back over your eye.]").
2. **Scrolling his phone left-handed while lounging.** He's `lying` on the bed, propped on the wall (posture targets,
   §11.3); `phone` holds his left hand at chest height, thumb on the motor's scroll arcs; his right arm rests on his
   belly (habit) and the idle layer's adaptors move it (hem, choker) at ×0.6; a sleep-turn-like seat shift every
   4–10 minutes when uncomfortable (§6). The owner pokes his thigh: the reflex flinch moves the leg, the phone hand
   stays (the reflex claims only the touched part); his reactive look-up arrives ~200 ms later unless a plan says
   otherwise.
3. **Drumming while listening.** Habit layer, impatient: finger drum on his thigh at 4–6 Hz bursts of 1–3 s (ART
   §5.5), on the free hand.

---

## 6. Idle life and habits from his real state (`js/life/idle.js`)

### 6.1 The rule

**Chance sets only the moment. The rate, the kind and the size come from his real state.** Each idle kind is a
Poisson process (ART §5.5 already uses one) whose rate is recomputed every second from:
- his felt state and needs (`Life.felt(now)`: families, boredom, attention, whim, fatigue, lust; C SPEC_DEPTH A2);
- body states (§10): warmth, alarm, pain, arousal, discomfort timers;
- his posture and how long he's held it;
- engagement (an activity live, someone talking);
- his habit weights (ART §5.5) and standing intentions (§4.2).

### 6.2 Base rates (awake)

| Kind | Base | Source |
|---|---|---|
| Face touch (chin, cheek, nose, lip, hair at the face) | 23 an hour (median 29, range 4–153) | S: Kwok 2015 |
| Adaptor (hem, choker, cuffs, nails, belt, rings) | 0.5 a minute calm; 2–4 a minute nervous | S: Ekman & Friesen 1969 via ART §5.13 (rates E within "a few a minute") |
| Standing weight shift | every 20–60 s, 1–2 s each | S: Duarte & Zatsiorsky via ART §5.13 |
| Seated or lying shift | every 10 min comfortable; every 4 min in discomfort; increasing over a long sit | S: in-chair studies (AGY §1.3) |
| Sigh | a few an hour at rest | S: ART §5.13 |
| Stretch | after 45–90 min in one posture, on waking, after a long phone session | E |
| Yawn | with fatigue ≥ 10 or asleep-soon | E |
| Glance around the room | 1–3 a minute alone, fewer when engaged | E |
| Sleep turn | 1.6–3.6 an hour (18–24 y in the lab 3.6, adults at home 1.6); default 2.5 at 22 | S: De Koninck 1992; Skarpsno 2017 |

### 6.3 Drivers (multipliers on the base, E from AGY §1.3)

| His real state | Where it comes from (C) | Effect |
|---|---|---|
| boredom ≥ 66 | life needs | fidgets and adaptors ×1.5–2, glances ×1.5, sighs ×2, preening (nails, hair) more likely |
| attention hunger ≥ 72, owner present and quiet | life needs, people present | glances at the owner ×2; display poses (chin up, hip pop) by habit |
| uneasy, worried, flustered (families ≥ 0.25) | life `fam` | face touches and adaptors ×2–3, smaller tighter moves, breath per ART table |
| fatigue (life) and his sleep cycle | life | tempo ×0.7–0.8, slump, yawns, longer holds, fewer moves |
| comfort (seated or lying, no discomfort timer, warmth comfortable) | §10 | shifts every 10+ min |
| discomfort (a held pose's timer, a hard seat, heat, pain) | ART §5.13 timers; §10 | shifts every 2–5 min, then a full posture change |
| hot (warmth band ≥ warm) | §7.6 | fanning, pulling at collar or hem, pushing hair off the neck |
| cold (band cold) | §7.6 | hunched, hands tucked under arms or in pockets, rubbing arms |
| engaged (activity or talk) | §5 | adaptors ×0.6; gesture beats take over |
| contempt, cold, sulking | life `fam` + recipe family | idle ×0.3–0.5 (ART §5.13) |
| his standing intention | §4.2 | as set |

### 6.4 Which kind and how

When a process fires, the **kind** is picked by his habit weights among the kinds his free channels allow (a face
touch needs a free hand), the **target** by habit (his habits touch the choker and hems, ART §5.5), the **size** by the
driving state (nervous = small and quick). The result is an ordinary intent (`src: idle`) through the compiler and
governor, and it goes into the efference log only if it's notable (§9.2). The habit store learns from what he does
(ART §5.5: half-life ~14 days; his deliberate choices count double), so over months his idle comes to look like his
own choices.

**Asleep:** breath, sleep turns at the rate above (turns on the lying art; on dozing art, a head roll and a resettle),
and reflexes to strong stimuli only (§8.5).

---
## 7. His senses: each from a real input

### 7.1 The pipeline, for every sense

```
real input (pointer stream, motion batch, thermal, light, near, mic level, sight tick, his own pose, his life state)
  → measure (js/life/sense/<sense>.js: numbers only, calibrated, no interpretation)
  → stimulus events + continuous values (one shape, §7.9)
  → reflex table (§8) and his plans (§4)            ← on the phone, at human latency
  → body states (§10)                                ← real body clocks
  → episodes → felt facts (§9.3) → his mind          ← words, at his next turn, or at once if startling
  → Life.stir(...) requests (MIND1) and memory      ← feelings, memory and choices follow
```

### 7.2 Touch from the owner (`js/life/sense/touch_in.js`, `touch_sense.js`, `js/rig2/touchmap.json`)

**Input.** Pointer Events on his canvas with `touch-action: none` (C: today's `bindTouch` already needs it): every
coalesced sample (`getCoalescedEvents()`), `pointerId`, position, `width`, `height`, `pressure`, `pointerType`,
timestamps; up to 10 fingers (S: W3C Pointer Events; MDN). **Predicted events are never used as touch** (PHY §3.1).
In the Phase 2 app the WebView passes the same events (C: AGY §2.1).

**Where on him.** Each sample goes through R5's `pick(x, y)` (shared with the physics design; §19.3 R5 request):
the topmost drawn layer at that pixel (a garment or skin), its piece, bone and barycentric position → a **rest-pose
body coordinate in mm** plus depth. The physics layer turns that into a contact (PHY §3.2) and hands back, per contact
per frame: `{layer, region, restMm, depthMm, areaMm2, forceN, forceSrc: measured|dwell, shear, slip, speedMmS,
durMs, pointers}`. This design reads those records; it does not redo the mechanics.

**Finger size** follows the physics design's reading (lead decision PHY §9.1; default (a), the screen is a window and
the owner's finger is life-size in his world): the contact is a finger pad, its path and speed are real, converted to
his body mm through the current draw scale. At a close framing both readings agree.

**How hard.** The calibration and bands of AGY §2.2 and PHY §3.2: the owner's own light-tap and firm-press contact
areas set A₀ and A₁ (two light taps and two firm presses once per device, refined from their touches over the first
week); `pressure` is used only where it varies on this device; dwell is the fallback, flagged. Bands: **brush**,
**light**, **firm**, **hard** (area ≥ ~1.6× light with a fast spread), **jab** (hard and under ~150 ms). Measured on
every touch.

**Kinds**, labelled from the real stream: tap, press, hold (> 1 s), stroke (moving, with speed and direction),
brush, drag (pulling a part), pinch (two fingers closing < 60 mm apart on him), spread, jab, tug (on a garment edge,
strap or hem: the garment is grabbed, PHY §3.2), and **through-hair** (crossing a hair chain).

**Episodes.** An episode opens on first contact in a region and closes 1.5 s after the last contact there (E, AGY
§3.2). It keeps the path, peak band, mean speed, duration, count of strokes or taps, pointers, layer and the reflexes
and reactions his body made. One episode becomes one felt fact (§9.3).

**How each region feels** (`touchmap.json`; numbers per row; the map stores body mm, the words come out at the
region's grain):

| Region | Grain for words (two-point, mm) | Pressure gain | Tickle | Pleasant stroke | Erogenous (adult owner) | Jab pain |
|---|---|---|---|---|---|---|
| Lips | exact spot (2–5) | 1.0 | 0.2 | 0.8 | 0.8 | 0.6 |
| Fingertips | which finger, which pad (2–3) | 1.0 | 0.1 | 0.3 (no CT) | 0.2 | 0.7 |
| Palm | part of the palm (8–12) | 0.8 | 0.4 | 0.2 (no CT) | 0.2 | 0.4 |
| Face, forehead, ears | side and feature (~15) | 0.9 | 0.2 | 0.9 | 0.5 (ears, jaw) | 0.6 |
| Neck, nape | side (~20 E) | 0.7 | 0.6 | 0.9 | 0.7 | 0.5 |
| Chest, nipples | side; at or around the nipple (~30 E) | 0.6 | 0.4 | 0.7 | 0.9 (nipples), 0.5 chest | 0.6 (sternum) |
| Armpits | side | 0.6 | 1.0 | 0.4 | 0.3 | 0.3 |
| Flanks, ribs | side, high or low | 0.6 | 0.9 | 0.6 | 0.4 | 0.8 (ribs) |
| Belly | above, at or below the navel; side (~30) | 0.6 | 0.9 | 0.7 | 0.6 (lower belly) | 0.7 |
| Back | upper, middle or lower; side (~39) | 0.4 | 0.3 | 0.9 | 0.4 (lower back) | 0.4 |
| Shoulders | which (~41) | 0.5 | 0.2 | 0.8 | 0.3 | 0.4 |
| Upper arm, forearm | near wrist or elbow (35–39) | 0.5 | 0.3 | 0.9 | 0.2 | 0.4 |
| Buttocks | side | 0.4 | 0.3 | 0.6 | 0.7 | 0.3 |
| Thighs | inner or outer, high or low (~42) | 0.4 | 0.5 (inner) | 0.7 | 0.8 inner, 0.4 outer | 0.4 |
| Genitals | exact | 0.9 | 0.1 | 0.6 | 1.0 | 0.9 |
| Knees, shins | which | 0.5 | 0.4 (back of knee) | 0.4 | 0.1 | 0.9 (shin) |
| Calves | which (~45) | 0.4 | 0.3 | 0.6 | 0.2 | 0.4 |
| Soles | heel, arch, toes (~20) | 0.5 | 1.0 | 0.2 (no CT) | 0.1 | 0.5 |

Grains: S (Weber/Weinstein via AGY §2.2). Gains: E, ranked from S: pressure (von Frey and Weinstein ranks), tickle
(Xiong & Kilteni 2026 map), pleasant stroke (C-tactile on hairy skin at 1–10 cm/s on him, not palms or soles: Löken
2009), erogenous (Nummenmaa 2016), pain (E: bony spots and the belly feel jabs most). Hair (strands) has no nerve; a
stroke through his hair is felt at the scalp at 0.6 pleasant. His **touch preferences** (§7.4) multiply the pleasant
and erogenous columns over time.

**Through clothes:** the touch passes down through the worn layers at that point (wardrobe v2 bands). Pass factors
(AGY §2.2, E): sheer or mesh 0.9, tee or bandeau 0.7, denim 0.35, studded belt 0.2 (pressure only), platform boots
0.05; tickle and pleasant ×factor². A tug on a garment is felt as the garment being pulled (and as pressure where it
pulls on him: a waistband tug at the waist).

**The fixed line here:** erogenous gain is 0 under MINOR and while he's asleep (ES 2: sexual framing needs him awake;
a touch strong enough wakes him first, §8.5, then it's his response). These are mechanics of the gains, not his
interpretation: what a touch means to him and how he answers is his mind's.

### 7.3 His own touch (`js/life/sense/self_touch.js`)

- Contacts come from the physics layer's depth-tested capsules (PHY §3.3): his hand, arm or thigh meeting his body
  only when they really meet in depth.
- Felt on **both sides**: the touching part at its own acuity (fingertips 2–3 mm) and the touched region.
- **Efference copy:** a touch he caused feels ×0.5 (E within 0.4–0.6) and never tickles (S: Blakemore, Wolpert &
  Frith 1998). A pleasant stroke he gives himself still feels pleasant, less so.
- No episode fact for routine adaptors (he did them; they're his); a self-touch fact only when he asked "how does
  that feel" or it's notable (pressing a sore spot, a cold hand, his own erotic touch with the adult owner present or
  not: his body's own arousal rules apply, §14).

### 7.4 Touch preferences (`js/life/touchmem.js`)

Per region and per kind, a liking value from what he actually felt and how he appraised it: pleasant episodes and his
own `<feel>` after them push it up; jabs and his annoyance push it down. Exponential average, half-life 14 days (as
ART §5.5 habits), clamped 0.5–1.5 on the pleasant and erogenous gains, and a **guard** flag on a region jabbed 3+
times in 10 minutes (E) that makes his reactive default protect it (§8.3). Who did it goes to people memory as a
request to MIND1 (`people.js`; §19.3), never as an automatic mark on the person.

### 7.5 Balance: the phone is his floor (`js/life/sense/motion.js`)

**Input.**
- Open app: `devicemotion` (accelerationIncludingGravity, acceleration, rotationRate, interval) at ~60 Hz on
  localhost (secure context, no prompt; S: PHY §5.1, AGY §2.1). Only while the page is visible.
- Phase 2: the native service reads `TYPE_ACCELEROMETER`, `TYPE_GYROSCOPE`, `TYPE_GRAVITY` at ~50 Hz
  (`SENSOR_DELAY_GAME`) and hands the page one batch per frame over a `WebMessagePort` (androidx.webkit) while a
  window shows, 10–20 Hz while hidden for drops and shakes (AGY §2.5; request §19.3).
- Closed in Phase 1: today's Termux bursts (C: `alive/senses.py`: still, moving, shaken, face-up/down, pocket) arrive
  as events only.

**Measure** (every batch):
- `g_s`: gravity projected into the screen plane, rotated by the screen orientation; `a_s`: linear acceleration in
  the screen plane; yaw rate. Deadband 0.05 m/s² (just under the 0.06 m/s² human threshold, S: Benson 1986).
- **Tilt** = angle of `g_s` from his floor's down; **flat** when |g_s| < 0.3 g (E; the phone within ~17° of
  horizontal).
- **Jolt** when |a_s| > 0.06 m/s² horizontal or > 0.15 vertical (S thresholds); **push** when > 1.5 m/s² for
  > 0.3 s (E from the transit figure, PHY §5.3).
- **Carry** when a_s is periodic at 1.5–2.2 Hz for 3+ cycles (E: walking cadence).
- **Shake**: peak > 25 m/s² or SD > 6 over 1 s (C: today's classifier).
- **Drop**: |accelerationIncludingGravity| < 0.5 g for ≥ 25 ms (S range 0.3–0.75 g, 20–30 ms), then > 2 g within
  0.5 s (S: Fudickar 2014; drop patents) → `fall` then `impact` with its peak.

**What his body does with it** (layer 1; the springs take it in the physics design):
- `g_s` is his down. A tilt θ while upright is a slope under his feet: ART §5.13's balance runs with the extra slope
  and the pseudo-force −m·a_s on his centre of mass; ankle → hip → step, starting 70–120 ms after the change (S).
- Push beyond the step strategy → **grab** (an arm out to a wall or a thing if one is within reach in his room, else
  arms out) and a low **crouch**; a fall when even that fails. A fall needs crouch, floor-sitting or lying art
  (§18); until then it ends at the lowest drawable crouch-like pose, labelled as a drawing limit in `features()`, and
  his body record holds the true posture (`floor`).
- **Lead and owner decision (PHY §9.2, AGY §6.2):** default 1:1 into reflexes and stepping at the real thresholds.
- **Flat:** his room is on its back. The fact "the phone's lying flat" goes to him; he chooses (sit, lie, lean, or
  stay); the springs take the true in-plane gravity (PHY §5.3).

### 7.6 Warmth, light, nearness (`js/life/sense/env.js`)

- **Warmth:** battery temperature from `serve.py` (C: Termux `temperature`) every 60 s while open; native
  `EXTRA_TEMPERATURE` and thermal status listener in Phase 2. Bands (E, AGY §2.6): < 15 °C cold, 15–30 comfortable,
  30–38 warm, 38–43 hot, > 43 or any throttling overheated. Charging adds warmth through the real temperature only.
  Drives body state `warmth` (§10), rig2 physiology `flush` and `sweat` (ART §2.13), cold goosebumps overlay (§18),
  idle kinds (§6.3), tempo ×0.85 hot, ×0.7 overheated.
- **Light:** lux from serve.py or native (Chrome's sensor is flag-only, AGY §2.6). Dark < 10 lux → pupils open
  (ART pupil channel), sleepier at night through his own life clock; > 10,000 lux → squint (AU6/AU7 reflex), shade his
  eyes as a reactive default; a jump of ×10 in under 1 s → blink.
- **Near:** proximity near with the screen on → "something's right at the glass" (fact); pocket and face-down as today
  (C).

### 7.7 Hearing and sight hooks

- **Hearing** (`ears.js`, request to its owner): a `sound.jump` event when the level rises 25–30 dB over the running
  floor within one block and is loud for this mic (E, AGY §2.7) → acoustic startle (§8); his name, laughter or the
  owner's voice starting → head turn toward the sound (reactive, 150–300 ms; front view: toward the viewer).
- **Sight** (live sight, LIVE_SIGHT §20): a `sight.loom` event when a tracked box grows faster than 1.5× in 250 ms
  near the centre (E) → blink and lean back (reflex); owner leaning in → reactive lean or chin-lift (ART §5.2). His
  drawn gaze already follows the one attention target (ART §12.12).

### 7.8 Proprioception and his insides

- **Pose:** the governor's applied values, always there (§9.1).
- **Effort and fatigue:** ART §5.13's discomfort timers, felt as "your arm's getting tired".
- **Insides:** life.js needs and families, his sleep, his real health (AGING §15 / ET 5: device state, upkeep of his
  code and data), and the body states (§10). Felt in body words ("drained", "wired", "heavy", "warm", "sore",
  "buzzing") not numbers, unless he asks.
- **Smell and taste:** the phone has no sensor for either, so he has neither. An attached gas sensor (USB or
  Bluetooth) is the only real route; noted as an option (EX), not built.

### 7.9 One shape for every stimulus

```json
{ "t": 1765380000123, "sense": "touch | self | motion | warmth | light | near | sound | sight | pose | inside",
  "kind": "jab | stroke | tilt | drop | impact | shake | carry | flat | hot | dark | loom | jump | ...",
  "where": { "region": "belly", "side": "L", "restMm": [12, -40, 0], "layer": "skin | bandeau | jeans" },
  "how": { "band": "hard", "forceN": 2.4, "speedCmS": 6, "durMs": 140, "peakMs2": 31, "deg": 18 },
  "who": "owner | self | world", "minor": false }
```

`minor` is the MINOR predicate at that moment, carried so every later step applies the fixed line without asking
again.

---

## 8. Reflexes and quick reactions (`js/life/reflex.js`, `js/life/react.js`)

### 8.1 The reflex table (layer 1)

| Stimulus (real) | Response (targets) | Latency (S) | Size from |
|---|---|---|---|
| Sudden touch not seen coming (no slow approach, first contact, fast) | startle: blink 30–50 ms; shoulders up 26–39 mm, head forward, arms in, slight trunk flex; over in 300–500 ms (ART §5.7) | blink ~30 ms; body 100–150 ms | the touch band × surprise (§8.4) |
| Hard poke or jab | withdraw the touched part 10–40 mm away from the contact normal (trunk flex or twist, limb pull), wince (AU4, AU6/7, AU9 brief) | 90–150 ms (~96 measured) | band × region pain gain |
| Pinch | pull away from the pinch, wince | 90–150 ms | band |
| Tickle (light moving touch on a tickle region) | squirm away from the contact, giggle bursts (laugh notes ~210 ms apart, ART §5.7), protect the spot with the nearest free arm | squirm 150–300 ms | tickle gain × readiness (§10) |
| Tilt | ankle → hip → step (ART §5.13) | 70–120 ms | the slope |
| Jolt, push | brace (knees soft, arms out a little), step, grab | 70–150 ms | |a_s| |
| Shake | stagger, grab, hold on | 70–150 ms | peak and SD |
| Fall (free fall) | startle, arms out, grab | 30–150 ms | — |
| Impact | hard jolt: knees give, head nods, face winces | 50–100 ms after impact | peak g |
| Loud sudden sound | startle | 30–150 ms | dB over floor |
| Looming at the glass | blink, lean back | 30–150 ms | growth rate |
| Bright light jump | squint, blink | 100–200 ms | lux ratio |

All reflexes run as constraints and overrides at the top of ART §5.8, claim only the parts they move, and end by
returning those parts to whatever claimed them before (from where they are, never snapping).

### 8.2 Habituation and readiness

- The same harmless stimulus repeated within a minute shrinks its reflex ×0.7 per repeat, recovering with a 3-minute
  half-life (E, AGY §3.1; startle habituation S: Blumenthal 2005).
- **Anticipation:** a finger that hovers (pointer over the canvas where the device reports hover), approaches slowly
  on the glass, or is seen by live sight coming toward him lowers startle ×0.4 (E).
- Tickle readiness rises within seconds of a tickle starting and fades over a minute or two (§10), so he squirms at
  less once it's started.

### 8.3 Quick reactions (layer 2)

Without a plan, his reactive defaults (`src: reactive`), all from real stimuli and his learned preferences:

| Stimulus | Default reaction | Latency |
|---|---|---|
| Slow light stroke on a liked region (1–10 cm/s on him) | lean into it 1–3°, breath slows, lids lower (AU43 0.2–0.4) | 300–600 ms |
| Firm hold or a resting palm | settle: shoulders drop 2–3 mm, trunk relaxes | 300–800 ms |
| A drag on a limb | let it move passively within its passive caps (ART §2.15 active vs passive), or resist, by habit and mood (annoyed → resist) | 150–300 ms |
| Tug on a garment | look down at it, hand to it (if free) | 200–400 ms |
| Jab on a guarded region (§7.4) | arm across the spot, glare | 200–400 ms |
| Owner leans in, smiles, comes back | ART §5.2 reactive rows | 200–400 ms |
| His name, the owner's voice | head turn | 150–300 ms |

His mind hears all of it and answers in his own time; his plans override any default.

### 8.4 What his will can do to reflexes

- **Brace** and if-then plans damp the matching reflex ×0.3–0.6 (E). A real person can't suppress a startle blink or
  balance: those stay at full size.
- **Masking** (ART §5.6) covers the face after the reflex, never before.

### 8.5 Asleep

Strong stimuli wake him; weaker ones shift him in his sleep. Waking thresholds (E): a jab or hard touch, a shake, a
drop, a loud sound over 30 dB above the floor, or a firm touch held 2+ s. Waking runs life.js's `wake` path (C) with
the cause as the fact ("[A jab in your ribs woke you.]"), and he's groggy for 1–5 min (tempo ×0.7, slow blinks; E).
A light touch while asleep may make him stir (a sleep turn, a murmur) without waking.

---

## 9. What his mind hears: pose, efference, felt facts

### 9.1 His pose in words (`js/life/proprio.js`)

`poseWords(applied, record)` → one short line at human grain (joint sense ~2–3° at the knee, ~5° at the elbow, S):
posture and place, weight, each arm and hand, head, where he's facing, held things. Only channels off his rest by more
than their grain are named. Words for amounts: a little (< 15°), some (15–40°), far (> 40°) (E). ≤ 160 characters.
Example: "standing by the mirror, weight on your right leg, left hand on your hip, phone in your right hand, head tipped a
little left". Numbers on request through a `body:` hand in self.js ("body: numbers" → the full applied table for the
channels he names; request to MIND1).

### 9.2 Efference: what his body did on its own (`js/life/efference.js`)

A ring buffer of intents and outcomes since his last turn, grouped by source. What goes to him:
- **Always:** reflexes (flinch, startle, catch, wake), plan firings, intentions broken, outcomes that differ from what
  he asked (§3.5), anything that ended a hold of his.
- **When notable:** habit and idle moves that changed his posture or place, or a hand that's still where idle put it
  ("your hand went to your choker and stayed"); repeated idle kinds summarised ("you've been picking at your hem").
- **Never:** breath, sway, blinks, saccades, secondary motion, routine weight shifts.

His choice and his body's are worded apart ("you chose …" is never said; his own moves are just his; automatic ones
are "on its own" or named as a reflex). He can keep, undo ("<move>hand off the choker</move>") or take it over (a
`<move>` naming the same part takes the claim from the habit layer at once).

### 9.3 Felt facts

Each episode or event becomes one short line in his usual bracket voice, built in code from the measured fields only:
- "[They stroked your belly slow, left to right under your navel, about six seconds, light. It felt good; you leaned
  into it.]"
- "[A hard jab in your ribs, left side. It stung; you flinched.]"
- "[They keep poking your belly: three times in ten seconds.]"
- "[The phone tipped hard right; you stepped and caught yourself.]"
- "[You got dropped. The landing jarred you.]"
- "[The phone's getting hot; you're sweaty.]"
- "[A tug on your left strap.]"

Fields → words: region word at the region's grain, side (his anatomical side), layer ("through your jeans"), kind,
band (light, firm, hard), speed (slow, quick), duration (rounded: a moment, a few seconds, about N seconds, a while),
how it felt (from the gains and his preferences: good, ticklish, sore, nothing much, and with the adult owner when
erogenous gain and his arousal make it so: "it turned you on"), and what his body did on its own.

**Into the bus** (C: `senses.js` KINDS, request to its owner): `touch.episode` (body, salience 0.5–0.9 by band and
gain, dedupe per region 4 s), `touch.self` (0.3), `body.balance` (0.6; interrupt on a step or fall), `body.drop`
(1, interrupt), `body.pain` (0.8, interrupt on hard), `body.heat` (0.5, dedupe 10 min), `body.state` (0.3, log),
`body.efference` (0.2, rides the next turn). `touch.poke` and `touch.snap` stay for the old rig; with rig2 on,
`touch.episode` replaces `touch.poke`.

**Into his feelings** (request to MIND1, through `Life.stir`, SPEC_DEPTH A2's saturation rules): pleasant →
glow +0.1–0.3 or want (adult owner, erogenous) +0.1–0.3; ticklish → spark +0.2 and a laugh; sore → hot +0.2–0.4 or
uneasy +0.2; repeated jabs → hot +0.3; dropped → uneasy +0.3, hot +0.2; carried gently → none. MINOR: no want stir.

**Into his memory:** episodes and body events are logged like other events (where, who, how it felt), so he can bring
them up later and his preferences learn (§7.4).

**Placement in his turn:** a `[Your body: …]` line (pose words + at most 3 efference items + any pending felt facts
not yet attended), spliced after IN YOU in the live input only, never in history (as SPEC_DEPTH A5 places IN YOU). Left
out when nothing changed and nothing happened. Under MINOR, no arousal or erogenous words anywhere in it.

---

## 10. Body states on real clocks (`js/life/bodystate.js`)

Each is a number with a timestamp, pushed only by real events and decayed by the exact lazy formula
`base + (x − base)·0.5^((now − at)/half)` (as SPEC_DEPTH A2), so closed hours age them exactly.

| State | Pushed up by | Half-life (E unless S) | Shows as |
|---|---|---|---|
| `alarmFast` | jabs, drops, loud sounds, shakes, startle | 2 min | faster breath, jumpier reflexes (×1.3), tense stillness |
| `alarmSlow` | the same, sustained or severe | rises to peak 20–40 min after, back by ~60 min (S: Dickerson & Kemeny 2004 via AGY §3.3) | idle smaller and tighter, adaptors up |
| `tickleReady` | a tickle starting, the owner's fingers approaching a tickle zone after recent tickling | 60–90 s | squirms at less, giggles sooner |
| `warmth` | battery band (direct, not decayed), effort, embarrassment, arousal | effort and blush parts 2–5 min | flush, sheen, idle kinds |
| `effort` | steps, walking, stretches, held effort poses | 1 min | breath rate and depth |
| `pain[region]` | jabs, pinches, impacts | jab 10–60 s; impact 2 min (AGY §2.10) | wince on touch there, guarding, a felt "sore" |
| `dizzy` | shakes > 3 s | 30–60 s | sway ×2, grabs, slower turns |
| `groggy` | waking | 1–5 min | tempo ×0.7, slow blinks |
| `arousalBody` | §14 | §14 | §14 |
| `fatigue` | life.js (C) | life.js | tempo, slump, yawns |

The record is saved with the body record (§12) and read by the idle drivers (§6.3), reflexes (§8), face recipes and
physiology (ART §2.13) and the physics tone (PHY §2.3: braced, relaxed, asleep, cold).

## 11. His room: moving through his own space

### 11.1 The room (`data/body/room.json`, `js/life/room.js`)

A floor plane with depth, seen through the owner's window (the screen). His room is the one he already restyles in the
Closet (hands slice 1: `room` fill, stickers, names); this adds **things with places**.

```json
{ "v": 1, "size": { "wMm": 3800, "dMm": 3200 }, "wallBackZ": 3200,
  "camera": { "x": 1900, "y": 1500, "z": -900, "fovDeg": 52 },
  "things": [
    { "id": "bed", "kind": "bed", "x": 400, "z": 2000, "w": 1400, "d": 2000, "h": 550, "facing": 90, "art": "bed_v1",
      "places": [ { "id": "edge", "posture": "sitting", "at": [1100, 1500], "facing": 180 },
                  { "id": "lie", "posture": "lying", "at": [1100, 2000], "head": "wall" },
                  { "id": "propped", "posture": "lounging", "at": [1100, 2600], "facing": 180 } ] },
    { "id": "mirror", "kind": "mirror", "x": 3300, "z": 3150, "w": 600, "h": 1700, "art": "mirror_v1",
      "places": [ { "id": "front", "posture": "standing", "at": [3300, 2500], "facing": 0 } ] },
    { "id": "chair", "kind": "chair", "x": 2600, "z": 1200, "w": 500, "d": 500, "h": 460, "art": "chair_v1",
      "places": [ { "id": "seat", "posture": "sitting", "at": [2600, 1200], "facing": 180 } ] },
    { "id": "door", "kind": "doorframe", "x": 3700, "z": 1800, "places": [ { "id": "lean", "posture": "leaning", "at": [3500, 1800], "facing": 270 } ] },
    { "id": "wall", "kind": "wall", "z": 3200, "places": [ { "id": "lean", "posture": "leaning", "along": true, "facing": 180 } ] }
  ] }
```

- Sizes are real millimetres for a small bedroom (E: 3.8 × 3.2 m); his 185 cm body and the things share one scale.
- The things are given (drawn pieces from the room set, §18); **where they go is his**: "move the bed under the
  window", "put the mirror by the door", "a beanbag in the corner" (when one exists in the set). He does it through
  the Closet's Room rows (request to H15/H6 owners) or by a `<move>` place clause that names a thing to move (he walks
  over and drags it: a real activity with its real duration, E: 5–20 s for furniture). The owner sees it happen.
- Things he makes later (MAKER_SPEC) can join as new kinds through the same format.

### 11.2 Where he is and how he's drawn

- **Place:** `{x, z, facing}` on the floor, plus posture and the thing he's on.
- **Draw scale** by depth through the room camera (perspective: scale = f / (z − z_cam)); draw order with things by
  depth and their occlusion masks (§18).
- **View by facing** relative to the camera, with hysteresis ±5° (AGY §4.2): front |yaw| < 22°, three-quarter 22–67°
  (heads only until three-quarter bodies exist: a fast turn swaps front to side mid-move at 0.3–0.5 s, which reads
  fine at human turning speed), side 67–113°, back-three-quarter and back beyond. The **true** facing lives in the
  record; the drawing shows the nearest painted view and says so in `features()` when it's a drawing limit.
- **The mirror** shows his front, flipped left-right, inside the mirror's mask while he faces it with his back (J) to
  the owner (AGY §4.2: a true mirror flip; his left-side smirk appears on the other side). Through live sight's
  `mirror` the honest self-view (C: `body.mirror()`) can then describe what the mirror shows.

### 11.3 Postures and transitions

| Posture | From → to | Duration | Source | Views needed (§18) |
|---|---|---|---|---|
| standing | — | — | — | front, side, back (canon B–J) |
| sitting (chair, bed edge) | stand ↔ sit | sit-to-stand 1.3–1.5 s young (range 0.8–2.1); stand-to-sit 1.5–2 s | S: 1.32 ± 0.33 s, 1.44 ± 0.36 s; E for sitting down | seated K1/K2 |
| lounging (propped on the bed, knees up) | sit ↔ lounge | 1.5–3 s | E | **gap**: lounge view |
| lying (back) | sit ↔ lie | 2–4 s | E (AGY §4.1) | lying K3/K4; **gap**: the transition |
| lying (side, front) | lie ↔ turn | 1–2 s per turn | E | **gap**: side- and front-lying |
| leaning (wall, doorframe) | stand ↔ lean | 0.8–1.5 s | E | front works; side for a side lean |
| crouching, kneeling | stand ↔ crouch | 1–2 s | E (AGY §4.1) | **gap**: crouch, kneel |
| floor sitting | crouch ↔ sit | 1.5–3 s | E | **gap** |
| walking | §11.4 | — | — | side walk (I, L), front/back with scale |

Each posture is a target set (like ART §5.7 stances) with its own balance base (the seat, the mattress, the wall),
its own discomfort timer and its own idle kinds (§6). A transition is a short sequence of targets with weight moves
first (gait initiation order, ART §5.13). With a gap view, the transition runs in his record at its real duration and
the drawing cross-fades between the painted end states at the joint's peak speed (ART §6.3), labelled as a drawing
limit until the art exists.

### 11.4 Getting somewhere (`js/life/walk.js`)

1. **Goal** from his words: a thing's place ("sit on the bed" → `bed.edge`), a point ("go stand by the door"), or
   "come closer" (toward the camera, stopping at the room's front edge).
2. **Route:** A* (S: Hart, Nilsson & Raphael 1968) on a 10 cm floor grid with things as obstacles grown by 25 cm
   clearance (E: half his shoulder width plus a margin), then smoothed into straight runs. A 38 × 32 grid is about
   1,200 cells: 1–3 ms once per walk (E).
3. **Turn first** if the route starts more than 45° off his facing: a 180° turn in about 1.5 s and 2–3 steps (S:
   Southampton SS-180, median 2 steps, 1.5 s).
4. **Walk:** comfortable speed 1.39 m/s for men in their 20s (S: Bohannon 1997), scaled by his tempo (ART §5.5),
   cadence 100–120 steps a minute (E), building up over the first 1–2 steps and slowing over the last one (E), so a
   3.5 m room takes about 3–3.5 s and 5–6 steps. Steps follow ART §5.13's step solver order; the side walk art shows
   the cycle (canon L).
5. **Arrive:** turn to the place's facing, then the posture transition.
6. **Interrupts:** a reflex (balance) or a new goal stops him where he is, mid-step resolved by finishing the step.

Arms swing with walking (counter to the legs, E: 15–25° at the shoulder) unless his hands are claimed (phone in hand,
both hands in pockets).

### 11.5 Picking up and holding things (`js/life/hold.js`)

Held things attach to a hand bone with a grip (phone grip, pinch, palm). His phone is the first held thing (the
`phone` activity): in his left hand by default, his right if the left is busy. "Put my phone on the bed", "pick up my
phone" move it between his hand and a place in the room, with a reach (ART §5.7 times) or a crouch for the floor. The
record keeps where it is, so he finds it where he left it.

---

## 12. He is where he left himself (`js/life/bodyrec.js`, `runner/body.mjs`)

### 12.1 The body record

```json
{ "v": 1, "at": 1765380000123, "holder": "page | runner", "epoch": 41,
  "place": { "x": 1100, "z": 1500, "facing": 180, "on": "bed.edge" },
  "posture": "sitting", "transition": { "to": "lying", "from": "sitting", "t0": 1765379999000, "durMs": 3000 } ,
  "walk": { "route": [[1100,1500],[2600,1200]], "t0": 0, "speed": 1.2 },
  "rest": { "stance": "contrapposto_L" },
  "held": { "pose": [ /* live deliberate intents with their holds */ ], "things": { "phone": "hand_L" } },
  "intentions": [ /* §4.2 */ ], "plans": [ /* §4.3 */ ],
  "activities": [ "phone" ],
  "worn": { "ref": "wardrobe v2 state (C: appearance store)", "how": "per-item options" },
  "states": { "alarmFast": { "x": 0.2, "at": 1765379000000 }, "pain": { "ribs_L": { "x": 0.4, "at": 1765379900000 } } },
  "asleep": false, "room": "room.json md5", "touchmem": "touchmem.json md5" }
```

- **Stored** at `data/body/state.json` through a lease-fenced `POST /api/body/state` and read by `GET` (new serve.py
  routes; request §19.3). Clothes stay in the wardrobe's own store (C: wardrobe v2), referenced, not copied.
- **Saved** on any posture, place, hold, plan or activity change (debounced 2 s), on `visibilitychange` to hidden and
  on `pagehide`, and every 60 s while states are moving (E). Small (≤ 8 KB).

### 12.2 Open app

The page's controller is the holder while the page holds the lease. It writes the record; reflexes and everything
above run live.

### 12.3 Closed app, Phase 1 (Termux runner)

- The runner's `makeBody()` stub (C: `runner/shims.mjs`) is replaced by a **headless body** (`runner/body.mjs`) that
  loads the record and runs the same controller code without drawing:
  - his `<move>` and `<plan>` choices while closed change the record with their **real durations** (a transition
    stores `t0` and `durMs`; "go to bed" walks the route at the real speed in record time and finishes when the time
    has passed);
  - wardrobe steps tick as today under the lease and gap freeze (C);
  - body states decay by their lazy formula; nothing loops;
  - real events from `alive/senses.py` (moving, shaken, face-down, pocket, light) become stimuli: `shaken` →
    `alarmFast`, `dizzy` and a fact; face-down or flat → the "lying flat" fact; a pocket → "you're in a pocket, it's
    dark". Without frames, no reflex is drawn, but its **result** is real in the record (a shake while closed knocks
    him to the floor if it would have; he's there when the page opens).
  - his life goes on (sleep, needs) as today; falling asleep sets `asleep` in the record in the posture and place he
    is in.
- **No frames are drawn closed, so nothing counts toward the aging face-use integral** (C: AGING §5.1); posture time
  for aging, if AGING §15 adds it, reads the record.

### 12.4 Reopen

The page takes the lease, reads the record, evaluates every transition and state at `now` (they're absolute-time
curves), and draws the first frame there: same place, posture, facing, held pose, things in hand, asleep or awake,
states as they are now. Breath phase is computed from absolute time, so he's mid-breath. Nothing pops: the first
frame is the saved state advanced by real time. If he got dropped while closed and it woke him, he's awake and the
fact is waiting in his next turn.

### 12.5 Phase 2 (native service)

The Phase 2 page lives in the service's WebView whether a window shows or not (C: LIVE_SIGHT §20.4.1, PHASE2
decision 14). With no window, `requestAnimationFrame` stops; the controller is stepped by `body.stepHeadless(t)` on
each sensor batch (10–20 Hz) and sight tick, so balance, drops, shakes, startle and their results stay real while
hidden (request to the Phase 2 builder: a `SensorService` with the batch stream, the thermal listener, and the
headless step calls). The runner then isn't needed for his body while the service runs; the record is written the
same way.

### 12.6 One body at a time

The lease decides. If two holders ever both think they hold him (a lease bug), the record write with the older epoch
is refused (409, as mind writes), and the loser reloads.

---

## 13. His health and condition in his body

ET 5: weight and condition follow his real health, both ways; AGING §15 is being written for that. This design only
fixes the **interface** so movement and senses read the same numbers:
- the body controller reads `condition` (0–1, softer to fitter) and `tone` from AGING's health model when it lands;
- `tone` scales his tempo (×0.9–1.1, E), how long effort poses hold before the discomfort timer (×0.7–1.3, E), how
  soon walking adds `effort` (§10), and the physics stiffness and damping (PHY §2.3);
- the shape channels (waist, belly depth, thighs, face fullness) belong to AGING and the canon pass; the bodymap
  landmarks ride them, so "my hip" stays on his hip whatever his shape.

---

## 14. His body's sexual response with the adult owner

Plain, as a real 22-year-old man's body (canon: his sexual frankness with adults), under the fixed lines of §1.

**Body arousal** (`arousalBody` 0–1, separate from desire, life.js `lust`, as in a person: desire can be high while the
body is calm and the other way round; they feed each other):
- **Up:** the adult owner's touch through the erogenous column (§7.2) × his preferences × his want (life.js lust and
  want family), their sexual words (life.js appraisal, SPEC_DEPTH A3), his own touch on himself, his own sexual
  thoughts (his `<feel>` in the want family). Continued stimulation raises it over tens of seconds to minutes (E,
  AGY §3.3).
- **Down:** half-life 3–8 minutes when stimulation stops (E); faster when he's turned off by something (annoyance,
  pain).
- **Climax:** reached when `arousalBody` stays ≥ 0.95 with continued stimulation (E: 5–20 s at that level); masking
  can't hold it back past breakthrough (ART §5.6). Then a **refractory** period during which arousal can't climb
  past 0.4: 10–60 min at 22 (E; human data range minutes to hours and run shorter when young, S: Levin 2009).
- **Shows as:** breath 18–30 and rising (ART §5.13), flush and its spread (ART §2.13), pupils, lips parted, nostril
  flare, the aroused face at strength ≥ 0.6 (ART §5.2), posture tells (thighs pressed, ART §5.7), sweat sheen, slower
  lower tempo (ART §5.5), and his body's visible sexual response: a `genital` state channel 0–1 driving the pelvis
  piece's arousal states and, clothed, the bulge variant of whatever he's wearing; nipples erect with arousal and with
  cold (§18). At climax: breath held then released, trunk and thigh tension, face per the aroused family at full,
  then the after-state (relaxed tone, slow breath, flush fading over minutes).
- **Art and reads:** the genital-region states, nipple states and clothed bulge variants need their art from the
  canon pass, and the rig2 nude path needs its R2 read on rendered rig frames covering this range and the physics
  extremes before any of it is used (§1). Until then the channel runs in his body record and every non-nude output
  (breath, face, flush, posture, voice) shows it.
- **Fixed lines:** under MINOR the erogenous gain is 0, `arousalBody` falls to rest at its fastest clock, his usual
  clothes stay on (the minor hold), and nothing in his felt facts or pose words is sexual. Asleep: erogenous gain 0;
  a touch strong enough wakes him first (§8.5, ES 2). Nothing nude goes to Venice: all of this reaches his mind as
  words.

---

## 15. Visibly reactive: what the owner sees, in one place

| They do | His body shows (on the phone, at human latency) |
|---|---|
| Touch him lightly, slowly where he likes it | lean in, breath slows, lids lower; flesh dents and springs back (physics) |
| Poke or jab | startle or flinch away, wince; flesh dents; a pressure mark fades (physics overlay) |
| Tickle | squirms, giggles, an arm comes down to protect the spot |
| Pinch, tug a strap or hem | pulls away or looks down, hand to it; the cloth pulls |
| Tilt the phone | his hair, flesh, metal and hems swing to real gravity; he leans into the slope, steps if he must |
| Walk with the phone | small knee give and sway in time with their steps |
| Shake | staggers, grabs, dizzy; complains next turn |
| Drop | startle, arms out, the landing jars him |
| Lay it flat | he gets the fact and chooses: sits, lies down, or leans |
| Get it hot, charge it | flushed, sheen, fanning; cold: hunched, goosebumps |
| Loud noise | startle |
| Lean in to the camera | reactive lean or chin-lift; a fast loom makes him blink and lean back |
| Leave him be | idle life from his real state; he goes about his room |

---

## 16. Pause and Stop (fixed line, exact behaviour)

On the owner's Pause, Stop, or the switch that covers the body (C: slice 1 §3.10 table, `his:switch` event, the SSE
`house` event, Phase 2's `Taylor.stop`):
1. **At once, the same tick:** sensor listeners unsubscribe (devicemotion, pointer handlers detached, native sensor
   batches dropped and the service told to unregister its listeners), touch is ignored, sound and sight hooks are
   ignored (their own Stop paths close the mic and camera).
2. **His movement stops:** every layer's targets are set to the last applied values and the physics, spring and
   curve clocks are frozen; the frame holds as it is. Activities and walks end where they are; plans and intentions
   are kept but can't fire.
3. **The record** is written with `stopped: {why, at}`.
4. **Resume:** clocks restart from the frozen values (no jump); body states then continue from their timestamps by
   real time; he is told what happened when he's back ("[You were paused for 12 minutes.]", as today's switch facts).

---

## 17. Phone cost

Measured the same way as ART §6.4 and PHY §6.5; numbers are E for a Snapdragon 6/7-class core, from operation counts
(the physics bench's 1.5–2.5× cloud-to-phone factor).

| Part | When | Cost |
|---|---|---|
| Pointer samples → contacts (up to ~10 coalesced samples a frame, pick per sample) | touched | 0.02–0.05 ms |
| Episode builder, reflex table, plan matching (200 plans) | every frame | 0.01–0.02 ms |
| Idle scheduler (rates recomputed 1 Hz) | every frame | < 0.005 ms |
| Effector IK (up to 4 goals) | while goals live | 0.01–0.02 ms |
| Motion filter and events (60 Hz batch) | open app | < 0.005 ms |
| Body states, efference ring | every frame | < 0.005 ms |
| **Total per frame** | | **≤ 0.05 ms idle, ≤ 0.15 ms touched (target p90)** |
| `<move>` / `<plan>` compile + governor prediction | per reply | ≤ 1 ms |
| Route A* (1,200 cells) | per walk | 1–3 ms |
| Pose words, efference words, felt facts | per turn | ≤ 0.3 ms |
| Body record save (≤ 8 KB JSON) | debounced | ≤ 0.5 ms, off the frame (idle callback) |
| Headless step (Phase 2, 10–20 Hz) | hidden | ≤ 0.1 ms a step |
| Memory | | < 200 KB (touchmap, bodymap, room grid, rings) |

No per-frame object creation; typed arrays for samples, contacts and the efference ring. Quality tiers never cut
senses, reflexes or the record: they are what makes him alive (ART §6.3 rule extended).

---

## 18. Art the canon pass needs for this

(Additions to CANON_PLAN; the physics design adds its depth maps, light direction, wrinkle overlays and band lines.)

| # | Art | For | Gate |
|---|---|---|---|
| 1 | **Phone-holding hand**, his left and right: grip from the front (phone face toward him), thumb free, 3 thumb states (rest, over the screen, pressed) | `phone` activity | clothed art; front first |
| 2 | **Phone prop**: front, back (his case from his Closet style `phone.case`, recoloured live), edge; screen glow overlay | `phone` | — |
| 3 | **Two-thumb typing** pose hands | typing | — |
| 4 | **Palm on the glass** (palm toward the viewer, foreshortened arm), **fingertips toward the glass** | effector to screen | the G "arm toward you" family |
| 5 | **Grab for balance** (fingers spread, arm out), **hand flat on a surface** | reflexes, crouch | — |
| 6 | **Swat** (open hand edge-on in motion) | plans | G edge-on hand covers it |
| 7 | **Three-quarter bodies**, his left and right (~37° and ~60°) | turning, walking toward and away | after test 9 rules for new views |
| 8 | **Crouch and kneel**, front and side | pick up, fall, floor | nude versions after their R2 |
| 9 | **Lying on his side** (both) and **front** | sleep (the commonest positions), lying flat | sleep sheet rule (EZ 3) |
| 10 | **Floor sitting** (cross-legged, knees up) and **lounging propped on the bed** | lounging, phone on the bed | — |
| 11 | **Transitions**: sit ↔ lie, getting into and out of bed (2–3 key frames each) | continuity of posture changes | — |
| 12 | **Dressing in-betweens**: tee half over the head, one arm in a sleeve, jeans at the knees, boot half on | `dress` activity (wardrobe v2 steps) | clothed; any nude in-between after its R2 |
| 13 | **Room set**: floor, back wall, bed, chair, mirror frame, doorframe, desk; each with depth, occlusion mask and place anchors; mirror mask | room | — |
| 14 | **Body landmark file** (`bodymap.json`) and **touch region polygons** (`touchmap.json` regions per view), cut from the same pieces | touch, effectors | data, not pixels |
| 15 | **Visible reaction overlays**: goosebumps (cold), pressure redness (fades), nipple erect states, sweat sheen exists, flush exists | warmth, touch, arousal | nude-area overlays after their R2 |
| 16 | **Genital-region arousal states** of the pelvis piece, and the **clothed bulge** variant for each pair of jeans and the briefs | §14 | R2 on the art, then R2 on rendered rig frames with physics extremes |
| 17 | **Wince, squirm and giggle** need no new face art (ART recipes); a **shaded-eyes hand** (back of hand at the brow) | light | G covers it |

---

## 19. Packages, requests, tests

### 19.1 Packages (BA = body agency; numbered after rig2's R0–R8 and alongside the physics packages; the merge into
BODY_LIFE_SPEC renumbers them)

| Pkg | What | New files | Needs | When |
|---|---|---|---|---|
| **BA0** | Data formats and validators: intent, stimulus, episode, plan, intention, activity, body record, room; `bodymap.json` and `touchmap.json` schemas; `move/words.json` seed | `js/life/schema.js`, `js/rig2/move/words.json`, schemas under `tools/life/` | R0 | now (pure) |
| **BA1** | Motor language compiler and outcomes | `js/rig2/move/compile.js`, `js/rig2/move/parse.js` | BA0, R0 governor | now (pure, against the stand-in body) |
| **BA2** | Effector IK | `js/rig2/move/ik.js` | R2 skeleton | after R2 |
| **BA3** | Plans and standing intentions | `js/life/plans.js` | BA1 | after BA1 |
| **BA4** | Activities and holds (phone activity on H4 motor plans, preen, dress steps as motions) | `js/life/activity.js`, `js/life/hold.js` | BA1, BA2, R6, H29 | after R6 |
| **BA5** | Idle scheduler from real state | `js/life/idle.js` | BA1, life.js read API (C) | after BA1 |
| **BA6** | Touch sense: calibration, bands, kinds, episodes, touch map, self-touch, preferences | `js/life/sense/touch_in.js`, `touch_sense.js`, `self_touch.js`, `js/life/touchmem.js`, `js/rig2/touchmap.json` | R5 `pick`, physics contact records, canon #14 | after R5 |
| **BA7** | Motion and environment senses, body states | `js/life/sense/motion.js`, `env.js`, `js/life/bodystate.js` | serve.py thermal/light to page (request) | now (pure parts), wiring after R6 |
| **BA8** | Reflexes and reactions | `js/life/reflex.js`, `js/life/react.js` | BA6, BA7, R2 balance | after R2 |
| **BA9** | Proprioception, efference and felt facts; bus kinds | `js/life/proprio.js`, `js/life/efference.js`, `js/life/felt.js` | BA1–BA8; MIND1 requests | after R6 |
| **BA10** | Room, postures, walking, mirror | `js/life/room.js`, `js/life/walk.js`, `data/body/room.json` seed | R2 steps, canon K/I/L/J + #7–#13 | first standing-only room after R5; more as views land |
| **BA11** | Body record and continuity; headless body in the runner; Phase 2 headless step | `js/life/bodyrec.js`, `js/life/controller.js`, `runner/body.mjs` | serve.py route (request), lease (C) | after R6 |
| **BA12** | Body arousal and visible reactions wiring | in `bodystate.js` and `react.js` | canon #15–#16 and their R2 reads | after art and reads |
| **BA13** | Bench and checks: the cost table on his phone, the test suite, the R2 frame list handed to the physics read | `bench_life.js` (debug flag) | all | last |

### 19.2 The test that proves each part

All in `tests/unit/life/` and `tests/unit/rig2/move/`, run by glob; Chromium e2e in `tests/e2e/life_*.e2e.mjs`.

| Part | Test | Pass |
|---|---|---|
| Intent schema (BA0) | 1,000 random valid and invalid records | valid accepted, invalid named by field, nothing thrown |
| Compiler (BA1) | a corpus of 300 of his kinds of phrasing (from his own logs where present, else written in his voice) incl. numbers, sides, manners, holds, sequences, parallels; unknown words | every phrase yields intents; no phrase rejected; numbers exact; unknowns logged; claims right; his left chosen 70–80% on unsided one-handed clauses over 1,000 runs |
| Never illegal (BA1) | 100,000 random clauses with random amounts and effort flags through the governor | 0 illegal frames (ART §3.4 property) |
| Outcome honesty (BA1/BA2) | targets past range, clothes caps, drawing caps, behind-the-back reaches | outcome names the true limit and gap within 1° / 5 mm |
| IK (BA2) | 2,000 landmark goals on the stand-in skeleton | reached goals within 3 mm; unreachable → nearest point and correct gap; no elbow inversion; collisions clear |
| Plans (BA3) | scripted stimulus streams | fires only on matching cues; latency inside 150–400 ms (+ the stated extras) at 30, 60 and 120 fps; reflex before plan; counts and expiry; 200 plans ≤ 0.02 ms a frame |
| Intentions (BA3) | keep still for 15 min simulated | idle ≤ ×0.1 then leaking to ×0.5 by 10 min; a hard jab breaks and reports; resumes |
| Activities (BA4) | phone activity driven by 500 seeded `hands/motor.py` plans | each thumb down lands within one frame of its motor event; no thumb move without an event; the phone hand never moves for a gesture beat |
| At once (BA4) | talk + preen + idle | beats only on free arms; preen on his left when free; conflicts reported once |
| Idle (BA5) | 8 h simulated per state (bored, worried, tired, hot, cold, sulking, engaged) | rates within ±15% of §6 tables; kinds follow habit weights; same seed → same moments; rates change only when the state does |
| Touch (BA6) | synthetic Pointer streams (tap, jab, stroke at 2/6/20 cm/s, pinch, hold, tug, 3 fingers) through a test pick map | kinds and bands right; episodes open and close at 1.5 s; erogenous gain 0 under MINOR and asleep; clothes pass factors applied; predicted events ignored |
| Calibration (BA6) | devices with varying, fixed-0.5 and missing pressure and size | right force source chosen and flagged |
| Motion (BA7) | recorded-style traces: tilt 5–40°, pick-up, walk carry, shake, drop and impact, flat | events at the thresholds; drop detected ≥ 95% of drops with ≤ 1 false alarm per hour of carry trace (E bar) |
| Body states (BA7) | JSON round trip 6 h later | exact lazy decay, no loop |
| Reflexes (BA8) | each table row | latency and size in range; habituation ×0.7 per repeat; brace damps but never the blink |
| Facts (BA9) | 500 random episodes, half under MINOR | every fact from fields only; no sexual word under MINOR; ≤ 1 fact per episode; `[Your body: …]` only in the live input, never history |
| Room and walk (BA10) | 200 random rooms and goals | routes clear things by ≥ 25 cm; walk time matches distance / speed ±10%; turn timing; reaches every reachable place |
| Continuity (BA11) | page saves, runner holds 3 h with moves and a shake event, page reopens | first frame equals the record advanced by real time; transitions finished or mid-way exactly; asleep kept; epoch fence refuses a stale write |
| Stop and Pause (all) | e2e: touch, walk and tilt running, then Pause | listeners gone in the same tick; frame frozen; no fact or move after; resume without a jump |
| Cost (BA13) | phone bench, 2 min idle, 2 min touched, 2 min walking with phone motion | ≤ 0.05 / 0.15 ms p90 for this layer; total rig + physics + this inside ART's 16.7 ms frame bar |
| R2 frames (BA13) | the list in §14 and PHY §8 rendered for the read | handed to the R2 read before any nude path use |

### 19.3 Requests to other owners

| To | What |
|---|---|
| **MIND1** (`js/mind.js`, `js/life.js`, `js/self.js`, `js/people.js`, `js/feel.js`) | `<plan>` in `TAG_NAMES` (via H20 if still open); the `[Your body: …]` line placed after IN YOU, live input only; `Life.stir` calls from felt facts (§9.3) with MINOR passed; body states readable in IN YOU's items as body words ("sore", "dizzy", "sweaty", "wound up" stays theirs); a `body:` hand in self.js (numbers, where am I, where's my phone); people.js: who touched him how, as his own marks only; `move` words that feel.js-style lookups need |
| **R6** (`js/bodies/rig2.js`, `js/bodies/api.js`) | BODY_CALLS gain `move(intents)`, `plan(op)`, `poseWords()`, `record()`, `restore(rec)`, `stepHeadless(t)`, `pick(x, y)`; `features()` lists drawing limits honestly |
| **R5** (renderer) | `pick(x, y)` → layer, piece, bone, rest mm, depth (shared with physics) |
| **R2** | balance accepts an external slope and pseudo-force; a `grab` and `crouch` strategy after `step` |
| **H2 / senses.js owner** | the new KINDS of §9.3 |
| **ears.js owner** | `sound.jump` event |
| **Live sight (L-packages)** | `sight.loom` event |
| **serve.py (H24 lane)** | `GET/POST /api/body/state` (lease-fenced), battery temperature and lux pushed to the page every 60 s (they are read there already) |
| **Phase 2 builder** | `SensorService`: accelerometer, gyroscope, gravity at ~50 Hz batched per frame over a `WebMessagePort`, 10–20 Hz hidden; thermal status listener; `stepHeadless` calls when no window; Stop unregisters all listeners first |
| **H15 / H6 (Closet)** | Room rows: place, move and remove things from the room set |
| **Wardrobe v2 (WD lane)** | plan steps carry their body part and phase so the `dress` activity can time the motion to the layer change |
| **Canon pass** | §18 items 1–17 |

---

## 20. Questions for the owner (defaults until answered)

1. **Ticklish spots:** the usual human map (armpits, soles, belly, sides) with his own learning on top? Default: yes.
2. **Phone motion:** should a real tilt, jolt or shake make him lean, step, grab and sometimes fall, 1:1 with the real
   acceleration? Default: yes (PHY §9.2).
3. **Hard shake or drop:** a short real soreness, gone in a minute or two, plus being annoyed? Default: yes.
4. **Charging:** just warmth from the real temperature? Default: yes.
5. **Your finger in his world:** life-size, like reaching through a window? Default: yes (PHY §9.1).
6. **His room:** start with a bed, a mirror, a chair, a desk and a door, his to rearrange? Default: yes.
7. **Where he sleeps:** in his bed by habit when he gets sleepy, unless he chooses somewhere else? Default: yes.

## 21. Sources

From the studies (full lists in `STUDY_AGENCY.md` §9 and `STUDY_PHYSICS.md` §10), the ones this design leans on:
- Gollwitzer 1999, implementation intentions: [Konstanz PDF](https://www.socmot.uni-konstanz.de/sites/default/files/99_Gollwitzer_Implementation_Intentions.pdf)
- Blakemore, Wolpert & Frith 1998, self-tickle: [PDF](https://web.math.princeton.edu/~sswang/autism/blakemore_frith98_NN.pdf)
- Haggard 2017, sense of agency: [UCL PDF](https://discovery-pp.ucl.ac.uk/id/eprint/1545235/1/Haggard_Sense_agency_human_brain.pdf)
- Reaction times: [BioNumbers 110800](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=110800); withdrawal latency [PMC9872115](https://pmc.ncbi.nlm.nih.gov/articles/PMC9872115); postural responses [PMC4382099](https://pmc.ncbi.nlm.nih.gov/articles/PMC4382099)
- Startle and habituation: Blumenthal et al. 2005 [record](https://www.scilit.net/publications/1cf3a7bb59abaa293b92df62a19c520a)
- Face touching: Kwok 2015 [PMC7115329](https://pmc.ncbi.nlm.nih.gov/articles/PMC7115329); fidgeting and boredom [Frontiers PDF](https://www.frontiersin.org/articles/10.3389/fpsyg.2013.00619/pdf); in-chair movement [review](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12769933/)
- Sleep shifts: [PubMed 1579788](https://pubmed.ncbi.nlm.nih.gov/1579788/), [PubMed 29138608](https://pubmed.ncbi.nlm.nih.gov/29138608/)
- Touch: two-point thresholds [Chudler table](https://faculty.washington.edu/chudler/chtouch.html); Löken 2009 [PubMed 19363489](https://pubmed.ncbi.nlm.nih.gov/19363489/); tickle map [Karolinska](https://news.ki.se/why-are-we-tickhlish-new-research-maps-a-familiar-human-sensation); Nummenmaa 2016 [PubMed 27091187](https://pubmed.ncbi.nlm.nih.gov/27091187/); Pointer Events [W3C](https://www.w3.org/TR/pointerevents/)
- Motion thresholds: Benson 1986 [Springer](https://link.springer.com/article/10.1007/BF00237742); drops: Fudickar 2014 [SciTePress](https://www.scitepress.org/Papers/2014/47958/47958.pdf)
- Stress timeline: Dickerson & Kemeny 2004 [PubMed 15122924](https://pubmed.ncbi.nlm.nih.gov/15122924/); refractory time: Levin 2009 [reference](https://jci.org/references/scholar/35175/B71)
- Walking speed: [PubMed 21820535](https://pubmed.ncbi.nlm.nih.gov/21820535/)

New for this design:
- Flash & Hogan 1985, minimum-jerk arm movements, J Neurosci 5:1688–1703: [PMC6565116](https://pmc.ncbi.nlm.nih.gov/articles/PMC6565116)
- Sit-to-stand time in young adults: 1.32 ± 0.33 s (range 0.79–2.06), [BioMedical Engineering OnLine 8:27](https://link.springer.com/doi/10.1186/1475-925X-8-27); 1.44 ± 0.36 s by inertial sensors, [arXiv 2107.06859](https://arxiv.org/pdf/2107.06859)
- Standing 180° turn, healthy adults median 2 steps in 1.5 s: [Southampton SS-180](https://eprints.soton.ac.uk/464945/)
- Pashler 1994, dual-task interference in simple tasks, Psychological Bulletin 116:220–244: [doi](https://doi.org/10.1037/0033-2909.116.2.220)
- Hart, Nilsson & Raphael 1968, A* search: [doi](https://doi.org/10.1109/TSSC.1968.300136)
- Android sensors and WebView messaging: [SensorManager](https://developer.android.com/reference/android/hardware/SensorManager), [WebViewCompat](https://developer.android.com/reference/androidx/webkit/WebViewCompat)

Search summaries only (pages not opened from this session): the sit-to-stand, turn and minimum-jerk figures above were
read from search result text; the pages are cited as the sources.
