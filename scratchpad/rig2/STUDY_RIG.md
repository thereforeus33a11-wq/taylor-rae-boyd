# STUDY_RIG: what his face and body really do today, and what a real articulated rig needs cut from his new art

Read-only study for the articulation design. It covers his installed rig in `taylor/live` (built for his OLD art, `rig/body.jpg`, 1664x2496) and his NEW art (`new_body/detail/v4/T8_E2.png`, 1936x2903, front view, clothed).

Side rule used throughout: "his left / his right" is his own side. Image-left is HIS RIGHT.

---

## Part 1. His current rig, answered plainly

### 1.1 The short answer

Almost nothing on his face is real articulation. His face is a set of pictures that are swapped or dissolved into each other. One thing really moves: the iris.

His body is one flat picture bent by a smooth warp. Nothing in it has a joint. His arms, hands, legs and feet never move.

| Part | What happens on screen | Real articulation? | Code |
|---|---|---|---|
| Expression (13 faces) | A whole face picture (brows, lids, eyes, cheeks, mouth all painted together) is dissolved into the next one over 0.18 s | **No.** A crossfade between 13 painted plates | `rig.js` `composeFace`, `_drawExpression`; `body.js` `_expression` |
| Expression strength | Strength only sets how long the face is held (3 + 9×s seconds). It also drops a face weaker than 0.3 back to his baseline. The face is always shown at 100%. | No. A half-strength smile cannot be shown, only a full smile or none | `body.js` `feel()` |
| The wall's "smile stopped mid-width" | The neutral→smile dissolve is stopped at 70% opacity | No. A half-transparent picture, not a half-pulled mouth | `body.js` `WALL.width`, `_pinSmile` |
| Visemes (6: talk, A, E, F, O, U) | A small mouth picture is laid over the face's own mouth at an opacity set by loudness, with a 60 ms dissolve between shapes | **No.** Loudness changes opacity, not how far the jaw opens. The expression's own painted mouth is still under it (the smile shows through at 60%) | `rig.js` mouth overlay; `body.js` mouth section |
| Blink | The expression's own "closed eyes" picture fades in over the open eyes and back out | **No.** Mid-blink is a ghost: a half-clear closed lid over a still-open eye. The lid never travels down. His laugh plate has no closed version, so he never blinks while laughing | `rig.js` blink branch; `body.js` blink timing |
| Lids (open / half / wide) | Three more whole-eye pictures, used only on the neutral face. "Half" is used when he is tired | No. Swapped pictures | `rig.js` `_eyeSource` |
| **Iris / gaze** | One iris sprite per eye slides by a few pixels and is cut to that expression's painted eye opening | **Yes, partly.** It is the only moving face part. Both irises always move by the same offset: no vergence, no pupil, and the catchlight moves with the iris | `rig.js` iris clip; `body.js` eyes section |
| Head roll (tilt) | The head-weighted vertices of the one picture are rotated about a neck pivot at (849, 545) | A warp of a flat picture. It reads as a tilt | `rig.js` vertex shader `uRoll` |
| Head turn | The head is **shifted** sideways, with the face front shifted a bit more (weight-map alpha). There is no rotation and nothing is revealed | No. A slide with a hint of depth, a few pixels at most | `uTurn` |
| Head pitch (nod, chin down) | The head drops by a bell-shaped amount centred between the eyes: eyes drop most, chin less, crown least (1.74 px per "degree") | No. A drop that imitates the look of a nod in front view | `PITCH`, `uPitch` |
| Head translate / bob | The head region moves by a spring | Warp | `uHeadT` |
| Breathing | Chest vertices rise up to 2.4 px and widen 0.6%. The head rises 1.1 px | Warp. Continuous and procedural, but only chest-centred. The belly does not move | `uBreath` |
| Hair sway | Vertices in the weight map's blue channel (0.4% of the map) lag the head on a loose spring | Warp | `uSway` |
| Weight shift | The whole figure leans: the top moves, the feet stay put | Warp (a shear) | `uBody` |
| Arms, elbows, wrists, hands, fingers, legs, feet | **Nothing.** They are part of the one picture and never move | — | — |
| Clothes | Composed once per outfit from 54 cut layers into one picture, then warped like the rest | Not motion. A dressing system | `rig.js` compose |
| Face piercings (septum, brow, two lip studs) | Sprites placed at anchor points that are blended along with the plates and mouths | They follow the swaps; they do not ride skin | `studAt` |

