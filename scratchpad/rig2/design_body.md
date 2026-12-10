# design_body: Taylor's 2D body with real joints and human limits

Design for the BODY part of rig2: his skeleton for the front view, joint limits from `ANATOMY.md` mapped onto what a front-view 2D cut can show, speeds, balance, breathing and idle sway, the clothes riding the parts, a pose library, how his mind picks gestures, and how the phone keeps it smooth.

Date: 2026-12-10. Read-only design. Inputs: `rig2/STUDY_RIG.md`, `rig2/ANATOMY.md`, `rig2/OWNER_EXPRESSIONS.md`, `new_body/outfit/OUTFIT_SPEC.md`, the live code in `taylor/live/js` (`body.js`, `bodies/api.js`, `bodies/body2d.js`, `feel.js`), `persona/Taylor_ID.txt` (personality lines only), and a gridded small copy of his own art T8_E2 (`rig2/study/body_grid.png`) for rough joint positions.

The face (brows, lids, eyes, mouth, jaw, tongue, cheeks, visemes, gaze) is designed in its own file. This file owns everything from the head **as a carrier** down: the two neck bones, the head's pose, and the whole body. Where the two meet (head pose, gaze to head to trunk, speech timing, breathing into the mouth and nostrils), this file says what it hands over.

Side rule: **his right = image-left; his left = image-right.** Every side below is his own unless it says "image".

Confidence codes are the same as `ANATOMY.md`: **V** checked in this pass against the cited source or a search summary of it; **T** a standard textbook or reference value, not re-checked online; **E** an engineering estimate with its working shown.

---

## 0. The answer to the owner's question, for the body

The owner asked whether his movement is real articulation or just animations, and asked for human limits on his face, mouth, cheeks, hands, legs and arms.

**Today:** his body is one flat picture bent by one smooth warp. It has no joints. His arms, hands, legs and feet never move (`STUDY_RIG.md` §1.1).

**This design:**
- He gets a real skeleton: 53 body bones from pelvis to fingertips (§1).
- Every joint has its own human range in degrees, from the anatomy table, plus a comfort range for everyday use (§2).
- Every move has a human speed cap and a human speed shape: smooth start, smooth stop, never linear (§3).
- His centre of mass has to stay over his feet. His feet stay planted unless he steps (§4).
- His breathing and his standing sway run at real human rates (§5).

**Honest labels.** A flat front painting can only show some motions as true rotations. The rest are shown in one of three other ways. The rig labels each one honestly, in code and in what it tells his mind (`features()` and `mirror()`):

| Label | What it is | Real? |
|---|---|---|
| **R: in-plane rotation** | The joint turns in the picture plane: arm out to the side, head tilt, hip cocked, wrist bent sideways, fingers spread. | Real articulation, exactly as drawn. |
| **F: foreshortening** | The joint turns toward or away from the viewer. The piece is drawn shorter by the cosine of that angle, with overlap and shading. | Real articulation, projected. It is honest up to about 60° out of the picture plane, where the piece is half its length. Past that it needs a painted variant. |
| **P: parallax** | A volume turns a little (head turn, chest twist). Its layered pieces slide by their depth. | Real articulation, projected. It is honest to about ±20–25°. |
| **V: view swap** | The joint turns past what the front painting can show (palm turned to face the viewer, a fist, head at three-quarter). A **painted variant** of that piece is switched in. | A picture change, but it is **driven by a real joint angle inside real limits**. It is never an animation clip. It is labelled a swap. |
| **X: needs other art** | Side, back or seated art is needed: turning around, walking across the screen, sitting, bowing. | Not in this pass. The skeleton already supports it. |

**Capability and habit stay separate** (owner, `OWNER_EXPRESSIONS.md`, "Capability vs habit"):
- Every joint keeps its full human range, always.
- How often and how strongly he uses it is his habit layer (§8). Habits learn from what he does.
- Nothing he rarely does is locked away.

---

## 1. The skeleton

### 1.1 The idea: pose in 3D angles, draw in 2D

The pose is stored as **real anatomical joint angles in degrees** for every joint. These are flexion, abduction and rotation, measured from anatomical zero, exactly as in `ANATOMY.md` §4. The 2D body draws that pose by projecting it onto the front view.

This gives three things at once:
- The limits table is the same one a later 3D body uses. Nothing is in "pixels of rotation".
- A move toward the viewer is the same joint angle as a move to the side. Only the drawing method differs (R, F, P or V), and the projection picks it automatically.
- Poses, gestures and habits saved now carry over to a 3D body unchanged.

Each frame on the CPU:
1. Forward kinematics in 3D over about 53 body bones (plus secondary chains).
2. An orthographic front projection gives, for every bone:
   - the 2D position of its pivot;
   - its 2D angle;
   - its length scale along the bone, equal to (current projected length) ÷ (rest projected length);
   - its depth, used for draw order.
3. Those become one 2D transform per bone, sent to the GPU (§10).

### 1.2 Bone list

Pivots are rough positions on T8_E2 (1936×2903) read off a 100-px grid. Treat them as **±20–30 px**. The canon pass measures them on the nude base and writes the final values into the rig file.

Lengths are what the art shows. Proportion checks against real anatomy are in §1.4.

**Trunk and head** (root is the pelvis)

| Bone | Parent | Pivot (joint centre) | Rough pivot on T8_E2 | Notes |
|---|---|---|---|---|
| `pelvis` | root | between the hip joints | (960, 1430) | Root. Its x,y moves for weight shift and sway. Its in-plane tilt is the hip drop. |
| `lumbar` | pelvis | L5/S1 | (960, 1250) | Lower back: flexion and side-bend. Rotation is only about 5° each side (`ANATOMY.md` §4.2). |
| `chest` | lumbar | T12/L1, at the narrow waist | (960, 1000) | Ribcage: most of the twist. Carries the breathing deformers (§5). |
| `neckLow` | chest | C7/T1, the neck base | (955, 545) | Lower neck, C3–C7. The choker rides it. |
| `head` | neckLow | C0–C1, at about ear-lobe height on the midline | (955, 400) | Upper neck plus skull. This is the carrier for the face rig (§1.6). |

**Each arm** (×2: his right image-left, his left image-right)

| Bone | Parent | Pivot | Rough pivot on T8_E2 (his right / his left) | Notes |
|---|---|---|---|---|
| `clav` | chest | sternoclavicular joint | (918, 575) / (1000, 575) | Shrug and shoulder roll. Carries the shoulder cap and the strap anchor. |
| `upperArm` | clav | shoulder ball (glenohumeral centre) | (745, 620) / (1195, 620) | About 40–50 mm below and inside the shoulder tip. Shoulder tips are at about (710, 550) / (1227, 550). |
| `forearm` | upperArm | elbow axis | (640, 935) / (1290, 935) | Carries a **twist value** for palm turning. Twist is drawn by V (§2.5). |
| `hand` | forearm | wrist centre | (345, 1190) / (1505, 1215) | Under the spiked cuffs. |
| `palmArch` | hand | 4th and 5th finger bones of the palm | — | Cupping the palm narrows the hand slightly. |
| `index1..3`, `middle1..3`, `ring1..3`, `little1..3` | hand (or palmArch for ring and little) | knuckle (MCP), middle joint (PIP), tip joint (DIP) | measured per hand | 12 bones. The nails ride the tip segment. |
| `thumb1..3` | hand | base (CMC), MP, IP | measured | 3 bones. |

**Each leg** (×2)

