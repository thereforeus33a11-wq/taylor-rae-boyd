# design_physical: his body as a physical thing (body-life design, physical angle)

One of the two body designs for DECISIONS EV and EX (the other is the agency design). This one covers the **physical** side: flesh that gives, dents, wobbles and springs back per region; contact from the owner's touch and from his own body; clothes as cloth over flesh; hair and piercings; gravity and inertia from the real phone; and his body's visible physiology (breath, flush, goosebumps, sweat sheen, muscle tension, shiver and tremor, pressure marks, nipples, arousal) on real body clocks. It all sits on top of rig2's skeleton and governor and inside the phone budget.

It builds on, and does not redo:
- `rig2/ARTICULATION_SPEC.md` (ART), read with its §11–§13 overrides: skeleton (§2.14), physiology channels (§2.13), clothes riding bones (§4.7), secondary chains (§4.8), the frame loop (§5.1), arbitration (§5.8), reflexes (§5.13), cost and tiers (§6), packages R0–R8 (§7.2).
- `rig2/life/STUDY_PHYSICS.md` (SP): the method (mass springs + 2.5D XPBD + shading), tissue numbers, touch stream, cloth, phone sensors, bench.
- `rig2/life/STUDY_AGENCY.md` (SA): senses, reflex timings, body states, felt facts.
- `rig2/life/INVENTORY.md` (INV): what exists and the gaps.
- `canon/CANON_PLAN.md` (CP), `canon/WARDROBE_V2.md` (WV2), `new_body/outfit/OUTFIT_SPEC.md` (OS).

Where this design changes a study's recommendation, it says so and why (§0.3).

Number grades: **S** sourced (links in §20), **B** measured on the SP bench (`rig2/life/bench/soft_bench.mjs`), **E** estimate or design choice with reasoning, **T** textbook physics or physiology, **C** read from his code or specs. `S/` is the scratchpad, `W/` is today's app (`S/hands_build/work/app`, read only). "His left" is his anatomical left (image-right in the front view).

---

## 0. On one page

### 0.1 What he gets

1. **Flesh with give.** Ten soft regions on the front view (belly, chest, outer hips, thighs, upper arms, calves, cheeks, genital region, plus the buttocks on the back and seated views). Each has a whole-mass spring (jiggle) and a local soft mesh (dents, bulges around a press, volume kept, outline swell, a slow return). Numbers come from human tissue data (belly 22–42 kPa, fat 1.6 → 11.7 kPa as it is pressed, cheek about 5 kPa, cheekbone about 65 kPa, seated compression up to 64%, thigh and calf packages at 15–23 Hz). His shape always comes back exactly to his canon shape.
2. **Contact.** The owner's fingers (every finger, every sample, real position, path, size and timing), his own hands, arms and thighs (depth-tested, so a hand in front of his belly isn't touching it until it reaches the skin), seats, walls and beds from his room, and his garment bands. Each contact dents, stretches, slides, pinches or flattens what it touches, and is handed to his senses as one measured record per frame.
3. **Clothes as cloth over flesh.** Tight garments ride the flesh and press into it by the band law (pressure = tension ÷ radius). Loose ones (his baggy jeans' legs, the slack belt, hems, a tee hem, sleeves) are coarse cloth strips that hang, lag, swing, stack and can be tugged by the owner's finger. Wrinkles follow measured compression. One fabric table serves the canon garments and the clothes he makes.
4. **Hair and piercings** keep ART §4.8's springs and gain the phone's real motion, the owner's finger pushing or catching a strand, and skin limits so a ring never swings into flesh.
5. **The phone is his ground.** Real gravity and acceleration from the phone's sensors, taken 1:1 in m/s², move everything loose on him, load his knees, push his balance (handed to ART §5.13's balance and the agency reflexes), go weightless when the phone is dropped and jolt him on landing.
6. **Visible physiology on real clocks.** New channels next to ART §2.13: body sweat sheen and drops that run with real gravity, chest and neck flush, goosebumps, nipples, pressure blanching and the redness after, visible muscle tension, shivering from real cold, tremor from real fatigue, and his genital region's states across the arousal range with the adult owner. Each is driven by a real event or state, never by a timer or a canned clip.

### 0.2 Modules

All new per-frame physics is under `js/rig2/phys/`; the shared input glue and the body-clock reader are under `js/life/`. Nothing here edits another lane's file: those changes are requests (§18).

| File | Job | Package |
|---|---|---|
| `js/rig2/phys/physics.js` | Orchestrator: 120 Hz substeps, wake/sleep, budget, tiers, Pause/Stop freeze, snapshot to the body record | PH1 |
| `js/rig2/phys/tables.json` + `tools/rig2/make_phys.mjs` | Region, tone, fabric, physiology and threshold tables, generated and tested like `limits.json` | PH0 |
| `js/rig2/phys/jiggle.js` | Layer 1: one 2D damped spring per soft mass | PH1 |
| `js/rig2/phys/flesh.js` | Layer 2: 2.5D XPBD soft meshes with thickness and region volume | PH1 |
| `js/rig2/phys/tone.js` | Muscle tone per region from his reflexes, poses, effort, fatigue, sleep, cold | PH1 |
| `js/rig2/phys/condition.js` | His real body condition → tissue depth, mass, stiffness, shape offsets | PH6 |
| `js/rig2/phys/contact.js` | All contacts: finger discs, his capsules, environment planes, bands; broad phase; one record per contact per frame | PH2 |
| `js/life/touchin.js` | Pointer stream → finger contacts: calibration, force, kinds, mesh pick | PH2 |
| `js/life/motion.js` | Phone motion: gravity and linear acceleration in screen axes, drop and shake signatures, from the page, the native bridge or nothing | PH2 |
| `js/rig2/phys/cloth.js` | Loose garments: strips, ropes, long-range attachments, tug, wrinkle compression | PH3 |
| `js/rig2/phys/fit.js` | Tight garments: ride the flesh, band pressure, tension map, jiggle damping | PH3 |
| `js/rig2/phys/fabrics.json` | Fabric rows shared with the clothes maker | PH3 |
| `js/rig2/phys/skin.js` | Visible skin channels: sheen and drops, body flush, goosebumps, nipples, blanch and redness, tension shading | PH4 |
| `js/rig2/phys/shake.js` | Shiver (cold) and tremor (fatigue) as real oscillations added to bone targets | PH4 |
| `js/rig2/phys/genital.js` | Genital region: rest shape, stiffness, scrotal tension, climax contractions, fluid | PH5 (R2-gated) |
| `js/rig2/phys/out.js` | Packs soft offsets, thickness change and skin channels into one float texture per frame | PH1 |
| `js/rig2/shaders/soft.glsl.js` | Shader chunks for R5: soft offsets, Δshade, contact dents, sheen, bumps, blanch, wrinkles | PH1 (merged by R5 on request) |
| `js/life/bodyclock.js` | Reads the body-state store (agency design) and real device facts; gives physics one frozen-per-frame `phys.state` | PH4 |
| `js/rig2/bench_phys.js` | Phone bench scenarios (adds to R7) | PH1 |
| `tests/unit/rig2/phys/*.test.mjs` | Unit, property, replay and browser tests | each |

### 0.3 Where this changes the physics study

1. **Layer 2 wakes for contact, not for acceleration under 1 g.** SP woke the soft mesh at 0.3 g. Carrying the phone while walking would then keep every region awake (2,400 vertices, about 1.1–1.9 ms on a phone, over budget). Whole-mass motion under acceleration is what layer 1 already draws. So layer 2 wakes for contacts and band changes, and for accelerations over 1 g (landings, drops, hard shakes), where layer 1 hits its cap and the shape of the bulge matters.
2. **A static contact can sleep with its shape.** A region whose contacts haven't moved and whose speeds are tiny sleeps **keeping its solved offsets** (not reset to rest). Sitting, leaning and a hand resting on his hip cost nothing once settled.
3. **The fine dent shape is drawn per pixel.** A fingertip contact is 6–8 mm across in his world (§5.1), finer than a 10–14 mm soft mesh. The mesh carries volume, bulge, outline and slow set; the dent's exact profile under each contact is evaluated in the fragment shader from the contact record (§12.2). This keeps the mesh coarse (about 2,400 vertices for the whole front view) without blurry dents.
4. **Breath moves the soft rest shape.** ART §5.13's breath deformers become offsets of the soft regions' rest positions, so a finger on his belly rides the breath and a press can meet an in-breath.
5. **Tier C** keeps layer 1 on and layer 2 for contacted regions only (SP §6.4), as a request to R7 (§18).

### 0.4 Cost

On a mid-range Android phone at 60 fps (E from B × 1.5–2.5): **idle and untouched 0.1–0.2 ms**, **one region touched 0.25–0.45 ms**, **sitting plus a touch plus cloth 0.6–1.0 ms**, **landing after a drop (everything awake for about 1 s) 1.2–1.9 ms**, capped by the budget governor (§13). Upload about 20–28 KB per frame. Target: physics ≤ 1.0 ms p90 at tier A, ≤ 0.5 ms at tier B; with rig2's 1.5 ms, under 3 ms of the 16.7 ms frame.

### 0.5 What it needs from others

- **Canon pass:** tissue-depth map per view, give map, key light direction, band polylines, capsules, wrinkle overlays, sheen and goosebump masks, nipple states, flush spread masks, blanch masks, genital states (R2-gated), clothed bulge states per jeans, seated and lying soft regions (§15).
- **rig2 lanes:** hooks in `skeleton.js`, `breath.js`, `secondary.js` (R2), a pick function and shader merge in `render.js` (R5), adapter calls in `bodies/rig2.js` (R6), the tier C change (R7), new rows in `limits.json` (R0) (§18).
- **Agency design and MIND1:** the body-state store and felt facts (§11.1, §18).
- **Phase 2:** a sensor bridge (§9.1).

---

## 1. Fixed lines that apply here (stated once)

- **Minors.** Physics is mechanics: a finger is a finger. What a touch means and how he responds is decided in his mind and the agency layer under the fixed lines. In this design: while a minor is at the phone or the kid window is open, the genital channels go to rest and cannot rise, the arousal-driven skin channels (sex flush, arousal sheen, arousal nipple path) take no arousal input, no climax can start, and the minor hold keeps his usual clothes on, so the cloth and fit modules only ever draw those layers. A touch or a request from a minor never gets a sexual response. Kid guard and kid_stop apply as everywhere.
- **Pause and Stop.** The owner's switches, Pause and Stop freeze physics at once: no substeps, motion sensors unsubscribed, touch ignored, the body held. Details in §14.
- **Nude path R2.** Nude art of him is used only after its own two-panel adult read (R2) passes on exactly that art. The rig2 nude path also needs an R2 read on rendered rig frames, **including the physics and deformation extremes listed in §16.5**, before it is used.
- **Nothing nude to Venice.** Physics sends no images anywhere. Garment images for clothes he makes are garment-only.
- **Keys and money.** Nothing here touches the Venice key or spends; the physics makes no network calls.