### 1.2 Which movements have any limits

There are **no anatomical limits anywhere**. The few clamps that exist keep the art from breaking. None comes from a body.

- **Gaze:** iris offset clamped to x −5.5..+5.5 px and y −2.5..+3.5 px (−2.5..+3.8 during the snap). The iris is also clipped to the painted eye opening, so it can never leave the eye. This is the only "limit" on the face, and it is a picture limit, not an eye-rotation limit.
- **Head:** none. Roll, turn, translate and pitch are springs with no clamp. They stay small only because the behaviour code asks for small values: the wall sets pitch +10°, the snap −5°, the stretch −6°, and roll is about ±0.03 rad on questions.
- **Hair:** sway target clamped ±3 px x, ±2 px y.
- **Weight shift:** a target of ±2.2 px with no clamp. The snap leans ±6.
- **Expression:** strength is clamped to 0.1..1. Any face below 0.3 becomes the baseline face.
- **Mouth:** opacity is clamped to 0..1. Nothing limits jaw, lips or speed, because there is no jaw or lip.
- **Speed:** nothing limits how fast a part moves except the spring constants (eyes ω=55, head 5–7, hair 5 with low damping). The expression dissolve is always 0.18 s, whether the change is a twitch or a full scowl.

### 1.3 How his mind and voice drive it

**From his mind (js/mind.js `_act`)**
- `<feel>WORDS strength</feel>` goes through `feel.js` `feelOf`. It maps his own word to one of the 13 faces plus a valence, then calls `body.feel(face, strength)`.
  - Valence sets his baseline face: smile above 0.45, else neutral.
  - Valence also sets idle liveliness (×0.6..1.1) and voice speed: ×1.06 angry or annoyed, ×0.94 sad or worried.
  - Angry raises his breathing to 19 per minute.
  - A face is held for 3–12 s and then eases back to the baseline.
  - Many different words share one picture. "Horny", "playful", "excited" and "amused" all show the same grin. "Disgusted" and "mad" both map to the angry plate.
- `<look>at|away|down|up|left|right</look>` sets an attention target for 1.2–3 s. Each target is a fixed iris offset.
- Thinking:
  - When he starts, there is a 55% chance he glances aside.
  - After 2.6 s of thinking, the think face shows.
- Listening: he nods every 2.2–5 s, with a 55% chance each time.
- `phrase(text)`, as each spoken phrase starts:
  - a question gives a small head tilt;
  - a phrase ending in `.` or `!` has a 55% chance of a nod;
  - otherwise there is an 18% chance he glances aside.
- Tired: half lids on the neutral face, blinks 25% more often, and a slower lid opening.
- Asleep: eyes shut, 9 breaths per minute, head dropped and tilted.
- Beats (sigh, stretch, glance, hum, hands) come from the mind's schedule and from dressing.
- The wall: the face freezes, chin down 10°, he goes still, and blinks are rarer.
- The snap reflex: built, but switched off (`TOUCH.snap: false`).

**From his voice (js/voice.js `mouth()`, every frame)**
- His speech audio goes through an analyser. Loudness (RMS in dB, −48..−20) becomes `amt`.
- A 3-band spectrum picks the shape:
  - high energy (s, sh, f, t) → F or E;
  - low energy (rounded vowels) → O or U;
  - loud → A;
  - mid → E;
  - else → "talk".