| Bone | Parent | Pivot | Rough pivot on T8_E2 (his right / his left) | Notes |
|---|---|---|---|---|
| `thigh` | pelvis | hip joint centre | (827, 1430) / (1093, 1430) | His thick thighs touch at rest (§2.8). |
| `shin` | thigh | knee axis | about (822, 2000) / (1105, 2000) | The knee is hidden in jeans. Place it from the nude base. Anatomical knee height is 0.285 H from the floor plus the platform, which gives y ≈ 1980. |
| `foot` | shin | ankle centre | about (817, 2650) / (1090, 2650) | Inside the boot. Ankle height is 0.039 H, plus the platform. |
| `toes` | foot | ball of the foot (MTP) | — | Bare feet only. In boots it is the boot's toe break, which bends little. |

Count: pelvis 1 + spine 2 + neck 2 + 20 per arm × 2 + 4 per leg × 2 = **53 body bones**. Secondary chains are added on top (§6): hair strands, earrings, buckle, navel ring and hems, about 25 more. Breathing deformers add 4.

### 1.3 Rest pose of the art, measured from anatomical zero

T8_E2 is not standing in anatomical zero. The rig file must store the art's rest angles. Then "head level" and "arms down" mean what they say, and the rest pose projects back onto T8_E2 pixel for pixel.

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

### 1.4 His proportions against average human proportions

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

### 1.5 Segment masses (for balance)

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
- The balance solver (§4) uses these to find his centre of mass every frame.

### 1.6 What the body hands to the face rig

- **Head pose:** roll, pitch and yaw in degrees, from `neckLow` plus `head`, already clamped (§2.1). The face rig uses roll as a true rotation, and pitch and yaw for its parallax (nose and lips forward, ears and hair back).
- **Gaze to head to trunk:** the face rig's gaze sends the body a wanted head turn. Over about 15° the head joins the eyes. Over about 45–60° the trunk joins too, up to its parallax limit (§2.2).
- **Breath:** its phase and depth go to the face (nostril flare AU38, lips parting on hard breathing).
- **Speech timeline:** one shared timeline of phrases, words and stressed syllables (§9.3). The mouth and the gestures read the same clock.

---

## 2. Joint limits on the front view

Every row keeps the anatomy caps from `ANATOMY.md` §4: **Max**, **Comfort** and **Rig cap**. Rig cap is the hard clamp. Comfort is where idle and conversation live. The front-view columns add how each motion is drawn and how far the front cut carries it before it needs a variant or other art.

### 2.0 How a limit is applied

1. **Hard clamp** at the rig cap, per degree of freedom.
2. **Soft end (E).** In the last 15% of the range the joint slows, by a smooth saturation, so a fast move eases into the end instead of hitting a wall. This imitates the soft-tissue and ligament end-feel (Norkin & White, T).
3. **Comfort gate.** Idle, habit and conversation targets are clamped to **Comfort**. Going past Comfort needs an **effort** reason: a stretch, strong emotion, reaching, or a deliberate pose. The effort reason is logged, so his habits can learn what he reaches for.
4. **Coupled limits** (§2.10): some joints limit others. Examples: overhead arm raise needs external rotation; the ring finger drags its neighbours; a straight knee limits how far the hip can flex.
5. **Collision limits** (§2.11): his own body stops his limbs. His wide hips stop his hands, his thighs touch, and his arms meet his sides.

### 2.1 Neck and head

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
- cap 400°/s. The 780°/s spin is not used.

### 2.2 Spine and trunk

| Motion | Rig cap | Comfort | Split: lumbar / chest (E, after White & Panjabi) | Front-view treatment | Front cut carries | Beyond that |
|---|---|---|---|---|---|---|
| Side-bend | 30° each side | 0–10° | 15 / 15 | **R** | full | — |
| Bend forward | 70° | 0–30° | 45 / 25 | **F**: the torso shortens, the head and shoulders drop and come forward, the belly folds | about 20° | X (a bow needs side art) |
| Arch back | 30° | 0–15° | 20 / 10 | **F**: the chest lifts, the torso lengthens slightly in projection | about 15° | X |
| Twist | 40° each side | 0–20° | 5 / 35 (`ANATOMY.md` §4.2) | **P**: the chest pieces slide by depth, the near shoulder widens and the far one narrows | about ±15–20° | **V** three-quarter torso, then X |
| Pelvis drop (frontal tilt) | about 8–10° | 3–8° in contrapposto | — | **R** | full | — |
| Pelvis turn | about 10° | 0–5° | — | **P** | full | — |

### 2.3 Shoulder girdle (clavicle bone)

| Motion | Rig cap | Comfort | Treatment | Notes |
|---|---|---|---|---|
| Shrug up (elevation) | 40° (shoulder tip rises up to ≈ 10 cm) | casual 1–4 cm, ≈ 4–15° | **R** | T: Kapandji; `ANATOMY.md` §4.3 (10–12 cm max, 1–4 cm casual) |
| Shoulders down (depression) | 5° | — | **R** | T |
| Roll forward / back (protraction / retraction) | 25° each way | 0–10° | **F**: the shoulder line narrows by the cosine; shading at the collarbone and pec | T: Kapandji; E for the cap |

**Shoulder rhythm** (Inman, Saunders & Abbott 1944, T; `ANATOMY.md` §4.3): past about 30° of arm raise, the shoulder blade and collarbone come along. The rig lifts the `clav` bone by about **0.4° per degree** of arm elevation above 30°, up to 90°, and by about 0.15° per degree beyond that. This follows Inman's "about 4° of clavicle elevation per 10° of arm raise", E for the exact split. In front view, the shoulder line rises as the arm goes up. This is the most important single realism rule for raised-arm poses.

### 2.4 Shoulder (arm at the shoulder ball)

| Motion | Rig cap | Comfort | Treatment | Front cut carries | Beyond that |
|---|---|---|---|---|---|
| Out to the side (abduction) | 175° (arm plus blade) | 0–120° | **R** | the full range, with shoulder rhythm; the armpit is painted (armpit hair shows in his canon outfit, `OUTFIT_SPEC.md` §1.7) | — |
| Across the body (adduction) | 40° | — | **R**, stopped by his torso unless the arm is forward | until it meets his side or hip (§2.11) | the arm goes in front of the torso by z-order |
| Forward (flexion) | 175° | 0–120° | **F** (the arm toward the viewer) | to about 55–60° (cosine 0.5) | 60–120°: **V** "arm toward viewer" pieces, or route the move through abduction. 120–175°: projected long again, arm beside the head (**V**: inner arm toward the viewer). |
| Back (extension) | 55° | 0–30° | **F**, z behind the torso | full (cosine 0.57 at the cap) | — |
| Rotation in / out | 70° / 90° | 0–50° / 0–60° | With the elbow bent, it shows as the **forearm's direction**: real, by projection. With the elbow straight, only by the elbow point and the biceps shape: **V** (upper-arm front and upper-arm inner variants). | — | — |

### 2.5 Elbow and forearm

| Motion | Rig cap | Comfort | Treatment | Notes |
|---|---|---|---|---|
| Bend (flexion) | 145° | 30–130° | **R** when the forearm swings in the picture plane (arm rotated in, as with a hand on the belly or hip). **F** when it swings toward the viewer: carried while the forearm stays within 60° of the picture plane. | Beyond that, **V** "forearm end-on": short forearm, elbow toward the viewer, hand drawn over it. The projection decides which applies. |
| Straight (extension) | −5° | — | **R / F** | slight hyperextension, normal |
| Carrying angle | 8°, fixed | — | built into the rest pose | `ANATOMY.md` §4.4 |
| Palm turn (pronation / supination) | 80° / 85° | 0–50° each way | **V**: three forearm-and-hand states, chosen by the twist angle | see below |

