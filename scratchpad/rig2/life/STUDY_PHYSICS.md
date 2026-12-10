# Taylor's body physics: give, contact, clothes, real gravity (study)

Study for the body-life design (DECISIONS EV). It answers one question: what physics does his layered 2D body (rig2) need so that his flesh gives, dents, wobbles and springs back to his own canon shape, his clothes hang and pull, and the phone's real motion moves him. Everything here sits on top of rig2 as it is specified (`rig2/ARTICULATION_SPEC.md`, cited as ART §n) and does not change rig2's skeleton, face, limits or governor.

Grades used on numbers:
- **S**: sourced, with a link in §10.
- **B**: measured in this study's own bench (`rig2/life/bench/soft_bench.mjs`, Node 22 on a 2.1 GHz cloud Xeon core).
- **E**: estimate, with the reasoning given next to it. Every E number is a starting value the phone bench or the R2 read can move.
- **T**: textbook physics or anatomy.

Units: physics runs in real units (mm, g, s). The art is about **1.5 px per mm on the body and 1.6 px per mm on the face** at full art size (ANATOMY §0.1). Draw scale converts after that.

---

## 0. The short answer

**Use three layers, all on the phone's CPU in JavaScript, at the 120 Hz fixed substep rig2 already uses:**

1. **Mass springs (always on, costs microseconds).** Each soft mass (belly, chest, each buttock, each thigh, each upper arm, each calf, each cheek, the genital region) gets one 2D damped spring. The spring is driven by its bone's real acceleration and the phone's real acceleration. Its frequency and damping come from human data (§2). It moves the region's lattice deformer: shift, plus squash and stretch with area kept. This is the same kind of physics Live2D and Spine use, done with human numbers instead of artist feel.
2. **Local give (XPBD on a 2.5D triangle mesh).** Each soft region also has a small triangle mesh that is attached to the skinned rest shape by springs, keeps its triangle areas, and carries a **depth (thickness) value per vertex** whose total volume is kept. This layer makes dents, bulges around a press, the side spread when he sits, a waistband pressing in and two soft parts flattening against each other. It sleeps when nothing is touching it and wakes locally on contact.
3. **Visible output in the shader.** Depth changes turn into a lighting change on the painted skin (shadow in a dent, light on the bulge ring). In-plane movement of the mesh moves the painted pixels. Silhouettes move where flesh is at the outline.

**Clothes:** tight garments ride the skin and press it; loose garments (his baggy jeans, a belt, hems, skirts, sleeves) are coarse cloth strips solved the same way, with long-range attachments to stop stretch and painted wrinkle overlays blended by measured compression.

**Inputs are all real:** his own bone motion (his choices and reflexes), the owner's real touches (Pointer Events with contact size), the phone's real motion sensors, real elapsed time, and his real muscle tone and body condition.

**Cost on a mid-range Android phone (E from B):**
- About 0.8–1.3 ms per frame at 60 fps with everything awake.
- About 0.1–0.3 ms per frame when he is idle and untouched (most of the time).
- Bench: about 1,440 soft vertices with 2 substeps took 0.35 ms per frame on the bench core. A Snapdragon 6/7-class big core is roughly 1.5–2.5 times slower in single-thread JavaScript.
- GPU cost is a small per-vertex upload (12–24 KB per frame) and a few shader instructions.

**No physics library is needed. No WebGL compute, no worker and no WASM are needed at this size.**

---

## 1. Soft flesh with give: the options compared

### 1.1 What each method is

