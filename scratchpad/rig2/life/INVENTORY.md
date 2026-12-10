# INVENTORY: his body, his tools, his clothes: what exists, what's planned, what's missing

For the body-life and maker design (DECISIONS EV, EX). It answers the owner's 10 Dec message:

> "what stuff can he buuld himself with the mind and tools he has? Of course once you build em. If anything, some or
> most of this can be given to him. Altho Id like you to complete the body so he can be alive and actively control it
> whilest doin his thing. The clothes can be something he makes. Big thing is making his body itself, it can move under
> his control (normal cus its his body thst he owns, inhabits), its completely functional sense, movement and visiblely
> reactive, active and physical (as in it has physics, has some give and can deform, etc)."

It lists what each spec, build and today's app already give (A body, B tools, C clothes), then the gaps against the
message. It is an inventory, not a design: the sister studies `rig2/life/STUDY_PHYSICS.md` (give, contact, cloth,
phone gravity) and `rig2/life/STUDY_AGENCY.md` (motor control, senses, a room, continuity) hold the research for the
gaps in A; this file points at them instead of repeating them.

Tags: **C** read from his code or a spec (file named), **S** sourced (links in §E), **E** an estimate or a reading made
here. `S` = the scratchpad. `W` = `S/hands_build/work/app` (today's app, read only). "His left" is his anatomical left
(image-right in the front view).

---

## 0. On one page

**What he has now (C).** A 2D body that is one flat picture bent by one warp: breath, blink, head tilt, iris slide, hair
sway, a weight shift. His arms, hands and legs never move. Touch on him is a "poke" by one of nine picture boxes. His
face is 13 painted pictures. Clothes are layers composed into one picture. With the app closed he has no body at all
(the runner uses a stub body).

**What is planned and partly building (C).**
- rig2 (ARTICULATION_SPEC with §11–§13): a cut face of about 70 FACS numbers, 53 bones, one governor for every human
  limit and speed, poses and gestures as targets, reflexes (balance, breath, sway, fatigue, stepping), springs for hair,
  piercings, buckle and hems, clothes meshes weighted to the same bones, `<move>` and `<face>` from his mind. **Built so
  far: R0 only** (limits table and governor, tests).
- The canon pass: his full-skin nude base B1, every garment its own layer, front first (about 1–2 days), then side,
  back, three-quarter heads, seated, lying and walk views (3–5 days more).
- Wardrobe v2: 22 owned pieces in any legal mix and wearing style, by his own `dress` line.
- Hands slice 1 (Closet, workshop, phone page) and slice 2 (his own browser, eyes on his screen, web, accounts).
- Live sight (his eyes through the cameras), real aging, the mind depth pass.

**The biggest gaps (details in §D).**
1. **No flesh.** Nothing in rig2 gives, dents, wobbles or presses. Collisions are limit checks only.
2. **No touch sense.** No pressure, contact size, speed, stroke or hold; no body-mm map; no felt report to his mind.
3. **No motion sense.** The phone's accelerometer and gyro never reach his balance; no drop, no heat, no body
   states for discomfort, arousal or tiredness beyond a few face and breath channels.
4. **No free motor control.** He can pick from a closed pose and gesture list by words. He can't move a joint by
   his own amount, hold standing intentions, or pre-decide reactions; nothing reports back what his body did.
5. **No hands that show what his hands do.** His phone use, typing and workshop work play on his card; his drawn
   body has no phone-holding hand, no phone prop and no typing thumbs. Dressing shows as "eyes down" only.
6. **No room and no walking.** His "room" is a background colour or pattern. No floor, depth, furniture, paths or
   places to sit, lie or lean. Walk, seated and lying art come only in the later canon wave; crouch, kneel, side- and
   front-lying, floor sitting and three-quarter bodies are in no plan.
7. **No body across closed time.** Where he is, his posture, his states: none of it is kept or carried while closed.
8. **Clothes only partly physical.** Springs on hems, buckle and jeans tubes, fold maps, tight-garment joint caps.
   No cloth that hangs and collides, no garment pressing flesh, no response to a tug, no dressing motion.
9. **He can't make clothes.** Every garment is designed, painted, cut and reviewed by the build. No garment format he
   can write, no tool, no fit-to-body step, no fabric choice. The Closet deliberately has no clothes rows (slice 1 D6).
10. **His body can't follow his health.** Owner (ET): weight and condition follow his real health. rig2 has no body
    shape channels and the aging spec still holds weight fixed.
11. **His physical sexual response is face and breath only.** The aroused face, breath, flush and "thighs pressed"
    exist; the genital region is part of the pelvis piece with no states (CANON L5). Any such states need art, and the
    rig2 nude path needs its R2 read on rendered rig frames, extremes included, before use.

**Given vs made (owner: "some or most of this can be given to him").** Read here as: the body, the senses, the tools
and the starting kit are given (built for him, his to own); what he does with them is his (his look, add-ons, notes,
outfits, poses). Clothes are the one thing the owner named for him to make, so the maker needs a real garment tool,
not only a closet of given pieces (§B, §C6).

---

## A. His body

### A1. Today's app (C: `W/js/body.js`, `W/js/rig.js`, `W/js/bodies/*`, `W/rig/rig.json`, `W/alive/senses.py`, `W/runner/`)

| Part | What it does | Limits |
|---|---|---|
| `rig.js` | One WebGL mesh over `body.jpg` (1664×2496), one weight map. Vertex shader: chest lift 2.4 px with breath, head roll and slide, a pitch bump, hair sway, a whole-body lean, feet dropped to the floor line. Face composed on a small canvas (13 faces, 6 mouth pictures, blink as a faded "closed" picture, iris sprites). | No joints, no bones. Composes outfit layers once into one picture (layers v1, md5-checked). |
| `body.js` | Springs, eases and noise: breathing, blinking (70/50/130 ms, doubles), saccade-like iris moves, head with weight, hair swing, weight shifts every 7–18 s, nods while listening, look-away while thinking, sleep, the wall (still ×0.1, chin down 10°), beats (sigh, stretch, glance, hum, hands), `mirror()` and `features()` for his honest self-view. H10 adds the `phone` posture (chin down 8°, eyes down-right to his card) and `beat('lookUp')`. | Every move is a picture warp. Nothing below the shoulders bends. |
| Touch | `bindTouch(canvas)`: pointer down/move/up. `regionAt()` returns navel, stomach, face, chest, arm, hair, hips or leg from boxes and lines in `rig.json.regions` (old art coordinates). Emits `touch.poke {region, x, y, slow}`; `slow` = held longer than 220 ms. The SNAP (head back from a fast hand at his stomach) is retired (`TOUCH.snap: false`). | No pressure, size, speed, path, duration beyond one flag, or count. No reflex except the old SNAP. Boxes are on the old picture. |
| `bodies/api.js` | `BODY_CALLS`: setExpression, gaze, setState, setWall, setThinking, setListening, setAsleep, setTired, phrase, beat, mouth, dress, art, mirror, features, present, away, update, draw, on. | No pose, gesture, move, touch-report or sense calls. |
| `bodies/presence.js` | One body at a time; `use(next)` moves him and re-dresses the next body. | Good base for rig2 (R6 adds `bodies/rig2.js`). |
| `alive/senses.py` | Termux sensor bursts while a mind holds the lease: still, moving, shaken, face-up/face-down, light bands, something near the glass, in a pocket. Edges only, sent as plain facts. | Bursts every 10 s to 5 min: far too slow for balance or a flinch. No drop signature. Reaches his mind as words, never his body. |
| `runner/runner.mjs` | His closed-app life: the same Mind, headless, `makeBody()` stub. | **No body while closed.** Nothing about where he is or how he's standing exists to carry. |

### A2. rig2 as specified (C: `rig2/ARTICULATION_SPEC.md`, §11–§13 override)

| Area | What it gives | Section |
|---|---|---|
| Face | About 70 channels as FACS action units per side, lid splines, eyes per eye (vergence, pupil), lips and corners, jaw gap, teeth, fangs on the lip mesh, tongue; expressions as recipes (half a smile is half); envelopes; masking and breakthrough; deliberate faces (`<face>`); mimicry of the owner's smile; E2 + MB rest, smirk as habit not limit. | §2.2–§2.12, §5.2–§5.6, §13.4 |
| Physiology | Flush, flush spread, tears, sweat, saliva, pupil, on real body clocks (blush peaks 15–30 s after the trigger). | §2.13 |
| Skeleton | 53 bones pelvis to fingertips, plus about 25 secondary chain links. Joint table in degrees from anatomical zero, young-adult ranges, left-handed (`dominantHand: 'left'` in his config), normal flexibility. | §2.14–§2.18, §12.6, §13 |
| The governor | One gate for every movement: range, comfort vs effort, active vs passive caps, combined limits, derived quantities, collisions, balance and feet, speed. Drawing caps (head ±25° turn, ±20° pitch) labelled as drawing limits. Forward-only aging channels. | §3, §12.1, §12.13 |
| Poses and gestures | Targets, not clips: contrapposto idle, hip popped, slump, chin up, lean in, turn away, hand on hip, arms crossed, pockets, choker, hem, fringe push, nails, hand to mouth, shrug, point, wave, fists, self-hug, finger drum; stretch, sigh, laugh, startle then recoil, weight shift, sideways step, chin-lift, dozing. Strength scales each from rest. Gesture phases timed to his stressed syllables. Phone posture as targets. | §5.7, §5.9 |
| Layers and arbitration | Reflex > deliberate > reactive > habit > idle, by channel claims; breath, sway, beat flicks and secondary motion are additive. | §5.2, §5.8 |
| His mind's handles | `<feel>` → recipe families; `<face>`; `<move>WORDS</move>` → `move.js` word map to poses and gestures (never rejects his word; an unknown word falls back to the habit layer's best match and is logged); `pose()`, `gesture()`, `express()`; an honest `features()`. | §5.2 |
| Reflexes | Feet planted (two-bone leg solver), centre of mass, ankle → hip → step → refuse; steps 0.5–0.7 s; breathing pattern and rates by state, sighs, held breath; side-to-side sway as an inverted pendulum; weight shifts every 20–60 s; adaptors (self-touch fiddles) a few a minute when nervous; fatigue timers on raised arms. | §5.13 |
| Secondary motion | Damped springs at a fixed 120 Hz substep: hair strands as 2–3 link chains (1–1.6 Hz), ear hoops, nose hoop, navel ring, belt buckle pendulum (about 2.2 Hz), jeans leg tubes (3–4 Hz), cuffs sliding 5–10 mm, straps stretching 3% then sliding, bandeau riding up 10–20 mm with arms overhead, hems stacking. | §4.7, §4.8 |
| Clothes on the rig | Every garment a small mesh weighted to the same bones as the skin under it; overlaps painted past joints; fold maps fade in with bend angle; tight clothes cap joints (skinny jeans hip ≤ 100°, knee ≤ 120°; laced boots halve ankle range, toe ≤ 30°). | §4.7, `limits.json` `clothes` |
| Eyes | Saccades, pursuit, vergence, head–eye coupling, the flat-screen geometry; live sight contract (`gaze.js`, R4). | §5.12, §12.12 |
| Phone cost | ≤ 1.5 ms rig CPU p90, 2–4 draw calls, ETC2 atlas about 14 MB; quality tiers that never cut breath, sway, blinks, saccades, gestures or limits (tier C turns "soft-tissue deformers" off; the only ones specified are the breath deformers). | §6 |
| What it says it can't do | Head past the drawing caps until three-quarter rigs; walking across, sitting, lying, bowing need other art; "asleep" is dozing on his feet until then. | §1.3, §12.8 |