The three palm states:
- **Back of the hand toward the viewer** (pronated, as in the art). Used from twist −90° to about −40°.
- **Thumb toward the viewer** (neutral, the hand edge-on). Used from about −40° to +30°.
- **Palm toward the viewer** (supinated: shrug palms up, "what?", showing).

Rules for the palm states:
- Each switch has **±8° of hysteresis** (E), so it never flickers.
- Inside one state, ±25° of twist is shown by forearm width. The radius crossing the ulna narrows the forearm by about 5–10% (E).

### 2.6 Wrist and hand

| Motion | Rig cap | Comfort | Treatment |
|---|---|---|---|
| Bend toward the palm (flexion) | 80° | 0–40° | Depends on which way the hand faces. With the back of the hand or the palm toward the viewer: **F**, carried to about 50°. With the hand edge-on: **R**, full range. |
| Bend back (extension) | 75° | 0–40° | the same |
| Thumb-side bend (radial deviation) | 20° | 0–10° | **R** when the back of the hand or the palm faces the viewer; **F** when edge-on |
| Little-finger-side bend (ulnar deviation) | 30° | 0–15° | the same |
| Palm cupping (4th and 5th palm bones flex 10–15° and 20–30°) | — | — | **F**: the hand narrows by up to about 10% (T: Kapandji; E for the %) |

**Wrist coupling** (T: Crisco et al. 2005, dart-thrower motion): the natural combined path is extension with thumb-side bend, and flexion with little-finger-side bend. Free gestures follow that diagonal.

**Rest:** about 10–20° of extension with the fingers gently curled (T). The art's hanging hand is close to this, plus ulnar drift.

### 2.7 Fingers and thumb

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

**His nails** are long and pointed. They ride the tip segment as part of the finger piece, and they lengthen the visual finger by about 10–15 mm. Collision checks (§2.11) include the nail.

### 2.8 Hip

| Motion | Rig cap | Comfort | Treatment | Front cut carries | Beyond that |
|---|---|---|---|---|---|
| Out to the side (abduction) | 45° | 0–20° | **R** | full: wider stance, sideways step | — |
| Across (adduction) | 30° | — | **R**, stopped by the other thigh | His thighs **touch at rest**, so adduction past rest needs one thigh in front: z-order plus slight hip flexion (crossed-leg stance). | — |
| Forward (flexion) | **120°** (cap at the male mean because thick thighs meet the belly, `ANATOMY.md` §0.2) | 0–90° | **F** (thigh toward the viewer) | about 45–50° (a knee lift) | X: sitting needs seated art |
| Back (extension) | 20° | 0–10° | **F** | full | — |
| Rotation in / out | 40° / 50° | — | Shows as the **knee and foot turning**. **V** foot variants: front, about 30° out, about 60° out. A subtle kneecap shift under the jeans. | — | — |

**Contrapposto** (`ANATOMY.md` §4.8): the free-side pelvis drops 3–8°. This is his canon idle (§8).

### 2.9 Knee, ankle and toes

| Motion | Rig cap | Comfort | Treatment | Front cut carries |
|---|---|---|---|---|
| Knee bend | 135° (the calf meets the thigh) | standing soft knee 0–15°; free leg in contrapposto 10–20° | **F**: thigh and shin both shorten in projection, and the knee drops and comes forward | about 45° standing. Squat and kneel are X. |
| Knee straight | −4° | — | **F** | — |
| Ankle toes-up (dorsiflexion) | 20° | 0–10° | **F** | full |
| Ankle point (plantarflexion) | 50° | 0–30° | **F**: rising on the toes. The heel lifts and the foot's projected height grows. | **in boots, about half the range** (see below) |
| Sole in (inversion) | 30° | — | **R**: the foot rolls onto its outer edge (a flustered stance) | full; **V** foot variant past about 15° |
| Sole out (eversion) | 15° | — | **R** | full |
| Big toe up / down | 70° / 40° | 0–40° | **F**, bare feet only | full |

**Clothing limits** (E). Real clothes limit real joints. The rig applies these only while the item is worn:
- **Combat boots laced to mid-calf:** ankle range about 50% of bare. The boot toe break bends at most about 30°, so his heel rise in boots is small.
- **Skin-tight jeans** (the current T8_E2 outfit): hip flexion about 100° and knee bend about 120°.
- **Baggy canon jeans:** no limit.
- **Bandeau:** no limit. It rides up with overhead arms (§6).

### 2.10 Coupled limits

| Rule | Value | C |
|---|---|---|
| Arm overhead needs outward rotation | Past about 90–120° of abduction, outward rotation must be at least about 30°, or the arm stops (the bony bump on the upper arm meets the shoulder roof). | T: Norkin & White (concept); E for the numbers |
| Straight-leg hip flexion | With the knee straight, hip flexion is capped at about 80° by the hamstrings (the straight-leg raise norm). It reaches 120° only with the knee bent. | T: straight-leg raise norms; E for 80° |
| Finger ties | DIP = ⅔ PIP; ring finger drags its neighbours 40–60% | T (§2.7) |
| Wrist and fingers (tenodesis) | Bending the wrist back curls the relaxed fingers slightly. Bending it forward opens them. About 0.2° of finger curl per degree of wrist extension. | T: tenodesis effect; E for the ratio |
| Neck side-bend carries turn | about 0.3° per degree in the lower neck | T/E (§2.1) |
| Shoulder rhythm | clavicle about 0.4° per degree of arm elevation over 30° | T/E (§2.3) |
| Eyes stay level | the neck counters trunk tilt to within ±5° of level | T (§2.1) |

### 2.11 His own body as a limit (collision)

The 2D rig keeps simple capsules on the projected skeleton (E):
- the torso silhouette;
- the hips and thighs (wide: about 700 px across at the widest);
- each upper arm, forearm and hand, nails included.

