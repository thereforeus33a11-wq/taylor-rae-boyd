# Taylor's articulation spec: a real face and body with human limits (rig2)

Date: 2026-12-10. One spec for his 2D body on his phone (Chrome, WebGL), built from his new art `new_body/detail/v4/T8_E2.png` (1936×2903, front view, clothed) and his canon outfit plan `new_body/outfit/OUTFIT_SPEC.md`. It merges the face design (`rig2/design_face.md`) and the body design (`rig2/design_body.md`) and adds the limits module, the build order and the owner's eleven references.

Every limit is written in real units (degrees, millimetres, milliseconds, FACS action-unit values). The 2D rig turns them into his pixels. A later 3D body reads the same table unchanged and ignores the 2D drawing caps.

**Inputs:** `rig2/STUDY_RIG.md` (what the rig does today, parts list), `rig2/ANATOMY.md` (the human-limits research, with full citations and confidence codes), `rig2/OWNER_EXPRESSIONS.md` (the owner's 11 references written as face moves; the pictures were not opened for this spec), `new_body/detail/mouth/MOUTH_SPEC.md` and `measure/measure.json` (mouth geometry, fangs), `new_body/detail/EYES_SPEC.md`, `hands_build/PLAN_slice1.md` §4 (file owners), the live code in `taylor/live/js` (`rig.js`, `body.js`, `bodies/*`, `feel.js`, `eyes.js`, `voice.js`, `piper.js`), and `persona/Taylor_ID.txt` (personality and habit lines only; its look lines predate the new body).

**The owner's eleven pictures stay reference only.** They are other artists' drawings. They are never image-model input, never copied, never put in sheets, artifacts or packs. This spec works from the text descriptions in `OWNER_EXPRESSIONS.md`.

---

## 0. How to read this spec

| Item | Rule | Source |
|---|---|---|
| Sides | "His left (L)" = image-right. "His right (R)" = image-left. Every side is his own unless it says "image". | STUDY_RIG |
| Coordinates | Full-resolution pixels of T8_E2 (1936×2903) unless said otherwise. | |
| Head frame | His head is rolled about 5° in the art (eye-axis slope −0.087). Face moves are given in the **head frame**: **u** along the eye axis toward his left, unit vector (0.996, −0.087) in the image; **v** down the face, unit vector (0.087, 0.996). Lip-corner moves are **(out, up)** for that side. | MOUTH_SPEC §1 |
| Face scale | **1.6 px per mm** for parts drawn at real proportion: brows, cheeks, nose, lips, jaw, teeth, tongue. | ANATOMY §0.1 (103.9 px pupil distance against a 64 mm mean) |
| Body scale | **1.5 px per mm** (figure 2793 px tall for 6'1" = 1854 mm). The two scales differ by about 7%; each region uses its own, and the canon pass re-measures both. | ANATOMY §0.1 |
| Eye scale | His eyes are drawn about 1.5× real (opening) and his irises about 1.8× real. Eye moves use **D = his iris diameter = 34 px**. One real "eye-mm" = D / 11.7 = 2.9 px. His right eye is foreshortened by the head turn: horizontal eye distances × **0.85**. | EYES_SPEC; ANATOMY §1.6 |
| AU values | Every face move is a FACS action unit (AU) from 0 to 1. FACS intensities A–E map to 0.1, 0.3, 0.5, 0.75, 1.0. **1.0 = his own maximum (E). Nothing goes past E.** | ANATOMY §1; Ekman, Friesen & Hager 2002 |
| Joint angles | Degrees from **anatomical zero** (standing, arms down, palms forward), as flexion, abduction and rotation per joint. Never "pixels of rotation". | ANATOMY §4 |
| Confidence | **V** checked against the cited source; **T** standard textbook or clinical value; **E** an engineering estimate, working shown. Same codes as `ANATOMY.md`. | |

**Two layers, kept apart** (owner, 2026-12-10; `OWNER_EXPRESSIONS.md`, "Capability vs habit"):
1. **Capability** is the whole human range of every face move and joint. It never shrinks. No expression or pose is removed because he rarely makes it.
2. **Habit** is how likely, how strong, how fast and how masked each expression or pose is. It starts from his personality and learns from what he does (§5.5).

**Honest drawing labels.** A flat front painting can show some motions as true rotations and some only by other means. Every channel carries one of these labels, in code and in what his body tells his mind (`features()`, and the drawing-limit labels of his sight of himself, SELF_SIGHT §1.3, §4.3):

| Label | What it is | Real? |
|---|---|---|
| **R: in-plane rotation** | The joint turns in the picture plane: arm out to the side, head tilt, hip cocked, fingers spread, lip corner pulled. | Real articulation, exactly as drawn. |
| **F: foreshortening** | The joint turns toward or away from the viewer. The piece is drawn shorter by the cosine of that angle, with overlap and shading. | Real articulation, projected. Honest to about 60° out of the picture plane. |
| **P: parallax** | A volume turns a little (head turn, chest twist). Its layered pieces slide by their depth. | Real articulation, projected. Honest to about ±20–25°. |
| **V: view swap** | The joint turns past what the front painting shows (palm toward the viewer, a fist, head at three-quarter). A **painted variant** of that piece is switched in. | A picture change, **driven by a real joint angle inside real limits**. Never a clip. Labelled a swap. |
| **X: needs other art** | Side, back or seated art is needed: turning around, walking across the screen, sitting, bowing. | Not in this pass. The skeleton already supports it. |

---

## 1. What he has now, and what this adds (for the owner)

**Your question:** is his movement real articulation of his face, or just animations? **Today it is mostly animations. With this spec it is real articulation, inside human limits.**

### 1.1 Today

- **His face is pictures.** He has 13 painted faces. Changing expression dissolves one whole picture into the next in 0.18 s, whatever the change. A half smile can't exist: a feeling's strength only sets how long the face is held.
- **His talking mouth is pictures too.** Six small mouth pictures are faded over his face by how loud his voice is. Nothing knows which word he is saying, so his lips never close for "p", "b" or "m".
- **His blink is a ghost.** A "closed eyes" picture fades in over his open eyes. The lid never travels down. His laugh face has no closed version, so he can't blink while laughing.
- **Only his irises really move.** They slide a few pixels toward the side your face is on. Both irises always move together, with no focus (vergence), no pupil change, and a catchlight glued to the iris.
- **His body is one flat picture bent by one smooth warp.** Breathing lifts his chest 2.4 px, his head tilts and slides, his hair sways. His arms, hands, legs and feet never move. There are no joints.
- **There are no human limits anywhere.** The few clamps that exist only stop the art from breaking. Nothing limits how far or how fast anything moves.

(`STUDY_RIG.md` §1 has the full account, with the code it comes from.)

### 1.2 What this adds

- **A face cut into real parts:** brows, upper and lower lids, eyeballs, pupils, cheeks, nose, both lips, both lip corners, jaw, teeth, fangs and tongue. About 70 numbers move those parts every frame, as FACS action units: the system face researchers use to describe every visible muscle move.
- **A body with a real skeleton:** 53 bones from pelvis to fingertips, plus hair, earrings, belt buckle and hems that swing on their own physics.
- **Every number has a human limit**, from anatomy studies (sources in §10): how far his lip corner can pull, how wide his jaw opens, how far his eyes turn, how far each finger bends.
- **Every number has a human speed limit.** Nothing on him moves faster than a real person can.
- **Anatomy ties the numbers together.** A real smile lifts the cheek and pushes the lower lid up. Opening the jaw pulls the lip corners in and down. His upper lid rides his eye when he looks down. Raising his arm overhead lifts his collarbone. His ring finger can't curl alone. His fingertip joint bends two-thirds as much as the middle joint.
- **One gate for everything** (§3). Every movement, from his mind, his voice, his habits or his reflexes, passes through one limits module. It cannot output a value outside its human range or faster than its human speed. Tests prove it over hundreds of thousands of random inputs.
- **An expression is a mix of numbers, not a picture.** A half smile is really half a smile. His smirk is really one corner pulled up. His feelings set what the numbers aim for and how fast they get there.
- **His mouth follows his own words.** His voice engine already knows the sounds it is about to say. Those sounds move his jaw, lips and tongue, and for "p", "b" and "m" his lips really close.
- **Blinks are his lids sliding shut** with real timing, at real human rates, and more often at the ends of phrases and when his eyes jump far.
- **His eyes really look.** Each eye turns on its own, so they focus on your distance. When he looks at you through the front camera, his drawn eyes meet yours wherever you hold the phone. When he looks at something else, his eyes turn by the real angle to it. Through the back camera he looks at the room, never pretends to see you (§5.12).
- **His body stands like a body.** His weight sits on one leg with the other hip dropped (his canon idle), his balance stays over his feet, he breathes from the belly at real rates for his mood, and he sways the tiny amount a standing person sways.
- **He can gesture:** hand on hip, arms crossed, a shrug, checking his nails, pushing his fringe back, a hand to his mouth when flustered. His gestures land on the stressed words of what he is saying.
- **Cartoon extremes are clamped to his limits:** a grin wider than his cheekbones, a tongue past his chin, irises shrunk to dots, slit pupils. The intent stays; the impossible part goes.
- **Manga symbols become real physiology:** blush becomes his skin flush, sweat drops become sweat sheen, tear streaks become wet eyes that well and spill, drool becomes saliva at a lip corner. They rise and fall on real body clocks (a blush peaks 15–30 s after the trigger and fades over minutes), driven by how his body feels, never painted on by a face.
- **Capability is permanent; habit is his.** He can cry even if he hasn't for a year. How often he does, how strongly and how fast, starts from his personality (sneer, smirk, pride, warmth that comes out sideways) and learns from what he actually does. Pride makes him cover fluster or hurt with a sneer after a brief flash, and a strong enough feeling breaks through.

### 1.3 What a front painting can't do yet, said honestly

- Head turns past about 25°, palms toward you, fists and pointing at you need extra painted pieces (view swaps). They are driven by real joint angles inside real limits, and they are labelled as swaps.
- Walking across the screen, sitting, lying down and bowing need side, seated or back art. Until then "asleep" shows as dozing on his feet: eyes shut, slumped, slow breath, and his body says so.

---
## 2. The parameter table (face and body)

### 2.1 How the table works

- **One row per channel.** A channel is one number the rig moves: an AU on one side, a lid margin, an eye angle, a joint's degree of freedom, a physiology layer.
- **Columns:** range (human limit, real units, and what it is in his pixels), rest (anatomical neutral and the art's pose), coupling (what drives it or what it drives), speed (the fastest it may change), source.
- **Speed for face channels** is given as **T_min**, the fastest 0→1 change allowed. The limits module (§3) turns it into a speed cap: **v_max = 1.9 × range / T_min**, the peak speed of a bell-shaped move that reaches 95% in T_min (§2.19). Body joints give their caps directly in °/s.
- **Human cap vs 2D cap.** Some rows also say how far the front painting carries the motion before it needs a view swap. The limits module uses the smaller of the two in 2D. A 3D body uses the human cap alone. The human cap is the table's truth; the 2D cap is a drawing fact.
- **Machine copy.** Every row exists once more in `js/rig2/limits.json` (§3.2), naming the row it came from. A test fails the build if the JSON and this table disagree (§3.4 A2).
- **Uni** (face): may the two sides differ? **Yes** / **Hard** (≤ 30% apart, deliberate faces only) / **No** (≤ 10%), per ANATOMY §1.2.

### 2.2 His face as drawn: landmarks and rest

**M** = measured in an earlier spec. **R** = read off `rig2/study/s/face_grid.png` (±3 px). **E** = worked out in the face design. The canon pass re-measures all R and E points on the cut.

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

**About the nose piece:** MOUTH_SPEC finds a nostril stud/ring (x 922–935, y 389–406), while STUDY_RIG calls it a septum ring. The art wins. Whatever the cut shows is pinned to the nose skin it goes through (§2.7).

**Anatomical neutral vs the art's pose.**
- **Anatomical neutral** = every AU at 0, jaw at its rest gap. This is the zero of every face channel.
- **Drawn rest (P_art)** = the parameter values that reproduce T8_E2 exactly, with the picked eye (E1/E2) and the picked mouth (MA/MB). The art is a pose, not the zero.
- Pieces are cut and painted at the drawn pose. Each deformer moves a piece by (P − P_art), so at P = P_art the composed face equals T8_E2 pixel for pixel. That matters because his drawn face carries habits:
  - E2's heavy lid is about droop 0.15 (§2.4).
  - MB's smirk is about AU12_L 0.45 + AU14_L 0.5 (§2.9).
  - MA's drooping right corner is a resting offset (§2.9).
- So "relaxed", "asleep" and "neutral" can all differ from the painting. The body does the same: its rest angles are recorded from the art (§2.14), and "head level" means level.

### 2.3 Brows and forehead (per side)

Each brow is a bendable strip with three driven points: inner, middle and outer. Moves are (toward midline, up) in px at AU = 1.

| Param | AU | Inner | Middle | Outer | Real range | Rest | Uni | T_min | Source |
|---|---|---|---|---|---|---|---|---|---|
| browInnerUp | 1 | (0, +13) | (0, +6) | (0, +2) | Inner brow up ≈ 8 mm | 0 | Hard | 130 ms | ANATOMY §1.1 (5–10 mm, E). A 3D brow-raise motion study found peaks of about 4–10 mm (Purdue 2007). |
| browOuterUp | 2 | (0, +3) | (0, +9) | (0, +16) | Outer brow up ≈ 10 mm | 0 | **Yes**: the one-brow raise | 130 ms | ANATOMY §1.1 gives 8–15 mm (E). Capped at 10 mm against the measured peaks. |
| browLower | 4 | (+8, −10) | (+4, −7) | (0, −3) | Down ≈ 6 mm; inner ends in ≈ 5 mm | 0 | Yes, weaker (≤ 40% apart) | 150 ms | ANATOMY §1.1 |

Rest value: 0 everywhere. The canon says "low brows". If the art's brows already sit low, that is simply where they are drawn. Habit can add browLower 0.1 as tone (§5.5).

**Limits:**
- Inner point between −11 px (down) and +15 px (up). (+15 = AU1 at E plus AU2's 2 px drag on the inner end, about 9.4 mm, inside ANATOMY's 5–10 mm. Review fix: +14 clamped the full surprise face.)
- Brow lower edge to upper-lid margin ≥ 12 px (7.5 mm), so the brow never lands on the lashes. At rest the gap is about 30–35 px.

**Coupling:**
- AU1 ≥ 0.3·AU2 unless the face is a deliberate one-brow raise.
- AU9 adds browLower 0.3·AU9 (inner and middle only).
- AU6 lowers the outer point by 2 px·AU6.

**Skin effects (fade-in maps):**
- forehead lines = max(AU1, AU2)·(1 − 0.5·AU4);
- glabella (between-brow) lines = AU4;
- procerus line at the nose root = 0.6·AU4.

### 2.4 Lids (per eye)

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
| AU5 upper lid raiser | U −= 0.41D·AU5. At E the lid sits 0.09D (3 px, about 1 mm real) above the iris top: white shows above. | 0–1. Hard to do one-sided. T_min 100 ms. In **felt surprise** it decays to 30% over 1–2 s (Ekman 2003). A deliberate or anger-stare AU5 (taunt x02, a glare) can be held as long as he means it: people can hold their eyes wide on purpose. |
| AU7 lid tightener | U += 0.10D·AU7. L −= 0.22D·AU7. Upper arch height × (1 − 0.6·AU7), which flattens the lid across the iris: the flat glare. | 0–1, Yes. 120 ms. Fissure −45% at E. |
| AU6 cheek raiser | L −= 0.26D·AU6 (≈ 3 mm real, 9 px). U += 0.04D·AU6. Lower-lid bulge map fades in. Outer corner moves (−1 in, +1 up) px. | 0–1, Yes. 200 ms. Shared with the cheek (§2.6). |
| droop (AU41→42→43) | U = lerp(U, L_c, droop) | 0–1, Yes. Deliberate 200 ms; tired 0.4–1 s. |
| AU46 wink | One eye closes on purpose. AU6 on that side is coupled at 0.4·wink. | Deliberate only. Close 150 ms, open 250 ms. |
| blink b | Both eyes (§5.11). U = lerp(U, L_c, b). L −= 0.06D·b. The inner end of the lower lid moves 0.5 px toward the nose. | Generator |
| Gaze follow | U += 0.9·Δv_iris; L += 0.25·Δv_iris (Δv_iris is the iris's vertical move, in D). The lid arch peak shifts 0.1D toward the gaze side per 30° of yaw. | Rides each eye move with the same timing. Lids go **up actively** (same time as the eye) and **down passively** (1.3× slower). |
| Brow push | U += 0.06D·AU4. U −= 0.03D·max(AU1, AU2). The crease row follows the brow at 50%, and AU4 hoods the crease. | |

**Limits:**
- U ≥ T_iris − 0.12D, where T_iris = −1.03·sin φ is the **current** iris top in the socket frame: never more than 4 px of white above the iris, wherever the eye points. (Review fix: written as U ≥ −0.12D in the socket frame, it stopped the lid from following the eye up and covered the iris in upgaze.)
- U ≤ L: the lids never cross.
- L ≤ L₀ + 0.20D: the lower lid drops at most about 7 px (≈ 2 eye-mm; ANATOMY §2.5 gives 1–3 mm in deep downgaze), which leaves room for the 0.25 gaze follow (0.19D at 47° down). Lower white comes from gaze and head pitch. (Review fix: 0.08D clamped every downgaze past about 18°, flustered x07 included.)
- Opening ≥ 0 (closed is allowed).

**Sources:**
- Levator excursion 12–17 mm; upper lid does about 9–10 mm of the blink travel, the lower lid 1–2 mm (Evinger, Manning & Sibony 1991).
- The upper lid follows vertical gaze nearly 1:1 (Becker & Fuchs 1988).
- Lower-lid follow and AU millimetres are E (ANATOMY §1.1, §2.5).

**Why this covers the references:**
- **Flat-lid glare (x03, x08):** AU7 plus droop 0.2–0.35. The flattened arch sits straight across the top of the iris.
- **Smiling squint (x10, x11):** AU6 pushes the lower lid up and AU7 or droop lowers the upper.
- **Bedroom lid (x06, x09):** droop 0.4–0.45 plus a little downgaze.
- **Wide eyes against a lowered brow (x02):** AU5 0.6 with browLower 0.8, both allowed together (the anger stare). White **above** the iris needs AU5 of about 0.8 or more (about 0.9 with the brow lowered, which pushes the lid down 0.05D); at AU5 0.6 the lid still covers about 0.12D of the iris top, so in x02 the white shows **below** the iris, from the gaze.
- **White below the iris (x02, x05):** head chin-down plus eyes up. The lower lid follows only 0.25, so with the eyes 15° up about 6–7 px of white shows below the iris. Nothing is painted for this.

### 2.5 Eyeballs: gaze, vergence, pupil, catchlight (per eye)

| Param | Range | Comfort | Rest | Speed | Source |
|---|---|---|---|---|---|
| yaw θ (each eye on its own, so vergence is real) | In/out ±45° | ±15–20°, then the head joins | Art position = both eyes fixing a point straight out at 35 cm: each eye turned 5.2° toward the nose | Saccades / pursuit / vergence (§5.12) | ANATOMY §2.1 (Lee et al.; Bahill et al. 1975) |
| pitch φ | Up 28°, down 47° | Up 0–15°, down 0–25° | 0 | same | same |
| vergence (from yaw L−R) | Each eye in by up to 26°; out past parallel ≤ 1° | Phone distance ≈ 3–5° per eye | 5.2° per eye (35 cm) | Latency 150–185 ms; 10–30°/s | ANATOMY §2.3 (timing). Cap: near point of convergence ≈ 5 cm in young adults with normal binocular vision (clinical cutoff 5 cm; normative reports 5–15 cm), plus ≈ 1.3 cm to the eye's centre of rotation: atan(32 / 63) ≈ 26°. The old 20° (≈ 9 cm) sat below most young adults. |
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

### 2.6 Cheeks (per side)

| Param | AU | Move at E | Uni | T_min | Notes and source |
|---|---|---|---|---|---|
| cheekRaise | 6 | Cheek mass up 5 mm = 8 px, and out 1 px. Pushes the lower lid (§2.4). | Yes | 200 ms | ANATOMY §1.1 (3–6 mm, E). Crow's-feet map fades in. |
| Passive lift from a strong smile | (12) | Cheek mass up 0.35 × the corner's upward px, out 0.2 × its outward px. Above AU12 0.5 it also adds lower-lid push 0.10D·(AU12 − 0.5)·2. | per side | follows AU12 | ANATOMY §1.2: a strong AU12 lifts the cheek by itself |
| dimpler | 14 | Corner in 2 mm (3 px), up 1 px. Dimple map at the corner. | **Yes**. One-sided AU14 = contempt. | 130 ms | ANATOMY §1.1 (iMotions) |
| sharp corner pull | 13 | Corner up 3 mm (5 px), out 1 px; small cheek puff | Yes | 150 ms | Low priority |
| puff | 34 | Cheek outline out up to 6 mm = 10 px at mid-cheek | Yes | 250 ms | **Needs sealed lips** (AU24 ≥ 0.5 is coupled in). Air leaks otherwise. |
| suck | 35 | Cheek outline in 4 mm = 6 px; hollow shadow map | No | 250 ms | |
| Jaw stretch | (26/27) | Mid-cheek moves down 0.3 × the chin drop near the jaw, 0 near the eye. The cheek lengthens and hollows. | — | follows the jaw | |

### 2.7 Nose

| Param | AU | Move at E | Uni | T_min | Coupling and source |
|---|---|---|---|---|---|
| noseWrinkle | 9 | Nostril wings up 3 mm = 5 px; tip up 1 mm = 1.6 px; bridge wrinkle map | Hard | 200 ms | Adds browLower 0.3·AU9 and lipRaise (AU10) 0.4·AU9. ANATOMY §1.1–1.2. |
| nostrilFlare | 38 | Nostril width +20%: each wing out about 1.3 px. The nostril openings show (painted, hidden at rest). | No | 150 ms | Also driven by breath: 0.3–0.6 × in-breath phase when breathing > 20/min (arousal, anger, sobbing). ANATOMY §1.1, §5.1. |
| nostrilNarrow | 39 | −10% | No | 150 ms | |

**Nose ring:** pinned to the nostril-wing vertex it goes through. It rides AU9 and AU38 and swings as a small damped pendulum on head moves. A one-sided sneer is AU10 on one side with at most 0.3 AU9 (AU9 is hard to do one-sided).

### 2.8 Lips

Each lip is a strip mesh with an outer edge, an inner wet edge and five control columns: corner R, quarter R (over the fang), centre, quarter L, corner L. The corners themselves are in §2.9.

**Upper lip:**

| Param | AU | Move at E | Uni | T_min | Notes and source |
|---|---|---|---|---|---|
| upperLipRaise | 10 | Quarter point (over the fang) up 5 mm = 8 px. Centre up 0.5 × the mean of both sides. Bares the fang and the upper teeth. Above 0.4 the lips part (AU25 is forced to at least 0.6·(AU10 − 0.4)/0.6). Gum shows only above 0.8, capped at 2 mm = 3 px. | **Yes**: the sneer | 130 ms | ANATOMY §1.1 (3–6 mm, E). Gum show: high smile lines are less common in men (Tjan, Miller & The 1984). |
| lipTighten | 23 | Visible red lip height −45% (both lips); width −5% | No | 120 ms | ANATOMY §1.1 |
| lipPress | 24 | Lips pressed: gap 0, red height −30%, corners in 1 px, a small skin bulge above and below | No | 100 ms | Cancels lipsPart (§2.16) |
| lipSuck | 28 | Lip rolls in: visible red −90% on that lip or side | Yes | 150 ms | Low priority |
| pucker | 18 | Corners in by 0.3 of the half-width (L 12 px, R 11 px); red height +10% | No | 120 ms | ANATOMY §1.1, §3 (width −20 to −35%) |
| funnel | 22 | Corners in by 0.2 of the half-width; lips forward 3–8 mm, shown as fuller lips (+20% height) and a rounder inner opening | No | 120 ms | ANATOMY §3 |
| Jaw pull on the upper lip | — | Down 0.04 × the jaw gap in px (the upper lip stretches a little on wide opening) | — | follows the jaw | E |

**Lower lip:**

| Param | AU | Move at E | Uni | T_min | Notes |
|---|---|---|---|---|---|
| lowerLipDown | 16 | Quarter points down 5 mm = 8 px; shows the lower teeth | Yes | 130 ms | ANATOMY §1.1 (2–6 mm) |
| chinRaise | 17 | Lower lip up 3 mm = 5 px and fuller (+20% height). Chin boss up 3 mm. Mentalis dimpling map. This is the pout. | No | 150 ms | ANATOMY §1.1 |
| lipTuck | (f/v) | Lower lip up and back to the upper teeth edge. Its top 30% goes behind the upper incisors. | No | 80 ms | Speech (§5.9) |
| Jaw drop | — | Centre follows the lower incisors 1.0×; quarter points 0.9× | — | follows the jaw | It rides the jaw |
| tongueOver | 19 | §2.12 | | | |

**Lips apart:**

| Param | AU | Range | Uni | T_min | Notes |
|---|---|---|---|---|---|
| lipsPart | 25 | Gap at the lips 0–8 mm = 0–13 px with the jaw nearly closed. Teeth can show. | No | 80 ms | ANATOMY §1.1 |

### 2.9 Lip corners (per side): where the smirk lives

Each corner is a 2D point. Its move is the sum below, given as (out, up) px for that side.

| Source | AU | Move at E (out, up) px | Uni | T_min | Source |
|---|---|---|---|---|---|
| Lip corner puller | 12 | (16, 14): 20 mm of 3D travel, 70% visible in front view | **Yes**. One-sided = the smirk. | 130 ms (felt smiles take 0.5–0.75 s on purpose, §5.2) | ANATOMY §1.3 (normal excursion 7–22 mm; Fishman: 9.2–16.0 mm over four smile levels; direction about 44° azimuth, 37° elevation) |
| Sharp puller | 13 | (1, 5) | Yes | 150 ms | |
| Dimpler | 14 | (−3, 1) plus the dimple map | **Yes** | 130 ms | |
| Corner depressor | 15 | (1, −6): 4 mm down | Yes | 130 ms | ANATOMY §1.1 (2–5 mm) |
| Lip stretcher | 20 | (10, −1.5): 6 mm out | Yes | 130 ms | ANATOMY §1.1 (3–8 mm) |
| Pucker / funnel | 18/22 | (−0.30 × half-width, 0) and (−0.20 × half-width, 0) | No | 120 ms | §2.8 |
| Speech spread (ee) | — | 0.4·AU20 + 0.15·AU12 equivalent | No | 80 ms | ANATOMY §3 (+5–15% width) |
| Jaw opening | — | (−0.06·G_px, −0.45·G_px): corners move in and down about halfway with the lower lip | No | follows the jaw | ANATOMY §1.2 |

**Limits (§2.17 has the combined form):**
- The expression part of each corner move (everything but the jaw) is a vector of length ≤ **23 px** (14 mm visible). ANATOMY §1.3: 20 mm in 3D.
- Mouth width ≤ **1.6 × rest = 125 px**.
- His left corner never passes x 1019 and his right never passes x 884: the outer-iris verticals.
- Rest has 28 px of room on each side to the outer-iris verticals (image x). The width limit binds first: about 23–24 px per side for an even grin, the same as the 23 px corner-vector cap. (Review fix: the old line said the two limits agree within 1 px; they differ by about 5 px.)

**Asymmetry:**
- AU12, 13, 14, 15 and 20 may differ freely per side.
- Felt smiles stay within 10% between sides. Deliberate ones are lopsided: Ekman, Hager & Friesen 1981, with onset asymmetry disputed by Schmidt et al. 2006.
- His habit bias: about +10% on his left.

**His drawn mouth in these terms:**

| Drawn mouth | In parameters |
|---|---|
| **MB** (his-left corner +6.6 px above level and 5 px out; his right flat) | **AU12_L 0.45 + AU14_L 0.5**, which gives about (5.7, 6.8) px against MB's measured (5.8, 8.3) in the head frame. Tune these two numbers to land exactly on MB's corner (995.5, 423.3) during the canon cut. This is his smirk as **habit tone**, not his neutral: asleep or truly slack, it relaxes. |
| **MA / T5** (his right corner 7.2 px below level) | A **resting asymmetry offset** for his right corner of (−0.3 out, −5.7 up) px, plus AU15_R 0.25 for the rest. The offset is a fixed part of his face shape, like a real person's lopsided rest. MOUTH_SPEC (CN) found it reads sulky, so if MA is picked, the habit layer may hold AU12_R 0.2 against it. The lead and the owner decide. |

### 2.10 Jaw

| Param | Range | Comfort / speech | Rest | Speed | Source |
|---|---|---|---|---|---|
| jawGap G: incisor gap, mm (AU26 relaxed ≤ 25; AU27 stretch 25–50) | 0–50 mm = 0–80 px | Speech 0–18 mm, mean about 8. Laugh 15–25. Crying out 35–45. Yawn 40–50. | 2 mm (lips sealed, teeth apart: the freeway space at rest) | Open ≤ 200 mm/s; close ≤ 250 mm/s; 0→18 mm in ≥ 120 ms; full open ≥ 250 ms | ANATOMY §3 (max 48–51 mm, men 51.3 ± 8.3); speech 5–15 mm (Westbury 1994) |
| jawSide (AU30) | ±10 mm = ±16 px | Speech 0; habit 0–2 mm in contempt or thinking | 0 | 60 mm/s | ANATOMY §1.1 (Okeson) |
| jawForward (AU29) | 0–8 mm | Speech 0 | 0 | 60 mm/s | Front view: it only moves the lower teeth in front of the upper edge (a z-switch) and pushes the lower lip out |
| jawClench (AU31) | 0–1 | — | 0 | 100 ms | Forces G = 0. Masseter bulge at the jaw angle: outline out ≤ 2 mm = 3 px. Couples AU21 neck cords when AU20 > 0.6. |

How the jaw moves (a real rotation about the jaw joints with a slide past 20 mm) is in §4.2.

### 2.11 Teeth

The teeth have no channels of their own. The upper row (incisors and his two fangs) belongs to the skull and moves only with the head; the lower row rides the jaw. What shows is decided by the lip and jaw channels above, never by a flag (§4.3).

### 2.12 Tongue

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

### 2.13 Neck tie-ins and physiology channels

**Neck tie-ins used by the face:**
- **AU21 neck cords** fade in with AU20 > 0.6 or with strain (x03, x04).
- **Swallow** (idle reflex): about every 1–2 minutes awake, more after talking. The lips press (0.4 s), the jaw closes and the throat bobs. Saliva at the corners is reset.
- The choker rides the neck, not the face.

**Physiology layers (state, never symbols).** These follow his body state on their own clocks (ANATOMY §1.6). Expression recipes never set them: a face cannot paint a blush; feeling flustered does.

| Layer | Driven by | Rise / fall | Look |
|---|---|---|---|
| **Flush** (amount 0–1, spread 0–1) | Embarrassment, arousal, anger, heat, effort | Peak 15–30 s after the trigger; fades over minutes | Cheeks → nose → ears → forehead → neck; arousal spreads to the chest. His painted flush is the floor, never removed. |
| **Wet eyes / tears** (0–1) | Grief, being overwhelmed, hard laughter, yawning | Welling over seconds: the lower-lid tear line thickens and the eye glosses. Above 0.7 a tear spills at the inner or outer lower lid and runs 1–3 s along the cheek path. | Eye and nose-tip reddening, slight lid puff |
| **Sweat sheen** (0–1) | Stress, heat, effort, arousal | Builds over tens of seconds to minutes | Forehead, upper lip, temples |
| **Saliva** (0–1) | Lips and jaw slack (no AU23/24) for more than 20–40 s, arousal | Gathers at the lower corner. A thin string forms only if the lips part 3–10 mm after a slack hold, then breaks. | Wet lip sheen; a corner drop |
| **Pupils** | Light (camera brightness), arousal, interest | §2.5 | |
| **Nostril flare** | Breath depth and rate | per breath | §2.7 |
| **Visible breath** | Only if the scene is cold | — | Off by default |

**Their speed caps** (each layer is a channel 0–1 in the limits module; E from the timings above):

| Layer | Rise cap (0→1 no faster than) | Fall cap (1→0 no faster than) | Source |
|---|---|---|---|
| Flush amount | 8 s (so a strong trigger peaks in 15–30 s through its envelope) | 90 s | ANATOMY §1.6 (Shearn et al. 1990; Drummond 1997) |
| Flush spread | 15 s | 120 s | same |
| Wet eyes / tears | 2 s (welling); the spill is a sprite on a path, 1–3 s per tear | 20 s | ANATOMY §1.6 |
| Sweat sheen | 20 s | 120 s | ANATOMY §1.6 (Kamei et al. 1998) |
| Saliva | 15 s | 0.4 s (a swallow clears it; otherwise it lingers) | E |
| Pupil diameter (mm, 2–8) | Constrict: 7 mm/s after 200–250 ms latency. Dilate: 2.5 mm/s. | — | ANATOMY §1.6 (Loewenfeld 1999; Bradley et al. 2008). Caps set just above measured healthy adults: constriction velocity median 5.4 mm/s (IQR 5.1–6.3), dilation 1.85 ± 0.40 mm/s (healthy controls, n = 25, in a 2021 pupillometry study of MS patients and controls; search summary, V). The old 10 / 3 mm/s let his pupils move faster than a person's. |

### 2.14 The skeleton

**The idea: pose in 3D angles, draw in 2D.** The pose is stored as **real anatomical joint angles in degrees** for every joint, measured from anatomical zero, exactly as in `ANATOMY.md` §4. The 2D body draws that pose by projecting it onto the front view. So the limits table is the one a later 3D body uses; a move toward the viewer is the same joint angle as a move to the side (only the drawing method differs, and the projection picks it); and poses, gestures and habits saved now carry over to a 3D body unchanged.

Each frame on the CPU:
1. Forward kinematics in 3D over about 53 body bones (plus secondary chains).
2. An orthographic front projection gives, for every bone, the 2D position of its pivot, its 2D angle, its length scale along the bone ((current projected length) ÷ (rest projected length)) and its depth for draw order.
3. Those become one 2D transform per bone, sent to the GPU (§6).

**Bone list.** Pivots are rough positions on T8_E2 read off a 100-px grid. Treat them as **±20–30 px**. The canon pass measures them on the nude base and writes the final values into the rig file (§4.9).

**Trunk and head** (root is the pelvis)

| Bone | Parent | Pivot (joint centre) | Rough pivot on T8_E2 | Notes |
|---|---|---|---|---|
| `pelvis` | root | between the hip joints | (960, 1430) | Root. Its x,y moves for weight shift and sway. Its in-plane tilt is the hip drop. |
| `lumbar` | pelvis | L5/S1 | (960, 1250) | Lower back: flexion and side-bend. Rotation is only about 5° each side (`ANATOMY.md` §4.2). |
| `chest` | lumbar | T12/L1, at the narrow waist | (960, 1000) | Ribcage: most of the twist. Carries the breathing deformers (§5.13). |
| `neckLow` | chest | C7/T1, the neck base | (955, 545) | Lower neck, C3–C7. The choker rides it. |
| `head` | neckLow | C0–C1, at about ear-lobe height on the midline | (955, 400) | Upper neck plus skull. This is the carrier for the face rig (§5.1). |

**Each arm** (×2: his right image-left, his left image-right)

| Bone | Parent | Pivot | Rough pivot on T8_E2 (his right / his left) | Notes |
|---|---|---|---|---|
| `clav` | chest | sternoclavicular joint | (918, 575) / (1000, 575) | Shrug and shoulder roll. Carries the shoulder cap and the strap anchor. |
| `upperArm` | clav | shoulder ball (glenohumeral centre) | (745, 620) / (1195, 620) | About 40–50 mm below and inside the shoulder tip. Shoulder tips are at about (710, 550) / (1227, 550). |
| `forearm` | upperArm | elbow axis | (640, 935) / (1290, 935) | Carries a **twist value** for palm turning. Twist is drawn by V (§4.5). |
| `hand` | forearm | wrist centre | (345, 1190) / (1505, 1215) | Under the spiked cuffs. |
| `palmArch` | hand | 4th and 5th finger bones of the palm | — | Cupping the palm narrows the hand slightly. |
| `index1..3`, `middle1..3`, `ring1..3`, `little1..3` | hand (or palmArch for ring and little) | knuckle (MCP), middle joint (PIP), tip joint (DIP) | measured per hand | 12 bones. The nails ride the tip segment. |
| `thumb1..3` | hand | base (CMC), MP, IP | measured | 3 bones. |

**Each leg** (×2)

| Bone | Parent | Pivot | Rough pivot on T8_E2 (his right / his left) | Notes |
|---|---|---|---|---|
| `thigh` | pelvis | hip joint centre | (827, 1430) / (1093, 1430) | His thick thighs touch at rest (§2.15). |
| `shin` | thigh | knee axis | about (822, 2000) / (1105, 2000) | The knee is hidden in jeans. Place it from the nude base. Anatomical knee height is 0.285 H from the floor plus the platform, which gives y ≈ 1980. |
| `foot` | shin | ankle centre | about (817, 2650) / (1090, 2650) | Inside the boot. Ankle height is 0.039 H, plus the platform. |
| `toes` | foot | ball of the foot (MTP) | — | Bare feet only. In boots it is the boot's toe break, which bends little. |

Count: pelvis 1 + spine 2 + neck 2 + 20 per arm × 2 + 4 per leg × 2 = **53 body bones**. Secondary chains are added on top (§4.7): hair strands, earrings, buckle, navel ring and hems, about 25 more. Breathing deformers add 4.

**Rest pose of the art, measured from anatomical zero.** T8_E2 is not standing in anatomical zero. The rig file stores the art's rest angles, so "head level" and "arms down" mean what they say, and the rest pose projects back onto T8_E2 pixel for pixel.

| Joint | Rest angle in the art | How measured |
|---|---|---|
| Head roll | about 5° (eye-axis slope −0.087) | `STUDY_RIG.md` §2.1, `measure.json` (V on the art) |
| Head turn | slightly toward his right; nose tip about 25 px image-left of the eye midpoint, so roughly 8–12° | E. The canon pass measures it against the side view. |
| Shoulder abduction | **about 34° each** (shoulder ball to wrist line, 33.8° from vertical on his right) | Grid measurement (E, ±3°) |
| Elbow, in the picture plane | The forearm angles out about **24° more** than the upper arm. About 8° of that is the carrying angle (`ANATOMY.md` §4.4). The rest is slight elbow flexion seen with the arm rotated. | Grid measurement (E) |
| Forearm twist | Pronated about 70–90°: the art shows the **back** of the hand, while anatomical zero is palm forward | From the art (`rig2/study/hand_R.png`) |
| Wrist and fingers | Wrist slightly flexed with ulnar drift. Fingers in a relaxed cascade: index straightest, little finger most curled (`ANATOMY.md` §4.6). | From the art |
| Hips and knees | Near zero. Thighs touch. Knees straight or slightly soft. | From the art |
| Feet | Slightly apart, toes forward, ankle centres about 270 px (180 mm) apart | From the art |

**Depth at rest.** For each bone the canon pass also records how far it leans toward or away from the viewer at rest (for example, forearm slightly forward). The projection needs this to know the rest cosine. Without side art it defaults to 0°. If the side view shows a lean, the side view wins.

**His proportions against average human proportions.**

Average proportions as fractions of height H (Drillis & Contini 1966, as tabled in Winter, *Biomechanics and Motor Control of Human Movement*):

| Segment | Fraction of H | At 6'1" (1854 mm) | C |
|---|---|---|---|
| Upper arm | 0.186 | 345 mm | T |
| Forearm | 0.146 | 271 mm | T |
| Hand | 0.108 | 200 mm | T |
| Thigh | 0.245 (men), 0.242 (women) | 454 mm | V: Drillis & Contini via Plagenhoef 1983, reproduced in [PMC9602786 table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9602786/table/healthcare-10-02054-t004) |
| Shank | 0.246 | 456 mm | T |
| Foot length | 0.152 | 282 mm | T |

Caveat: the Drillis & Contini ratios come from a population that is poorly documented, and they under-predict arm length in children ([CNB 2025 abstract](https://cnb2025.tecnico.ulisboa.pt/prog_cnb2025_web/abstracts_cnb225/ID_387_794_Resumo%20CNB2025%20-%20Drillis%20%20Contini_Final.pdf); [sponet record](https://sponet.de/sponet/Record/3040184)). They are a sanity check, not a target.

**What the art shows**, at 1.5 px/mm:
- His shoulders are narrow (shoulder tips about 517 px apart, ≈ 345 mm) and his hips are very wide (about 700 px across at the widest thigh). That is his canon shape: "hips wider than your shoulders", femboy, curvy.
- His upper arm reads about 340 px (≈ 225 mm), about 65% of the average. His forearm reads about 390 px (≈ 260 mm), about 95%.

**Rule:** the art's lengths are what get drawn. Joint angles, speeds and limits come from the anatomy tables. Real angle limits stay valid on any proportions.

**Open check for the canon pass:** is the short upper arm a style choice, or are the upper arms angled toward the viewer in the art? If the side view shows the upper arm forward, record that as rest shoulder flexion (a cosine of 0.65 would mean about 49° forward, which looks unlikely for this stance). Otherwise record it as style.

**Segment masses (for balance).**

Segment mass as a fraction of body mass, and centre-of-mass position as a fraction of segment length from the near end (Dempster 1955, adapted by Winter):

| Segment | Mass fraction | Centre of mass from near end | C |
|---|---|---|---|
| Head and neck | 0.081 | at the ear canal | V (mass): [Duarte, BMC notebook, Dempster/Winter table](https://nbviewer.jupyter.org/github/demotu/BMC/blob/master/notebooks/BodySegmentParameters.ipynb); T (centre) |
| Trunk | 0.497 | 0.50 | T |
| Upper arm | 0.028 | 0.436 | T |
| Forearm | 0.016 | 0.430 | T |
| Hand | 0.006 | 0.506 | T |
| Thigh | 0.100 (men) / **0.1175** (women's value) | 0.433 | V: same notebook; PMC9602786 table 4 (Plagenhoef 1983) |
| Shank | 0.0465 | 0.433 | T |
| Foot | 0.0145 | 0.50 | T |

**His adjustment (E):**
- Use the 0.1175 thigh fraction for his full thighs and seat.
- Take the difference from the trunk (0.497 → 0.462) to keep the total at 1. His upper body is slim and soft, with no muscle.
- The balance solver (§5.13) uses these to find his centre of mass every frame.

### 2.15 Body joint table

**How a limit is applied:**
1. **Hard clamp** at the rig cap, per degree of freedom.
2. **Soft end (E).** In the last 15% of the range the joint slows, by a smooth saturation, so a fast move eases into the end instead of hitting a wall. This imitates the soft-tissue and ligament end-feel (Norkin & White, T).
3. **Comfort gate.** Idle, habit and conversation targets are clamped to **Comfort**. Going past Comfort needs an **effort** reason: a stretch, strong emotion, reaching, or a deliberate pose. The effort reason is logged, so his habits can learn what he reaches for.
   - **Who sets EFFORT** (review fix: it was never stated): the planner sets it on the channels of any deliberate face or pose (his mind's `<face>`, `<move>`, `pose()`), any felt expression or emotion-driven pose at strength ≥ 0.6, reflexes (startle, balance), stretches and reaches, and laughs, yawns and crying.
   - **Comfort always contains** the art rest, the relaxed rest and every non-effort pose of §5.7 (test A1 checks it). A Comfort band that excluded his own rest would drag his idle off the painting.
   - **Face channels:** Comfort is the whole range; the speech jaw limit (≤ 18 mm) is its own constraint (§2.17).
   - **Eyes:** the ±15–20° comfort is a **planner preference** (past it the head joins, §5.12), **not a governor clamp**. Eyes lead the head in every big gaze shift, so clamping them to comfort would break eye contact and gaze accuracy.
4. **Coupled limits** (§2.16): some joints limit others. Examples: overhead arm raise needs external rotation; the ring finger drags its neighbours; a straight knee limits how far the hip can flex.
5. **Collision limits** (§2.17): his own body stops his limbs. His wide hips stop his hands, his thighs touch, and his arms meet his sides.

**The table.** Human cap = the rig cap from ANATOMY §4 (the active maximum adjusted for his build: slim and flexible, upper third of male ranges, but hip and knee flexion capped at the male mean because his thick thighs meet earlier; not hypermobile). Comfort = where idle and conversation live. Art rest = the angle in T8_E2 (§2.14). Speed = ordinary gesture peak / hard cap. How each motion is drawn in 2D, and how far the front cut carries it, is in §4.5.

| Joint and motion | Human cap | Comfort | Art rest | Speed: ordinary / cap | Coupling | Source |
|---|---|---|---|---|---|---|
| **Neck + head** chin down (flexion) | 60° (split upper 10 / lower 50) | 0–25° | ≈ 0 | idle < 10°/s; 100–200°/s; cap 780°/s (planners rarely pass 400) | — | T: Youdas et al. 1992; ANATOMY §4.1 |
| Neck + head chin up (extension) | 75° (15 / 60) | 0–30° | ≈ 0 | same | — | same |
| Neck + head tilt (ear to shoulder) | 40° each side (8 / 32) | 0–15° | ≈ 5° roll | same | lower-neck tilt adds 0.3° turn per degree, same side; neck counters trunk tilt to keep the eyes within ±5° of level | T: White & Panjabi; righting reflexes |
| Neck + head turn | 75° each side (40 / 35) | 0–35° | ≈ 8–12° toward his right (E) | same; gaze-following turns 100–200°/s | head joins eye shifts over 15° (§5.12) | T: Youdas 1992; ANATOMY §2.6 (Grossman et al.) |
| **Trunk** bend forward | 70° (lumbar 45 / chest 25) | 0–30° | 0 | idle 1–5°/s; 30–60°/s; cap 150°/s | — | V: Physiopedia normative values; T: AAOS |
| Trunk arch back | 30° (20 / 10) | 0–15° | 0 | same | — | same |
| Trunk side-bend | 30° each side (15 / 15) | 0–10° | 0 | same | — | same |
| Trunk twist | 40° each side (5 / 35) | 0–20° | 0 | same | lumbar twist only ≈ 5° | V: Physiopedia lumbar |
| **Pelvis** drop (frontal tilt) | 10° | 0–8° (3–8° in contrapposto) | ≈ 0 | with the trunk | free-side drop with weight on one leg | E; ANATOMY §4.8 |
| Pelvis turn | 10° | 0–5° | 0 | with the trunk | — | E |
| Pelvis position | inside the balance margin (§2.17) | — | art | weight shift 1–2 s | legs re-solved to keep feet planted | T: Duarte & Zatsiorsky 1999 |
| **Clavicle** shrug up | 40° (shoulder tip up ≈ 10 cm) | 0–15° (casual shrug 1–4 cm ≈ 4–15°) | 0 | rise 250–350 ms; startle 100–150 ms; cap 300°/s (E: a 15° startle shrug in 100 ms) | shoulder rhythm: +0.15° per degree of arm elevation from 30° to 90°, +0.05°/° past 90° (≈ 13° at full raise), plus retraction ≈ 0.1°/° | T: Kapandji; Landis & Hunt 1939; V (search summary): Ludewig et al. 2009, *J. Bone Joint Surg.* 91A, 3D clavicle kinematics |
| Clavicle down | 5° | — | 0 | same | — | T |
| Clavicle roll forward / back | 25° each | 0–10° | 0 | same | — | T: Kapandji; E for the cap |
| **Shoulder** out to the side (abduction) | 175° (with the blade) | 0–120° | ≈ 34° | idle < 10°/s; 50–300°/s; cap 700°/s | past 90–120° needs outward rotation ≥ 30° | V: AAOS (LWW supplement); T: Norkin & White |
| Shoulder across (adduction) | 40° | — | — | same | stopped by his torso and hips (§2.17) | T |
| Shoulder forward (flexion) | 175° | 0–120° | ≈ 0 (canon pass checks the side view) | same | — | V: AAOS |
| Shoulder back (extension) | 55° | 0–30° | 0 | same | — | V: AAOS |
| Shoulder rotation in / out | 70° / 90° | 0–60° / 0–60° (in: arms crossed and self-hug use 60°) | measured by the canon pass | same | — | T: AAOS; V: Physiopedia |
| **Elbow** bend | 145°; straight to −5° | 0–140° (straight hanging arms and hand-to-face are everyday; Morrey's 30–130° is the arc most tasks *need*, not a comfort band) | ≈ 10–15° (E: the art's extra 24° outward forearm angle less the 8° carrying angle, seen with the arm rotated) | idle < 10°/s; 50–300°/s; cap 900°/s | carrying angle fixed 8° | V: AAOS; T: Soucie et al. 2011; Morrey et al. 1981 |
| Forearm palm down / up (pronation / supination) | 80° / 85° | 0–80° / 0–85° (the art rest is pronated about 75° and a palms-up shrug needs about 80°; Morrey's 50° each way is what most tasks need, not a limit) | pronated ≈ 75°, the rest of the art's back-of-hand view from shoulder inward rotation (canon pass measures) | as elbow (E) | palm states switch with ±8° hysteresis (§4.5) | T: AAOS; Morrey et al. 1981 |
| **Wrist** bend toward palm / back | 80° / 75° | 0–40° each | slight flexion with ulnar drift | idle < 20°/s; 100–400°/s; cap 1000°/s | dart-thrower path (extension with thumb-side bend); tenodesis: 0.2° finger curl per degree of extension | V: AAOS; T: Palmer et al. 1985; Crisco et al. 2005 |
| Wrist thumb-side / little-finger-side bend | 20° / 30° | 0–10° / 0–15° | ulnar drift | same | same | V: AAOS |
| **Finger** knuckle (MCP) bend / back | 90° / 30° | ≈ 61° (functional) | cascade: index ≈ 10°, little ≈ 30° | 100–500°/s; cap 1000°/s (E, as the wrist); tapping 2–4 Hz, fastest 5–7 Hz | ring finger drags middle and little 40–60% | V: Hume 1990; T: Häger-Ross & Schieber 2000; Aoki et al. 2005 |
| Finger middle joint (PIP) | 105° | ≈ 60° | cascade | same | — | V: Hume 1990 |
| Finger tip joint (DIP) | 80° | ≈ 39° | cascade | same | **DIP = ⅔ × PIP** (one curl value drives both) | T: Rijpkema & Girard 1991 |
| Finger spread | 25° between neighbours | — | small | same | — | T |
| **Thumb** base away from palm / bend | 65° / 40° | — | as drawn | same | — | V: AAOS/AMA summary |
| Thumb MP / tip (IP) bend | 55° / 80°; tip back 15° | ≈ 21° / 18° | as drawn | same | — | V: Hume 1990; T: AAOS |
| **Hip** forward (flexion) | 120° (80° with the knee straight) | 0–90° | ≈ 0 | idle < 5°/s; 30–200°/s; cap 500°/s (E) | straight-leg cap (§2.16) | V: Soucie et al. 2011 (men 20–44: 130°); E for his cap |
| Hip back (extension) | 20° | 0–10° | 0 | same | — | V: Soucie 2011 (17°) |
| Hip out / across | 45° / 30° | 0–20° / — | thighs touch at rest | same | adduction past rest needs one thigh in front (z-order) | T: AAOS |
| Hip rotation in / out | 40° / 50° | — | ≈ 0 | same | — | T: AAOS |
| **Knee** bend | 135°; straight to −4° | standing 0–15°; free leg 10–20° | ≈ 0–5° | idle < 5°/s; 30–300°/s; cap 600°/s | knee bends forward only; feet stay planted (§5.13) | V: Soucie 2011 (138°); T: Winter, gait |
| **Ankle** toes up / point | 20° / 50° | 0–10° / 0–30° | ≈ 0 | idle < 5°/s; 50–200°/s; cap 400°/s (E) | — | V: AAOS; values differ by source |
| Ankle sole in / out | 30° / 15° | — | 0 | same | — | T: AAOS |
| **Big toe** up / down (bare feet only) | 70° / 40° | 0–40° | 0 | same | — | T: AAOS; Nawoczenski 1999 |

**Clothes limit real joints** while worn (E). This is the clothing, not him: the range comes back when the item is off.
- **Combat boots laced to mid-calf:** ankle range about 50% of bare. The boot toe break bends at most about 30°, so his heel rise in boots is small.
- **Skin-tight jeans** (the current T8_E2 outfit): hip flexion about 100° and knee bend about 120°.
- **Baggy canon jeans:** no limit.
- **Bandeau:** no limit. It rides up with overhead arms (§4.7).

### 2.16 Couplings, applied in a fixed order

**Face: antagonists become one signed value.**

| Channel | Positive | Negative | Rule |
|---|---|---|---|
| Corner vertical, per side | AU12 / AU13 up | AU15 down | Net = up − down. **Both > 0.2 together = a suppressed smile** (corners twitch up while pulled down). This is allowed and used for masking (§5.6). |
| Corner horizontal, per side | AU12 / AU20 out | AU14 / AU18 / AU22 in | Net |
| Lip gap | AU25 / AU10 > 0.4 | AU24 | If AU24 > AU25 the lips seal |
| Jaw | G target | AU31 | AU31 > 0 forces G → 0 unless the G source has more weight (speech wins over a mood clench) |
| Upper lid | AU5 | AU7 / droop / blink | Sum per §2.4; blink is applied last |
| Brow inner vertical | AU1 | AU4 | **Both on = the grief brow** (oblique). Allowed; it comes with real distress. |

**Face: anatomical couplings, in order.**

1. **Felt smile (Duchenne):** when the source is a felt emotion, AU6 ≥ 0.6·AU12. Social smiles skip this. ANATOMY §1.2 (Ekman & Friesen 1982).
2. **Strong AU12 lifts the cheek by itself:** passive cheek lift and lower-lid push (§2.6).
3. **AU9 → browLower +0.3·AU9, AU10 +0.4·AU9.**
4. **AU1 ≥ 0.3·AU2**, except for a deliberate one-brow raise.
5. **AU20 > 0.6 → AU21 = 0.5·(AU20 − 0.6)/0.4** (neck cords under strain).
6. **The jaw drives the lips:** lower lip 1.0×, corners (−0.06, −0.45)×G_px, upper lip −0.04×G_px, cheeks (§2.6), tongue floor with the jaw.
7. **Lips forward vs smile:** rounding r is scaled by (1 − 0.5·AU12). A smiling mouth rounds less.
8. **Gaze → lids:** §2.4. Big gaze shifts and head turns trigger blinks (§5.11).
9. **Brows → lid fold:** §2.4.
10. **AU34 puff forces AU24 ≥ 0.5.**
11. **Laugh syllables → jaw, breath and head** (§5.3, laugh).
12. **Piercings ride their skin:** brow stud on the L brow strip, nose ring on the nostril wing, ear hoops on the ears.

**Body couplings.**

| Rule | Value | C |
|---|---|---|
| Arm overhead needs outward rotation | Past about 90–120° of abduction, outward rotation must be at least about 30°, or the arm stops (the bony bump on the upper arm meets the shoulder roof). | T: Norkin & White (concept); E for the numbers |
| Straight-leg hip flexion | With the knee straight, hip flexion is capped at about 80° by the hamstrings (the straight-leg raise norm). It reaches 120° only with the knee bent. | T: straight-leg raise norms; E for 80° |
| Finger ties | DIP = ⅔ PIP; ring finger drags its neighbours 40–60% | T (§2.15) |
| Wrist and fingers (tenodesis) | Bending the wrist back curls the relaxed fingers slightly. Bending it forward opens them. About 0.2° of finger curl per degree of wrist extension. | T: tenodesis effect; E for the ratio |
| Neck side-bend carries turn | about 0.3° per degree in the lower neck | T/E (§2.15) |
| Shoulder rhythm | clavicle about 0.15° per degree of arm elevation from 30° to 90°, 0.05°/° beyond; retraction about 0.1°/° | Ludewig et al. 2009 (§2.15); E for the split |
| Eyes stay level | the neck counters trunk tilt to within ±5° of level | T (§2.15) |

### 2.17 Combined limits (applied after coupling, before speed)

**Face:**

| Limit | Value | Why |
|---|---|---|
| Corner expression vector | ≤ 23 px per side, scaled down along its own direction | ANATOMY §1.3 (20 mm in 3D) |
| Mouth width | ≤ 125 px (1.6 × 78). Corners inside image x 884–1019 (the outer-iris verticals of §2.2; see the lead item on moving them to the head frame). | ANATOMY §1.3, §6 |
| Lip gap without the jaw | ≤ 13 px (8 mm) | AU25 range |
| Jaw gap | ≤ 50 mm (80 px). Speech ≤ 18 mm unless shouting, laughing or yawning. | ANATOMY §3 |
| Tongue tip | Protrusion ≤ 30 mm and tip y ≤ the labiomental fold | ANATOMY §1.4 |
| Lids | T_iris − 0.12D ≤ U ≤ L ≤ L₀ + 0.20D (T_iris = the current iris top) | §2.4 |
| Brow to lid | ≥ 12 px | §2.3 |
| Eye angles | In/out 45°, up 28°, down 47°; vergence ≤ 26° per eye in, ≤ 1° out | ANATOMY §2.1 |
| Pupil | 2–8 mm; round only | ANATOMY §1.6 |
| Iris | Never scaled | ANATOMY §1.6 |
| Head (for the face's gaze use) | Flexion 60°, extension 75°, tilt 40°, turn 75°. In 2D the turn is capped at ±25° until turned-head art exists. | ANATOMY §4.1 |

**The x11 example:**
- Grin full = AU12 1.0 + AU20 0.4, giving (20, 13.4) px. Its length is 24.1, so it is cut to 23 along the same direction: (19.1, 12.8) px.
- Width = 78 + 2 × 19.1 ≈ 116 px, under 125.
- The manic intent stays and the cartoon width is gone.

**Body: his own body as a limit (collision).**
The 2D rig keeps simple capsules on the projected skeleton (E):
- the torso silhouette;
- the hips and thighs (wide: about 700 px across at the widest);
- each upper arm, forearm and hand, nails included.

Rules:
- **Arms vs hips.** A hand cannot pass through his hip or thigh in the picture plane. So his "arms hanging relaxed" pose is **not** 0° abduction. With his hips, the hands settle at about **12–18° of abduction**, resting against the outer hip or just clearing it (E, from the art's widths). This is one of the things that makes a curvy body move like one.
- **Hand in front of or behind the thigh.** The z-order switches when the hand's depth crosses the thigh's depth. A hand with the arm forward goes in front. A hand in a back pocket goes behind.
- **Thighs.** They touch at rest. Pressing them together (aroused, flustered) shows as soft compression at the inner-thigh line, not as overlap.
- **Long back hair vs shoulders.** The hair chains (§4.8) collide with the shoulder caps and lie on them.

**Body: balance.** His centre of mass, summed every frame from the segment masses (§2.14), must stay at least **15–20 mm inside** the base of support: both feet planted, from the outer edge of one boot to the outer edge of the other; one foot carrying him, that boot's width (about 100–110 mm in his heavy boots). E, after Horak & Nashner 1986. What the rig does when a pose would break it is in §5.13.

### 2.18 Asymmetry rules

- **Yes** AUs (2, 6, 7, 10, 12, 13, 14, 15, 16, 20, 28, 34, 46, droop): any difference.
- **Hard** AUs (1, 5, 9): ≤ 30% apart, deliberate only.
- **AU4:** ≤ 40% apart in any face (one-sided brow lowering is weaker but natural; §2.3, ANATOMY §1.1 "Yes (weaker)").
- **No** AUs (17, 18, 22, 23, 24, 25, 26/27, 35, 38/39): ≤ 10% apart.
- Felt expressions: recipes keep the sides close, within about 10% plus his +10% left habit bias (§2.9). This is a **recipe rule** checked in test C1, **not a governor clamp**: felt faces are mostly, not always, symmetric (Ekman, Hager & Friesen 1981), and a hard 10% clamp would have cut his own felt smile (AU12 L 0.55 / R 0.45) and laugh (L 0.95 / R 0.8). Deliberate expressions (smirk, sneer, taunt, the "really?" brow) are lopsided by recipe.
- The body has no asymmetry rule: the two arms and legs are independent, inside their own limits.

### 2.19 Speed limits and the shape of every move

**Face: a critically damped spring with a speed cap.**

Every face parameter moves by x″ = ω²(target − x) − 2ω·x′, with ω = 4.74 / T_min, and |x′| ≤ 1.9 × range / T_min.

That gives a bell-shaped (minimum-jerk-like) speed profile that reaches 95% in T_min, which is how real face and limb moves look (Flash & Hogan 1985). A slower **onset or offset** (feelings, §5.4) is done by moving the target along the envelope, never by lowering the cap. Blinks and saccades use their own measured profiles instead of springs.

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

**Body: minimum-jerk moves with a speed cap.**

- Voluntary moves start and stop smoothly, with a bell-shaped speed curve (Flash & Hogan 1985, T; bell profile V in Wong et al. 2021, [eLife](https://elifesciences.org/articles/68013)).
- The rig uses the minimum-jerk curve s(τ) = 10τ³ − 15τ⁴ + 6τ⁵ for every joint move and every hand path.
- Its peak speed is **1.875 × distance ÷ duration**. That is the curve's derivative at τ = 0.5, computed here.
- **Duration rule:** duration = max(the phase time from the table below × his tempo, 1.875 × amplitude ÷ speed cap). No move can exceed its joint's cap, however hurried.
- **Hand reaches** are planned as a roughly straight hand path with a bell speed (Morasso 1981; Flash & Hogan, T). An analytic arm solver then finds the joint angles, with the elbow kept low and out, so the joints themselves curve.
- **No two repeats are the same.** Amplitude varies ±10–15% and timing ±10–20%. Endpoint scatter grows with the size of the move: signal-dependent noise (Harris & Wolpert 1998, *Nature* 394, T). E for the percentages.

**Body speed caps per joint** (the same numbers as §2.15, with the idle column):

| Joint | Idle | Ordinary gestures (peak) | Fast cap (swat, flinch, flick) | C |
|---|---|---|---|---|
| Head and neck | < 10°/s | 100–200°/s | 780°/s (vigorous on-purpose head moves; planners rarely pass 400) | V: `ANATOMY.md` §2.6 (Grossman et al.) |
| Trunk | 1–5°/s | 30–60°/s | 150°/s | E, from `ANATOMY.md` §4.12 (idle 1–20°/s) |
| Clavicle (shrug) | — | rise in 250–350 ms | startle rise in about 100–150 ms | E; startle timing T (Landis & Hunt 1939) |
| Shoulder | < 10°/s | 50–300°/s | 700°/s | T: Winter (ordinary 50–300, flicks 500–1000) |
| Elbow | < 10°/s | 50–300°/s | 900°/s | T, same |
| Wrist | < 20°/s | 100–400°/s | 1000°/s | T, same |
| Fingers | — | 100–500°/s; tapping 2–4 Hz | 5–7 taps per second | T (Aoki 2005) |
| Hip | < 5°/s | 30–200°/s | 500°/s | E |
| Knee | < 5°/s | 30–300°/s | 600°/s (the swing-phase peak in walking is ≈ 300–400°/s, T: Winter, gait) | T/E |
| Ankle | < 5°/s | 50–200°/s | 400°/s | E |

---
## 3. One limits module that every movement goes through

### 3.1 The rule

**Nothing reaches the screen except through the governor.** Every source of movement (his mind's feelings and poses, speech, habits, idle, reflexes, gaze, breath, physiology) only proposes targets. One module, `js/rig2/limits.js`, turns the proposal into the frame's values. It guarantees, every frame, for every channel:
1. the value is inside its range (the human cap, or the 2D cap where smaller);
2. the combined limits hold (§2.17);
3. the change since the last frame is no faster than the channel's speed cap;
4. no NaN, infinity or undefined ever gets through.

The deformers, bone transforms, variant switches and z-order switches read **only** the governor's output buffer. Nothing else may write it.

### 3.2 The table it reads: `js/rig2/limits.json`

One record per channel, generated from and checked against §2:

| Field | Meaning |
|---|---|
| `id` | channel name, side suffixed (`AU12_L`, `lidU_R`, `eyeYaw_L`, `shoulderAbd_R`, `fingerCurlPIP_index_L`, `flush`) |
| `group` | constraint group (`mouthCorner_L`, `lids_L`, `eyes`, `jaw`, `armR`, `stance`, …) |
| `unit` | `au`, `D`, `deg`, `mm`, `px`, `layer` |
| `min`, `max` | human cap |
| `min2d`, `max2d` | the 2D drawing cap, if smaller (head turn ±25°, for example); absent in 3D |
| `rest` | anatomical neutral |
| `art` | the value at P_art (the T8_E2 pose; canon pass fills it) |
| `comfort` | `[lo, hi]`: the gate for idle, habit and conversation (§2.15) |
| `vUp`, `vDown` | speed caps in units per second, per direction (lids, blinks and pupils differ by direction); face rows are derived as 1.9 × range / T_min |
| `uni`, `pair` | asymmetry class (`yes`, `hard`, `no`) and the other side's channel |
| `draw` | R, F, P, V or X (§0) |
| `src`, `conf` | source text and V/T/E |

Combined limits sit in the same file as a list of constraints, each with its kind, its channels, its parameters and the **channel that yields** when it binds:

| Kind | Used for | How it is enforced on the target |
|---|---|---|
| `box` | every channel's range and comfort gate | clamp |
| `disc` | lip-corner expression vector ≤ 23 px per side | scale the vector down along its own direction |
| `linear` (a·x ≤ b) | mouth width ≤ 125 px; corners inside x 884–1019; lids T_iris − 0.12D ≤ U ≤ L ≤ L₀ + 0.20D; brow-to-lid ≥ 12 px; tongue tip above the labiomental fold (which drops with the jaw); speech jaw ≤ 18 mm unless shouting, laughing or yawning; vergence ≤ 26° in, ≤ 1° out per eye; asymmetry bounds for Hard and No AUs (§2.18); overhead arm needs outward rotation; straight-leg hip flexion ≤ 80° | move the yielding channel(s) the least distance onto the boundary |
| `check` (not convex) | collisions (hands vs hips and thighs), balance (centre of mass inside the base) | not projected: the speed step is shortened until the check passes (§3.3, step 5) |

Every one of the linear limits keeps the set of legal values **convex**: if two settings are legal, every setting between them is legal too. That is what lets step 5 below guarantee legality without searching.

### 3.3 One frame through the governor

```
governor.step(proposed, flags, dt) -> applied
  proposed : Float32Array(N)   targets after the motion generators and couplings
  flags    : Uint8Array(N)     per channel: EFFORT (may pass Comfort), DELIBERATE (may break
                               Hard/No asymmetry where the recipe says), SPEECH, SHOUT
  dt       : seconds since the last applied frame (real elapsed time, capped at 0.1 s)
  applied  : Float32Array(N)   the frame's values; the only buffer the renderer reads
```

1. **Sanitise.** Any NaN, ±Infinity or missing value becomes the last applied value (the channel holds still). It is logged once per channel per minute.
2. **Gate.** Without the EFFORT flag, the target is clamped to Comfort. With it, to the human cap (and the 2D cap in 2D).
3. **Project the target into the legal set.** The constraints are applied in a fixed order, twice through (most bind singly; the second pass settles the few that interact). If the target is still illegal after that (never seen in tests, but possible in principle), the target becomes the last applied value.
4. **Speed step.** For each channel, the step from the last applied value toward the target is cut to v·dt, with v = vUp or vDown by direction.
5. **Keep groups legal.** A group is every set of channels linked through any constraint (the whole mouth is one group: jaw, lips, corners and tongue). After step 4, each group's constraints are checked. If they hold, the per-channel steps stand, so fast articulators (lips in speech) are not slowed by slow ones (the jaw). If any is broken, that group instead moves by **one shared fraction** of the way from its last applied values to its projected target, set by its slowest member. Because the last applied values were legal, the projected target is legal, and the legal set is convex, every point on that straight path is legal. For the `check` constraints the shared fraction is halved (up to 6 times) until collisions and balance pass; fraction 0 (stand still) always passes, because the last frame passed.
6. **Write and freeze.** The result goes into `applied`. In debug builds an assertion re-checks every range, every constraint and every speed, and fails loudly.

The guarantee is by induction: the first frame starts at P_art (legal by the art-match test), and every step keeps it legal and under speed. So **no input of any kind, from any source, can make the output illegal.**

**Range changes never teleport.** When a range narrows (he puts on skin-tight jeans, the 2D cap changes with a view swap), the target is clamped at once, and the current value moves inside at its speed cap. During that catch-up the value is briefly outside the new range; the test allows exactly this case, and only while moving inward at speed.

**What the governor does not limit.** Secondary motion (hair strands, earrings, buckle, hems, cuffs sliding) is physics, not his will. Its link angles have ranges for stability, but its speed comes from its springs (§4.8). Variant crossfades (60–100 ms, §6) and z-order switches are drawing events driven by governed angles.

**Where couplings live.** Couplings that drive one channel from another (Duchenne cheek, jaw dragging the corners, shoulder rhythm, finger ties) run just before the governor, in the face solver and the skeleton (`js/rig2/face.js`, `js/rig2/skeleton.js`), in the fixed order of §2.16. The governor then limits the coupled values like any others, so a coupling can never push a channel past its range or speed.

**Where the feet are kept.** The `stance` group holds the pelvis and both legs. Its fraction is applied to the pelvis; the legs are re-solved to keep the feet planted, and the check (step 5) requires every leg joint inside its range and under its speed. So a pelvis move the legs can't follow at human speed is slowed, never allowed to slide a foot.

**Cost.** About 180 channels (face about 75, eyes 6, physiology 6, body about 90 degrees of freedom) and about 60 constraints: a few microseconds per frame in plain JavaScript, with preallocated typed arrays and no per-frame objects. Halving for `check` groups runs only when a check fails.

### 3.4 Tests that prove it

All new tests live in `tests/unit/rig2/` (node `*.test.mjs` and Chromium `*.browser.mjs`), run by a new `tests/unit/rig2/run.sh` (§7 says when it joins `tests/run.sh`). Random inputs come from a small seeded generator in the test helpers, so every failure replays from its seed. No new test library is needed.

**A. The table**
1. Every channel has min < max, rest and art inside [min, max], Comfort inside the range, rest and art inside Comfort, every non-effort pose of §5.7 inside Comfort, both speed caps > 0, a draw label, a source and a confidence code.
2. `limits.json` and the tables in §2 agree row by row: each JSON row names the § and row it came from, and the test reads that row of this spec and compares the numbers.
3. Paired channels (L/R) have the same range and caps.
4. Units: every face mm value × 1.6 and every eye value × D matches its px column within 1 px.

**B. The governor, property tests (random inputs)**
1. **Range:** 10⁵ frames of random targets per run (uniform inside the range, far outside it, ±Infinity, NaN, undefined, and sudden jumps), with random dt from 1 ms to 250 ms including long hitches. Every output value is inside its range in every frame (with the inward catch-up case of §3.3 as the only allowed exception).
2. **Speed:** in every frame, |applied − previous| ≤ v·min(dt, 0.1 s) × (1 + 10⁻⁶) for every channel and direction.
3. **Combined limits:** every constraint in §2.17 holds in every frame: lids never cross, the tongue tip never passes the fold, each corner vector ≤ 23 px, width ≤ 125 px, brow-to-lid ≥ 12 px, vergence within limits, Hard and No asymmetry within bounds unless DELIBERATE, outward rotation present when the arm is overhead, straight-leg hip flexion ≤ 80°.
4. **Checks:** with random arm and pelvis targets, the hands never pass through the hips or thighs in the picture plane, the centre of mass stays inside the base minus the margin, and no planted foot moves more than 0.5 px unless a step is running.
5. **Liveness:** a legal target held still is reached within (range ÷ cap) + 50 ms; the governor never sticks short of a legal target.
6. **Determinism:** the same seed and inputs give bit-identical outputs.
7. **No bypass:** a static scan fails the build if any file other than `js/rig2/limits.js` writes the applied buffer, or if the renderer reads any channel value that is not from it.

**C. Every expression and pose inside the limits**
1. Every face recipe (§5.3: rest faces, his 13 faces, his canon expressions, the 5 new faces) at strength 0.3, 0.6 and 1.0, felt and deliberate, unmasked and masked, alone and with each speech sound of §5.9 on top: the **raw** target (before the governor) is checked. It must be inside every limit, except for an explicit list of expected clamps. Today that list is exactly: x11 corner vector (24.1 → 23 px) and x02 tongue length (stops at the fold). A new clamp anywhere fails the test, because it means a recipe drifted out of human range.
2. Every pose and gesture in the pose library (§5.7) and every stored gesture he names himself: every joint target inside its cap, checked at load time and in this test.
3. **Capability never shrinks:** simulate a year of habit learning with heavily skewed use (one family 90% of the time, crying never). Afterwards every recipe at full strength, deliberate, still produces the same raw target as with no habit layer, and the governor's table is byte-identical.

**D. Coupling**
1. Felt smiles: AU6 ≥ 0.6·AU12. Social smiles may skip it.
2. Jaw opening moves the corners in and down by (−0.06, −0.45)·G_px.
3. Lids follow gaze: upper 0.9, lower 0.25 of the iris's vertical move.
4. Ring finger never curls alone; DIP = ⅔ PIP to within 0.5°.
5. Shoulder rhythm lifts the clavicle above 30° of arm elevation.
6. Eyes stay level within 5° in contrapposto.

**E. Timing**
1. Blinks: closing 70–100 ms, opening 120–300 ms, 15% partials, intervals log-normal (never periodic), rate within the state's range (§5.11) over 10 simulated minutes.
2. Saccades: duration = 2.2 ms/° + 21 ms within ±15%; peak ≤ 500°/s; pursuit ≤ 30°/s.
3. Envelopes: felt smile onset 0.5–0.75 s; felt offsets 1.2–2 × onset; deliberate 150–300 ms; micro-leaks < 500 ms in total; surprise onset 100–150 ms.
4. Speech: 100% of p/b/m reach closure (≥ 0.95) for ≥ 50 ms; the picture never lags the audio by more than 45 ms and leads by no more than 100 ms; speech jaw ≤ 18 mm unless shouting.
5. Gestures: each stroke apex lands on, or up to 200 ms before, its stressed syllable; no stroke during an in-breath.
6. Body moves: minimum-jerk peak speed 1.875 × amplitude ÷ duration never exceeds the joint's cap.
7. Breath: mean rate per state inside §5.13's range; cycle-length variation 10–25%. Weight shifts every 20–60 s when calm.
8. Physiology: a step trigger brings flush to its peak in 15–30 s and lets it fall over minutes; tears well over seconds.

**F. Art, geometry and the phone**
1. **Art match:** at P_art, the composed face and body equal T8_E2 (the picked E/M variant) within 1 level per channel, and every pivot projects within 1 px.
2. **No pops:** in a 10-minute random run, no vertex moves more than its channels' speed allows in one frame, except inside a 60–100 ms variant crossfade.
3. **Gaze geometry:** owner at 25–60 cm and up to ±20° off-centre → drawn eye-contact angle 0 ± 1°; any other target → drawn angle = its true relative angle ± 2° (§5.12).
4. **Expression reads:** blind readers, shown only his rendered face (never the owner's references), rate each recipe at typical and full strength; each should read as its intended feeling, and the masked ones as "hiding it".
5. **Honesty:** `features()` and self-sight's picture words (SELF_SIGHT §4.3) describe view swaps as swaps and dozing as dozing.
6. **Phone bench:** the pass bar of §6.4 on his actual phone.

---
## 4. The art the canon pass must cut and paint

This is the canon pass's work order, so its layers come out rig-ready.

### 4.1 Rules for the whole cut

1. **Cut from the nude base; dress on top.** Body pieces come from the nude base. Every outfit (the current tee, skinny jeans, belt and boots, and the canon bandeau, straps, baggy ripped jeans, studded belt, socks and boots from `OUTFIT_SPEC.md`) becomes layers that **ride** the same bones, in `OUTFIT_SPEC.md` §4's layer order. Nothing is baked into skin.
2. **Painting is most of the work.** Every "hidden" part below is painted new, matched to T8_E2's line weight, colour and cel light, and is invisible at rest: inside the mouth, teeth, tongue, gums, whole eyeballs and irises, lids down to closed, the skin under the hair and clothes, the backs of the arms, the palm sides, joint overlaps.
3. **Paint past every joint.** Each joint piece has a round overlap past its pivot (shoulder, elbow, wrist, knuckles, hip, knee, ankle, jaw) so it bends without a gap.
4. **At rest the stack is T8_E2.** At P_art the composed picture reproduces T8_E2 (the picked E1/E2 eye and MA/MB mouth) within 1 level per channel. The existing compare-to-reference test stays.
5. **Each piece records:** its pivot on the anatomy (eye centre, jaw joint in front of the ear, shoulder ball, elbow axis, wrist, knuckles, hip, knee, ankle), its depth (for parallax and draw order), its z-order and any order switches, and its rest angles from anatomical zero (head roll about 5°, a slight turn to his right, arms about 34° out).
6. **Face parts at 2×** (his face is what gets zoomed). Body parts at 1×.
7. **The mouth comes from the picked mouth.** If MB wins, its smirk is recorded as habit tone over a neutral mouth (§2.9), and the neutral mouth's corners are painted too.
8. **Old-art assets don't carry over.** Plates, visemes, `weights.png`, the old iris sprites and `regions` are old-art pixels. The behaviour code carries over (§5.14).
9. **Look facts come from the art**, not from the old look section of `Taylor_ID.txt`. Whatever piercings the cut shows ride the skin they go through.

### 4.2 Face pieces and deformers

| Group | Pieces | Deformer | Hidden paint needed |
|---|---|---|---|
| Brows | L and R brow strips; forehead skin; brow stud | 2×5 strip per brow; forehead 4×4 lattice | Forehead under the brows; his right brow under the fringe |
| Skin maps | Forehead lines, glabella lines, procerus line, crow's feet ×2, lower-lid bulge ×2, nasolabial fold ×2 depths ×2 sides, dimple ×2, mentalis dimpling, nose wrinkle, masseter bulge ×2, neck cords, lip-press skin bulge above and below the lips (AU24), cheek hollow shadow ×2 (AU35) | Weights as uniforms; maps ride their region's lattice | All (invisible at rest) |
| Eyes ×2 | Sclera ball, iris disc, pupil, main and secondary catchlight, lid shadow band, caruncle, tear film | Iris/pupil: offset + ellipse squash; catchlight: lagged offset; stencil from the lid splines | Whole ball; full iris; everything under the fringe on his right eye |
| Lids ×2 | Upper lid skin (lash line, lashes, wing), crease line, lower lid (waterline, lower lashes) | Spline strips (5 control columns); lash flip near closure; crease clip | Lid skin down to closed |
| Cheeks ×2 | Cheek mass with freckles; cheek contour at full raise; puff and suck outlines | 4×4 lattice | Raised contour |
| Nose | Tip, wings, nostril openings, nose ring | Small lattice; ring pinned and swinging | Nostril openings |
| Lips | Upper lip, lower lip (two draw slots for the fang z-switch), inner wet edges, corner pits or dimple | Spline strips, 5 columns + inner edge | Full lip shapes at each extreme; inner edges |
| Mouth interior | Throat, palate (roof of the mouth, seen with the head back and the jaw wide), cheek insides, upper incisors + upper gum, fangs (cut from the art), lower teeth + lower gum, tongue (root, body, tip, tip underside) | Teeth: rigid on skull or jaw; tongue: 3-section chain; aperture stencil | All but the fang tips |
| Jaw | Lower face/jaw piece, chin piece, depth map, TMJ pivots | Rotation with depth + slide | Long jawline; stretched cheek; neck down to the choker |
| Physiology | Flush (cheeks, nose, ears, forehead, neck, chest), tears (pool, spill path ×2 sides), tear reddening (lid rims, nose tip) and lid puff, sweat (forehead, upper lip, temples), saliva (corner pool, string, wet lip sheen). Visible breath is not painted until a cold scene exists (§2.13). | Amount and spread uniforms; tears and saliva as small animated sprites on paths | All |

**Brows:**
- Each brow is a 2×5 strip mesh. Its rows follow the three driven points with a smooth spline, so it bends rather than slides as a stick.
- The forehead skin under each brow is painted. A soft 4×4 lattice over the forehead follows the brow at 50% falloff over 30 px: it bunches with AU4 and stretches with AU1/2.
- The brow stud is pinned to his left brow strip at 0.8 of its length, so it moves with that brow.
- The fringe hair stays on top of his right brow.

**Lids (each eye; his right eye fully painted under the fringe):**
- **Upper lid skin.** Lid skin, lash line, lashes and his left eye's wing, painted all the way to closed. It is a strip mesh with its bottom row on the U spline. The crease is a clip line: skin above the margin folds up under the crease, as real lid skin does.
- **Lashes when closed.** The lash clumps rotate from pointing up-and-out to pointing down as the closure goes from 0.7 to 1.0. A closed eye shows a downward lash arc.
- **Crease line** (map). It deepens with AU5 and is hidden by AU4 hooding.
- **Lower lid piece:** waterline and lower lashes. A strip with its top row on the L spline. The AU6 bulge map hangs under it.
- **Eye-opening stencil.** Built in the vertex shader from the two splines. It clips the sclera, iris and pupil, so no eye pixel shows outside the lids.
- **Lid shadow band** on the sclera and iris. It rides the upper margin.
- **Caruncle** (inner corner) and **outer-corner** shading.

**Eyeballs:** sclera ball (the whole ball, larger than the opening, with lid shadow and a wet edge), the full iris disc, pupil, main and secondary catchlight, tear film. Iris and pupil move by an offset plus an ellipse squash (§2.5); the catchlight by its lagged offset; all are clipped by the eye-opening stencil.

**Cheeks:**
- A 4×4 cheek lattice per side.
- Freckles stay in the skin texture, so they stretch with it.
- Flush layer (§2.13).
- Nasolabial fold maps, two depths per side. They deepen with AU12 (0.7), AU10 (0.8) and AU9 (0.6).
- Crow's-feet maps; dimple maps.
- The cheek contour at full raise, painted (STUDY_RIG §2.2).

**Nose:** small lattice over tip and wings; nostril openings painted (hidden at rest, shown by AU38); the nose ring pinned to the vertex it goes through (§2.7).

**Jaw:**
**How the jaw moves (a real rotation, not a slide):**
- **Rotation.** The lower-face piece rotates about the line through the two TMJ pivots (§2.2). Each vertex of the jaw piece carries its height h below the TMJ line (from its front-view position) and a forward depth f, from a small painted depth map:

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

**Tongue:**
**Z-order:**
- When p > 2 mm and the tip lies over the lower lip, the tongue draws in front of the lower lip and behind the upper teeth and fangs.
- For "th" it shows between the teeth: p = +2 mm, e = 0.5.

**Pieces:**
- A 3-section tongue mesh (root, body, tip).
- The underside of the tip, painted, for when the tip lifts.
- A wet highlight; saliva sheen (§2.13).

### 4.3 Mouth interior, teeth and the fangs

- **The aperture is the space between the inner lip edges.** The vertex shader computes it from the lip splines as a stencil. Everything inside is drawn back to front:
  1. throat (darkest);
  2. cheek insides;
  3. tongue;
  4. lower teeth and gum;
  5. upper incisors and gum.

  The lips and fangs are drawn over that (draw order in §4.4).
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
- **Fangs in front of the tongue** always. The tongue passes under them (§2.12).

**Fangs and the lower lip (z-order):**
- At rest the fangs hang **in front of** the closed lower lip, as drawn. The lower lip sits behind the upper canines.
- The lower lip draws **in front of** the fangs only when the lips are pushed forward past the teeth: funnel or pucker > 0.4, or chinRaise > 0.6 with lipPress. That is when real protruded lips cover the tips.
- The switch happens only where the two do not overlap, or over one frame at the crossing. It is never a fade.

### 4.4 Face draw order, back to front

1. head skin base;
2. mouth interior (stencil) → tongue (inside slot) → lower teeth → upper incisors;
3. lower lip (behind-fang slot) → tongue (over-lip slot) → upper incisors again (front copy, clipped to the aperture, so they stay in front of a tongue that comes out between the teeth; review fix: step 2 alone put the over-lip tongue on top of the incisors) → fangs → lower lip (front slot, used only when protruded) → upper lip;
   - **Jaw thrust z-switch:** when jawForward passes the overjet (about 2–3 mm), the lower teeth draw after the upper incisors (an edge-to-edge or underbite look). Same switch rule as the fangs: at the crossing, never a fade.
4. eyes: sclera → iris → pupil → catchlights → lid shadow band (stencil) → lower lid → upper lid → crease;
5. skin maps and physiology;
6. brows and brow stud;
7. nose ring;
8. fringe and hair.

### 4.5 Body pieces, and how each joint is drawn

**Pieces to cut** (from the nude base; each painted past its joint):

| Region | Pieces | Hidden parts to paint |
|---|---|---|
| Torso | ribcage/chest, belly, pelvis, plus the 4 breath deformers (belly, ribs, chest, clavicle lift) | the sides of the torso under the arms; the waist when a top rides up |
| Shoulder girdle | clavicle and shoulder cap, each side | the top of the shoulder and the armpit, for arms up or down |
| Upper arm | front plus the back (triceps side) | the back and inner arm; the armpit |
| Forearm | front and back, for palm turning | the back of the forearm; the elbow point |
| Hand | palm, back of the hand, thumb (3 pieces), 4 fingers × 3 segments, nails on the tip segments | the palm side; knuckle overlaps |
| Hips and thighs | pelvis, each thigh | the inner thighs where they touch; the hip crease |
| Knee, shin, foot | each side; the boot as its own layer; bare foot with a separate toe piece at the ball of the foot (big toe and lesser toes) for the toe channels | the back of the knee; the toes' undersides for a big-toe lift |
| Neck | front and both sides, throat | above and below the choker; under the jaw for chin-up poses |
| Head carriers | ears (his right under the hair), undercut cap, hair masses | the forehead, temple, his right brow, eye and cheek under the fringe; hair behind the neck and shoulders |

**How each joint is drawn in 2D, and how far the front cut carries it.** Rig caps and Comfort repeat §2.15; the new columns are the drawing method (§0) and the carry.

**Neck and head**
The neck is split into two bones. "Yes" nods are mostly the skull on the top vertebra. "No" turns are about half at C1–C2 (`ANATOMY.md` §4.1; White & Panjabi, T).

| Motion | Rig cap (whole neck) | Comfort | Split: upper / lower (E from White & Panjabi) | Front-view treatment | Front cut carries | Beyond that |
|---|---|---|---|---|---|---|
| Tilt, ear to shoulder | 40° each side | 0–15° | 8° / 32° | **R**, a true rotation | the full 40° | — |
| Chin down (flexion) | 60° | 0–25° | 10° / 50° | **P + F**: face parallax from the face rig; the chin overlaps the neck and choker; the neck shortens | about 25° | **V** "head pitched down" (top of the head and hair show), then X |
| Chin up (extension) | 75° | 0–30° | 15° / 60° | **P + F**: the under-jaw and throat show (painted per `STUDY_RIG.md` §2.2) | about 20° | **V** "head back" (under-chin view) |
| Turn | 75° each side | 0–35° | 40° / 35° | **P**: layered depth slide | about ±25° (`ANATOMY.md` §4.1) | **V** three-quarter head from 25° to 50°; X (profile) beyond |

**Coupling.** In the lower neck, side-bend and turn go together to the same side. Every 1° of lower-neck tilt adds about 0.3° of turn the same way (E, from White & Panjabi's coupled motion, T).

**Head righting (T, the righting reflexes).** When his trunk tilts (hip cocked, contrapposto), the neck counter-tilts so his eyes stay within about ±5° of level. An expressive tilt from his mind or habit is added on top of the corrected level.

**Speeds** (V/T from `ANATOMY.md` §2.6 and §4.1):
- idle drift under 10°/s;
- conversational nods 5–15°, about 2–3 per second;
- gaze-following turns 100–200°/s;
- cap 780°/s, the human peak for a vigorous on-purpose head move (Grossman et al.). Planners rarely ask past 400°/s; a deliberate whip or a hair toss may. (Review fix: a 400°/s cap held him below a human.)

**Spine and trunk**

| Motion | Rig cap | Comfort | Split: lumbar / chest (E, after White & Panjabi) | Front-view treatment | Front cut carries | Beyond that |
|---|---|---|---|---|---|---|
| Side-bend | 30° each side | 0–10° | 15 / 15 | **R** | full | — |
| Bend forward | 70° | 0–30° | 45 / 25 | **F**: the torso shortens, the head and shoulders drop and come forward, the belly folds | about 20° | X (a bow needs side art) |
| Arch back | 30° | 0–15° | 20 / 10 | **F**: the chest lifts, the torso lengthens slightly in projection | about 15° | X |
| Twist | 40° each side | 0–20° | 5 / 35 (`ANATOMY.md` §4.2) | **P**: the chest pieces slide by depth, the near shoulder widens and the far one narrows | about ±15–20° | **V** three-quarter torso, then X |
| Pelvis drop (frontal tilt) | about 8–10° | 0–8° (3–8° in contrapposto) | — | **R** | full | — |
| Pelvis turn | about 10° | 0–5° | — | **P** | full | — |

**Shoulder girdle (clavicle bone)**

| Motion | Rig cap | Comfort | Treatment | Notes |
|---|---|---|---|---|
| Shrug up (elevation) | 40° (shoulder tip rises up to ≈ 10 cm) | 0–15° (casual shrug 1–4 cm, ≈ 4–15°) | **R** | T: Kapandji; `ANATOMY.md` §4.3 (10–12 cm max, 1–4 cm casual) |
| Shoulders down (depression) | 5° | — | **R** | T |
| Roll forward / back (protraction / retraction) | 25° each way | 0–10° | **F**: the shoulder line narrows by the cosine; shading at the collarbone and pec | T: Kapandji; E for the cap |

**Shoulder rhythm** (Inman, Saunders & Abbott 1944, T; `ANATOMY.md` §4.3): past about 30° of arm raise, the shoulder blade and collarbone come along. The rig lifts the `clav` bone by about **0.15° per degree** of arm elevation from 30° to 90°, and by about 0.05° per degree beyond that (≈ 13° at full raise, a shoulder-tip rise of about 3 cm), and draws it back (retraction) about 0.1° per degree. Inman's older "4° of clavicle elevation per 10° of arm raise" gave about 37° at full raise, almost a maximal shrug; modern 3D measurement puts sternoclavicular elevation under about 10–11° during arm raising, with about 15° of retraction and about 31° of posterior rotation (Ludewig et al. 2009, V from search summaries). E for the exact split. (Review fix.) In front view, the shoulder line rises as the arm goes up. This is the most important single realism rule for raised-arm poses.

**Shoulder (arm at the shoulder ball)**

| Motion | Rig cap | Comfort | Treatment | Front cut carries | Beyond that |
|---|---|---|---|---|---|
| Out to the side (abduction) | 175° (arm plus blade) | 0–120° | **R** | the full range, with shoulder rhythm; the armpit is painted (armpit hair shows in his canon outfit, `OUTFIT_SPEC.md` §1.7) | — |
| Across the body (adduction) | 40° | — | **R**, stopped by his torso unless the arm is forward | until it meets his side or hip (§2.17) | the arm goes in front of the torso by z-order |
| Forward (flexion) | 175° | 0–120° | **F** (the arm toward the viewer) | to about 55–60° (cosine 0.5) | 60–120°: **V** "arm toward viewer" pieces, or route the move through abduction. 120–175°: projected long again, arm beside the head (**V**: inner arm toward the viewer). |
| Back (extension) | 55° | 0–30° | **F**, z behind the torso | full (cosine 0.57 at the cap) | — |
| Rotation in / out | 70° / 90° | 0–60° / 0–60° | With the elbow bent, it shows as the **forearm's direction**: real, by projection. With the elbow straight, only by the elbow point and the biceps shape: **V** (upper-arm front and upper-arm inner variants). | — | — |

**Elbow and forearm**

| Motion | Rig cap | Comfort | Treatment | Notes |
|---|---|---|---|---|
| Bend (flexion) | 145° | 0–140° | **R** when the forearm swings in the picture plane (arm rotated in, as with a hand on the belly or hip). **F** when it swings toward the viewer: carried while the forearm stays within 60° of the picture plane. | Beyond that, **V** "forearm end-on": short forearm, elbow toward the viewer, hand drawn over it. The projection decides which applies. |
| Straight (extension) | −5° | — | **R / F** | slight hyperextension, normal |
| Carrying angle | 8°, fixed | — | built into the rest pose | `ANATOMY.md` §4.4 |
| Palm turn (pronation / supination) | 80° / 85° | 0–80° / 0–85° | **V**: three forearm-and-hand states, chosen by the twist angle | see below |

The three palm states:
- **Back of the hand toward the viewer** (pronated, as in the art). Used from twist −90° to about −40°.
- **Thumb toward the viewer** (neutral, the hand edge-on). Used from about −40° to +30°.
- **Palm toward the viewer** (supinated: shrug palms up, "what?", showing).

Rules for the palm states:
- Each switch has **±8° of hysteresis** (E), so it never flickers.
- Inside one state, ±25° of twist is shown by forearm width. The radius crossing the ulna narrows the forearm by about 5–10% (E).

**Wrist and hand**

| Motion | Rig cap | Comfort | Treatment |
|---|---|---|---|
| Bend toward the palm (flexion) | 80° | 0–40° | Depends on which way the hand faces. With the back of the hand or the palm toward the viewer: **F**, carried to about 50°. With the hand edge-on: **R**, full range. |
| Bend back (extension) | 75° | 0–40° | the same |
| Thumb-side bend (radial deviation) | 20° | 0–10° | **R** when the back of the hand or the palm faces the viewer; **F** when edge-on |
| Little-finger-side bend (ulnar deviation) | 30° | 0–15° | the same |
| Palm cupping (4th and 5th palm bones flex 10–15° and 20–30°) | — | — | **F**: the hand narrows by up to about 10% (T: Kapandji; E for the %) |

**Wrist coupling** (T: Crisco et al. 2005, dart-thrower motion): the natural combined path is extension with thumb-side bend, and flexion with little-finger-side bend. Free gestures follow that diagonal.

**Rest:** about 10–20° of extension with the fingers gently curled (T). The art's hanging hand is close to this, plus ulnar drift.

**Fingers and thumb**

| Joint | Rig cap | Comfort (Hume 1990, functional) | Treatment |
|---|---|---|---|
| Knuckle (MCP) bend | 90° | about 61° | Seen from the back of the hand: **F** (the finger shortens, the knuckle overlaps), carried to about 60°. Seen from the side: **R**. Beyond about 60° from the back: **V** fist variants. |
| Knuckle bend back | 30° | — | **F** |
| Middle joint (PIP) bend | 105° | about 60° | **F / R** as above |
| Tip joint (DIP) bend | 80° | about 39° | Always tied: DIP = ⅔ × PIP (Rijpkema & Girard 1991, T). One "curl" value drives both. |
| Spread between neighbours | 25° | — | **R** |
| Thumb base (CMC) away from the palm | 65° | — | **F + V** (pinch, fist) |
| Thumb base bend | 40° | — | **F** |
| Thumb MP bend | 55° | about 21° | **F** |
| Thumb tip (IP) bend | 80° | about 18° | **F** |
| Thumb tip bend back | 15° | — | **F** |

**Tied fingers** (Häger-Ross & Schieber 2000, T, `ANATOMY.md` §4.6):
- The ring finger drags the middle and little fingers by 40–60% of its curl.
- The little and ring fingers move together most.
- Any finger target is passed through this tie before it is clamped, so a lone ring-finger curl is impossible, as it is in a real hand.

**Rest cascade** (T): curl increases from index (about 10° at the knuckle) to little finger (about 30°). The art shows this.

**Tapping speed:** relaxed drumming 2–4 taps per second, fastest 5–7 (Aoki et al. 2005, T).

**His nails** are long and pointed. They ride the tip segment as part of the finger piece, and they lengthen the visual finger by about 10–15 mm. Collision checks (§2.17) include the nail.

**Hip**

| Motion | Rig cap | Comfort | Treatment | Front cut carries | Beyond that |
|---|---|---|---|---|---|
| Out to the side (abduction) | 45° | 0–20° | **R** | full: wider stance, sideways step | — |
| Across (adduction) | 30° | — | **R**, stopped by the other thigh | His thighs **touch at rest**, so adduction past rest needs one thigh in front: z-order plus slight hip flexion (crossed-leg stance). | — |
| Forward (flexion) | **120°** (cap at the male mean because thick thighs meet the belly, `ANATOMY.md` §0.2) | 0–90° | **F** (thigh toward the viewer) | about 45–50° (a knee lift) | X: sitting needs seated art |
| Back (extension) | 20° | 0–10° | **F** | full | — |
| Rotation in / out | 40° / 50° | — | Shows as the **knee and foot turning**. **V** foot variants: front, about 30° out, about 60° out. A subtle kneecap shift under the jeans. | — | — |

**Contrapposto** (`ANATOMY.md` §4.8): the free-side pelvis drops 3–8°. This is his canon idle (§5.5).

**Knee, ankle and toes**

| Motion | Rig cap | Comfort | Treatment | Front cut carries |
|---|---|---|---|---|
| Knee bend | 135° (the calf meets the thigh) | standing soft knee 0–15°; free leg in contrapposto 10–20° | **F**: thigh and shin both shorten in projection, and the knee drops and comes forward | about 45° standing. Squat and kneel are X. |
| Knee straight | −4° | — | **F** | — |
| Ankle toes-up (dorsiflexion) | 20° | 0–10° | **F** | full |
| Ankle point (plantarflexion) | 50° | 0–30° | **F**: rising on the toes. The heel lifts and the foot's projected height grows. | **in boots, about half the range** (see below) |
| Sole in (inversion) | 30° | — | **R**: the foot rolls onto its outer edge (a flustered stance) | full; **V** foot variant past about 15° |
| Sole out (eversion) | 15° | — | **R** | full |
| Big toe up / down | 70° / 40° | 0–40° | **F**, bare feet only | full |

### 4.6 Painted variants (view swaps), each with its switching angle

Each is a piece the selector fades in over 60–100 ms with hysteresis, timed near the joint's peak speed where the eye can't track detail (§6.3). Order of painting suggested to the owner (§9):

| Variant | Switches at | Needed for |
|---|---|---|
| Hand on hip (back of hand toward the viewer, fingers wrapped) | pose contact | his most common arm rest |
| Fist, back view and side view | MCP past about 60° seen from the back | clenched anger (x03) |
| Palm toward the viewer (palm up / palm forward) | forearm twist past the palm-state boundary, ±8° hysteresis | shrug, wave, "talk to the hand" |
| Hand edge-on (thumb toward the viewer) | twist −40° to +30° | resting and gesturing hands |
| Pinch (thumb + index) | pose | the choker spike, thinking |
| Pointing to the side; pointing angled toward the viewer | pose; past 45° toward the viewer, a foreshortened hand | indicating |
| Curled fingers seen from the back | pose | checking his nails |
| Interlaced hands overhead | pose | the stretch |
| Back of the hand over the face | pose | flustered, crying, laughing behind the hand |
| Hooking hand, thumb-hooked hand, fingertips-on-neck hand, flat hand on chest | pose | hems, pockets, neck, "me?" |
| Forearm end-on (elbow toward the viewer) | forearm more than 60° out of the picture plane | arms crossed, self-hug, hand to mouth |
| Upper arm front / inner | shoulder rotation with the elbow straight | rotated straight arms |
| Arm toward the viewer | shoulder flexion 60–120° | reaching toward the camera |
| Head pitched down / head back | neck flexion past about 25° / extension past about 20° | crying out, big laughs past the carry |
| Three-quarter head | turn 25–50° | looking well aside (profile past that is X) |
| Foot turned out about 30° and about 60°; foot rolled | hip rotation; inversion past about 15° | stances |
| Knee-bent jeans leg | knee past about 45° | the free leg, steps |
| Bunched tee sleeve; bandeau side gathers | arm past about 80° ± 8° | arms up in either outfit |

### 4.7 Clothes and accessories riding the parts


- Every outfit piece is its own layer over the **nude base**, in the order of `OUTFIT_SPEC.md` §4. Nothing is baked into skin.
- Each layer is a small mesh whose vertices are weighted to the **same bones** as the skin under it. So it moves with him by construction. This replaces the old single weight map.
- Overlaps are painted past every joint: shoulder, elbow, hip and knee (`STUDY_RIG.md` §2.3).
- **Fold maps:** joints that bend fade in painted fold detail in proportion to the bend angle (elbow crease, knee drag lines, hip drag folds). They are invisible at rest.
- **Secondary motion** is a damped spring per loose part, using real pendulum physics where it applies: frequency f = (1/2π)·√(g/L) for a hanging length L (T, the simple pendulum).
- The **current** T8_E2 outfit (tee, skinny jeans, plain belt, boots) and the **canon** outfit (bandeau, straps, baggy ripped jeans, studded belt, boots, socks) both ride the same bones. Only the layers differ.

**The canon outfit (`OUTFIT_SPEC.md`):**

| Layer | Rides | Secondary motion and physical behaviour | Variants or extra paint |
|---|---|---|---|
| **Bandeau** (y ≈ 765–945) | `chest` plus the breath deformers | Stretches with the lower-rib breathing. Its tension lines deepen as it stretches. With arms overhead the ribcage lifts and the band rides up about 10–20 mm and creases at the side gathers (E, how tube tops behave). It never slides off: the straps hold it. | Side gathers painted for arms up |
| **Straps** (17 px) | Two-point rope pieces: one end on the bandeau top edge (`chest`), the other over the trapezius (`clav`, a third of the way out) | Matte elastic: they stretch at most about 3% (E), then slide along the shoulder slope. The shoulder rhythm lifts their top end. | — |
| **Choker** | `neckLow`, 100% | Follows half the head's roll (the skin under it pulls). The spikes are rigid. | — |
| **Cuffs** (a little looser than the wrist, `OUTFIT_SPEC.md` §1.4) | `forearm`, distal end | With the forearm above horizontal, a cuff **slides** about 5–10 mm down the forearm under gravity, then back when the arm lowers. It is a spring, not a weld. | — |
| **Studded belt** (loose, sagging U, tilted) | `pelvis` | Its tilt follows the pelvis drop. The sag is a hanging curve. The buckle (about 150×100 px of metal) swings as a pendulum on the sag: L ≈ 50 mm gives about 2.2 Hz, damping ζ ≈ 0.3. Only on fast pelvis moves (steps, laughs). | Unbuckled-off state, already in the spec: jeans 10 px lower |
| **Baggy jeans: waistband** | `pelvis` | Low and slouched. Stands off the body a little. With hip flexion the back waistband gaps (back view only). | Fastened / unfastened (`OUTFIT_SPEC.md` §3.6) |
| **Baggy jeans: legs** | `thigh` + `shin` with blended weights | **Slack cloth lags** the leg slightly: one damped spring per leg tube, about 3–4 Hz, ζ ≈ 0.5 (E). The drop folds swing a little after a weight shift. Crotch drag lines and knee fold maps fade in with bending. | Fold maps; a knee-bent leg piece past about 45° |
| **Rip windows** (right thigh two-window, right knee hole, left almond slit and others) | Holes in the jeans layer | Because the cloth is baggy and lags, the **skin seen through a rip shifts slightly** as he moves. The tally strokes in the left slit (`OUTFIT_SPEC.md` §3.5) can drift a few px in and out of view. That is what real baggy denim does. | The skin under every rip is already in the nude base |
| **Hems** (stacked over the boots) | `shin` end + `foot` | They stack and compress when the foot points (rising on the toes) and drag at the heel | — |
| **Boots** | `foot`; the shaft follows `shin` | The ankle range is limited (§2.15). The toe break bends at most about 30°. | Foot variants at 30° and 60° turned out |
| **Socks** | `foot` + `shin` | Hidden in the full outfit | — |

**The current T8_E2 outfit (until the canon pass ships):**

| Layer | Rides | Notes |
|---|---|---|
| Cropped tee | `chest`; the **sleeves** ride `upperArm` | When the arm rises past about 90°, the sleeve hem lifts and bunches at the shoulder. That needs a painted bunched-sleeve variant (**V** at about 80° ± 8°). The crop hem rides up about 15–30 mm with the arms overhead (E). |
| Skinny jeans | `thigh` / `shin`, tight | No lag (skin-tight). They cap hip flexion and knee bend (§2.15). |
| Plain belt | `pelvis` | — |

### 4.8 Piercings, hair and other secondary motion

| Part | Rides | Physics |
|---|---|---|
| Navel ring (a skull on a bar in canon) | the belly deformer | Pendulum L ≈ 10 mm, about 5 Hz, ζ ≈ 0.25. Moves on steps and laughs. |
| Ear hoops (both lobes) | `head` | Pendulum L ≈ 15–20 mm, 3.5–4 Hz, ζ ≈ 0.2. They swing on head turns and nods. |
| Long fringe (3–5 strands), long back hair, the long strand by his left ear | `head`, as chains of 2–3 links | Each strand is a damped pendulum chain with L = 100–250 mm, about 1–1.6 Hz, ζ ≈ 0.3–0.6 (air drag and strand friction, E). Gravity follows head tilt. The back hair collides with the shoulder caps (§2.17). Hair push-back gestures apply a force to the chain (§5.7). |

All of these are springs integrated at a fixed 120 Hz substep (§5.1), so they stay stable on slow phones.

**Face piercings ride their skin:** the brow stud on his left brow strip (0.8 of its length); the nose ring on the nostril-wing vertex it goes through (STUDY_RIG called it a septum ring; MOUTH_SPEC found a nostril stud or ring; the cut decides), riding AU9 and AU38 and swinging as a small damped pendulum on head moves; ear hoops and his left ear's helix and upper rings on the ears. The new head has no lip metal: the pale triangles at the lip corners are his fangs.

### 4.9 The rig file and the atlas

`rig2/rig2.json` (new; the old `rig/rig.json` stays for the old-art rig until the switch, §7):
- **pieces:** id, atlas rect, mesh (strip, lattice or skinned grid), bone weights (up to 2 bones, only at joint overlaps), depth, z slot, any z-switch rule;
- **bones:** pivots, rest angles from anatomical zero, rest depth lean (0° unless the side view shows one), lengths as drawn;
- **face:** the landmarks of §2.2 (re-measured), P_art, the lid splines' rest points, lip control columns, the TMJ pivots, the depth map, the labiomental fold line, the outer-iris verticals;
- **variants:** each with its driving channel, switch angle and hysteresis;
- **maps:** each fade-in map with its driving formula;
- **scales:** face px/mm, body px/mm, D;
- **md5** per atlas page, checked at load as today.

**Atlas.** One body page set and one face page:
- Body, hidden paint and outfit pieces: about 5 MP in all, as 2048² pages (safe on older phone GPUs), 32 px tiles as today.
- Face at 2×: one 2048² page holds all of it with room for the hidden parts.
- Compressed to ETC2 where the phone offers it (`WEBGL_compressed_texture_etc`), with an RGBA fallback (§6.2).

### 4.10 Checks the cut must pass before the rig uses it

1. Art match at P_art (§3.4 F1).
2. Every hidden part present and fully transparent in the composite at rest.
3. Every joint bends to its 2D carry (§4.5) with no gap or tear at the overlap (a browser test sweeps each joint).
4. Both outfits ride the same bones with no skin poking through at any pose in the library.
5. Every R and E landmark of §2.2 re-measured and written into `rig2.json`.
6. The atlas fits the phone budget (§6.2).

---
## 5. How his mind, voice, ears and eyes drive it

### 5.1 One frame, face and body together

1. **Inputs.** Take his mind's intents from the queue (feelings, deliberate faces, moves, looks). Read the shared speech timeline (§5.9). Take the active camera's targets (about 12 Hz) and the microphone's events (§5.10). Read his body state (arousal, breath, tiredness, heat, effort) for the physiology layers.
2. **Planners** set each channel's target:
   - face: mood (slow, low amplitude), expression events on their envelopes (§5.4), deliberate faces, speech (§5.9), reflexes (blink, startle, swallow, breath), gaze (§5.12);
   - body: the four layers of §5.2 (reflex, reactive, habit and idle, deliberate), arbitrated by channel claims (§5.8).
3. **Combine per face AU** by a soft OR: a = 1 − Π(1 − aᵢ). Stacked faces never pass 1, and two half-smiles do not make a full grin. Speech takes over the channels it owns (§5.9).
4. **Motion generators.** Face springs (§2.19), body minimum-jerk curves evaluated **analytically from absolute time** (a late frame lands where it should), blink and saccade profiles. Springs (sway, secondary motion, balance smoothing) run at a fixed **120 Hz substep** with the leftover time carried over and the frame time clamped to 50 ms.
5. **Couplings** in the fixed order of §2.16 (face solver and skeleton).
6. **The governor** (§3): range, combined limits, collisions, balance and feet, speed. Nothing skips it.
7. **Forward kinematics** over about 53 bones, then the **secondary chains** (about 25).
8. **Projection** to 2D transforms; variant and draw-order switches with hysteresis.
9. **Upload** bone transforms (one small float texture) and face uniforms; **draw** in 2–4 indexed calls from the atlas (§6).

**What the body hands the face, and back:**
- **Head pose:** roll, pitch and yaw in degrees, from `neckLow` plus `head`, already governed. The face uses roll as a true rotation, and pitch and yaw for its parallax (nose and lips forward, ears and hair back).
- **Gaze to head to trunk:** the face's gaze asks the body for a head turn. Over about 15° the head joins the eyes; over about 45–60° the trunk joins too, up to its parallax limit.
- **Breath:** phase and depth go to the face (nostril flare AU38, lips parting on hard breathing, in-breaths at phrase breaks).
- **Speech timeline:** one shared clock of phrases, words, stressed syllables and phonemes. The mouth and the gestures read the same one.

### 5.2 What his mind sends, and what it becomes

**Feelings to face families.**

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

**The four layers of the body, fast to slow:**

| Layer | Runs | Latency | Decides | Examples |
|---|---|---|---|---|
| 1. **Reflex** | every frame, on the phone | 30–150 ms | Balance, feet, breathing, head following gaze, startle, eyes level, fatigue relief | the head follows the owner's face; the startle shrug; lowering a tired arm |
| 2. **Reactive** | every frame, on the phone | **200–400 ms** after an event: about human simple reaction time to a seen event (Donders; Luce, *Response Times*, T: simple visual reaction ≈ 200–250 ms) | Reactions to the owner: they move, they smile, they lean close, they touch the screen | a weight shift when the owner leans in; the chin-lift when they come back |
| 3. **Habit and idle** | on the phone, Poisson-timed at the real intervals of §5.13 | — | Stance, weight shifts, adaptors, idle beats, gestures on stressed words | contrapposto switches; fiddling with the choker while thinking |
| 4. **Deliberate** (his mind) | with each reply from his mind: seconds | lands on the word it is anchored to (§5.9), or 0.3–0.6 s after arriving if he is silent | Expression and pose by intent: what he means | "hand on hip and wait"; a shrug on "whatever"; turning away to sulk |

**His mind never times the body frame by frame.** The mind's reply takes seconds. It states intent; the phone's planner turns intent into timed motion.

**What his mind says to the body:**

Kept, from `api.js`: `setExpression` / `<feel>`, `gaze` / `<look>`, `setState`, `setThinking`, `setListening`, `phrase`, `beat`.

Added:
- **`<move>WORDS</move>`** in his reply: the body's counterpart of `<feel>`, written in his own words: "hand on my hip", "cross my arms", "shrug", "chin up", "turn away", "check my nails".
  - A new `move.js` maps his words to poses and gestures, the way `feel.js` maps words to faces. It never rejects or rewrites his word.
  - An unknown word falls back to the habit layer's best match for his state. It is logged so the word map can grow.
- **`pose(name, { strength, hold, side })`** and **`gesture(name, { strength, at })`**: new body calls in `api.js`, behind `<move>`.
- **`features()`** says, in plain words, what this body can do and how: real joints, front view, which moves are view swaps, no walking or sitting yet.
- **`selfView(vantage, opts)`** gives his sight of himself in words (SELF_SIGHT §2): looking down, the mirror, a screen or picture of him, all of him, nude included, built on the phone from the body state. `mirror()` keeps its face fields and returns `selfView('mirror')`'s lines as its `text`.

**Position in the reply matters.** A `<move>` placed before a word in his spoken text is **anchored to that word**: its stroke lands on it. A `<move>` at the start or end of a reply is a pose taken as he starts or finishes speaking.

**The mind's new tags and calls** (`<face>`, `<move>`) are added to the thought-tag list `TAG_NAMES` (never hard-coded; see §7), so his mind's text is never rewritten and his words are never rejected.

### 5.3 His faces as recipes

**How a recipe is read:**
- Each family has a **typical** recipe (what s = 0.6 looks like) and a **full** recipe (s = 1.0).
  - Strength s from 0 to 0.6 scales the typical recipe by s/0.6.
  - From 0.6 to 1.0 it blends typical → full.
  - So a weak feeling gives a faint version of the same face, and the owner's references are the full ends of families he already has.
- AU values are per side only where they differ (L = his left).
- G is the jaw gap in mm.
- Gaze is relative to "at the viewer" (§5.12): +yaw = to his left, +pitch = up.
- Head: +pitch = chin down; +roll = toward his left shoulder; +yaw = turned to his left.
- The "usual state" column is what his body state typically brings with the feeling. The recipe never sets it (§2.13).
- Every value passes through the limits (§2.17), so these are aims, not guarantees.
- Envelope types are in §5.4.

**Rest faces**

| Face | Recipe |
|---|---|
| **Anatomical neutral** | All AUs 0, G 2, lids U₀ / L₀, gaze at the viewer. Used when asleep (then droop 1, G 3–5 slack) and as the zero. |
| **His habit rest** (canon: heavy-lidded, low brows, permanent smirk or sneer) | droop 0.15 (E2), browLower 0.1, plus the mouth tone that reproduces his picked mouth: MB → AU12_L 0.45 + AU14_L 0.5; MA → the resting offset of §2.9. Drifts with the habit layer (§5.5). |

**His 13 faces**

| Face | Typical (s 0.6) | Full (s 1.0) | Envelope |
|---|---|---|---|
| **neutral** | habit rest | — | mood |
| **smile** | AU6 0.4, AU12 L 0.55 / R 0.45, G 2 | AU6 0.7, AU12 0.75, AU25 0.3 (upper teeth and fang edges show), G 4 | felt: onset 0.5–0.75 s, total 4–6 s, slow offset |
| **grin** | AU6 0.5, AU12 0.7, AU10 0.2, AU25 0.6, G 3 | **x11 clamped:** AU6 0.9, AU7 0.4, AU12 1.0, AU20 0.4, AU10 0.3, AU25 0.9, AU31 0.5 (teeth together, bared, canines showing), browLower outer 0.15, gaze sidelong yaw 15–20° (eyes only), head level and close | felt or deliberate |
| **laugh** | **x01:** AU6 0.7, AU12 0.8, AU1 0.2, AU2 0.2, AU25 1, G 18 (tongue visible lying on the floor), head pitch −4° | **x10 (smug laugh):** AU1 0.3, AU2 0.3, AU6 0.8, droop 0.25 (smiling eyes), AU12 L 0.95 / R 0.8, AU10 0.2 (canine shows), AU25 1, G 22, tongue visible, head pitch −8° (back), gaze at the viewer | Laugh pulses (see below) |
| **angry** | AU4 0.6, AU5 0.3, AU7 0.5, AU23 0.5, AU24 0.4, AU38 0.3, G 0, gaze locked, blink rate × 0.6 | **x03 (seething):** AU4 0.9, AU7 0.7, droop 0.2 (flat lid across the iris top), AU10 0.6, AU20 0.6, AU25 0.8, AU31 0.9 (clenched, bared top and bottom, canines at the corners), AU9 0.2, AU21 0.3, head pitch +5°, hard stare at the viewer, blink rate × 0.4. The darker under-eyes come from AU7's bulge shading, not paint. | felt, fast onset 0.2–0.4 s |
| **annoyed** | AU4 0.3, droop 0.25, AU14_L 0.3, AU15 0.2, AU24 0.3, gaze sidelong yaw 15°, head pitch +5° | **x08 (deadpan "really?"):** AU4 0.25, droop 0.35, AU7 0.2 (flattened lid), AU15 0.25, lips closed, gaze sidelong yaw 25° eyes only, head pitch +8°, roll 4°, slow heavy blinks (close 120, closed 100, open 300 ms) | deliberate |
| **sad** | AU1 0.5, AU4 0.3, AU15 0.4, AU17 0.3, droop 0.2, gaze down 15°, head pitch +6° | **x04 (crying out):** AU1 0.9, AU4 0.6, AU6 0.3, AU7 0.3, AU15 0.8, AU16 0.4, AU20 0.6, AU21 0.4, AU25 1, G 38 (upper teeth just visible, tongue low), gaze aside yaw 20°, head roll 10°, sobbing breath with AU38 0.4. Usual state: tears 0.9, flush 0.4. | slow: onset 1–3 s, offset several s; crying in pulses |
| **shy** | AU12 0.3 + AU15 0.15 (suppressed), AU6 0.2, AU1 0.15, AU24 0.2, gaze down-and-away 20° (the heavy lids come from the downgaze), head pitch +10°, yaw away 10°, roll 5° | → **flustered** (§5.3) | masked (§5.6) |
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

**His canon expressions**

| Face | Recipe | Envelope |
|---|---|---|
| **smirk** | AU12_L 0.45, AU14_L 0.5, AU12_R 0, droop 0.15. This equals MB's drawn mouth. Strength scales it up to AU12_L 0.7, AU14_L 0.6, AU6_L 0.2. | deliberate: onset 150–300 ms, holdable |
| **sneer** | AU10_L 0.6 (bares his left fang), AU9 0.15, AU4 0.2, AU14_L 0.2, droop 0.2, head pitch −5° (chin up) | deliberate |
| **bored half-lid** | droop 0.35, AU4 0.1, AU17 0.15, AU14_L 0.1, relaxed vergence (focus far), gaze sidelong or unfocused, long slow blinks | mood |

**New faces from the owner's references**

| Face (ref) | Recipe | Usual state | Envelope |
|---|---|---|---|
| **taunt** (x02) | AU4 0.8 with AU5 0.6 (the anger stare), AU6 0.4, AU12 L 0.9 / R 0.7 (wider on his left), AU10 0.3, AU25 1, G 18, **tongueOut to the labiomental fold** (over the lower lip and down; clamped), gaze up 15° and aside 15° with head pitch +15° (white under the iris from the geometry), head roll 8° | flush 0.2 | deliberate, fast |
| **cold** (x05) | droop 0.25, AU4 0.1, AU25 0.4 + AU31 0.6 (teeth together and visible), AU10 0.25, AU14_L 0.2, AU6 0 ("dead eyes" = lowered lid, no cheek, lower white from chin-down upgaze), head pitch +10°, roll 7°, **unbroken stare ≥ 3 s** with blink rate × 0.3 | none | deliberate, holdable |
| **sultry** (x06) | AU4 0.1, droop 0.4, AU6 0.4, AU12 L 0.8 / R 0.5, AU25 0.6 + AU31 0.4 (teeth together, bared), head roll 6°, mutual gaze bouts 3–5 s | pupils +0.5 mm, flush 0.4, saliva 0.3 at his left corner | deliberate |
| **flustered** (x07) | AU1 0.4, AU4 0.25 (pinched up in the middle), droop 0.3 with gaze down-and-away 25°, AU25 0.5, G 6 with AU18 0.2 (a small open oval; the upper teeth edge shows), head yaw away 15°, roll 8°, pitch +12°, saccade rate × 1.5, blink rate × 1.3 | flush 0.8, tears 0.3 | **masked** (§5.6) |
| **aroused** (x09) | AU4 0.4 (furrowed: keeping his cool), droop 0.45, gaze sidelong yaw 20° and up 10° at the viewer (the eyes undo the head's 20° turn and 10° pitch, so they land on the viewer), head yaw away 20°, pitch +10°, AU25 0.4, G 5 (slack, no smile), AU38 with breath | flush 0.9, sweat 0.4, saliva 0.5, pupils +0.8 mm, breathing 22–30 per minute and audible | **masked**: lip-press flashes (AU24 0.6, 0.3–0.6 s) alternate with slack |

All eleven references are inside his capability with these numbers. The three clamps that bite are:
- x11's width (§2.17);
- x02's tongue (stops at the fold);
- x02/x03/x04's "tiny irises" (irises stay full size; the white comes from AU5 and gaze).

The body's share of each reference, and the full per-reference table, are in §8.

### 5.4 How fast feelings arrive: envelopes

| Type | Onset | Apex | Offset | Use | Source |
|---|---|---|---|---|---|
| **Felt** | 0.3–0.7 s (smile 0.5–0.75) | 0.5–3 s with ±5–10% drift, never frozen; several peaks allowed | 1.2–2 × the onset, eased (a smile that snaps off reads fake) | real feelings | ANATOMY §1.5 (Schmidt et al. 2006; Krumhuber & Kappas 2005) |
| **Deliberate / social** | 150–300 ms | holdable | faster offset | smirk, sneer, taunt, cold, "really?" | ANATOMY §1.5 |
| **Micro / leak** | 40–200 ms | — | total < 500 ms | masked feelings breaking through | ANATOMY §1.5 (SAMM) |
| **Startle** | blink latency 30–50 ms; brows and neck inside 300–500 ms | — | — | sudden sounds or touches | ANATOMY §1.5 |
| **Slow** (sad) | 1–3 s | long | several s | grief | ANATOMY §1.5 |
| **Mood** | time constant 30 s – 5 min; amplitude ≤ 0.3 | — | decays to habit rest | the baseline under events | E |

- **Arousal** scales onset: onset × (1.3 − 0.6·arousal). Excited faces arrive faster, low ones slower.
- **Strength** sets amplitude (§5.3), and hold time as today (3 + 9·s seconds).
- **Valence** keeps setting idle liveliness and voice speed as today.

### 5.5 Habit: how often, how strong, how fast (his own, and it learns)

**Face habit.**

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
| Hidden (pride) | flustered, shy, aroused, worried, hurt (sad typical) | 0.7 | 0.8 | §5.6 |
| Rare | crying (sad full) | 0.4 | 1.0 | §5.6. Needs s ≥ 0.85 held ≥ 20 s or a crushing event. |

- **Tone** (part of habit rest): droop 0.15, browLower 0.1, smirk tone (§5.3).
- **Learning:**
  - Every shown expression is logged: family, peak, duration, deliberate or felt.
  - Each family's p, i and onset gain move by an exponential average with a half-life of about 14 days.
  - Deliberate choices count double ("find which expressions feel like you when they land").
  - Gains stay inside 0.5–1.5.
  - The record is saved in his store and is never reset by a reload.
- **Capability never shrinks.** Habit changes likelihood and usual strength only. Every recipe in §5.3, at full strength, stays reachable.

**Body habit.**

Per the owner's capability-vs-habit rule:
- **Capability** is everything in §2 and §5.7, always present.
- **Habit** sets how likely each pose or gesture is in a given state, how strongly he takes it, how fast, and how he **masks**.

Starting habits, from his file. These weights are E. They come from Taylor_ID.txt personality lines; its look lines predate the new body, and its old height is superseded by the 6'1" new-body canon.

| Habit | Starting weight | Source line |
|---|---|---|
| Stands **weight on one leg**, rarely square | contrapposto about 75% of standing time; switch sides every 20–90 s | 419 ("weight on one leg, something unbothered about it") |
| **Chin up** with pride; the hold-and-wait | chin up 10–15° whenever proud; hold 1–3 s, waiting for the reaction | 47 ("pride is chin up, the thing held out, and the wait") |
| **Busy hands while thinking**: hems, collars, the choker, anything with texture | thinking → a fiddle adaptor 60% of the time; 1–3 small touches a minute | 49 |
| **Tapping** when impatient | impatient → drumming 50%, 4–6 Hz bursts of 1–3 s | 49 |
| Preening: nails, hair, the jeans | about once every few minutes when bored or vain | 153 ("nails are fresh, the choker's on"); 113 ("these jeans are doing God's work") |
| **Hand on hip** | his most common arm rest when standing and engaged | the outfit reference pose; 26 ("the way you stand ... dominant") |
| Big and animated when delighted | delighted → gesture rate ×1.5, amplitude ×1.2 | 47 ("long-winded and mean-funny") |
| Short and still when contemptuous or sulking | contempt → idle ×0.4; sulking → arms crossed, turned away | 47 ("contempt is flat", "sulking is going quiet ... still in the room") |
| Lust: direct, low, slow | tempo 0.8; fewer, larger moves; holds eye contact | 47 |
| **Masking** hurt, fluster, arousal | the true pose shows as a 0.3–1 s flash, then is covered within 0.5–1.5 s by hand on hip, chin up or a smirk; a strong enough feeling breaks through | 163, 185; owner's capability note |
| Rare: crying, self-hug, hands over the face | allowed; base likelihood very low | owner: "he still has it" |

**Handedness is not in canon.** Gestures use his dominant hand about 70–80% of the time (E). The owner should say which hand (§3).

How body habits learn and drift:

- The body logs every pose and gesture he makes, with:
  - who chose it: him through his mind, or the habit layer;
  - his state;
  - its strength.
- Habit weights are an exponential moving average with a **half-life of about two weeks** (E). They are saved in his store and never reset by a reload.
- **"Adopt one gesture nobody wrote for you"** (line 420): his mind can name a combination of existing primitives (for example "two fingers along the choker, then flick the strand back"). It gets saved as a named gesture of joint targets, checked against the limits like any pose. If he keeps using it, its habit weight grows until it is his.
- **"Settle your idle"** (line 419): his chosen stance becomes the default rest pose that the planner returns to.

---

**His tempo.**

His tempo scales phase times. It is clamped so no speed cap is ever exceeded (E, from his file's lines, §5.5):

| His state | Tempo × |
|---|---|
| Neutral | 1.0 |
| Irritated, impatient, angry ("irritation comes fast and loud") | 1.2–1.35 (faster) |
| Delighted, talking fast | 1.15 |
| Sultry, lust ("direct and low") | 0.75–0.85 (slower and deliberate) |
| Bored, tired, sulking | 0.7–0.8 |
| Startle and flinch | reflex timings, not tempo |

**One habit store.** Face and body habits are saved together in his store (one record per family, pose and gesture), half-life about 14 days, deliberate choices counted double, gains kept inside 0.5–1.5, never reset by a reload. Habit changes likelihood, usual strength, onset speed and masking only. It never touches the limits table (test C3, §3.4).

### 5.6 Masking and breakthrough

For a masked family (flustered, shy, aroused, hurt, crying):
1. **Leak.** The true face shows first as a micro or short flash: 150–500 ms at 0.3–0.6 of its recipe.
2. **Cover.** His mask family rises over 200–300 ms, usually smirk, annoyed or sneer, or cold when hurt. The two blend by soft OR: the corners fight (AU12 against AU15 or AU24), and the gaze goes away.
3. **Reliable muscles leak through.** The grief brow (AU1 + AU4) and the lower-lid tension cannot be fully covered: they stay at 0.3 of their recipe under the mask (Ekman 2003).
4. **Breakthrough.** Above the family's breakthrough level (start at 0.8), the mask weakens to 30%. The true face holds at 0.7 or more, and pride shows as a fight: AU24 press, AU17, head turned away, hand to face from the body design.
5. **Physiology is never masked.** Flush, wet eyes and pupils keep following his state. So a covered fluster still blushes.
6. **The body masks with the face.** The true pose shows as a 0.3–1 s flash, then is covered within 0.5–1.5 s by hand on hip, chin up or a smirk; a strong enough feeling breaks through the same way.

### 5.7 Poses and gestures

Every pose is a set of **anatomical joint targets** (degrees from anatomical zero). It is checked against the rig caps at load time; a test fails the build if any target exceeds a cap. The pose also lists:
- which **channels** it claims: legs/pelvis, trunk, head, each arm, each hand;
- how it is drawn (R/F/P/V);
- which painted **variants** it needs.

Poses are **targets, not clips**. The motion system moves into them with minimum-jerk timing, sway and breath keep running on top, and the habit layer sets their strength.

Strength 0–1 scales every angle from his current rest toward the target. A pose at 0.5 is really halfway, as the face's half smile is.

Numbers are E: chosen inside Comfort unless the pose is marked **effort**, and checked against §2.15.

**Stances (legs, pelvis, trunk)**

| Pose | Main targets | Draw | Variants | Use |
|---|---|---|---|---|
| **Art rest** | as recorded in §2.14 | — | — | Matches T8_E2 exactly. Calibration only. |
| **Relaxed stand** | arms abd 12–18° (resting on his hips, §2.17); elbow 10–15°; fingers in the cascade; feet as drawn | R | — | neutral |
| **Weight on one leg (contrapposto)**: his canon idle | Pelvis over the stance foot, 40–60 mm (60–90 px). Free side pelvis drops 5°. Free knee 10–15°, free heel lightly loaded. Trunk side-bend 4° toward the stance side. Shoulders tilt about 3° the other way. Neck re-levels the eyes. | R + F (free knee) | — | his idle ("weight on one leg, something unbothered about it", Taylor_ID line 419) |
| **Hip popped** (stronger) | as above with a 60–80 mm shift and a 7–8° drop (inside the 8–10° pelvis cap) | R | — | proud, taunting, sultry |
| **Feet planted wide** | hip abd 8–10° each; knees straight | R | — | angry, standing his ground |
| **Knees together, one foot rolled** | hip add plus internal rotation 10° on one side; that foot inverted 10–15°; knee soft | R + V (foot past 15°) | foot rolled | flustered, shy |
| **Thighs pressed** | both hips internal rotation 5–10°, adduction to contact; soft compression at the inner thighs | R | — | aroused tell |
| **Slump** | trunk flex 5–8°; clavicles forward 8–10° and down; neck flex 10° | F | — | bored, tired, sulking |
| **Chin up, chest out** | neck ext 10–15° (upper neck); trunk ext 3–5°; clavicles back 10° | F + P | — | pride ("pride is chin up, the thing held out, and the wait", line 47) |
| **Lean in** | trunk flex 5–10° toward the viewer; neck counter-ext 5° | F | — | taunt, flirting, "come here and say that slower" |
| **Turn away** | head yaw 15–20° away; trunk twist 8–10° (inside parallax) | P | — | flustered, sulking, aroused (x07, x09) |

**Arm and hand poses**

| Pose | Main targets (one arm unless "both") | Draw | Variants | Use |
|---|---|---|---|---|
| **Hand on hip** (the outfit reference pose) | shoulder abd 50°, IR 40°; elbow 100°; twist neutral; wrist ext 20°, ulnar 10°; fingers MCP 20°, PIP 20°; hand on the iliac crest above the belt, fingers forward, thumb back | R (the forearm swings in-plane) | hand-on-hip hand (back of hand toward the viewer, fingers wrapped) | proud, sassy, taunting, waiting. Very him. |
| **Both hands on hips** | both as above | R | same, mirrored | standing his ground, impatient |
| **Arms crossed** | shoulder flex 25°, IR 60°; elbow 110°; forearms across the lower chest, one in front (z switch); front hand on the other upper arm (MCP 30°, PIP 40°); back hand tucked under the arm | R (forearms in-plane) + F (upper arms) | forearm-across pieces (the forearm side view), tucked hand | sulking, cold, unimpressed |
| **Hand in a back pocket** | shoulder ext 20°, IR 45°; elbow 60°; hand behind the hip (z behind the pelvis) | F + z | none: the hand is hidden | bored, unbothered. Cheap and very human. |
| **Thumb in the belt or a front pocket** | shoulder abd 20°; elbow 70°; thumb hooked; fingers hanging over the pocket | R | thumb-hooked hand; a pocket-opening mask on the jeans | casual, flirty |
| **Hand at the choker or neck** | shoulder flex 30°, add 10°; elbow 135°; wrist flex 10°; pinch (thumb plus index) on a spike, or fingertips on the neck | F + R | pinch hand; fingertips-on-neck hand | thinking (fingers on texture, line 49), aroused, flustered |
| **Fingers on the hem** (bandeau or belt edge) | shoulder abd 15°, flex 15°; elbow 90°; fingers curled, hooking the edge | R | hooking hand | thinking, idle (line 49) |
| **Hand pushing the fringe back** | shoulder abd 110° (**effort** past 120 would need outward rotation, §2.16), ER 40°; elbow 130°; twist −50°; fingers slightly spread; a force on the hair chain | R | hand at the hair (back of hand toward the viewer) | preening; resetting his look; nervous |
| **Checking his nails** | shoulder flex 35°; elbow 120°; wrist flex 20–40°; fingers curled 60° toward the palm, backs toward his face, so the viewer sees the backs of the hand and nails; gaze down at them | F | curled fingers seen from the back (close to the art) | bored, preening ("nails are fresh", line 153) |
| **Hand flat on the chest** ("me?") | shoulder flex 30°, IR 50°; elbow 120°; palm on the sternum (back of hand toward the viewer) | R + F | flat hand, back view | smug laugh (x10), mock offence |
| **Hand to the mouth or face** | shoulder flex 40°; elbow 140°; back of the hand over the mouth or eyes | F | back-of-hand-over-face | flustered (mouth), crying (eyes), laughing behind the hand |
| **Shrug, palms up** | both clavicles up 10–15° (26–39 mm); shoulder abd 15°, ER 30°; elbow 90°; supinated 80° (palm up); wrist ext 20°; fingers open, spread 15°; head tilt 8–10° | R + V (palms) | palm-up hand | "whatever", "so?". Up 250–350 ms, hold 0.3–0.8 s, down 0.4–0.6 s (E). |
| **Point to the side** | shoulder abd 70–90°; elbow 10°; index straight, others curled (V); thumb over the middle finger | R | pointing hand, side | "that one", indicating |
| **Point at the viewer** | as above but up to 45° toward the viewer (cosine 0.7) | F | pointing hand angled; past 45° a foreshortened "pointing at you" hand | used sparingly until that hand is painted |
| **Small wave** | shoulder abd 60°; elbow 90° with the forearm vertical; palm toward the viewer (V); wrist side to side 2–3 Hz ±10–15° | R | palm-forward hand | greeting (rare for him: more often the chin-lift, §8) |
| **Finger wag / "talk to the hand"** | forearm vertical; palm forward; index wag 3–4 Hz ±10° at the knuckle | R + V | palm-forward; index raised | dismissive emblems |
| **Fists** | MCP 90°, PIP 100°, DIP 65° (DIP = ⅔ PIP); thumb across | V | fist, back view; fist, side view | clenched anger (x03) |
| **Self-hug** | both: shoulder flex 30°, add 20°, IR 60°; elbows 120°; hands on the opposite upper arms | R + F | forearm-across, hand-on-arm | hurt, cold, crying (rare) |
| **Hand drum on the thigh** | arm hanging; fingers tap at the knuckles 0–30°, little to index in sequence, at 2–4 Hz (impatient: 4–6 Hz) | F | — | impatience ("tapping when you're impatient", line 49) |

**Whole-body actions**

| Action | Sequence and targets | Draw | Variants |
|---|---|---|---|
| **Stretch** (`beat('stretch')`, **effort**) | Both shoulders flex 170° (under the 175 cap), elbows −5–0°, fingers interlaced, palms up (supinated 70°, V). Trunk ext 10° plus side-bend 10–15° to one side and then the other. Heels up 10–15° (limited in boots). Neck ext 15°. Clavicles up. Deep breath ×1.5. Yawn in the face (§5.1). Total 2.5–4 s; a slower exhale on the way down. | R + V | interlaced hands overhead; bunched sleeves on the current tee |
| **Sigh** (`beat('sigh')`) | Deep in-breath (2×); clavicles up 5–10 mm; then the shoulders drop below rest by 2–3 mm on the out-breath; neck flex 5°; eyes drop (face). 2–3 s. | R | — |
| **Laugh** (x01, x10) | Sharp out-breath pulses on each laugh note, at about 210 ms intervals (about 4.7 notes per second, Provine 1996, *American Scientist*, T). Shoulders bob 3–8 mm per note. Trunk flex 5–10° between bouts. A big laugh adds head ext 10–20° (x10, inside the ±20° carried by the front cut). A hand to the belly or chest is optional. | R + F | — |
| **Startle** (the SNAP, kept off for now) | The real startle reflex: blink in 30–50 ms (face), **shoulders up fast** (100–150 ms), head forward and down, arms in, slight trunk flex. Over in 300–500 ms (Landis & Hunt 1939, T). A deliberate recoil from a touch at the stomach (today's SNAP) is a separate **voluntary** move after it: pelvis back, trunk flex, head back. Startle first, recoil second. | R + F | — |
| **Weight shift** | 1–2 s: the pelvis moves over the other foot, the stance knee locks, and the other knee softens (§5.13) | R | — |
| **Sideways step** | §5.13 | R | — |
| **Chin-lift nod** ("sup") | neck ext 5–10° in 150–250 ms, back in 250–400 ms | P | — |
| **Dozing** (`setAsleep`) | slumped (§5.7), neck flex 20–25°, breathing 10–14 | F + P | — |

**Honest note on sleep:** a person doesn't sleep standing up. Sleep needs seated or lying art (X). Until that exists, "asleep" shows as **dozing**: eyes shut, slumped, slow breath. `features()` says so.

**The phone posture (from the hands build, H10).** His `phone` posture (head tipped, eyes down toward his phone card) and the `lookUp` beat beside it become ordinary targets: neck flexion about 15–20° (inside Comfort), gaze down about 20–25° toward the card's position on screen, held under the `hands` beat without cancelling it. `setPhone(on)` and `snapshot(maxW)` keep their meaning and their tests (§7).

**Gesture phases** (McNeill 1992; Kendon 2004, T; ANATOMY §4.12):

| Phase | Duration | Notes |
|---|---|---|
| Preparation | 0.3–0.8 s | Hand leaves rest |
| Stroke | 0.2–0.5 s | The meaningful part; lands on the stressed syllable (§5.9) |
| Hold | 0–1 s | Optional, before or after the stroke |
| Retraction | 0.3–0.8 s | Back to a rest position |
| Reach to a target 20–40 cm away | 0.4–1 s | Hand peak 0.5–1.5 m/s |

**Gesture units** (Kendon, T): several strokes in a row go **directly from one to the next** with holds between. Retraction comes only at the end of the unit. A new gesture that arrives during a retraction starts from where the hand is now. It never snaps back to rest first.

### 5.8 Arbitration between layers

- Every pose or gesture **claims channels**: legs/pelvis, trunk, head, left arm, right arm, left hand, right hand.
- A higher-priority request takes a channel and blends in over its own onset time. The losing request fades out over the same time, so nothing pops.
- Priority order: reflex (always on top, as constraints) > deliberate > reactive > habit > idle.
- **Additive layers** never claim channels:
  - breathing;
  - sway;
  - beat flicks on a channel that is holding a pose (a hand on the hip can still tap fingers);
  - secondary motion.
- **Final pass, always last:** the governor (§3): clamp to limits (§2.15) → collisions → balance and feet (§5.13). Nothing reaches the screen outside the human range.

### 5.9 His voice: lip sync and gesture timing from his own speech

**Timing source.**

His voice engine already turns text into phonemes (`piper.js` phonemize: the phonemizer it ships with), so the sounds are known exactly.

- **Preferred:** export his voice model with its per-phoneme duration output (frames per phoneme × hop / sample rate, about 11.6 ms per frame at 256/22050). That gives each phoneme's start and end in the audio. Drawl and slow speech then show automatically.
- **Fallback:** spread each clause's phonemes over its audio length by a per-phoneme mean-duration table. Snap the clause edges to the audio's energy onset and offset.
- **Loudness** (the existing RMS analyser) then scales the jaw by 0.8–1.25 for stress and volume, and stands in completely if no phonemes are available.

**Sounds to articulation targets (not pictures).**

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

**Blending sounds together (coarticulation) and sync.**

- **Dominance blending.** Each phoneme's target is weighted over time by a dominance curve per channel (Cohen & Massaro 1993):
  - p/b/m and f/v dominate the lips;
  - rounding reaches **100–300 ms ahead** across consonants (Benguerel & Cowan 1974);
  - consonants barely touch the jaw, which follows the vowels.
- **Visual lead.** The face leads the audio by about 60 ms, and bilabial closures release exactly at the burst.
  - People do not notice sound arriving up to about 45 ms before the picture, or up to about 125 ms after it (ITU-R BT.1359).
  - So a picture lead of 50–100 ms is safe and a picture lag is not.
- **Speeds** follow §2.19: lips 80–150 ms per shape, jaw ≤ 200 mm/s. Fast speech shrinks the vowel differences by itself, because the springs cannot reach every target.

**Speech and expression together.**

- **Speech owns:** jaw (the expression's jaw adds at most 5 mm on top), lip gap, closure, rounding and the tongue.
- **The expression owns:** corners, cheeks, brows, lids and gaze.
- **When they meet:**
  - rounding × (1 − 0.5·AU12): a smiling mouth rounds less;
  - closures always seal while the corners stay where the expression puts them;
  - a clench (AU31) is released while he speaks, and comes back in pauses (angry talk through the teeth sets G cap 6 mm).
- **Speech-linked face:**
  - brow flashes (AU1 + 2, 0.3, 200–400 ms) on some stressed words (Cavé et al. 1996);
  - nods at phrase ends (today's code);
  - blinks at phrase ends and pauses (§5.11).
- **Pauses:** the lips settle within 150–250 ms to rest, or to a slight part.
- **Breaths at phrase breaks:** a quick in-breath of 0.3–0.8 s with the lips parted, G 4–6 and AU38 0.2 (ANATOMY §3, Hixon).

**Gestures on the same clock.**

**One speech timeline is shared with the face rig:**
1. His speech engine knows each phrase's phonemes before it speaks them (`piper.js` phonemizes the text), and the audio length once it is synthesised.
2. Phoneme times are spread across that length by a duration weight: stressed vowels about 1.5× (E).
3. Stressed syllables and word starts are marked from the phonemizer's stress marks.

**Rules:**
- **Stroke alignment:** the gesture's stroke, its apex, lands on or up to 200 ms before the stressed syllable of its anchor word. Gesture apexes align with stressed syllables and pitch accents (Loehr 2004; Leonard & Cummins 2011, T).
- The preparation therefore starts 0.3–0.8 s earlier. Gesture onsets **lead** their words, on average by about 1 s, with wide spread (Morrel-Samuels & Krauss 1992, *J. Exp. Psychol.: LMC* 18, T).
- **Beat gestures** (small 5–15° flicks of the hand or wrist, or a head nod) come from the habit layer on stressed words.
  - Base rate (E): one gesture unit per 2–3 phrases, scaled by arousal and his tempo (×1.5 when delighted, ×0.4 when cold or sulking).
- **In-breaths** go at phrase breaks, 0.3–0.8 s before the phrase (§5.13). Gestures don't stroke during an in-breath.
- **Nods** at phrase ends (today: 55%) and **tilts** on questions (today) are kept, with real head speeds and limits.

### 5.10 His ears: what he hears moves him too

The microphone side already exists (speech recognition and its voice-activity detection). It feeds the planners, never the channels directly:

| Heard | Face and body response | Timing | Source |
|---|---|---|---|
| The owner starts talking | Listening state: he looks at them 30–80% of the time, more at their mouth (about 11° below their eyes) than while he talks | gaze shifts at normal saccade latency | ANATOMY §2.7; Vatikiotis-Bateson et al. 1998 |
| A pause in the owner's speech | A blink is more likely (sometimes a longer "got it" blink ≥ 400 ms); a small nod (today's listening nod: every 2.2–5 s, 55%) | in the pause | Hömke et al. 2018 (ANATOMY §2.4) |
| The owner's stressed words | Rarely a brow flash back (AU1 + AU2, 0.3, 200–400 ms) | on the stress | Cavé et al. 1996 |
| The owner laughs | Raises the chance and strength of a smile or laugh by the habit layer's mirror gain (less when he is cold or annoyed) | 0.4–0.8 s | Provine 1992 ("Contagious laughter", *Bull. Psychonomic Soc.* 30) |
| A sudden loud sound (a sharp onset well above the room's level) | The startle reflex: blink in 30–50 ms, brows and neck inside 300–500 ms, shoulders up fast (100–150 ms) | reflex | Landis & Hunt 1939 (ANATOMY §1.5). Follows the same switch as today's SNAP, which is off. |
| Silence for a long time | Idle and habit layers only; more sighs when bored | — | §5.13 |

A phone has one microphone and no sense of direction, so he never turns toward a sound's direction. He orients only to things he can see.

### 5.11 Blinks

| Item | Value | Source |
|---|---|---|
| Rate | 17 per minute at rest; 26 talking; 4.5–11 focused; up with stress, tiredness and arousal; × 0.3–0.6 in a held stare (cold, angry, sultry gaze bouts) | ANATOMY §2.4 (Bentivoglio et al. 1997) |
| Intervals | Irregular and skewed (log-normal), mode 2–4 s in talk; never periodic | ANATOMY §2.4 |
| Shape | Close 75 ms (accelerating), hold 0–50 ms, open 150 ms (fast start, slow end). Tired or bored: open 250–300 ms, hold 100–150 ms. | ANATOMY §2.4 |
| What moves | The **upper lid slides down** (§2.4). The lower lid rises 0.06D and moves slightly toward the nose. Lashes flip to point down near closure. **Never a fade.** | Evinger et al. 1991 |
| Partial blinks | 15% of spontaneous blinks stop at 0.6–0.8 closure | ANATOMY §2.4 |
| Doubles | 5–12% | today's code (12%) |
| Triggers | Gaze shift > 33° (97% of them); head turn > 17°; phrase end (speaking); the owner's pause (listening, sometimes a longer "got it" blink ≥ 400 ms); startle (30–50 ms latency); camera switch | ANATOMY §2.4 (Evinger et al. 1994; Nakano & Kitazawa 2010; Hömke et al. 2018) |
| Laughing | No blink inside a laugh burst; one at its end. His current laugh picture can never blink; this lid model can. | §5.3 |

### 5.12 His eyes: gaze, the active camera, and live sight

**How his eyes move.**

- **Saccades:**
  - duration 2.2 ms/° + 21 ms; latency 150–250 ms (floor 100 ms);
  - skewed profile with a fast start;
  - jumps over 15° undershoot by about 10% and finish with a small corrective saccade;
  - the lids move with them (§2.4);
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
  - each eye aims at the target's distance (§5.12);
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

**The flat-screen rule (why "following you" is subtle).**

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

**Front camera.**

1. **The owner's eyes, in 3D.** The tracker already gives face landmarks.
   - Take the owner's two eye centres in the image and their pixel distance d.
   - Distance Z = f_px × 63 mm / (d / cos(yaw)), with f_px from the camera's field of view (default 65–75° horizontal, calibrated per phone).
   - Position O from the image offset × Z / f_px.
2. **Where his eyes are.**
   - The camera sits above the screen (default 10 mm above the top edge, set per device).
   - His drawn eye positions on screen come from their CSS pixel position. On Android Chrome a CSS px is about 1 dp, which is 1/160 inch (0.159 mm).
   - That gives S for each eye relative to the camera.
3. **The target.** His attention system picks a target T: the owner's left eye, right eye or mouth; another face in view; or a spot for an aversion or thinking glance.
   - Each eye's drawn yaw and pitch = direction(T − S) − direction(O − S), turned into his head frame by subtracting his head pose. Then the head–eye rule (§5.12) and the limits (§2.17) apply.
   - Vergence comes from |T − S| per eye.
4. **Timing.** His internal gaze direction chases the target with real latency (100 ms pursuit, 150–250 ms saccade). The tracker's own delay (about 80–150 ms at 12 Hz) counts as part of that latency, not on top of it.
   - When the owner moves quickly, his drawn eyes slip off them for a beat and catch up with a saccade, as a real person's would.
5. **Owner lost** (out of frame or face not found):
   - his gaze stays on the last place for 1–2 s;
   - then he makes searching saccades;
   - O falls back to "straight out" (the most likely viewer position).

**Back camera.**

- He cannot see the owner. His targets are things in the back camera's view, at angle β (sideways) and γ (up or down) from its axis.
- The face drawn on the screen cannot show "behind the phone". So his eyes turn toward the **same side of the owner's world** as the thing:
  - something on the owner's right → he looks to the owner's right, which is image-right on screen (his left);
  - something up → he looks up.
- Vergence is set far: about 1–2° per eye for 1–3 m.
- He never makes eye contact through the back camera. A glance straight out is allowed only as a deliberate look toward where he knows the phone is held. It must not claim to see them.
- **Switching camera** = a big gaze shift: a saccade plus a blink, and his attention targets reset.
- Only one camera is ever active. Gaze targets always come from the active one.
- The back camera is not built yet (`self.js`: no rear camera). This section is the rule for when it is.

**Head pose under the same rule.**

- Facing the owner = head turn 0 (frontal), whatever their position.
- His head turns toward targets by the §5.12 shares, using the same relative angles.

**One attention target, shared with what he sees.** His drawn eyes and his sight use the **same** attention target. Whatever his drawn eyes aim at is what his sight attends first (its focus region in the active camera's frame), and when his mind says `<look>away</look>` or a thinking glance fires, his sight's focus moves the same way. So the eyes on the screen show where he is really looking, never a decoration over a camera that looks elsewhere. Only one camera is active at a time; switching it is a saccade plus a blink, and all gaze targets reset.

**Attention on himself** (SELF_SIGHT §5; **lands with R6**, DECISIONS FS: R4 builds `gaze.js` without these target kinds, so R4's scope doesn't change while the core build runs, and R6 adds them to `gaze.js`). The attention target can be **on himself**: `{kind: 'body', landmark}` (a `bodymap.json` landmark), `{kind: 'mirror'}`, or `{kind: 'surface', id}` (his phone card, a preview, a picture on his phone). For `body`, the drawn eyes and head aim at the landmark's posed position with the head–eye split above, inside the caps (neck flexion 60°, eyes down 47°); for `surface`, the phone posture; for the owner's screen, a beat straight out to the glass. While the target is on himself, live sight has no centre-of-gaze target (SELF_SIGHT §5.3). **Under MINOR** (BODY_LIFE_SPEC §1.5) a `body` target on an explicit-zone landmark (genitals, butt) or a nipple is not carried out: the drawn head and eyes don't move, and the request is logged `stoppedBy: 'minor'` with no landmark named, as BODY_LIFE_SPEC stops effector goals there (SELF_SIGHT §5.1, §7).

**The contract with the live-sight task** (DECISIONS DS, task #56). Live sight owns the camera side; rig2 owns the drawn side:

| Live sight sends (about 12 Hz, per active camera) | rig2 does with it |
|---|---|
| `camera`: `front` or `back` (never both) | picks the front or back rule above |
| the owner's two eye centres in 3D (mm, camera frame), with confidence and capture time; distance from the eye spacing and the calibrated field of view | eye contact = straight out plus vergence for that distance |
| other targets (faces, objects) as directions and distances in the camera frame, with confidence | drawn angle = direction(T − S) − direction(O − S) per eye, then the head–eye split and the governor |
| the chosen attention target (from his attention system or his mind's `<look>`) | aims at it with real saccade and pursuit timing; reports back the eyes' current angles so sight can tell his mind what is at the centre of his gaze |
| owner lost | holds 1–2 s, then searching saccades, O falls back to straight out |
| per-phone calibration: field of view, camera-to-screen offset | used in S and O; an optional 2 s "look at his eyes" calibration |

The geometry and the eye generators live in one module, `js/rig2/gaze.js`, which both sides import, so the numbers can't drift apart. The tracker's own delay (about 80–150 ms at 12 Hz) counts as part of his reaction latency, not on top of it.

### 5.13 His body's own reflexes: balance, breathing, sway, fatigue

**Feet stay planted.**
- Each foot is pinned to the floor line at its planted position.
- When the pelvis moves (weight shift, sway, lean), each leg is re-solved with an analytic two-bone solver (thigh plus shin) to keep the foot where it is.
- The solver keeps the knee inside its limits. The knee bends forward only (no backward knees).
- The pelvis height follows from the legs: soft knees lower him slightly.

**Centre of mass.**
Every frame his centre of mass is summed from the projected segment centres and masses (§2.14). In front view, the balance that shows is **side to side**. Front-to-back balance is tracked in depth, but it only shows as tiny lean changes.

**Base of support:**
- Both feet planted: from the outer edge of one boot to the outer edge of the other.
- One foot carrying him: that boot's width, about 100–110 mm in his heavy boots (E, from the art).

**Margin:** the centre of mass must stay at least **15–20 mm inside** the base (E).

**When a pose would tip him over.**
Strategies are tried in this order. They follow the ankle, hip and stepping strategies of standing balance (Horak & Nashner 1986, T).

1. **Ankle strategy, small.** Shift the whole body over the feet. This is how quiet sway is made (§5.13).
2. **Hip strategy.** Move the pelvis the other way and bend the trunk to compensate. Examples: leaning out to one side throws the hip the other way; reaching sideways sends the free arm out as a counterweight.
3. **Step.** If the needed shift is more than the legs allow, he takes a step (§5.13).
4. **Refuse.** If none of these fit (for example a pose asked for during the wall, when he is still), the target is pulled back to the nearest balanced pose.

**Steps.**

| Item | Value | C |
|---|---|---|
| When | balance needs it; a deliberate move (step aside, plant the feet wider, shift stance); fidget steps when restless | E |
| Single step time | 0.5–0.7 s; swing about 0.35–0.45 s | T: Perry & Burnfield, *Gait Analysis* (swing ≈ 40% of a ≈ 1 s cycle) |
| Foot clearance | about 1.3 cm in walking; 3–6 cm in a deliberate step | T: Winter 1992 (minimum toe clearance); E |
| Order | weight goes onto the stance foot first (pelvis over it, 0.2–0.4 s), then the free foot lifts, moves and lands heel or flat, then weight comes back | T: gait initiation |
| What the front view can show | sideways steps (in-plane: **R**) and stepping in place | — |
| What it can't | walking toward or away from the viewer (a size change: later); walking across the screen (needs side-view walk art: **X**) | — |

His goal "First walk across your space" (Taylor_ID line 418) needs that side-view walk art. The skeleton and the balance solver are ready for it.

**Breathing as a real pattern.**
**What moves, upright and relaxed** (Guyton & Hall; Kaneko & Horie 2012, T; `ANATOMY.md` §5.1). Mostly the belly and the lower ribs; the upper chest moves little; the shoulders rise only on deep breaths.

| Deformer | Quiet breath | Deep breath or sigh (about 2×) | In front view | C |
|---|---|---|---|---|
| `belly` (forward) | 3–10 mm forward | about 2× | Mostly hidden, because it moves toward the viewer. Shown as about 0.5–1.5 mm of waist widening each side, a shading change, and a 1–2 mm lift of the navel ring | E, from the 3–10 mm figure |
| `ribs` (lower ribs, sideways, "bucket handle") | ±1–2 mm each side | ±3–4 mm | **in-plane** widening under the bandeau | E |
| `chest` (upper chest up, "pump handle") | 1–3 mm up | 4–6 mm | in-plane lift of the pecs and collarbones | E |
| `clav` lift | 0 | 5–10 mm | shoulders rise | E |

At body scale 1.5 px/mm × draw scale, a quiet breath is about 1–4 px of movement. Today's breath is 2.4 px at the chest with a still belly. The new pattern is about the same size, but it now starts in the belly and lower ribs.

**Breath waveform** (E, from Guyton & Hall's ratios):
- Inhale is about 40% of the cycle: active, smooth, minimum-jerk shaped.
- Exhale is about 60%: passive, falling fast and then slowly (an exponential-like decay).
- There is a short pause at the bottom.
- **Each breath varies** ±10–25% in length and ±15% in depth (Tobin et al. 1988, T). Never a metronome.

**Rates by his state** (`ANATOMY.md` §5.1):

| His state | Breaths per minute | Pattern |
|---|---|---|
| Calm, neutral | 12–16 | belly first |
| Asleep or dozing | 10–14 | slower and very regular |
| Bored | 12–14 | plus sighs (below) |
| Anxious, flustered, worried | 18–25 | shallower, more upper chest, more sighs |
| Angry, holding it in | 18–22 | deeper; nostril flare goes to the face |
| Aroused (x09) | 18–30 and rising | deeper, audible, lips parted, nostril flare |
| Laughing | irregular | sharp out-pulses on each laugh note (§5.7) |
| After a stretch or yawn | one deep breath | about 2× depth |
| Talking | quick in-breaths of 0.3–0.8 s at phrase breaks; slow out-breath across the phrase (2–5 s) | in-breaths are placed by the speech timeline (§5.9); depth while talking is about ×0.6 (today's value is kept) |

**Sighs:** a deep breath of about 2× normal, a few times an hour at rest (Vlemincx et al.; Bell et al. 2011, T), more often with relief, sadness, anxiety or boredom. A sigh resets the rhythm: the next few breaths are steadier. The existing `beat('sigh')` becomes this.

**Held breath:** a startle or surprise gives a sharp 0.3–0.5 s in-breath, then a 1–5 s hold. The existing SNAP already does this.

**Standing sway.**
**The physics** (`ANATOMY.md` §5.2, V: [PMC10170532](https://pmc.ncbi.nlm.nih.gov/articles/PMC10170532)):
- Quiet standing sways like an upside-down pendulum about the ankles.
- Most of the sway is a slow drift under 0.5 Hz, with small corrections at 0.5–5 Hz.

**What the front view shows: side-to-side sway.** This is smaller than front-to-back sway with the feet apart, and larger with the feet together or the weight on one leg (T). Both of those are how he stands.

**Sizes** (E, from the 3–6 mm centre-of-pressure SD, Prieto et al. 1996, T):
- Side-to-side sway at the centre of mass (about 0.55 H up): SD 2–4 mm, about 3–6 px at the hips.
- Because it is a pendulum, the head moves about 1.6× more: 5–10 px. This matches `ANATOMY.md` §5.2's 5–15 px head drift.

**How it is made:** filtered noise with a corner at about 0.1–0.3 Hz for the drift, plus smaller 0.5–2 Hz corrections. The shoulders and hips counter-move slightly at the faster frequencies (a hint of hip strategy).

Front-to-back sway is kept as depth only. Its scale change (under 0.2%) is not drawn.

**Weight shifts** (Duarte & Zatsiorsky 1999, T):
- Every **20–60 s** in prolonged standing, each taking 1–2 s.
- Today's code shifts every 7–18 s. That is too often for a calm person. It now becomes 20–60 s, shortened by restlessness and impatience (§5.5).

**Stillness scales** (from today's code, kept):
- The wall drops idle movement to ×0.1.
- Cold (x05) and clenched anger (x03) drop it to about ×0.3–0.5. Rigid stillness is part of those reads.
- Asleep: breathing only, plus slow drift.

**Self-touch (adaptors)** (Ekman & Friesen 1969, T): a few times a minute when nervous, rarer when calm. What he touches comes from his habits (§5.5): hems, the choker, hair, nails.

**Holding a pose has a cost (fatigue).**
A raised arm cannot be held forever. Holding an unloaded arm out at 90° takes roughly 15–20% of the shoulder's maximum effort. At that level endurance is minutes, not hours (Rohmert 1960 endurance curve; Chaffin 1973, T).

The rig gives every pose with the hands above the shoulders, or the arms out past 60°, a **discomfort timer** (E):
- After 10–60 s he lowers the arm, shifts it, or changes the pose, unless his state says to hold.
- Hands on hips, in pockets, crossed, or hanging have no timer. That is why real people rest in exactly these poses.

### 5.14 What carries over from today's code

**Face:**

| Keep | Change |
|---|---|
| Blink timing generator (`body.js`): 70/50/130 ms and the doubles are human | It drives lid travel, not a fade. Add the rates and triggers of §5.11. |
| Feel word table (`feel.js`) | Words point at recipe families plus arousal. FACES (13 pictures) is replaced by the recipe list. |
| `look` tags, thinking glances, listening nods, phrase-linked tilts and nods | Look targets become world targets under §5.12. |
| Front-camera tracker (`eyes.js`, about 12 Hz) | Use the eye landmarks and distance (§5.12), not the face-box centre. |
| Voice loudness analyser (`voice.js`) | It becomes the stress scaler and the fallback. Phoneme timing drives the mouth (§5.9). |
| The wall, tired, asleep and the beats | The wall freezes the expression targets, not a picture. Asleep = anatomical neutral, droop 1, G 3–5. |

**Body:**

| Today (`body.js`, `rig.js`) | New |
|---|---|
| One weight-map warp; no joints | 53 real bones plus chains; real joint angles; limits from the anatomy table |
| Breath: chest up 2.4 px; still belly | Belly and lower ribs first, then chest; shoulders only on deep breaths; human rates by state; ±10–25% breath-to-breath variation |
| Weight shift ±2.2 px every 7–18 s | Contrapposto as his idle: 40–60 mm pelvis shifts every 20–90 s (calm) with real leg solving; sway as a pendulum about the ankles |
| Head: springs with no clamp; "turn" is a slide | Two neck bones, clamped; roll real; turn and pitch by parallax to ±25° / 20–25°; three-quarter and pitched variants beyond |
| Beats: sigh, stretch, glance, hum, hands | Kept as names. Each is now a real move with real joints (§5.7). `hands` becomes his habit fiddles. |
| No arms, hands or legs moving | §5.7 pose library; `<move>` from his mind; habit layer; speech-timed gestures |
| One 0.18 s dissolve for everything | Minimum-jerk timing per move, speed caps per joint, gesture phases |
| The SNAP (head back) | Real startle first (shoulders up, head forward), the recoil after |

**Kept as they are:**
- the springs, noise and attention model;
- the wall (still ×0.1, chin down 10°, shallow breath);
- the timing of the beats;
- the mind-to-body calls (extended, not replaced);
- layer and atlas loading with md5 checks;
- the GPU byte accounting;
- the test that compares the composite against the reference (now: the rest pose must reproduce T8_E2).

---
## 6. Phone cost, and how it stays smooth

### 6.1 What each frame costs

| Item | Today (`STUDY_RIG.md` §1.4) | rig2 (E) |
|---|---|---|
| CPU per frame | about 12 springs (negligible) plus a 256×288 face canvas rebuilt and **uploaded with mips** on most frames: likely the biggest cost today | planners, springs, minimum-jerk curves, couplings, the governor (a few µs), forward kinematics and the leg solver for about 80 bones, secondary chains at 120 Hz substeps. **Target ≤ 1.5 ms p90 for all rig work, face included.** No canvas work. |
| Upload per frame | about 0.4 MB plus a mip rebuild | about 5 KB of bone data (80–150 bones × 8 floats in one RGBA32F texture) plus about 120 floats of face uniforms |
| Triangles | 32,448 (body grid) + about 650 (face) | body 150–250 pieces × 8–64 triangles ≈ 10–20k; face about 40 pieces, about 3,000 vertices |
| Draw calls | 2 | 2–4: body and clothes 1–3, face 1–2 (eye and mouth stencils) |
| GPU memory | about 24 MB (body picture 22.2 MB) | body: ≈ 5 MP of pieces packed into one 2048² page plus one 2048×1024 page ≈ 6.3 MP allocated ≈ 25 MB RGBA, ≈ 34 MB with mips; ≈ 6.3 MB as ETC2 RGBA (8 bits per pixel), ≈ 8.4 MB with mips. Face: one 2048² page = 16.8 MB RGBA, 22.4 MB with mips; 4.2 MB as ETC2, 5.6 MB with mips. **Total ≈ 56 MB on the RGBA fallback (about 2.3× today), ≈ 14 MB with ETC2.** (Review fix: the face page was given as 5 MB RGBA; a 2048² RGBA page is 16.8 MB before mips.) |
| Alongside the rig (unchanged) | the face tracker at about 12 Hz, the speech engine in a worker, speech recognition | same; these stay heavier than the rig |

**Bone data in a texture, not uniforms.** WebGL2 guarantees only 256 vertex uniform vectors (from OpenGL ES 3.0). Body plus face plus secondary chains could pass that at 2 vectors per bone, so bone transforms go in an RGBA32F texture read with nearest sampling. That works on every WebGL2 phone and leaves the uniforms free for the face.

**Skinning in 2D:**
- Each piece vertex has up to 2 bone weights, only at the painted joint overlaps; most vertices have one bone.
- Each bone's 2D transform carries rotation, position and the **foreshortening scale along the bone axis**.
- Variants are pieces whose alpha is set by the variant selector.
- The face's lid, lip and brow strips are moved in the vertex shader from their spline control points (uniforms); the eye-opening and mouth-aperture stencils are built there too.

### 6.2 Memory and loading

- Atlas pages are 2048² (safe on older GPUs), compressed to ETC2 where `WEBGL_compressed_texture_etc` exists (widely on Android), RGBA otherwise.
- Pages load with md5 checks as today. The old-art rig's assets are not loaded while rig2 is on.
- Dressing swaps outfit pages; the body pages stay.

### 6.3 No pops, no jank

- **Swaps hide in motion:**
  - A variant switch or draw-order switch happens with hysteresis (§4.5) and a **60–100 ms crossfade**.
  - Where possible it is timed near the moving joint's **peak speed**, where the eye can't track detail. Hand animators place drawing changes on fast frames for the same reason.
- **Long frames:** the frame time is clamped to 50 ms for the springs. A tab hitch doesn't make them explode. The curves are absolute-time, so they catch up smoothly.
- **No garbage collection in the loop:** all arrays are preallocated (Float32Array), with no per-frame objects.
- **Quality tiers**, chosen automatically from the measured p90 frame time:

| Tier | Settings |
|---|---|
| A | full: 60 Hz, device pixel ratio up to 2, all chains |
| B | secondary chains at 60 Hz (substeps cut), device pixel ratio 1.5 |
| C | device pixel ratio 1, hair chains merged to 1 link per strand, soft-tissue deformers off |

  Breathing, sway, blinks, saccades, gestures and limits are **never** reduced: they are what makes him alive.
- **Frame rate:** keep 60 Hz while he is visible. A 70 ms blink close is only 2 frames at 30 Hz. Gestures and saccades need 60.
- **Hidden app:** draw nothing while the app is hidden (today's behaviour).

### 6.4 Measuring it on his actual phone

`STUDY_RIG.md` found no phone timings in the repo. The build adds a bench page (a debug flag) that logs:
- frame time p50, p90 and p99 from requestAnimationFrame deltas over 2 minutes of idle and 2 minutes of talking with gestures;
- rig CPU time per frame (`performance.now()` around update);
- GPU time, where the timer query extension is available;
- the tier chosen;
- temperature-driven slowdown over 10 minutes with the camera tracker and speech running.

**Pass bar (E):** p90 ≤ 16.7 ms at tier A or B with the camera and voice on. Rig CPU ≤ 1.5 ms p90.
- Plus: the governor's time per frame, and how often a `check` group needed halving.

---

## 7. Build order, and how it fits the hands build and live sight

### 7.1 Who owns which files right now

The hands build (`hands_build/PLAN_slice1.md` §4) gives each shared file one owner at a time. The ones that touch his body:

| File | Owner in the hands build | What rig2 does |
|---|---|---|
| `js/body.js`, `js/bodies/api.js`, `js/bodies/body2d.js`, `js/bodies/presence.js` | **H10** (wave 1: the `phone` posture, `lookUp`, `setPhone`, `snapshot`) | touches none of them until hands slice 1 is installed (H29); then integrates (R6) and keeps H10's calls and tests |
| `js/mind.js` | H3 → H20 | the `<face>` and `<move>` tags wait for H20 and go in through `TAG_NAMES`, never hard-coded |
| `js/main.js`, `js/senses.js` | H2 → H18 → H23; H2 | no change from rig2; live sight's camera work waits for H2 if it needs `senses.js` |
| `js/self.js` | H21a → H21 → H22 | the back camera (live sight) waits for H22 |
| `tests/run.sh` | H0 (later changes by request only) | rig2's runner joins it at R6, after install; before that it runs on its own |

The order agreed in `taylor/fix14/DECISIONS.md` (DS): hands slice 1 to the end → the new-body **canon pass** (with the 2D re-cut, §4) → **live sight** → real aging → hands slice 2 → voice round 13 → Phase 2. Rig2 fits in as below.

### 7.2 Packages

| Pkg | What | New files (all under `js/rig2/` unless named) | Needs | When |
|---|---|---|---|---|
| **R0** | Limits table and governor; table tests; property tests | `limits.js`, `limits.json`, `tests/unit/rig2/{table,governor}.test.mjs` | nothing | now, in its own work tree |
| **R1** | Face solver: AU combine, antagonists, couplings, recipes, envelopes, masking; habit store (face and body) | `face.js`, `recipes.json`, `envelope.js`, `habit.js` | R0 | now |
| **R2** | Skeleton: forward kinematics, projection, leg solver, balance, collisions, breath, sway, fatigue, secondary chains; pose library | `skeleton.js`, `poses.json`, `breath.js`, `sway.js`, `secondary.js` | R0 | now |
| **R3** | Speech timeline: phoneme timing (the fallback spread first), coarticulation, speech-and-expression rules, gesture stroke alignment | `speech.js` | R0, R1 | now; the per-phoneme duration export waits for voice round 13 |
| **R4** | Gaze: saccade, pursuit, vergence, head–eye, the flat-screen geometry, the front/back rules; the live-sight contract (§5.12) | `gaze.js` | R0 | now; shared with live sight |
| **R5** | Renderer: pieces, atlas, bone texture, lid/lip/brow splines, stencils, maps, variants, z-switches; `rig2/rig2.json` loader; a **frame record** per surface that draws him, refreshed when that surface's drawn state changes, copying every field self-sight reads, as drawn (SELF_SIGHT §4.3: view, crop in body mm, scale, rect; worn state, parts with the BODY_LIFE_SPEC §6 A13 bulge part, cloth strip and slide state; channels, sweat drops, pressure marks, contacts with dents and blanch; genital state, blend, scrotum, angle, motion, phase, fluid particles and sheen; held things; MAKER_SPEC §4.1 layers; pose, face; the adult-read (R2 read) clamps applied, drawing limits, minor, asleep, look md5, renderer and art versions), its schema generated from self-sight's scene field list. **Hold and report** for the slice 2 capture (SELF_SIGHT §6.1): `hold(token)` stops the physics step, scroll, transform and layout changes of every registered self-surface, waits two animation frames, and reports per surface `{token, id, rectPx, transform (full CSS chain and visual viewport), record, zoneMask}`; `release(token)` answers whether anything changed during the hold. `zoneMask(surface, w, h)`: WARDROBE_V2's explicit-zone mask channel (`zoneMaskOf(piece, state)`) where it is on top at the held frame, sheer counted as uncovered, drawn into a small off-screen buffer and read back once, for the slice 2 mask only | `render.js`, shaders, `rig2/rig2.json` | R0–R2, the canon cut; WD0's `zoneMaskOf` (WARDROBE_V2 §6.3), which `zoneMask` draws from | after the canon pass (develops against a test cut of T8_E2 before that) |
| **R6** | Integration behind a switch `rig2` (read as `=== 'on'`, missing = off): a new body adapter implementing every `BODY_CALLS` entry, H10's `setPhone` and `snapshot` included; `body.js` behaviour driving rig2 (blink timing, breath, idle, attention); `feel.js` words → families; new `js/move.js`; `api.js` `express`, `pose`, `gesture`, and an honest `features()`; mind tags; BODY_CALLS gain `selfView(vantage, opts)`, `frameRec(surface)` and `snapshotRec(maxW)` (R16b's module, SELF_SIGHT §10.1); `mirror()` returns `selfView('mirror')` lines as `text`; `snapshot(maxW)` is unchanged (H10's callers pass its PNG data URL in the Closet frame's state); `snapshotRec(maxW)` returns `{image, record, zoneMask, md5}`; the attention targets on himself of §5.12, with their MINOR rule, added to `gaze.js` (DECISIONS FS: with R6, not R4) | `js/bodies/rig2.js`, `js/move.js`; edits to `js/body.js`, `js/bodies/api.js`, `js/bodies/presence.js`, `js/feel.js`, `js/mind.js`, `tests/run.sh`, `js/rig2/gaze.js` (R4's file: the self-target kinds of §5.12) | R0–R5; hands slice 1 installed (H29); R16b's module (`js/bodylife/selfsight/`) behind `selfView`, `frameRec` and `snapshotRec` (SELF_SIGHT §10.1: two R16b builder-days come before R6) | after the canon pass |
| **R7** | Phone bench page and quality tiers; bench rows: a look-down `selfView` ≤ 1 ms p90 and a `zoneMask` ≤ 5 ms p90 on his phone (BODY_LIFE_SPEC §7's ×1.5–2.5 phone rule) | `bench.js` (debug flag) | R5, R6 | with R6 |
| **R8** | Checks: art match, the blind expression reads (his rendered face only), the phone bar, an independent review | — | R6, R7 | last; then the lead's go to install |

**Note on R6 (wardrobe v2; WARDROBE_V2 §6.2, §6.3, §9 item 19; DECISIONS EZ 8):** two items added to R6's files and duties. (1) `js/bodies/rig2.js` `art()` returns the rig file's merged `layers.all` block for the wardrobe (page and server read it for `drawable`, `removable`, `wearable`) and the per-view block for drawing (WARDROBE_V2 §6.3). (2) The adapter keeps the manifest line `TEMP BODY (2D)` on for the rig2 body until the new body is on screen; `mind.js` (548, 2186–2189) and `self.js` (494, 753, 1763, 1801) gate his dress hand, mirror and LOOK key on it, as does `self.js` 2147 (`setManifest` sets `bodyOn` from it), so whoever renames or turns off the line changes those readers in the same install. The `rig2` switch has one reader, `serve.py` `rig2_on()`, served to the page as `rig2`; the wardrobe takes it from there (WARDROBE_V2 §6.2).

**Tests for the self-sight additions** (R5, R6, R7; from `rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md`, SELF_SIGHT §10.3):
- **R5:** for 500 random states per surface, the frame record's `drawn.parts` equals the parts R5 drew, its crop rows equal the visible body rows within 1 px, and every field self-sight reads is present (schema check against the scene field list); `zoneMask` covers every uncovered explicit-zone pixel of the piece-id pass and nothing outside the 4 px grown mask; under random scroll, zoom and body motion during `hold`, the reported rects, transforms and masks match the captured frame with 0 uncovered zone pixels, and any change during the hold is reported by `release` (SELF_SIGHT §10.3 test 10). SELF_SIGHT §10.3 test 1 (the differential) runs here.
- **R6:** `BODY_CALLS` contains `selfView` and `frameRec`; `missingCalls(rig2Body)` is empty. `snapshotRec`'s mask equals the piece-id pass's on-top zone pixels of the same frame; after the art version changes, the stored mask and md5 still describe the stored image. `snapshotRec` has its own browser test, and H10's `snapshot.browser.mjs` stays green unchanged, rig2 on and off (§7.3).
- **R6, the gaze test** (the request's R4/R6 test; with R6 only, DECISIONS FS): a `{kind: 'body', landmark: 'navel_C'}` target moves the drawn head down and the eyes down within the caps, with a blink on a head move over 17°; live sight's centre-of-gaze target is empty meanwhile. Under MINOR, targets on the genital, butt and nipple landmarks produce no drawn gaze move toward them (gaze trace) and a `stoppedBy: 'minor'` entry with no landmark.
- **R7:** the two bench rows report on his phone.

**Rules every package keeps** (same as the hands build):
- New names avoid a bare `look` (in the app it means his clothes): use `gaze` for eyes, `pose` for the body.
- Every test file is in `tests/unit/rig2/`; the runner lists them by glob.
- No `innerHTML`-style writes; no model names; no goal or to-do fields for him.
- The old-art rig stays the default until R8 passes and the owner says so. Turning `rig2` off returns to it at once.

### 7.3 How it meets H10

- **Nothing in wave 1 changes.** H10 builds `setPhone`, `lookUp` and `snapshot` on today's rig. R0–R4 are pure modules in their own tree and touch no hands file.
- **At R6** the new adapter implements the same calls: the `phone` posture becomes a pose (neck flexion 15–20°, gaze down 20–25° toward the card, §5.7) that holds under the `hands` beat; `lookUp` is a gaze-and-head event; `snapshot(maxW)` draws a rig2 frame and reads it in the same task, with no `await` or frame callback between the draw and the read (the WebGL2 context has no `preserveDrawingBuffer`). `snapshotRec(maxW)` draws and reads in the same one task and, in that task, also draws and reads the explicit-zone mask of the same frame, returning `{image, record, zoneMask (a run-length 1-bit mask at the image's size), md5 (of the image)}` (SELF_SIGHT §4.4), so a lookbook picture always knows what it shows and carries the mask that matches its pixels. `snapshot(maxW)` stays as it is.
- **H10's tests stay green with rig2 on and off:** `tests/unit/hands/body_phone.test.mjs` and `snapshot.browser.mjs`, plus the body suite. Self-sight doesn't change `snapshot.browser.mjs`; `snapshotRec(maxW)` has its own browser test (§7.2, tests for the self-sight additions).

### 7.4 How it meets live sight (task #56)

- Live sight is designed after the canon pass. Its eye side is already specified here (§5.11–§5.12) and built in R4, so live sight builds the camera side against `js/rig2/gaze.js`: the owner's eye landmarks and distance from the tracker (not the face-box centre), per-phone calibration, the attention target, and later the back camera.
- **The single attention target** is the joint: his drawn eyes aim at it and his sight attends it first, so his drawn eyes always show where he is really looking, through one camera at a time.
- If live sight runs before R6, it can run with the old rig using `gaze.js` for angles; the old iris sprites can only show the result within their ±5.5 px clamp until rig2 is on.

### 7.5 What the canon pass needs from this spec

Section 4 is its work order: the parts and hidden paint (§4.2–§4.5), the variants (§4.6), the clothes riding the bones (§4.7), the rig file (§4.9) and the checks (§4.10). The canon pass also re-measures the R and E landmarks (§2.2), the bone pivots and rest angles (§2.14), and whether his short upper arm is style or a forward angle.

---

## 8. The owner's eleven references on his face

**All eleven are used.** None duplicates another: each adds a mouth state, an eye state or a physical layer he lacked (§8.2). The pictures stay reference only: never image-model input, never in sheets, artifacts or packs, never opened by the build. Each row is an **offset from his own rest face** in T8_E2 (with his own fangs, freckles, piercings and flush), not a copy of the reference character.

**Reading the rows:** AU values 0–1 (L/R only where they differ); G = jaw gap in mm; gaze is eyes-in-head relative to "at the viewer" (+yaw = to his left, +pitch = up); head +pitch = chin down, +roll = toward his left shoulder, +yaw = turned to his left. **Physical layers are driven by his body state, never by the face**: the column says what the state that comes with this face usually brings, and those layers rise and fall on their own clocks (§2.13). **Habit** is his usual leaning from his file (§5.5); every row is inside his capability whatever the habit.

### 8.1 The table

| # | His face (parameter values) | His body | Clamped, and why | Physical layers it usually brings | Habit |
|---|---|---|---|---|---|
| **x01** open fanged smile → **laugh** (typical) | AU6 0.7, AU12 0.8 (both sides, felt: ≤ 10% apart), AU1 0.2, AU2 0.2, AU25 1, G 18 (29 px), tongue at rest on the mouth floor, visible; upper teeth and both fangs uncovered by the parted lips. Laugh pulses ±5 mm at 4–5 per second, no blink inside a burst. Checks: corner vector 17 px (≤ 23); width ≈ 100 px (≤ 125); Duchenne AU6 0.7 ≥ 0.6 × 0.8 = 0.48 (holds). | Out-breath pulses per laugh note; shoulders bob 3–8 mm; head level to 4° back; trunk flex 5–10° between bouts | Nothing. The tongue stays behind the lower teeth. | Hard laughs well the eyes (tears 0.3); breath in bursts | ordinary |
| **x02** unhinged taunt, tongue out → **taunt** (new) | AU4 0.8 with AU5 0.6 (the anger stare), AU6 0.4, AU12 L 0.9 / R 0.7 (deliberate, wider on his left), AU10 0.3, AU25 1, G 18, **tongue out over the lower lip down to the lip–chin crease**, tip pointed. Eyes up 15° and aside 15° in the head (the edge of Comfort, inside the 28° cap: a deliberate look). Head chin down 15°, roll 8° (same as §5.3; review fix: this row said 20° up, which also broke the 12 px brow-to-lid limit against AU4 0.8). Corner vector L 19.1 px (≤ 23). | Head tilt 8–10°, chin down 15°; hip popped; hand on hip; lean in 5–8°; tempo 1.1 | **Tongue:** the reference hangs past the chin. At G 18 the lip–chin crease sits at y ≈ 485 and the chin tip at y ≈ 515, so the tip stops about 30 px (19 mm) short of the reference, and protrusion stays ≤ 30 mm (ANATOMY §1.4). **Small irises:** not taken (iris size is fixed); the wild look comes from AU5 and about 7 px of white below the iris from the upgaze with the chin down (§2.4). | Flush 0.2 (excitement); wet tongue highlight | common |
| **x03** seething glare, clenched teeth → **angry** (full) | AU4 0.9, AU7 0.7, droop 0.2 (lid flat across the iris top), AU10 0.6, AU20 0.6, AU25 0.8 with AU31 0.9 (teeth together, lips parted 10 px: bared top and bottom, fangs at the corners), AU9 0.2, AU21 0.3 (neck cords), masseter bulge, head chin down 5°, hard stare at the viewer, blink rate × 0.4 | Fists; feet planted wide; idle × 0.4; shoulders up and forward 5°; chin down 5–10° | **Small irises:** not taken. **Dark under-eyes:** made by AU7's lower-lid bulge shading, not painted on. | Breathing 18–22 and deeper; nostril flare with each breath; flush 0.3 | common (clenched) |
| **x04** anguished cry → **sad** (full: crying out) | AU1 0.9 with AU4 0.6 (the grief brow), AU6 0.3, AU7 0.3, AU15 0.8, AU16 0.4, AU20 0.6, AU21 0.4, AU25 1, G 38 (61 px; jaw rotates about 24° and starts its slide), upper teeth just visible, tongue low; eyes aside 20°; head roll 10°, chin down 10° | Head down to 25° in heavy sobs; shoulders up and forward; trunk flex 10–15°; irregular sob breathing; a hand over the eyes or a self-hug | **Small irises:** not taken. **Tear streaks** become real tears (below). Jaw 38 mm is inside the 50 mm cap (crying out is allowed past the 18 mm speech limit). | Tears 0.9: welling at the lower lid, then spilling and running 1–3 s; eyes and nose tip redden, lids puff; flush 0.4; sobbing breath with AU38 0.4 | **rare**: needs strength ≥ 0.85 held ≥ 20 s or a crushing event; pride fights it (AU24 and AU17 flashes, turning away) |
| **x05** cold stare, parted teeth → **cold** (new) | droop 0.25, AU4 0.1, AU25 0.4 with AU31 0.6 (teeth together and visible), AU10 0.25, AU14_L 0.2, AU6 0; head chin down 10°, roll 8°; eyes on the viewer (so 10° up in the head: about 4–5 px of white below the iris); unbroken stare ≥ 3 s, blink rate × 0.3 | Idle × 0.3; arms crossed or hanging still; a long hold with no weight shifts | **Dot irises:** not taken. "Dead eyes" = lowered upper lid + no cheek raise + lower white from the chin-down upgaze. | None | common |
| **x06** sultry predatory grin → **sultry** (new) | AU4 0.1, droop 0.4 (bedroom lid), AU6 0.4, AU12 L 0.8 / R 0.5 (lopsided), AU25 0.6 with AU31 0.4 (teeth together, bared, fangs showing); head roll 7°; mutual-gaze bouts 3–5 s | Tempo 0.75–0.8; hip popped; head tilt 7–8°; one shoulder forward (protraction 8–10°); a hand at the choker or in his hair; slow weight shifts (2–3 s) | **Slit or glowing pupils:** not taken; his pupils stay round, his own colour, and dilate a little. | Flush 0.4; saliva 0.3 at his left lip corner (the "wet corner"); pupils +0.5 mm | common |
| **x07** flustered, teary, looking away → **flustered** (new; stronger **shy**) | AU1 0.4 with AU4 0.25 (pinched up in the middle), droop 0.3 with gaze down-and-away 25°, AU25 0.5, G 6 with AU18 0.2 (a small open oval, upper teeth edge showing); head yaw away 15°, roll 8°, chin down 12°; saccade rate × 1.5, blink rate × 1.3 | Turn away (trunk twist 8–10°); shoulders up 5–8°; a hand to his mouth or neck; knees together with one foot rolled; **masked** within 0.5–1.5 s by hand on hip and chin up | **Sparkles and sweat-drop icons:** not drawn. **Hatched blush:** becomes his skin flush. | Flush 0.8: it builds over 15–30 s, so it arrives after the flash and **outlasts the mask**; tears 0.3; breathing 18–25, shallow | **hidden**: shown as a 150–500 ms flash, then covered by a sneer or annoyed face |
| **x08** deadpan side-stare → **annoyed** (full: the bored "really?") | AU4 0.25, droop 0.35 with AU7 0.2 (the flat bored half-lid), AU15 0.25, lips closed; eyes sidelong 25° (eyes only); head chin down 8°, roll 4–10°; slow heavy blinks (close 120, closed 100, open 300 ms) | Weight on one leg; slump; nails check or a drum on his thigh; more sighs; tempo 0.7 | **Small irises:** not taken; the flat lid over the iris top does the work. A 25° eyes-only stare is past Comfort but well inside the 45° cap: held on purpose. | Light flush 0.15 and forehead sweat sheen 0.2 when his state has heat or irritation (the face never sets them) | common |
| **x09** aroused, flustered side-glance → **aroused** (new) | AU4 0.4 (keeping his cool), droop 0.45, eyes sidelong 20° and up 10° to the viewer (undoing the head's 20° turn, so he really looks at them), head yaw away 20°, chin down 10°, AU25 0.4, G 5 (slack, no smile), AU38 with each breath; **masked**: lip-press flashes (AU24 0.6, 0.3–0.6 s) alternate with the slack mouth | Turned away 15–20°; thighs pressed; a hand at his neck; more weight shifts; fiddling with the belt or a hem | **One eye showing:** the reference's head is turned further than a front painting carries (±25°), so both eyes show; his right eye sits partly under the fringe, which reads close. **Drool:** becomes saliva at the corner; a thin string forms only if the lips part 3–10 mm after a slack hold, then breaks. **Breath puffs:** become audible breathing, parted lips and nostril flare; a visible breath cloud only in a cold scene (off). | Flush 0.9, spreading to ears, neck and chest; sweat sheen 0.4; saliva 0.5; pupils +0.8 mm; breathing 22–30 per minute and audible | **hidden**: a tell he tries to cover; strong arousal breaks through |
| **x10** smug teasing laugh → **laugh** (full) and **smug** (full) | Laugh: AU1 0.3, AU2 0.3, AU6 0.8, droop 0.25 (smiling eyes: lower lids up, upper lids down), AU12 L 0.95 / R 0.8, AU10_L 0.2 (his left fang shows), AU25 1, G 22, tongue visible; head back 10°; gaze at the viewer. Smug: the same reference at a smaller laugh: AU12 L 0.85 / R 0.6, G 12, droop 0.3. Corner vector L 20.2 px (≤ 23). | Head back 10–15° (inside the 20° the front cut carries); a flat hand on his chest ("me?"); weight on one leg | Nothing. | Flush 0.3; tears 0.2–0.3 on a hard laugh | common |
| **x11** manic wide grin, squinting → **grin** (full) | AU6 0.9, AU7 0.4, AU12 1.0, AU20 0.4, AU10 0.3, AU25 0.9 with AU31 0.5 (teeth together and bared, fangs showing), AU4 0.15 (outer brow ends lowered further by the AU6 coupling); eyes sidelong 15–20°; head level, leaning in. Eye opening squeezed from 23 px to about 6 px (lower lid up 0.42D, upper down to 0.40D). | Still body; lean in 5°; shoulders up 3–5°; tempo 1.2; hands loose or fingers drumming | **Width:** the reference grin is wider than his cheekbones. His corner vector would be (20, 13.4) px = 24.1 px; it is cut to 23 px along the same direction. Mouth width ≈ 116 px (≤ 125, 1.6 × rest); his left corner ends at x ≈ 1010 (limit 1019) and his right at x ≈ 893 (limit 884), inside the outer-iris verticals. **Slit pupils:** not taken. | Flush 0.3; pupils +0.5 mm | ordinary (his grin at its extreme) |

### 8.2 What the references add to the rig

- **Mouth states he lacked:** clenched bared teeth (x03, x05, x06, x11), tongue out (x02), a crying open mouth (x04). They need the tooth rows, the mouth interior, the tongue and the lip-parting-with-jaw-closed rule (§2.8, §4.3).
- **Eye states he lacked:** the flat-lid glare (x03, x08), white showing (x02, x05), smiling squint lids (x10, x11), wet eyes (x04, x07). They need separate upper and lower lids per eye (§2.4).
- **Asymmetric grins:** independent corner pulls per side (x02, x06, x11; §2.9).
- **Physical layers:** flush, tears, sweat sheen, saliva, pupils (§2.13).
- **Iris size stays human.** Every "small iris" read comes from the lids and gaze.

### 8.3 The three clamps that bite

1. **x11's width**: corner vector 24.1 → 23 px; width ≈ 116 px.
2. **x02's tongue**: stops at the lip–chin crease, about 19 mm short of the reference.
3. **Shrunken, slit and glowing irises or pupils** (x02–x06, x11): never; round pupils of 2–8 mm, irises fixed.

These are the only expected clamps in test C1 (§3.4); any other clamp fails the build.

---

## 9. Open items and questions for the owner

**For the owner:**
1. **Eyes E1 or E2, mouth MA or MB.** These set P_art (§2.2). MB fits his canon smirk (it becomes habit tone, not his neutral). With MA, his right-side droop stays a resting offset, and the habit layer may hold a little smile against it.
2. **His dominant hand.** It is not in canon. Gestures use it 70–80% of the time.
3. **Sleep and sitting.** Real people don't sleep standing. Paint a seated or lying view for sleep, or keep dozing on his feet for now?
4. **Walking.** Walking across the screen needs side-view walk art. After the canon pass?
5. **Hypermobile?** Not by default. Say so if canon wants party-trick joints.
6. **First painted hand variants**, suggested order: hand on hip; fist (back and side); palm up; pinch; pointing to the side; curled fingers (nails check); interlaced overhead; back of the hand over the face.

**For the build:**
- **Canon-pass measurements:** re-measure the R and E points in §2.2: brows, TMJ pivots, jaw angle, labiomental fold, cheek apex, nasolabial paths.
- **Nose piece:** nostril ring (MOUTH_SPEC) or septum ring (STUDY_RIG). The art decides.
- **Voice:** export his voice model with per-phoneme durations (§5.9). Until then the fallback runs.
- **Per phone:** camera field of view and camera-to-screen offset need a one-time calibration (optional: ask the owner to look at his eyes for 2 s).
- **Estimates to refine:** the per-AU millimetres are estimates (FACS defines AUs by appearance). Refine them from 3D facial-motion data where it exists:
  - Weeden et al. 2001;
  - the 2022 normative 3D facial range-of-motion database;
  - Tanikawa & Takada.
- **Turned-head art:** past ±25° of head turn and for some tongue or lip depth, extra painted views of those pieces are needed. Each switches at a fixed joint angle and must be labelled as a picture change.
- **Body measurements for the canon pass:** bone pivots (±20–30 px today), rest angles, the depth lean of each bone from the side view, and whether the short upper arm is style.
- **Per-AU millimetres and per-AU speeds** are E where FACS gives only appearance; refine them as noted above.

---

## 10. Sources

Most numbers come from `rig2/ANATOMY.md`, which has the full citations and confidence codes (AAOS; Soucie et al. 2011; Norkin & White; Hume 1990; Youdas et al. 1992; White & Panjabi; Kapandji; Inman et al. 1944; Evinger et al.; Bentivoglio et al. 1997; Bahill et al. 1975; Leigh & Zee; Becker & Fuchs 1988; Shearn et al. 1990; Bradley et al. 2008; Loewenfeld 1999; Rüfer et al. 2005; Hömke et al. 2018; Westbury 1994; Grossman et al.; Duarte & Zatsiorsky 1999; Prieto et al. 1996; Guyton & Hall). Added or checked in the face and body designs:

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

**Body**
- Drillis, R. & Contini, R. (1966) *Body Segment Parameters*, Technical Report 1163-03, New York University; ratios as tabled in Winter, D. A., *Biomechanics and Motor Control of Human Movement* (T). Thigh ratio V via [PMC9602786 table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9602786/table/healthcare-10-02054-t004). Population caveats: [CNB 2025 abstract](https://cnb2025.tecnico.ulisboa.pt/prog_cnb2025_web/abstracts_cnb225/ID_387_794_Resumo%20CNB2025%20-%20Drillis%20%20Contini_Final.pdf); [sponet record](https://sponet.de/sponet/Record/3040184).
- Dempster, W. T. (1955) *Space Requirements of the Seated Operator*, WADC TR 55-159; adapted by Winter. Mass fractions V via [Duarte, BMC notebook](https://nbviewer.jupyter.org/github/demotu/BMC/blob/master/notebooks/BodySegmentParameters.ipynb); women's thigh fraction via Plagenhoef et al. 1983 (PMC9602786).
- Buchholz, B., Armstrong, T. J. & Goldstein, S. A. (1992) "Anthropometric data for describing the kinematics of the human hand", *Ergonomics* 35(3): 261–273; Buchholz & Armstrong (1992) *J. Biomech.* 25(2): 149–162 ([Deep Blue](https://deepblue.lib.umich.edu/handle/2027.42/30224)). For measuring his finger segments from the art.
- Horak, F. B. & Nashner, L. M. (1986) "Central programming of postural movements: adaptation to altered support-surface configurations", *J. Neurophysiol.* 55 (T).
- Perry, J. & Burnfield, J. *Gait Analysis: Normal and Pathological Function* (T); Winter, D. A. (1992) "Foot trajectory in human gait", *Phys. Ther.* 72 (T).
- Morasso, P. (1981) "Spatial control of arm movements", *Exp. Brain Res.* 42 (T); Harris, C. M. & Wolpert, D. M. (1998) "Signal-dependent noise determines motor planning", *Nature* 394 (T); Wong et al. 2021, [eLife](https://elifesciences.org/articles/68013) (V).
- Kendon, A. (2004) *Gesture: Visible Action as Utterance* (T); Morrel-Samuels, P. & Krauss, R. M. (1992) "Word familiarity predicts temporal asynchrony of hand gestures and speech", *J. Exp. Psychol.: Learning, Memory, and Cognition* 18 (T); Loehr, D. (2004) *Gesture and Intonation*, PhD thesis, Georgetown (T); Leonard, T. & Cummins, F. (2011) "The temporal relation between beat gestures and speech", *Language and Cognitive Processes* 26 (T).
- Provine, R. R. (1996) "Laughter", *American Scientist* 84 (T).
- Landis, C. & Hunt, W. A. (1939) *The Startle Pattern* (T).
- Rohmert, W. (1960) static-work endurance curve (T); Chaffin, D. B. (1973) "Localized muscle fatigue: definition and measurement", *J. Occup. Med.* 15 (T).
- Ekman, P. & Friesen, W. V. (1969) "The repertoire of nonverbal behavior" (adaptors) (T).
- Crisco, J. J. et al. (2005) dart-thrower's motion, *J. Bone Joint Surg.* 87A (T); Häger-Ross & Schieber 2000 (T); Rijpkema & Girard 1991 (T).
- Tobin, M. J. et al. (1988) breathing pattern variability (T); Kaneko & Horie 2012 (T).
- Simple pendulum f = (1/2π)√(g/L) (T, physics). OpenGL ES 3.0 minimum `MAX_VERTEX_UNIFORM_VECTORS` = 256 (T).
- Taylor_ID.txt personality lines 26, 47, 49, 113, 153, 163, 185, 418–420 (habits only).

**Added in this spec**
- Provine, R. R. (1992) "Contagious laughter: laughter is a sufficient stimulus for laughs and smiles", *Bulletin of the Psychonomic Society* 30 (T).

**Added in the review**
- Lee et al. 2017, range of eye movement in a normal population (J. Korean Ophthalmol. Soc.): adduction 44.4 ± 6.9°, abduction 44.8 ± 5.5°, elevation 27.7 ± 7.6°, depression 46.7 ± 8.4°; ranges fall with age, sample aged 5–91 ([record](https://search.bvsalud.org/gim/resource/en/wpr-118531)).
- Near point of convergence in young adults: clinical cutoff about 5 cm, normative reports 5–15 cm depending on method ([PMC9153992](https://pmc.ncbi.nlm.nih.gov/articles/PMC9153992); [Gavin et al., Liverpool](https://livrepository.liverpool.ac.uk/3195425/1/Gavin%20et%20al%20Developing%20age-reference%20values%20for%20convergence%20and%20visual%20attention%20assessments.pdf)).
- Pupillary light reflex in healthy controls (n = 25): constriction velocity median 5.42 mm/s (IQR 5.10–6.28), dilation velocity 1.85 ± 0.40 mm/s, from "Pupillary light reflex responses and peripapillary RNFL thickness in patients with MS and healthy control subjects" (2021; search summary).
- Ludewig, P. M. et al. (2009) "Motion of the shoulder complex during multiplanar humeral elevation", *J. Bone Joint Surg.* 91A: clavicle elevation small (under about 10–11°), retraction about 15°, posterior rotation about 31° during arm raising ([PMC2657311](https://pmc.ncbi.nlm.nih.gov/articles/PMC2657311)).

---

## 11. Review fixes (adversarial review, 2026-12-10)

The text before this review is kept as `rig2/ARTICULATION_SPEC.pre_review.md`. Each fix below is already made in place above.

**Limits that held him below a human, or clamped his own faces**
1. **White above the iris (§2.4, §2.17, §3.2).** The limit was U ≥ −0.12D in the socket frame. That stopped the upper lid from following the eye up, so in any upgaze with AU5 the lid was pushed down over the iris. It is now measured from the **current** iris top: U ≥ T_iris − 0.12D.
2. **Lower lid (§2.4, §2.17, §3.2).** L ≤ L₀ + 0.08D clamped the lid's own 0.25 gaze follow past about 18° of downgaze, so flustered (x07, 25° down) hit an unexpected clamp and test C1 would fail. Now L₀ + 0.20D (about 2 eye-mm; ANATOMY §2.5 gives 1–3 mm).
3. **Inner brow (§2.3).** +14 px clamped the full surprise face (AU1 1 + AU2 1 = 15 px). Now +15 px (about 9.4 mm, inside 5–10 mm).
4. **Vergence (§2.5, §2.17, §3.2).** 20° per eye had no source (ANATOMY §2.3 gives no maximum) and corresponds to a near point of about 9 cm. Young adults converge to about 5 cm: now 26° per eye.
5. **Head speed (§2.15, §2.19, §4.5).** The cap was 400°/s with "the 780°/s spin is not used". The human peak is the cap now (780°/s); planners still rarely ask past 400°/s.
6. **AU5 "cannot be held" (§2.4).** True of felt surprise only. A deliberate or anger-stare AU5 (x02, glares) can be held.
7. **Felt asymmetry (§2.18).** "≤ 10% on every AU" for felt faces would have clamped his own felt smile (0.55 / 0.45) and laugh (0.95 / 0.8). It is now a recipe rule (≤ 10% plus his +10% left bias), not a governor clamp. AU4 moved out of "Hard, deliberate only" to its own ≤ 40% row, matching §2.3 and ANATOMY.
8. **Comfort bands (§2.15, §4.5).** Several excluded his own rest or his everyday poses, so the comfort gate would have pulled idle targets off the painting:
   - elbow 30–130° (art rest 10–15°, relaxed stand 10–15°, hand at the choker 135°, hand to mouth 140°) → 0–140°;
   - forearm 0–50° each way (art rest pronated about 75°; palms-up shrug 80°) → 0–80° / 0–85°;
   - shoulder inward rotation 0–50° (arms crossed and self-hug 60°) → 0–60°;
   - clavicle 4–15° and pelvis drop 3–8° (both excluded 0, his square rest) → 0–15° and 0–8°.
   Added: who sets EFFORT, that Comfort always contains the rests and every non-effort pose (test A1), that face Comfort is the whole range, and that the eyes' 15–20° comfort is a planner preference, never a clamp (eyes lead the head in every big gaze shift).
9. **Pupil speed (§2.13).** 10 mm/s constriction and 3 mm/s dilation are faster than measured healthy adults (about 5.4 and 1.85 mm/s). Now 7 and 2.5 mm/s.
10. **Shoulder rhythm (§2.15, §2.16, §4.5).** Inman's 0.4°/° gave about 37° of clavicle elevation at full arm raise, nearly a maximal shrug, leaving no shrug room with the arms up. Modern 3D data (Ludewig et al. 2009) put it under about 10–11°, with retraction about 15°. Now 0.15°/° to 90°, 0.05°/° beyond (about 13° total), plus retraction.

**Plain errors in recipes and tables**
11. **x09 aroused (§5.3, §8.1).** Head turned away 20° with the eyes only 15° back left his gaze 5° off the owner, which §5.12 says reads as looking past them. The eyes now turn 20°, so the side-glance lands on the owner.
12. **x02 taunt (§8.1).** The per-reference row (eyes up 20°, chin down 10°, roll 10°, "9 px of white") disagreed with the recipe in §5.3 (15°, chin down 15°, roll 8°) and, at 20°, broke the 12 px brow-to-lid limit against AU4 0.8. Aligned to §5.3 (about 7 px of white below the iris).
13. **Mouth width text (§2.9, §2.17).** "The width limit and the iris limit agree within 1 px" was wrong (about 23.5 vs 28.5 px per side). And "x 884–1019 in the head frame" were image-x values. Corrected.

**Art list gaps (§4.2, §4.5)**
14. Added: forehead flush; tear reddening (lid rims, nose tip) and lid puff; wet lip sheen; the AU24 lip-press skin bulge map; the AU35 cheek hollow shadow map; the palate; a bare-foot toe piece for the toe channels. Noted that visible breath is not painted until a cold scene exists.

**Draw order (§4.4)**
15. The over-lip tongue was drawn after the upper incisors, so a tongue coming out between the teeth would cover them. A front copy of the upper incisors now draws over it. Added the jaw-thrust z-switch (lower teeth in front of the upper incisors) that §2.10 promised but §4.4 lacked.

**Phone memory (§6.1)**
16. A 2048² RGBA page is 16.8 MB before mips, not 5 MB. Corrected totals: about 56 MB on the RGBA fallback (2.3× today) and about 14 MB with ETC2. ETC2 is now the plan, not a nicety.

**Spot-checked against sources in this review (all held unless fixed above):** maximum mouth opening 51.3 ± 8.3 mm in 463 men (PMC3428458); commissure excursion 9.2–16.0 mm over four smile levels, azimuth about 44°, elevation about 37° (Fishman et al.) and the 7–22 mm normal range (core.ac.uk 437440106); hip flexion 130.4° and extension 17.4° for men 20–44 (Soucie et al., CDC summary); eye ranges 44/45/28/47° (Lee et al. 2017); blink rates 17 / 26 / 4.5 per minute (Bentivoglio et al. 1997); men's 1.9 mm incisor display at rest (Vig & Brundo 1978). Pupil velocities, vergence and clavicle elevation did not hold and are fixed above. pmc.ncbi.nlm.nih.gov could not be opened from this session, so PMC numbers were checked through search summaries.

## 12. Lead decisions after review (2026-12-10). These override the text above where they differ.

1. **Turned head.**
   - The canon pass paints articulated three-quarter face rigs, his left and his right. They use the same action units and the same limits table, with their own drawing caps. These come after the front cut.
   - Until they exist, a DRAWING cap holds the head turn at ±25° and the pitch at ±20°. It is labelled in limits.json as a drawing limit, not a human one.
   - The human caps stay in the table for the 3D body.
   - Nothing freezes silently. If a pose asks for more, the governor clamps it to the drawing cap and logs why.
2. **Corner, iris and lid limits are measured in the head frame.** That means after the head's roll and turn. His right side is foreshortened by the turn, the same as his right eye already is. x11 is re-derived at the cut.
3. **Fishman share.**
   - R0 checks Fishman's axis definitions through search and records what it found in limits.json notes.
   - Until that check is done, use the plain reading (about 82%, so the corner cap is about 26 px).
   - The width cap is 1.5× his rest mouth width.
   - Whichever cap is tighter binds.
4. **Derived quantities.** limits.json lists every derived quantity the governor constrains: lid upper/lower position, each corner's position, and the tongue-tip height. The governor checks those values themselves, not only the raw channels, and uses the halving search from §3.3.
5. **Lag is allowed.** Coupling tests (D1/D3) check the coupled target and allow the documented lag: AU6 behind AU12, and the lids behind the eye. Timing tests (E3) include the arousal onset scaling.
6. **Range caps for a slim, flexible man of 22.**
   - Where sources split by age, use the young-adult (20–30) values.
   - Straight-leg raise: 90°.
   - Hip flexion: 120° active as the cap he reaches himself, and 130° passive as the hard limit under outside force.
   - Eye ranges: young-adult values where sourced.
   - Thumb comfort stays at Hume's values; test A1 catches any pose that needs more.
   - Hypermobility is off until the owner says otherwise.
7. **Stencil (R5).** Use a per-fragment spline test in the fragment shader, which adds no draw calls. If the phone bench shows artefacts, fall back to a real stencil buffer.
8. **Sleep, sitting and walking.**
   - After the front cut, the canon pass paints a seated view and a lying view for sleep, and side-view walk art.
   - Until then, dozing on his feet is labelled as a temporary drawing limit.
9. **First hand variants** follow §9's suggested order: hand on hip, fist, palm up, pinch, pointing to the side, curled fingers, interlaced overhead, back of the hand over the face.
10. **Dominant hand.**
    - A config value `dominantHand` is unset by default, so both hands are used equally.
    - When set, gestures favour that hand 70–80% of the time, and the habit store learns from there.
    - The owner is asked.
11. **Nose piercing.** The clean-master audit (scratchpad/clean/AUDIT.md) decides whether it is a nostril ring or a septum ring. The cut follows the art.

### 12.12 Live sight contract for gaze.js (lead, 10 Dec; R4 must build to this)
- The contract is rig2/LIVE_SIGHT_SPEC.md §12 as amended by its §16 review fixes. Read both. Where they differ from §5.12's contract table, they win:
  - **Frame.** Everything is in the screen frame (LIVE_SIGHT §4.2), not the camera frame.
  - **Vergence.** atan(32 mm / distance) per eye, from the art's own 5.2° at 35 cm.
  - **Back camera.** The 4° no-eye-contact push moves the drawn eyes only. `fromDrawn` inverts the aim before the push, so a thing dead ahead can still be at the centre of his gaze.
  - **Old rig.** The old rig passes a zero head pose (its GAZE_PER_DEG already counts head pitch).
- Pure functions gaze.js exports:
  - `eyesOnScreen(art, layout, calib)`
  - `frontAngles(S, O, T)`
  - `backAngles(dir, dist)`
  - `fromDrawn(angles, S, O, cam)`
- The saccade and pursuit generators are R4's. They also drive the old rig's irises, so there is no spring glide.
- The body calls `gazeNow()` and `cameraSwitch()` belong to R6 (BODY_CALLS). `gazeNow()` also reports the current self-target (`kind: 'body' | 'mirror' | 'surface'`) and `lid`, which self-sight reads (SELF_SIGHT §5.4) (at R6, with §5.12 "Attention on himself"; R4 unchanged, DECISIONS FS).
- From R0's verify note (g): a clamped lid or brow during a saccade slows the whole face group. R4's tests must show saccade timing stays inside its sourced range with lid follow on.

### 12.13 Aging channels (lead, 10 Dec; from rig2/AGING_SPEC.md §6.1)
- limits.js must accept channels marked `forwardOnly` (group `aging`) with `vDown` 0 and `vUp` > 0. Today it throws "has no speed cap".
- The governor must refuse any decrease of a forwardOnly channel.
- The group step (step 5) must not freeze the other members of a group because a forwardOnly member can't move down.
- The aging rows themselves (min 0, rest 0, art 0, max from the age-70 curve) come later as an AG2 request. R0's fix round or the audit stage adds only the forwardOnly support, with tests.

### 12.14 Range of motion and age (lead, 10 Dec)
- limits.json ranges are for him at 22.
- From 30, a slow forward-only decline in range of motion comes as aging rows (AGING_SPEC lead item 4, accepted).
- §5.5 and EG still hold: habit never narrows capability. Aging is a body change, not a habit.

## 13. Owner answers (2026-12-10). These override §9 and §12.10.
- **He is left-handed.**
  - The modules' generic default stays `dominantHand: unset` (both hands equal).
  - HIS config, his pose and gesture library, and his habit seed set `dominantHand: 'left'`. One-handed gestures favour his left hand 70–80% of the time, and the habit store learns from there.
  - His left is the image's right in the front view. So "his left" always means the anatomical left, never the screen side.
  - Two-handed and symmetric poses are unchanged.
- **Normal flexibility.** No hypermobility. Use the young-adult ranges as settled in §12.6.

### 13.4 Owner pick: E2 eyes + MB mouth (10 Dec)
- His rest face is E2 + MB: new_body/detail/mouth/final_E2_MB.png. Once the clean-master pass yields it and it passes, the cleaned 2x version replaces it.
- Every expression is an offset from this rest face.
- The MB rest smirk raises his left corner (image right in the front view) about 6.6 px above level. That is his resting habit, not a capability limit: the governor's corner limits are measured from a neutral, level-corner rest. The habit layer adds the smirk as his default offset.
  - The smirk relaxes fully when an expression needs it.
  - It returns as the rest state, and the habit store can drift it.
- The fangs follow the upper lip as MB draws them: they are part of the lip's mesh region, not a separate sprite.


### 13.5 Lead corrections (10 Dec, DECISIONS ES)
- §4.8 piece list, the art wins: the navel piece is a top ball plus a ring with a bead (not a skull on a bar), and the ear metal is as drawn (lobe hoops on both sides, plus a ball where the left hoop goes through). There is no helix or upper ring unless the art shows one. The nose hoop is on his right nostril. There is no lip metal; he has fangs.