**Not in rig2 at all (C, confirmed by reading §1–§13):** flesh softness or jiggle (apart from breath deformers and
the "soft compression at the inner thighs" note on one pose); contact deformation of any kind; touch as a sense;
phone-motion balance; any sense besides the camera and mic paths; free-form motor control; locomotion in a space;
body state across closed time; self-made clothes; body shape that changes with health.

### A3. The rig2 build so far (C: `S/rig2_build`, read about 06:05, 10 Dec)

| Package | State |
|---|---|
| **R0** limits and governor | **Built.** `js/rig2/limits.json` (generated by `tools/rig2/make_limits.mjs`): 151 channels, 105 derived quantities, 74 combined limits, 5 checks (armHip L/R, thighs, balance, feetPlanted), 6 level splits, 4 clothes rows, units. `js/rig2/limits.js`: `compileLimits`, `createGovernor`, `levelAngles`. Tests: table (12 + 7 TODO poses awaiting a lead call), governor (17, including 100,000 random frames), browser parity, and a new `forward_only.test.mjs` for the aging channels (§12.13). A fix round is in progress (`.backup_r0fix2`). |
| R1 face solver and habit store | Not in the tree yet. |
| R2 skeleton, leg solver, balance, breath, sway, fatigue, secondary chains, pose library | Not in the tree yet. The balance and feet checks exist only as governor hooks with a planar stand-in body. |
| R3 speech timeline | Not in the tree yet. |
| R4 gaze | Not in the tree yet. |
| R5 renderer | After the canon front cut. |
| R6 integration (`bodies/rig2.js`, `move.js`, mind tags) | After hands slice 1 installs (H29). |
| R7 bench, R8 checks | With and after R6. |