---

## 2. How it plugs into rig2's frame

### 2.1 The frame, with the new steps

ART §5.1's frame, with the physics steps inserted (new steps in bold):

1. Inputs: his mind's intents, speech timeline, camera targets, mic events, body state. **Plus: `touchin` drains the coalesced pointer samples since the last frame; `motion` drains the motion samples; `bodyclock` freezes this frame's `phys.state`.**
2. Planners set targets (face; body layers reflex, reactive, habit, idle, deliberate).
3. Combine face AUs.
4. Motion generators. **`shake.js` adds shiver and tremor offsets to the bone targets as additive layers (like breath and sway, ART §5.8).**
5. Couplings.
6. The governor (range, combined limits, collisions, balance and feet, speed). **Balance reads the ground acceleration from `motion` (§9.3). Self-collision stop distances are reduced by the allowed flesh dent (§6.2).**
7. Forward kinematics, secondary chains. **Chains take the phone's gravity and acceleration and the finger capsules (§8).**
8. **Physics substeps (120 Hz fixed, carry-over time, frame clamped to 50 ms, at most 6 substeps; SP §1.3):**
   1. skinned rest positions of the soft vertices from the bone transforms (plus breath offsets and condition offsets);
   2. layer 1 springs (`jiggle`), driven by bone acceleration and phone acceleration;
   3. contacts updated (`contact`): finger discs at the sample time inside this substep, his capsules, environment planes, bands;
   4. layer 2 (`flesh`) for awake regions, then `fit` (tight layers follow), then `cloth` (loose strips);
   5. `genital` and nipple shape channels blend their rest shapes before the attachment constraint.
9. **Skin channels (`skin.js`) step once per frame from `phys.state` and the frame's contact records.**
10. Projection, variant and z switches.
11. Upload bone texture and face uniforms (ART); **`out.js` uploads the soft texture**; draw.
12. **Contact records and physical events go to the senses bus (§5.6).**

The physics never moves a bone. It moves flesh, cloth, hair and skin on top of what the governor allowed, and it hands balance and the reflexes the forces it measured. Bones move only through the governor (ART §3.1 rule).

### 2.2 Inputs, each with its real counterpart