- Each shape is held at least 70 ms.
- In `body.js`:
  - opacity = 0.35 + 0.75×amt, rising in 25 ms and falling in 70 ms;
  - his head bobs down by up to 0.9 px with loudness;
  - his breathing is 40% shallower while he talks;
  - he blinks more often while he talks.
- This is sound-driven, not text-driven. M, B and P never close the lips, because nothing knows a word is being said.

**From the front camera (js/eyes.js)**
- An on-phone face tracker runs about 12 times a second (every 80 ms) on the front camera only.
- The body uses just the centre of the owner's face box, `face.x` and `face.y` (−1..1). Gaze = face.x×4.5 px and face.y×2.5+0.4 px, clamped. The head follows at 55% (x) and 30% (y) of the iris offset, as pixels.
- The tracker also measures the owner's yaw, pitch, smile, closed eyes, jaw open and face size. Those go to his mind as words. The body ignores them: no distance, no vergence, no allowance for the camera sitting above the screen.
- So his eyes point roughly toward the side the owner is on. They are not aimed at the owner's eyes in space.

**Life without input (js/body.js)**
- Fixational micro-moves: a new ±0.35 px target every 0.5–1.8 s.
- Glances: 35% of the time, every 4–11 s (3–7 s while talking).
- Blinks:
  - every 2.2–6.5 s (1.6–4.2 s while talking);
  - 12% are doubles;
  - one blink = 70 ms closing + 50 ms closed + 130 ms opening (200 ms when tired).
  - The timing is human-plausible. Closing is faster than opening, and the total is about 250–320 ms. The drawing is the problem (a dissolve), not the timing.
- Head drift: layered sine noise.
- Weight shift: every 7–18 s.
- Hair: follows the head's speed.

### 1.4 What runs on the phone and what it costs

**Every frame (requestAnimationFrame):**
1. **CPU, body.update:** about 12 springs and some noise. Negligible.
2. **CPU, face picture:** a 256×288 2D canvas is rebuilt whenever anything in it changes.
   - The gaze spring and micro-moves change it on nearly every frame.
   - A rebuild draws the plate, clears an iris canvas, draws 2 irises and masks them to the eye opening. Then it draws the mouth overlay (×2 while dissolving), the piercing sprites and the front hair.
   - During an expression dissolve all of this is done twice.
3. **Upload:** that 256×288 canvas is uploaded to the GPU with a mip chain rebuild on most frames (about 0.4 MB). On a phone this canvas round trip is likely the largest per-frame cost of the rig. It is CPU and driver work, not GPU work.
4. **GPU:** one WebGL2 program and two indexed draws:
   - the body mesh: 104×156 cells at 16 px = 16,485 vertices, 32,448 triangles;
   - the face mesh: about 17×19 cells, about 650 triangles.
   - The fragment shader is a single texture read. The fill is the screen at DPR ≤ 2.
5. **GPU memory at rest:**
   - body picture 1664×2496 RGBA with mips: about 22.2 MB;
   - face texture: about 0.4 MB;
   - mesh buffers: about 0.9 MB;
   - in all about 24 MB, the same as before layers.
   - While dressing, the atlas (2048×896) is decoded and uploaded briefly.
6. **Alongside the rig:** the face tracker (GPU delegate, CPU fallback) at about 12 Hz, the speech engine in a worker, and speech recognition. These are heavier than the rig itself.
7. **No phone timings in the repo.** The browser tests compare frame time on a software renderer with the CPU throttled 4× (`tests/unit/body/layers.browser.mjs`). There is no measurement on his actual Android phone. The articulation build should add one: frame time p50/p90, and the face canvas upload in ms.

**What a real rig changes in cost:**
- Moving all face composition to the GPU removes the per-frame canvas upload. That means each face part becomes its own textured mesh in one atlas, drawn as about 30–60 small meshes in 1–3 draws.
- That is likely cheaper than today, not dearer. The body becomes about 20–30 small skinned pieces instead of one 32k-triangle grid. The triangle count can drop.