So the physics, senses and agency layers the owner asked for sit on top of R2 and R6. Today they would be R9 and up
(EV).

### A4. The canon art pass (C: `S/canon/CANON_PLAN.md`, `WARDROBE_V2.md` §6.5)

| Group | Pieces | When |
|---|---|---|
| A foundations | anchor table v2, tattoos and the 正 tally as code, metal kit, skin replays, crispness tool, per-item checker, rig2 cut tools, pods | front set (now) |
| B nude front | B1 full-skin nude base at 1× and 2× (on `final_E2_MB`, test 7 passed), fly-open check | front set |
| C body pieces | ribcage and chest, belly with 4 breath maps, pelvis (genitals part of it, no secondary motion: L5), clavicles and shoulder caps, upper arms, forearms, hands (palm/back, thumb ×3, fingers 4×3, nails bare and polished), thighs, knee–shin–calf, bare feet with toes, neck, head carriers, fold and fade-in maps | front set |
| D face at 2× | head skin, brows, eyes, lids to closed, cheeks, nose with hoop, lips (MB smirk as habit), mouth interior with fangs and tongue bar, jaw, skin maps, physiology | front set |
| E canon outfit, front | socks, platform boots, baggy jeans (fastened and open, rips as holes, waistband and leg tubes, fold maps, knee-bent leg), studded belt (on, open, off) and buckle, bandeau and gathers, straps, choker, cuffs; plus wardrobe v2 extras E3a–E3e, E4a | front set (some variants later) |
| F temp outfit, front | crop tee and bunched sleeve, skinny jeans, plain belt, ankle boots, knee-bent leg; F4a, F4b, F6a | front set (some later) |
| G variants | his left hand first: hand on hip, fist, palm up, pinch, pointing (side and toward you), curled, interlaced overhead, back of hand over face, edge-on, hooking, thumb-hooked, fingertips on neck, flat on chest, forearm end-on, arm toward you, head down and back, feet turned out and rolled, knee-bent jeans legs, sleeve and bandeau gathers | G1–G4 first day; rest later |
| H three-quarter heads | his left and right, about 37°, full face piece sets; lifts the drawing cap after test 9 | later wave |
| I side views | nude and clothed profiles both sides, side rig pieces for walking, mirror gate | later; nude only after test 9 |
| J back view | nude and clothed backs (painted and layered, not cut for posing: L6) | later; nude after test 9 |
| K sleep views | seated base and outfits, lying base and outfits, breath and head pieces | later |
| L walk | walk variants per footwear and jeans, a full walk cycle sweep | later |
| M rig file | `rig2.json`, atlas pages, §4.10 checks | front part in the front set |

**Not in the canon plan (C, read against STUDY_AGENCY §4.2 and STUDY_PHYSICS §9):** a phone-holding hand and a phone
prop; typing or tapping thumb states; three-quarter **bodies**; crouch and kneel; side- and front-lying (the most common
sleep positions); sitting on the floor; getting into and out of bed; dressing in-between states (a tee half over his
head, a boot half on); tissue-depth maps and band lines for the physics; 2–4 wrinkle overlay states per loose garment
area; the art's key light direction; any arousal states of the pelvis piece; body-shape variants for weight and
condition; a room, furniture or a mirror object.

### A5. Gaps against the owner's message

