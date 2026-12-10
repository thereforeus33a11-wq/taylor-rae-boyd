# Taylor's face, built to really move: design for the articulated 2D face (rig2)

Scope: his face on the phone (2D, WebGL), drawn from his new art `new_body/detail/v4/T8_E2.png` (1936×2903, front view). Every limit is set in real units (mm, degrees, ms), so a later 3D head can read the same table. The body, hands, arms and legs are a separate design. This file covers the face, the eyes, the mouth, the camera gaze and the feelings that drive them.

Inputs: `rig2/STUDY_RIG.md` (what the rig does today and the parts list), `rig2/ANATOMY.md` (human limits with sources), `rig2/OWNER_EXPRESSIONS.md` (the owner's 11 references as face moves; the pictures were not opened), `new_body/detail/mouth/MOUTH_SPEC.md` and `measure/measure.json` (mouth geometry, fangs), `new_body/detail/EYES_SPEC.md` and `v3/BUILD_EYES3.md` (eye geometry), `rig2/study/s/face_grid.png` (gridded face crop), `taylor/live/js/{body,eyes,feel,piper}.js` (what carries over).

---

## 0. The short answer to the owner

- **Today** his face is mostly pictures swapped and faded into each other. Only the irises really move (STUDY_RIG §1.1).
- **With this design** there are no expression pictures. His face is cut into parts: brows, upper and lower lids, eyeballs, cheeks, nose, both lips, both lip corners, jaw, teeth and tongue. About 60 numbers move those parts every frame.
  - **Each number has a human limit.** It is taken from real anatomy, then turned into pixels on his drawn face.
  - **Each number has a speed limit.** Nothing on his face moves faster than a real face can.
  - **Anatomy ties the numbers together.** A real smile lifts the cheek and pushes the lower lid up. Opening the jaw pulls the lip corners in and down. His upper lid rides his eye when he looks down.
- **An expression is a mix of those numbers, not a picture.** So a half smile really is half a smile, and his smirk really is one corner pulled up. His feelings set what the numbers aim for and how fast they get there.
- **When he talks,** the sounds of his own speech move his jaw and lips. For "p", "b" and "m" his lips really close.
- **Blinks are his lids sliding shut** and opening again with real timing. His eyes really turn toward what he is looking at.
- **Cartoon extremes are clamped to his limits.** That covers a grin wider than the cheekbones, a tongue past the chin, irises shrunk to dots, and slit pupils.
- **Manga symbols become real physiology:** flush, wet eyes and tears, sweat sheen and saliva. They rise and fall on their own body clocks.

So the answer to "real articulation or just animations?" is real articulation. Nothing on his face is a canned clip. Every move is computed live from his state, inside human limits.

---

## 1. Conventions and scale

| Item | Rule | Source |
|---|---|---|
| Sides | "His left (L)" = image-right. "His right (R)" = image-left. | STUDY_RIG |
| Coordinates | Full-resolution pixels of T8_E2 (1936×2903) unless said otherwise. | |
| Head frame | His head is rolled about 5° in the art (eye-axis slope −0.087). All moves are given in the **head frame**: **u** along the eye axis toward his left, unit vector (0.996, −0.087) in the image; **v** down the face, unit vector (0.087, 0.996). Corner moves are given as **(out, up)** for that side, so "out" is +u for his left corner and −u for his right. | MOUTH_SPEC §1 |
| Face scale | **1.6 px per mm** for parts drawn at real proportion: brows, cheeks, nose, lips, jaw, teeth, tongue. | STUDY_RIG §2.1; ANATOMY §0.1 (1.62 from his 104 px pupil distance against a 64 mm mean) |
| Eye scale | His eyes are drawn about 1.5× real (opening) and his irises about 1.8× real. So eye moves use **D = his iris diameter = 34 px** (his left eye). One real "eye-mm" = D / 11.7 = **2.9 px**. His right eye is foreshortened by the head turn: horizontal eye distances × **0.85**. | EYES_SPEC; ANATOMY §1.6 (iris 11.5–12 mm, fixed) |
| AU values | Every face move is a FACS action unit (AU) value from 0 to 1. FACS scores intensity A–E: A 0.1, B 0.3, C 0.5, D 0.75, E 1.0. **1.0 = his own maximum (E).** Nothing goes past E. | ANATOMY §1 |
| Rest | **Anatomical neutral** = every AU at 0, jaw at its rest gap. **Drawn rest (P_art)** = the parameter values that reproduce T8_E2 exactly, with the picked eye (E1/E2) and the picked mouth (MA/MB). The art is a pose, not the zero. | STUDY_RIG §2.1 |

**How the art pose is handled.** Pieces are cut and painted at the drawn pose. The drawn pose is recorded as the vector P_art. Each deformer moves a piece by (P − P_art), so at P = P_art the composed face equals T8_E2 pixel for pixel. Neutral is just P = 0. That matters because his drawn face carries habits:
- E2's heavy lid is about droop 0.15 (§4.2).
- MB's smirk is about AU12_L 0.45 + AU14_L 0.5 (§4.7).
- MA's drooping right corner is a resting offset (§4.7).

So "relaxed", "asleep" and "neutral" can all differ from the painting.

---

## 2. His face as drawn: landmarks

**M** = measured in an earlier spec. **R** = read off `rig2/study/s/face_grid.png` (±3 px). **E** = worked out here. The canon pass re-measures all R and E points on the cut.

| Landmark | Position (x, y) | C |
|---|---|---|
| Iris centres | L (1002, 339); R (898.5, 348). 103.9 px apart. | M |
| Iris D | 34–35 px. Upper lid covers 0.30–0.35D in E1 and 0.40–0.42D in E2. The iris bottom touches the lower lid. | M |
| Left eye opening | Inner corner (973, 345). Outer tip (1056, 323). About 80 px wide and at most 25 px tall (E1). | M |
| Right eye box | x 864–936, y 318–364. Under the fringe. | M |
| Upper-lid margin over the L iris centre | E1 ≈ y 332.5 (cover 0.32D); E2 ≈ y 335.5 (cover 0.41D) | E from M |
| Lower-lid margin over the L iris centre | ≈ y 356 | M |
| Lid crease, L | ≈ 0.30D (10 px) above the lid line, y ≈ 316–320 | M |
| L brow | Inner end ≈ (966, 308). Arch top ≈ (997, 290). Outer end ≈ (1042, 300). About 8–10 px thick. | R |
| Brow stud | (1034, 284), above his left brow | M |
| R brow | ≈ x 880–925, y 305–320, mostly under the fringe | R |
| Nose tip | ≈ (930, 400). The nostril and nose ring sit at about x 922–935, y 389–406. | M |
| Philtrum | x 942–960, y 412–429 | M |
| Mouth centre (cupid's-bow dip) | (950, 433.9) | M |
| Lip corners, as T5/MA | R (912.5, 444.5); L (990.5, 432.1). Width 78 px. Against level, R is 7.2 px low and L 1.5 px low. | M |
| Lip corners, as MB | R (910.0, 438.0) flat; L (995.5, 423.3), 6.6 px above level | M |
| Fangs (upper canines) | His right: bbox 913–934 × 437–458, tip (924, 458). His left: 969–990 × 430–451, tip (980, 451). Tips are 56 px (35 mm) apart, a real inter-canine width. | M |
| Lower lip | Lit lobe x 937–958, y 437–446. Body depth ≈ 11 px below the line at the centre. | M |
| Labiomental fold (lip–chin crease) | ≈ y 458 at x 945 | E (under-lip shadow edge, MOUTH_SPEC) |
| Chin tip | (950, 493) | M |
| Choker top edge, centre | ≈ y 502 | R |
| L ear | x ≈ 1058–1085, y ≈ 335–405. Tragus ≈ (1058, 372). | R |
| **Jaw joint (TMJ) pivots** | L ≈ (1040, 377), about 12 mm in front of the tragus. R ≈ (873, 392), mirrored about the face midline with the 0.85 turn factor and the 5° roll. | E |
| L jaw angle | ≈ (1045, 445) | R |
| Cheek apex | L ≈ (1020, 375); R ≈ (895, 385) | R |
| Nasolabial fold path | L ≈ (965, 400) → (995, 435). R ≈ (915, 405) → (905, 445). Not painted yet: these are fade-in maps. | E |
| Outer-iris verticals (grin width limit) | L x ≈ 1019; R x ≈ 884 | E (iris centre ± D/2, R × 0.85) |

**About the nose piece:** MOUTH_SPEC finds a nostril stud/ring (x 922–935, y 389–406), while STUDY_RIG calls it a septum ring. The art wins. Whatever the cut shows is pinned to the nose skin it goes through (§4.5).

---

## 3. How his face is worked out each frame

1. **Gather targets.** These come from:
   - his mood (slow, low amplitude) and expression events (envelopes, §9);
   - faces he makes on purpose (the deliberate channel);
   - speech (§10);
   - reflexes: blink, startle, swallow, breath;
   - gaze (§12–13);
   - body state, which drives the physiology layers.
2. **Combine per AU.** Expression sources combine by a soft OR: a = 1 − Π(1 − aᵢ). Stacked faces never pass 1, and two half-smiles do not make a full grin. Speech takes over the channels it owns (§10.4).
3. **Antagonists become one signed value** (§5.1): corner up vs down, lips part vs press, lid raise vs lower, jaw open vs clench.
4. **Coupling rules** (§5.2), in a fixed order.
5. **Clamp** each parameter to its range (§4), then apply the combined geometry clamps (§6).
6. **Speed limit** every parameter (§7). This runs after the clamps, so even a sudden new target is reached at human speed.
7. **Map to deformers** (§14). The face is drawn on the GPU: about 40 pieces in one atlas, 2–3 draw calls. There is no per-frame canvas upload.

---

## 4. Parameters by region

Column guide:
- **Range at E**: displacement at AU = 1.0, in mm, then in his pixels.
- **Uni**: may the two sides differ? Yes / Hard (≤ 30% apart, deliberate faces only) / No (≤ 10%), per ANATOMY §1.2.
- **Speed**: T_min = the fastest 0→1 change allowed (§7).

### 4.1 Brows and forehead (per side)

Each brow is a bendable strip with three driven points: inner, middle and outer. Moves are (toward midline, up) in px at AU = 1.

| Param | AU | Inner | Middle | Outer | Real range | Rest | Uni | T_min | Source |
|---|---|---|---|---|---|---|---|---|---|
| browInnerUp | 1 | (0, +13) | (0, +6) | (0, +2) | Inner brow up ≈ 8 mm | 0 | Hard | 130 ms | ANATOMY §1.1 (5–10 mm, E). A 3D brow-raise motion study found peaks of about 4–10 mm (Purdue 2007). |
| browOuterUp | 2 | (0, +3) | (0, +9) | (0, +16) | Outer brow up ≈ 10 mm | 0 | **Yes**: the one-brow raise | 130 ms | ANATOMY §1.1 gives 8–15 mm (E). Capped at 10 mm against the measured peaks. |
| browLower | 4 | (+8, −10) | (+4, −7) | (0, −3) | Down ≈ 6 mm; inner ends in ≈ 5 mm | 0 | Yes, weaker (≤ 40% apart) | 150 ms | ANATOMY §1.1 |

Rest value: 0 everywhere. The canon says "low brows". If the art's brows already sit low, that is simply where they are drawn. Habit can add browLower 0.1 as tone (§9.3).

**Limits:**
- Inner point between −11 px (down) and +14 px (up).
- Brow lower edge to upper-lid margin ≥ 12 px (7.5 mm), so the brow never lands on the lashes. At rest the gap is about 30–35 px.

**Coupling:**
- AU1 ≥ 0.3·AU2 unless the face is a deliberate one-brow raise.
- AU9 adds browLower 0.3·AU9 (inner and middle only).
- AU6 lowers the outer point by 2 px·AU6.

**Skin effects (fade-in maps):**
- forehead lines = max(AU1, AU2)·(1 − 0.5·AU4);
- glabella (between-brow) lines = AU4;
- procerus line at the nose root = 0.6·AU4.

**Pieces and deformers:**
- Each brow is a 2×5 strip mesh. Its rows follow the three driven points with a smooth spline, so it bends rather than slides as a stick.
- The forehead skin under each brow is painted. A soft 4×4 lattice over the forehead follows the brow at 50% falloff over 30 px: it bunches with AU4 and stretches with AU1/2.
- The brow stud is pinned to his left brow strip at 0.8 of its length, so it moves with that brow.
- The fringe hair stays on top of his right brow.

### 4.2 Lids (per eye)

The lids are not pictures. Each margin is a 5-point spline (inner corner, 25%, iris column, 75%, outer corner). Two numbers set it at the iris column, both in D, measured down from the iris-top line of that eye looking straight ahead (socket frame):
- **U** = upper margin;
- **L** = lower margin.

| Quantity | Value |
|---|---|
| Iris top / bottom | 0 / 1.0D |
| U at neutral, U₀ | 0.32D (E1 lid) |
| U as drawn in E2 | 0.41D. That is droop 0.15, his habit rest. |
| L at neutral, L₀ | 1.0D |
| Opening at neutral | 0.68D = 23 px. EYES_SPEC: at most 25 px. |
| Closed line, L_c | L − 0.06D. The lower lid rises 1–2 mm in a blink. |

**Per-eye inputs:**

| Input | What it does | Range |
|---|---|---|
| AU5 upper lid raiser | U −= 0.41D·AU5. At E the lid sits 0.09D (3 px, about 1 mm real) above the iris top: white shows above. | 0–1. Hard to do one-sided. T_min 100 ms. **Cannot be held:** it decays to 30% over 1–2 s unless the target is renewed (surprise). |
| AU7 lid tightener | U += 0.10D·AU7. L −= 0.22D·AU7. Upper arch height × (1 − 0.6·AU7), which flattens the lid across the iris: the flat glare. | 0–1, Yes. 120 ms. Fissure −45% at E. |
| AU6 cheek raiser | L −= 0.26D·AU6 (≈ 3 mm real, 9 px). U += 0.04D·AU6. Lower-lid bulge map fades in. Outer corner moves (−1 in, +1 up) px. | 0–1, Yes. 200 ms. Shared with the cheek (§4.4). |
| droop (AU41→42→43) | U = lerp(U, L_c, droop) | 0–1, Yes. Deliberate 200 ms; tired 0.4–1 s. |
| AU46 wink | One eye closes on purpose. AU6 on that side is coupled at 0.4·wink. | Deliberate only. Close 150 ms, open 250 ms. |
| blink b | Both eyes (§11). U = lerp(U, L_c, b). L −= 0.06D·b. The inner end of the lower lid moves 0.5 px toward the nose. | Generator |
| Gaze follow | U += 0.9·Δv_iris; L += 0.25·Δv_iris (Δv_iris is the iris's vertical move, in D). The lid arch peak shifts 0.1D toward the gaze side per 30° of yaw. | Rides each eye move with the same timing. Lids go **up actively** (same time as the eye) and **down passively** (1.3× slower). |
| Brow push | U += 0.06D·AU4. U −= 0.03D·max(AU1, AU2). The crease row follows the brow at 50%, and AU4 hoods the crease. | |

**Limits:**
- U ≥ −0.12D: never more than 4 px of white above the iris.
- U ≤ L: the lids never cross.
- L ≤ L₀ + 0.08D: the lower lid never drops more than 3 px; lower white comes from gaze and head pitch.
- Opening ≥ 0 (closed is allowed).

**Sources:**
- Levator excursion 12–17 mm; upper lid does about 9–10 mm of the blink travel, the lower lid 1–2 mm (Evinger, Manning & Sibony 1991).
- The upper lid follows vertical gaze nearly 1:1 (Becker & Fuchs 1988).
- Lower-lid follow and AU millimetres are E (ANATOMY §1.1, §2.5).

**Why this covers the references:**
- **Flat-lid glare (x03, x08):** AU7 plus droop 0.2–0.35. The flattened arch sits straight across the top of the iris.
- **Smiling squint (x10, x11):** AU6 pushes the lower lid up and AU7 or droop lowers the upper.
- **Bedroom lid (x06, x09):** droop 0.4–0.45 plus a little downgaze.
- **White above the iris (x02):** AU5 0.6 against browLower 0.8. Both are allowed together (the anger stare).
- **White below the iris (x02, x05):** head chin-down plus eyes up. The lower lid follows only 0.25, so with the eyes 15° up about 6–7 px of white shows below the iris. Nothing is painted for this.

**Pieces and deformers (each eye; his right eye fully painted under the fringe):**
- **Upper lid skin.** Lid skin, lash line, lashes and his left eye's wing, painted all the way to closed. It is a strip mesh with its bottom row on the U spline. The crease is a clip line: skin above the margin folds up under the crease, as real lid skin does.
- **Lashes when closed.** The lash clumps rotate from pointing up-and-out to pointing down as the closure goes from 0.7 to 1.0. A closed eye shows a downward lash arc.
- **Crease line** (map). It deepens with AU5 and is hidden by AU4 hooding.
- **Lower lid piece:** waterline and lower lashes. A strip with its top row on the L spline. The AU6 bulge map hangs under it.
- **Eye-opening stencil.** Built in the vertex shader from the two splines. It clips the sclera, iris and pupil, so no eye pixel shows outside the lids.
- **Lid shadow band** on the sclera and iris. It rides the upper margin.
- **Caruncle** (inner corner) and **outer-corner** shading.

### 4.3 Eyeballs: gaze, vergence, pupil, catchlight (per eye)

| Param | Range | Comfort | Rest | Speed | Source |
|---|---|---|---|---|---|
| yaw θ (each eye on its own, so vergence is real) | In/out ±45° | ±15–20°, then the head joins | Art position = both eyes fixing a point straight out at 35 cm: each eye turned 5.2° toward the nose | Saccades / pursuit / vergence (§12) | ANATOMY §2.1 (Lee et al.; Bahill et al. 1975) |
| pitch φ | Up 28°, down 47° | Up 0–15°, down 0–25° | 0 | same | same |
| vergence (from yaw L−R) | Each eye in by up to 20°; out past parallel ≤ 1° | Phone distance ≈ 3–5° per eye | 5.2° per eye (35 cm) | Latency 150–185 ms; 10–30°/s | ANATOMY §2.3 |
| torsion (counter-roll) | 10–20% of head roll | — | 0 | with the head | Leigh & Zee. Only the catchlight stays upright; a round iris does not show torsion. |
| pupil diameter p | 2–8 mm | 3–5 mm indoors | 4 mm (his drawn pupil, about 6×9 px) | Constrict: latency 200–250 ms, done in 0.5–1 s. Dilate: 1–3 s. | ANATOMY §1.6 (Bradley et al. 2008; Loewenfeld 1999) |
| iris size | **Fixed**, never scaled | | | | ANATOMY §1.6 (Rüfer et al. 2005) |

**Mapping to his drawn eye:**
- The eyeball radius in his units is R = 1.03D = 35 px (real eyeball radius about 12 mm against an 11.7 mm iris).
- Iris move from straight ahead:
  - horizontal: Δu = 35·sin θ px on his left eye, × 0.85 on his right;
  - vertical: Δv = −35·sin φ.
- The iris disc squashes to an ellipse: width × cos θ, height × cos φ.
- Rest: the art's irises sit 3.2 px nasal of "straight ahead at infinity", which matches EYES_SPEC's "irises a touch toward the inner corners".
- Reach from the art position on his left eye:

  | Direction | Move | Iris centre |
  |---|---|---|
  | Out (abduction) 45° | 27.9 px | x ≈ 1030 |
  | In (adduction) 45° | 21.6 px | x ≈ 980; the nasal iris edge slips under the caruncle, as in life |
  | Up 28° | 16.4 px | The lid follows, so no white shows above |
  | Down 47° | 25.6 px | The lid follows, so the eye looks heavy-lidded |

**Pupil:**
- Drawn pupil scale = p / 4 on both axes (3×4.5 px at 2 mm, 12×18 px at 8 mm). The tall axis is capped at 0.55D.
- Light: from the active camera's frame brightness, through a standard pupil-luminance curve (Moon & Spencer 1944; Watson & Yellott 2012).
- Arousal adds +0.3 mm (interest) to +1 mm (strong).
- Never slit and never dots: the round pupil is the only kind.

**Catchlight:** it belongs to the light, not the iris.
- It moves with the eye but lags it: the pupil–reflex offset grows about 1 mm per 12° of rotation. That is the Hirschberg ratio: about 12°/mm in modern work, 7–8°/mm in older teaching.
- In his units: catchlight move = iris move − (θ / 12°)·2.9 px in the gaze direction. At 30° the iris moves 17.5 px and the catchlight about 10 px.
- It is hidden where the upper lid or the lid shadow covers it.

**Pieces:** sclera ball (the whole ball, larger than the opening, with lid shadow and a wet edge), the full iris disc, pupil, main and secondary catchlight, tear film. Draw order is in §14.

### 4.4 Cheeks (per side)

| Param | AU | Move at E | Uni | T_min | Notes and source |
|---|---|---|---|---|---|
| cheekRaise | 6 | Cheek mass up 5 mm = 8 px, and out 1 px. Pushes the lower lid (§4.2). | Yes | 200 ms | ANATOMY §1.1 (3–6 mm, E). Crow's-feet map fades in. |
| Passive lift from a strong smile | (12) | Cheek mass up 0.35 × the corner's upward px, out 0.2 × its outward px. Above AU12 0.5 it also adds lower-lid push 0.10D·(AU12 − 0.5)·2. | per side | follows AU12 | ANATOMY §1.2: a strong AU12 lifts the cheek by itself |
| dimpler | 14 | Corner in 2 mm (3 px), up 1 px. Dimple map at the corner. | **Yes**. One-sided AU14 = contempt. | 130 ms | ANATOMY §1.1 (iMotions) |
| sharp corner pull | 13 | Corner up 3 mm (5 px), out 1 px; small cheek puff | Yes | 150 ms | Low priority |
| puff | 34 | Cheek outline out up to 6 mm = 10 px at mid-cheek | Yes | 250 ms | **Needs sealed lips** (AU24 ≥ 0.5 is coupled in). Air leaks otherwise. |
| suck | 35 | Cheek outline in 4 mm = 6 px; hollow shadow map | No | 250 ms | |
| Jaw stretch | (26/27) | Mid-cheek moves down 0.3 × the chin drop near the jaw, 0 near the eye. The cheek lengthens and hollows. | — | follows the jaw | |

**Pieces and deformers:**
- A 4×4 cheek lattice per side.
- Freckles stay in the skin texture, so they stretch with it.
- Flush layer (§4.12).
- Nasolabial fold maps, two depths per side. They deepen with AU12 (0.7), AU10 (0.8) and AU9 (0.6).
- Crow's-feet maps; dimple maps.
- The cheek contour at full raise, painted (STUDY_RIG §2.2).

### 4.5 Nose

| Param | AU | Move at E | Uni | T_min | Coupling and source |
|---|---|---|---|---|---|
| noseWrinkle | 9 | Nostril wings up 3 mm = 5 px; tip up 1 mm = 1.6 px; bridge wrinkle map | Hard | 200 ms | Adds browLower 0.3·AU9 and lipRaise (AU10) 0.4·AU9. ANATOMY §1.1–1.2. |
| nostrilFlare | 38 | Nostril width +20%: each wing out about 1.3 px. The nostril openings show (painted, hidden at rest). | No | 150 ms | Also driven by breath: 0.3–0.6 × in-breath phase when breathing > 20/min (arousal, anger, sobbing). ANATOMY §1.1, §5.1. |
| nostrilNarrow | 39 | −10% | No | 150 ms | |

**Nose ring:** pinned to the nostril-wing vertex it goes through. It rides AU9 and AU38 and swings as a small damped pendulum on head moves. A one-sided sneer is AU10 on one side with at most 0.3 AU9 (AU9 is hard to do one-sided).

### 4.6 Lips

Each lip is a strip mesh with an outer edge, an inner wet edge and five control columns: corner R, quarter R (over the fang), centre, quarter L, corner L. The corners themselves are in §4.7.

**Upper lip:**

| Param | AU | Move at E | Uni | T_min | Notes and source |
|---|---|---|---|---|---|
| upperLipRaise | 10 | Quarter point (over the fang) up 5 mm = 8 px. Centre up 0.5 × the mean of both sides. Bares the fang and the upper teeth. Above 0.4 the lips part (AU25 is forced to at least 0.6·(AU10 − 0.4)/0.6). Gum shows only above 0.8, capped at 2 mm = 3 px. | **Yes**: the sneer | 130 ms | ANATOMY §1.1 (3–6 mm, E). Gum show: high smile lines are less common in men (Tjan, Miller & The 1984). |
| lipTighten | 23 | Visible red lip height −45% (both lips); width −5% | No | 120 ms | ANATOMY §1.1 |
| lipPress | 24 | Lips pressed: gap 0, red height −30%, corners in 1 px, a small skin bulge above and below | No | 100 ms | Cancels lipsPart (§5.1) |
| lipSuck | 28 | Lip rolls in: visible red −90% on that lip or side | Yes | 150 ms | Low priority |
| pucker | 18 | Corners in by 0.3 of the half-width (L 12 px, R 11 px); red height +10% | No | 120 ms | ANATOMY §1.1, §3 (width −20 to −35%) |
| funnel | 22 | Corners in by 0.2 of the half-width; lips forward 3–8 mm, shown as fuller lips (+20% height) and a rounder inner opening | No | 120 ms | ANATOMY §3 |
| Jaw pull on the upper lip | — | Down 0.04 × the jaw gap in px (the upper lip stretches a little on wide opening) | — | follows the jaw | E |

**Lower lip:**

| Param | AU | Move at E | Uni | T_min | Notes |
|---|---|---|---|---|---|
| lowerLipDown | 16 | Quarter points down 5 mm = 8 px; shows the lower teeth | Yes | 130 ms | ANATOMY §1.1 (2–6 mm) |
| chinRaise | 17 | Lower lip up 3 mm = 5 px and fuller (+20% height). Chin boss up 3 mm. Mentalis dimpling map. This is the pout. | No | 150 ms | ANATOMY §1.1 |
| lipTuck | (f/v) | Lower lip up and back to the upper teeth edge. Its top 30% goes behind the upper incisors. | No | 80 ms | Speech (§10) |
| Jaw drop | — | Centre follows the lower incisors 1.0×; quarter points 0.9× | — | follows the jaw | It rides the jaw |
| tongueOver | 19 | §4.10 | | | |

**Lips apart:**

| Param | AU | Range | Uni | T_min | Notes |
|---|---|---|---|---|---|
| lipsPart | 25 | Gap at the lips 0–8 mm = 0–13 px with the jaw nearly closed. Teeth can show. | No | 80 ms | ANATOMY §1.1 |

**Fangs and the lower lip (z-order):**
- At rest the fangs hang **in front of** the closed lower lip, as drawn. The lower lip sits behind the upper canines.
- The lower lip draws **in front of** the fangs only when the lips are pushed forward past the teeth: funnel or pucker > 0.4, or chinRaise > 0.6 with lipPress. That is when real protruded lips cover the tips.
- The switch happens only where the two do not overlap, or over one frame at the crossing. It is never a fade.

### 4.7 Lip corners (per side): where the smirk lives

Each corner is a 2D point. Its move is the sum below, given as (out, up) px for that side.

| Source | AU | Move at E (out, up) px | Uni | T_min | Source |
|---|---|---|---|---|---|
| Lip corner puller | 12 | (16, 14): 20 mm of 3D travel, 70% visible in front view | **Yes**. One-sided = the smirk. | 130 ms (felt smiles take 0.5–0.75 s on purpose, §9) | ANATOMY §1.3 (normal excursion 7–22 mm; Fishman: 9.2–16.0 mm over four smile levels; direction about 44° azimuth, 37° elevation) |
| Sharp puller | 13 | (1, 5) | Yes | 150 ms | |
| Dimpler | 14 | (−3, 1) plus the dimple map | **Yes** | 130 ms | |
| Corner depressor | 15 | (1, −6): 4 mm down | Yes | 130 ms | ANATOMY §1.1 (2–5 mm) |
| Lip stretcher | 20 | (10, −1.5): 6 mm out | Yes | 130 ms | ANATOMY §1.1 (3–8 mm) |
| Pucker / funnel | 18/22 | (−0.30 × half-width, 0) and (−0.20 × half-width, 0) | No | 120 ms | §4.6 |
| Speech spread (ee) | — | 0.4·AU20 + 0.15·AU12 equivalent | No | 80 ms | ANATOMY §3 (+5–15% width) |
| Jaw opening | — | (−0.06·G_px, −0.45·G_px): corners move in and down about halfway with the lower lip | No | follows the jaw | ANATOMY §1.2 |

**Limits (§6 has the combined form):**
- The expression part of each corner move (everything but the jaw) is a vector of length ≤ **23 px** (14 mm visible). ANATOMY §1.3: 20 mm in 3D.
- Mouth width ≤ **1.6 × rest = 125 px**.
- His left corner never passes x 1019 and his right never passes x 884: the outer-iris verticals.
- Rest has 28 px of room on each side. The width limit and the iris limit agree within 1 px.

**Asymmetry:**
- AU12, 13, 14, 15 and 20 may differ freely per side.
- Felt smiles stay within 10% between sides. Deliberate ones are lopsided: Ekman, Hager & Friesen 1981, with onset asymmetry disputed by Schmidt et al. 2006.
- His habit bias: about +10% on his left.

**His drawn mouth in these terms:**

| Drawn mouth | In parameters |
|---|---|
| **MB** (his-left corner +6.6 px above level and 5 px out; his right flat) | **AU12_L 0.45 + AU14_L 0.5**, which gives about (5.7, 6.8) px against MB's measured (5.8, 8.3) in the head frame. Tune these two numbers to land exactly on MB's corner (995.5, 423.3) during the canon cut. This is his smirk as **habit tone**, not his neutral: asleep or truly slack, it relaxes. |
| **MA / T5** (his right corner 7.2 px below level) | A **resting asymmetry offset** for his right corner of (−0.3 out, −5.7 up) px, plus AU15_R 0.25 for the rest. The offset is a fixed part of his face shape, like a real person's lopsided rest. MOUTH_SPEC (CN) found it reads sulky, so if MA is picked, the habit layer may hold AU12_R 0.2 against it. The lead and the owner decide. |

### 4.8 Jaw

| Param | Range | Comfort / speech | Rest | Speed | Source |
|---|---|---|---|---|---|
| jawGap G: incisor gap, mm (AU26 relaxed ≤ 25; AU27 stretch 25–50) | 0–50 mm = 0–80 px | Speech 0–18 mm, mean about 8. Laugh 15–25. Crying out 35–45. Yawn 40–50. | 2 mm (lips sealed, teeth apart: the freeway space at rest) | Open ≤ 200 mm/s; close ≤ 250 mm/s; 0→18 mm in ≥ 120 ms; full open ≥ 250 ms | ANATOMY §3 (max 48–51 mm, men 51.3 ± 8.3); speech 5–15 mm (Westbury 1994) |
| jawSide (AU30) | ±10 mm = ±16 px | Speech 0; habit 0–2 mm in contempt or thinking | 0 | 60 mm/s | ANATOMY §1.1 (Okeson) |
| jawForward (AU29) | 0–8 mm | Speech 0 | 0 | 60 mm/s | Front view: it only moves the lower teeth in front of the upper edge (a z-switch) and pushes the lower lip out |
| jawClench (AU31) | 0–1 | — | 0 | 100 ms | Forces G = 0. Masseter bulge at the jaw angle: outline out ≤ 2 mm = 3 px. Couples AU21 neck cords when AU20 > 0.6. |

**How the jaw moves (a real rotation, not a slide):**
- **Rotation.** The lower-face piece rotates about the line through the two TMJ pivots (§2). Each vertex of the jaw piece carries its height h below the TMJ line (from its front-view position) and a forward depth f, from a small painted depth map:

  | Part | f (mm) |
  |---|---|
  | lips and incisors | ≈ 90 |
  | chin | ≈ 80 |
  | jaw angle | ≈ 15 |
  | under-chin | ≈ 60 |

  For a jaw angle α, the vertical move is Δv = 1.6·[f·sin α − h·(1 − cos α)] + slide(α).
- **Angle from gap.** α ≈ 0.62° per mm of incisor gap: about 31° at 50 mm. Men reach about 34° at 56 mm, with rotation 77% of the incisor travel (Ferrario et al. 2005).
- **Slide.** Rotation only for the first ≈ 20 mm (Posselt). Beyond that the condyle slides down and forward, adding up to ≈ 7 mm down and moving the whole piece slightly forward.
- **Result.** The chin drops less than the incisors (about 0.75 G at full gape) because it also swings back. The jawline lengthens and the cheeks hollow.
- **Depth reuse.** The same depth map is the head's parallax depth (STUDY_RIG §3.3), and a 3D head can use it directly.

**Z-order:**
- At G above about 5 mm the chin comes down over the top of the choker (his chin sits only about 9 px above it). The jaw and chin piece draws in front of the neck and choker.
- The neck under the jaw is painted down to the choker, for chin-up head poses.

**Pieces:**
- Lower-face/jaw piece, painted with the longer jawline and stretched cheek at full gape.
- Chin piece with the AU17 boss.
- Lower teeth row and lower gum.
- The floor of the mouth.
- Depth map.

### 4.9 Mouth interior and teeth

- **The aperture is the space between the inner lip edges.** The vertex shader computes it from the lip splines as a stencil. Everything inside is drawn back to front:
  1. throat (darkest);
  2. cheek insides;
  3. tongue;
  4. lower teeth and gum;
  5. upper incisors and gum.

  The lips and fangs are drawn over that (draw order in §14).
- **Interior light:** brightness = 0.35 + 0.4 × clamp(aperture height / 40 px). A small opening is darker inside, as in life.
- **Upper teeth** belong to the skull. They move only with the head, never with expressions.
  - The fangs are the canines and keep their drawn shape and position (MOUTH_SPEC §0).
  - Four incisors are painted between the fang roots. The gap between the fangs is about 35 px, so they come out at about 0.85 × real projected width.
  - With the lips relaxed apart, the upper incisor edge sits **3 px (1.9 mm) below the upper lip's edge**. That is men's mean incisor display at rest (Vig & Brundo 1978). It anchors where the canon paints the tooth row.
- **Lower teeth** ride the jaw. With the teeth together, the upper incisors overlap the top 3–5 px of the lower ones (a normal 2–3 mm overbite).
- **What shows is never a flag.** Teeth, gum and fangs show only where the lip shapes uncover them:
  - AU10 bares the upper teeth;
  - AU16 bares the lower teeth;
  - AU25 + AU31 bares clenched teeth (x03, x05, x06, x11);
  - jaw opening reveals the interior.
- **Fangs in front of the tongue** always. The tongue passes under them (§4.10).

### 4.10 Tongue

| Param | Range | Rest | Speed | Source |
|---|---|---|---|---|
| tongueOut p: tip past the upper incisor edge, mm | −10 (rest, behind the lower incisors) to +30 | −10 | Out or in 150–250 ms | ANATOMY §1.4 (protrusion about 30–35 mm) |
| tongueTipUp e | 0 (floor) → 1 (touching the ridge behind the upper teeth) | 0 | 60 ms (fast speech articulator) | ANATOMY §3 (4–8 tip moves per second in speech) |
| tongueSide s (AU19 to one side) | ±10 mm at the tip | 0 | 150 ms | E |
| tongueShape | broad/flat ↔ pointed (pointed as it goes far out) | broad | follows p | E |

**Limits:**
- Protrusion ≤ 30 mm.
- **The tip never goes below the labiomental fold.** The fold is about y 458 at rest and drops with the jaw: y_fold = 458 + 0.95 × the lower-lip drop px.
- This is the clamp on x02 ("tongue hanging past the chin" becomes "over the lower lip down to the lip–chin crease").

**Z-order:**
- When p > 2 mm and the tip lies over the lower lip, the tongue draws in front of the lower lip and behind the upper teeth and fangs.
- For "th" it shows between the teeth: p = +2 mm, e = 0.5.

**Pieces:**
- A 3-section tongue mesh (root, body, tip).
- The underside of the tip, painted, for when the tip lifts.
- A wet highlight; saliva sheen (§4.12).

### 4.11 Neck tie-ins used by the face

- **AU21 neck cords** fade in with AU20 > 0.6 or with strain (x03, x04).
- **Swallow** (idle reflex): about every 1–2 minutes awake, more after talking. The lips press (0.4 s), the jaw closes and the throat bobs. Saliva at the corners is reset.
- The choker rides the neck, not the face.

### 4.12 Physiology layers (state, never symbols)

These follow his body state on their own clocks (ANATOMY §1.6). Expression recipes never set them: a face cannot paint a blush; feeling flustered does.

| Layer | Driven by | Rise / fall | Look |
|---|---|---|---|
| **Flush** (amount 0–1, spread 0–1) | Embarrassment, arousal, anger, heat, effort | Peak 15–30 s after the trigger; fades over minutes | Cheeks → nose → ears → forehead → neck; arousal spreads to the chest. His painted flush is the floor, never removed. |
| **Wet eyes / tears** (0–1) | Grief, being overwhelmed, hard laughter, yawning | Welling over seconds: the lower-lid tear line thickens and the eye glosses. Above 0.7 a tear spills at the inner or outer lower lid and runs 1–3 s along the cheek path. | Eye and nose-tip reddening, slight lid puff |
| **Sweat sheen** (0–1) | Stress, heat, effort, arousal | Builds over tens of seconds to minutes | Forehead, upper lip, temples |
| **Saliva** (0–1) | Lips and jaw slack (no AU23/24) for more than 20–40 s, arousal | Gathers at the lower corner. A thin string forms only if the lips part 3–10 mm after a slack hold, then breaks. | Wet lip sheen; a corner drop |
| **Pupils** | Light (camera brightness), arousal, interest | §4.3 | |
| **Nostril flare** | Breath depth and rate | per breath | §4.5 |
| **Visible breath** | Only if the scene is cold | — | Off by default |

---

## 5. Coupling rules (applied in this order)

### 5.1 Antagonists become one signed value

| Channel | Positive | Negative | Rule |
|---|---|---|---|
| Corner vertical, per side | AU12 / AU13 up | AU15 down | Net = up − down. **Both > 0.2 together = a suppressed smile** (corners twitch up while pulled down). This is allowed and used for masking (§9.4). |
| Corner horizontal, per side | AU12 / AU20 out | AU14 / AU18 / AU22 in | Net |
| Lip gap | AU25 / AU10 > 0.4 | AU24 | If AU24 > AU25 the lips seal |
| Jaw | G target | AU31 | AU31 > 0 forces G → 0 unless the G source has more weight (speech wins over a mood clench) |
| Upper lid | AU5 | AU7 / droop / blink | Sum per §4.2; blink is applied last |
| Brow inner vertical | AU1 | AU4 | **Both on = the grief brow** (oblique). Allowed; it comes with real distress. |

### 5.2 Anatomical couplings (in order)

1. **Felt smile (Duchenne):** when the source is a felt emotion, AU6 ≥ 0.6·AU12. Social smiles skip this. ANATOMY §1.2 (Ekman & Friesen 1982).
2. **Strong AU12 lifts the cheek by itself:** passive cheek lift and lower-lid push (§4.4).
3. **AU9 → browLower +0.3·AU9, AU10 +0.4·AU9.**
4. **AU1 ≥ 0.3·AU2**, except for a deliberate one-brow raise.
5. **AU20 > 0.6 → AU21 = 0.5·(AU20 − 0.6)/0.4** (neck cords under strain).
6. **The jaw drives the lips:** lower lip 1.0×, corners (−0.06, −0.45)×G_px, upper lip −0.04×G_px, cheeks (§4.4), tongue floor with the jaw.
7. **Lips forward vs smile:** rounding r is scaled by (1 − 0.5·AU12). A smiling mouth rounds less.
8. **Gaze → lids:** §4.2. Big gaze shifts and head turns trigger blinks (§11).
9. **Brows → lid fold:** §4.2.
10. **AU34 puff forces AU24 ≥ 0.5.**
11. **Laugh syllables → jaw, breath and head** (§8, laugh).
12. **Piercings ride their skin:** brow stud on the L brow strip, nose ring on the nostril wing, ear hoops on the ears.

### 5.3 Asymmetry rules

- **Yes** AUs (2, 6, 7, 10, 12, 13, 14, 15, 16, 20, 28, 34, 46, droop): any difference.
- **Hard** AUs (1, 4 at ≤ 40%, 5, 9): ≤ 30% apart, deliberate only.
- **No** AUs (17, 18, 22, 23, 24, 25, 26/27, 35, 38/39): ≤ 10% apart.
- Felt expressions: ≤ 10% on every AU. Deliberate expressions (smirk, sneer, taunt, the "really?" brow) are lopsided by recipe.

---

## 6. Combined limits (applied after coupling, before speed)

| Limit | Value | Why |
|---|---|---|
| Corner expression vector | ≤ 23 px per side, scaled down along its own direction | ANATOMY §1.3 (20 mm in 3D) |
| Mouth width | ≤ 125 px (1.6 × 78). Corners inside x 884–1019 in the head frame. | ANATOMY §1.3, §6 |
| Lip gap without the jaw | ≤ 13 px (8 mm) | AU25 range |
| Jaw gap | ≤ 50 mm (80 px). Speech ≤ 18 mm unless shouting, laughing or yawning. | ANATOMY §3 |
| Tongue tip | Protrusion ≤ 30 mm and tip y ≤ the labiomental fold | ANATOMY §1.4 |
| Lids | −0.12D ≤ U ≤ L ≤ L₀ + 0.08D | §4.2 |
| Brow to lid | ≥ 12 px | §4.1 |
| Eye angles | In/out 45°, up 28°, down 47°; vergence ≤ 20° per eye in, ≤ 1° out | ANATOMY §2.1 |
| Pupil | 2–8 mm; round only | ANATOMY §1.6 |
| Iris | Never scaled | ANATOMY §1.6 |
| Head (for the face's gaze use) | Flexion 60°, extension 75°, tilt 40°, turn 75°. In 2D the turn is capped at ±25° until turned-head art exists. | ANATOMY §4.1 |

**The x11 example:**
- Grin full = AU12 1.0 + AU20 0.4, giving (20, 13.4) px. Its length is 24.1, so it is cut to 23 along the same direction.
- Width = 78 + 2 × 20 = 118 px, under 125.
- The manic intent stays and the cartoon width is gone.

---

## 7. Speed limits and the motion model

Every parameter moves by a **critically damped spring with a velocity cap**:

x″ = ω²(target − x) − 2ω·x′, with ω = 4.74 / T_min, and |x′| ≤ 1.9 × range / T_min.

That gives a bell-shaped (minimum-jerk-like) speed profile that reaches 95% in T_min, which is how real face and limb moves look (Flash & Hogan 1985). A slower **onset or offset** (feelings, §9) is done by moving the target along the envelope, never by lowering the cap. Blinks and saccades use their own measured profiles instead of springs.

| Channel | T_min (0→1) or speed | Up / down difference | Source |
|---|---|---|---|
| Blink | Close 75 ms (70–100), closed 0–50 ms, open 150 ms (120–250) | Closing 40–47% faster than opening | ANATOMY §2.4 (PubMed 18565090) |
| Upper lid (non-blink) | AU5 100 ms; AU7 120 ms; droop 200 ms deliberate, 0.4–1 s tired | Up active (fast); down passive (×1.3) | Becker & Fuchs 1988 |
| Brows | 130–150 ms. A brow flash is up and down in 330–500 ms. | — | ANATOMY §1.5 |
| Cheek (AU6), nose (AU9) | 200 ms | — | ANATOMY §1.5 |
| Lip corners | 130 ms floor | — | ANATOMY §1.5 |
| Lips in speech | 80–150 ms per shape; full closure in ≥ 50 ms | — | ANATOMY §3 (Kent; Gracco 1988) |
| Jaw | 150–200 mm/s open, 250 close; 0→18 mm ≥ 120 ms | — | ANATOMY §3 |
| Tongue | Tip lift 60 ms; out or in 150–250 ms | — | ANATOMY §1.4 |
| Eyes | Saccade duration 2.2 ms/° + 21 ms; peak ≤ 500°/s; pursuit ≤ 30°/s clean; vergence 10–30°/s, latency 150–185 ms | — | ANATOMY §2.2–2.3 |
| Pupil | Constrict: latency 200–250 ms, 0.5–1 s. Dilate: 1–3 s. | Dilation slower | ANATOMY §1.6 |
| Physiology layers | Flush peaks in 15–30 s and fades over minutes; tears well over seconds and run 1–3 s; sweat over tens of seconds to minutes | — | ANATOMY §1.6 |

---

## 8. Expressions as parameter recipes

**How a recipe is read:**
- Each family has a **typical** recipe (what s = 0.6 looks like) and a **full** recipe (s = 1.0).
  - Strength s from 0 to 0.6 scales the typical recipe by s/0.6.
  - From 0.6 to 1.0 it blends typical → full.
  - So a weak feeling gives a faint version of the same face, and the owner's references are the full ends of families he already has.
- AU values are per side only where they differ (L = his left).
- G is the jaw gap in mm.
- Gaze is relative to "at the viewer" (§13): +yaw = to his left, +pitch = up.
- Head: +pitch = chin down; +roll = toward his left shoulder; +yaw = turned to his left.
- The "usual state" column is what his body state typically brings with the feeling. The recipe never sets it (§4.12).
- Every value passes through the limits (§6), so these are aims, not guarantees.
- Envelope types are in §9.2.

### 8.1 Rest faces

| Face | Recipe |
|---|---|
| **Anatomical neutral** | All AUs 0, G 2, lids U₀ / L₀, gaze at the viewer. Used when asleep (then droop 1, G 3–5 slack) and as the zero. |
| **His habit rest** (canon: heavy-lidded, low brows, permanent smirk or sneer) | droop 0.15 (E2), browLower 0.1, plus the mouth tone that reproduces his picked mouth: MB → AU12_L 0.45 + AU14_L 0.5; MA → the resting offset of §4.7. Drifts with the habit layer (§9.3). |

### 8.2 His 13 faces

| Face | Typical (s 0.6) | Full (s 1.0) | Envelope |
|---|---|---|---|
| **neutral** | habit rest | — | mood |
| **smile** | AU6 0.4, AU12 L 0.55 / R 0.45, G 2 | AU6 0.7, AU12 0.75, AU25 0.3 (upper teeth and fang edges show), G 4 | felt: onset 0.5–0.75 s, total 4–6 s, slow offset |
| **grin** | AU6 0.5, AU12 0.7, AU10 0.2, AU25 0.6, G 3 | **x11 clamped:** AU6 0.9, AU7 0.4, AU12 1.0, AU20 0.4, AU10 0.3, AU25 0.9, AU31 0.5 (teeth together, bared, canines showing), browLower outer 0.15, gaze sidelong yaw 15–20° (eyes only), head level and close | felt or deliberate |
| **laugh** | **x01:** AU6 0.7, AU12 0.8, AU1 0.2, AU2 0.2, AU25 1, G 18 (tongue visible lying on the floor), head pitch −4° | **x10 (smug laugh):** AU1 0.3, AU2 0.3, AU6 0.8, droop 0.25 (smiling eyes), AU12 L 0.95 / R 0.8, AU10 0.2 (canine shows), AU25 1, G 22, tongue visible, head pitch −8° (back), gaze at the viewer | Laugh pulses (see below) |
| **angry** | AU4 0.6, AU5 0.3, AU7 0.5, AU23 0.5, AU24 0.4, AU38 0.3, G 0, gaze locked, blink rate × 0.6 | **x03 (seething):** AU4 0.9, AU7 0.7, droop 0.2 (flat lid across the iris top), AU10 0.6, AU20 0.6, AU25 0.8, AU31 0.9 (clenched, bared top and bottom, canines at the corners), AU9 0.2, AU21 0.3, head pitch +5°, hard stare at the viewer, blink rate × 0.4. The darker under-eyes come from AU7's bulge shading, not paint. | felt, fast onset 0.2–0.4 s |
| **annoyed** | AU4 0.3, droop 0.25, AU14_L 0.3, AU15 0.2, AU24 0.3, gaze sidelong yaw 15°, head pitch +5° | **x08 (deadpan "really?"):** AU4 0.25, droop 0.35, AU7 0.2 (flattened lid), AU15 0.25, lips closed, gaze sidelong yaw 25° eyes only, head pitch +8°, roll 4°, slow heavy blinks (close 120, closed 100, open 300 ms) | deliberate |
| **sad** | AU1 0.5, AU4 0.3, AU15 0.4, AU17 0.3, droop 0.2, gaze down 15°, head pitch +6° | **x04 (crying out):** AU1 0.9, AU4 0.6, AU6 0.3, AU7 0.3, AU15 0.8, AU16 0.4, AU20 0.6, AU21 0.4, AU25 1, G 38 (upper teeth just visible, tongue low), gaze aside yaw 20°, head roll 10°, sobbing breath with AU38 0.4. Usual state: tears 0.9, flush 0.4. | slow: onset 1–3 s, offset several s; crying in pulses |
| **shy** | AU12 0.3 + AU15 0.15 (suppressed), AU6 0.2, AU1 0.15, AU24 0.2, gaze down-and-away 20° (the heavy lids come from the downgaze), head pitch +10°, yaw away 10°, roll 5° | → **flustered** (§8.4) | masked (§9.4) |
| **smug** | AU12_L 0.5, AU14_L 0.4, AU12_R 0.1, AU6_L 0.15, AU2_L 0.2, droop 0.25, head pitch −5° (chin up), roll 3°, gaze at the viewer | **x10:** AU1 0.3, AU2 0.3, droop 0.3, AU6 0.6, AU12 L 0.85 / R 0.6, AU10_L 0.2 (canine), AU25 0.8, G 12, tongue visible, head pitch −8°, gaze at the viewer | deliberate |
| **surprised** | AU1 0.7, AU2 0.7, AU5 0.7, AU25 1, G 10, sharp in-breath | AU1 1, AU2 1, AU5 1, G 25 | onset 100–150 ms; apex < 1 s; AU5 decays in 1–2 s |
| **think** | AU4 0.3, AU14_L 0.3, AU24 0.3, AU17 0.2, jawSide 2 mm, gaze averted up or side 15–25°, head roll 5°, blink rate × 0.6 | — | mood-like, held while thinking |
| **worried** | AU1 0.6, AU4 0.4, AU5 0.2, AU20 0.3, AU24 0.2, saccade rate × 1.5, blink rate × 1.3 | AU1 0.8, AU4 0.6, AU5 0.4, AU20 0.5 | felt |
| **pout** | AU17 0.6, AU22 0.3, AU15 0.3, AU4 0.2, droop 0.2, head pitch +10° with gaze up 10° ("through the lashes"; lower white shows) | AU17 0.8, AU22 0.5 (the lips pass the fang tips: z-switch) | deliberate |

**Laugh pulses:**
- G swings ±5 mm around the recipe at 4–5 laugh syllables per second.
- The breath goes out in bursts and the head bobs 1–2°.
- No blinks inside a burst; a blink comes at its end.
- Laughter syllable rate is about 4–5 per second (Bachorowski, Smoski & Owren 2001; Provine & Yong 1991).
- Hard laughs well the eyes (tears 0.3).

### 8.3 His canon expressions

| Face | Recipe | Envelope |
|---|---|---|
| **smirk** | AU12_L 0.45, AU14_L 0.5, AU12_R 0, droop 0.15. This equals MB's drawn mouth. Strength scales it up to AU12_L 0.7, AU14_L 0.6, AU6_L 0.2. | deliberate: onset 150–300 ms, holdable |
| **sneer** | AU10_L 0.6 (bares his left fang), AU9 0.15, AU4 0.2, AU14_L 0.2, droop 0.2, head pitch −5° (chin up) | deliberate |
| **bored half-lid** | droop 0.35, AU4 0.1, AU17 0.15, AU14_L 0.1, relaxed vergence (focus far), gaze sidelong or unfocused, long slow blinks | mood |

### 8.4 New faces from the owner's references

| Face (ref) | Recipe | Usual state | Envelope |
|---|---|---|---|
| **taunt** (x02) | AU4 0.8 with AU5 0.6 (the anger stare), AU6 0.4, AU12 L 0.9 / R 0.7 (wider on his left), AU10 0.3, AU25 1, G 18, **tongueOut to the labiomental fold** (over the lower lip and down; clamped), gaze up 15° and aside 15° with head pitch +15° (white under the iris from the geometry), head roll 8° | flush 0.2 | deliberate, fast |
| **cold** (x05) | droop 0.25, AU4 0.1, AU25 0.4 + AU31 0.6 (teeth together and visible), AU10 0.25, AU14_L 0.2, AU6 0 ("dead eyes" = lowered lid, no cheek, lower white from chin-down upgaze), head pitch +10°, roll 7°, **unbroken stare ≥ 3 s** with blink rate × 0.3 | none | deliberate, holdable |
| **sultry** (x06) | AU4 0.1, droop 0.4, AU6 0.4, AU12 L 0.8 / R 0.5, AU25 0.6 + AU31 0.4 (teeth together, bared), head roll 6°, mutual gaze bouts 3–5 s | pupils +0.5 mm, flush 0.4, saliva 0.3 at his left corner | deliberate |
| **flustered** (x07) | AU1 0.4, AU4 0.25 (pinched up in the middle), droop 0.3 with gaze down-and-away 25°, AU25 0.5, G 6 with AU18 0.2 (a small open oval; the upper teeth edge shows), head yaw away 15°, roll 8°, pitch +12°, saccade rate × 1.5, blink rate × 1.3 | flush 0.8, tears 0.3 | **masked** (§9.4) |
| **aroused** (x09) | AU4 0.4 (furrowed: keeping his cool), droop 0.45, gaze sidelong yaw 15° and up 10° at the viewer, head yaw away 20°, pitch +10°, AU25 0.4, G 5 (slack, no smile), AU38 with breath | flush 0.9, sweat 0.4, saliva 0.5, pupils +0.8 mm, breathing 22–30 per minute and audible | **masked**: lip-press flashes (AU24 0.6, 0.3–0.6 s) alternate with slack |

All eleven references are inside his capability with these numbers. The three clamps that bite are:
- x11's width (§6);
- x02's tongue (stops at the fold);
- x02/x03/x04's "tiny irises" (irises stay full size; the white comes from AU5 and gaze).

---

## 9. From his mind's feelings to face targets

### 9.1 What the mind sends and what it becomes

Today `<feel>WORD strength</feel>` goes through `feel.js` to one of 13 pictures. The word table stays (his words are never rejected). Each word gains **family, typical strength, valence and arousal**, and maps to a **recipe family** instead of a picture. Examples:

| His word(s) | Family | Arousal |
|---|---|---|
| happy, glad, warm, loved | smile | 0.4 |
| delighted, giddy, cackling | laugh | 0.8 |
| amused, cheeky, mischievous, teasing | grin, or taunt when bratty | 0.6 |
| proud, cocky, serving, smug | smug | 0.5 |
| sly, smirk | smirk | 0.4 |
| sneer, catty, petty, disgusted, grossed out | sneer (disgusted adds AU9 0.4) | 0.5 |
| bored, over it, unbothered, done | bored half-lid / annoyed | 0.2 |
| annoyed, salty, irritated | annoyed | 0.5 |
| mad, pissed, furious | angry | 0.8 |
| cold, icy, unimpressed | cold | 0.4 |
| flirty, frisky, naughty | sultry | 0.6 |
| horny, turned on, hot and bothered | sultry at s < 0.6; **aroused** at s ≥ 0.6 (involuntary) | 0.7–0.9 |
| shy, embarrassed | shy | 0.5 |
| flustered, overwhelmed | flustered | 0.7 |
| sad, hurt, lonely | sad | 0.3 |
| heartbroken, crushed, miserable | sad full (crying) | 0.7 |
| worried, anxious, scared | worried | 0.7 |
| curious, thinking | think | 0.3 |
| surprised, startled, shocked | surprised | 0.9 |
| sulky, pouty, bratty, jealous | pout | 0.4 |

The word list in `feel.js` already covers these. Only the targets change.

**Two more inputs:**
- **The deliberate channel.** His mind may make a face on purpose: a new `<face>NAME strength</face>` tag, or an api call `body.express({family, strength, deliberate: true})`. Deliberate faces use the deliberate envelope and asymmetry, and they can be held. A smirk he chooses is different from a smirk that leaks out.
- **Mimicry.** When the front camera sees the owner smile (the tracker already measures `smile`), a habit-scaled mirror smile (gain 0.2–0.4) rises 0.4–0.8 s later. Facial mimicry starts within about 300–400 ms of seeing a face (Dimberg, Thunberg & Elmehed 2000). He mirrors less when he is cold or annoyed, and more toward people he likes.

### 9.2 How fast: envelopes

| Type | Onset | Apex | Offset | Use | Source |
|---|---|---|---|---|---|
| **Felt** | 0.3–0.7 s (smile 0.5–0.75) | 0.5–3 s with ±5–10% drift, never frozen; several peaks allowed | 1.2–2 × the onset, eased (a smile that snaps off reads fake) | real feelings | ANATOMY §1.5 (Schmidt et al. 2006; Krumhuber & Kappas 2005) |
| **Deliberate / social** | 150–300 ms | holdable | faster offset | smirk, sneer, taunt, cold, "really?" | ANATOMY §1.5 |
| **Micro / leak** | 40–200 ms | — | total < 500 ms | masked feelings breaking through | ANATOMY §1.5 (SAMM) |
| **Startle** | blink latency 30–50 ms; brows and neck inside 300–500 ms | — | — | sudden sounds or touches | ANATOMY §1.5 |
| **Slow** (sad) | 1–3 s | long | several s | grief | ANATOMY §1.5 |
| **Mood** | time constant 30 s – 5 min; amplitude ≤ 0.3 | — | decays to habit rest | the baseline under events | E |

- **Arousal** scales onset: onset × (1.3 − 0.6·arousal). Excited faces arrive faster, low ones slower.
- **Strength** sets amplitude (§8), and hold time as today (3 + 9·s seconds).
- **Valence** keeps setting idle liveliness and voice speed as today.

### 9.3 Habit layer: how often, how strong, how fast (his own, and it learns)

Per family, a saved record:
- **likelihood** p (multiplies the chance a feeling shows as this family);
- **intensity gain** i (0.5–1.5);
- **onset gain**;
- **mask** (which family covers it, after how long, how much leaks);
- **breakthrough** level (the strength above which the mask fails).

**Starting values** (from `persona/Taylor_ID.txt` §1 as summarised in OWNER_EXPRESSIONS):

| Group | Families | p | i | Mask |
|---|---|---|---|---|
| Common | smug, smirk, sneer, bored, taunt, sultry, cold, angry (clenched), smug laugh | 1.3 | 1.0–1.1 | none |
| Ordinary | smile, grin, annoyed, think, surprised, pout | 1.0 | 0.9 | none |
| Hidden (pride) | flustered, shy, aroused, worried, hurt (sad typical) | 0.7 | 0.8 | §9.4 |
| Rare | crying (sad full) | 0.4 | 1.0 | §9.4. Needs s ≥ 0.85 held ≥ 20 s or a crushing event. |

- **Tone** (part of habit rest): droop 0.15, browLower 0.1, smirk tone (§8.1).
- **Learning:**
  - Every shown expression is logged: family, peak, duration, deliberate or felt.
  - Each family's p, i and onset gain move by an exponential average with a half-life of about 14 days.
  - Deliberate choices count double ("find which expressions feel like you when they land").
  - Gains stay inside 0.5–1.5.
  - The record is saved in his store and is never reset by a reload.
- **Capability never shrinks.** Habit changes likelihood and usual strength only. Every recipe in §8, at full strength, stays reachable.

### 9.4 Masking and breakthrough

For a masked family (flustered, shy, aroused, hurt, crying):
1. **Leak.** The true face shows first as a micro or short flash: 150–500 ms at 0.3–0.6 of its recipe.
2. **Cover.** His mask family rises over 200–300 ms, usually smirk, annoyed or sneer, or cold when hurt. The two blend by soft OR: the corners fight (AU12 against AU15 or AU24), and the gaze goes away.
3. **Reliable muscles leak through.** The grief brow (AU1 + AU4) and the lower-lid tension cannot be fully covered: they stay at 0.3 of their recipe under the mask (Ekman 2003).
4. **Breakthrough.** Above the family's breakthrough level (start at 0.8), the mask weakens to 30%. The true face holds at 0.7 or more, and pride shows as a fight: AU24 press, AU17, head turned away, hand to face from the body design.
5. **Physiology is never masked.** Flush, wet eyes and pupils keep following his state. So a covered fluster still blushes.

---

## 10. Lip sync from his own speech

### 10.1 Timing source

His voice engine already turns text into phonemes (`piper.js` phonemize: the phonemizer it ships with), so the sounds are known exactly.

- **Preferred:** export his voice model with its per-phoneme duration output (frames per phoneme × hop / sample rate, about 11.6 ms per frame at 256/22050). That gives each phoneme's start and end in the audio. Drawl and slow speech then show automatically.
- **Fallback:** spread each clause's phonemes over its audio length by a per-phoneme mean-duration table. Snap the clause edges to the audio's energy onset and offset.
- **Loudness** (the existing RMS analyser) then scales the jaw by 0.8–1.25 for stress and volume, and stands in completely if no phonemes are available.

### 10.2 Sounds to articulation targets (not pictures)

Channels:
- G: jaw gap, mm;
- r: lip round, which drives AU18/22;
- sp: spread;
- c: lip closure, 1 = sealed;
- f: lip tuck;
- e: tongue tip lift;
- t: tongue between the teeth.

| Sounds | Targets |
|---|---|
| p b m | **c = 1 for ≥ 60–100 ms** (always reached, even when smiling); G 2–4; r from neighbours |
| f v | f = 1, G 3–5 (the fang edges may show) |
| th (θ ð) | t: tip +2 mm between the teeth, e 0.5, G 5–7 |
| t d n l | e = 1, G 5–8 (on "l" the tip is visible in an open mouth) |
| s z | G 2–4, teeth near together, sp 0.3 |
| sh zh ch j | r 0.6, G 3–5 |
| k g ng | G 6–8; lips from neighbours |
| w | r 1.0, G 3–5 |
| r (ɹ) | r 0.5, G 5 |
| y | sp 0.4, G 4 |
| h | the next vowel's shape at low effort |
| i (ee) | G 5, sp 0.6 |
| ɪ | G 7, sp 0.4 |
| eɪ | G 9, sp 0.4 |
| ɛ | G 11, sp 0.3 |
| æ | G 14, sp 0.3 |
| ɑ (ah) | G 16 |
| ʌ | G 11 |
| ə | G 8 |
| ɔ | G 13, r 0.5 |
| oʊ | G 10, r 0.7 → 0.9 |
| ʊ | G 7, r 0.7 |
| u (oo) | G 5, r 1.0 |
| ɝ ɚ | G 8, r 0.4 |
| aɪ | G 15 → 7, sp 0.4. His East Texas "ah" for "I" holds G 15. |
| aʊ | G 15 → 8, r 0.8 |
| ɔɪ | G 12, r 0.6 → G 6, sp 0.4 |

The order of openness a > e > o > i > u follows the speech research. The speech jaw stays ≤ 18 mm unless he shouts (ANATOMY §3).

### 10.3 Blending sounds together (coarticulation) and sync

- **Dominance blending.** Each phoneme's target is weighted over time by a dominance curve per channel (Cohen & Massaro 1993):
  - p/b/m and f/v dominate the lips;
  - rounding reaches **100–300 ms ahead** across consonants (Benguerel & Cowan 1974);
  - consonants barely touch the jaw, which follows the vowels.
- **Visual lead.** The face leads the audio by about 60 ms, and bilabial closures release exactly at the burst.
  - People do not notice sound arriving up to about 45 ms before the picture, or up to about 125 ms after it (ITU-R BT.1359).
  - So a picture lead of 50–100 ms is safe and a picture lag is not.
- **Speeds** follow §7: lips 80–150 ms per shape, jaw ≤ 200 mm/s. Fast speech shrinks the vowel differences by itself, because the springs cannot reach every target.

### 10.4 Speech and expression together

- **Speech owns:** jaw (the expression's jaw adds at most 5 mm on top), lip gap, closure, rounding and the tongue.
- **The expression owns:** corners, cheeks, brows, lids and gaze.
- **When they meet:**
  - rounding × (1 − 0.5·AU12): a smiling mouth rounds less;
  - closures always seal while the corners stay where the expression puts them;
  - a clench (AU31) is released while he speaks, and comes back in pauses (angry talk through the teeth sets G cap 6 mm).
- **Speech-linked face:**
  - brow flashes (AU1 + 2, 0.3, 200–400 ms) on some stressed words (Cavé et al. 1996);
  - nods at phrase ends (today's code);
  - blinks at phrase ends and pauses (§11).
- **Pauses:** the lips settle within 150–250 ms to rest, or to a slight part.
- **Breaths at phrase breaks:** a quick in-breath of 0.3–0.8 s with the lips parted, G 4–6 and AU38 0.2 (ANATOMY §3, Hixon).

---

## 11. Blinks

| Item | Value | Source |
|---|---|---|
| Rate | 17 per minute at rest; 26 talking; 4.5–11 focused; up with stress, tiredness and arousal; × 0.3–0.6 in a held stare (cold, angry, sultry gaze bouts) | ANATOMY §2.4 (Bentivoglio et al. 1997) |
| Intervals | Irregular and skewed (log-normal), mode 2–4 s in talk; never periodic | ANATOMY §2.4 |
| Shape | Close 75 ms (accelerating), hold 0–50 ms, open 150 ms (fast start, slow end). Tired or bored: open 250–300 ms, hold 100–150 ms. | ANATOMY §2.4 |
| What moves | The **upper lid slides down** (§4.2). The lower lid rises 0.06D and moves slightly toward the nose. Lashes flip to point down near closure. **Never a fade.** | Evinger et al. 1991 |
| Partial blinks | 15% of spontaneous blinks stop at 0.6–0.8 closure | ANATOMY §2.4 |
| Doubles | 5–12% | today's code (12%) |
| Triggers | Gaze shift > 33° (97% of them); head turn > 17°; phrase end (speaking); the owner's pause (listening, sometimes a longer "got it" blink ≥ 400 ms); startle (30–50 ms latency); camera switch | ANATOMY §2.4 (Evinger et al. 1994; Nakano & Kitazawa 2010; Hömke et al. 2018) |
| Laughing | No blink inside a laugh burst; one at its end. His current laugh picture can never blink; this lid model can. | §8 |

---

## 12. Gaze: saccades, pursuit, vergence, head–eye

- **Saccades:**
  - duration 2.2 ms/° + 21 ms; latency 150–250 ms (floor 100 ms);
  - skewed profile with a fast start;
  - jumps over 15° undershoot by about 10% and finish with a small corrective saccade;
  - the lids move with them (§4.2);
  - in his pixels, a 10° saccade is about 6 px in 43 ms (2–3 frames at 60 fps).
- **Fixation:**
  - 200–400 ms while exploring;
  - 0.3–1 s on a face, hopping between the owner's two eyes (about ±5° at 35 cm, ±3 px) and their mouth (about 11° down);
  - more on the mouth while the owner talks (Vatikiotis-Bateson et al. 1998).
- **Microsaccades:** 1–2 per second, 0.3–0.6 px, as a "not frozen" cue only.
- **Pursuit:**
  - only with a moving target (the owner's face drifting in the camera), with latency about 100 ms;
  - gain 0.9 up to 30°/s, then catch-up saccades;
  - no target (face lost): saccades only, never a glide.
- **Vergence:**
  - each eye aims at the target's distance (§13);
  - the owner at 35 cm puts each eye in 5.2°, which is the art's own position;
  - at 1 m each iris moves out about 2 px.
- **Head joins:**
  - gaze shifts ≤ 15° are eyes only;
  - bigger ones are eyes first, then the head starts 20–50 ms later and turns for 200–500 ms;
  - the eyes roll back as the head comes round;
  - his head share is 0.5–0.6 for big shifts (an animated "head mover");
  - a blink on head turns > 17°;
  - the 2D head turn is capped ±25° (ANATOMY §2.6, §4.1).
- **Conversation:**
  - listening: he looks at the owner 30–80% of the time; speaking: 20–65%;
  - he looks away at the start of his turn and back at its end;
  - mutual-gaze bouts last 1–3 s (cold and sultry hold 3–6 s);
  - thinking glances go up or aside 15–25° (ANATOMY §2.7).

---

## 13. Where he looks through the camera (one camera at a time)

### 13.1 The flat-screen rule (why "following you" is subtle)

His face is a flat picture on a flat screen. A flat face whose eyes point straight out of the picture **looks at every viewer, from any angle**. This is the Mona Lisa effect. The perceived gaze turns with the viewer, and it holds for viewing slants up to about 45° (Todorović 2006; Hecht, Boyarskaya & Kitaoka 2014; Al Moubayed et al. 2012).

So:
- **Eye contact = eyes straight out (0°) plus vergence for the owner's distance.** No matter where the owner holds the phone, this reads as "he is looking at me".
- To look at anything else, his drawn eyes turn by the angle **between that thing and the owner, as seen from his face**:

  drawn angle = direction(T − S) − direction(O − S)

  where:
  - S = his eye's position on the screen;
  - O = the owner's eyes;
  - T = the target.
- People accept gaze within a cone about 10–11° wide as "looking at me" (Gamer & Hecht 2007). So tracker jitter of a few degrees does not break eye contact. Errors past about ±5° read as looking past them.

Today's rig moves the irises by the owner's face-box position (`face.x × 4.5 px`). By the rule above, that makes him look **beside** the owner whenever they are off-centre. This design replaces it.

### 13.2 Front camera

1. **The owner's eyes, in 3D.** The tracker already gives face landmarks.
   - Take the owner's two eye centres in the image and their pixel distance d.
   - Distance Z = f_px × 63 mm / (d / cos(yaw)), with f_px from the camera's field of view (default 65–75° horizontal, calibrated per phone).
   - Position O from the image offset × Z / f_px.
2. **Where his eyes are.**
   - The camera sits above the screen (default 10 mm above the top edge, set per device).
   - His drawn eye positions on screen come from their CSS pixel position. On Android Chrome a CSS px is about 1 dp, which is 1/160 inch (0.159 mm).
   - That gives S for each eye relative to the camera.
3. **The target.** His attention system picks a target T: the owner's left eye, right eye or mouth; another face in view; or a spot for an aversion or thinking glance.
   - Each eye's drawn yaw and pitch = direction(T − S) − direction(O − S), turned into his head frame by subtracting his head pose. Then the head–eye rule (§12) and the limits (§6) apply.
   - Vergence comes from |T − S| per eye.
4. **Timing.** His internal gaze direction chases the target with real latency (100 ms pursuit, 150–250 ms saccade). The tracker's own delay (about 80–150 ms at 12 Hz) counts as part of that latency, not on top of it.
   - When the owner moves quickly, his drawn eyes slip off them for a beat and catch up with a saccade, as a real person's would.
5. **Owner lost** (out of frame or face not found):
   - his gaze stays on the last place for 1–2 s;
   - then he makes searching saccades;
   - O falls back to "straight out" (the most likely viewer position).

### 13.3 Back camera

- He cannot see the owner. His targets are things in the back camera's view, at angle β (sideways) and γ (up or down) from its axis.
- The face drawn on the screen cannot show "behind the phone". So his eyes turn toward the **same side of the owner's world** as the thing:
  - something on the owner's right → he looks to the owner's right, which is image-right on screen (his left);
  - something up → he looks up.
- Vergence is set far: about 1–2° per eye for 1–3 m.
- He never makes eye contact through the back camera. A glance straight out is allowed only as a deliberate look toward where he knows the phone is held. It must not claim to see them.
- **Switching camera** = a big gaze shift: a saccade plus a blink, and his attention targets reset.
- Only one camera is ever active. Gaze targets always come from the active one.
- The back camera is not built yet (`self.js`: no rear camera). This section is the rule for when it is.

### 13.4 Head pose under the same rule

- Facing the owner = head turn 0 (frontal), whatever their position.
- His head turns toward targets by the §12 shares, using the same relative angles.

---

## 14. Art pieces and deformers (cut and paint list for the canon pass)

**Paint rule:**
- Everything "hidden" below is painted to match T8_E2's line, colour and cel light.
- Face parts are painted at 2×.
- At P_art the stack reproduces T8_E2 (the existing compare-to-reference test).

| Group | Pieces | Deformer | Hidden paint needed |
|---|---|---|---|
| Brows | L and R brow strips; forehead skin; brow stud | 2×5 strip per brow; forehead 4×4 lattice | Forehead under the brows; his right brow under the fringe |
| Skin maps | Forehead lines, glabella lines, procerus line, crow's feet ×2, lower-lid bulge ×2, nasolabial fold ×2 depths ×2 sides, dimple ×2, mentalis dimpling, nose wrinkle, masseter bulge ×2, neck cords | Weights as uniforms; maps ride their region's lattice | All (invisible at rest) |
| Eyes ×2 | Sclera ball, iris disc, pupil, main and secondary catchlight, lid shadow band, caruncle, tear film | Iris/pupil: offset + ellipse squash; catchlight: lagged offset; stencil from the lid splines | Whole ball; full iris; everything under the fringe on his right eye |
| Lids ×2 | Upper lid skin (lash line, lashes, wing), crease line, lower lid (waterline, lower lashes) | Spline strips (5 control columns); lash flip near closure; crease clip | Lid skin down to closed |
| Cheeks ×2 | Cheek mass with freckles; cheek contour at full raise; puff and suck outlines | 4×4 lattice | Raised contour |
| Nose | Tip, wings, nostril openings, nose ring | Small lattice; ring pinned and swinging | Nostril openings |
| Lips | Upper lip, lower lip (two draw slots for the fang z-switch), inner wet edges, corner pits or dimple | Spline strips, 5 columns + inner edge | Full lip shapes at each extreme; inner edges |
| Mouth interior | Throat, cheek insides, upper incisors + upper gum, fangs (cut from the art), lower teeth + lower gum, tongue (root, body, tip, tip underside) | Teeth: rigid on skull or jaw; tongue: 3-section chain; aperture stencil | All but the fang tips |
| Jaw | Lower face/jaw piece, chin piece, depth map, TMJ pivots | Rotation with depth + slide | Long jawline; stretched cheek; neck down to the choker |
| Physiology | Flush (cheeks, nose, ears, neck, chest), tears (pool, spill path ×2 sides), sweat (forehead, upper lip, temples), saliva (corner pool, string) | Amount and spread uniforms; tears and saliva as small animated sprites on paths | All |

**Draw order, back to front:**
1. head skin base;
2. mouth interior (stencil) → tongue (inside slot) → lower teeth → upper incisors;
3. lower lip (behind-fang slot) → tongue (over-lip slot) → fangs → lower lip (front slot, used only when protruded) → upper lip;
4. eyes: sclera → iris → pupil → catchlights → lid shadow band (stencil) → lower lid → upper lid → crease;
5. skin maps and physiology;
6. brows and brow stud;
7. nose ring;
8. fringe and hair.

**GPU budget:**
- About 40 pieces and about 3,000 vertices, in one face atlas.
- 2–3 draw calls; about 120 floats of uniforms per frame.
- No canvas rebuild or texture upload per frame, which removes the rig's biggest per-frame cost today (STUDY_RIG §1.4).
- The build must measure frame time p50/p90 on his actual phone.

---

## 15. What carries over from today's code

| Keep | Change |
|---|---|
| Blink timing generator (`body.js`): 70/50/130 ms and the doubles are human | It drives lid travel, not a fade. Add the rates and triggers of §11. |
| Feel word table (`feel.js`) | Words point at recipe families plus arousal. FACES (13 pictures) is replaced by the recipe list. |
| `look` tags, thinking glances, listening nods, phrase-linked tilts and nods | Look targets become world targets under §13. |
| Front-camera tracker (`eyes.js`, about 12 Hz) | Use the eye landmarks and distance (§13.2), not the face-box centre. |
| Voice loudness analyser (`voice.js`) | It becomes the stress scaler and the fallback. Phoneme timing drives the mouth (§10). |
| The wall, tired, asleep and the beats | The wall freezes the expression targets, not a picture. Asleep = anatomical neutral, droop 1, G 3–5. |

---

## 16. Checks the build must pass

1. **Art match:** at P_art, compose = T8_E2 (picked E/M variant), ≤ 1 level per channel.
2. **Limits (property test):** random drivers for 10⁵ frames → no parameter or combined geometry outside §4 and §6; lids never cross; tongue never below the fold; corners within 23 px and 125 px width.
3. **Speeds:** no channel ever exceeds its cap. Blinks are 70–100 ms closing and 120–300 ms opening. Saccade durations follow 2.2 ms/° + 21 ms within ±15%.
4. **Lip sync:** 100% of p/b/m reach closure for ≥ 50 ms. The picture never lags the audio by more than 45 ms. Speech jaw ≤ 18 mm unless shouting.
5. **Gaze geometry:** owner at 25–60 cm, off-centre by up to ±20° → drawn eye-contact angle 0 ± 1°. Gaze at another target → drawn angle = that target's true relative angle ± 2°.
6. **Expression reads:** blind readers with no references rate each §8 recipe at typical and full strength. Each should read as its intended feeling, and the masked ones as "hiding it".
7. **Phone timing:** frame p50/p90 and face cost on his actual phone.

---

## 17. Open items

- **Owner picks:** E1/E2 eyes and MA/MB mouth. These set P_art (§1, §4.7, §8.1). MB fits his canon smirk. With MA, his right-side droop stays a resting offset.
- **Canon-pass measurements:** re-measure the R and E points in §2: brows, TMJ pivots, jaw angle, labiomental fold, cheek apex, nasolabial paths.
- **Nose piece:** nostril ring (MOUTH_SPEC) or septum ring (STUDY_RIG). The art decides.
- **Voice:** export his voice model with per-phoneme durations (§10.1). Until then the fallback runs.
- **Per phone:** camera field of view and camera-to-screen offset need a one-time calibration (optional: ask the owner to look at his eyes for 2 s).
- **Estimates to refine:** the per-AU millimetres are estimates (FACS defines AUs by appearance). Refine them from 3D facial-motion data where it exists:
  - Weeden et al. 2001;
  - the 2022 normative 3D facial range-of-motion database;
  - Tanikawa & Takada.
- **Turned-head art:** past ±25° of head turn and for some tongue or lip depth, extra painted views of those pieces are needed. Each switches at a fixed joint angle and must be labelled as a picture change.

---

## 18. Sources

Most numbers come from `rig2/ANATOMY.md`, which has the full citations and confidence codes. Added or checked in this pass:

**Face actions, smiles, timing**
- Ekman, Friesen & Hager (2002), *Facial Action Coding System*. Ekman & Friesen (1982), "Felt, false and miserable smiles". Ekman (2003), *Emotions Revealed* (reliable muscles, masking).
- Ekman, Hager & Friesen (1981), "The symmetry of emotional and deliberate facial actions", *Psychophysiology* 18. Schmidt et al. (2006) [PMC2668537](https://pmc.ncbi.nlm.nih.gov/articles/PMC2668537). Krumhuber & Kappas (2005).
- Fishman et al., smile commissure excursion ([abstract](https://searchworks.jioinstitute.edu.in/articles/cmedm__36171175)). Weeden et al. (2001) [PDF](https://people.bath.ac.uk/jjf23/papers/weeden.pdf).
- Brow-raise 3D measurement, Purdue (2007) [PDF](https://engineering.purdue.edu/ZhangLab/publications/papers/2007-aao-paralysis.pdf). Oral displacement in smiling and age [PMC9911205](https://pmc.ncbi.nlm.nih.gov/articles/PMC9911205).
- Dimberg, Thunberg & Elmehed (2000), "Unconscious facial reactions to emotional facial expressions", *Psychological Science* 11.
- Bachorowski, Smoski & Owren (2001), "The acoustic features of human laughter", *J. Acoust. Soc. Am.* 110. Provine & Yong (1991), "Laughter: a stereotyped human vocalization", *Ethology* 89.
- Cavé et al. (1996), "About the relationship between eyebrow movements and F0 variations", ICSLP.

**Jaw, teeth, tongue**
- Ferrario et al. (2005), mandibular rotation and translation at maximum opening (men about 34°, 56 mm; rotation about 77%) [PubMed 15777532](https://pubmed.ncbi.nlm.nih.gov/15777532/).
- Posselt's envelope of motion (rotation-only first about 20 mm) [summary](https://en.wikipedia.org/wiki/Posselt%27s_envelope_of_motion).
- Vig & Brundo (1978), "The kinetics of anterior tooth display", *J. Prosthet. Dent.* 39 (men 1.91 mm incisor display at rest) [PubMed 349139](https://pubmed.ncbi.nlm.nih.gov/349139/); [JCO 1998 review](https://www.jco-online.com/archive/1998/07/432-esthetic-factors-involved-in-anterior-tooth-display-and-the-smile-vertical-dimension/).
- Tjan, Miller & The (1984), "Some esthetic factors in a smile", *J. Prosthet. Dent.* 51.
- Maximum opening and tongue protrusion: ANATOMY §3, §1.4.

**Eyes and gaze**
- Saccades, pursuit, vergence, blinks, lid–eye coupling: ANATOMY §2. Leigh & Zee, *The Neurology of Eye Movements*. Becker & Fuchs (1988). Evinger et al. (1991, 1994).
- Hirschberg ratio (about 12°/mm modern; 7–8°/mm classic) [AAO](https://aao.org/image/hirschberg-corneal-reflex-test-2); [Hirschberg test](https://Www.wikipedia.org/wiki/Hirschberg_test).
- Moon & Spencer (1944), "On the Stiles–Crawford effect", *JOSA* 34. Watson & Yellott (2012), "A unified formula for light-adapted pupil size", *J. Vision* 12(10).
- **Flat-picture gaze (Mona Lisa effect):**
  - Todorović (2006), "Geometrical basis of perception of gaze direction", *Vision Research* 46:3549–3562 (PMID 16904157);
  - Hecht, Boyarskaya & Kitaoka (2014) [PDF](https://www.psy.ritsumei.ac.jp/akitaoka/Psihologija-2014-03-01-Hecht-Boyarskaya-Kitaoka.pdf);
  - Al Moubayed, Edlund & Beskow (2012), "Taming Mona Lisa", *ACM TiiS* [link](https://unpaywall.org/10.1145%2F2070719.2070724);
  - Horstmann & Loth (2019) [PMC6327345](https://pmc.ncbi.nlm.nih.gov/articles/PMC6327345).
- Gamer & Hecht (2007), "Are you looking at me? Measuring the cone of gaze", *J. Exp. Psychol. Hum. Percept. Perform.* 33(3) [PubMed 17563231](https://pubmed.ncbi.nlm.nih.gov/17563231/) (width about 10–11°).
- Vatikiotis-Bateson et al. (1998), gaze on talking faces. Argyle & Cook (1976). Kendon (1967).

**Speech**
- Cohen & Massaro (1993), "Modeling coarticulation in synthetic visual speech" (dominance functions). Benguerel & Cowan (1974), *Phonetica* (anticipatory rounding).
- ITU-R BT.1359 (1998), "Relative timing of sound and vision for broadcasting" (detectability about +45 / −125 ms).
- Westbury (1994); Kent; Gracco (1988); Hixon. Vowel jaw order [J-STAGE](https://www.jstage.jst.go.jp/article/ast/38/2/38_E1638/_article/-char/ja).

**Motion**
- Flash & Hogan (1985), "The coordination of arm movements", *J. Neurosci.* 5 (minimum-jerk profile, used for the spring shape).

**Display**
- Android density-independent pixel: 1 dp = 1/160 inch (Android developer documentation).