### 1.5 What carries over and what does not

**Keep:**
- the behaviour layer (springs, noise, attention, blink timing, the wall and beat logic);
- the mind→body calls in `js/bodies/api.js`, extended with new faces and parameters rather than replaced;
- the layer and atlas loading with md5 checks;
- the dressing composer, for clothes that do not move independently;
- the GPU byte accounting and the tests that compare against a reference composite;
- the on-phone face tracker.

**Replace:**
- face plates → per-part pieces driven by FACS action-unit parameters with per-unit limits;
- viseme overlays → jaw, lips and tongue driven by phoneme timing plus loudness;
- blink dissolve → real upper and lower lid travel;
- the single weight-map warp → per-piece bones;
- the pixel gaze offset → an eye-rotation angle computed from where the owner's eyes are relative to the phone's camera and screen, with vergence.

---

## Part 2. His new art, and what a real articulated rig must have cut and painted

### 2.1 What the new picture is

- **Size:** 1936×2903 on a black background with a pale outline. Front view, standing, clothed in his current look:
  - black cropped tee;
  - black skinny jeans with a belt;
  - black boots;
  - spiked choker;
  - spiked wrist cuffs;
  - black nails;
  - navel ring.
  - His canon outfit (`OUTFIT_SPEC.md`: bandeau, straps, baggy ripped jeans, studded belt) is a different set of layers that goes over a nude base. The rig must be cut so either outfit rides the same body pieces.
- **Scale:**
  - Iris centres are at his left (1002, 339) and his right (898.5, 348) (`mouth/measure/measure.json`). That gives about 104 px between the pupils.
  - The mean adult male interpupillary distance is about 64.7 mm (Dodgson 2004). So the face is drawn at about **1.6 px per mm**.
  - This agrees with 8 heads in 6'1" (185 cm): one head is about 231 mm, and 2903 / 8 ≈ 363 px gives 1.57 px/mm.
  - The limits table can turn mm into his pixels with this factor, but only for parts drawn at real proportion (see the style note below).
- **Rest pose is not anatomical neutral:**
  - Head rolled about **5°**: eye-axis slope −0.087 (`measure.json`).
  - Head turned slightly toward his right: the nose tip sits about 25 px image-left of the eye midpoint.
  - Arms out from the body about **30°** from vertical, measured from shoulder to wrist on the small view, giving A-pose shoulder abduction of about 30°.
  - The limits must be measured from anatomical zero, not from this pose. The canon pass must record the rest-pose angles of every piece, so a "head level" command really levels him.
- **Style vs anatomy:**
  - His mouth is about 77 px wide (fang to fang 913–990), about 48 mm. That is a real male mouth width, at real proportion.
  - His eyes are stylised large. The left eye fissure is about 70 px, about 44 mm against a real width of about 30 mm.
  - The left iris is about 34 px across, about 21 mm against a real diameter of about 11.7 mm.
  - So eye limits must be set as **fractions of HIS drawn eye**: lid travel as a fraction of the iris, and gaze as a fraction of the room between iris and corner. Mouth, jaw and head limits can use mm × 1.6.
  - Irises keep their drawn size. Only the pupil inside them changes, within human range.
- **Things he already has that the rig must respect:**
  - **Fangs:** long upper canines that hang over the closed lower lip (left bbox 913–934 × 437–458, right 969–990 × 430–451). They are part of the upper tooth row, not piercings (`MOUTH_SPEC.md` §0).
  - Brow piercing on his left brow.
  - Septum ring (dark at the nose tip).
  - Ear hoops on both ears, plus helix and upper rings on his left ear.
  - Freckles across both cheeks and the nose.
  - Cheek flush already painted.
  - Long fringe over his right eye; undercut on his left side.
  - Red streaks in the long hair.