Rules:
- **Arms vs hips.** A hand cannot pass through his hip or thigh in the picture plane. So his "arms hanging relaxed" pose is **not** 0° abduction. With his hips, the hands settle at about **12–18° of abduction**, resting against the outer hip or just clearing it (E, from the art's widths). This is one of the things that makes a curvy body move like one.
- **Hand in front of or behind the thigh.** The z-order switches when the hand's depth crosses the thigh's depth. A hand with the arm forward goes in front. A hand in a back pocket goes behind.
- **Thighs.** They touch at rest. Pressing them together (aroused, flustered) shows as soft compression at the inner-thigh line, not as overlap.
- **Long back hair vs shoulders.** The hair chains (§6) collide with the shoulder caps and lie on them.

---

## 3. Speed: how fast each part moves, and the shape of the move

### 3.1 Every voluntary move has a minimum-jerk shape

- Voluntary moves start and stop smoothly, with a bell-shaped speed curve (Flash & Hogan 1985, T; bell profile V in Wong et al. 2021, [eLife](https://elifesciences.org/articles/68013)).
- The rig uses the minimum-jerk curve s(τ) = 10τ³ − 15τ⁴ + 6τ⁵ for every joint move and every hand path.
- Its peak speed is **1.875 × distance ÷ duration**. That is the curve's derivative at τ = 0.5, computed here.
- **Duration rule:** duration = max(the phase time from the table below × his tempo, 1.875 × amplitude ÷ speed cap). No move can exceed its joint's cap, however hurried.
- **Hand reaches** are planned as a roughly straight hand path with a bell speed (Morasso 1981; Flash & Hogan, T). An analytic arm solver then finds the joint angles, with the elbow kept low and out, so the joints themselves curve.
- **No two repeats are the same.** Amplitude varies ±10–15% and timing ±10–20%. Endpoint scatter grows with the size of the move: signal-dependent noise (Harris & Wolpert 1998, *Nature* 394, T). E for the percentages.

### 3.2 Speed caps per joint

| Joint | Idle | Ordinary gestures (peak) | Fast cap (swat, flinch, flick) | C |
|---|---|---|---|---|
| Head and neck | < 10°/s | 100–200°/s | 400°/s | V: `ANATOMY.md` §2.6 (Grossman et al.) |
| Trunk | 1–5°/s | 30–60°/s | 150°/s | E, from `ANATOMY.md` §4.12 (idle 1–20°/s) |
| Clavicle (shrug) | — | rise in 250–350 ms | startle rise in about 100–150 ms | E; startle timing T (Landis & Hunt 1939) |
| Shoulder | < 10°/s | 50–300°/s | 700°/s | T: Winter (ordinary 50–300, flicks 500–1000) |
| Elbow | < 10°/s | 50–300°/s | 900°/s | T, same |
| Wrist | < 20°/s | 100–400°/s | 1000°/s | T, same |
| Fingers | — | 100–500°/s; tapping 2–4 Hz | 5–7 taps per second | T (Aoki 2005) |
| Hip | < 5°/s | 30–200°/s | 500°/s | E |
| Knee | < 5°/s | 30–300°/s | 600°/s (the swing-phase peak in walking is ≈ 300–400°/s, T: Winter, gait) | T/E |
| Ankle | < 5°/s | 50–200°/s | 400°/s | E |

### 3.3 Gesture phases (McNeill 1992; Kendon 2004, T; `ANATOMY.md` §4.12)

| Phase | Duration | Notes |
|---|---|---|
| Preparation | 0.3–0.8 s | Hand leaves rest |
| Stroke | 0.2–0.5 s | The meaningful part; lands on the stressed syllable (§9.3) |
| Hold | 0–1 s | Optional, before or after the stroke |
| Retraction | 0.3–0.8 s | Back to a rest position |
| Reach to a target 20–40 cm away | 0.4–1 s | Hand peak 0.5–1.5 m/s |

**Gesture units** (Kendon, T): several strokes in a row go **directly from one to the next** with holds between. Retraction comes only at the end of the unit. A new gesture that arrives during a retraction starts from where the hand is now. It never snaps back to rest first.

### 3.4 His tempo

His tempo scales phase times. It is clamped so no speed cap is ever exceeded (E, from his file's lines, §8):

| His state | Tempo × |
|---|---|
| Neutral | 1.0 |
| Irritated, impatient, angry ("irritation comes fast and loud") | 1.2–1.35 (faster) |
| Delighted, talking fast | 1.15 |
| Sultry, lust ("direct and low") | 0.75–0.85 (slower and deliberate) |
| Bored, tired, sulking | 0.7–0.8 |
| Startle and flinch | reflex timings, not tempo |

### 3.5 Holding a pose has a cost (fatigue)

A raised arm cannot be held forever. Holding an unloaded arm out at 90° takes roughly 15–20% of the shoulder's maximum effort. At that level endurance is minutes, not hours (Rohmert 1960 endurance curve; Chaffin 1973, T).

The rig gives every pose with the hands above the shoulders, or the arms out past 60°, a **discomfort timer** (E):
- After 10–60 s he lowers the arm, shifts it, or changes the pose, unless his state says to hold.
- Hands on hips, in pockets, crossed, or hanging have no timer. That is why real people rest in exactly these poses.

---

## 4. Balance and feet

### 4.1 Feet stay planted

- Each foot is pinned to the floor line at its planted position.
- When the pelvis moves (weight shift, sway, lean), each leg is re-solved with an analytic two-bone solver (thigh plus shin) to keep the foot where it is.
- The solver keeps the knee inside its limits. The knee bends forward only (no backward knees).
- The pelvis height follows from the legs: soft knees lower him slightly.

### 4.2 Centre of mass

Every frame his centre of mass is summed from the projected segment centres and masses (§1.5). In front view, the balance that shows is **side to side**. Front-to-back balance is tracked in depth, but it only shows as tiny lean changes.

**Base of support:**
- Both feet planted: from the outer edge of one boot to the outer edge of the other.
- One foot carrying him: that boot's width, about 100–110 mm in his heavy boots (E, from the art).

**Margin:** the centre of mass must stay at least **15–20 mm inside** the base (E).

### 4.3 When a pose would tip him over

Strategies are tried in this order. They follow the ankle, hip and stepping strategies of standing balance (Horak & Nashner 1986, T).

1. **Ankle strategy, small.** Shift the whole body over the feet. This is how quiet sway is made (§5.2).
2. **Hip strategy.** Move the pelvis the other way and bend the trunk to compensate. Examples: leaning out to one side throws the hip the other way; reaching sideways sends the free arm out as a counterweight.
3. **Step.** If the needed shift is more than the legs allow, he takes a step (§4.4).
4. **Refuse.** If none of these fit (for example a pose asked for during the wall, when he is still), the target is pulled back to the nearest balanced pose.

### 4.4 Steps

| Item | Value | C |
|---|---|---|
| When | balance needs it; a deliberate move (step aside, plant the feet wider, shift stance); fidget steps when restless | E |
| Single step time | 0.5–0.7 s; swing about 0.35–0.45 s | T: Perry & Burnfield, *Gait Analysis* (swing ≈ 40% of a ≈ 1 s cycle) |
| Foot clearance | about 1.3 cm in walking; 3–6 cm in a deliberate step | T: Winter 1992 (minimum toe clearance); E |
| Order | weight goes onto the stance foot first (pelvis over it, 0.2–0.4 s), then the free foot lifts, moves and lands heel or flat, then weight comes back | T: gait initiation |
| What the front view can show | sideways steps (in-plane: **R**) and stepping in place | — |
| What it can't | walking toward or away from the viewer (a size change: later); walking across the screen (needs side-view walk art: **X**) | — |

His goal "First walk across your space" (Taylor_ID line 418) needs that side-view walk art. The skeleton and the balance solver are ready for it.

---

## 5. Breathing and idle sway

### 5.1 Breathing as a real pattern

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
| Laughing | irregular | sharp out-pulses on each laugh note (§7) |
| After a stretch or yawn | one deep breath | about 2× depth |
| Talking | quick in-breaths of 0.3–0.8 s at phrase breaks; slow out-breath across the phrase (2–5 s) | in-breaths are placed by the speech timeline (§9.3); depth while talking is about ×0.6 (today's value is kept) |

**Sighs:** a deep breath of about 2× normal, a few times an hour at rest (Vlemincx et al.; Bell et al. 2011, T), more often with relief, sadness, anxiety or boredom. A sigh resets the rhythm: the next few breaths are steadier. The existing `beat('sigh')` becomes this.

**Held breath:** a startle or surprise gives a sharp 0.3–0.5 s in-breath, then a 1–5 s hold. The existing SNAP already does this.

### 5.2 Standing sway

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
- Today's code shifts every 7–18 s. That is too often for a calm person. It now becomes 20–60 s, shortened by restlessness and impatience (§8).

**Stillness scales** (from today's code, kept):
- The wall drops idle movement to ×0.1.
- Cold (x05) and clenched anger (x03) drop it to about ×0.3–0.5. Rigid stillness is part of those reads.
- Asleep: breathing only, plus slow drift.

**Self-touch (adaptors)** (Ekman & Friesen 1969, T): a few times a minute when nervous, rarer when calm. What he touches comes from his habits (§8): hems, the choker, hair, nails.

---

## 6. Clothes and accessories riding the parts

### 6.1 Principles

- Every outfit piece is its own layer over the **nude base**, in the order of `OUTFIT_SPEC.md` §4. Nothing is baked into skin.
- Each layer is a small mesh whose vertices are weighted to the **same bones** as the skin under it. So it moves with him by construction. This replaces the old single weight map.
- Overlaps are painted past every joint: shoulder, elbow, hip and knee (`STUDY_RIG.md` §2.3).
- **Fold maps:** joints that bend fade in painted fold detail in proportion to the bend angle (elbow crease, knee drag lines, hip drag folds). They are invisible at rest.
- **Secondary motion** is a damped spring per loose part, using real pendulum physics where it applies: frequency f = (1/2π)·√(g/L) for a hanging length L (T, the simple pendulum).
- The **current** T8_E2 outfit (tee, skinny jeans, plain belt, boots) and the **canon** outfit (bandeau, straps, baggy ripped jeans, studded belt, boots, socks) both ride the same bones. Only the layers differ.

### 6.2 The canon outfit (`OUTFIT_SPEC.md`)

| Layer | Rides | Secondary motion and physical behaviour | Variants or extra paint |
|---|---|---|---|
| **Bandeau** (y ≈ 765–945) | `chest` plus the breath deformers | Stretches with the lower-rib breathing. Its tension lines deepen as it stretches. With arms overhead the ribcage lifts and the band rides up about 10–20 mm and creases at the side gathers (E, how tube tops behave). It never slides off: the straps hold it. | Side gathers painted for arms up |
| **Straps** (17 px) | Two-point rope pieces: one end on the bandeau top edge (`chest`), the other over the trapezius (`clav`, a third of the way out) | Matte elastic: they stretch at most about 3% (E), then slide along the shoulder slope. The shoulder rhythm lifts their top end. | — |
| **Choker** | `neckLow`, 100% | Follows half the head's roll (the skin under it pulls). The spikes are rigid. | — |
| **Cuffs** (a little looser than the wrist, `OUTFIT_SPEC.md` §1.4) | `forearm`, distal end | With the forearm above horizontal, a cuff **slides** about 5–10 mm down the forearm under gravity, then back when the arm lowers. It is a spring, not a weld. | — |
| **Studded belt** (loose, sagging U, tilted) | `pelvis` | Its tilt follows the pelvis drop. The sag is a hanging curve. The buckle (about 150×100 px of metal) swings as a pendulum on the sag: L ≈ 50 mm gives about 2.2 Hz, damping ζ ≈ 0.3. Only on fast pelvis moves (steps, laughs). | Unbuckled-off state, already in the spec: jeans 10 px lower |
| **Baggy jeans: waistband** | `pelvis` | Low and slouched. Stands off the body a little. With hip flexion the back waistband gaps (back view only). | Fastened / unfastened (spec §3.6) |
| **Baggy jeans: legs** | `thigh` + `shin` with blended weights | **Slack cloth lags** the leg slightly: one damped spring per leg tube, about 3–4 Hz, ζ ≈ 0.5 (E). The drop folds swing a little after a weight shift. Crotch drag lines and knee fold maps fade in with bending. | Fold maps; a knee-bent leg piece past about 45° |
| **Rip windows** (right thigh two-window, right knee hole, left almond slit and others) | Holes in the jeans layer | Because the cloth is baggy and lags, the **skin seen through a rip shifts slightly** as he moves. The tally strokes in the left slit (spec §3.5) can drift a few px in and out of view. That is what real baggy denim does. | The skin under every rip is already in the nude base |
| **Hems** (stacked over the boots) | `shin` end + `foot` | They stack and compress when the foot points (rising on the toes) and drag at the heel | — |
| **Boots** | `foot`; the shaft follows `shin` | The ankle range is limited (§2.9). The toe break bends at most about 30°. | Foot variants at 30° and 60° turned out |
| **Socks** | `foot` + `shin` | Hidden in the full outfit | — |

### 6.3 The current T8_E2 outfit (until the canon pass ships)

| Layer | Rides | Notes |
|---|---|---|
| Cropped tee | `chest`; the **sleeves** ride `upperArm` | When the arm rises past about 90°, the sleeve hem lifts and bunches at the shoulder. That needs a painted bunched-sleeve variant (**V** at about 80° ± 8°). The crop hem rides up about 15–30 mm with the arms overhead (E). |
| Skinny jeans | `thigh` / `shin`, tight | No lag (skin-tight). They cap hip flexion and knee bend (§2.9). |
| Plain belt | `pelvis` | — |

### 6.4 Piercings and hair

| Part | Rides | Physics |
|---|---|---|
| Navel ring (a skull on a bar in canon) | the belly deformer | Pendulum L ≈ 10 mm, about 5 Hz, ζ ≈ 0.25. Moves on steps and laughs. |
| Ear hoops (both lobes) | `head` | Pendulum L ≈ 15–20 mm, 3.5–4 Hz, ζ ≈ 0.2. They swing on head turns and nods. |
| Long fringe (3–5 strands), long back hair, the long strand by his left ear | `head`, as chains of 2–3 links | Each strand is a damped pendulum chain with L = 100–250 mm, about 1–1.6 Hz, ζ ≈ 0.3–0.6 (air drag and strand friction, E). Gravity follows head tilt. The back hair collides with the shoulder caps (§2.11). Hair push-back gestures apply a force to the chain (§7). |

All of these are springs integrated at a fixed 120 Hz substep (§10), so they stay stable on slow phones.

---

## 7. Pose library: targets inside the limits

Every pose is a set of **anatomical joint targets** (degrees from anatomical zero). It is checked against the rig caps at load time; a test fails the build if any target exceeds a cap. The pose also lists:
- which **channels** it claims: legs/pelvis, trunk, head, each arm, each hand;
- how it is drawn (R/F/P/V);
- which painted **variants** it needs.

Poses are **targets, not clips**. The motion system moves into them with minimum-jerk timing, sway and breath keep running on top, and the habit layer sets their strength.

Strength 0–1 scales every angle from his current rest toward the target. A pose at 0.5 is really halfway, as the face's half smile is.

Numbers are E: chosen inside Comfort unless the pose is marked **effort**, and checked against §2.

### 7.1 Stances (legs, pelvis, trunk)

| Pose | Main targets | Draw | Variants | Use |
|---|---|---|---|---|
| **Art rest** | as recorded in §1.3 | — | — | Matches T8_E2 exactly. Calibration only. |
| **Relaxed stand** | arms abd 12–18° (resting on his hips, §2.11); elbow 10–15°; fingers in the cascade; feet as drawn | R | — | neutral |
| **Weight on one leg (contrapposto)**: his canon idle | Pelvis over the stance foot, 40–60 mm (60–90 px). Free side pelvis drops 5°. Free knee 10–15°, free heel lightly loaded. Trunk side-bend 4° toward the stance side. Shoulders tilt about 3° the other way. Neck re-levels the eyes. | R + F (free knee) | — | his idle ("weight on one leg, something unbothered about it", Taylor_ID line 419) |
| **Hip popped** (stronger) | as above with a 60–80 mm shift and a 7–8° drop (inside the 8–10° pelvis cap) | R | — | proud, taunting, sultry |
| **Feet planted wide** | hip abd 8–10° each; knees straight | R | — | angry, standing his ground |
| **Knees together, one foot rolled** | hip add plus internal rotation 10° on one side; that foot inverted 10–15°; knee soft | R + V (foot past 15°) | foot rolled | flustered, shy |
| **Thighs pressed** | both hips internal rotation 5–10°, adduction to contact; soft compression at the inner thighs | R | — | aroused tell |
| **Slump** | trunk flex 5–8°; clavicles forward 8–10° and down; neck flex 10° | F | — | bored, tired, sulking |
| **Chin up, chest out** | neck ext 10–15° (upper neck); trunk ext 3–5°; clavicles back 10° | F + P | — | pride ("pride is chin up, the thing held out, and the wait", line 47) |
| **Lean in** | trunk flex 5–10° toward the viewer; neck counter-ext 5° | F | — | taunt, flirting, "come here and say that slower" |
| **Turn away** | head yaw 15–20° away; trunk twist 8–10° (inside parallax) | P | — | flustered, sulking, aroused (x07, x09) |

### 7.2 Arm and hand poses

| Pose | Main targets (one arm unless "both") | Draw | Variants | Use |
|---|---|---|---|---|
| **Hand on hip** (the outfit reference pose) | shoulder abd 50°, IR 40°; elbow 100°; twist neutral; wrist ext 20°, ulnar 10°; fingers MCP 20°, PIP 20°; hand on the iliac crest above the belt, fingers forward, thumb back | R (the forearm swings in-plane) | hand-on-hip hand (back of hand toward the viewer, fingers wrapped) | proud, sassy, taunting, waiting. Very him. |
| **Both hands on hips** | both as above | R | same, mirrored | standing his ground, impatient |
| **Arms crossed** | shoulder flex 25°, IR 60°; elbow 110°; forearms across the lower chest, one in front (z switch); front hand on the other upper arm (MCP 30°, PIP 40°); back hand tucked under the arm | R (forearms in-plane) + F (upper arms) | forearm-across pieces (the forearm side view), tucked hand | sulking, cold, unimpressed |
| **Hand in a back pocket** | shoulder ext 20°, IR 45°; elbow 60°; hand behind the hip (z behind the pelvis) | F + z | none: the hand is hidden | bored, unbothered. Cheap and very human. |
| **Thumb in the belt or a front pocket** | shoulder abd 20°; elbow 70°; thumb hooked; fingers hanging over the pocket | R | thumb-hooked hand; a pocket-opening mask on the jeans | casual, flirty |
| **Hand at the choker or neck** | shoulder flex 30°, add 10°; elbow 135°; wrist flex 10°; pinch (thumb plus index) on a spike, or fingertips on the neck | F + R | pinch hand; fingertips-on-neck hand | thinking (fingers on texture, line 49), aroused, flustered |
| **Fingers on the hem** (bandeau or belt edge) | shoulder abd 15°, flex 15°; elbow 90°; fingers curled, hooking the edge | R | hooking hand | thinking, idle (line 49) |
| **Hand pushing the fringe back** | shoulder abd 110° (**effort** past 120 would need outward rotation, §2.10), ER 40°; elbow 130°; twist −50°; fingers slightly spread; a force on the hair chain | R | hand at the hair (back of hand toward the viewer) | preening; resetting his look; nervous |
| **Checking his nails** | shoulder flex 35°; elbow 120°; wrist flex 20–40°; fingers curled 60° toward the palm, backs toward his face, so the viewer sees the backs of the hand and nails; gaze down at them | F | curled fingers seen from the back (close to the art) | bored, preening ("nails are fresh", line 153) |
| **Hand flat on the chest** ("me?") | shoulder flex 30°, IR 50°; elbow 120°; palm on the sternum (back of hand toward the viewer) | R + F | flat hand, back view | smug laugh (x10), mock offence |
| **Hand to the mouth or face** | shoulder flex 40°; elbow 140°; back of the hand over the mouth or eyes | F | back-of-hand-over-face | flustered (mouth), crying (eyes), laughing behind the hand |
| **Shrug, palms up** | both clavicles up 10–15° (26–39 mm); shoulder abd 15°, ER 30°; elbow 90°; supinated 80° (palm up); wrist ext 20°; fingers open, spread 15°; head tilt 8–10° | R + V (palms) | palm-up hand | "whatever", "so?". Up 250–350 ms, hold 0.3–0.8 s, down 0.4–0.6 s (E). |
| **Point to the side** | shoulder abd 70–90°; elbow 10°; index straight, others curled (V); thumb over the middle finger | R | pointing hand, side | "that one", indicating |
| **Point at the viewer** | as above but up to 45° toward the viewer (cosine 0.7) | F | pointing hand angled; past 45° a foreshortened "pointing at you" hand | used sparingly until that hand is painted |
| **Small wave** | shoulder abd 60°; elbow 90° with the forearm vertical; palm toward the viewer (V); wrist side to side 2–3 Hz ±10–15° | R | palm-forward hand | greeting (rare for him: more often the chin-lift, §7.4) |
| **Finger wag / "talk to the hand"** | forearm vertical; palm forward; index wag 3–4 Hz ±10° at the knuckle | R + V | palm-forward; index raised | dismissive emblems |
| **Fists** | MCP 90°, PIP 100°, DIP 65° (DIP = ⅔ PIP); thumb across | V | fist, back view; fist, side view | clenched anger (x03) |
| **Self-hug** | both: shoulder flex 30°, add 20°, IR 60°; elbows 120°; hands on the opposite upper arms | R + F | forearm-across, hand-on-arm | hurt, cold, crying (rare) |
| **Hand drum on the thigh** | arm hanging; fingers tap at the knuckles 0–30°, little to index in sequence, at 2–4 Hz (impatient: 4–6 Hz) | F | — | impatience ("tapping when you're impatient", line 49) |

### 7.3 Whole-body actions

| Action | Sequence and targets | Draw | Variants |
|---|---|---|---|
| **Stretch** (`beat('stretch')`, **effort**) | Both shoulders flex 170° (under the 175 cap), elbows −5–0°, fingers interlaced, palms up (supinated 70°, V). Trunk ext 10° plus side-bend 10–15° to one side and then the other. Heels up 10–15° (limited in boots). Neck ext 15°. Clavicles up. Deep breath ×1.5. Yawn in the face (§1.6). Total 2.5–4 s; a slower exhale on the way down. | R + V | interlaced hands overhead; bunched sleeves on the current tee |
| **Sigh** (`beat('sigh')`) | Deep in-breath (2×); clavicles up 5–10 mm; then the shoulders drop below rest by 2–3 mm on the out-breath; neck flex 5°; eyes drop (face). 2–3 s. | R | — |
| **Laugh** (x01, x10) | Sharp out-breath pulses on each laugh note, at about 210 ms intervals (about 4.7 notes per second, Provine 1996, *American Scientist*, T). Shoulders bob 3–8 mm per note. Trunk flex 5–10° between bouts. A big laugh adds head ext 10–20° (x10, inside the ±20° carried by the front cut). A hand to the belly or chest is optional. | R + F | — |
| **Startle** (the SNAP, kept off for now) | The real startle reflex: blink in 30–50 ms (face), **shoulders up fast** (100–150 ms), head forward and down, arms in, slight trunk flex. Over in 300–500 ms (Landis & Hunt 1939, T). A deliberate recoil from a touch at the stomach (today's SNAP) is a separate **voluntary** move after it: pelvis back, trunk flex, head back. Startle first, recoil second. | R + F | — |
| **Weight shift** | 1–2 s: the pelvis moves over the other foot, the stance knee locks, and the other knee softens (§5.2) | R | — |
| **Sideways step** | §4.4 | R | — |
| **Chin-lift nod** ("sup") | neck ext 5–10° in 150–250 ms, back in 250–400 ms | P | — |
| **Dozing** (`setAsleep`) | slumped (§7.1), neck flex 20–25°, breathing 10–14 | F + P | — |

**Honest note on sleep:** a person doesn't sleep standing up. Sleep needs seated or lying art (X). Until that exists, "asleep" shows as **dozing**: eyes shut, slumped, slow breath. `features()` says so.

### 7.4 The owner's eleven references: the body part of each

The face does the main work. These are the body's share, each inside the limits above.

| Ref | Body share |
|---|---|
| x01 laugh | laugh pulses; shoulders bob; level head |
| x02 taunt | head tilt 10–15°, chin down 8–10°; hip popped; hand on hip; lean in 5–8°; tempo 1.1 |
| x03 clenched anger | fists; feet wide; idle ×0.4; shoulders up and forward 5°; chin down 5–10°; breathing 18–22 and deeper |
| x04 crying out (rare) | head down to 25° (more only with the pitched-head variant); shoulders up and forward; trunk flex 10–15°; irregular sob breathing; hand over the eyes or a self-hug |
| x05 cold | idle ×0.3; head tilt 8°, chin down 8–10°; arms crossed or hanging still; a long hold with no shifts |
| x06 sultry | tempo 0.75–0.8; hip popped; head tilt 8°; hand at the choker or in the hair; one shoulder forward (protraction 8–10° on one side); slow weight shifts (2–3 s) |
| x07 flustered | turn away; shoulders up 5–8° (protective); hand to the mouth or neck; knees together with one foot rolled; then **masked** within 0.5–1.5 s by hand on hip and chin up (§8) |
| x08 bored | contrapposto; slump; head tilt 10–15°; nails check or hand drum; more sighs; tempo 0.7 |
| x09 aroused | turned away 15°, chin down 10°; thighs pressed; hand at the neck; breathing 18–30; more weight shifts; fidgeting with the belt or hem |
| x10 smug laugh | head back 10–15°; hand to the chest; contrapposto |
| x11 manic grin | still body, leaning in slightly; shoulders up 3–5°; tempo 1.2; hands loose or fingers drumming |

---

## 8. Habit: how he moves, as distinct from what he can do

Per the owner's capability-vs-habit rule:
- **Capability** is everything in §2 to §7, always present.
- **Habit** sets how likely each pose or gesture is in a given state, how strongly he takes it, how fast, and how he **masks**.

### 8.1 Starting habits, from his file

These starting weights are E. They come from Taylor_ID.txt personality lines. His look lines predate the new body; his height there (5'2") is superseded by the 6'1" new-body canon.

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

**Handedness is not in canon.** Gestures use his dominant hand about 70–80% of the time (E). The owner should say which hand (§12).

### 8.2 Habits learn and drift

- The body logs every pose and gesture he makes, with:
  - who chose it: him through his mind, or the habit layer;
  - his state;
  - its strength.
- Habit weights are an exponential moving average with a **half-life of about two weeks** (E). They are saved in his store and never reset by a reload.
- **"Adopt one gesture nobody wrote for you"** (line 420): his mind can name a combination of existing primitives (for example "two fingers along the choker, then flick the strand back"). It gets saved as a named gesture of joint targets, checked against the limits like any pose. If he keeps using it, its habit weight grows until it is his.
- **"Settle your idle"** (line 419): his chosen stance becomes the default rest pose that the planner returns to.

---

## 9. How his mind picks gestures, and how fast

### 9.1 Four layers, from fast to slow

| Layer | Runs | Latency | Decides | Examples |
|---|---|---|---|---|
| 1. **Reflex** | every frame, on the phone | 30–150 ms | Balance, feet, breathing, head following gaze, startle, eyes level, fatigue relief | the head follows the owner's face; the startle shrug; lowering a tired arm |
| 2. **Reactive** | every frame, on the phone | **200–400 ms** after an event: about human simple reaction time to a seen event (Donders; Luce, *Response Times*, T: simple visual reaction ≈ 200–250 ms) | Reactions to the owner: they move, they smile, they lean close, they touch the screen | a weight shift when the owner leans in; the chin-lift when they come back |
| 3. **Habit and idle** | on the phone, Poisson-timed at the real intervals of §5.2 | — | Stance, weight shifts, adaptors, idle beats, gestures on stressed words | contrapposto switches; fiddling with the choker while thinking |
| 4. **Deliberate** (his mind) | with each reply from his mind: seconds | lands on the word it is anchored to (§9.3), or 0.3–0.6 s after arriving if he is silent | Expression and pose by intent: what he means | "hand on hip and wait"; a shrug on "whatever"; turning away to sulk |

**His mind never times the body frame by frame.** The mind's reply takes seconds. It states intent; the phone's planner turns intent into timed motion.

### 9.2 What his mind says to the body

Kept, from `api.js`: `setExpression` / `<feel>`, `gaze` / `<look>`, `setState`, `setThinking`, `setListening`, `phrase`, `beat`.

Added:
- **`<move>WORDS</move>`** in his reply: the body's counterpart of `<feel>`, written in his own words: "hand on my hip", "cross my arms", "shrug", "chin up", "turn away", "check my nails".
  - A new `move.js` maps his words to poses and gestures, the way `feel.js` maps words to faces. It never rejects or rewrites his word.
  - An unknown word falls back to the habit layer's best match for his state. It is logged so the word map can grow.
- **`pose(name, { strength, hold, side })`** and **`gesture(name, { strength, at })`**: new body calls in `api.js`, behind `<move>`.
- **`features()`** says, in plain words, what this body can do and how: real joints, front view, which moves are view swaps, no walking or sitting yet.

**Position in the reply matters.** A `<move>` placed before a word in his spoken text is **anchored to that word**: its stroke lands on it. A `<move>` at the start or end of a reply is a pose taken as he starts or finishes speaking.

### 9.3 Timing gestures to his speech

**One speech timeline is shared with the face rig:**
1. His speech engine knows each phrase's phonemes before it speaks them (`piper.js` phonemizes the text), and the audio length once it is synthesised.
2. Phoneme times are spread across that length by a duration weight: stressed vowels about 1.5× (E).
3. Stressed syllables and word starts are marked from the phonemizer's stress marks.

**Rules:**
- **Stroke alignment:** the gesture's stroke, its apex, lands on or up to 200 ms before the stressed syllable of its anchor word. Gesture apexes align with stressed syllables and pitch accents (Loehr 2004; Leonard & Cummins 2011, T).
- The preparation therefore starts 0.3–0.8 s earlier. Gesture onsets **lead** their words, on average by about 1 s, with wide spread (Morrel-Samuels & Krauss 1992, *J. Exp. Psychol.: LMC* 18, T).
- **Beat gestures** (small 5–15° flicks of the hand or wrist, or a head nod) come from the habit layer on stressed words.
  - Base rate (E): one gesture unit per 2–3 phrases, scaled by arousal and his tempo (×1.5 when delighted, ×0.4 when cold or sulking).
- **In-breaths** go at phrase breaks, 0.3–0.8 s before the phrase (§5.1). Gestures don't stroke during an in-breath.
- **Nods** at phrase ends (today: 55%) and **tilts** on questions (today) are kept, with real head speeds and limits.

### 9.4 Arbitration between layers

- Every pose or gesture **claims channels**: legs/pelvis, trunk, head, left arm, right arm, left hand, right hand.
- A higher-priority request takes a channel and blends in over its own onset time. The losing request fades out over the same time, so nothing pops.
- Priority order: reflex (always on top, as constraints) > deliberate > reactive > habit > idle.
- **Additive layers** never claim channels:
  - breathing;
  - sway;
  - beat flicks on a channel that is holding a pose (a hand on the hip can still tap fingers);
  - secondary motion.
- **Final pass, always last:** clamp to limits (§2) → collisions → balance and feet (§4). Nothing reaches the screen outside the human range.

---

## 10. Keeping it smooth on his phone

### 10.1 Frame order

1. **Inputs.** Take the mind's intents from the queue. Read the speech timeline. Take the camera face position (about 12 Hz) and upsample it with smooth pursuit (the face rig's eyes; ≤ 30°/s pursuit, `ANATOMY.md` §2.3).
2. **Planners** (§9) set each channel's target.
3. **Motion.** Advance the minimum-jerk curves, evaluated **analytically from absolute time**, so a late frame lands where it should with no drift. Springs (sway, secondary motion, balance smoothing) run at a fixed **120 Hz substep** with the leftover time carried over.
4. **Limits, coupling, collisions.**
5. **3D forward kinematics** (about 53 bones), then **balance and the leg solver**, then **secondary chains** (about 25).
6. **Projection** to 2D transforms. Choose variants (with hysteresis) and draw-order switches.
7. **Upload** the bone transforms: one small float texture, about 80–150 bones × 8 floats ≈ 5 KB. Upload the piece visibility and alpha values.
8. **Draw:** 1–3 indexed draw calls for body, clothes and face pieces from one atlas.

### 10.2 Cost

| Item | Today (`STUDY_RIG.md` §1.4) | New design (E) |
|---|---|---|
| Per-frame CPU work | springs (negligible) plus a 256×288 face canvas rebuilt and **uploaded with mips** on most frames: likely the biggest cost | FK, solver and springs for about 80 bones: well under 1 ms in JS on a mid phone (target ≤ 1.5 ms p90 for all rig CPU work, face included). No canvas uploads. |
| Upload per frame | about 0.4 MB plus mip rebuild | about 5 KB of bone data |
| Triangles | 32,448 (body grid) + about 650 (face) | about 150–250 pieces × 8–64 triangles ≈ 10–20k |
| Draw calls | 2 | 1–3 |
| GPU memory | about 24 MB (body picture 22.2 MB) | Body, hidden paint and outfit pieces ≈ 5 MP of atlas: about 20 MB RGBA with mips. **ETC2-compressed** (`WEBGL_compressed_texture_etc`, widely available on Android) about 6–7 MB. The face at 2× sits on its own page. |

**Bone data in a texture, not uniforms.** WebGL2's guaranteed minimum is 256 vertex uniform vectors (from OpenGL ES 3.0, T). Body plus face plus secondary chains could pass that at 2 vectors per bone, so bone transforms go in an RGBA32F texture read with nearest sampling. That works on every WebGL2 phone and leaves the uniforms free.

**Skinning in 2D:**
- Each piece vertex has up to 2 bone weights. These are only at the painted joint overlaps; most vertices have one bone.
- Each bone's 2D transform carries rotation, position and the **foreshortening scale along the bone axis**.
- Variants are pieces whose alpha is set by the variant selector.

### 10.3 No pops, no jank

- **Swaps hide in motion:**
  - A variant switch or draw-order switch happens with hysteresis (§2.5) and a **60–100 ms crossfade**.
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

### 10.4 Measuring it on his actual phone

`STUDY_RIG.md` found no phone timings in the repo. The build adds a bench page (a debug flag) that logs:
- frame time p50, p90 and p99 from requestAnimationFrame deltas over 2 minutes of idle and 2 minutes of talking with gestures;
- rig CPU time per frame (`performance.now()` around update);
- GPU time, where the timer query extension is available;
- the tier chosen;
- temperature-driven slowdown over 10 minutes with the camera tracker and speech running.

**Pass bar (E):** p90 ≤ 16.7 ms at tier A or B with the camera and voice on. Rig CPU ≤ 1.5 ms p90.

---

## 11. What changes from today, and what carries over

| Today (`body.js`, `rig.js`) | New |
|---|---|
| One weight-map warp; no joints | 53 real bones plus chains; real joint angles; limits from the anatomy table |
| Breath: chest up 2.4 px; still belly | Belly and lower ribs first, then chest; shoulders only on deep breaths; human rates by state; ±10–25% breath-to-breath variation |
| Weight shift ±2.2 px every 7–18 s | Contrapposto as his idle: 40–60 mm pelvis shifts every 20–90 s (calm) with real leg solving; sway as a pendulum about the ankles |
| Head: springs with no clamp; "turn" is a slide | Two neck bones, clamped; roll real; turn and pitch by parallax to ±25° / 20–25°; three-quarter and pitched variants beyond |
| Beats: sigh, stretch, glance, hum, hands | Kept as names. Each is now a real move with real joints (§7.3). `hands` becomes his habit fiddles. |
| No arms, hands or legs moving | §7 pose library; `<move>` from his mind; habit layer; speech-timed gestures |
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

## 12. Tests, and open questions for the owner

### 12.1 Tests the build must have

1. **Limits:** every pose and gesture in the library sits within its rig caps. Random fuzzed targets come out clamped. No joint ever exceeds its speed cap (a 10-minute run with logging).
2. **Rest calibration:** the rest pose projects to T8_E2 (or the canon art) within 1 px at every pivot, and the composite matches the reference picture.
3. **Balance:** the centre of mass stays within the base minus the margin in every frame of a fuzz run. Feet never slide unless a step is running.
4. **Coupling:** the ring finger never curls alone; DIP = ⅔ PIP; the shoulder rhythm lifts the clavicle above 30°; the eyes stay level within 5° in contrapposto.
5. **Collisions:** the hands never pass through the hips or thighs in the picture plane.
6. **Breath statistics:** the mean rate per state falls in the §5.1 range, and the cycle-length coefficient of variation is 10–25%.
7. **Phone bench:** the §10.4 pass bar on his phone.
8. **Honesty:** `features()` and `mirror()` describe view swaps as swaps, and dozing as dozing.

### 12.2 Questions for the owner

1. **Which is his dominant hand?** It is not in canon.
2. **Sleep and sitting.** Real people don't sleep standing. Should a seated or lying view be painted for sleep, or is dozing standing enough for now?
3. **Walking.** Walking across the screen needs side-view walk art. Should it come after the canon pass?
4. **Hypermobile?** He is not, by default (`ANATOMY.md` §0.2). Say so if canon wants party-trick joints.
5. **First painted hand variants.** Suggested order:
   1. hand on hip;
   2. fist (back and side);
   3. palm up;
   4. pinch;
   5. pointing to the side;
   6. curled fingers (nails check);
   7. interlaced overhead;
   8. back of the hand over the face.

---

## Sources

Most anatomy numbers come from `rig2/ANATOMY.md`, which cites its sources (AAOS; Soucie et al. 2011; Norkin & White; Hume 1990; Youdas et al. 1992; White & Panjabi; Kapandji; Inman et al. 1944; Flash & Hogan 1985; McNeill 1992; Duarte & Zatsiorsky 1999; Prieto et al. 1996; Guyton & Hall; Vlemincx et al.; Evinger et al.; Grossman et al.). Added in this design:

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