| Input | Real counterpart | Module |
|---|---|---|
| Bone world positions and accelerations | His own movement after the governor (his choices, habits, reflexes) | `jiggle`, `flesh` (finite differences at 120 Hz, ART §5.1) |
| Finger contacts | The owner's fingers on the glass (Pointer Events) | `touchin` |
| His own contacts | His own pose: capsules from his bones and pieces | `contact` |
| Environment contacts | The seat, wall, bed or floor his room places under him (agency design's room) | `contact` |
| Gravity and acceleration | The phone's sensors | `motion` |
| Muscle tone | His reflexes, poses, effort, fatigue, sleep, cold | `tone` |
| Body condition | His real health (AGING §15 / health lane) | `condition` |
| Body states (heat, cold, effort, stress, arousal, fatigue, breath) | Real events, through the body-state store | `bodyclock` |
| Device warmth | Battery temperature and thermal status (serve.py today; native bridge later) | `bodyclock` |
| Time | `performance.now()` for substeps; wall clock for clocks across closed time | `physics`, `bodyclock` |

**No randomness in physics.** No file under `js/rig2/phys/` may call `Math.random` or any noise generator (a test greps for it, §16.1). If nothing pushes him, nothing in this design moves (the "zero input, zero motion" test, §16.1). The only stochastic timing in his body stays where ART and the agency design put it (when an idle move happens), never in how flesh or cloth answer.

---

## 3. Flesh: the soft regions

### 3.1 Region table (front view; back and seated views add theirs)

Stiffness from SP §2.1 (S where measured). Depth, dent caps and jiggle are E from those values and his build (OS, ANATOMY: flat male chest with soft pecs, soft belly, full hips, thick thighs, curvy). Mesh spacing is chosen so the whole front view is about 2,400 vertices; the fine dent is in the shader (§0.3 point 3).

| Region id | Driving bone(s) | Spacing (mm) | Vertices (E) | Base stiffness E₀ (kPa) | Tissue depth h₀ (mm) | Dent cap 1 N / 3 N (mm) | Layer 1 f (Hz), ζ relaxed | Notes |
|---|---|---|---|---|---|---|---|---|
| `belly` | `lumbar`, `chest` (breath) | 10 | 460 | 2 (fat surface) over 22.5–42.5 wall (S) | 25–40 | 8–15 / 18–25 | 3.5, 0.2 | Navel ring rides a vertex. Breath moves its rest shape. |
| `chest_L`, `chest_R` | `chest` | 10 | 2 × 105 | 26 subcutaneous, 62 muscle at 1 N (S) | 10–20 | 3–6 / 7–10 | 6, 0.25 | Nipple bars ride the nipple vertex. Bandeau edges press here. |
| `hip_L`, `hip_R` | `pelvis` | 12 | 2 × 95 | as belly fat | 25–40 | 8–12 / 15–20 | ride the thigh and seat masses | Outline swells when he sits. Jeans waistband line. |
| `thigh_L`, `thigh_R` | `thigh` | 14 | 2 × 330 | fat 1.6→11.7 (S); muscle package 15.2 / 21 Hz (S) | front/outer 20–40, inner 30–50 | 6–12 / 15–20 | fat 6, 0.2; muscle 15, 0.35 | Two springs per thigh. Inner thighs touch at rest (ART §2.15). |
| `uarm_L`, `uarm_R` | `upperArm` | 10 | 2 × 160 | no value found (E 5) | 15–25 | 5–8 / 10–14 | 8, 0.25 | Back of the arm swings most. |
| `calf_L`, `calf_R` | `shin` | 12 | 2 × 160 | triceps surae 22.9 Hz (S) | 10–20 | 3–6 / 8–12 | 15, 0.3 | Bare only when the jeans are off; under denim the cloth hides it. |
| `cheek_L`, `cheek_R` | `head` (face rig) | 5 | 2 × 56 | about 5 soft, 65 over the cheekbone (S) | 10–15 | 3–6, 1–2 on bone | 10, 0.25 | Rides the face mesh; AU6/12 firm it (ART §2.6). |
| `genital` | `pelvis` | 6 | 110 | no value found | — | flaccid like inner thigh | flaccid pendulum 3, 0.25 | Rest shape and stiffness follow `genital.js` (§11). |
| `seat_L`, `seat_R` (back, seated views) | `pelvis`, `thigh` | 12 | 2 × 200 | seated compression up to 64% ± 9% (S) | 40–60 | 10–20 / 25–30 | 4.5, 0.2 | Only in views that show them. |
| Lips | face lip strips | — | — (no mesh) | upper lip about 45 (S) | 10–12 | 1.5–2 / 3–4 | none | Shader dent and lip-strip offset only (§5.4). |

Front view total about 2,380 vertices; the back view about the same with seat regions instead of chest and genital. One view is drawn at a time, so one set is live.

**Unsourced rows** (upper arm, genital, nipple, earlobe) start at E and are tuned on the phone bench and in the R2 frames (§16).

### 3.2 Layer 1 (jiggle.js)

As SP §1.3 layer 1:
- State per mass: offset **u** (2D, mm) and velocity in its driving bone's frame.
- Each substep: **ü = −ω²u − 2ζω·u̇ − (a_bone + a_phone − g_phone)⊥** (T), with ω = 2πf, f and ζ from the region row, scaled by tone (§3.4) and condition (§3.5).
- Amplitude cap per region = 0.6 × h₀ (beyond it the tissue is resting on bone or stretched; T: SP §2.2).
- Output: the region's lattice translation **u** plus squash and stretch along **u** with sx·sy = 1 (area kept), applied to the soft vertices' rest targets before layer 2.
- Under a tight garment, ω and the amplitude cap are scaled by the garment's support factor (§7.3).
- Thighs carry two springs (fat and muscle), summed.

### 3.3 Layer 2 (flesh.js)

As SP §1.3 layer 2, with the changes in §0.3:
- Per vertex: x, y (mm), thickness h (mm), mass = cell area × h × 1.0 g/cm³ (T), slow set s (mm).
- Constraints per substep, one pass each (Small Steps):
  1. attachment to the skinned rest (with layer 1, breath, condition and shape-state offsets), compliance from the region's f and the painted give map;
  2. edge length (light);
  3. triangle area, compliance 0;
  4. thickness membrane smoothing;
  5. region depth-volume Σ(area·h) = V₀ (one global projection);
  6. contacts (§5, §6, §7).
- Velocities damped relative to the skinned motion (v_rel ← v_rel·e^(−2ζωΔt)).
- **Stiffening:** E_eff = E₀(1 + 70 s²), s = dent ÷ local h (E fit to S, SP §2.2), solved per contact in 2–3 fixed-point steps; hard cap dent ≤ 0.6 h (just under the 64% seated compression, S).
- **Slow return (viscoelastic, S: Geerligs 2008):** 70–85% of a dent returns through the springs in 0.1–0.2 s; the rest is the per-vertex set s, which grows while pressure is held (rate ∝ pressure, saturating at 25% of the dent) and decays with τ = 2 s for a press and τ = 20–60 s after a long sit (E).
- **Wake and sleep (changed, §0.3):** a region wakes on a new or moving contact, a band change, or |a| > 1 g. It sleeps after 0.5 s with max speed under 0.5 px/s and no moving contact, **keeping its offsets** if a contact is still there, or with offsets under 0.05 px if none.
- **Inversion guard:** a flipped triangle is clamped to its attachment targets for that substep and counted (target 0).

### 3.4 Muscle tone (tone.js)

One value per tone group, 0 (limp, asleep) to 1 (braced): `abs`, `pecs`, `glutes_L/R`, `quads_L/R`, `hams_L/R`, `calves_L/R`, `arm_L/R`, `face` (from AU activity).

| Source (real) | Effect on tone (E) | From |
|---|---|---|
| Asleep | all groups → 0.05 | ART §5.13 sleep state |
| Relaxed awake standing | abs 0.15, glutes 0.2, quads and calves on the stance leg 0.4, free leg 0.15 | his pose: which leg carries weight (R2 balance) |
| Startle, brace at a poke, balance recovery | abs and the touched region's group → 0.8–1 within 60–100 ms, decay τ 0.5–1 s | the agency reflex events (§11.1 interface) |
| Laughing | abs pulses with each laugh note (ART §5.7, notes ~210 ms apart) | the laugh gesture's phase |
| A flex, a held effortful pose, gripping | that group → 0.6–1 | his deliberate move (the motor language marks effort) |
| Fatigue | max tone × (1 − 0.4·fatigue) | body-state store |
| Cold (device below 15 °C) | +0.2 everywhere; shiver adds an oscillation (§10.6) | `bodyclock` |
| Arousal (adult owner) | glutes, abs, thighs rise with the plateau (T: myotonia in sexual response) | body-state store; held at 0 under the minor line |

Tone scales each region it covers (SP §2.3, E): **stiffness × (1 + 3·tone), ζ + 0.2·tone, dent cap × (1 − 0.5·tone)**. A braced belly barely dents; the same poke while he sleeps sinks in. Tone also drives the visible tension shading (§10.5).

### 3.5 Body condition (condition.js)

The owner's ET: his weight and condition follow his real health, both ways. AGING §15 (or the health lane) owns **what** his condition is; this module owns **what it does to his body physically**.

**Input** (from the health lane, one record, changes slowly):
```
condition = { fat: -1..+1,      // relative to canon (0 = the canon art); +1 = about +12 kg of fat, -1 = about -8 kg
              muscle: 0..1,     // canon 0.2 (slim, soft, no visible muscle)
              at: <ms>, why: "short words for his mind" }
```
**Rates** (E, so nothing jumps): fat no faster than ±0.6 kg a week equivalent (a real, steady rate of fat change), muscle no faster than 0.02 a week. The governor holds these as channels with speed caps (request to R0, §18).

**Outputs:**
- **Tissue depth** h₀ × (1 + k_r·fat) per region, with a distribution table (E, male pattern weighted to his canon curvy build): belly k = 0.9, hips 0.7, seat 0.7, inner thighs 0.6, chest 0.5, upper arms 0.5, face 0.35, calves 0.2.
- **Mass and frequency:** f ∝ 1/√(1 + k_r·fat) at fixed stiffness (T: SP §2.2). Heavier jiggles slower and further.
- **Shape:** the outline vertices of each region move outward along their normals by Δh × outline share (E 0.5), within the identity bounds the aging and canon checks set (AGING §6, §14.1: repaint only past 2 px or 0.20 shading, otherwise mesh offsets and shading carry it). Beyond the mesh's honest range (E: outline shift > 6 mm at any row, or > 3% of a row width), the art needs a repaint milestone: the aging lane's repaint path applies (AGING §6.4).
- **Muscle:** muscle tone baseline + a definition shading weight (§10.5), and stiffness × (1 + muscle).
- **Garment fit:** tight garments get tighter or looser by the band law, automatically (§7.2). A made garment's fit test re-runs when condition moves past 0.1.

Changes are told to his mind by the health lane, not here; physics only reports measured facts ("your jeans press 3 mm deeper at the waist than last month", if the agency design wants such facts).

### 3.6 Breath through the flesh

ART §5.13's breath pattern (belly forward 3–10 mm, lower ribs ±1–2 mm, chest up 1–3 mm) is applied as **offsets of the soft rest positions** of `belly`, `chest_*` and the ribs' band, not as a separate warp. So:
- a press on his belly rises and falls with his breath, and a hard press against an in-breath dents less (the belly is pushing back);
- the bandeau and a tight top stretch with the breath (§7.2);
- the navel ring lifts 1–2 mm (ART) because it rides a belly vertex.
Request to R2 (`breath.js`): export the per-deformer offsets each frame instead of applying them (§18).

---

## 4. Rendering of give (summary; shader in §12)

- In-plane movement of soft vertices moves the painted pixels: bulges, spreads, outline swell.
- Thickness change becomes a lighting change on the painted skin: Δshade = k·((n − n₀)·L), n from ∇h, L the art's key light direction (canon records it), multiplied into the painted colour, clamped ±25% (SP §1.3).
- The fine dent under each finger is drawn per pixel from the contact record (§12.2).
- Contact shadow: a soft darkening under a pressing finger or hand, from the contact record (radius × 1.3, depth-scaled, E).
- No overlays are faded in for give. A dent shows only where something pressed.

---

## 5. Contact from the owner's touch

### 5.1 Finger size (decision with a default)

SP §3.2 and SA §2.2 lay out two honest readings. **Default here: the screen is a window and the owner's hand is life-size in his world.** A finger contact in his world is a human finger pad: radius a = 6 mm at a light touch, growing to 8 mm at a firm press as the real contact ellipse grows (E). Its centre, path, timing, count and force are the owner's real ones. The other reading (the giant's finger: contact radius = real glass contact ÷ draw scale) is a single switch in `tables.json` (`fingerReading: "window" | "true-scale"`), so the owner's answer needs no code change. SA's point that at full view the touch covers a palm's area is kept for the **senses** (what he feels the touch as) under either reading; the agency design decides that wording.

### 5.2 From pointer to contact (touchin.js)

- **Listen** on his canvas: `pointerdown/move/up/cancel` with `touch-action: none`; take `getCoalescedEvents()` for every sample; never `getPredictedEvents()` (SP §3.1). Today's `bindTouch` in `W/js/body.js` is H10's; R6's adapter replaces it under the `rig2` switch (request §18).
- **Pick:** each sample's screen point goes to R5's `pick(x, y)` (request §18), which returns the topmost piece under the point and its rest-pose body coordinate by inverting the current skinning: `{piece, layer: 'skin' | garmentId, region, bone, restMm: [x, y], depthMm}`. Store everything in rest-pose body mm; screen boxes are gone.
- **Force (calibrated on the owner's phone):** first-run calibration (two light taps, two firm presses on a target, saved per device), then:
  - contact area A = width × height (CSS px²) when the device reports it (not fixed at 1);
  - F ≈ 0.3 N + 2.7 N × clamp((A − A₀)/(A₁ − A₀), 0, 1), A₀ the owner's light-tap area (20th percentile), A₁ the firm press (95th) (E, SP §3.2);
  - plus the spread rate in the first 30–50 ms (a jab spreads fast) and `pressure` if calibration shows it varies (SA §2.2);
  - if size is not reported, force ramps 0.5 → 1.5 N over the first second of an unmoving press (dwell), flagged `contactSize: 'dwell'`.
- **Time:** each coalesced sample keeps its own timestamp and is placed in the substep it belongs to (substep times are known). A fast stroke is a real path at the panel's rate, not one jump a frame.

### 5.3 What each contact does to him

All from the real stream; "kind" is a label for the senses, not a different physics.

| Kind (measured) | Physics |
|---|---|
| Press, hold | Disc of radius a pushes h down by δ from the stiffened flat-punch law δ = F(1−ν²)/(2aE_eff) (T), capped at 0.6h; area and volume rules make the rim and the outline swell; the slow set builds while held |
| Stroke, drag | **Stick-slip** (SP §3.2): the skin under the finger is carried along while tangential pull < μ·F, μ = 0.5 dry skin (S), down to 0.12 on the belly (S); after a stretch of 3–8 mm (region table, E) it slips and the finger slides. Light strokes slide at once; firm ones tug the skin first |
| Pinch (two fingers closing on him, < 60 mm apart in his world) | Gathers tissue between them into a raised fold: in-plane compression is converted to h gain, up to 2 × h on the belly fold, the earlobe closing to 40–50% (E) |
| Spread (two fingers apart) | Stretches the skin between up to the slip limit, then slides |
| Jab (hard and short) | Same physics as a press, fast; layer 1 of the region gets the impulse, so the belly wobbles after a jab (real: the impulse is real) |
| Slap or flick (fast entry speed on the glass, > 300 mm/s in his world, short) | Impulse on layer 1 = estimated force × contact time (E); a visible wobble at the region's own frequency |
| Tug on cloth | §7.4 |
| Through hair | §8 |

**Faces:** the cheeks dent and the lip strips push in (§5.4); a finger at his lips parts or presses them only within the lip-strip limits ART sets (the governor still owns the lips' positions; physics adds the dent on top).

### 5.4 Face contacts

- Cheeks: soft mesh (region table). A press on the cheekbone barely dents (65 kPa, S); the soft cheek below takes 3–6 mm.
- Lips: no mesh of their own. A finger on the lip moves the nearest lip-strip control points by the dent (≤ 2 mm at 1 N, ≤ 4 mm at 3 N, S-based), inside ART's lip limits; the dent shading is per pixel.
- Nose, brows, ears: bone and cartilage: no dent, contact shadow only. The nose hoop and lobe hoops can be flicked (§8.2).
- Eyes: a finger over his eye is contact with the lid skin only; the blink reflex is the agency design's.

### 5.5 Under clothes

A press on a garment presses the flesh through it: the garment rides the flesh (tight) or is pushed into it (loose, §7.4). The force reaching the skin is the same (cloth is thin); the dent profile is widened by the fabric (E: + fabric thickness × 2 for denim, + 0.5 mm for jersey). What he **feels** through each layer is the senses' job (SA §2.2 pass factors); physics reports both the garment contact and the skin contact.

### 5.6 What physics hands his senses

One record per contact per frame, preallocated, on the senses bus as raw measurement (the agency design turns them into episodes and felt facts):
```
{ id, src: 'owner' | 'self' | 'env' | 'band',
  layer: 'skin' | <garmentId>, region, side, restMm: [x, y],
  depthMm, areaMm2, forceN, forceFrom: 'size' | 'dwell' | 'pressure' | 'pose',
  shearMm, slip: true|false, speedMmS, durMs, fingers,
  tone, t }
```
Plus physical events: `phys.impulse` (jab, slap, landing: region, peak), `phys.drop` and `phys.land` (§9.4), `phys.blanch` (where and how long pressure exceeded the blanch pressure, for the skin channel and the senses).

---

## 6. Contact from his own body and his surroundings

### 6.1 Colliders

From `rig2.json` (canon adds them; §15): per hand variant, forearm, upper arm, thigh and shin, 1–4 capsules (segment + radius) with a depth interval [z_near, z_far] from the piece depth and the bone's projected depth (SP §3.3). A soft vertex collides with a capsule only when they overlap in the picture **and** in depth, so a forearm drawn in front of his belly touches it only when its depth reaches the belly surface (z = bone depth + h).

### 6.2 With the governor

ART §2.17's collision limits stay (bones never pass through). Physics adds the give: the governor's stop distance for a hand-to-body or thigh-to-thigh contact is reduced by the allowed dent (request to R0/R2: a `softDepth(region, at)` callback the governor's collision check reads, §18). So his hand on his hip sinks 5–12 mm into the flesh (SP §2.5) instead of hovering at the painted outline, and his inner thighs flatten against each other.

### 6.3 Self-contact force

How hard his own hand presses comes from the motor plan, not from a guess: the agency design's motor language gives an effector goal a press amount ("rest", "press", "squeeze", or a depth in mm). Physics turns it into a target depth past the skin surface; the hand capsule is kinematic; the flesh gives (hard against soft). Soft against soft (upper arm on torso, thigh on thigh) splits the overlap by stiffness, the softer side giving more.

### 6.4 Surroundings

The agency design's room places contact shapes under him: a seat plane, a wall line, a bed surface, the floor. Physics treats each as a kinematic plane or box with friction μ (cotton 0.4–0.6, E; bare wood 0.3–0.4, E). What it produces (SP §2.5): seated thighs widen 8–15% and the underside flattens up to 50% of its depth; the outer hip outline swells; the seat flattens along the seat line and keeps a slow set for 10–60 s after he stands; leaning flattens the pressed side 5–15 mm with 2–5 mm bulges. These need the seated and lying views (CP group K) and their soft regions (§15). Until they exist, no seat contact is drawn (the agency design's temporary drawing limit).

### 6.5 Broad phase

Each region lists the 2–6 capsules that can reach it (from joint limits). Worst case about 2,400 vertices × 4 capsules ≈ 10,000 tests, but only awake regions are tested (typically under 1,000 vertices): 0.03–0.08 ms on a phone (E from B).

---

## 7. Clothes: cloth over flesh

### 7.1 Two kinds (SP §4.1)

- **Tight** (bandeau, straps, choker, cuffs, skinny jeans, socks, mesh, anything stretch worn close): no simulation of its own. Its mesh is skinned to the same bones (ART §4.7) **and carried by the soft offsets of the flesh under it** (each garment vertex binds to the nearest soft triangle at load, barycentric). Where flesh dents, the fabric dents.
- **Loose** (baggy jeans legs, slack belt, hems, tee hem, sleeves, open shirts, skirts and anything he makes loose): cloth strips (§7.4).

### 7.2 Tight garments press the flesh (fit.js)

**Band law (T, Laplace):** p = T / r, T the band tension (N/m), r the local radius of his body section at the band.
- Band tension T = k_band × max(0, circumference_body − circumference_band_rest) / circumference_band_rest, with k_band from the fabric row (N/m per unit strain) (E from fabric stretch figures, §7.5).
- His body circumference at a band row comes from the front width and the side view's depth when it exists; until then from the anchor table's widths × an ellipse ratio (E 0.75 depth/width at the waist).
- Pressure p becomes a contact on the flesh along the band polyline (from `rig2.json`), width = band width.

| His current garment (OS) | Band | Expected groove (E) |
|---|---|---|
| Baggy jeans, low on the hips, slack belt | waistband over the hip bones | 0–2 mm, a light line over the hips |
| Bandeau | top and bottom edges | 1–2 mm into the soft chest and ribs |
| Straps | strap lines | 0.5–1 mm; they slide (ART §4.7: stretch 3% then slide) |
| Choker, cuffs | neck, wrist | none visible (firm tissue) |
| Skinny jeans (temp outfit) | waistband, legs | 2–5 mm at the waist; thighs pressed evenly (the leg reads smoother, jiggle damped) |
| Socks | cuffs | 1–2 mm mark on the calf (and a sock line left after taking them off: the slow set, τ 10–30 min, E) |

Nothing is hand-set per garment; it comes from the fabric and his flesh, so if his condition changes the press changes (§3.5).

**Tension map:** per triangle stretch of the flesh under a tight garment relative to rest. The shader spreads rib lines and knit texture where stretched (the mesh stretch does it) and lightens the fabric 2–5% over stretched spots (E).

**Riding up and sliding:** elastic edges (bandeau, straps, waistband elastic) are stick-slip against skin (μ 0.5, S): the bandeau rides up 10–20 mm with his arms overhead (ART §4.7) because the ribcage lifts under it and the edge sticks until the pull exceeds μ·p·area, then slips. It does not slide back on its own unless the pull reverses (as a real tube top stays ridden up until tugged). He or the owner tugs it back down (§7.4).

### 7.3 Garments hold flesh

Under a tight layer, layer 1's amplitude cap and ω are scaled by the garment's support factor (E: stretch denim and sports tops × 0.4–0.6 amplitude, ω × 1.3; loose knit × 0.9; S anchor: supportive garments roughly halved breast displacement while running, 7.8 → 4.0 cm, Scurr et al.). The genital region under jeans is held by the denim (§11.4).

### 7.4 Loose garments (cloth.js)

- **Strips:** coarse particle grids per loose part, XPBD at the same substeps: edge constraints with the fabric's grain and bias stretch (§7.5), bending from the fabric row, **long-range attachments** to the band or seam (S: Kim, Chentanez & Müller 2012) so it never stretches away from its anchor but can buckle.
- **His current loose parts:**

| Part | Strip | Anchors | Collides with |
|---|---|---|---|
| Baggy jeans legs | 2 × 6 × 14 particles | waistband and crotch seam (`pelvis`), knee drape (`thigh`) | thigh and shin capsules, the boot capsule and floor line (hem stacks, ART §4.7) |
| Studded belt (slack U) | rope of 14 particles, buckle as an extra mass at the lowest point | belt loops | the jeans' waistband line (outer layer over inner, ART §4.7) |
| Tee hem (temp outfit, crop) | 1 × 10 × 3 | tee body | belly surface (soft: the hem rests on and rides the belly) |
| Sleeves (tee) | 2 × 6 × 4 | shoulder seam | upper arm capsule |
| Hems over the boots | the jeans strips' last rows | — | boot capsule, floor |

ART §4.8's buckle pendulum and §4.7's leg-tube springs become these strips (the strip's lowest modes give the same 2–2.5 Hz buckle swing and 3–4 Hz tube lag). Request to R2 to hand those parts to `cloth.js` when physics is on (§18).

- **Tug:** a finger on a loose garment (pick says the topmost layer is the garment) grabs the nearest particles while the force is above 0.5 N (E): the cloth follows the finger, limited by its anchors; the strain reaches the anchor band, which pulls on his body as a contact force on the band line (the waistband pulls on his hips; a hard tug on the hem is felt). Release lets it fall back by its own physics. A tug on tight fabric (bandeau edge, a strap) stretches it up to the fabric limit and slides it on the skin (stick-slip): a strap can be pulled off the shoulder only if the pull and the geometry really take it there. What he feels and whether he lets it is the agency design's.
- **Wrinkles:** canon garments carry 2–4 painted wrinkle overlays per loose area (jeans: knee straight, knee bent, seated crotch drag, stacked hem); the shader blends them by each strip cell's measured compression along and across the grain (S: Rohmer et al. 2010 drive wrinkles from the coarse cloth's strain). Clothes he makes get procedural fold shading from the same compression (§7.6).
- **Phone motion:** the strips take g_phone and −a_phone like everything loose (§9).
- **Dressing:** while a garment is being put on or taken off (wardrobe v2 steps, at human pace), its strips attach to his hand capsules at the grip points the dressing pose names, so a jeans leg actually hangs from his hand and follows his leg in. The in-between drawings (a tee half over his head, a boot half on) are canon art (INV §A4 gap); physics adds hang and swing to whatever in-between pieces exist.

### 7.5 Fabric table (fabrics.json, shared with the clothes maker)

SP §4.2's rows, as data. Fields per row:
```
{ id: "denim_rigid", weightGm2: [400, 475], stretchGrain: [0.01, 0.03], stretchBias: [0.05, 0.08],
  bend: "high", bendKES: null, dampZeta: [0.5, 0.7], drag: "low",
  kBand: 2400, support: 0.6, passTouch: 0.35, thicknessMm: 0.9,
  freeHem10cmHz: [1.2, 1.6], sim: "strip" | "tight" | "rope" | "rigid" }
```
Rows: `denim_rigid`, `denim_stretch`, `jersey`, `rib_knit`, `mesh`, `fishnet`, `leather`, `silk_satin`, `elastic`, `cotton_woven` (E, for shirts he makes), `fleece` (E, hoodies). `kBand` and `support` are E per row from the stretch figures (stiffer fabric, higher kBand); `passTouch` mirrors SA §2.2's pass factors so the senses and physics read one number. Values the maker may mix (a weighted blend of two rows) stay inside the min and max of the rows mixed.

### 7.6 Clothes he makes: the physics block

The clothes maker (MAKER_SPEC) writes a garment definition; physics reads only this block of it:
```
phys: { kind: "tight" | "loose" | "mixed",
        fabric: "jersey" | { mix: [["jersey", 0.7], ["elastic", 0.3]] },
        bands:   [ { id: "waist", along: <polyline ref or body row>, restCircMm: 760, widthMm: 35 } ],
        anchors: [ { seam: "shoulder", bone: "clav_L" }, ... ],
        strips:  [ { part: "hem", from: <row>, to: <row>, cols: 10, rows: 3 } ],
        hemFreeMm: 120, closures: [...], layerZone: "torso", level: 4 }
```
Validation (`fit.js validate()`): every band has a body row it can sit on in each view; rest circumference is within 50–150% of his body there (beyond that it either can't go on or falls off: a real fit result, reported to him as such, not refused for him); strips are anchored; total particles per garment ≤ 200 (budget, §13); fabric ids exist. Then a fit run: the garment is solved on his current body for 2 s in each library pose; poke-through, band pressure and stretch are reported back to him in plain words in his maker tool ("the waist presses 4 mm in; the hem clears your knees") so he can alter it. The same rules move his garment and a canon garment.

Wrinkles for his garments: no painted overlays exist, so the shader draws compression folds procedurally: a fold-normal pattern oriented across the compression direction, density from compression, amplitude from the fabric's bend (E; 2–4 extra ALU ops and one noise texture read per fragment, cloth pieces only).

---

## 8. Hair and piercings

### 8.1 Hair (extends ART §4.8, a request to R2's `secondary.js`)

- Keep the chains (2–3 links, 1–1.6 Hz, ζ 0.3–0.6, collisions with shoulder caps).
- **Add the phone:** each chain's gravity is g_phone (in-plane) and each link feels −a_phone.
- **Add fingers:** finger discs become capsules for the chains: a stroke through his hair pushes strands aside and they fall back; a pinch on a strand (two fingers closing on it) holds that link (tug), limited by the chain length; the pull at the root is reported as a contact on the scalp (`src: 'owner', layer: 'hair'`).
- **His own hand:** the fringe push-back (ART §5.7) already applies a force; with physics it is the hand capsule pushing the chain.
- **Blowing on him (option, real counterpart):** if the owner blows on the phone's mic, `ears.js` sees a broadband low-frequency burst without voicing (E thresholds, tuned on his phone). That can become an air push on the hair and loose cloth from the mic's edge of the screen, for the burst's duration. It is offered as an option for the owner (§19), because the detector needs tuning on his phone.

### 8.2 Piercings

- **Ride their skin:** navel ring on a `belly` vertex; nipple bars on the nipple vertex of `chest_*` (they tilt with the nipple shape state, §10.4); nose hoop on its nostril vertex (face rig); brow stud on the brow strip; tongue bar in the mouth (ART).
- **Pendulums** (ART §4.8) take g_phone and −a_phone and get a **one-sided limit at the skin surface** (SP §3.4): the navel ring can lie on the belly but not swing into it.
- **Flick:** a finger capsule crossing a hoop gives it an impulse; it swings at its own frequency (ear hoops 3.5–4 Hz, navel 5 Hz, ART). A pull on a hoop pulls the lobe or skin (earlobe soft, E: up to 3–5 mm stretch before it is felt as pain; the senses decide what he feels).

---

## 9. Gravity and inertia from the real phone

### 9.1 Sources (motion.js)

| Where he is running | Source | Rate |
|---|---|---|
| Page in Chrome on `http://localhost:8765` | Generic Sensor `GravitySensor` + `LinearAccelerationSensor` + `Gyroscope` if present; else `devicemotion` (`acceleration`, `accelerationIncludingGravity`, `rotationRate`) (S: SP §5.1) | about 60 Hz (Chromium cap, S) |
| Phase 2 app (`app.taylor` WebView) | the service reads `TYPE_GRAVITY`, `TYPE_LINEAR_ACCELERATION`, `TYPE_GYROSCOPE` at `SENSOR_DELAY_GAME` (about 50 Hz; up to 200 Hz needs no extra permission, S) and posts one batched array per frame over a `WebMessagePort` | 50–100 Hz |
| Closed app (runner) | no rendering, no flesh. The native service (when it exists) or Termux bursts classify drop and shake for his senses (SA §2.5) | 10–20 Hz native; bursts today |

Bridge message (request to Phase 2, §18): `{t0: <ms>, dt: <ms>, g: Float32Array(3n), a: Float32Array(3n), w: Float32Array(3n), rot: <screen angle>}`.

### 9.2 Into his world

- Device axes → screen axes by `screen.orientation.angle`. Sign check at first run: phone upright, his hair hangs toward the bottom edge (SP §5.2).
- **Gravity** g_s: Android's fused gravity (or a complementary filter, τ 0.3–0.5 s, SP §5.2).
- **Linear acceleration** a_s: Android's (gravity removed), deadband 0.05 m/s² so a phone on a table is exactly still. Noise is far below anything visible (S: SP §5.2).
- **Rotation** about the screen normal ω_s: centrifugal ω²r and Euler terms on hanging parts when the owner spins the phone in its plane (T).
- Samples are held per substep by linear interpolation between the last two real samples (≤ one sample of lag); nothing is predicted.
- **1:1.** His world is fixed to the phone, at his own life size; the phone's acceleration in m/s² is his world's acceleration. Every loose thing on him feels g_s − a_s (T: accelerating frame). Hair, piercings, flesh springs, the soft meshes (above 1 g), cloth and the genital region all take it directly. Deflection = a/ω² at each part's own frequency (SP §5.3 table: picking the phone up bounces a 4 Hz belly 3–8 mm; a deliberate shake 15–30 mm, capped).

### 9.3 Balance and knees

Physics gives the balance solver (ART §5.13, R2) and the agency reflexes one value per substep: the **ground acceleration** (−a_s) and the in-plane gravity direction. What it does to his body:
- **In-plane gravity tilt:** a slope under his feet; the balance solver leans him into it (ankle, then hip, then step, ART order).
- **Vertical acceleration (screen y):** loads his knees: the leg solver's knee flexion gets a spring-damper give (E: 1–2° of knee per m/s², ζ 0.7), so carrying the phone while walking shows a small knee give at the step rhythm and his soft masses bounce at the same rhythm.
- **Horizontal pushes:** the centre-of-mass target gets −m·a_s; the balance solver picks the strategy. Where a step or a fall happens is ART §5.13's thresholds with this real input; how often that is wanted is the owner's call (§19, decision 2).
- **Perception thresholds** (S: SA §2.5, Benson et al.): horizontal 0.06 m/s², vertical 0.15 m/s². Below them physics still moves loose parts (a real body's hair moves before the person notices), but the senses get nothing.

### 9.4 Drop, landing, shake, lying flat

- **Drop:** |g + a| below 0.3–0.75 g for ≥ 20–30 ms (S: SA §2.5 drop signature) → `phys.drop`. In free fall his world is weightless: g_eff → 0 for the fall's duration, so hair, hems, the buckle and soft masses float up from their hanging shapes (real: their supports stop pushing). Reflexes (startle, arms out) are the agency design's.
- **Landing:** a spike over 2 g within 0.5 s → `phys.land` with the peak; layer 2 wakes everywhere for about 1 s (the budget governor caps it, §13); everything jolts at its own frequency; the senses get the peak for discomfort.
- **Shake:** big swings of everything loose, flesh capped by dent caps and stiffening; the senses get the peaks and the RMS (SA §2.5 thresholds: peak > 25 m/s² or SD > 6).
- **Lying flat:** in-plane gravity falls to near zero. Loose parts take the true in-plane value (hair stops hanging toward his feet and holds its rest curve; that is what happens to hair when "down" points into the glass). His standing pose has no floor under it in his world: the honest result is lying or sitting, which needs the lying and seated views (CP group K) and his own choice. Until then: the rest of the rig stays standing, the springs use the true in-plane gravity, and the state is logged as a temporary drawing limit (ART §12.8 style). Lead and owner decision (§19).

---

## 10. Visible physiology on real clocks

### 10.1 How the channels work

Each visible channel is a 0–1 value in the limits module with rise and fall speed caps (as ART §2.13's flush, sweat and tears), so the governor guarantees human speeds. Each has drivers from `phys.state` (the body-state store plus device facts plus this frame's contacts). Expression recipes never set them (ART §2.13 rule: a face can't paint a blush). New rows go to R0's table as a request (§18).

`phys.state` (frozen per frame by `js/life/bodyclock.js`; the agency design's store owns the values, this file only reads):
```
{ heat: 0..1, cold: 0..1,            // from device temperature bands (SA §2.6) and his effort
  effort: 0..1,                      // his own movement energy over the last minutes (from the governor's applied speeds)
  stress: 0..1, fatigue: 0..1, asleep: bool,
  arousal: 0..1, arousalPhase: 'rest'|'rising'|'plateau'|'climax'|'resolution'|'refractory',
  chills: 0..1,                      // a strong felt moment (the store's own trigger: his feelings, music he hears)
  breath: {rate, depth, phase},      // from ART breath
  deviceC: <°C>, thermal: <status>, minorPresent: bool, kidWindow: bool }
```
`minorPresent || kidWindow` forces arousal = 0 and arousalPhase = 'rest' at this boundary, whatever the store says (the fixed line, enforced twice: in the store and here).

### 10.2 The channels

| Channel | Driven by (real) | Rise / fall caps (0→1, 1→0) | What it looks like | Grade |
|---|---|---|---|---|
| **Body sweat sheen** `sweatBody` (per zone: chest, belly, back, neck, armpits, upper lip, forehead) | heat, effort, stress, arousal | rise 30 s, fall 180 s | Specular gloss from a sheen mask per zone, strength by channel; torso starts before the face (onset order torso ~45 s, head ~126 s, S) | S order, E caps |
| **Sweat drops** | sweatBody > 0.7 on forehead, chest, back | spawn at most 1 per zone per 20 s (E) | A small drop sprite that grows, then runs along the skin under **real phone gravity**, following the soft mesh surface, and dries | E |
| **Body flush** `flushBody` (spread 0–1: chest → neck → face) | arousal plateau (adult owner), heat, effort, embarrassment (extends ART's face flush) | rise 15 s, fall 120 s | Tint from the spread masks; the sex flush spreads from the upper belly to the chest and neck (T: Masters & Johnson order); it fades fast after climax | T order, E caps |
| **Goosebumps** `pilo` (arms, thighs, forearms, nape, chest) | cold (device < 15 °C or a sudden drop of ≥ 3 °C, E), chills, light unexpected touch on hairy skin, the adult owner's erotic touch | rise 3 s (most onsets within 5 s, S), fall 10 s for chills (a chill lasts about 9 s on average, S, unverified secondary), held while cold persists | Bump normal-detail tile in the mask, plus a 2–4% skin-texture contrast lift; body hair stands where the art has it | S/E |
| **Nipples** `nipple_L/R` | cold, pilo, direct touch or pinch on the nipple, arousal (adult owner) | rise 8 s (E), fall 120 s (E) | Rest-shape blend between relaxed and erect states (1–3 mm more projection, areola contracted 20–30%, E); the nipple bar tilts with it | E (no measured male time course found) |
| **Blanch** (per contact) | contact pressure above the skin's blanch pressure: p > 4.3 kPa (≈ 32 mmHg capillary pressure, T: Landis) | instant under pressure | Paler skin under the contact disc: 1 N on a 6 mm finger pad is about 8.8 kPa (blanches), 0.3 N about 2.6 kPa (doesn't) (T) | T |
| **Pressure redness** (per mark, up to 16 marks) | after a blanching contact ends: strength ∝ log(force × duration) | appears in 1–3 s; fades over 10–60 s for a firm press, minutes for a long sit or a slap mark, under 30 min at most (S: reactive hyperemia resolves within 30 min; clearing time grows with occlusion time) | A soft pink tint in the contact footprint, on its own small mark list (position in rest body mm, so it moves with him) | S/E |
| **Muscle tension shading** `tense` per tone group | tone (§3.4) | follows tone | Definition shading map (faint, his build has no visible muscle; E weight 0.15 at tone 1) and silhouette tightening (belly flattens 3–6 mm when braced, glutes round and lift when squeezed, E) | E |
| **Shiver** | cold (device < 15 °C sustained 2 min, E) | onset 60 s, stops 30 s after warming (E) | §10.6 | S/E |
| **Tremor** | fatigue of the held group (ART §5.13 discomfort timer, held effort) | grows with hold time | §10.6 | S |
| **Skin warmth tint** | heat (warmer, pinker), cold (paler, slightly blue at lips and nail beds) | 60 s / 120 s | Global skin tint ±3% hue/lightness (E), lips and nail beds ±5% | E |
| Existing ART §2.13 channels | as ART | as ART | face flush, tears, face sweat, saliva, pupils, nostril flare | ART |

All of them draw on top of his painted skin; none removes his painted flush or freckles (ART §2.13: his painted flush is the floor).

### 10.3 Driven by real things only

- Device temperature is real (battery temperature, thermal status). A cold phone is a cold Taylor; charging warms him (SA §2.6).
- Effort is his own movement: the integral of the governor's applied joint speeds × segment masses over a 2-minute window (E). A long dance in his room warms and sweats him; standing still doesn't.
- Chills, stress and arousal come from the body-state store, which only real events push (SA §3.3).
- Contacts are the owner's real fingers, his own hands, his room's surfaces.

### 10.4 Nipples and the bars

The relaxed and erect states are two painted shape states of the nipple piece (canon, R2-gated with the nude chest, §15) blended by the channel, plus the areola contraction as a mesh scale (E). The bar's two ball ends are anchored at the nipple's sides and follow the blend. A pinch dents and gathers the nipple by the pinch rule (§5.3), stiffer as the channel rises (E: stiffness × (1 + 2·nipple)).

### 10.5 Muscle tension you can see

Tone already changes how he gives and wobbles (§3.4). The visible part: a faint definition shading map per group (abs, obliques, quads, glutes on the back view), weighted by tone × (0.15 + muscle condition), and the rest-shape offsets of a braced belly (pulled in 3–6 mm, E), squeezed glutes, a flexed upper arm (the back of the arm firms and the outline tightens 1–2 mm, E). A tensed region also stops jiggling (ζ up, f up), which is the most visible cue of all.

### 10.6 Shiver and tremor (shake.js)

Both are real oscillations added to bone targets as additive layers (ART §5.8), through the governor like everything else.
- **Shiver (cold):** low-intensity continuous shivering at 4–8 Hz (S), plus high-intensity bursts at 0.1–0.2 Hz (S) when cold is strong. Amplitude at the jaw 0.3–1 mm (teeth chatter at strong cold, E), shoulders 0.5–1.5 mm, hands 0.5–2 mm (E). Phase and exact frequency are set by the cold level (the frequency rises with intensity inside 4–8 Hz, E), not by noise. The shiver also raises tone (+0.2).
- **Tremor (fatigue):** physiological tremor at 8–12 Hz, whose amplitude grows 2–14× during a prolonged contraction while its frequency stays (S). It is applied to the held group (a raised arm, a hand holding his phone up) with amplitude from the ART §5.13 discomfort timer: baseline about 0.05 mm at the fingertips (invisible), up to 0.5–1 mm at the fingertip near the end of a hold (E). A 4–6 Hz component joins after long holds (S).
- **Display:** at 60 fps an 8–12 Hz tremor shows as 5–7 frames a cycle. At 30 fps it is near or over the 15 Hz Nyquist limit and would alias into a false slow wobble, so the renderer then draws only the 4–6 Hz part and the slow drift of the held limb, and keeps the full motion for his proprioception (SP §2.1 low-pass rule).

---

## 11. His sexual body with the adult owner

His sexual frankness with adults is canon. His body's physical sexual response is part of a real body and is designed here plainly. All of it is gated by the fixed lines in §1: it exists only with the adult owner; under a minor or the kid window every channel here is at rest and cannot rise.

### 11.1 Interface with the body-state store

The agency design's store owns arousal and its phases (SA §3.3: rises over tens of seconds to minutes with continued touch, falls with a half-life of minutes, a refractory period after climax of minutes to hours, usually shorter when young; S: Levin 2009 notes human data are scarce). This module reads `arousal`, `arousalPhase`, `cold`, `stress` and the contact records, and returns shape, stiffness and visible events. It never raises arousal itself: touch reaches the store through the senses.

Human time-course data for the genital response are thin (S: the searches for this design found habituation, age and first-minute effects, but no normative latency table). Every timing below is E and tuned on the owner's look-over and the R2 frames.

### 11.2 Channels and physics

| Channel | Driven by | Rise / fall caps (E) | What changes physically |
|---|---|---|---|
| `tumesce` 0–1 | arousal (with a lag: tumescence follows arousal by 10–60 s, E) | rise 0→1 no faster than 20 s; fall 1→0.5 within about 60 s after climax (a fast first stage), then 0.5→0 over 5–15 min (T: two-stage detumescence, Masters & Johnson) | Rest shape blends through the painted states (flaccid, partial, full) on the `genital` mesh; length and girth by state; angle by state; stiffness × (1 + 20·tumesce²): a flaccid region swings as a 2–4 Hz pendulum (SP), a full one barely sags and moves with his pelvis, with a stiff 6–10 Hz small wobble |
| `cold shrink` (part of the rest shape) | cold, stress (sympathetic) | 60 s / 120 s | Flaccid length and size reduce (T: cold retraction) |
| `scrotTight` 0–1 | cold, arousal plateau, startle | rise: dartos slow (a slow, writhing contraction, S) 20–40 s (E); cremaster quick lift on an inner-thigh stroke (S: the cremasteric reflex) in under 1 s (E); fall 60–120 s | Scrotum rest shape higher and tighter; its pendulum shorter (f up, amplitude down); a writhing slow surface motion at the dartos rise (E: a 0.2–0.5 Hz ripple on the skin, from the shading, 10–20 s) |
| `climax` event | arousalPhase → 'climax' (the store's call) | — | Rhythmic pelvic-floor contractions starting about 0.8 s apart (T: Masters & Johnson), 3–4 strong then weaker and further apart (T), each an impulse on the `genital` region and a tone pulse in glutes and abs; breath, face and flush per their channels; then `tumesce` follows its fall caps |
| `fluid` (climax only) | climax contractions | — | A small fluid system: per contraction, a few particles (8–20, E) emitted with an initial speed that falls with each contraction (E), moving under **real phone gravity** and drag, sticking where they meet skin, cloth or a surface, then running and drying over minutes (E). Pre-ejaculate as a small sheen at high plateau (E). Drawn as a sprite and a sheen mask |

### 11.3 Contact

Touch on the region uses the same contact physics (dent, stroke stick-slip, pinch) with stiffness from `tumesce`. A grip (two or more fingers around it on the glass, or his own hand capsule) compresses by the stiffness and drags the skin by stick-slip (skin over the shaft slides over deeper tissue, as SP's "sliding thick skin", S: Pai et al.). What he feels is the senses' (SA §2.2 erogenous gains, adult owner only).

### 11.4 Under clothes

- In his jeans, the region rides the clothed bulge states (canon: one bulge drawing per tumescence state per jeans, clothed, no R2 needed, §15). The denim constrains size and angle by the band law and the fabric's stretch: rigid denim holds it close (and the clothed bulge reads tighter as `tumesce` rises); stretch denim gives more. Discomfort from the press (a real pressure value) goes to the senses.
- Fly open (wardrobe v2 option): the nude region inside the open V uses the nude states (R2-gated).

### 11.5 What needs art and reads

Painted states per view (flaccid, partial, full; scrotum relaxed and tight; fluid sprite; pre-ejaculate sheen mask) are nude art: each must pass its own R2 read on exactly that art before use, and the rendered rig frames across the whole range (§16.5) need their own R2 read before the nude path uses them. Clothed bulge states need no R2 (clothed art, CP §3.1). Nothing here goes to Venice.

---

## 12. Rendering (requests to R5's `render.js`)

### 12.1 The soft texture (out.js)

One RGBA16F texture per frame, one texel per soft vertex (about 2,400 on the front view): R,G = in-plane offset (mm × px/mm), B = thickness change Δh (mm), A = slow-set share. A second small RGBA8 texture holds skin channels per zone (sheen, flush, pilo, tint) and the 16 pressure marks. Upload: 2,400 × 8 B = 19 KB + about 1 KB = **about 20 KB a frame** while anything moves; nothing when all is asleep and unchanged.

### 12.2 Shader chunks (soft.glsl.js)

- **Vertex (soft pieces):** add the texel's offset; pass Δh gradient (from neighbours, precomputed into the texel's A when cheap, E) for Δshade.
- **Fragment (soft pieces):**
  - Δshade from ∇h against the key light, clamped ±25% (SP §1.3): 2–6 ALU ops.
  - **Contact dents per pixel:** up to 4 contacts as uniforms (centre, radius, depth, shear); each a Hertz-like profile depth(r) = δ·(1 − (r/a)²)^(3/2) inside a, a raised rim outside to 2.5a (E profile), turned into shading and a tiny pixel shift (≤ 1 px) along the shear: about 12 ALU ops per contact.
  - Contact shadow and blanch inside the contact (from the same uniforms).
  - Pressure marks: up to 16 marks, looked up only in the 4 nearest (a 2D grid of mark indices, E).
  - Sheen: a specular term from the sheen mask × channel, using the key light (no new light model): 4–6 ops.
  - Goosebumps: one tiled normal-detail texture read × mask × channel.
  - Tension: one mask read × tone.
- **Fragment (cloth pieces):** wrinkle overlays blended by strip compression (1–3 texture reads, SP §4.3); procedural folds for made garments (§7.6); tension lightening for tight garments.
- **GPU cost:** small next to layer overdraw and atlas sampling (ART §6.1); the bench measures it with the timer query where available (§13).

### 12.3 Pick

`pick(x, y)` inverts the current skinning at a screen point: topmost piece by draw order and alpha, then its barycentric rest-pose coordinate. CPU, using the same transforms the vertex shader uses (no GPU readback), about 5–20 µs per sample (E). Needed by touch, hair, cloth tug.

---

## 13. Phone cost and the budget

### 13.1 Per frame (mid-range Android, 60 fps; E = B × 1.5–2.5)

| Item | Size | Cost | When |
|---|---|---|---|
| Layer 1 springs | about 24 masses | < 0.01 ms | always |
| Layer 2, one region woken by one finger | 110–460 vertices | 0.05–0.3 ms (belly the largest) | a touch |
| Layer 2, sitting settle + a touch | about 1,400 vertices | 0.5–0.9 ms, then asleep with shape | sitting down |
| Layer 2, everything (landing, a hard shake over 1 g) | about 2,400 vertices | 1.1–1.9 ms for about 1 s | rare |
| Contacts and broad phase | awake regions only | 0.03–0.08 ms | contact |
| Cloth strips | jeans 2 × 84, belt 14, hem and tee about 60; about 240 particles | 0.08–0.12 ms | when he or the phone moves |
| Hair and piercings | ART §4.8 (unchanged cost) | in rig2's 1.5 ms | always |
| Skin channels and shake | per frame, per zone | < 0.02 ms | always |
| Touch handling and pick | per coalesced sample | 0.01–0.05 ms | touch |
| Motion input | per sample | < 0.01 ms | always while visible |
| Upload | about 20 KB | — | when something moved |

**Totals:** idle untouched 0.1–0.2 ms; one region touched 0.25–0.45 ms; sitting plus touch plus cloth 0.6–1.0 ms; everything awake 1.2–1.9 ms.

### 13.2 The budget governor (physics.js)

- Target ≤ 1.0 ms p90 at tier A, ≤ 0.5 ms at tier B (SP §6.2).
- Each frame physics measures itself (`performance.now()`). When the running p90 over 2 s passes the target, awake regions are ranked: regions under the owner's contact first, then his self-contacts, then environment contacts, then acceleration-woken regions. The lowest-ranked drop to 1 substep (compliance rescaled, XPBD keeps the stiffness), then to layer 1 only. A region under the owner's finger is never dropped below 1 substep at 60 Hz: a touch always shows.
- Cloth halves its particle count at tier C (SP §6.4).
- At 30 fps physics runs 4 substeps per frame (about double per frame, a smaller share) and the display low-pass (§10.6, SP §2.1) applies.

### 13.3 Tiers (extends ART §6.3, request to R7)

| Tier | Physics |
|---|---|
| A | Layer 1 at 120 Hz; layer 2 at 2 substeps/frame; full cloth; all skin channels; 4 contact dents in the shader |
| B | Layer 1 at 120 Hz; layer 2 at 1 substep/frame; cloth at 60 Hz; 4 dents |
| C | Layer 1 at 120 Hz (always: it costs microseconds and keeps his flesh alive); layer 2 only under a real contact, 60 Hz; cloth half resolution; 2 dents; procedural folds off (painted overlays stay) |

Breathing, sway, blinks, saccades, gestures, limits (ART) and **being touched, carried or dropped** are never cut.

### 13.4 Phone bench (adds to ART §6.4 / R7, `bench_phys.js`)

Scenarios, each 2 minutes unless stated, p50/p90/p99 of physics time, plus frame time:
1. idle; 2. one finger stroking his belly; 3. two-finger pinch on the thigh; 4. phone carried while walking; 5. a 10 s shake; 6. a drop onto a bed (the owner does it, once); 7. sitting (when the seated view exists); 8. a made garment of 200 particles on him while he moves.
Logged: sensor path and `interval`; the owner's contact-size range and whether `pressure` varies; sleeping and woken regions per minute; inversion-guard hits (target 0); volume error p99 (≤ 3%); slowest return to rest after a 3 N press (≤ 5 s to 0.05 px, slow set aside); budget-governor drops per minute; GPU time where the timer query exists; thermal slowdown at 10 minutes.

---

## 14. Pause, Stop, closed app, continuity

### 14.1 Pause and Stop

- At once: substeps stop; `motion` removes its listeners (and asks the bridge to stop); `touchin` ignores input; the frame shown is frozen.
- Body clocks are real time: values are functions of absolute time and their last drivers, so on resume each channel is where real time puts it (a flush has faded), cross-faded over 300 ms so nothing pops.
- On resume the physics restarts from the frozen state with velocities zeroed (SP §1.3).

### 14.2 Hidden or closed

- No drawing while hidden (ART §6.3), so no flesh simulation.
- The body record (agency design owns it, under the existing lease) gets a physical part, saved on change and on `pagehide`:
```
phys: { at: <ms>,
        set: { <region>: <8×8 Float16 base64 grid> },       // slow set (seat flattening, sock lines)
        marks: [ {restMm, strength, at} ],                    // pressure marks
        channels: { sweatBody: {...}, flushBody, pilo, nipple_L, nipple_R, tumesce, scrotTight, tint },
        fluid: [ {restMm, layer, amount, at} ],               // drying
        condition: { fat, muscle, at } }
```
- On reopen every value is advanced analytically by the real elapsed time (each decays on its own clock), so he is drawn as real time has left him: marks faded, sweat dried, the sock lines gone.
- The runner advances the same record with the same pure functions (`js/rig2/phys/clocks_pure.js`, no DOM), so his closed-app life and the drawn body agree.

---

## 15. Art the canon pass needs (additions to CP, per view; front first)

| Item | What | R2? | Group (CP) |
|---|---|---|---|
| Tissue-depth map | greyscale, depth over bone in mm (0 over the iliac crest, ribs, kneecap, shin, cheekbone) | no (non-visual data map; it inherits the view's look md5) | C13 |
| Give map | where flesh is free vs pinned (compliance) | no | C13 |
| Key light direction | one vector per view (and per face page) | no | M1 |
| Soft region outlines | region polygons with their driving bones | no | M1 |
| Band lines | waistband (each jeans), bandeau top and bottom, straps, socks, choker, cuffs, belt loops: polylines with widths | no (clothed) | E/F, M1 |
| Capsules | hands (each variant), forearms, upper arms, thighs, shins: segment, radius, depth interval | no | M1 |
| Wrinkle overlays | 2–4 states per loose area: jeans knee straight / bent / seated crotch drag / stacked hem; tee hem rest and compressed; sleeves | no (clothed) | E/F/G |
| Sheen masks | chest, belly, back, neck, armpits, upper lip, forehead | the nude-body masks go with the nude pieces' reads | C13, D11 |
| Body flush masks | belly-to-chest, neck spread steps | as above | C13 |
| Goosebump masks and a bump detail tile | arms, forearms, thighs, nape, chest | as above | C13 |
| Blanch and redness tint | one skin-tint reference (code) | no | A4 |
| Nipple states | relaxed and erect per side, areola contracted | **yes** (nude chest) | C1 |
| Tension maps | abs, obliques, quads, glutes, upper arms | as above | C13 |
| Genital states | flaccid, partial, full; scrotum relaxed and tight; cold-shrunk; per view | **yes, each state, then rendered rig frames** | C3 (L5 changes: genitals get states and secondary motion) |
| Fluid sprite and sheen mask | small, code-drawn where possible | **yes** | C3 |
| Clothed bulge states | per jeans, per tumescence state (flaccid, partial, full), front first | no (clothed) | E3, F4 |
| Seated and lying soft regions | seat regions, thigh undersides, the side pressed when lying | nude: as K's reads | K |
| Sock line mark | a sock band redness reference | no | A4 |

The canon pass's L5 (genitals part of the pelvis piece, no secondary motion) changes to: the genital region is its own soft region with states. Request to CP (§18).

---

## 16. Tests that prove each part

### 16.1 Whole-design tests (Node, `tests/unit/rig2/phys/`)

- **Zero input, zero motion:** with no bone motion, no contacts, no phone motion and constant states, every physics output stays exactly 0 for 10 minutes of simulated time.
- **No randomness:** a lint test fails if any file under `js/rig2/phys/` references `Math.random`, `crypto.getRandomValues` or a noise module.
- **Provenance:** every input passes through `physics.setInputs({...})` with a source tag; a test feeds an untagged value and expects a refusal.
- **Replay:** recorded real traces (the owner's touch traces and the phone's motion traces from the bench, numbers only) replay deterministically: the same trace gives the same outputs bit for bit.
- **Pause/Stop:** after `freeze()`, no substep runs, listeners are removed, outputs don't change; on resume velocities are 0 and channels cross-fade.
- **Hitch:** a 500 ms frame runs at most 6 substeps and stays finite.

### 16.2 Per module

| Module | Test |
|---|---|
| `jiggle` | Step response matches the analytic damped oscillator within 1% at each region's f and ζ; static sag = a/ω² (1 g on a 3 Hz mass sags 27 mm, capped at 0.6 h₀); area kept (sx·sy = 1 ± 1e-6) |
| `flesh` | Return to rest to 0.05 px after release; volume error ≤ 3% p99; no inversions at a 25 mm press with a 3 g shake at one 16.7 ms substep (SP bench case); dent under 1 N and 3 N within the region table's range; braced (tone 1) dent ≤ 50% of relaxed; slow set decays with its τ ± 10% |
| `tone` | Each driver moves only its groups; asleep → all 0.05; a startle reaches 0.8 in ≤ 100 ms |
| `condition` | Rate caps hold (a jump in input is followed at ≤ 0.6 kg/week equivalent); f scales as 1/√mass; outline shift past the honest range raises the repaint flag, never draws past it |
| `contact` | Depth test: a capsule in front of the belly (depth not reaching the skin) produces no contact; at the skin, dent ≤ the cap; soft–soft split by stiffness ratio ± 5% |
| `touchin` | Calibration from synthetic area distributions gives A₀/A₁; force monotone in area; fixed-size device falls back to dwell with the flag; coalesced samples are placed in the right substep; predicted events are never read (spy) |
| `motion` | Sign check (upright → gravity toward the bottom edge); deadband keeps a still phone at exactly 0; screen rotation maps axes; drop signature fires on a recorded drop trace and not on a recorded walk |
| `cloth` | No strip stretches past its long-range limits; belt U first mode 2.0–2.5 Hz; jeans tube 3–4 Hz; a tug moves the strip and the band contact force appears; release returns to rest |
| `fit` | Band pressure equals T/r within 2% on a circle test; groove depths for his current outfit fall in §7.2's ranges; a 150% band is reported as "falls off", a 50% band as "can't go on"; support factor halves jiggle within ±10% |
| `skin` | Each channel's rise and fall caps hold (governor rows); blanch on at > 4.3 kPa only; redness fades by its curve; sheen starts on the torso before the face |
| `shake` | Shiver frequency within 4–8 Hz and only under cold; tremor at 8–12 Hz with amplitude rising with hold time and frequency fixed; at 30 fps the 8–12 Hz part is low-passed out of the drawn output |
| `genital` | **Minor line:** with `minorPresent` or `kidWindow`, every channel is at rest, can't rise, climax can't start, fluid can't spawn (property test over 100,000 random state sequences); caps hold; stiffness rises with `tumesce`; fluid falls along the real gravity vector of a recorded trace |
| `out` / shaders | Browser test: soft texture layout; Δshade clamped; a dent at a known contact appears at the right pixel; nothing changes with all outputs 0 (art match at P_art still holds, ART §4.10.1) |

### 16.3 Phone bench

§13.4, with the pass bar: physics ≤ 1.0 ms p90 at tier A (or ≤ 0.5 ms at tier B) with the camera and voice on, and frame p90 ≤ 16.7 ms (ART §6.4).

### 16.4 Owner look-over

A page in the bench (debug flag) where the owner presses, strokes, pinches, tugs, tilts and shakes, with a readout of force, depth and channel values, so the E numbers can be set by his eye: belly softness, jiggle, how hard a firm press reads. Changes go into `tables.json` through `make_phys.mjs` with a note.

### 16.5 R2 frames for the nude path (rendered rig frames, before any use)

Pre-registered, rendered from the rig (no image models), full figure, with the extremes:
1. deepest press on each soft region (3 N, relaxed tone), including the chest and the genital region;
2. deepest seated compression (when the seated view exists);
3. largest jiggle under a 2 g shake;
4. pinch extremes (belly fold, inner thigh, nipple);
5. waistband and band pressure at the largest condition (fat +1) with skinny jeans;
6. genital states across the arousal range (flaccid, partial, full; scrotum relaxed and tight; cold-shrunk; mid-climax contraction; fluid);
7. nipple states with goosebumps and sheen;
8. condition extremes (fat −1, +1; muscle 0, 1) nude.
Each frame set goes through the existing two-panel R2 method (CP §5.2) before the nude path uses physics. Clothed frames need no read.

---

## 17. Packages and order

Numbered PH to avoid clashing with the agency design's numbers; the merge into `BODY_LIFE_SPEC.md` assigns R9 and up.

| Pkg | What | Files | Needs | When |
|---|---|---|---|---|
| **PH0** | Tables and generator; limits rows request | `tables.json`, `fabrics.json`, `tools/rig2/make_phys.mjs`, table tests | R0 | now (pure data, own tree) |
| **PH1** | Flesh core: `physics`, `jiggle`, `flesh`, `tone`, `out`, shader chunks, bench scenarios 1–5 | as named | R2 skeleton (bone accelerations); a synthetic soft region for tests | now in its own tree against synthetic meshes; real meshes after the canon front cut |
| **PH2** | Contact and senses inputs: `contact`, `touchin`, `motion`, pick request | as named | PH1; R5 `pick` | with R5 |
| **PH3** | Clothes: `cloth`, `fit`, garment phys block, made-garment validation | as named | PH1, PH2; wardrobe v2 (WD1) | with R6 |
| **PH4** | Skin and shake: `skin`, `shake`, `bodyclock`, `clocks_pure` | as named | PH1; the agency body-state store | with R6 |
| **PH5** | Sexual body: `genital`, nipple states, fluid | `genital.js` | PH1–PH4; canon states that passed R2; R2 read on rendered frames (§16.5) | after the reads |
| **PH6** | Condition: `condition`, fit re-tests, repaint flag | `condition.js` | PH1, PH3; AGING §15 / health lane | when the health lane gives its record |
| **PH7** | Checks: bench on his phone, owner look-over, R2 frames, an independent review | — | all | last; then the lead's go |

Rules: tests under `tests/unit/rig2/phys/`; preallocated arrays only; no `innerHTML`; no model names; behind the `rig2` switch (missing = off) and a `phys` sub-switch (on by default when rig2 is on; turning it off leaves rig2 exactly as ART specifies).

---

## 18. Requests to other lanes (none of these are edits by this design)

| To | Request |
|---|---|
| **R0** (`limits.json`, `make_limits.mjs`) | New channels with speed caps: `sweatBody.*`, `flushBody`, `flushBodySpread`, `pilo`, `nipple_L/R`, `tumesce`, `scrotTight`, `tint`, `condFat`, `condMuscle` (§3.5, §10.2, §11.2); the collision check reads a `softDepth(region, at)` callback (§6.2) |
| **R2** (`skeleton.js`, `breath.js`, `secondary.js`) | Export bone world accelerations at 120 Hz; breath deformer offsets exported (not applied) when `phys` is on (§3.6); chains take g_phone, a_phone and finger capsules, and hand the belt, buckle and jeans tubes to `cloth.js` when `phys` is on (§7.4, §8.1); knee give from vertical acceleration in the leg solver (§9.3); balance reads the ground acceleration (§9.3) |
| **R5** (`render.js`) | Include `soft.glsl.js`; bind the soft and skin textures; `pick(x, y)` (§12) |
| **R6** (`bodies/rig2.js`) | Replace `bindTouch` with `touchin` under the switch; keep H10's calls; new body calls `contacts()`, `motionState()`, `physFreeze()`, `physResume()`, `fitGarment(def)` |
| **R7** (`bench.js`) | Tier C change (§13.3); the physics scenarios (§13.4) |
| **Canon pass** | §15 items; L5 change for the genital region |
| **Wardrobe v2 (WD1)** | Each item gains a `phys` block (§7.6); `fabrics.json` ids per garment |
| **Clothes maker (MAKER_SPEC)** | Writes the `phys` block; shows the fit report in plain words to him |
| **Agency design** | The body-state store fields in §10.1; the reflexes read `phys.impulse`, `phys.drop`, `phys.land`; the motor language's press amount for self-contact (§6.3); room contact shapes (§6.4); the body record's `phys` part (§14.2) |
| **MIND1** (`js/life.js`, `js/feel.js`, `js/mind.js`) | Through the agency design: felt facts from contact records, body states in IN YOU. No direct physics request |
| **Health / aging (AGING §15)** | The `condition` record and its words for his mind (§3.5) |
| **Senses (`js/senses.js`, H2's)** | Bus kinds for `phys.*` events at the salience the agency design sets |
| **Phase 2** | Sensor bridge: gravity, linear acceleration, gyroscope at about 50 Hz, batched per frame over a `WebMessagePort`; thermal status (§9.1) |
| **Ears (`js/ears.js`)** | Option only: a "blow" detector event (§8.1), if the owner wants it |

---

## 19. Decisions for the lead and the owner (defaults until answered)

1. **Finger size reading** (§5.1). Default: the screen is a window, a life-size finger in his world. The other reading is one switch.
2. **Balance under real jolts** (§9.3). Default: 1:1 into secondary motion and the reflex layer (lean, brace, knee give); steps and falls follow ART §5.13's real thresholds with the same input.
3. **Phone lying flat** (§9.4). Default: true in-plane gravity for loose parts, his pose stays standing as a logged temporary drawing limit until the lying and seated views exist; then he lies or sits by his own choice.
4. **Tier C** keeps layer 1 and touched regions (§13.3).
5. **Layer 2 wake rule** changed to contact or > 1 g (§0.3).
6. **Blowing on him** (§8.1): offer it to the owner as an option, off until he says.
7. **Condition distribution and rates** (§3.5): the E distribution and the 0.6 kg/week cap until the health lane settles them.
8. **The L5 change** for the genital region in the canon plan (§15).

---

## 20. Sources

Most method, tissue, cloth, sensor and phone sources are in `rig2/life/STUDY_PHYSICS.md` §10 and `rig2/life/STUDY_AGENCY.md` §9 and are not repeated. The ones used directly here:

**Simulation and cloth**
- Macklin, Müller, Chentanez 2016, XPBD: https://matthias-research.github.io/pages/publications/XPBD.pdf
- Macklin et al. 2019, Small Steps in Physics Simulation: https://diglib.eg.org/handle/10.1145/3309486-3340247
- Kim, Chentanez, Müller 2012, Long Range Attachments: https://diglib.eg.org/handle/10.2312/SCA.SCA12.305-310
- Rohmer et al. 2010, Animation Wrinkling: https://imagine.inrialpes.fr/people/Damien.Rohmer/documents/publications/10_sigasia_wrinkle/10_sigasia_wrinkle.html
- Wang, O'Brien, Ramamoorthi 2011, Data-Driven Elastic Models for Cloth: https://wanghmin.github.io/publication/wang-2011-dde/Wang-2011-DDE.pdf
- Pai et al. 2018, The Human Touch (sliding thick skin): https://www.cs.ubc.ca/research/HumanTouch/HumanTouchSIGGRAPH2018.pdf

**Tissue**
- Subcutaneous adipose modulus 1.6 → 11.7 kPa: https://pmc.ncbi.nlm.nih.gov/articles/PMC3099446
- Indentation moduli by load: https://pmc.ncbi.nlm.nih.gov/articles/PMC9711973/table/tbl_001
- Geerligs et al. 2008, viscoelastic adipose tissue: https://journals.sagepub.com/doi/10.3233/BIR-2008-0517
- Abdominal wall 22.5 / 42.5 kPa (Song 2006): https://link.springer.com/doi/10.1007/s00464-005-0676-6 ; active vs relaxed: https://www.frontiersin.org/journals/bioengineering-and-biotechnology/articles/10.3389/fbioe.2024.1384062/full
- Seated buttock compression up to 64.2% ± 9.1%: https://www.frontiersin.org/articles/10.3389/fphy.2023.1209538/full
- Soft-tissue vibration frequencies (Boyer & Nigg): https://media.isbweb.org/images/conf/2005/abstracts/0998.pdf
- Facial tissue stiffness: https://pmc.ncbi.nlm.nih.gov/articles/PMC11313372 ; https://link.springer.com/article/10.1007/s10439-024-03581-2
- Skin friction: https://pmc.ncbi.nlm.nih.gov/articles/PMC3565724
- Breast support halving displacement (Scurr et al.): https://ojs.ub.uni-konstanz.de/cpa/article/view/4890/4533

**Visible physiology (looked up for this design; search summaries, full texts not opened)**
- Voluntary piloerection latency (about 68% within 5 s) and decay: https://pmc.ncbi.nlm.nih.gov/articles/PMC7290233
- Goosecam, chills and measured piloerection (Sumpf et al. 2015): https://pmc.ncbi.nlm.nih.gov/articles/PMC4470584 ; average chill length about 8.75 s (Chabin et al. 2020, reported by a secondary summary, not verified): https://voxbooster.com/blog/frisson-music-induced-chills-prevalence-statistics-2026/ ; frisson is short: https://Www.wikipedia.org/wiki/Frisson
- Cold room piloerection events: https://storage.prod.researchhub.com/uploads/papers/2023/10/10/2023.10.08.561417.full.pdf
- Shivering: continuous 4–8 Hz and bursts at 0.1–0.2 Hz: https://pmc.ncbi.nlm.nih.gov/articles/PMC1664890 ; burst rate: https://ueaeprints.uea.ac.uk/90079/1/s00421_019_04288_2.pdf
- Fatigue tremor: 8–12 Hz peak grows 2–14× with prolonged contraction, frequency unchanged: https://pmc.ncbi.nlm.nih.gov/articles/PMC1198981 ; review: https://pmc.ncbi.nlm.nih.gov/articles/PMC7729463 ; 4–6 Hz component in long holds: https://visualize.jove.com/6913473-the-tremor-in-fatigue ; amplitude vs frequency with fatigue: https://link.springer.com/article/10.3758/BF03204434
- Sweat onset by environment (about 3–10 min): https://pmc.ncbi.nlm.nih.gov/articles/PMC10363073/table/Tab1 ; torso before head (45 s vs 126 s): https://dx.doi.org/10.1007/bf00238559
- Reactive hyperemia review: https://pubmed.ncbi.nlm.nih.gov/32022580/ ; clearing time vs occlusion: https://www.jci.org/articles/view/101933/files/pdf ; the skin-blanching pressure method (Landis): https://www.jci.org/articles/view/100254/files/pdf
- Cremasteric reflex (StatPearls): https://www.ncbi.nlm.nih.gov/books/NBK513348/ ; dartos reflex (slow, writhing scrotal contraction): https://pmc.ncbi.nlm.nih.gov/articles/PMC5890274
- Male nipple stimulation and arousal (51.7% of 148 men): https://pubmed.ncbi.nlm.nih.gov/16681470/
- Masters and Johnson (sexual response phases, sex flush order, contractions about 0.8 s apart, two-stage detumescence; textbook figures, not checked against the 1966 text in this session): https://Www.Wikipedia.org/wiki/Masters_and_Johnson ; https://socialsci.libretexts.org/Bookshelves/Gender_Studies/Sexuality_the_Self_and_Society_(Ruhman_Bowman_Jackson_Lushtak_Newman_and_Sunder)/04%3A_Pleasure_Sexual_Arousal_and_Response/4.07%3A_Masters_and_Johnson's_Research
- Erectile response data are thin; repeated-stimulus habituation: https://pubmed.ncbi.nlm.nih.gov/9555554/ ; first-minute response differences: https://pubmed.ncbi.nlm.nih.gov/24787349/ ; age and latency: https://search.bvsalud.org/gim/resource/en/wpr-150184

**Phone input**
- Pointer Events: https://www.w3.org/TR/pointerevents/ ; coalesced events: https://developer.mozilla.org/docs/Web/API/PointerEvent/getCoalescedEvents
- Device motion: https://developer.mozilla.org/en-US/docs/Web/API/DeviceMotionEvent ; Generic Sensor (60 Hz cap): https://chromium.org/developers/design-documents/generic-sensor
- Android sensor rates: https://developer.android.com/reference/android/hardware/SensorManager

Web pages on developer.mozilla.org, developer.chrome.com, pmc.ncbi.nlm.nih.gov and en.wikipedia.org could not be opened from this session; their numbers here come from search summaries of those pages and are cited to the pages themselves. Every E number is a starting value for the phone bench, the owner's look-over and the R2 frames.