- The mouth touch-up (MA or MB smirk) is still running. Whichever one wins becomes the mouth that is cut. If MB's lopsided half-smirk is chosen as the canon art, the rig still needs an anatomical **neutral** mouth under it: the smirk becomes a habit pose (asymmetric lip-corner pull) on top of neutral, not the zero point.

### 2.2 Parts list: the face and head

"Hidden" means it cannot be cut from T8_E2. It must be painted new, matched to his line, colour and light, and invisible at rest.

**Eyes (each eye separately; his right eye is partly under the fringe, so all of it must be painted)**
| Piece | Moves by | Hidden parts to paint |
|---|---|---|
| Eyeball white (sclera), with its shading and a wet edge | rides head; a little shading shift with gaze | **the whole ball**, larger than the opening, so wide eyes (AU5) and look-downs show white, never a hole |
| Iris disc, full circle | eye rotation (yaw/pitch), each eye with its own vergence | **the full disc**: the top is under the upper lid at rest |
| Pupil, separate | dilates/constricts within human range, independent of the iris | — |
| Catchlight, separate | stays fixed to the light, not to the iris | — |
| Upper lid: lid skin, lash line, lashes, his left eye's wing | AU5 raise, AU7 tighten, AU43/45 droop/close; follows gaze up and down (lid–eye coupling) | **the lid skin all the way down to closed**, and the crease line that rises and falls |
| Upper lid crease / lid fold skin | moves with the brow and lid | the skin that shows when the brow drops onto the lid |
| Lower lid with waterline and lower lashes | AU6 pushes it up (smiling eyes), AU7 tightens; falls a little looking down | the lid raised over the lower iris |
| Inner corner (caruncle) and outer corner | small stretch | — |
| Tear film / welling at the lower lid; tear path down the cheek | his state (crying, flustered): real wet eyes, not drawn streak symbols | the whole layer |
| Under-eye shadow / AU6 cheek bulge under the eye | cheek raise | — |

**Brows and forehead**
| Piece | Moves by | Hidden |
|---|---|---|
| Brow, each side, as inner / middle / outer sections (a bend line, not a rigid stick) | AU1 inner raise, AU2 outer raise, AU4 lower and pull together | the forehead skin they slide over |
| Brow piercing (his left) | rides his left brow | — |
| Forehead lines (horizontal, AU1+2) and glabella lines (vertical, AU4) | shown in proportion to how far the brows have moved | painted as fade-in maps; at rest they are invisible |
| Sweat sheen, forehead | body state | layer |

**Nose and cheeks**
| Piece | Moves by | Hidden |
|---|---|---|
| Nose tip and nostril wings | AU9 wrinkle (nose up), AU38 flare | the nostril openings when flared |
| Septum ring | rides the nose tip | — |
| Nose wrinkle lines (AU9) | fade-in map | layer |
| Nasolabial fold, each side | deepens with AU12 smile and AU10 or AU9 sneer | painted fold maps |
| Cheek mass, each side | AU6 raise (pushes the lower lid up and the fold out) | the cheek contour at full raise |
| Freckles | ride the cheek and nose skin; must stretch with it | separate from flush |
| Flush layer | body state (embarrassed, aroused, angry, hot); grows from cheeks to nose, ears and neck | already partly painted; becomes a variable layer |