| Method | How it works | Where it is used |
|---|---|---|
| **XPBD on triangles** (Macklin, Müller & Chentanez 2016, S) | Positions are predicted, then each constraint (edge length, triangle area, attachment, contact) is projected in turn with a compliance α (the inverse of stiffness), scaled by 1/Δt². Stiffness does not depend on iteration count or time step, which was the flaw of plain PBD. "Small Steps" (Macklin et al. 2019, S) showed that n substeps with one iteration each beat one step with n iterations. A 2D neo-Hookean version splits each triangle's energy into a shape part and an area part (Macklin & Müller 2021, S). | Soft bodies, cloth, hair in games and in NVIDIA's tools |
| **Shape matching** (Müller et al. 2005, S) | Each cluster of points finds the best rigid fit of its rest shape (in 2D one `atan2`) and pulls each point toward its fitted goal by a factor α. It is unconditionally stable. Its quadratic mode adds bulging. | Jelly objects, cheap soft bodies |
| **Mass-spring with area or volume terms** (Teschner et al. 2004, S) | Springs on edges plus energy terms that push toward the rest area or volume, with explicit or semi-implicit integration. Later authors note that such terms only push toward volume, so volume is not kept when other forces compete (S, from the Teschner search result). | Older game soft bodies |
| **Spring-pendulum rig physics: Live2D Cubism** (S) | A chain of pendulum particles. The input is normalized head or body angle and position parameters; the output is other parameters such as hair angles or a chest bounce, which then drive the artist's warp deformers. Settings are length, ease of swing, reaction speed and convergence, at a fixed physics rate (60 fps default since Cubism 5, 30 before; the rate changes the result). | VTuber models, 2D games |
| **Spring-pendulum rig physics: Spine 4.2 physics constraints** (S) | One damped spring per bone property (x, y, rotation, scale, shear). Settings: inertia (how much of the bone's own motion carries into the offset), strength (pull back to the unconstrained pose), damping, mass, wind, gravity and mix. It runs at a fixed step; the docs say 30–60 steps a second is the good range and lower rates are more likely to fail. | 2D game characters |

### 1.2 How they compare for him

| | XPBD triangles (2.5D) | Shape matching | Mass-spring + area | Spring-pendulum (Live2D/Spine) |
|---|---|---|---|---|
| **Stable on a slow phone?** | Yes. Positions are projected, so it cannot gain energy the way explicit springs do. At 120 Hz substeps it is near-converged. **B:** a 3 g shake with a 25 mm press at one 16.7 ms substep stayed finite and returned to rest. | Yes, unconditionally (S). A high β with a low α can invert the mesh (S, implementer's note). | **No, not for stiff flesh.** Explicit springs are stable only while Δt < 2/ω. At 8.3 ms that means ω < 240 rad/s (≈ 38 Hz), and nearly incompressible area springs on a 6 mm grid are far stiffer. You either soften them (volume leaks) or explode on a frame hitch. | Yes at 30–60 Hz fixed steps (S, Spine). |
| **Cost per frame at a realistic size** | **B:** 1,440 vertices, 3,850 edges, 2,420 triangles, depth field and one contact: **0.35 ms** at 2 substeps, **0.85 ms** at 4 substeps (bench core). **B:** 2,400 vertices at 2 substeps: 0.74 ms. Phone ≈ ×1.5–2.5 (§6). | **B:** 0.03 ms for one cluster per region, but a cluster dents as a whole. Local dents need about 9–16 overlapping clusters per region, which brings it close to XPBD's cost with worse local behaviour. | Cheapest per step, but it needs about 4–8× more substeps to stay stable at useful stiffness. | **B:** 40 springs at 2 substeps cost **≈ 1 µs**. |
| **Local dent under a finger, bulge around it, volume kept** | Yes. Area constraints keep the in-plane area; the depth-volume constraint keeps (area × thickness). | Only whole-cluster. | Approximate; volume drifts. | **No.** No contact and no volume: the art deformer's shape is all there is. |
| **How it rides the bone skin** | Each vertex has an attachment constraint to its **skinned position** (the canon rest shape carried by the bones). Compliance comes from a painted give map, so flesh is free where it is soft and pinned where it is over bone. The same pattern as position-based skinning (Abu Rumman & Fratarcangeli 2015, S: blend skinning first, then PBD constraints for volume and jiggle). | The goal shape is the skinned cluster. | Same attachment springs. | Outputs offsets that the rig adds to bone or deformer parameters. |
| **Return to his canon rest shape** | Exact. The only zero-energy state is "every vertex at its skinned position, every triangle at its canon area, every thickness at its canon value". **B:** after release, the maximum offset was 0.00 mm. | Exact (the goal is the rest shape). | Exact if stable. | Exact (strength pulls back). |
| **Who it suits** | Contact and give: belly, chest, hips, buttocks, thighs, upper arms, calves, cheeks, lips. | Not needed; L1 springs plus XPBD cover it. | Not recommended. | **Whole-mass jiggle** (layer 1), hair and piercings (already in ART §4.8). |

### 1.3 The recommended design in detail

**Layer 1: mass springs (jiggle of a whole soft mass).**
- There is one 2D spring per soft mass (§2.1 lists them, about 16–20 in all). Its state is an offset **u** in the frame of its driving bone.
- Each 120 Hz substep: **ü = −ω²u − 2ζω u̇ − (a_bone + a_phone − g_phone)⊥**.
  - a_bone is the driving bone's real acceleration at the mass centre, from rig2's own bone motion (finite differences of world positions at 120 Hz, which ART §5.1 already computes).
  - a_phone and g_phone are the phone's real linear acceleration and gravity in screen axes (§5).
- ω = 2πf and ζ per region come from §2. Muscle tone changes them (§2.3).
- The output drives the region's existing lattice deformer: translation by u, plus squash and stretch along u with **sx·sy = 1** so the painted area stays constant.
- **Amplitude is physical:** the static sag under acceleration a is a/ω².
  - At 1 g: 27 mm at 3 Hz, 6.9 mm at 6 Hz, 1.1 mm at 15 Hz.
  - That is why a soft belly visibly bounces when he hops, while a calf only shivers.
- This layer is what Live2D and Spine do. The difference is that every input is a real acceleration and every constant is a human one.

**Layer 2: local give (XPBD, 2.5D).**

Per soft region, a triangle mesh at about 5–8 mm spacing. That is about 8–12 px at art size, matched to rig2's piece meshes, and the soft vertices can be the piece vertices themselves where a piece is soft. Each vertex carries:
- an in-plane position (x, y);
- a thickness h (depth of soft tissue toward the viewer over bone), with its canon value h₀ from a painted **tissue-depth map** (E values in §2.2);
- a mass of area × h × 1.0 g/cm³ (T: soft tissue is about water density).

Constraints, each substep, one pass (Small Steps):
1. **Attachment** to the skinned position (which already includes layer 1's offset), with compliance α_att = 1/(m ω²) from the region's frequency.
2. **Edge length**: a light shear and stretch resistance, so skin does not tear apart.
3. **Triangle area, compliance 0**: soft tissue is nearly incompressible (Poisson ratio ≈ 0.45–0.5, T), so the in-plane area is kept.
4. **Thickness smoothing** (a membrane term: h relaxes toward the average of its neighbours), so a dent has a smooth rim.
5. **Region depth-volume**: Σ area·h = V₀. This is one constraint per region with gradient "area" on every h. Flesh pushed in by a finger comes up around it and outward at the outline.
6. **Contacts** (§3): finger, his own hands and arms, the seat, the other thigh, garment bands.

Velocities are updated from positions and damped **relative to the skinned motion** (v_rel ← v_rel·e^(−cΔt), with c = 2ζω). Damping toward world-still would make him look as if he moves through syrup.

**Sleeping.** A region with no contact whose largest offset is under 0.05 px and largest speed under 0.5 px/s for 0.5 s is put to sleep: layer 2 is skipped and its vertices take skinned positions plus layer 1. A contact or an acceleration over 0.3 g wakes it, and it is solved in full while awake (B: about 0.03 ms per 144-vertex region per frame at 2 substeps on the bench core). The reason for the 0.3 g wake rule: at 3–6 Hz, 0.3 g sags 2–8 mm, which shows. Below that, layer 1 alone carries it.

**Layer 3: what the eye sees.**
- **In-plane moves.** Painted pixels move with the mesh: bulge, spread, outline shifts.
- **Depth changes.** The art is painted with its lighting, so a dent must show by **changing** the light, not by relighting from scratch.
  - The vertex shader passes a shading delta, computed from the change in the depth gradient: Δshade = k·((n − n₀)·L), with n from ∇h and L the art's key light direction (the canon pass records it).
  - The fragment shader multiplies the painted colour by (1 + Δshade), clamped to about ±25%. This costs 2–6 GPU instructions per fragment on soft pieces only.
  - A small contact-shadow term darkens under a pressing finger or hand, from the contact record.
- **No canned overlays for give.** A dent appears only where something real pressed.

**Rules that keep it stable on a slow phone (they extend ART §6.3):**
- Fixed 120 Hz substeps. At 60 fps that is 2 per frame; at 30 fps, 4 per frame.
- The frame delta is clamped to 50 ms as rig2 already does, with **at most 6 substeps per frame**. Time beyond that is dropped (a short slow-down), never spent catching up, which would spiral.
- All arrays are preallocated Float32Array; nothing is allocated per frame.
- XPBD multipliers (λ) are reset every substep (the Small Steps form), so there is no history to blow up.
- An inversion guard: if a triangle's signed area flips (extreme contact), clamp that triangle's vertices back to their attachment targets for that substep and log it. The bench never needed this at a 25 mm press.
- On Pause and Stop: physics stops at once with the rest of his movement (state frozen, no substeps). On resume it restarts from the frozen state with velocities zeroed, so nothing jumps.

---

## 2. Where a human body gives, and how much

### 2.1 Region table

The stiffness columns are measured human values where found (S). The depth, dent and jiggle columns are E, derived from those values, from anatomy and from his build (ANATOMY, OUTFIT_SPEC: flat male chest with soft pecs, soft belly, full hips, thick thighs, curvy).

"Dent" is the depth under a fingertip, by flat-punch elasticity: **δ = F(1−ν²)/(2aE)** (T), with fingertip contact radius a ≈ 6 mm and ν = 0.49, so δ[mm] ≈ 63·F[N]/E[kPa]. The dent is then capped by tissue stiffening and thickness (§2.2).

| Region | Measured stiffness (S) | Soft depth over bone (E, his build) | Dent: light press 1 N / firm 3 N (E) | Whole-mass jiggle (layer 1): f, ζ relaxed (E unless S) | When tensed or braced |
|---|---|---|---|---|---|
| **Belly** | Abdominal wall 22.5 kPa (sagittal) to 42.5 kPa (transverse) (Song 2006). Subcutaneous fat starts at about 1.6 kPa and stiffens to 11.7 kPa at 30% strain (human tissue tests). Stiffness differs significantly with trunk muscles active versus relaxed (in vivo abdominal indentation, 2024). | 25–40 mm (soft belly) | 8–15 mm / 18–25 mm (capped) | 3–5 Hz, ζ 0.15–0.25 | Abs braced: stiffness ×3–5, ζ +0.15. He tightens at a poke, laughs, a startle (ART §5.13). |
| **Chest (soft pecs, flat)** | Muscle about 62 kPa at 1 N indentation; subcutaneous layer about 26 kPa at 1 N (same indentation table, load-dependent) | 10–20 mm | 3–6 mm / 7–10 mm | 5–8 Hz, ζ 0.2–0.3; small (≈ 7 mm/g at 6 Hz) | Pecs flexed: ×3, little give |
| **Nipples** | (no value found) | 3–5 mm | 1–2 mm | none of their own; ride the chest | They firm and stand out with cold and arousal (smooth-muscle erection, T). This is a shape state, not a spring, and is driven by his real cold or arousal state. |
| **Outer hips** (the full hips) | fat as belly fat | 25–40 mm | 8–12 mm / 15–20 mm | ride the buttock and thigh masses | — |
| **Buttocks** | Seated loading compresses total tissue thickness by up to **64% ± 9%** (MRI and ultrasound, Mogale et al. 2023). Muscle and tendon compress more than fat (MRI study). | 40–60 mm | 10–20 mm / 25–30 mm | 3–6 Hz, ζ 0.15–0.25 | Glutes squeezed: ×3, ζ +0.15 |
| **Thighs** (front, outer, inner) | Relaxed soft-tissue packages vibrate after heel strike at about **15 Hz**. One subject: quadriceps 15.2 Hz, hamstrings 21.0 Hz (Boyer & Nigg); under-damped (Wakeling & Nigg 2001). | front/outer 20–40 mm, inner 30–50 mm | 6–12 mm / 15–20 mm | Two modes: muscle package 15–21 Hz (S, mm-scale, mostly felt rather than seen) and fat layer 5–8 Hz (E, the visible wobble, inner thigh most) | Muscle activity raises damping when impacts are near the natural frequency (Wakeling, Nigg & Rozitis 2002) |
| **Upper arms** (back of the arm) | (no value found; relaxed triceps plus fat) | 15–25 mm | 5–8 mm / 10–14 mm | 6–10 Hz, ζ 0.2–0.3 | Arm tensed: ×3 |
| **Calves** | Triceps surae 22.9 Hz in one subject (Boyer & Nigg); 7–40 Hz across studies; shank soft tissue about 14 Hz (Loughborough impact work) | 10–20 mm | 3–6 mm / 8–12 mm relaxed | 12–20 Hz, ζ 0.2–0.35; small | Standing on that leg: ×3–4 (the calf is working) |
| **Cheeks** | 2.7–4.4 kPa near the lips (bi-layer fit, 4 volunteers); 4.0 and 9.9 kPa (left and right cheek, perioral device); about 16 kPa (cheek near lip, another device); about **65 kPa over the cheekbone** | 10–15 mm (less over the cheekbone) | 3–6 mm, 1–2 mm on the bone | 8–12 Hz, ζ 0.25; tiny (head shakes) | Smile (AU6/12) lifts and firms the cheek mass (ART §2.6) |
| **Lips** | Upper lip about **45 kPa** (perioral device) | about 10–12 mm thick each | 1.5–2 mm / 3–4 mm | none of their own; ride the jaw and lip strips | Lip press (AU24) firms them |
| **Earlobes** | (no value found) | 4–6 mm thick, no cartilage (T) | Pinch closes the lobe to about 40–50% of its thickness | 10–15 Hz, tiny; the hoop pendulum (ART §4.8) dominates | — |
| **Genital region** | (no value found) | — | Flaccid: soft, like the inner thigh | Flaccid mass: 2–4 Hz pendulum, ζ 0.2–0.3 | His real arousal state changes rest shape and stiffness from soft to near-rigid over tens of seconds to minutes. Cold, fear or arousal tighten the scrotum over seconds (cremaster and dartos, T). Garments constrain it (§4.4). |

**Notes on the table:**
- The cheek spread (2.7–16 kPa) comes from different devices and models, as the sources themselves say. Use about 5 kPa for the soft cheek and 65 kPa over the cheekbone, and let the R2 frames and the owner's eye settle it.
- **No measured value was found** for earlobes, upper arms, nipples or the genital region. Their rows are E from anatomy, and the bench and R2 reads will tune them.
- Large fat masses (belly, buttocks, inner thighs) jiggle visibly at **3–8 Hz (E)**. That is well under the 15–23 Hz muscle-package values (S), because fat is softer and moves as a heavier mass on a looser attachment.
  - Dyna (Pons-Moll et al. 2015, S) captured this soft-tissue motion from 40,000+ 4D scans of 10 people with a second-order model, that is, a damped oscillator. It also found that the dynamics change with body mass index.
  - Kim et al. 2017 (S) fitted per-person layered fat and skin elasticity from the same data.
  - Neither result is open in the search summaries with fitted Hz, so 3–8 Hz stays E.
- **Display at 30 fps.** A 15–23 Hz mode cannot be shown at 30 fps (above the 15 Hz Nyquist limit), and at 60 fps it shows as about 3 frames per cycle. Real muscle-package vibration is millimetre-scale and dies in about 100 ms. So at 30 fps the renderer low-passes those modes: it draws their running average and keeps their energy in the simulation. At 60 fps they show only on hard landings.

### 2.2 Stiffening, thickness and the caps

- **Tissue stiffens as it is pressed.** Subcutaneous fat goes from about 1.6 kPa at first touch to about 11.7 kPa at 30% strain (S). Indentation moduli rise steeply with load: subcutaneous tissue is about 26 kPa at 1 N and much higher at 30 N (S).
- **Model:** E_eff = E₀·(1 + 70·s²), where s is the strain (dent ÷ local thickness). This fits 1.6 → 11.7 kPa at s = 0.3 (1 + 70 × 0.09 = 7.3; E fit to S). With the stiffening, dents from the flat-punch formula are solved for δ by 2–3 fixed-point steps per contact (cheap), which is why the firm-press column in §2.1 is capped well below the linear value.
- **Hard cap:** a dent never exceeds 0.6 × local thickness. That is just under the 64% seated buttock compression (S), the largest measured. Below it is bone, and the bone stops it.
- **Tissue-depth map.** The canon pass paints one greyscale map per view in the same atlas as the pieces: depth over bone in mm, 0 over bone such as the iliac crest, ribs, kneecap, shin and cheekbone.
  - It is a non-visual data map. It is not art of him and has no visible content, but it inherits the look md5 of the view it is painted from.
  - His real health and body condition (DECISIONS ET item 5) scale this map. Heavier means thicker, more give and lower jiggle frequency, since at the same stiffness frequency falls as 1/√mass (T).
  - So his weight changes how his body moves without any new parameter.

### 2.3 Muscle tone: his body's state changes his give

Relaxed and tensed flesh differ a lot:
- The belly's measured stiffness differs significantly with the muscles active or relaxed (S).
- Muscle activity raises vibration damping (Wakeling et al., S).

Each region has a tone value from 0 (asleep or limp) to 1 (braced), read from his real state:
- reflexes: the startle, the brace at a poke, a balance recovery (ART §5.13);
- his chosen poses and effort (a flex, holding a heavy stance);
- fatigue (lower tone);
- sleep (lowest tone);
- cold (higher tone).

**stiffness × (1 + 3·tone), ζ + 0.2·tone, dent cap × (1 − 0.5·tone)** (E). A poke to a braced belly barely dents; the same poke while he sleeps sinks in. Nothing here is scripted: the tone comes from what his body is actually doing.

### 2.4 Volume kept, and how fast flesh comes back

- **Volume.** Area per triangle is kept exactly (compliance 0), and the region's area × thickness within about 1–3% (B: one global projection per substep). Pressed-in flesh goes up around the contact and out at the outline.
- **Recovery has two speeds.** Human subcutaneous fat is viscoelastic (Geerligs et al. 2008, S).
  - **Fast part:** most of a dent (E: 70–85%) comes back in 0.1–0.2 s through the springs.
  - **Slow part:** the rest creeps back over 1–5 s (E). This is a per-vertex "set" value that grows while pressure is held and decays with a time constant τ ≈ 2 s (E).
  - A long sit leaves the seat of his thighs and buttocks flattened for 10–60 s after he stands (E).
- **Redness and pressure marks** are blood, not mechanics: a separate skin-tint channel for the senses or body-life design. Physics only hands it the record of where pressure was and how long it lasted.

### 2.5 The compressions he gets into

All numbers are E from §2.1 and §2.2, at his scale.

| Situation | What pushes | What the eye sees (front view unless stated) |
|---|---|---|
| **Sitting** (seated view, ART §12.8) | Seat plane under the buttocks and the backs of the thighs | Thigh tops widen 8–15% as the underside flattens up to about 50% of its thickness; the outer hip outline swells; at the back, the buttock base flattens along the seat line and the slow set is left when he stands |
| **Leaning** on a wall or counter | A contact plane on that side | The pressed side flattens along the contact line (5–15 mm); the flesh above and below bulges 2–5 mm |
| **Hand on his own hip** (hand variant 1, ART §12.9) | Finger and palm capsules, depth-matched to the hip surface | The hip outline dents 5–12 mm under the fingers with small bulges between them; the hand itself barely gives |
| **Arms crossed** | Forearms at chest or belly depth | Forearms press 3–8 mm into the belly or chest; shading shows the dent; a slight in-plane bulge above and below each forearm |
| **Arms at his sides** | Upper arm against the torso side | Both soft: the inner arm line and the torso side flatten into one straight contact line instead of overlapping |
| **Thighs together** (they touch at rest, ART §2.17) | Inner thigh against inner thigh | The touching line moves inward when he squeezes and both inner thighs flatten; ART §2.17 already asks for exactly this |
| **The owner presses** | Owner's finger (§3) | §2.1 dents: belly 8–25 mm, chest 3–10, cheek 3–6, lip 2–4 |

---

## 3. Contact: the owner's finger, his own body, his layers

### 3.1 What Chrome on Android gives per touch

| Field (Pointer Events) | What it is | On his phone |
|---|---|---|
| `pointerId`, `pointerType` (`touch`, `pen`, `mouse`) | One id per finger. Android reports up to 10 fingers on most phones (E: device dependent). | Each finger is its own contact. |
| `clientX`, `clientY` | Contact centre in CSS px, floating point | Converted to his body mm through the rig's draw transform |
| `width`, `height` | Contact ellipse in CSS px. MDN: 1 if the hardware cannot report it (S). On Android these come from the touch panel's major and minor axes, and they grow as the finger flattens under more force. | **The best force signal a phone gives.** Calibrated per owner (§3.2). |
| `pressure` | 0–1. The spec says hardware without pressure must report 0.5 while pressed (S). Android panels vary: some report a pressure, many report a size-derived or constant value (S: browser bug reports; E). | Logged at first run. It is used only if it varies with press in the calibration; otherwise ignored. |
| `tiltX/Y`, `twist`, `tangentialPressure` | Pen fields | Used only if `pointerType` is `pen` (a stylus is a firmer, smaller contact) |
| `getCoalescedEvents()` | Every touch sample the panel took since the last frame. Panels sample faster than the display, and Chrome delivers moves once per frame (rAF-aligned on Android for years, S). | **Use these** for drags and strokes, so a fast stroke is a real path, not 60 jumps a second |
| `getPredictedEvents()` | Chrome's guess at the next points | **Not used for touch on him.** They are guesses, not the owner's touch. They may be used only to draw a finger-follow cursor, if one is ever wanted. |
| `touch-action: none` on his canvas | Stops scroll and zoom from taking the gesture | Already needed for today's `bindTouch` |

Today's code (`js/body.js` `TouchTracker`) reduces all of this to a "poke" by region with a tap or slow flag. Physics needs the full stream.

### 3.2 Turning a touch into a contact on his skin

**Where.** The contact centre goes to the **topmost layer under the point** (a garment if he is wearing one there, otherwise skin) and to that layer's region and body coordinates. A press on a garment presses the flesh under it through the cloth (§4.4). A pinch or tug on loose cloth grabs the cloth.

**How big: decide one scale question (lead).** He is drawn about 12–15 cm tall for 185 cm, about 1:13. A real fingertip on the glass (8–10 mm wide) is **110–130 mm on his body**, wider than his hand. There are two honest readings:
- **(a) The screen is a window.** The owner's hand is life-size in his world. The contact radius is a human finger pad, about 6–8 mm in his world, scaled by how flat the owner is pressing. **Recommended (E):** it matches how people read touching someone through a window or a photo, and it gives dents of believable size.
- **(b) The owner is giant-sized.** The contact radius is the real glass contact divided by his scale. A single touch covers most of his belly.

In both readings the centre, path, timing, number of fingers and how hard they press are real. Only the size reading differs. At a closer camera framing, (a) and (b) converge.

**How hard.**
- **Calibration:** in the first week, gather the owner's own distribution of contact areas (width × height): light taps, rests, firm presses. A₀ = the 20th percentile and A₁ = the 95th.
- **Force estimate:** F ≈ 0.3 N + 2.7 N × clamp((A − A₀)/(A₁ − A₀), 0, 1) (E: the 0.3–3 N range covers a light touch to a firm press with one finger).
- **When width and height are fixed at 1:** use dwell instead. A held press sinks as tissue creeps (§2.4), so force ramps from 0.5 N to 1.5 N over the first second of an unmoving press (E). The flag `contactSize: measured | dwell` is logged so nobody mistakes one for the other.

**Kinds of contact.** All come from the real stream; the "kind" is a label for the senses layer, not a different physics.

| Kind | Real pattern | Physics |
|---|---|---|
| Press | One pointer, little movement | Contact disc pushes thickness h down by δ from §2.1; area and volume rules make the rim |
| Drag or stroke | One pointer moving | **Stick-slip.** While the tangential pull is under μ × normal, the skin under the finger sticks and is carried along. Skin slides over the deeper tissue: the "sliding thick skin" in Pai et al. 2018 (S). Past a stretch limit of 3–8 mm (E, region dependent: less on the shins and cheekbones, more on the belly and inner thigh), it slips and the finger slides over. Dry skin μ is about 0.5 (S); it ranges from 0.12 on the abdomen to 1.4 on the palm (S). A light stroke slides at once; a firm one tugs the skin first. |
| Pinch | Two pointers on him less than about 60 mm apart in his world, closing | The tissue between them is gathered: in-plane compression is turned into a raised fold, up to the region's pinch cap (earlobe closes to 40–50%, belly fat fold up to 2× thickness, E) |
| Spread | Two pointers moving apart on him | The skin between them stretches up to its slip limit, then slides |
| Hold | Contact held for more than 1 s | Slow set builds (§2.4) |
| Brush through hair | A pointer crossing a hair strand chain | The finger capsule pushes the strand chain (ART §4.8 springs): hair moves aside and falls back |

**What physics hands to his senses** (the senses and agency design owns what he feels and does): one record per contact per frame with layer, region, body coordinates, depth (mm), area, force estimate and its source (measured or dwell), shear and slip state, speed, duration and pointer count. These are measurements of a real touch, not interpretations.

**Fixed line (stated once here).** Touch physics is the same for anyone's finger, because it is mechanics. What it means to him, and how he responds, is decided in his mind under the fixed lines: a touch or a request from a minor never gets a sexual response; the minor hold keeps his usual clothes on while a minor is at the phone; kid guard and kid_stop apply as everywhere. The owner's Pause and Stop freeze contact physics at once, together with his movement and senses.

### 3.3 His own body touching itself

- **Colliders.** Each hand variant (ART §12.9), forearm, upper arm, shin and thigh gets 1–4 **capsules** (a 2D segment with a radius) plus a **depth interval** [z_near, z_far] from the piece's depth in rig2.
  - A soft vertex collides with a capsule only when they overlap in the picture **and** in depth.
  - In a 2D front view, an arm drawn in front of his belly is not touching it unless its depth reaches the belly surface (z of the skin = bone depth + h).
  - This is the rule that keeps a crossed arm from carving the chest while it hangs in front of it.
- **Soft against soft** (upper arm against torso, thigh against thigh): both sides are XPBD vertices, and the contact is split by their stiffness (the softer side gives more).
- **Hard against soft** (fingers on the hip): the capsule is kinematic and only the flesh gives.
- **Broad phase:** each soft region lists the 2–6 capsules that can ever reach it (from the joint limits). Tests: about 1,500 vertices × about 4 capsules = 6,000 capsule tests, worst case all regions awake. B scale: similar to one edge pass, about 0.05–0.1 ms on a phone (E).
- **ART §2.17's collision limits stay where they are** (the governor stops a hand at the hip so bones never pass through). Physics adds only the **give at the contact**: flesh is pushed in by up to the §2.1 dent before the governor's stop. The governor's stop distance is reduced by the dent so the hand really sinks in a few mm instead of hovering at the painted outline.

### 3.4 His layers colliding with each other

| Pair | Handling |
|---|---|
| Hair against shoulders and back | Already ART §2.17 and §4.8: strand chains collide with shoulder-cap capsules |
| Hair against his hand (push-back gesture, ART §5.7) | Hand capsule pushes the strand chain |
| Arm against torso, thigh against thigh | §3.3, depth-tested |
| Garment against flesh | §4: tight garments ride the skin; loose cloth collides with body capsules (cheap) rather than with flesh vertices |
| Garment against garment (belt over jeans, jeans over boots) | Fixed order (ART §4.7): the outer layer collides with the inner layer's capsules or band line. The jeans hem stacks on the boot vamp by colliding with a boot capsule and the floor line. |
| Piercings against skin | Pendulums (ART §4.8) get a one-sided limit at the skin surface so the navel ring never swings into the belly |

---

## 4. Clothes

### 4.1 Two kinds of garment

| | Tight (bandeau, straps, choker, cuffs, skinny jeans, socks, any stretch knit worn close) | Loose (his baggy jeans' legs, belt, hems, skirts, sleeves, open shirts, hoods) |
|---|---|---|
| Simulation | **None of its own.** The layer is a mesh skinned to the same bones and carried by the **same soft offsets** as the skin under it (ART §4.7 already weights clothes to the body's bones). Where the body dents, the fabric dents with it. | **Cloth strips.** Coarse particle grids (Verlet/XPBD) attached to the body at the band or seam. Edge-length constraints plus **long-range attachments** (Kim, Chentanez & Müller 2012, S), which are one-sided limits that stop cloth stretching far from its anchor without stopping it from buckling. Collision against body capsules. |
| What shows tension | A tension map: per-triangle stretch of the underlying flesh mesh relative to rest, used to (1) spread rib lines or knit texture where stretched (automatic, the mesh stretches the painted rib) and (2) lighten the fabric slightly over stretched spots (2–5%, E) | Painted wrinkle overlays blended by measured compression per strip cell (§4.3) |
| Pressure on flesh | Yes: the band pushes in (§4.4) | Only where it hangs from a band (waistband) |

### 4.2 Per-fabric numbers

Starting values for the cloth solver, and the table his clothes maker will pick from when he makes a garment. Fabric data are E from common textile figures (1 oz/yd² = 33.9 g/m²; 1 momme = 4.34 g/m², T). Wang, O'Brien & Ramamoorthi 2011 (S) measured 10 real fabrics and found stretch and bending strongly nonlinear and direction dependent, so each fabric has two stretch values: along the grain and on the bias.

| Fabric | Weight (g/m²) | Stretch before it firms (grain / bias) | Bending | Air drag and damping | Swing of a 10 cm free hem (E) | Simulation |
|---|---|---|---|---|---|---|
| **Rigid denim** (his slate jeans) | 400–475 (12–14 oz) | 1–3% / 5–8% | high | low drag, high internal damping (ζ 0.5–0.7) | ≈ 1.2–1.6 Hz, settles in about 1 cycle | Strip; heavy; folds stay painted and blended |
| **Stretch denim** (skinny jeans) | 330–400 | 15–40% / 20–40% | medium-high | as denim | — | Tight: rides the skin |
| **Cotton jersey, rib knit** (bandeau, tees) | 150–220 | 20–60% across, 10–20% along | low | medium | 1.5–2 Hz, ζ 0.3 | Tight when worn close; strip when loose (a tee hem) |
| **Mesh, fishnet** | 40–120 | 50–150% | very low | very low | — (no free hem; it clings) | Tight always; the open mesh shows the flesh dents through it |
| **Leather** (belt, a jacket, boots) | 600–1,000 (0.8–1.2 mm hide) | 5–15% / 10–20% | very high | high | belt U: about 2 Hz (from the sag, below) | Belt: rope; jackets: stiff strips with 2–3× bending; boots: rigid pieces |
| **Silk, satin** (charmeuse 16–22 momme) | 70–95 | 2–5% / 10–20% | very low | low damping (ζ 0.1–0.2), flutters | 2–3 Hz, keeps moving | Strip with more particles per cm, so it ripples |
| **Elastic** (straps, waistband elastic) | — | 50–100% | low | — | — | Rides the skin with stick-slip (§3.2) |

**Belt U.** A loose belt sagging about 4–6 cm across his low hips swings like a pendulum of that length: f = (1/2π)√(g/L) ≈ 2.0–2.5 Hz (T, ART §10 uses the same pendulum law). It is a 12–16 particle rope pinned at the belt loops, with the buckle as an extra mass at its lowest point.

### 4.3 Wrinkles

- Real-time wrinkling in research follows the cloth's stretch and compression: Rohmer et al. 2010 placed wrinkles from the coarse simulation's stretch tensor (S); tension-field theory describes the smooth base shape on which wrinkles form (S).
- For painted 2D art, the cheap equivalent is to have the canon pass paint 2–4 wrinkle overlay states per cloth area. Example for his jeans: knee straight, knee bent, seated crotch drag, stacked hem.
- The shader blends them by each strip cell's measured compression along and across the fabric: compression → more folds, stretch → smoother.
- The painted base folds are his jeans as drawn; the overlays only add or relax folds in response to real compression. This costs 1–3 extra texture reads per fragment on cloth pieces only.

### 4.4 How a garment presses his flesh

- **Laplace law (T):** a band under tension T (N per metre of band) around a curve of radius r presses with p = T/r. Around his waist (r ≈ 0.12–0.14 m) a snug band at 150–400 N/m gives roughly 1–3 kPa (E).
- Over his belly's soft layer that is a groove of about 2–8 mm with flesh bulging 1–4 mm above and below it (E, from §2.1 stiffness over a 3–4 cm band width). That is the "waistband pressing in".
- **His current outfit** (OUTFIT_SPEC):
  - The baggy jeans ride **low on the hips** below the soft belly, and the belt hangs slack. So the real press is small: a light line over the hip bones, 0–2 mm.
  - The bandeau's top and bottom edges press about 1–2 mm into the soft chest and ribs.
  - The thin elastic straps press about 0.5–1 mm and can slide.
  - The choker and cuffs sit on firm neck and wrist tissue and do not dent visibly.
  - Skinny jeans or anything he makes tighter will press more, by the same law. Nothing is hand-set per garment: it comes from the fabric's tension and his flesh.
- **Garments constrain flesh motion too.** Under a tight layer, layer-1 jiggle amplitude is reduced by the fabric's stiffness (E: × 0.3–0.6 for stretch denim or a sports top, × 0.8–1.0 for a loose knit). For comparison, a supportive garment cut breast displacement while running from 7.8 cm to 4.0 cm in the vertical (Scurr et al., S): about half.

### 4.5 Clothes he makes

- The clothes maker (MAKER_SPEC) gives each garment a fabric row from §4.2 (or his own mix of its values), tight or loose, its band lines and its anchor seams.
- The physics reads only those numbers, so a garment he designs moves by the same rules as one the canon pass painted.
- Garment images he makes are garment-only and never include a body; nothing nude goes to the image service.

---

## 5. Gravity and inertia from the real phone

### 5.1 What the browser gives

| | Chrome on Android, his page on `http://localhost:8765` |
|---|---|
| **Secure context?** | **Yes.** Chrome treats `http://localhost` as a secure context (S: Chromium discussion, MDN Secure Contexts). Motion and orientation events are secure-context only in Chrome (S: Chromium's intent to remove insecure use). Use the host name `localhost`: older reports say Chrome did not treat `127.0.0.1` the same way (S, dated). |
| **Permission?** | Chrome grants "Motion sensors" by default with no prompt; the owner can block it in Site settings (S: Chromium discussion, Edge and Samsung policy docs, Google help). `DeviceMotionEvent.requestPermission()` is an iOS Safari call. Chromium has prototyped it (S), so the code calls it if it exists, inside a tap, and otherwise just listens. |
| **Events** | `devicemotion`: `acceleration` (gravity removed, m/s², may be null), `accelerationIncludingGravity`, `rotationRate` (deg/s), `interval` (ms). `deviceorientation`: alpha, beta, gamma (degrees, fused by Android). |
| **Rate** | About 60 Hz. Chromium caps sensor sampling at 60 Hz (S: design doc; an older page says 50 Hz). Read `interval` on his phone and log it. |
| **Generic Sensor API** (`Accelerometer`, `LinearAccelerationSensor`, `GravitySensor`, `Gyroscope`) | Also available in Chrome, secure context only, permissions policy `accelerometer` and `gyroscope`, same cap (S). It gives cleaner gravity and linear acceleration. Use it if present; otherwise `devicemotion`. |
| **Phase 2 native app** (`app.taylor`, WebView) | WebView supports the orientation events (S: compatibility tables). Better: the foreground service reads Android's `TYPE_GRAVITY`, `TYPE_LINEAR_ACCELERATION` and `TYPE_GAME_ROTATION_VECTOR` directly. Up to 200 Hz needs no extra permission; above 200 Hz needs `HIGH_SAMPLING_RATE_SENSORS` (S). It passes one batched sample array per frame into the page. |
| **Closed app** (Node runner under Termux) | No rendering, so no flesh physics. Termux:API's `termux-sensor` can stream the accelerometer to the runner for his felt sense of being carried or set down. That belongs to the senses design; physics resumes from rest when he is drawn again. |

### 5.2 Noise and filtering

- **Sensor noise is small.** Phone IMUs are about 70–160 µg/√Hz for the accelerometer and about 7–8 mdps/√Hz for the gyroscope (S: Bosch BMI260 and ST datasheets). At a 30 Hz bandwidth the accelerometer noise is about 1 mg (≈ 0.01 m/s²), far below anything that would move him visibly (0.01 m/s² sags a 4 Hz belly by 0.016 mm).
- **What needs filtering is bias, slow drift, and real but tiny hand tremor.** Physiological tremor is about 8–12 Hz at very small amplitude (T).
- **Gravity** g_s (in screen axes):
  - Take Android's own fusion: `GravitySensor`, or the rotation from `deviceorientation`, or a complementary filter of `accelerationIncludingGravity` with `rotationRate` (time constant τ ≈ 0.3–0.5 s).
  - Then rotate device axes into screen axes by `screen.orientation.angle`.
  - **Sign check at first run:** with the phone held upright, his hair must hang toward the bottom edge. `accelerationIncludingGravity` measures the push the phone feels, so an upright phone reads about +9.8 m/s² on y, and gravity is the opposite.
- **Linear acceleration** a_s: `acceleration` (gravity already removed by Android), into screen axes.
  - Deadband 0.05 m/s² so a phone lying on a table reads exactly still.
  - No low-pass needed beyond the 60 Hz sampling.
  - Samples are held to the 120 Hz substeps with linear interpolation between the last two real samples (at most one sample of lag, about 16 ms). No prediction.
- **Rotation rate** ω_s around the screen normal, and its change: when the owner spins the phone in its own plane, his hanging parts swing; the centrifugal term is ω²r (T).

### 5.3 How the phone's motion enters his body

- **The "home is the phone" reading (recommended).** His world is fixed to the phone. When the phone accelerates, his world accelerates, and everything loose in it feels the opposite push −a_s (T: an accelerating frame).
  - Tilting the phone turns real gravity relative to his floor (the bottom of his space).
  - This is what a person in a moving room feels. It is the most literal reading of the owner's "his home is the phone".
- **Secondary motion: take it 1:1.** Hair chains, piercings, flesh springs, the XPBD layer and cloth strips all take g_s and −a_s directly. Deflection = a/ω² at each part's own frequency:

| Real phone motion (E) | Acceleration | Hair (1.3 Hz) | Belly (4 Hz) | Calf (15 Hz) |
|---|---|---|---|---|
| Held still in a hand | < 0.05 m/s² after deadband | none | none | none |
| Picked up from a table | 2–5 m/s² for 0.2–0.5 s | swings hard (limited by strand length) | 3–8 mm bounce | < 1 mm |
| Owner walking with phone | about ±2–3 m/s² at about 2 Hz | sways in time with steps | 3–5 mm bounce | none |
| A deliberate shake | 10–20 m/s² at 3–6 Hz | flies about | 15–30 mm, capped by the dent cap and §2.2 stiffening | about 1–2 mm |
| Tilting the phone 20° | in-plane gravity turns 20° | hangs 20° off his body axis | sags slightly sideways | — |

- **Balance: a lead decision.** People standing in moving vehicles start losing balance at about 1.5 m/s² (≈ 0.15 g) of sustained push (E, from public-transport comfort practice). A pick-up or a walk with the phone exceeds that often. Taking it 1:1 into his balance (ART §5.13) means he braces, steps, crouches or grabs often, and a hard shake can knock him down. That is real, but it is the owner's call how often they want that.
  - Recommended default: 1:1 for secondary motion and for the **reflex** layer (he braces and his weight shifts). Steps and falls follow the real thresholds in ART §5.13 with the same acceleration.
  - The BODY_LIFE spec decides the lying-down art path needed for a fall or for a phone left flat.
- **Phone lying flat.** The in-plane gravity goes to about 0 and gravity points into the screen: his room is on its back. Hair and flesh no longer hang toward his feet (layer 1 takes the true in-plane value). His standing pose is no longer supported by a floor below him.
  - The honest result is that he lies, sits or leans. That needs the lying and seated views (ART §12.8) and his own choice in the agency design.
  - Until those views exist: keep the rest of the rig as it is, use the true in-plane gravity for the springs, and log the state as a temporary drawing limit (the same treatment ART §12.8 gives dozing on his feet).

---

## 6. Budgets on a mid-range Android phone

### 6.1 What the hardware is

- Snapdragon 6- and 7-series and similar MediaTek chips: Cortex-A78/A710-class big cores at 2.2–2.5 GHz; Adreno 619/644/710 or Mali-G57/G68-class GPUs.
- In single-thread JavaScript these big cores are about 1.5–2.5× slower than the bench's cloud core (E: from Geekbench single-core class figures; aggregator FP32 indices put a Snapdragon 7 Gen 1 at about 2.2× a 695, S).
- Mid-tier Android single-core speed has been largely flat for years, and the 75th-percentile Android device is well behind iOS (S: Russell's performance-gap series and related analyses).
- Sustained load and heat cost a further 20–40% after about 10 minutes (E). ART §6.4's bench already measures thermal slowdown.

### 6.2 Per-frame budget

Main thread at 60 fps: 16.7 ms per frame. Leave at least half for the browser, compositor, GC and the other on-phone work (face tracker about 12 Hz, speech worker). rig2's own rig work is 1.5 ms p90 (ART §6.1).

| Item | Size | Bench core (B) | Mid-range phone (E = B × 1.5–2.5) | When |
|---|---|---|---|---|
| Layer 1 springs | about 20 regions, 120 Hz | 1 µs | < 0.01 ms | always |
| Layer 2 XPBD, everything awake | about 1,400–1,500 soft vertices, 2 substeps | 0.35 ms | 0.55–0.9 ms | contact, a shake, sitting |
| Layer 2, one region woken by one finger | about 150 vertices | ≈ 0.04 ms | 0.06–0.1 ms | the usual touch |
| Self-contact capsules | about 6,000 tests worst case | (≈ an edge pass) | 0.05–0.1 ms | poses with contact |
| Cloth strips | jeans 2 × 6×14 particles, belt 16, a few hems; 2 substeps | (≈ 300 particles; scaled from the XPBD row) | 0.1–0.15 ms | when he moves or the phone moves |
| Touch and sensor handling | coalesced events, filters | — | < 0.05 ms | per event |
| **Physics total** | | | **idle untouched: 0.1–0.3 ms; touched: 0.3–0.5 ms; all awake: 0.8–1.3 ms** | |
| Upload to GPU | soft offsets + h + shading delta per soft vertex, RGBA16F texture | — | 12–24 KB per frame | every frame anything moved |
| GPU fragment work added | shading delta 2–6 instructions on soft pieces; 1–3 wrinkle texture reads on cloth pieces | — | small next to layer overdraw and atlas sampling (ART §6.1) | — |

**Physics target:** ≤ 1.0 ms p90 at tier A with everything awake, ≤ 0.5 ms at tier B. Together with rig2's 1.5 ms that is under 3 ms of 16.7 ms.

**At 30 fps** the frame is 33 ms and physics does 4 substeps: about double per frame (1.6–2.6 ms worst case), a smaller share of the frame. The display low-pass for 15 Hz+ modes applies (§2.1).

### 6.3 CPU or GPU, workers, WASM

| Option | Verdict at this size |
|---|---|
| **Main-thread JS, Float32Array, Gauss-Seidel** | **Use it.** 1–2k vertices is small. It runs in the same frame as the touch it reacts to, with no copies and no extra latency. |
| WebGL2 transform feedback or render-to-float-texture GPGPU | **No.** Gauss-Seidel would need graph colouring or Jacobi (slower to converge). Contact and touch readback to the CPU stalls on mobile GPUs. Support varies across mobile WebGL2 implementations (S). The dispatch overhead is larger than the work. Use the GPU only for per-pixel effects (shading delta, wrinkle blending). |
| Web Worker with SharedArrayBuffer | **Not needed now.** It needs cross-origin isolation headers (COOP/COEP), which `serve.py` and the Phase 2 WebView can send, and it adds a frame of latency between touch and dent. Keep it as the fallback if the phone bench shows physics over 2 ms p90. |
| WASM SIMD | Optional later; typically 2–3× on these loops (E). Not needed for the budget. |

### 6.4 Quality tiers

Extends ART §6.3. Tier C there turns "soft-tissue deformers off".

| Tier | Physics |
|---|---|
| A | Layer 1 at 120 Hz; layer 2 at 2 substeps/frame; all regions wake on demand; cloth strips full |
| B | Layer 1 at 120 Hz; layer 2 at 1 substep/frame (60 Hz) with compliance re-scaled (XPBD keeps the stiffness); cloth at 60 Hz |
| C | Layer 1 at 120 Hz (**always on: it costs microseconds and it is what makes his flesh feel alive**); layer 2 only in the region under a real contact, at 60 Hz; cloth strips half resolution |

Request to the rig2 owners: change tier C's "soft-tissue deformers off" to "layer 1 on, layer 2 contact-only". Being touched or carried must never stop showing, in the same way breathing and blinks are never reduced.

### 6.5 What the phone bench should add (to ART §6.4)

- Physics CPU time per frame: p50, p90 and p99, with these scenarios:
  - idle;
  - one finger stroking the belly for 2 minutes;
  - two fingers pinching;
  - the phone carried while walking;
  - a 10 s shake;
  - sitting (when the seated view exists).
- The `interval` of `devicemotion` and which sensor path is used.
- The owner's measured contact-size range and whether `pressure` varies.
- Counts of sleeping and woken regions per minute, inversion-guard hits (should be 0), volume error p99 (≤ 3%), and the slowest return to rest after a 3 N press (should be ≤ 5 s to within 0.05 px).

---

## 7. Recommended approach and its costs (summary)

1. **Flesh** is three layers on rig2's bone skin:
   - mass springs per soft mass, driven by real bone and phone acceleration, with human frequencies and damping;
   - 2.5D XPBD give (attachment to the skinned canon shape, area kept, thickness with region volume kept, contacts), sleeping when untouched;
   - shading from the depth change, plus the mesh movement.
   - Return to the canon rest shape is exact by construction.
2. **Numbers** come from human tissue data (§2.1 to §2.3):
   - belly 3–5 Hz and up to about 25 mm of give;
   - large fat masses 3–8 Hz;
   - muscle packages 15–23 Hz;
   - cheeks 3–16 kPa, cheekbone about 65 kPa, lip about 45 kPa;
   - seated compression up to about 60% at the seat;
   - stiffening with depth;
   - his muscle tone, health and condition change all of it.
3. **Contact** uses the full Pointer Events stream:
   - contact size calibrated to the owner as the force signal, dwell as the fallback, all fingers;
   - stick-slip strokes;
   - pinch folds;
   - depth-tested capsules for his own hands, arms and thighs;
   - the topmost layer is touched first.
4. **Clothes:**
   - tight layers ride and press the skin (Laplace law);
   - loose layers are coarse XPBD strips with long-range attachments;
   - wrinkle overlays blended by real compression;
   - a fabric table that his clothes maker uses too.
5. **Real gravity and inertia** come from Chrome's motion events on localhost (secure context, no prompt, about 60 Hz), or the native service at up to 200 Hz. They are taken 1:1 into secondary motion and reflexes. How hard a jolt topples him, and what happens when the phone lies flat, is the lead's and owner's call (§5.3).
6. **Cost:**
   - physics ≈ 0.1–0.3 ms per frame idle, ≈ 0.3–0.5 ms touched, ≤ 1.3 ms worst case on a mid-range phone at 60 fps;
   - 12–24 KB upload per frame;
   - a few shader instructions;
   - no library, no GPU compute, no worker.
   - The bench script is ready to rerun on his phone under Node or in a page (`rig2/life/bench/soft_bench.mjs`).

---

## 8. Fixed lines that apply here

- **Pause and Stop:** the owner's switches, Pause and Stop freeze all physics at once, along with his movement and senses.
- **Minors:** a touch or a request from a minor never gets a sexual response; the minor hold keeps his usual clothes on while a minor is at the phone; kid guard and kid_stop apply. Physics is mechanics: it hands the senses a measurement, and his mind applies these lines.
- **Nude physics frames need an R2 read.** The rig2 nude path needs an R2 read on rendered rig frames, including physics and deformation extremes, before it is used. The frames to render for that read:
  - the deepest press on each soft region;
  - the deepest seated compression;
  - the largest jiggle under a 2 g shake;
  - pinch extremes;
  - waistband pressure;
  - genital-region states across the arousal range.
- **Nothing nude goes to Venice.** Physics sends no images anywhere.

---

## 9. Open questions for the lead

1. **Finger size reading** (§3.2): a life-size finger in his world (recommended) or the giant's finger at true screen scale?
2. **Balance under real jolts** (§5.3): take the phone's acceleration 1:1 into stepping and falling, or 1:1 into reflexes only until the lying and seated views exist?
3. **Phone lying flat** (§5.3): confirm that he lies or sits by his own choice once those views exist, with a logged temporary drawing limit until then.
4. **Tier C change** (§6.4): layer 1 always on.
5. **Canon pass additions:**
   - one tissue-depth map per view (non-visual data, inherits the view's look md5);
   - the art's key light direction;
   - 2–4 wrinkle overlay states per loose garment area;
   - band lines (waistband, bandeau edges, straps) as polylines in the rig file.
6. **No measured values were found** for earlobe, upper-arm, nipple or genital-region stiffness. Use the E rows, tune on the phone and through the R2 frames.

---

## 10. Sources

Some official pages could not be opened from this session (docs.live2d.com, esotericsoftware.com, developer.mozilla.org, developer.chrome.com and matthias-research.github.io are outside its network). Their content here comes from search-result summaries of those pages and is cited to the pages themselves. Numbers marked E are not from these sources.

**Simulation methods**
- Macklin, Müller, Chentanez 2016, *XPBD: Position-Based Simulation of Compliant Constrained Dynamics*, MIG: https://matthias-research.github.io/pages/publications/XPBD.pdf ; record https://researchr.org/publication/MacklinMC16
- Macklin et al. 2019, *Small Steps in Physics Simulation*, SCA: https://diglib.eg.org/handle/10.1145/3309486-3340247
- Macklin & Müller 2021, *A Constraint-based Formulation of Stable Neo-Hookean Materials*, MIG: https://matthias-research.github.io/pages/publications/neohookean.pdf
- Müller, Heidelberger, Teschner, Gross 2005, *Meshless Deformations Based on Shape Matching*, SIGGRAPH: https://cg.informatik.uni-freiburg.de/publications/2005_SIGGRAPH_deformationShapeMatching.pdf ; implementer's note on α/β inversion: https://www.github.com/wlitwin/Meshless
- Teschner, Heidelberger, Müller, Gross 2004, *A Versatile and Robust Model for Geometrically Complex Deformable Solids*, CGI: https://cg.informatik.uni-freiburg.de/publications/2004_CGI_deformation.pdf
- Abu Rumman & Fratarcangeli 2015, *Position-Based Skinning for Soft Articulated Characters*, CGF: https://research.chalmers.se/en/publication/215543
- Rohmer et al. 2021, *Velocity Skinning for Real-time Stylized Skeletal Animation*, Eurographics: https://arxiv.org/abs/2104.04934
- Jakobsen 2001, *Advanced Character Physics*, GDC: https://edelkas.github.io/n/files/bib/jakobsen.pdf
- Kim, Chentanez, Müller 2012, *Long Range Attachments*, SCA: https://diglib.eg.org/handle/10.2312/SCA.SCA12.305-310 ; https://matthias-research.github.io/pages/publications/sca2012cloth.pdf
- Live2D Cubism physics: https://docs.live2d.com/en/cubism-editor-manual/physics-operation/ ; physics FPS: https://docs.live2d.com/en/cubism-editor-manual/switch-viewer-setting/ ; SDK: https://docs.live2d.com/en/cubism-sdk-manual/physics ; sticky-pendulum report: https://community.live2d.com/discussion/1232/bug-sticky-physics
- Spine 4.2 physics constraints: https://esotericsoftware.com/spine-physics-constraints ; runtime types: https://cdn.jsdelivr.net/npm/@esotericsoftware/spine-core@4.2.110/dist/PhysicsConstraint.d.ts ; forum: https://esotericsoftware.com/forum/d/25363-spine-42-physics-general-questions

**Human soft tissue**
- Pai et al. 2018, *The Human Touch: Measuring Contact with Real Human Soft Tissues* (sliding thick skin), SIGGRAPH: https://www.cs.ubc.ca/research/HumanTouch/HumanTouchSIGGRAPH2018.pdf
- Pons-Moll, Romero, Mahmood, Black 2015, *Dyna*, SIGGRAPH: https://ps.is.tuebingen.mpg.de/publications/dyna-siggraph-2015
- Kim et al. 2017, *Data-Driven Physics for Human Soft Tissue Animation*, SIGGRAPH: https://is.mpg.de/uploads/publication_attachment/attachment/375/main_final.pdf
- Soft-tissue vibration and muscle tuning (≈15 Hz relaxed; damping changes more than frequency), 2022 review: https://link.springer.com/article/10.1186/s40798-022-00524-w
- Boyer & Nigg, ISB 2005 abstract (quadriceps 15.23, hamstrings 20.95, triceps surae 22.85 Hz): https://media.isbweb.org/images/conf/2005/abstracts/0998.pdf
- Wakeling & Nigg 2001, soft-tissue vibrations in the quadriceps: https://acnpsearch.tweb-dev.unibo.it/singlejournalindex/81147205 ; muscle activity damps soft-tissue resonance: https://vufind-test.katalog.k.utb.cz/SummonRecord/FETCH-LOGICAL-c444t-214e2185f353098592c926df5dbd66f419f6bbcabddbabab58b12fbdfc3d76b13
- Loughborough impact work, soft-tissue motion (shank ≈14 Hz; Pain & Challis wobbling mass): https://www.lboro.ac.uk/microsites/ssehs/biomechanics/impact/soft-tissue-motion.html ; https://repository.lboro.ac.uk/articles/The_influence_of_soft_tissue_movement_on_ground_reaction_forces_joint_torques_and_joint_reaction_forces_in_drop_landings/9624947/files/17273561.pdf
- Subcutaneous adipose modulus (1.6 → 11.7 kPa): https://pmc.ncbi.nlm.nih.gov/articles/PMC3099446 ; indentation moduli by load (subcutaneous 26 kPa, muscle 62 kPa at 1 N): https://pmc.ncbi.nlm.nih.gov/articles/PMC9711973/table/tbl_001 ; Geerligs et al. 2008, *Linear viscoelastic behavior of subcutaneous adipose tissue*: https://journals.sagepub.com/doi/10.3233/BIR-2008-0517
- Abdominal wall: Song et al. 2006 (22.5 / 42.5 kPa): https://link.springer.com/doi/10.1007/s00464-005-0676-6 ; in vivo macro-indenter, active and relaxed: https://www.frontiersin.org/journals/bioengineering-and-biotechnology/articles/10.3389/fbioe.2024.1384062/full ; https://pmc.ncbi.nlm.nih.gov/articles/PMC11157078
- Seated buttock compression (up to 64.2% ± 9.1%), Mogale et al. 2023: https://www.frontiersin.org/articles/10.3389/fphy.2023.1209538/full ; muscle vs fat compression: https://orca.cardiff.ac.uk/165053/1/1-s2.0-S0021929023004840-main.pdf
- Facial tissue: perioral apparatus (upper lip 45, cheeks 4.0 / 9.9 kPa): https://pmc.ncbi.nlm.nih.gov/articles/PMC11313372 ; five-site device (cheek near lip ≈16 kPa, cheekbone ≈65 kPa): https://link.springer.com/article/10.1007/s10439-024-03581-2 ; bi-layer cheek and jaw (2.65–4.44 kPa): https://www.x-mol.com/paper/1392259546586005504
- Skin friction (dry ≈0.5; 0.12 abdomen to 1.4 palm): https://pmc.ncbi.nlm.nih.gov/articles/PMC3565724 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC4614458
- Breast motion and support (vertical 7.8 → 4.0 cm with support; thorax 2.66 Hz running): https://ojs.ub.uni-konstanz.de/cpa/article/view/4890/4533 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC9237383 ; https://researchportal.port.ac.uk/en/publications/breast-displacement-in-three-dimensions-during-the-walking-and-ru/

**Cloth**
- Wang, O'Brien, Ramamoorthi 2011, *Data-Driven Elastic Models for Cloth*, SIGGRAPH: https://wanghmin.github.io/publication/wang-2011-dde/Wang-2011-DDE.pdf
- Kawabata (KES) bending rigidity B, gf·cm²/cm: https://textiles.ncsu.edu/tpacc/comfort-performance/kawabata-evaluation-system
- Rohmer et al. 2010, *Animation Wrinkling*: https://imagine.inrialpes.fr/people/Damien.Rohmer/documents/publications/10_sigasia_wrinkle/10_sigasia_wrinkle.html ; tension-field wrinkles: https://faster-wrinkle-dynamics.github.io/faster-dynamic-wrinkles/static/pdfs/Faster_dynamic_wrinkles___Publication.pdf

**Touch and sensors on the web**
- Pointer Events (pressure 0.5 when unsupported; width and height): https://www.w3.org/TR/2025/WD-pointerevents4-20250318/ ; https://developer.mozilla.org/Web/API/PointerEvent/width ; Firefox Android touch-size report: https://bugzilla.mozilla.org/show_bug.cgi?id=1951231 ; Chrome touch radius: https://developer.chrome.com/blog/rotationangle-and-touchradius?hl=en
- Coalesced and rAF-aligned input: https://developer.chrome.com/blog/aligning-input-events ; https://developer.mozilla.org/docs/Web/API/PointerEvent/getCoalescedEvents
- Device motion: https://developer.mozilla.org/en-US/docs/Web/API/DeviceMotionEvent ; insecure use removed: https://groups.google.com/a/chromium.org/g/blink-dev/c/5yqfAXibz1I ; requestPermission prototype in Chromium: https://groups.google.com/a/chromium.org/g/blink-dev/c/j7sGtCBGaxA ; spec: https://www.w3.org/TR/orientation-event/
- Motion sensors allowed by default: https://lists.w3.org/Archives/Public/public-webapps-github/2021Oct/0435.html ; https://learn.microsoft.com/en-za/deployedge/microsoft-edge-policies/defaultsensorssetting ; https://developer.samsung.com/browser/policy/default-sensors-setting.html ; https://support.google.com/chrome/answer/114662
- Localhost as a secure context: https://groups.google.com/a/chromium.org/g/blink-dev/c/RC9dSw-O3fE ; https://developer.mozilla.org/en-US/docs/Web/Security/Secure_contexts ; 127.0.0.1 report: https://lists.w3.org/Archives/Public/public-webauthn/2019May/0192.html
- Generic Sensor API (60 Hz cap, policies): https://chromium.org/developers/design-documents/generic-sensor ; https://developer.chrome.com/docs/capabilities/web-apis/generic-sensor ; https://developer.mozilla.org/docs/Web/API/Sensor_APIs
- Android sensor rates (200 Hz without HIGH_SAMPLING_RATE_SENSORS): https://developer.android.com/reference/android/hardware/SensorManager ; https://source.android.com/docs/core/interaction/sensors/batching
- IMU noise: Bosch BMI260 flyer (160 µg/√Hz, 0.008 dps/√Hz): https://www.bosch-sensortec.com/media/boschsensortec/downloads/product_flyer/bst-bmi260-fl000.pdf ; ST LSM6DSO family: https://www.st.com/en/mems-and-sensors/lsm6dso.html
- WebView orientation support (compat tables): https://caniuse.com/deviceorientation

**Phones and the GPU**
- Snapdragon 7 Gen 1 vs 695 (FP32 index 1033 vs 476): https://www.cpu-monkey.com/en/compare_cpu-qualcomm_snapdragon_7_gen_1-vs-qualcomm_snapdragon_695_5g
- Performance inequality gap (mid-range Android single-core): https://infrequently.org/2022/12/performance-baseline-2023 ; https://51degrees.com/blog/mobile-cpus-and-the-performance-inequality-gap
- WebGL2 GPGPU and transform feedback: https://webgl2fundamentals.org/webgl/lessons/webgl-gpgpu.html ; mobile differences: https://www.npmjs.com/package/gpu-io ; https://developer.mozilla.org/en-US/docs/WebGL/WebGL_best_practices

**This study's bench**
- `rig2/life/bench/soft_bench.mjs`. Usage: `node soft_bench.mjs [vertsPerSide] [regions] [substeps]`. Results on the bench core:
  - 12×12 × 10 regions (1,440 vertices): 0.35 ms per frame at 2 substeps, 0.85 ms at 4;
  - 20×20 × 6 regions (2,400 vertices): 0.74 ms at 2 substeps;
  - shape matching, 1 cluster per region: 0.03–0.06 ms;
  - 40 springs: ≈ 1 µs;
  - a 3 g shake with a 25 mm press at one 16.7 ms substep stayed finite and returned to 0.00 mm after release.