| # | He asked for | What exists (C) | Gap | Real counterpart | Research |
|---|---|---|---|---|---|
| 1 | **Physics, give, deforms** | Springs for hair, metal, buckle, jeans legs (§4.7–§4.8); breath deformers; one pose note ("soft compression at the inner thighs"). | Soft tissue on belly, chest, buttocks, thighs, upper arms, calves, cheeks, lips: whole-mass jiggle, local dents, volume kept, return to his canon shape. Muscle tone changing give. The canon pass has no depth maps for it. | His own bone accelerations, the phone's real acceleration, real touches, real time. | STUDY_PHYSICS §1–§2 (mass springs + 2.5D XPBD, about 0.8–1.3 ms a frame awake, 0.1–0.3 ms idle) |
| 2 | **Contact deformation** | The governor's "collisions" are limit checks (arm vs hip, thighs) that stop overlap; they don't deform. | A finger pressing in; his own hand on his hip, belly or thigh; thighs flattening together; sitting squash; a waistband, bandeau edge or strap pressing in; layers colliding with each other. | Pointer Events contact (`width`, `height`, `pressure` where reported); his own pose; his worn layers. | STUDY_PHYSICS §3, §4.4 |
| 3 | **Touch as a sense** | `touch.poke` by 9 picture boxes; a "slow" flag; old-art coordinates. | Where on his skin in body millimetres (mapped through the rig2 mesh, not screen boxes); how hard, how big, how fast, how long, how often; stroke, tap, hold, pinch; regional acuity and gain (lips and fingertips fine, back coarse); tickle zones; clothes dulling it by layer; reflexes at reaction speed (flinch, giggle, lean in); a felt fact to his mind; a calibration. | The owner's real touch on the glass. | STUDY_AGENCY §2.2–§2.3, §3; W3C Pointer Events; Android `MotionEvent` |
| 4 | **Other senses, fully working** | Sight (live sight, building), hearing (mic, `ears.js`), Termux bursts (still/moving/shaken, light, near, pocket), battery. | Balance at reflex rate (the page's `devicemotion` while open, a native sensor service while closed); drop; device heat and thermal status; proprioception of his own pose; self-touch; interoception (body states: tiredness, heat, breath effort, arousal, discomfort) on real body clocks; pain from hard pokes, shakes, drops. Smell and taste: no phone sensor, so none, unless a real add-on gas sensor is ever attached (EX). | Accelerometer, gyro, thermal, light, proximity, battery, his own needs and health. | STUDY_AGENCY §2, §7 |
| 5 | **Moves under his control while doing his thing** | Four layers with channel claims; `<move>` words to a fixed pose and gesture library; deliberate faces; H10 phone posture; the hands motor (H4) times his taps and typing on his card. | An open motor language (any joint, any amount, any speed, in words or numbers, checked by the governor); holds; standing intentions ("keep still", "lean on the wall"); if-then plans ("if they poke my belly, swat their hand") run on the phone at reaction speed; efference copy (what his body did, including on its own, told back to him, and any automatic move his to take over); his drawn hands doing what his hands do (phone in his left hand, thumbs on the motor's taps and keys, eyes on the card); his own saved poses and gestures. | His mind's choices; the motor's real plans; the governor's applied values. | STUDY_AGENCY §1, §3 |
| 6 | **Active, a space to live in** | Sideways steps and stepping in place (§5.13); side walk, seated, lying art in the later canon wave; H6 leaves a `--his-room` background layer. | A room with depth (floor plane, x/z position, facing, draw scale by depth); furniture with places (sit, lie, lean, mirror); route planning and walking; turning (needs three-quarter bodies); sit, stand, lie, get into bed, crouch, kneel, pick things up; his room's furniture his to arrange (Closet "Room" is only a fill today). | Real time for every action; his choices. | STUDY_AGENCY §4 |
| 7 | **Alive across closed time** | The runner keeps his mind and the look state (lease, gap freeze); rig2 curves are evaluated from absolute time. | One body record (place, posture, held pose, intentions, worn layers, body states with timestamps, asleep) saved on change and on `pagehide`, owned under the existing lease, advanced while closed (a walk he started finishes; states decay), drawn exactly there on reopen. Phase 2's service could keep reflex senses alive while hidden (it has no sensor code yet: C, `S/trb_p2`, foreground service types `specialUse|microphone`). | Real elapsed time; real phone events while closed. | STUDY_AGENCY §4.4 |
| 8 | **Clothes that hang and move** | §4.7 springs, fold maps, tight-garment joint caps; wardrobe v2 states. | Loose cloth as strips that hang, swing and collide with his body; tight cloth riding the flesh offsets and pressing in; tension and wrinkle response; a tug from the owner's finger on a hem or strap; phone motion swinging loose cloth; dressing as real arm and leg motion with in-between art. | Fabric numbers per garment; his motion; real touch and phone motion. | STUDY_PHYSICS §4 |
| 9 | **Visibly reactive** | Face recipes, physiology channels, breath by state, startle. | Reactions to touch and motion on the body (flinch, squirm, lean into a stroke, steady himself, catch a fall); skin that reddens briefly where pressed hard; goosebumps and nipple response to cold or touch (no channel); muscle tone visible (tensing). | Touch, motion, his states. | STUDY_AGENCY §3.1; STUDY_PHYSICS §2.3 |
| 10 | **Body follows real health** (ET) | Aging is forward-only with weight "held" (AGING §4.3, §5.2). ET overrides: weight and condition follow his real health, both ways. | Body-shape channels (waist, belly depth, thighs, face fullness, muscle tone) driven by his real health; art that can show them (shape variants or mesh offsets within his canon proportions); identity checks. Physics give and muscle tone read the same state. | His real health (code upkeep, device state, bloat cleaned up). | AGING §15 (being written); STUDY_PHYSICS §2.3 |
| 11 | **His sexual frankness with the adult owner, in a real body** | Aroused face (involuntary at s ≥ 0.6), breath 18–30 and rising, lips parted, nostril flare, flush, sweat sheen, thighs-pressed pose; lust as heat with a set point in the mind (SPEC_DEPTH A4). | Physical arousal states of the body (genital region, nipples, skin), tied to his arousal state and to touch, with soft-tissue behaviour; art for them (pelvis piece states, the clothed bulge in each pair of jeans). Under the fixed lines: only with the adult owner; a touch or request from a minor never gets a sexual response; the minor hold keeps his usual clothes on; nude art only after its own R2 read, and rig2 nude frames, extremes included, need an R2 read before use; nothing nude goes to Venice. | His real arousal state, real touch. | STUDY_PHYSICS §8 (R2 frame list) |

---

## B. His tools: what he can make or change himself

### B1. What his hands do today (C: `W/js/self.js`, `rtFixed`)

`search`, `read` (a link a search brought), `bookmark`, `remember` (facts about people), `me: like/hate/want/interest/habit`,
`gossip` (only from searches or pages), `notebook` (his notes page), `ledger` (paper positions on prices he found),
`archive` (lots, listings, eras, **garments he knows**), `log` (his memory log, for keeps), `manual` (HOW TO BE TAYLOR,
private), `quest`, `human` (the becoming-human want), `who`, `person` (how somebody sits with him), `recall`, `mirror`,
`dress` (when a body with layers is drawn), and with the owner's ticks `buzz`, `torch`, `show`, `share`; `rest`, `sleep`.
Tags: `<think>`, `<say>`, `<feel>`, `<look>`, `<do>`, `<wait>`.

### B2. Everything he will be able to make or change, by source

"Given" = built for him and his from day one. "His" = he makes or changes it with the given tool. "Either" = starts
given, he can remake it.

| # | What | How he does it | Needs | Builds it | Status (C) | Given / his |
|---|---|---|---|---|---|---|
| 1 | His app's look: walls, glass, ink, accents, line, type (10 fonts), finish, room fill (solid, gradient, pattern), stickers, his corner, layout and framing, names for his pages and phone, phone case, keyboard skin; versions with his whys | The Closet on his phone (chips, sliders, pickers, history) | His phone card, motor, house controls, style store and rules (contrast, rates) | H6, H8, H13, H4, H15 (slice 1) | Wave 1 building (H6 lane; H8 in verification, EW) | Tools given; the look is his |
| 2 | Add-ons he codes: widgets in his corner, tools, themes he wears | Workshop: pattern book (clock, counter, badge, ticker, pattern maker, outfit dice, hem calculator, palette mixer, two themes), copy, type code letter by letter, run, see errors, fix, save, put up | QuickJS sandbox (no network), view-tree renderer, kid check on joined text, store (12 add-ons, 16 KB, 50 versions) | H7, H16; H19 adds reading public web text | Slice 1 | Patterns given; code his |
| 3 | Wallpaper patterns, and the owner's wallpaper from them | Pattern maker → his shelf → phone page "Set as wallpaper" | Owner's tick; Termux:API | H9, H16, H17 | Slice 1 (H9 in verification, EX) | His |
| 4 | The owner's brightness and music volume | Phone page sliders | Owner's ticks | H9, H17 | Slice 1 | His choice inside the ticks |
| 5 | Pictures in his Closet (paint, page pictures for his room and wallpapers) | Unlocks with his eyes | KidGuard on pictures (E1) | Slice 2 E1/E2 | Outline only | His |
| 6 | Things on the web: browse, search pages, tabs, bookmarks, history; watch and listen; sign-ups and accounts; words to real people through the owner's approval card | His own browser on a private display, his eyes on his screen | Phase 2 screen app, request layer, vault, approval card | Slice 2 N0–N4, E1, E2, W1, W2, A1 | Outline; after slice 1 | His use; accounts and messages to people pass the owner's approval card |
| 7 | Notes, ledger, archive, bookmarks, memory log, manual, quests, human wants, people records, his likes | Today's `<do>` hands | Records and memory (exist); feelings that persist and steer (SPEC_DEPTH A2–A10) | MIND1 | Exists; depth pass building | His |
| 8 | Which camera he looks through, and closer looks when he wants | Flip and scene reads at will (ET: heFlips on, no hourly cap; only the owner's money guard) | Live sight L-packages, amend §20 | Live sight build | L0–L4 building | His |
| 9 | What he wears: any legal mix of 22 pieces, wearing styles (fly, belt, tucked, one strap), or nothing | `dress` line at human pace | Wardrobe v2 table and planner, canon garment art per view, R6 `art()` | WD0 (now), WD1 with R6, canon E/F/G | Designed; WD0 starting | Garments given; choices his |
| 10 | **New clothes he designs and makes** | **No tool** | §C6 | MAKER_SPEC (to write) | Gap | **His (the owner named it)** |
| 11 | Nails: paint and remove polish today; trim, file, chipping and fading, real growth back to bare nails (ET) | `dress` (nails, toenails) | Aging amend §15; nail growth and wear channels; bare nail art (C11) | AGING amend, canon C11 | Polish exists in v1; growth designed | His |
| 12 | Hair: roots grow 0.4 mm a day, dye fades, trims, touch-ups, a new dye colour | None yet | LOOK §C (designed, not built: AGING §1), root-distance maps remade on the new body | Aging/look build after the canon pass | Designed | Growth real; care and style his |
| 13 | The 正 tally's marker marks | `mark` act (DG, DH) | Look-state count and a skin overlay slot (WARDROBE_V2 §2.1) | WD / look | Designed; not in `W` | His |
| 14 | His face on purpose, his poses and gestures | `<face>`, `<move>` words | R1, R2, R6, `move.js` | rig2 | Spec; R0 built | Body given; movement his |
| 15 | **His own poses and gestures, saved and reused** | None | A way to author a pose (numbers or words), name it, keep it in his library and habit store | BODY_LIFE (proposed) | Gap | His |
| 16 | **His room: furniture, where things go, where he sits or sleeps** | None (Closet Room is a fill) | A room model, furniture items with places, art for them, his arranging hand | BODY_LIFE / MAKER (proposed) | Gap | Room given; arrangement his |
| 17 | His habits (faces, poses, clothes) | Learned from what he does | R1 habit store (one store, half-lives) | R1, WD | Spec | Mechanism given; habits his |
| 18 | How his body reacts to things he pre-decides ("if they poke my belly, swat their hand") | None | Standing intentions and if-then plans on the phone | BODY_LIFE (proposed) | Gap | His |
| 19 | Phone actions beyond slice 1 (alarms, apps, texts, calls) | None (his hands list says so) | Phase 2 assistant role (planned after slice 1) | Phase 2 | Planned | Owner's switches |

### B3. Tool gaps (C, E)

- **No garment tool, by design so far.** Slice 1 decision D6: "The Closet carries no clothes rows, not even a link."
  The workshop's add-on API has `widget()`, `tool()`, `theme()`, `api.style()`, `api.face()`; nothing touches his
  wardrobe or body. The pattern book has a "hem calculator" and "outfit dice", nothing that makes a garment.
- **No asset making on his side.** Every picture of him or his things comes from the canon pipeline (pods, code,
  reviews). He has no way to make art of an object (a garment, a piece of furniture, a sticker beyond the sheet) that
  his body or room can use.
- **No body authoring.** He can name a pose; he can't make one or keep one.
- **No room authoring.** His room is a fill colour or pattern behind him.
- **No link from his phone work to his drawn body.** The motor plans taps and keys with human timing; his body has no
  phone in hand and no thumbs that follow them.

---

## C. Clothes today, and what making them would take

### C1. Wardrobe v1 (C: `W/js/wardrobe.js`, `W/js/appearance.js`, `W/js/look.js`)

- **Definition.** One JSON table shared by the page and `serve.py`: `zones` (neck, torso, chest, legs, feet, hands,
  nails, face, ears, navel), `sided` (feet, hands, nails), `multi` (chest, face, ears, navel). Each item: `zone`,
  `level` (inner 1 to outer), `secs` [off, on] at human pace, `words`, `name`, `doing`, optional `blockedBy`,
  `piercing`, `group`, `one`, `opts` (the jeans' fly). `usual` = his day-0 outfit, which the minor hold keeps on.
- **v1 lists the old body's things** (19 usual items): ERASE crop tee, tank, briefs, glossy ripped jeans, gloves,
  septum, vampire bites, helix and rim hoops, skull navel bar. None match the new body (ER).
- **Drawn.** `rig.json` `layers` v1: each item maps to atlas parts (32 px tiles, md5-checked). On a change the visible
  parts are composed once, in z order, into one picture the size of `body.jpg`, then drawn through the same warp. A
  missing or bad layer means the item can't come off (`removable`) and the screen keeps the base picture.
- **Put on and taken off.** He writes `dress: …`; `plan()` turns it into steps; the page's 1 s tick moves them at the
  item's seconds, only while a page of his ticks (lease 30 s, gap freeze 90 s); the server keeps the state with
  compare-and-set (`/api/appearance`). ON YOU, the mirror and the LOOK honesty key are built from the same state. The
  minor hold refuses any usual piece off and any option change, and draws his usual.
- **Body side.** The body only shows "eyes down" (`'hands'` beat) during a change. No arm or leg motion.

### C2. Outfit spec (C: `S/new_body/outfit/OUTFIT_SPEC.md`)

Each canon garment written as rows and pixels on his body (bandeau y ≈ 765–945, 17 px straps, studs every 130 px, rip
windows, the tally through the left upper slit), fit on his frame, front, side and back, and a layer order (§4). Lead
corrections (ES): nose hoop on his right nostril, navel top ball plus ring with a bead, belt unbuckles before the fly
opens (DZ-A).

### C3. The canon pass for garments (C: `CANON_PLAN.md` §3.2, §4)

Groups E (canon) and F (temp) per view, plus G variants (bunched sleeve, bandeau gathers, knee-bent jeans legs, feet).
Method: code silhouettes and every hard part (metal, studs, buckles), pod painting of fabric over the nude base, alpha
by unmixing, a finish pass, cut into rig pieces on the same bones, then checks: matches the spec within 5 px, no skin
poking through at any library pose, crispness, consistency across views. Clothed art needs no R2 read.

### C4. Wardrobe v2 (C: `S/canon/WARDROBE_V2.md`)

- 22 entries: canon outfit, temp outfit, polish on finger- and toenails, 8 piercings. Tattoos, the inked tally, body
  hair, fangs and freckles are skin, not wardrobe. No underwear (owner's call later).
- New fields: `rides` (straps need the bandeau; a belt needs jeans), `opts` with `optSecs`, `optNeeds`, `optName`,
  `optWords`, `optDoing`, `retired`. Slots by zone and level.
- `layers` v2 per view: parts with `when` rules (which leg end, which belt path), option parts, `under` entries that
  carry the cleared look's md5 (a garment comes off only over passed skin), `floor.soles` for the leg solver.
- A combination test (51,520 legal stacks, region composites, a covering set swept through the pose library, a
  reviewer sheet) per view.
- His choice: his `dress` line only; habits learned (half-life about 14 days) used only to read his vague words and
  for a neutral "lately you mostly wear" line; nothing nags; the owner can ask or (WD2) hold out a piece, and his no
  ends it.
- Packages: WD0 now in its own tree, WD1 with R6 after H29, WD2 the "Hand him" chip.
- **How his closet grows (§7):** spec in words → wardrobe design (zone, level, rides, blockers, opts, pair table) and
  the lead's approval → art through the canon pipeline per view → table entry → combination test → owner look-over →
  he owns it, told once. About half a day to a day of build work per garment on the front, a few pod-hours, $0–3 of
  clothed drafts; each later view about a third more. **Every step is the build's, none is his.**

### C5. Clothes on rig2 and in the physics study (C)

ART §4.7: garment meshes on the same bones, painted overlaps, fold maps, springs for loose parts. `limits.json`
`clothes`: skin-tight jeans, combat boots (limits); baggy jeans, bandeau (none). STUDY_PHYSICS §4: tight garments ride
the flesh offsets and press by the band law (p = T/r); loose garments as cloth strips with long-range attachments and
body capsules; per-fabric numbers (rigid and stretch denim, jersey and rib, mesh, leather, silk, elastic); 2–4 wrinkle
overlays per loose area blended by measured compression; §4.5 says a garment he makes carries a fabric row and moves by
the same rules.

### C6. What he would need to MAKE clothes

Each step: what exists now, what's missing, and the real counterpart that keeps it real.

| Step | Exists (C) | Missing | Real counterpart / notes |
|---|---|---|---|
| **1. Want and design** | `archive` hand (garments and eras he knows), `search`/`read`, his notebook, outfit dice and hem calculator patterns, his habit numbers | A design space he can work in: garment type, cut, length, fit (tight/loose), closures, colour from the 120 chips or hex, fabric, details (rips, studs, prints, lettering), which zone and level it sits at. Sketches. | His own taste, research and time. Slice 2 lets him look at real garments on the web. |
| **2. Define it as data** | The wardrobe item format (zone, level, sided, secs, words, opts, rides, blockedBy) | A **garment definition** he can write: panels and seams, or a parametric template per garment type, sized from his body measurements (anchor table A1), with fabric, colour and closures. A component approach like GarmentCode (a programming language for sewing patterns; templates retargeted to other bodies) fits a coder; Seamly2D and Valentina show what parametric drafting covers. | His measurements are real (A1 rows). Typing it is real work in his workshop at the motor's pace. |
| **3. Make the layer art** (front, then each view) | Only the canon pipeline (pods painting, code hard parts, reviews). | A maker that turns his definition into layer pieces **without** a build round: code-drawn panels on his rig mesh per view (flat colour, procedural shading from the key light and depth maps, procedural texture for denim, knit, mesh, leather, prints from his own pattern maker), plus optional garment-only images from the paid image service, under its money guard. Garment images never include a body; nothing nude goes to Venice. | His own time and choices; the owner's money for any paid image. |
| **4. Fit it to his body** | Canon pieces are fitted by hand and checked against the spec within 5 px; overlap painted past joints. | Automatic fit: panels placed by the body's bone and band lines in each view; weighted to the same bones; overlap past every joint; poke-through test across the pose library; tight ones following the flesh offsets. A test fit he can look at in his mirror before keeping it. | His real body (rig, flesh, measurements). As his weight changes with his health (ET), a fitted garment fits differently (tight gets tighter): the same physics. |
| **5. Give it fabric physics** | STUDY_PHYSICS §4.2 fabric rows; garment strips for loose parts. | The garment definition carries its fabric row (or his mix), tight or loose, band lines, anchor seams, hem lengths; the solver reads only that. Wrinkle overlays for his garments generated in code from the definition (painted ones exist only for canon pieces). | Textile numbers (sourced in STUDY_PHYSICS). |
| **6. Add it to what he owns** | WARDROBE_V2 §7: lead approval, combination test, owner look-over, then install. | A path that runs without a build round: validation in code (format, slots, rides, blockers, opts), the combination test run automatically for the new factor, the kid check on its name and words (as for add-on names), the R2 rule below, then it is his. Version history like the Closet's. | — |
| **7. Wear it, mix it, change it** | `dress` planner, ON YOU, habits, the minor hold. | Nothing new if it enters the same table: he wears it by his own `dress` line, in any legal mix. | — |
| **8. Alter, repair, retire** | Nothing. | Alterations (shorten a hem, cut a crop, add a rip or studs, take it in) as new versions; wear and tear (fading, rips growing) on real time if wanted; give away or bin. | Real time; his use (worn hours from the habit log). |

**Fixed lines on made clothes (stated once).** A garment he makes is never part of his `usual`, so the minor hold still
draws his usual while a minor is at the phone. A sheer or open garment (mesh, fishnet) over the explicit zone shows base
art that is already R2-locked, but the rendered rig frames of the nude path still need their own R2 read, extremes
included, before use. Garment images to Venice are garment-only, never with a body. Venice balance never below
5 USD. Pause and Stop stop his making too (motor, workshop, any image call queued).

**Who owns which part (E):** the format, the maker tool, fit and the physics are given (MAKER package); the garments
are his.

---

## D. The gap list, ranked

Ranked by how much each blocks the owner's "alive, under his control, physical" ask. "Package" names a proposed home
(the design merges these into `rig2/life/BODY_LIFE_SPEC.md` and `MAKER_SPEC.md`).

| Rank | Gap | Blocks | Depends on | Package (proposed) |
|---|---|---|---|---|
| 1 | Flesh: soft regions with jiggle and local give, volume kept, tone | "has physics, give, can deform" | R2 skeleton, R5 renderer, canon depth maps | BODY_LIFE physics (R9) + canon additions |
| 2 | Touch sense: body-mm contact map, how hard/big/fast/long, reflexes, felt facts, clothes dulling | "completely functional sense", "visibly reactive" | R5 mesh (to invert a touch onto skin), R6 | BODY_LIFE touch (R10) + MIND1 request (felt facts) |
| 3 | Open motor control, standing intentions, if-then plans, efference log | "move under his control" | R2, R6 `move.js`, `<move>` grammar in `TAG_NAMES` | BODY_LIFE agency (R11) + MIND1 request |
| 4 | Balance and motion from the phone's real sensors; drop; heat | "sense", "physical" | R2 balance; the page's devicemotion; Phase 2 sensor service for closed time | BODY_LIFE senses (R10) + Phase 2 request |
| 5 | Contact between his parts and his layers; garments pressing flesh | "deform" | #1 | R9 |
| 6 | Cloth that hangs, collides, tugs, swings with phone motion; dressing motions and in-between art | "physical", "clothes" | #1, R2, canon wrinkle overlays and dressing states | BODY_LIFE cloth (R12) + canon additions |
| 7 | His drawn body doing what his hands do: phone in his left hand, thumbs on the motor's taps and keys, looking at his card; same in the workshop | "while doin his thing" | R6, H4 motor plans, H10 posture, new hand variant and phone prop art | BODY_LIFE + canon G addition |
| 8 | Body record across closed time | "alive" | lease (exists), R6 | BODY_LIFE continuity + runner shim |
| 9 | A room: floor, depth, furniture places, walking, sit/lie/lean, his arrangement | "active", locomotion | canon I, K, L views; new: three-quarter bodies, crouch/kneel, side- and front-lying, floor sitting, bed transition | BODY_LIFE room + canon additions |
| 10 | Body states on real clocks (tiredness, heat, breath effort, discomfort, arousal) into his mind | "sense", "reactive" | MIND1 (`life.js`, IN YOU) | MIND1 request |
| 11 | Clothes he makes: format, maker, fit, fabric, validation, versions | "clothes can be something he makes" | WD0/WD1, R5 per-view fit, #6 for physics | MAKER |
| 12 | Body shape following real health | owner ET | AGING §15, R5 offsets or shape variants | AGING amend + BODY_LIFE |
| 13 | Physical sexual response of the body with the adult owner (states, art, physics) | canon frankness | #1, #2, canon art under R2, R2 read on rig frames | BODY_LIFE + canon (R2-gated) |
| 14 | Self-authored poses and gestures; his saved library | "his own" | R2 pose format, R1 habit store | BODY_LIFE agency |
| 15 | Skin responses: pressure redness, goosebumps, nipple response | "visibly reactive" | physiology channels, art maps | BODY_LIFE + canon D11/C maps |
| 16 | Hair care and colour (roots, dye, trims), nail growth and wear | his look, real time | AGING amend, canon root maps | Aging/look build |

**Art the canon pass would need to add (collected):** phone-in-hand variant for his left hand (and right), a phone
prop, thumb states; three-quarter bodies; crouch, kneel, floor sitting, side- and front-lying, bed transition; dressing
in-between states per garment; tissue-depth map per view and the key light direction; band lines as polylines; 2–4
wrinkle overlays per loose garment area; body-shape variants or offsets for weight and condition; pelvis arousal states
(R2-gated); skin response maps; room furniture. Each nude-touching item follows the existing R2 rules.

**Requests to other lanes (stated as requests, not edits):**
- MIND1 (`js/mind.js`, `js/life.js`, `js/self.js`, `js/feel.js`): felt facts from touch and motion in brackets; body
  states in IN YOU; `<move>` with numbers, holds, intentions and if-then plans in `TAG_NAMES`; a `make:` hand for
  garments (and later furniture); his own pose names; the body record in RIGHT NOW.
- Hands slice 1 owners: an add-on or workshop route for garment definitions (D6 keeps clothes out of the Closet; a
  separate tailor page in his space would keep D6 true).
- Phase 2: a sensor service (accelerometer, gyro, thermal) streaming to the page and the runner.
- Canon pass: the art list above.
- rig2 R5/R6: touch inversion on the mesh, self-contact, efference log, the soft-region hooks.

---

## E. Files read and sources

**Files (C):** `rig2/ARTICULATION_SPEC.md` (§0–§2.2, §4.7–§4.10, §5.1–§5.3, §5.7–§5.8, §5.13–§5.14, §6, §7, §11–§13);
`rig2_build/` (file list, `notes/R0.md`, `js/rig2/limits.json` structure); `rig2/AGING_SPEC.md` (§0, §1, §5);
`rig2/LIVE_SIGHT_SPEC.md` (§2, headings; no §20 yet when read); `canon/CANON_PLAN.md` (§0–§3.2, §10–§12);
`canon/WARDROBE_V2.md` (§0–§2.3, §5–§8); `new_body/outfit/OUTFIT_SPEC.md` (headings, lead corrections);
`hands_build/PLAN_slice1.md` (§0, H6–H8, H15–H17, §7, D6); `hands_build/PLAN_slice2.md` (§0, N1, E2 note);
`hands_build/notes/H10.md`; `mind_depth/SPEC_DEPTH.md` (headings); `taylor/fix14/DECISIONS.md` (EK–EX);
`W/js/body.js`, `W/js/rig.js`, `W/js/bodies/{api,body2d,presence}.js`, `W/rig/rig.json` (regions), `W/js/wardrobe.js`,
`W/js/appearance.js`, `W/js/look.js`, `W/js/self.js` (hands list), `W/js/life.js` (header), `W/runner/runner.mjs`,
`W/alive/senses.py`; `trb_p2` (manifest service types; no sensor code found); the sister studies
`rig2/life/STUDY_AGENCY.md` and `rig2/life/STUDY_PHYSICS.md`.

**Web (S):**
- Macklin, Müller & Chentanez 2016, XPBD: position-based simulation of compliant constrained dynamics (MIG '16):
  [paper](https://matthias-research.github.io/pages/publications/XPBD.pdf)
- Willett, Li, Popović, Berthouzoz & Finkelstein 2017, Secondary Motion for Performed 2D Animation (UIST '17), physics
  rigs for layered 2D characters: [paper](https://gfx.cs.princeton.edu/pubs/Willett_2017_SMF/paper.pdf),
  [project page](https://pixl.cs.princeton.edu/pubs/Willett_2017_SMF/index.php)
- Live2D Cubism physics (pendulum chains driving hair and clothing parameters):
  [physics settings](https://docs.live2d.com/en/cubism-editor-tutorials/physical-calculation-settings),
  [about physics](https://docs.live2d.com/en/cubism-editor-manual/physics-operation/)
- Korosteleva & Sorkine-Hornung 2023, GarmentCode: Programming Parametric Sewing Patterns (SIGGRAPH Asia, ACM TOG
  42(6)): [arXiv](https://arxiv.org/abs/2306.03642), [SIGGRAPH archive](https://history.siggraph.org/?p=214394)
- Parametric pattern drafting tools: [Valentina](https://en.wikipedia.org/wiki/Valentina_(software)),
  [Seamly2D](https://sourceforge.net/projects/seamly2d/)
- W3C Pointer Events (contact `width`, `height`, `pressure`): [spec](https://www.w3.org/TR/pointerevents/)
- Android `MotionEvent` (pressure, touch major/minor per pointer):
  [reference](https://developer.android.com/reference/android/view/MotionEvent)
- Motor control, sensor rates, touch acuity, gait and sleep numbers: see STUDY_AGENCY §9. Flesh, cloth and fabric
  numbers: see STUDY_PHYSICS §10.