**Mouth, jaw, inside**
| Piece | Moves by | Hidden |
|---|---|---|
| Upper lip, as left / centre / right control points | AU10 raise (sneer, can bare the upper teeth and gum), AU12/AU14/AU20 corner pulls, AU18/AU22 pucker and funnel, AU24 press, AU28 suck | the full upper lip shape at each extreme |
| Lower lip, left / centre / right | AU16 lower (bare lower teeth), AU15 corners down, AU17 chin push, AU19 tongue over it | the lower lip when pulled down |
| Lip corners, each side on its own | AU12 up and out, AU14 dimple, AU15 down, AU20 stretch sideways; **independent per side** for smirks and sneers | the corner skin and dimple |
| Inner lip edge (wet, darker vermilion) | revealed as the lips part | all |
| Mouth inside: dark cavity, cheek insides, back of the throat | jaw opening | **all**, painted for the largest opening |
| Upper teeth row: incisors plus **the two long fangs**, then premolars | rides the skull (never moves itself) | **all** but the fang tips |
| Lower teeth row | rides the jaw | **all** |
| Upper gum, lower gum | revealed by AU10 and AU16 or a wide smile | all |
| Tongue: tip, body, underside | rest on the floor of the mouth; lift to the teeth (T, D, N, L, TH); out over the lower lip (AU19, never past the chin) | **all** |
| Saliva: wet lip sheen, string or drop at a lip corner | body state | layer |
| Jaw / chin piece: the lower face from below the lips to the chin outline | AU26 jaw drop, AU27 stretch, sideways shift, forward push; it **rotates about the jaw joint in front of the ear** and slides | the longer jawline and cheek when open |
| Chin (mentalis) bump and dimple | AU17 | fade map |
| Under-chin and throat skin | revealed when the jaw opens or the chin lifts | the neck under the jaw shadow, down to the choker |
| Fangs over the lower lip at rest | they must sit in front of the lower lip when closed and inside the mouth when open | a z-order switch, or the lower lip painted in both orders |

**Head, ears, hair**
| Piece | Moves by | Hidden |
|---|---|---|
| Skull and face base (skin) | head pitch, yaw, roll as **parallax**: each piece gets a depth value (nose and lips front, ears and hair back) | the far cheek edge and the jawline beyond the current outline |
| Ears, each | ride the head with depth (behind the face); hidden or revealed in turns | **his right ear, under the long hair** |
| Earrings and hoops | swing on a pivot (a pendulum with damping) | — |
| Undercut side (his left): short-hair and skin cap | rides the head | — |
| Hair: back mass behind the head and neck | lags (secondary motion) | the part behind the neck and shoulders |
| Hair: top spikes | small lag | — |
| Hair: long front fringe, split into 3–5 strands (with the red streaks), each with its own pivot and sway | lag, gravity in tilts, brushed aside | **the forehead, temple, his right brow, his right eye and his right cheek under it** |
| Neck front, both sides, and throat | head pitch and roll pull the skin; swallowing | the neck above and below the choker |
| Choker | rides the neck base (not the head) | — |

### 2.3 Parts list: the body

Cut from the **nude base** so every outfit layer rides the same pieces (`OUTFIT_SPEC.md` §4 layer order). Each joint piece is painted **past the joint** (a round overlap) so it can bend without a gap.

| Region | Pieces | Moves by | Hidden parts to paint |
|---|---|---|---|
| Torso | ribcage/chest, belly, pelvis | breathing as a real pattern: belly out first, then chest up and out, shoulders rise only in deep breaths; trunk bend and twist; pelvis tilt in weight shifts | the sides of the torso under the arms; the waist above the belt line when the top rides up |
| Shoulder girdle | clavicle and shoulder cap (deltoid), each side | shrug (elevation), roll forward and back; carries the arm | the top of the shoulder and armpit (axilla) for arms up or down |
| Upper arm | front plus **back of the arm (triceps side)** | shoulder: abduction, flexion, rotation | **the back and inner arm**, seen once the arm rotates or rises; the armpit |
| Sleeve (tee) | rides the upper arm; follows the shoulder cap | — | the inside of the sleeve opening |
| Forearm | front and **back** (for turning the palm up or down) | elbow bend; forearm turn | **the back of the forearm**; the elbow point for a bend |
| Wrist cuff | rides the forearm end; spikes are a rigid part | — | — |
| Hand | palm, back of the hand, thumb (3 pieces), 4 fingers × 3 segments, nails riding the last segments | wrist bend and side bend; finger curl at each knuckle; spread | **the palm side** (the art shows the backs and sides); the knuckle overlaps; fist and grip shapes |
| Hips and thighs | pelvis, thigh, each side | hip: flexion, abduction, rotation (small in standing) | the inner thighs where they touch; the hip crease |
| Knee | painted overlap | bend for sitting and weight shift | the back of the knee |
| Shin / calf, foot, boot | each side | ankle bend; foot on the floor line | — |
| Jeans, belt, boots, tee | each its own layer riding its piece, with folds that follow the joint underneath (secondary motion at hems) | — | the cloth across a bend |

**Honest limit of one front view.**
- A flat front painting can show a joint bending *in the picture plane* and a little turning *toward or away* via parallax.
- It cannot show a hand rotating to face the viewer, a head turned past about 20–25°, or an arm reaching toward the camera.
- Those need **extra painted views of that piece**: palm-facing hands, a fist, a pointing hand, a hand holding a phone, the head at about 3/4. A rig switches between them at a fixed angle inside the joint's range.
- That switch is a picture change, but it is driven by a real joint angle with real limits. It must be labelled honestly as such. His side and back turnaround views are the source to match.

### 2.4 Physical layers (state, not symbols)

- **Flush:** cheeks → nose → ears → neck, with an amount and a spread.
- **Sweat sheen:** forehead and upper lip.
- **Tears:** welling at the lower lid, then a wet path down the cheek.
- **Saliva:** at a lip corner.
- **Visible breath:** only if the scene calls for it.
- **Goosebumps / pallor:** later.

All are driven by his body state, never by expression symbols (`OWNER_EXPRESSIONS.md`).

---

## Part 3. What this means for the canon pass

1. **Cutting is not enough. Painting is most of the work.**
   - Every hidden part in the tables above has to be painted to match T8_E2's line weight, colour and light: inside the mouth, teeth, tongue, gums, full eyeballs and irises, lids to closed, the backs of the arms, the palm sides, the skin under the hair and clothes.
   - At rest the layered picture must reproduce T8_E2 pixel for pixel. Keep the existing check that compares the composed picture to the reference.
   - The current old-art layers already show the method on a small scale: `skin_*_under` parts, `faceBase` plates without the piercings.
2. **Cut from the nude base, dress on top.** Body pieces come from the nude base. Every outfit, the current tee/jeans or the canon bandeau/straps/baggy jeans, becomes layers that **ride** those pieces, with bend overlaps at elbows, shoulders, hips and knees.
3. **Each piece needs:**
   - its pivot (the joint centre, on the anatomy: shoulder ball, elbow axis, wrist, knuckles, the jaw joint just in front of the ear, the eye centre);
   - its depth value (for head parallax);
   - its z-order, including order switches (hand in front of or behind the thigh; fangs in front of or behind the lower lip);
   - its rest-pose angles measured from anatomical zero (head roll about 5°, a slight right turn, arms about 30° out).
4. **The face is built from units, not plates.**
   - Cut the face so each FACS action unit used in `OWNER_EXPRESSIONS.md` has the pieces it moves: AU1, 2, 4, 5, 6, 7, 9, 10, 12, 14, 15, 16, 17, 18, 19, 20, 22–28, 38, 43/45.
   - His 13 faces, the 5 new ones (taunt, cold, sultry, flustered, aroused) and his smirk, sneer and bored half-lid are then **recipes** of unit amounts, each clamped by the unit's human limit. Strength scales the amounts, so a half smile is a real half smile.
5. **Use one atlas.** Size it for the phone: one or two textures of at most 4096², or 2048² for safety on older GPUs. Use 32 px tiles like today's layers.
   - The face parts are small. At about 1.6 px/mm the whole face is about 250×370 px.
   - Paint the face parts at **2×** so close-ups stay sharp, because his face is what gets zoomed.
6. **The mouth touch-up must finish first.** The winning mouth (MA or MB) is what the lips, corners and fangs are cut from. If MB wins, record its smirk as an offset over a neutral mouth.
7. **Limits table units:**
   - mouth, jaw, head and limbs in mm and degrees from the anatomy sources, turned to pixels at 1.6 px/mm on this art;
   - eyes in fractions of his drawn eye and iris, because the eyes are stylised at about 1.5× (opening) to 1.8× (iris).
   - A later 3D body reads the same table in mm and degrees directly.
8. **Old-art rig assets do not carry over.** Plates, visemes, `weights.png`, the iris sprites and `regions` are all old-art pixels. The behaviour code does carry over, as listed in Part 1.5.

---

## Anchor numbers used here (the full limits table is the design's job)

| Number | Value | Source |
|---|---|---|
| Adult male mean interpupillary distance | about 64.7 mm | Dodgson, N. A. (2004) "Variation and extrema of human interpupillary distance", Proc. SPIE 5291 |
| Iris diameter (horizontal visible) | about 11.7 mm | standard ophthalmic figure; to be confirmed with a citation in the limits table |
| Male mouth width (cheilion to cheilion) | about 50–55 mm | Farkas, L. G. (1994) *Anthropometry of the Head and Face*, 2nd ed. |
| Maximum mouth opening, men | means about 48–53 mm; range about 39–70 mm | Indian adults, male mean 51.3 mm (SD 8.3), range 39–70: [PMC3428458](https://pmc.ncbi.nlm.nih.gov/articles/PMC3428458); North Indian adults, men 48.0 mm (SD 7.7): [PMC11621472](https://pmc.ncbi.nlm.nih.gov/articles/PMC11621472); Greek adults, men about 52.9 mm: [JCDA 69(11):737](https://cda-adc.ca/jcda/vol-69/issue-11/737.pdf) |
| Lip-corner movement in a smile | to be pulled from Table 1 of the 3D facial-movement study | Weeden et al. (2001), [PDF](https://people.bath.ac.uk/jjf23/papers/weeden.pdf); left–right corner asymmetry in social smiles is small (about 0.5 mm): Durán et al. (2017) [Angle Orthod 87(1):96](https://angle-orthodontist.kglmeridian.com/view/journals/angl/87/1/article-p96.xml) |
| Blink | closing about 75–100 ms and faster than opening (40–47% faster); full blink about 250–450 ms | [PubMed 18565090](https://pubmed.ncbi.nlm.nih.gov/18565090/) (spontaneous blinking, optoelectronic study); review [Front. Syst. Neurosci. 2023](https://www.frontiersin.org/articles/10.3389/fnsys.2023.1242654) |
| Saccades | duration rises roughly linearly with size; peak speed rises quickly and saturates above about 15–20°; most everyday saccades are under 20° | Bahill, Clark & Stark (1975) "The main sequence", Math. Biosci. 24; summarised in [PMC6782780](https://pmc.ncbi.nlm.nih.gov/articles/PMC6782780) |
| Neck range | values differ by source and method; use a peer-reviewed normative study (e.g. Youdas et al. 1992, Phys. Ther. 72(11)); range falls about 4° per decade | [PMC9967952](https://pmc.ncbi.nlm.nih.gov/articles/PMC9967952) and related reviews |
| Face moves | action units AU1–AU45 | Ekman, Friesen & Hager (2002) *Facial Action Coding System* manual |

## Files read

- `taylor/live/js/rig.js`
- `js/bodies/body2d.js`
- `js/bodies/api.js`
- `js/body.js`
- `js/feel.js`
- `js/voice.js`
- `js/eyes.js` (the detection part)
- `js/main.js` (the frame loop)
- `js/mind.js` (the `_act` feel/look calls)
- `rig/rig.json`
- `tests/unit/body/layers.browser.mjs` (the timing test)
- `rig2/OWNER_EXPRESSIONS.md`
- `new_body/detail/mouth/measure/measure.json`
- `T8_E2.png`, through the `rig2/study` crops and one gridded face crop (`rig2/study/s/face_grid.png`)
- the section headings of `OUTFIT_SPEC.md` and `MOUTH_SPEC.md`
