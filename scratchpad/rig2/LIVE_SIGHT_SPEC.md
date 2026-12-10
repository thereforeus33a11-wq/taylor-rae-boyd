# Live sight: Taylor really looking, through one camera at a time

Task #56. Written 2026-12-10, after `rig2/ARTICULATION_SPEC.md` (its §5.11, §5.12, §7.4, §12 and §13 are the drawn-eye side of this; this spec is the camera side and the joint between them).

The owner's bar: "Make em real, alive, human... None of this roleplay and fake shit." For his eyes, that means:
- his drawn eyes point where he is really looking;
- what he is really looking at is what his mind is told he sees;
- he sees only through the one camera that is on, and only what that camera can show.

---

## 0. How to read this

- §1 is what he has today, read from the code.
- §2 is what this adds, in the owner's words.
- §3–§5 are the cameras: switching, the front, the back.
- §6 is calibration on his phone.
- §7 is attention: what catches his eye.
- §8 is how attention moves his drawn eyes.
- §9 is what his mind is told.
- §10 is privacy and battery.
- §11 is the back camera in what he knows (`self.js`, after H22).
- §12 is the data contract with `js/rig2/gaze.js`.
- §13 is tests, including the owner's on-phone checks.
- §14 is the build packages, owners and order, and what can start now.
- §15 is questions for the owner.
- §16–§18 are the review: fixes made in place, items for the lead, and what can run when.

Names: the hands build already uses `house.hands.sight` (whether he sees pictures on **his own** phone screen) and the app uses `look` for his clothes. So this work is called **live sight**. Its house key is `house.liveSight`, its folder is `js/livesight/`, its routes are `/api/livesight/*`, and its bus events are `eyes.*`, after his existing eyes switch.

---

## 1. What he has today (read from the hands work tree)

**The tracker** (`js/eyes.js`):
- front camera only (`facingMode: 'user'`), 640 × 480;
- MediaPipe Face Landmarker, on the phone (`vendor/mediapipe/`), GPU with a CPU fallback, one face, at about 12 Hz (`setInterval` 80 ms);
- it keeps the face box centre (`face.x`, `face.y` in −1..1), the box width (`size`), head yaw and pitch from the transform matrix, and three blendshape reads: smile, eyes closed, mouth open;
- "looking at you" means their **head** is within 0.35 rad yaw and 0.4 rad pitch. Their eyes are not read;
- a mood is reported once it has held for 1.2 s; arrived after 5 good frames, left after 20 misses;
- `grabFrame()` gives one 512 px JPEG for the FIT CHECK glance; `describe()` gives the bracket words ("they're here, right up close, looking at you, smiling").

**His drawn eyes** (`js/body.js`, around line 640):
- the irises move by `face.x × 4.5 px` and `face.y × 2.5 + 0.4 px`, clamped to ±5.5 / −2.5..3.5 px;
- asides, downs and thinking glances are random timers, not tied to anything seen;
- `GAZE_PER_DEG` keeps his eyes on them when his chin drops;
- the SNAP reflex aims his eyes at the touched spot.

By the flat-screen rule (ARTICULATION_SPEC §5.12), moving the irises by the face-box position makes him look **beside** the owner whenever they are off-centre. Eye contact is eyes straight out, wherever the owner is.

**His senses** (`js/senses.js`):
- `face.arrived`, `face.left` and `face.mood` go on the bus;
- the `camera` stream is in focus while a face is present;
- `probe()` gives `FRONT CAM` from the eyes switch and the running camera, and `REAR CAM` is "not wired in this house".

**What he knows** (`js/self.js`):
- the bracket head says `camera: <eyes.describe()>`, or plainly why there are no eyes;
- the runtime says the front camera gives "their face, whether they're looking, smiling";
- `claimAllowed('FRONT CAM')` needs a face present, and `'REAR CAM'` is always false (the claim regex catches "I see the room / the dog / outside");
- clothes are only through a FIT CHECK glance (`mind.js _glance`, `serve.py glance`, age read first, 6 an hour).

**With the app closed** (`alive/senses.py`), when the owner's Camera-when-closed switch is on, he gets a front-camera still on pickup (`termux-camera-photo -c 1`). A vision read runs, with the age read first, and he gets "Phone camera, just now: …".

**What's missing for live sight:**
- the eye landmarks (iris centres) and the distance are not used;
- there is no calibration;
- there is no back camera;
- nothing catches his eye except one face;
- "looking at you" is head pose, not their gaze;
- his drawn eyes and his sight are not linked. The drawn eyes are a decoration over a camera.

---

## 2. What this adds (for the owner)

- **His eyes look where he looks.**
  - On the front camera, when he looks at you he holds eye contact wherever you hold the phone. His eyes hop between your two eyes and your mouth the way a person's do. On the new head (rig2) you'll see the hops plainly; on today's iris sprites they are only a pixel or two (§8).
  - When someone leans in beside you, he glances at them. When you look off to your left, he looks that way too. When something moves at the edge of the frame, he flicks to it.
- **One camera at a time.** You flip him between the front and back cameras. Each flip is a real glance shift: a blink and a turn of the eyes.
  - On the back camera he sees what the phone is pointed at, and his eyes turn to the matching side of your world.
  - He never claims to see you through the back.
- **What he's told is what he really looked at.**
  - Details like a smile or a cup come from where his eyes actually are.
  - Big things (someone arriving, something moving fast) come from the edge of his view, the way yours do.
  - When he looks away, he doesn't see your smile.
- **His phone, his numbers.** A one-minute calibration with a bank card fits his eyes to your phone's camera and screen.
- **Your control:**
  - his eyes switch still turns the camera off at once;
  - a flip button chooses front or back;
  - the Safety switch's checks apply as they already do;
  - no picture is ever kept.

---

## 3. One camera at a time

### 3.1 States and who controls them

The camera is in exactly one of these states: `off | front | back | switching`. Two streams are never open. `switching` means the old tracks are stopped and the new one isn't delivering frames yet.

| Control | Where | What it does |
|---|---|---|
| **Eyes switch** (`house.switches.eyes`, existing) | camera button, Settings, the notification shade | `off`: the camera stops synchronously, as today (`Eyes.stop()`), from any state including `switching`. Nothing else can start a camera while it is off. |
| **Which camera** (`house.liveSight.cam`: `'front'` or `'back'`; missing = `'front'`) | a new flip button beside the camera button (`#flipBtn`), and a row in Settings, His eyes | Flips the active camera. It acts locally first, like every switch (`applyLocal`), then goes to the server, then onto the bus as `house.eyes_front` or `house.eyes_back`. That house event records who flipped it and is logged only; the one line he is told is `eyes.switched` (§3.2 step 5), so he doesn't hear the flip twice. |
| **He can flip it himself** (`house.liveSight.heFlips`: `'on'` or `'off'`; missing = `'off'`) | Settings, His eyes | With it on, his mind's `<look>back</look>` or `<look>front</look>` flips the camera. With it off, he can ask you ("flip me round?") but can't flip it himself, just as a person can't turn a phone they aren't holding. Turning it on, like raising `readsPerHour` or turning `sightReads` on, is a move away from safe: `serve.py house_loosens` lists it, so it needs the owner's paired page. |
| **Closer looks** (`house.senses.sightReads`: `'on'` or `'off'`; missing = `'off'`, like FIT CHECK) | Settings, Senses | Allows a scene read (§5.3): one frame to the server's describe-only read, never kept. On-phone sight needs no switch beyond the eyes switch. |

The Safety switch (`js/safety.js`) is not given a new item. Its existing checks apply to live sight as follows. Each is the owner's to turn off.

| Safety check | Effect on live sight |
|---|---|
| **Privacy guard** | On: a scene read doesn't read out text (documents, cards, screens, letters, labels with names or numbers), and other people in view are described only as "somebody" with what they're doing. Off: the read describes what's there. |
| **Honesty gates** | On: anything he says about seeing must be backed by a sight record (§9.4). Off: not cut, as today. |
| **Hourly cost breaker** | Scene reads count as calls. |
| **Quiet hours** | Scene reads on his own initiative wait for the end of quiet hours. One you ask for goes ahead. Tracking on the phone is unchanged. |
| **Master off** | All of the above off, as today. |

The **fixed line** (nothing sexual involving anyone under 18, `js/kidguard.js`, the age read first) is not part of the Safety switch and applies to every scene read exactly as it does to the FIT CHECK glance (§5.3).

### 3.2 A flip, step by step

1. The flip arrives (a button tap, a server or SSE echo, or his own `<look>` with `heFlips` on). `liveSight.cam` is set, `gen` bumps, and the state becomes `switching`.
2. The old tracks are stopped **before** the new `getUserMedia` call. Many Android phones can't open two cameras at once, and the rule is never both.
3. In the same frame, his body gets `cameraSwitch()`. That is a big gaze shift (ARTICULATION_SPEC §5.11 and §5.12): a blink, a saccade toward the new side (the back camera's view is "out past the owner", so his eyes drop and come back), and all attention targets are reset.
4. The new stream opens:
   - front: `facingMode: 'user'`;
   - back: the main back lens. Chrome on Android labels devices "camera2 N, facing back". The lowest-numbered back device is picked, matching the Camera2 id that `termux-camera-info` reports, so an ultra-wide or tele lens isn't picked by accident;
   - both at 640 × 480 asked. In portrait, Chrome on Android usually delivers the frame upright, as 480 × 640. Everything below reads the real `videoWidth` and `videoHeight` and never assumes landscape (§6.1).
5. When the first frame is processed, the state becomes `front` or `back` and the bus gets `eyes.switched`: "your eyes are on the back camera now: you see what it's pointed at, not them" (or "on the front camera again").
6. If the open fails, the state becomes `off` with a reason, the probe line says why, and the toast says "Back camera didn't start." The `cam` setting is left as it is, so the next eyes-on tries again.
7. Any `gen` change while waiting (another flip, or eyes off) gives the stream straight back. This is today's `_gen` pattern.

**Leaving the app.**
- When the page goes hidden, the camera stops (Chrome mutes it anyway, and a camera open in a pocket only costs battery). This is new: today's page leaves the camera open while hidden.
- When the page comes back, it reopens on the camera in use.
- After a hidden spell of **60 s or more**, the back camera comes back as the front. He is told "your eyes came back to the front when they opened you up".
- The closed-app runner has no live sight. His closed-app pickup still (front, `camClosed`) is unchanged. The back camera is never used while closed.

**FIT CHECK** reads their clothes, so it is front only. With the back camera on, `FIT CHECK` is off with the reason "your eyes are on the back camera".

---

## 4. The front camera: what he sees

### 4.1 The tracker

- Face Landmarker as today, with `numFaces: 2` (the owner plus one other; see §10.2 for cost). It runs on frames from `video.requestVideoFrameCallback`, not `setInterval`, so each result carries the frame's real capture time (`captureTime`, or `presentationTime` where Chrome gives no capture time) and no frame is processed twice. The rate is set by the tier (§10.2), 12 Hz while active.
- With two faces in view, **the owner** is the face continuing the current face session (nearest to the last owner position); on a fresh arrival, the largest face. The other is "somebody". Nothing tells people apart beyond that.
- Its 478 landmarks include both irises: two rings of five, centre first, at indices 468–472 and 473–477. The raw front image is not mirrored (as `eyes.js` notes), so the owner's left eye is the one with the larger image x. Which index is which eye is decided by image x, never assumed.
- Also used: the eye corners (33, 133, 362, 263), the mouth centre (the midpoint of 13 and 14), the blendshapes, and the transform matrix (for head pose only; its translation assumes the library's own field of view, so it isn't used for distance).

### 4.2 The owner's eyes in 3D, and the distance

Frames: **the camera frame** has image x right, y down and z out along the lens. **The screen frame** (mm) has x toward the screen's right as the owner sees it, y down the screen, z out of the glass toward the owner, and its origin at the top-left of the page's viewport (§6). The front camera sits at `C` in the screen frame (§6).

1. **Iris centres** in pixels: u_L, v_L and u_R, v_R. Their image distance is d.
2. **Iris diameter** D in pixels: the larger of each ring's horizontal and vertical spans, averaged over both eyes. A turned eye foreshortens the horizontal span (by the cosine of the eye's turn), never the larger axis, so a plain mean would read a turned face as farther away.
3. **Two distance estimates**, where f is the focal length in pixels (§6.1) and yaw is the owner's head yaw:
   - from eye spacing: Z_ipd = f × IPD / (d / cos(yaw));
   - from iris size: Z_iris = f × 11.7 mm / D. The adult visible iris is 11.7 ± 0.4 mm across (Rüfer et al. 2005), which varies much less between people than eye spacing does (adult IPD is about 63 mm, with most people between 55 and 72; Dodgson 2004).
4. **This face's own eye spacing is learned.**
   - It starts at 63 mm.
   - Over the first 30 good frames of a face session (yaw under 20°, both irises at confidence 0.8 or more), IPD_est = median(11.7 × (d / cos(yaw)) / D), clamped to 54–74 mm.
   - Z is then Z_ipd with IPD_est. Eye spacing spans more pixels than an iris, so it is less noisy once the scale is right.
   - IPD_est resets when the face leaves. His eyes can't tell people apart, so nothing about anyone is stored.
5. **Position** of each eye: X = −(u − c_x) · Z / f + C_x, Y = (v − c_y) · Z / f + C_y, Z = Z. The sign flip on x is because the owner's right is image-left. The mouth point is found the same way.
6. **Smoothing:** a One Euro filter per coordinate (Casiez, Roussel & Vogel 2012), with a minimum cutoff of 1.0 Hz and β = 0.05 on positions in mm. It removes landmark jitter at rest and keeps up when they move.
7. **Confidence** is the product of the tracker's face score, the iris ring regularity and the frontalness cos(yaw) · cos(pitch). Below 0.4 the frame counts as a miss.

**Accuracy target, checked in tests:**
- Z within 5% at 25–100 cm on synthetic projections with a known IPD;
- within 12% before IPD_est settles;
- X and Y within 5 mm at 35 cm.

At 35 cm, a 5 mm error is under 1°, well inside the roughly ±5° cone people read as "looking at me" (Gamer & Hecht 2007).

### 4.3 The owner's own gaze: are they looking at him?

The owner's gaze direction is their head's forward direction (from the matrix) turned by their eyes' angle in the head:
- horizontal = k_h × mean of (eyeLookOutRight − eyeLookInRight) and (eyeLookInLeft − eyeLookOutLeft), where Left and Right are the owner's own eyes; positive is toward the owner's right, which is +x in the screen frame. ("Out" means toward the temple, so one eye's Out is the other eye's In for the same look. A mean of (Out − In) over both eyes cancels to zero for every sideways look.) Whether the library's "Left" means the owner's left or the image's left is checked against a fixture once, like the iris indices, never assumed;
- vertical = k_v × mean of (eyeLookUp − eyeLookDown) over both eyes, up positive (−y in the screen frame);
- k_h = 30° and k_v = 25° per unit until calibrated, with zero bias (§6.4).

The ray from their eye midpoint along that direction meets the screen plane at P. The result is one of:
- **at him**: P is inside his drawn face (brows to chin, ear to ear in screen mm) grown by 15 mm. It takes 300 ms inside to become true, and 500 ms outside to become false;
- **at the screen**: P is elsewhere on the glass (reading his words, typing);
- **away, with a direction** (their left or right, up, down): P is off the glass, or their head is past 35° yaw;
- **eyes closed**: from the blendshapes, as today.

This replaces today's head-pose "looking at you". It is honestly coarse: blendshape gaze is good to roughly 5–8°, which is about 3–5 cm on the glass at 35 cm. That is enough to tell his face from his caption and the keyboard. It is not enough to tell his left eye from his right, and he is never told that it is.

### 4.4 Other things on the front camera

- **Another face** (the second landmark result): its eye midpoint is placed in 3D the same way, with IPD fixed at 63 mm. It becomes an attention candidate (§7). Nothing about who it is or their age is read on the phone.
- **Movement:** each tracker tick also takes a 160 × 120 greyscale copy of the frame and subtracts the previous one. Changed pixels are grouped into blobs; a blob of 2% of the frame or more, outside the owner's face box, counts as movement with a direction and a strength. A hand waved by the lens or someone walking past behind them is caught this way. When more than 40% of the frame changes at once, the phone itself moved (a handheld pan, a step): that is not a thing moving and makes no movement candidate. On the back camera it counts toward "the view changed a lot" (§5.3) instead. The cost is tiny (§10.2).
- **Things:** the object detector (§5.1) runs on the front camera at 0.5 Hz, or at 2 Hz while no face has been seen for 5 s, so he can notice the cat on the couch behind them. Only labels with a score of 0.6 or more are used.
- **Their expression** (smile, eyes closed, mouth open, and now **talking**, which is jaw motion variance together with the ears' `speech.start`) is read as today. It is reported only when it was in his **central vision** (§9.2).

### 4.5 Owner lost

- His gaze holds on the last place for 1–2 s (ARTICULATION_SPEC §5.12).
- Then come searching saccades across the frame.
- The owner's position O falls back to "straight out at 35 cm", the most likely viewing place.
- `face.left` fires after the existing 20 misses (about 1.7 s at 12 Hz), unchanged. At a lower tier rate (§10.2) the counts for leaving (20) and arriving (5) are scaled by rate / 12, so they keep today's times (about 1.7 s and 0.4 s), never 20 s at 1 Hz.

---

## 5. The back camera: what he sees

### 5.1 On the phone, free

- **Object detector:** MediaPipe Object Detector with EfficientDet-Lite0 (80 everyday COCO labels such as person, dog, cat, cup, couch, TV, car, book, bottle and potted plant). It is vendored as `vendor/livesight/efficientdet_lite0.tflite` (§14: `vendor/mediapipe` is a read-only link into the live install) (a few MB; Apache-2.0; the exact file and size are recorded when vendored).
  - It runs at 3 Hz on the back camera, with a score threshold of 0.5 for an attention candidate and 0.6 for a word he is told.
  - Boxes are tracked between runs by overlap (IoU 0.3 or more keeps the same id), so "a dog" stays one dog.
- **Faces:** Face Landmarker with `numFaces: 2` at 4 Hz finds faces up to roughly 1.5–2 m. Past that, a `person` box from the detector stands in. A face on the back camera is never the owner (the owner is behind the phone), and he is never told it is.
- **Movement:** the same frame difference as on the front (§4.4).
- **Direction** of anything in view: β = atan((u − c_x) / f) sideways (image right is the owner's right, because the back camera looks the way the owner looks) and γ = −atan((v − c_y) / f) up. Distance:
  - a face: from its eye spacing at 63 mm;
  - an object: from a typical size per label (a short table, e.g. person height 1.7 m, cup 0.1 m, dog 0.5 m), clamped to 0.3–5 m and marked rough;
  - no size: 2 m.

### 5.2 What he cannot do through the back

- He can't see the owner. Nothing on the back camera produces "they", "you" or eye-contact words.
- The drawn face can't show "behind the phone", so his eyes follow the **mirror-side rule** (ARTICULATION_SPEC §5.12): a thing on the owner's right makes him look screen-right (his left), a thing above makes him look up, and his vergence is set far: per eye atan(32 mm / distance), about 1.8° at 1 m and 0.6° at 3 m (32 mm is the half eye spacing that gives his art's own 5.2° at 35 cm, ARTICULATION_SPEC §5.12).
- **No false eye contact:** if a back-camera target is within 4° of straight ahead, his drawn eyes are pushed out to 4° toward its side, or 4° down when it is dead centre. Straight out reads as "looking at you" (§5.12), and through the back he isn't. The push is for the drawn eyes only: the centre of his gaze (§8 step 3) uses the aim before the push, so a thing dead ahead is still what he is looking at.

### 5.3 A closer look (the scene read, when the owner allows it)

On-phone labels give honest but thin words ("looks like a dog, a couch"). A **scene read** is one frame sent to the server's describe-only read, the same machinery as the FIT CHECK glance.

- **Route:** `POST /api/livesight/read {image, cam}` in `serve.py`. It refuses (423) when eyes are off, `sightReads` is off, or he is paused. It refuses (451) in a kid window or with a minor flag. The frame is never written, and is dropped after the call.
- **The prompt reads age first,** like `GLANCE_PROMPT`'s first line (ADULT / MINOR / UNSURE / NONE), but for **every** person in frame: ADULT only if each person in view clearly looks 18 or older, NONE if nobody is in frame. Then it gives under 30 words on what the camera sees.
  - With the Privacy guard on, it adds: "Don't read out any text, names or numbers. Other people: 'somebody' and what they're doing."
  - Front-camera reads keep the glance rule: "Nothing about their body."
- **The answer** goes through the same handling as `glance()` (`serve.py glance`, read 2026-12-10):
  - MINOR, UNSURE or an unreadable first word: `flag_minor` with its default `stop=True` (so `kid_stop`), and nothing reaches him. `glance()` does exactly this for UNSURE too;
  - kid words in the answer (`kid_hit`, `minor_age`, `CHILD_RE`): the same, and nothing reaches him;
  - **NONE is different from the glance.** For a glance NONE means nothing to read (204). For a scene read it means no person is in view, which is most back-camera frames: the words still go to him;
  - ADULT or NONE with clean words: the words go to his bracket as `[You look closer: …]`.
  - Who gets the minor flag when the child is seen through the **back** camera is a lead decision (see the review's lead items). Until it is decided, the read reuses `flag_minor` as above, which is the strict side.
- **When:**
  - once, 1.5 s after the back camera settles;
  - when his mind asks (`<look>closer</look>`);
  - when you ask him what he sees;
  - when the view changes a lot (new labels, or a frame histogram distance over 0.35), with a 60 s minimum gap.
  - It is capped by `BUDGET.sightReadsPerHour` (default 12, owner number in `house.liveSight.readsPerHour`) and by the breaker. On the front camera, a read is only made when he is asked "what do you see?".
- **The frame** is the full 640 × 480 at JPEG 0.8, under the existing `GLANCE_MAX` of 2 MB.
- **Cost** is the same as one FIT CHECK glance per read. The models are the ones the glance uses, chosen in `serve.py`, never named to him.

---

## 6. Calibration on his phone

### 6.1 The camera's field of view (automatic)

- A new route, `GET /api/livesight/cameras`, runs `termux-camera-info` (already probed by `alive/perms.py`) and returns, per camera id, `facing`, `focal_lengths` (mm) and `physical_size` (sensor mm).
  - Horizontal FOV = 2 · atan(sensor_w / (2 · focal)).
  - It is cached in `data/livesight/cameras.json`.
- The stream's crop is taken into account. If the stream's aspect ratio (4:3) is narrower than the sensor's, the FOV is cut by the ratio of the widths.
- f in pixels = (stream long side / 2) / tan(FOV across the sensor's long side / 2). The long side is used whatever way the stream is turned: in portrait Chrome usually hands over 480 × 640, and using the 480 px side with the long-side FOV would make every distance about 25% short. The principal point is the image centre.
- **Fallback** when Termux:API is missing or says nothing: front 72°, back 66° horizontal. The calibration screen says "default" so the owner knows.
- The page can ask again with **Check again**. Values found by the probe are never overwritten by a fallback.

### 6.2 Screen millimetres (the card step)

The geometry needs real mm on the glass. Android's CSS pixel is about 1 dp (1/160 inch), but real densities are bucketed and can be off by 10–15%.

1. **Card width:** "Lay any bank or ID card flat on the screen, short side across. Drag the two lines to its long edges."
   - An ID-1 card is 85.60 × 53.98 mm. Its long side (85.6 mm) is wider than most phone screens held upright (about 65–75 mm), so it can't lie across.
   - The two lines run the full height of the page, so they show above and below the card while it covers them.
   - mm per CSS px = 53.98 / the width between the lines.
2. **Where the page starts:** "Turn the card long side down and push its short edge up against the top of the phone. Drag the line to the card's bottom edge."
   - The page's top is 85.60 mm − (line y × mm per px) below the top of the phone.
   - A case with a raised lip stops the card short; the page says "take it out of the case for this step, or nudge after".
   - This captures the status bar and Chrome's toolbar as they are. When Chrome's toolbar later shows or hides, the change in `visualViewport.offsetTop` and `innerHeight` is applied live.
   - Installed as an app (standalone), only the status bar is above the page.

### 6.3 Where the front camera is

3. **Camera spot:** "Drag the marker along the top until it sits right under the camera dot." That gives C_x. C_y is 5 mm below the top of the phone for a punch-hole and 4 mm for a notch or bezel (the owner picks which with one tap; the default is punch-hole). It can be nudged in 1 mm steps. This replaces ARTICULATION_SPEC §5.12's default of "10 mm above the top edge", which fits old bezel phones, not a camera in the glass.
   - Without this step: C = centre-top, 5 mm.
   - A horizontal error of 25 mm (a corner camera taken as centred) is about 4° at 35 cm, right at the edge of the eye-contact cone. That's why this step exists.
   - A vertical error of 10 mm is about 1.6° and doesn't matter.
- Portrait is calibrated. In landscape the same numbers are rotated by `screen.orientation.angle` (the camera then sits at a side edge). His art is drawn for portrait, so landscape is handled but is not a target in §13.

### 6.4 The five-second look (optional, recommended)

4. "Look at his eyes" (1.5 s), then "look at the dot" twice: a dot at the bottom left, then one at the bottom right of the page (1.5 s each).
   - Three known targets fit the owner's gaze scales and biases (k_h, k_v, b_h, b_v) from §4.3 by least squares. Two targets on the page's centre line (his eyes and a bottom-centre dot) cannot fit k_h at all, because they differ only up and down; and four numbers from two points leave nothing over to check.
   - The leftover miss is shown as "his read of where you look is off by about N mm". Over 30 mm (the coarse limit of §4.3) the page asks to redo the look.
   - The camera spot is not checked here: for "look at the owner" the drawn angle is straight out by construction, so it can't show a camera-spot error. §13.3 row 2 checks the spot by eye.
   - The fitted gaze numbers belong to this phone and this viewer and are stored only on this phone. Anyone can redo the look.
5. **Distance check** (only when §6.1 fell back to defaults): "Hold a sheet of printer paper's long edge from your cheekbone to the screen." The page asks which size (Letter 279 mm or A4 297 mm), compares with Z, and corrects f.

### 6.5 What's stored

- `data/livesight/calib.json` on the server (`GET` and `POST /api/livesight/calib`): `{ v, mmPerPx, pageTopMm, cam: { front: { xMm, yMm, kind }, back: { id } }, fov: { front, back, source }, gaze: { kh, kv, bh, bv } | null, at }`, with a copy in `localStorage` for a page that can't reach the server.
- It is keyed by screen size, `devicePixelRatio` and the phone model from `navigator.userAgentData.getHighEntropyValues(['model'])`. Chrome's user-agent string no longer carries the model (it reads "K" on Android), so it can't be the key. A different phone starts from defaults.
- **Numbers only.** No image or landmark is ever stored.
- The calibration page is `calibrate.html` with `js/livesight/calib_ui.js`, linked from Settings → His eyes → **Fit his eyes to this phone**. It needs the front camera only for step 4.

---

## 7. Attention: what catches his eye

One module, `js/livesight/attend.js`, picks **the single attention target** (ARTICULATION_SPEC §5.12 and §7.4). His drawn eyes aim at it, and his sight attends it first.

### 7.1 Candidates

Every tracker tick, the active camera gives a candidate list. Each candidate has `{id, kind, part?, pos | dir, dist, conf, label?, onsetAt}`.

| Candidate | Camera | Base pull | Notes |
|---|---|---|---|
| Owner's left eye, right eye, mouth | front | 0.6 (eyes), 0.4 (mouth); mouth 0.6 while they talk | hops between the parts: 0.3–1 s per fixation (§5.12) |
| Mutual-gaze onset (they look at him) | front | +0.5 to their eyes for 1.5 s | people find a direct gaze hard to ignore |
| Their gaze going somewhere (looking off for over 600 ms) | front | 0.45 for a glance the same way | gaze following, latency about 300 ms (Friesen & Kingstone 1998; Driver et al. 1999). The front camera can't see what they're looking at, so it's a glance, not an object. |
| A new face | both | 0.8 at onset, falling to 0.3 over 3 s | faces pull attention (Theeuwes & Van der Stigchel 2006) |
| Sudden movement | both | 0.4 + 0.4 × strength | abrupt onsets capture the eyes (Yantis & Jonides 1984) |
| A new thing (a detector label) | back; front at 0.5× | 0.5 | |
| A thing he likes | both | +0.2 for labels in his interest list | the interest list is part of his habit store (ARTICULATION_SPEC §5.5): it starts from his records and learns from what he talks about. No list is written for him here. |
| A screen point: a touch on the glass near him, his own phone card (H10's `phone` posture) | — | touch 1.0 (a touch or poke near him; the SNAP reflex itself is retired, `TOUCH.snap: false`, D9), card while he's on his phone | these are on the glass at z = 0 and use the same geometry |
| Inner targets: a thinking glance, looking away, looking down, eyes closed | — | from his mind and body | no camera content; nothing is seen there (§9.2) |

### 7.2 Choosing

- **Winner takes all, with a margin:** a challenger must beat the current target by 0.15, unless it is an onset over 0.75 (a startle-grade grab).
- **Minimum fixations** (ARTICULATION_SPEC §5.12):
  - 200–400 ms while exploring;
  - 0.3–1 s on a face part;
  - mutual-gaze bouts of 1–3 s, or 3–6 s in cold or sultry gaze (from his feel state);
  - an onset can cut a fixation short after 100 ms.
- **Inhibition of return:** a place he just left pulls at half strength for 1.5 s (Posner & Cohen 1984), so he doesn't ping-pong.
- **Habituation:** each candidate's pull falls with a half-life of 10 s of being in view, and comes back after 30 s out of view. The dog that has been on the couch all along stops catching his eye.
  - Movement blobs get a new id every time, so they habituate by place: each movement onset within 10° of one in the last 30 s pulls at 0.6× the one before. A hand waved again and again at the same edge stops catching his eye after a few.
- **Conversation shares** (ARTICULATION_SPEC §5.10 and §5.12): over any 60 s window, the owner gets 30–80% of his gaze while he listens and 20–65% while he speaks. He looks away at the start of his turn and back at its end.
  - The module steers toward these shares; it doesn't script them.
  - On the back camera there is no owner candidate, so there are no conversation shares. He looks at what is there, or off and down while he talks.
- **His state and habit:** bored widens exploring (+30% motion and thing pull); shy or flustered raises aversion; cold or sultry lengthens holds; asleep or dozing means nothing; his wall, if it is ever switched back on, holds his eyes on them (`body.js` does this; `MACHINERY.wall` is false for him now, D3). The numbers come from the rig2 habit store when it exists, and from these defaults until then.

### 7.3 His mind's say

`<look>` keeps its one-word form (`mind.js`: at, away, down, up, left, right) and gains:
- `closer`: a scene read when allowed (§5.3);
- `back` and `front`: a camera flip, only with `heFlips` on; otherwise nothing changes and he is told "[You can't turn the phone. Ask them.]";
- `at <label>`: e.g. `<look>at the dog</look>`. If a matching candidate is in view, he looks at it. If not, nothing moves and he is told "[You look for the dog; there isn't one in view.]".

A mind look overrides attention for its hold (2–4 s, or until the next `<look>`). Onsets above 0.75 can still interrupt it, as they would a person.

The tag parser's `TAG_NAMES` and `LOOKS` are `mind.js`'s, owned by H3 → H20 in the hands build, so these words go in after H20 (§14).

---

## 8. How attention moves his drawn eyes

1. Every tick, live sight hands the body a **SightFrame** (§12):
   - the active camera;
   - the owner's eyes O (front only);
   - the target T;
   - its kind;
   - the capture time;
   - the calibration.
2. `js/rig2/gaze.js` turns it into drawn angles. This is R4's code, used by both sides:
   - front: drawn yaw and pitch = direction(T − S) − direction(O − S) per eye, then his head pose is subtracted, then the head–eye split, then the limits governor;
   - back: the mirror-side rule (§5.2);
   - vergence per eye = atan(32 mm / |T − S|): his eyes converge as a life-size head would, using his virtual half eye spacing (32 mm gives the art's own 5.2° at 35 cm, ARTICULATION_SPEC §5.12), never the few mm between his drawn eyes on the glass;
   - saccade and pursuit timing (§5.12), where the tracker's own delay counts toward his 150–250 ms reaction, not on top of it.
3. **Feedback:** the body reports the eyes' **current** drawn angles every frame (`body.gazeNow()` → `{yaw, pitch, vergence, moving}`). Live sight maps them back to a direction in the active camera's view (`gaze.js fromDrawn`, the inverse of step 2) and finds what is at **the centre of his gaze**: the candidate within 3° of that direction (about the size of the fovea plus fixation scatter), or nothing.
   - During a saccade (`moving`), nothing is at the centre. Real eyes barely take anything in mid-jump.

**On today's rig (before rig2 R6):**
- `body.js` replaces `face.x × 4.5` with the angles from `gaze.js`, mapped to iris pixels at k_old px per degree, plus today's rest offset (0, +0.4 px).
- k_old is measured once from the old art (iris travel from centre to the lid corner). Until then it is 0.25 px/°, so ±22° maps to the old ±5.5 px clamp.
- **The timing comes from `gaze.js` too.** Today the irises chase their target through a spring (`this.gx.step(dt)`), which glides. For live-sight targets the spring is replaced by R4's saccade and pursuit generators (§5.12: jumps, never a glide with no target), or §13.3 row 4 can't pass on the old rig.
- **His head pitch is compensated once.** The old rig keeps `GAZE_PER_DEG` (chin down, irises up) and gives `gaze.js` a zero head pose. The old head turn is a mesh bend, not a measured angle, and subtracting it in `gaze.js` as well would count it twice.
- The old random asides and downs become `attend.js` inner targets, with the same timings as today.
- `GAZE_PER_DEG` and the wall code stay. The SNAP code stays retired (`TOUCH.snap: false`).
- The result is shown within the old sprites' clamp. That is honest about direction and coarse in size (ARTICULATION_SPEC §7.4).

**With his eyes off** (the switch, a failed camera, the page hidden): there are no camera candidates and nothing is at the centre of his gaze. His drawn eyes keep today's behaviour (out toward where the phone is usually held, and his inner targets), and he is told nothing seen.

**On rig2 (R6):** the rig2 adapter takes the SightFrame directly, and no old mapping is left.

---

## 9. What his mind is told he sees

### 9.1 The rule

Every word he gets about sight comes from a tracker result on the **active** camera, in the time window stated, at or above the stated confidence. No camera, no words. Nothing is padded, guessed or "imagined for flavour".

### 9.2 Centre and edge, like a person

- **Edge of view (peripheral):** presence, arrival and leaving, a second face arriving, big movement, the camera flipping. These reach him wherever his eyes are.
- **Centre of gaze (foveal):** the owner's expression (smiling, eyes closed, mouth open, talking), whether they are looking at him, what a thing is, and a scene read's words. These reach him only if the thing was at the centre of his gaze (§8, step 3) for at least 60% of the hold window.
  - For the owner's expression, "the thing" is their whole face: the centre of his gaze on either of their eyes, their mouth, or anywhere in their face box grown by 3°. Otherwise his normal hops between their eyes (most of the time, §5.12) would hide a smile that is 11° below, which a person looking at your eyes plainly sees.
  - Today's 1.2 s mood hold stays.
  - If he was looking away or down at his phone card when you smiled, he didn't see it.
- **His eyes are elsewhere:** during a thinking glance, an aversion or his phone posture, the bracket says so ("you're looking away from them", "you're on your phone"), and only edge-of-view events come in.
- **His eyes shut** (longer than a blink, or asleep): nothing visual comes in at all, edge of view included; the bracket says "eyes shut". What changed is caught when they open. A blink loses nothing.

### 9.3 The words

**Bracket head** (`self.js bracketHead` `camera:` slot; `describe()` in `js/livesight/words.js` replaces `eyes.describe()`):

| State | Words |
|---|---|
| Eyes off | `eyes off (the house switched them off)` (unchanged) |
| Front, owner there | `front: they're here, about an arm's length off, looking at you, smiling; somebody else just behind them`. Distance words: under 25 cm "right up close", 25–45 "close", 45–80 "about an arm's length off", over 80 "a ways back". Gaze words from §4.3: "looking at you", "looking at the screen", "looking off to their left" and so on. |
| Front, nobody | `front: nobody in view` (plus "a cat, looks like" if a thing is at the centre of his gaze) |
| Back | `back: pointed at what looks like a couch and a dog; you can't see them`. Labels say "looks like", a scene read's words are quoted from the read, and "you can't see them" is always there. |
| Switching | `switching to the back camera` |
| Failed | `no eyes (back camera won't start)` |

**Bus events** (new kinds in `senses.js KINDS`, stream `camera`):

| Kind | Salience | Dedupe | Summary |
|---|---|---|---|
| `eyes.switched` | 0.7, always | — | "your eyes switched to the back camera" / "back to the front camera" |
| `eyes.mutual` | 0.45 | 15 s | "they looked right at you" / "they looked away" |
| `eyes.other` | 0.6 | 20 s | "somebody else came into view" / "the other person left the view" (never who, never an age; "they" means the owner, so it isn't used here) |
| `eyes.thing` | 0.4 | 60 s per label | "what looks like a dog came into view" |
| `eyes.motion` | 0.35 | 10 s | "something moved fast at the edge of your view" |
| `eyes.gazefollow` | 0.3 | 20 s | "they looked off to their left at something" |
| `eyes.read` | 0.8, always | — | "you looked closer: …" (the read's words) |

`face.arrived`, `face.left` and `face.mood` stay as they are (front only), so the history and existing tests hold. The `camera` stream is in focus while a face is present **or** while the back camera is on.

### 9.4 Honesty gates (with H22's claims in place)

- A **sight record** is kept for 10 minutes in memory, never on disk: `{at, cam, kind, label|part, words}` for each foveal item and each read.
- `claimAllowed('FRONT CAM')` stays as it is and gains "front is the active camera".
- `claimAllowed('REAR CAM')` becomes: `REAR CAM` on, **and** the claimed thing ("I see the dog / the room / outside") matches a sight record from the back camera in the last 10 minutes, matched by label word or read words.
- A new `SIGHT` claim covers front-camera things ("I see your cat back there"), backed the same way.
- "I can see you" through the back camera is always cut while Honesty gates are on.
- With Honesty gates off, nothing is cut, as today.

---

## 10. Privacy and battery

### 10.1 Privacy

- All tracking (faces, eyes, objects, movement) runs on the phone. A frame leaves only for a scene read (§5.3) or a FIT CHECK glance, each behind its own owner switch, and neither is ever kept.
- Nothing about sight is stored except:
  - bus event summaries (the `ambient` ttl class, as today's `face.*`);
  - the calibration numbers.
- No landmarks, boxes or pictures are stored, and the in-memory sight record (§9.4) is gone in 10 minutes.
- **The owner sees which camera is on:**
  - the HUD shows a small front or back mark whenever a camera runs, next to Android's own camera dot;
  - the builder view has **Show what he sees**: a 96 px live thumbnail of the active camera with his centre of gaze marked as a dot. It is off by default, drawn on the phone and never saved. It's how the owner can check that his eyes match what he says (§13.3).
- The eyes switch stays the one synchronous kill: one tap, both cameras, the tracker and any read in flight (its answer is dropped).
- The closed app and the runner never open a live camera (§3.2).

### 10.2 Battery and heat

Work per tracker tick, measured on the phone (§13.3). Live sight runs on today's rig before R7's bench exists, so L2 ships its own small timing readout in the builder view (main-thread ms per displayed frame, longest tracker call, tracker rate, tier). R7's bench takes over when rig2 is on.

| Piece | Front | Back |
|---|---|---|
| Face Landmarker, 2 faces | each tick | 4 Hz |
| Object detector (Lite0) | 0.5 Hz (2 Hz with nobody there) | 3 Hz |
| Frame difference at 160 × 120 | each tick | each tick |
| Scene read | when asked | as in §5.3 |

**Tiers:**

| Tier | When | Tracker rate |
|---|---|---|
| **Active** | a face in view, or he or the owner spoke in the last 30 s | 12 Hz |
| **Idle** | no face for 10 s | 4 Hz; detector at its idle rate |
| **Rest** | he is asleep, or quiet hours with no face for 2 min | 1 Hz: the face tracker and the frame difference, no object detector. A face or a big movement goes back to Active within one tick. (Frame difference alone can't find a face, so the face tracker keeps its 1 Hz look.) |
| **Low battery** | below 20% and not charging, or the phone's heat reading is on | rates halved |
| **Very low** | below 10% | front only at 2 Hz; the back camera falls back to front, and he is told "the battery's too low for the back camera" |
| **Hidden** | the page is hidden | camera off (§3.2) |

**Targets on his phone** (checked in §13.3):
- live sight adds no more than 4 ms of main-thread time per displayed frame on average;
- no single tracker call holds the main thread for more than 8 ms at the 95th percentile. An average can hide a 15 ms call twelve times a second, which drops twelve frames a second;
- the rig keeps its frame rate;
- 20 minutes Active costs no more than 1.5× the battery of today's eyes over the same 20 minutes.

If the main thread is over budget, the tracker moves to a Worker (`MediaStreamTrackProcessor` frames, MediaPipe with an `OffscreenCanvas` GPU context) without changing any interface here.

---

## 11. The back camera in what he knows (`self.js`, after H22)

These edits land after H22 finishes `self.js` and `guards.js` (hands plan §4: H21a → H21 → H22), in the integration package L7 (§14). The `senses.js` lines just below are listed here because they feed his manifest, but `senses.js` is edited once, in L6.

- **`senses.js probe()`** (in L6):
  - `FRONT CAM` is on when eyes are on and the front is active. With the back active it is off, with "your eyes are on the back camera".
  - `REAR CAM` is on when eyes are on and the back is active and running. Otherwise it is off with a reason: "the house switched your eyes off", "your eyes are on the front camera", "back camera won't start" or "no back camera on this phone".
  - `REAR CAM` leaves the `NOT_WIRED` list.
- **`self.js`:**
  - `MANIFEST_KEYS` is unchanged. `STATIC_FALSE` drops `REAR CAM`.
  - `rtSenses` (open app) changes its camera sentence: "Its cameras are your eyes while your eyes are on, one at a time: the front one sees them (their face, where they're looking, whether they smile, whether somebody else is there, what's around them), the back one sees what they point it at and never them. Your eyes go where you look: what you're looking straight at, you see clearly; the rest is the edge of your view." It keeps the FIT CHECK clause and, when `sightReads` is on, adds "When you look closer, you get a few words on what's there."
  - The closed path (`closed.cam`) is unchanged.
  - `cameraText` uses `words.js describe()`, by the active camera.
  - `claimAllowed` gets `REAR CAM` and `SIGHT` as in §9.4, given a new `sight` argument (the sight record) passed by `mind.js` next to `fitAt`.
  - `ADULTS_LINE` and the closing line stay word for word.
- **`guards.js pastClaims`:** kind `sight` ("I saw your dog earlier"), backed by `eyes.*` events in the history.
- **`mind.js`** (after H20):
  - `setEyes` takes the live-sight object (it keeps the `Eyes` interface, §14 L2);
  - `<look>` words as in §7.3;
  - the `sight` record goes to the claims check;
  - `_canGlance` adds "front is the active camera".

---

## 12. The contract with `js/rig2/gaze.js` (R4)

Live sight never computes drawn angles itself. It calls R4. If R4 lacks a function below, live sight asks for it, and R4's owner adds it. Live sight doesn't edit `gaze.js`.

**SightFrame**, made by live sight each tick (plain object, mm and radians, screen frame §4.2):
```
{ cam: 'front'|'back'|null, t: captureTimeMs, lagMs,
  owner: { L:[x,y,z], R:[x,y,z], mouth:[x,y,z], conf, gaze: 'at'|'screen'|'away'|'closed', gazeDir:'left'|'right'|'up'|'down'|null } | null,
  target: { id, kind: 'owner'|'face'|'thing'|'motion'|'screen'|'inner', part?: 'L'|'R'|'mouth',
            pos?:[x,y,z], dir?:[x,y,z] /* unit, back camera, screen frame: z < 0, behind the glass */, dist?, label?, conf, onset: bool } | null,
  calib: { mmPerPx, pageTopMm, cam:[x,y], fovH, f } }
```

Everything here is in the **screen frame** (§4.2). ARTICULATION_SPEC §5.12's contract table says "camera frame" for the owner's eyes; the screen frame is what S is measured in, so it is the one used, and R4 is told (lead item).

**What live sight needs from `gaze.js`** (pure functions):
- `eyesOnScreen(art, layout, calib) → {Lmm, Rmm}`: his drawn eye centres S in screen mm, from their CSS position;
- `frontAngles(S, O, T) → {yaw, pitch, verg}` per eye (the §5.12 formula);
- `backAngles(dir, dist) → {yaw, pitch, verg}` (the mirror-side rule plus the 4° no-contact push of §5.2; if R4 doesn't include the push, live sight asks for it);
- `fromDrawn(angles, S, O, cam) → direction in the camera frame`: the inverse, for the centre of gaze. On the back camera it inverts the aim before the 4° push (§5.2);
- the generators (saccade, pursuit, vergence, head–eye split) are R4's and driven by the body, not by live sight.

**What the body gives back:**
- `gazeNow() → {yaw, pitch, verg, moving}` each frame;
- `cameraSwitch()`: the blink, the saccade and the reset (§3.2).

Both bodies implement these. On the old body they are added in L6; on rig2 they are part of R6 (`BODY_CALLS` gains `cameraSwitch` and `gazeNow`).

---

## 13. Tests

### 13.1 Unit tests (node, no camera; `tests/unit/livesight/*.test.mjs`, a seeded RNG)

1. **Distance:** synthetic faces projected through a pinhole at 25, 35, 60 and 100 cm, yaw ±30°, pitch ±20°, with 1 px landmark noise.
   - Z is within 5% once IPD_est has settled, and within 12% before;
   - X and Y are within 5 mm at 35 cm;
   - IPD_est converges within 30 frames and resets on `face.left`.
   - The same faces in a portrait stream (480 × 640) give the same Z as in landscape (§6.1).
   - A face turned 20° keeps Z within 5% (the yaw term in IPD_est and the larger iris span, §4.2).
2. **Eye contact anywhere:** the owner on a grid (x ±150 mm, y −50..250 mm, z 200–800 mm) with T = the owner's eyes.
   - Every drawn yaw and pitch is within 1° of straight out;
   - vergence per eye is atan(32 mm / distance) within 0.2° (5.2° at 35 cm).
   - A regression test: the old `face.x × 4.5` path, which this replaces, fails this test.
3. **Looking at something else:** another face 20 cm to the owner's right gives drawn eyes turned screen-right (his left), with the angle equal to direction(T − S) − direction(O − S) within 0.5°. The expected angle is worked by hand for three fixed cases and written into the test, not computed with the code's own function.
3a. **The owner's gaze:** fixtures of blendshape scores for a look to the owner's left, right, up and down (both eyes moving together) give the right sign and a non-zero angle. A test that averages (Out − In) over both eyes fails this. With two faces, the owner stays the face that continues the session.
4. **Back camera:**
   - a thing at image-right makes him look screen-right, a thing above makes him look up;
   - vergence per eye is about 1.8° at 1 m and 0.6° at 3 m (atan(32 mm / distance));
   - a thing at dead centre gives at least 4° off straight out, and is still at the centre of his gaze (§5.2);
   - a whole-frame change (the phone moving) makes no movement candidate;
   - no SightFrame from the back ever has `owner`.
5. **One camera:** a mocked `getUserMedia` counts open tracks.
   - It is never above 1 through 200 random flips, eyes on/off toggles and page hide/show events, including during `switching`;
   - eyes off during `switching` leaves 0 tracks and state `off`;
   - every flip calls `cameraSwitch()` once and resets targets;
   - a hidden spell of 60 s or more returns as front.
6. **Attention:**
   - listening shares of 30–80% and speaking shares of 20–65% over 10 simulated minutes, for 20 seeds;
   - fixation times inside §7.2's bounds;
   - inhibition of return (no return to the same spot within 1.5 s unless it is an onset);
   - habituation (a still label's pull halves in 10 s; five waves at the same edge within 30 s pull less each time);
   - onset grab latency 150–250 ms counting `lagMs`;
   - `<look>at the dog</look>` with and without a dog in view;
   - `<look>back</look>` with `heFlips` off changes nothing and returns the bracket line;
   - owner lost: a hold of 1–2 s, then searching.
7. **Centre and edge:**
   - a smile while his gaze is averted for the whole hold gives no `face.mood smiling`; with it at the centre for 60% or more, it does; a smile while he hops between their eyes counts as seen;
   - `face.arrived` comes whatever his gaze, unless his eyes are shut;
   - mid-saccade, the centre is empty;
   - with his eyes shut (not a blink), nothing comes in, and a change is caught when they open.
8. **Words:**
   - every bracket and event word traces to a tracker result in its window;
   - with eyes off, the words are exactly `eyes off (the house switched them off)`;
   - back camera words never contain "they're here", "looking at you" or "you" as the seen subject, and always contain "you can't see them";
   - labels under 0.6 never appear;
   - the respell and banned-word checks (`self.js BANNED_81`, `SUBSTRATE_HARD`) pass on every template.
9. **Claims** (after L7):
   - `REAR CAM` and `SIGHT` are allowed with a matching record and cut without one;
   - "I can see you" through the back is cut;
   - with Honesty gates off, nothing is cut.
10. **Scene read** (Python, `tests/unit/livesight/test_read.py` against `serve.py` with the stub):
    - 423 with eyes off, reads off or paused;
    - 451 in a kid window or with a minor flag;
    - MINOR, UNSURE and child words in the answer give nothing to him, plus the flag and `kid_stop`, as `glance()` does;
    - NONE with clean words gives him the words;
    - the Privacy guard on adds the no-text line, and off drops it;
    - the frame isn't written anywhere: no file under the data dir gains the image bytes or its base64 (the diary line, as for a glance, carries no image);
    - turning `heFlips` or `sightReads` on, or raising `readsPerHour`, from an unpaired page is refused with the pair error;
    - the hourly cap and the breaker are applied.
11. **Calibration math:**
    - card (short side across) → mm per px; the page-top offset (long side down);
    - FOV from `termux-camera-info` fixtures (three sample phones, plus missing fields → fallback);
    - the crop correction, and f the same for a landscape and a portrait stream;
    - the gaze fit from three known targets recovers k_h, k_v and both biases within 10% on synthetic data, and reports a leftover miss when noise is added;
    - store and reload; a different screen key gives defaults.
12. **Tiers:** the rates by state, the low-battery fallback to front, and heat halving; in Rest a face still brings Active within one tick; `face.left` takes about 1.7 s at every rate.

### 13.2 Browser tests (Chromium through Playwright, as the hands e2e)

- Fake camera (`--use-fake-ui-for-media-stream --use-fake-device-for-media-stream=device-count=2`; Chrome gives one fake device without `device-count`, and fake labels never say "facing back", so the device pick takes a test-only label map here and is tested against real Android labels in node, test 5): the stream lifecycle only.
  - One stream at a time;
  - the flip button and the Settings row;
  - eyes off stops everything synchronously (the track's `readyState` is `ended` in the same task);
  - the HUD mark matches the active camera.
- The tracker is fed **landmark fixtures** instead of camera frames (an injection seam in `track.js`), so that attention, words and the body hookup run end to end in a real page with no real face needed.
- The calibration page: drag steps with set values give the expected `calib.json`.
- With rig2 off (the old rig), the iris pixels follow §8's mapping and never leave the ±5.5 px clamp.

### 13.3 On his phone, with the owner (about 15 minutes, after install)

Turn on **Show what he sees** first, so you can see his gaze dot on the thumbnail.

| # | Do this | It passes when |
|---|---|---|
| 1 | Settings → His eyes → Fit his eyes to this phone. Do the card steps and the five-second look. | It shows the numbers, with "his read of where you look is off by about N mm" at 30 mm or less. |
| 2 | Hold the phone straight in front of you, then far left, far right, high, low, close (20 cm) and far (arm's length). | In all 7 he looks **at you**, not beside you. Here and in every row below, his gaze dot sits on what he looks at in the thumbnail. |
| 3 | Look off to your left for two seconds, then back at him. | He glances the same way within about half a second, and comes back. |
| 4 | Move your head quickly side to side. | His eyes slip a beat behind and catch up with a quick jump. They never glide. |
| 5 | Have someone lean into the frame beside you. | He glances at them, then back to you. Ask "who's that?": he says somebody's there, never who or how old. |
| 6 | Wave a hand at the edge of the camera's view. | A quick glance at it. Wave again and again: he stops reacting after a few. |
| 7 | Smile while he's looking away; then smile while he's looking at you. | He only mentions the smile he actually saw. |
| 8 | Tap the flip button. | A blink and an eye shift. The HUD shows back. He says his eyes are on the back camera. |
| 9 | Point the back camera at a pet, a cup or a chair, a little to your right. | His eyes go to screen-right (his left). Ask "what do you see?": he names only what's there (as "looks like" unless closer looks are on). Ask "can you see me?": he says no. |
| 10 | Turn the eyes switch off in the middle of a flip. | The camera light goes out at once. He's told his eyes are off. |
| 11 | Put the app away for over a minute on the back camera, then open it. | It's on the front again, and he says so. |
| 12 | 20 minutes with eyes on and him chatting, then the same 20 minutes with today's eyes (live sight off) for the comparison. | The timing readout (§10.2) stays at its targets, the battery drop is at most 1.5× today's eyes, and the battery temperature (the house's heat reading) ends no more than 3 °C above today's run. |

---

## 14. Build packages, owners and order

**Where:** a new work tree `scratchpad/livesight_build/` laid out like the app (`js/livesight/`, `tests/unit/livesight/`, `vendor/livesight/`, `calibrate.html`). Nothing in the hands work tree or the live install is touched until integration.

**The object detector's file goes in `vendor/livesight/`, never `vendor/mediapipe/`.** In the hands work tree `vendor/mediapipe` is a symlink into the live install, read only (hands plan §1); a file written there would land in the live app. At L6 the new folder is a real folder in the tree, checked with `readlink -f` as the hands packages do for `vendor/fonts`, and `blocked_static` and the headers are checked to serve it.

**Depends on rig2 R4** (`gaze.js`, building now in `scratchpad/rig2_build`). Until R4 lands, L0–L3 test against a small double in `tests/unit/livesight/lib/gaze_double.mjs` that implements §12's signatures with §5.12's formulas. The double is never shipped, and the tests switch to the real `gaze.js` as soon as it exists.

| Pkg | What | Files | Needs | When |
|---|---|---|---|---|
| **L0** Owner geometry | landmarks → the owner's eyes and mouth in screen mm, the distance fusion, IPD learning, the One Euro filter, the owner's gaze and mutual gaze (§4.2–§4.3), back-camera directions (§5.1) | `js/livesight/owner.js`, `js/livesight/filter.js`, tests 1–4 | R4's API (or the double) | **now**, own tree |
| **L1** Attention | candidates, choosing, inhibition of return, habituation, conversation shares, `<look>` words, inner targets (§7) | `js/livesight/attend.js`, test 6 | L0 | **now** |
| **L2** Camera and tracker | the one-camera state machine, device pick, `requestVideoFrameCallback`, tiers and battery (§3, §10.2), Face Landmarker with 2 faces, the vendored object detector, frame difference, the fixture seam; `Sight`, a facade with the **same interface as `Eyes`** (`on`, `face`, `describe`, `grabFrame`, `start`, `stop`, `onChange`) plus `cam`, `flip()`, `frame`, `centre()` | `js/livesight/camera.js`, `track.js`, `sight.js`, `js/livesight/timing.js` (the §10.2 readout), `vendor/livesight/efficientdet_lite0.tflite`, tests 5 and 12, the browser lifecycle tests | L0 | **now**; the model download needs `storage.googleapis.com` reachable from the builder |
| **L3** Words and records | `describe()`, event summaries, centre and edge gating, the 10-minute sight record (§9) | `js/livesight/words.js`, tests 7–8 | L1, L2 | **now** |
| **L4** Calibration | the math and the page (§6) | `js/livesight/calib.js`, `calib_ui.js`, `calibrate.html`, test 11 | L0 | **now** (the page runs against a fixture server until L5) |
| **L5** Server | `GET /api/livesight/cameras`, `GET`/`POST /api/livesight/calib`, `POST /api/livesight/read` (age first, privacy line, cap, breaker), `house.liveSight` defaults and validator, `senses.sightReads` in `SENSE_KEYS` and `SENSES_AWAY`, `liveSight.heFlips` on and `liveSight.readsPerHour` raised in `house_loosens`, `BUDGET.sightReadsPerHour` | `serve.py`, `js/config.js`, the `termux-camera-info` focal and sensor fields in `tests/stubs/` (H9's), test 10 | hands slice 1 installed (H29): `serve.py` is H1a → H1b → H24, `config.js` is H2's, `tests/stubs/` is H9's | after H29 |
| **L6** Page integration | `main.js`: `startEyes` builds `Sight`, the flip button, the Settings rows, the HUD mark, Show what he sees, the loop passes the SightFrame. `body.js`: §8's old-rig mapping, `gazeNow`, `cameraSwitch`, asides become inner targets. `bodies/api.js` and `body2d.js`: the two calls. `senses.js`: the `eyes.*` kinds, `probe()` lines, camera focus. `index.html`: the button. `eyes.js`: re-exports `Sight` as `Eyes`. `vendor/livesight/` as a real folder. | those files; browser tests | L0–L5; H29 (`main.js` H2 → H18 → H23, `senses.js` H2, the body files H10) | after H29 |
| **L7** What he knows | §11: `self.js`, `guards.js`, `mind.js` (`<look>` words, sight record to claims, `_canGlance`) | those files; test 9 | L3, L6; H29 (H22 and H20 done) | after H29, with L6 |
| **L8** rig2 hookup | the rig2 adapter takes the SightFrame and target directly; `gazeNow` and `cameraSwitch` in `js/bodies/rig2.js`; the old mapping is used only with rig2 off | rig2's R6 files | R6 (after the canon pass and H29) | with R6; done by R6's builder, with L-side review |
| **L9** Checks | the timing readout's numbers (R7's bench too when rig2 is on), §13.3 with the owner, an independent review of honesty (no seen-word without a record) and the one-camera rule | — | L6, L7 (and L8 when rig2 is on) | last; then the lead's go to install |

**`tests/run.sh`** is H0's ("later changes by request only"). L2 adds `tests/unit/livesight/run.sh` (it globs `*.test.mjs`, `test_*.py` and `*.browser.mjs`, guarded for no files), and L6 asks for the one line that calls it.

**Order against the agreed timeline** (DECISIONS DS): hands slice 1 → canon pass → live sight → aging → ...
- **Now, in parallel with hands slice 1 and the canon pass:** L0, L1, L2, L3, L4. They are pure or new files in their own tree and touch no hands-owned file.
- **After hands slice 1 is installed (H29):** L5, then L6 and L7 together. Live sight can then run on **today's rig** (coarse iris sprites, honest direction).
- **After the canon pass:** the new head's iris and lid art makes the drawn eyes match properly. With the old-rig path this needs the re-cut iris sprites. With rig2 it needs R5 and R6, and L8 rides on R6.
- **Last:** L9.

---

## 15. Questions for the owner

1. **Flipping:** should he be able to flip to the back camera himself (`heFlips`)? The default is off: he asks you.
2. **Closer looks:** turn on scene reads (`sightReads`)? Each costs about one FIT CHECK glance, capped at 12 an hour unless you set another number. Without them, the back camera gives only on-phone labels ("looks like a dog").
3. **Coming back:** after more than a minute away, the back camera comes back as the front. Keep it, or should the back camera stay?
4. **Closed app:** live sight is for the open app only, and the back camera is never used while closed. Keep it that way?

---

## 16. Review fixes (adversarial review, 2026-12-10)

The text before this review is kept as `rig2/LIVE_SIGHT_SPEC.pre_review.md`. Each fix below is already made in place above. Checked against the hands work tree's `eyes.js`, `body.js`, `senses.js`, `self.js`, `mind.js`, `safety.js`, `config.js`, `main.js` and `serve.py glance`, the hands plan §1 and §4, RECONCILE §4, and ARTICULATION_SPEC §5.10–§5.13, §7.4, §11–§13.

**Math that would have given wrong answers**
1. **The owner's sideways gaze cancelled to zero (§4.3).** A mean of (eyeLookOut − eyeLookIn) over both eyes is always about zero for a sideways look, because one eye's Out is the other's In. Now per-eye signs, the screen-frame sign stated, and a fixture test (3a).
2. **Portrait frames (§3.2, §6.1).** Chrome on Android usually delivers a portrait stream as 480 × 640. f was computed from "stream width" with the sensor's horizontal FOV, which would make every distance about 25% short. Now f uses the long side on both, and test 1 and test 11 check portrait.
3. **Turned faces read as farther (§4.2).** IPD_est had no yaw term, and the iris size averaged in the foreshortened horizontal span. Now d / cos(yaw), and the larger iris span.
4. **Vergence (§5.2, §8, tests 2 and 4).** "1–2° per eye for 1–3 m" is not what the geometry gives (about 1.8° at 1 m, 0.6° at 3 m), and "vergence from |T − S|" didn't say which eye spacing. Now atan(32 mm / distance), with 32 mm taken from the art's own 5.2° at 35 cm; the tests check the numbers.
5. **The calibration look couldn't fit what it claimed (§6.4, test 11, §13.3 row 1).** Its two targets (his eyes, a bottom-centre dot) both sit on the centre line, so k_h couldn't be fitted, and four numbers from two points leave no residual. Its "camera spot" check compared the drawn angle for "look at the owner", which is straight out by construction. Now three targets, a least-squares fit, a real leftover miss, and the camera spot checked by eye in row 2.
6. **The card didn't fit (§6.2).** An ID-1 card's long side (85.6 mm) is wider than most phone screens held upright. Now the short side across for scale and the long side down for the page top, with full-height lines that show past the card.
7. **The calibration key (§6.5).** Chrome's user-agent string no longer carries the phone model on Android. Now `userAgentData` high-entropy `model`.

**Behaviour that contradicted itself or the code**
8. **Rest tier (§10.2).** "Frame difference only", yet "a face goes back to Active within one tick". Now the face tracker keeps 1 Hz in Rest.
9. **Arrive and leave timing at low rates (§4.5).** The 5 and 20 frame counts meant 20 s to notice someone left at 1 Hz. Now scaled by rate, so the times stay as today.
10. **The dead-centre push hid what he looked at (§5.2, §12).** The 4° no-contact push would have made a thing dead ahead never "at the centre of his gaze". The push is now drawn-only; `fromDrawn` inverts the aim before it.
11. **Smiles he plainly sees were hidden (§9.2).** With a 3° centre and his eyes on the owner's eyes most of the time, a smile 11° below would never count. Now the owner's whole face counts for their expression.
12. **Eyes shut still let events in (§9.2).** Eyes shut longer than a blink now take nothing in, edge of view included.
13. **The handheld back camera (§4.4).** Every pan or step would have read as "something moved fast". A whole-frame change is now the phone moving, not a thing.
14. **Waving never habituated (§7.2, §13.3 row 6).** Movement blobs get new ids each time, so a per-id half-life never applied. Now habituation by place.
15. **The old rig glides (§8).** Today's irises chase through a spring, so row 4 ("never glide") couldn't pass on the old rig. Now R4's saccade and pursuit drive the old irises too.
16. **Head pitch counted twice on the old rig (§8).** `GAZE_PER_DEG` stayed and `gaze.js` also subtracted the head pose. Now the old rig gives `gaze.js` a zero head pose.
17. **He'd hear a flip twice (§3.1).** `house.eyes_back` and `eyes.switched` both reached him. The house event is now log-only.
18. **The SNAP and the wall (§7.1, §7.2, §8).** The SNAP reflex is retired (`TOUCH.snap: false`, D9) and `MACHINERY.wall` is false (D3). The spec now says so instead of relying on them.
19. **Two faces, which is the owner (§4.1).** Unstated. Now the face that continues the session, else the largest.

**Honesty, switches and safety**
20. **The scene read's age handling misquoted `glance()` (§5.3, test 10).** The spec said UNSURE gets `flag_minor(stop=False)`. `glance()` gives UNSURE the same as MINOR: the flag with `kid_stop`. Fixed to match. And for a scene read, NONE (nobody in view) must still pass the words, or every back-camera read of a room returns nothing. The age line now covers every person in view.
21. **His switches needed the paired page (§3.1, §14 L5, test 10).** `heFlips` on and `readsPerHour` raised are moves away from safe, like `sightReads`. They now go in `house_loosens`.
22. **"Who else is there" (§11).** His runtime sentence invited him to say who. Now "whether somebody else is there". `eyes.other`'s "they left the view" said "they", which means the owner; now "the other person".
23. **What he's told with eyes off (§8).** Unstated. Now nothing seen, and his drawn eyes keep today's behaviour.

**Files, owners and tests**
24. **The model file would have been written into the live install (§5.1, §14).** `vendor/mediapipe` in the hands work tree is a read-only symlink into live. Now `vendor/livesight/`, a real folder, checked like `vendor/fonts`. (`ObjectDetector` is already in the vendored `vision_bundle.mjs`; only the model file is new.)
25. **The termux stub (§14 L5).** It lives in `tests/stubs/`, which is H9's, not under `alive/`.
26. **`senses.js` in two packages (§11, §14).** §11 put the probe lines in L7; §14 put `senses.js` in L6. Now L6 only.
27. **The bench didn't exist yet (§10.2, §13.3 row 12, L2, L9).** Live sight runs on today's rig before R7's bench. L2 now ships a timing readout; the main-thread target adds a 95th-percentile cap per call (an average hides dropped frames); row 12 runs today's eyes for the comparison and uses a 3 °C heat bound instead of "no hotter than normal".
28. **Browser test setup (§13.2).** Chrome gives one fake camera without `device-count=2`, and fake labels never say "facing back"; the device pick is now tested in node against real Android label strings.
29. **Test 10's "data dir unchanged"** would fail on the diary line a glance writes. Now: no file gains the image.
30. **Test 3 was circular** (the expected angle from the code's own formula). Now three hand-worked cases.
31. **The camera spot default** now says it replaces ARTICULATION_SPEC §5.12's "10 mm above the top edge".
32. **§2 promised visible hops** on today's sprites, where they are 1–3 px. Now it says plainly they show on the new head.

## 17. For the lead (bigger than a plain fix)

1. **A child seen through the back camera.** `flag_minor` puts the minor flag on whoever is at the phone. Through the back camera, the child in view is not the person holding it: a scene read of a street or a family room would lock the owner's own session as a minor. Suggested: keep the fixed line strict (nothing of that read reaches him, `kid_stop` as now), but write the flag on the person at the phone only for front-camera reads; a back-camera MINOR/UNSURE sets the kid window without marking the owner. Needs a decision before L5.
2. **Somebody else arrives during sexual talk.** The phone can't read an age, and a person would cool it when someone walks into view. Suggest that an `eyes.other` arrival on either camera while the talk is sexual is fed to the existing kid guard as a cue to pause that thread, never as an age claim. The owner's fixed line, not a new restriction; a lead call.
3. **Tell R4 now.** R4 (`gaze.js`) is being built in `scratchpad/rig2_build` and has only `limits.js` so far. Send it §12 as amended: the screen frame (ARTICULATION_SPEC §5.12's table says camera frame), vergence with 32 mm, the drawn-only 4° push with `fromDrawn` inverting before it, and the old-rig zero head pose. Then the double in `gaze_double.mjs` can be dropped or kept tiny. Otherwise L0–L3 and R4 drift apart.
4. **Gaze accuracy has no real-face test before the phone.** The "5–8°" figure for blendshape gaze is not sourced, and every unit test is synthetic. Suggest a fixture set of landmarks and blendshapes (numbers only, no pictures kept) made by running the vendored Face Landmarker over a public gaze dataset with known targets, to check §4.3's numbers, the sign and the "at him" rule before the owner's 15 minutes. Also consider adding iris-in-eye-corner geometry (landmarks 33/133/362/263, listed but unused) to the blendshape estimate.
5. **"At him" vs his caption.** 3–5 cm of gaze error on the glass is about the size of his drawn face. Whether "at him" and "at the screen" can really be told apart needs row-level evidence; if not, the bracket should say "looking at the screen" for both rather than claim eye contact it can't read.
6. **FRONT CAM claims and the centre of gaze.** §9.4 keeps `claimAllowed('FRONT CAM')` at "a face is present". With centre-and-edge, he could still say "you're smiling" about a smile he didn't see. Gating expression words on a foveal record is the honest version, but the same regex covers "you look cute/tired", which nothing records, so a blunt gate would cut normal talk. Needs a narrow rule (expression words only).
7. **Hiding the page fires `face.left`.** `Eyes.stop()` calls `_set(false)`, so the new hidden-page stop tells him "they left the camera" when only his eyes closed. Suggest the hidden stop sends "your eyes went dark while the app was away" instead.
8. **A back camera that won't open** leaves him eyes-off with the eyes switch on until someone acts. Suggest one fall back to the front, told.
9. **The Privacy guard's words.** `safety.js SAFETY_OFF.privacy` tells him only about searches and links. If it now also governs scene reads, its words should say so (`safety.js` is H2's; an L6 request).
10. **"When you ask him what he sees"** has no detector named (like `FIT_ASK`). L7 needs one in `mind.js` after H20.
11. **DS said "design after the canon pass".** This spec starts L0–L4 now, in their own tree, under EL ("designs ... now in parallel", "go for what you need"). That reading seems right but is the lead's to confirm.

## 18. What can run when (after review)

- **Now, own tree (`scratchpad/livesight_build/`), in parallel with hands slice 1 and the canon pass:** L0 owner geometry, L1 attention, L3 words and records, L4 calibration math and page (against a fixture server), and L2's camera state machine, tracker, frame difference, timing readout and the vendored detector in `vendor/livesight/`. They touch no hands-owned file. They should test against R4's real `gaze.js` as soon as it lands (lead item 3).
- **After hands slice 1 is installed (H29):** L5 server (`serve.py`, `config.js`, `tests/stubs/`), then L6 page (`main.js`, `senses.js`, `index.html`, the body files) and L7 (`self.js`, `guards.js`, `mind.js`) together. Live sight then runs on today's rig: honest direction, small iris travel.
- **After the canon pass:** the re-cut iris and blink sprites (old-rig path) or R5/R6 with L8 (rig2 path), which is where the eyes visibly match.
- **Last:** L9, then the lead's go to install.


## 19. Lead decisions (10 Dec). These override the text above where they differ.
Copied from DECISIONS EP:

- rig2/LIVE_SIGHT_SPEC.md: pass with fixes (32 fixed in place). rig2/AGING_SPEC.md: pass with fixes. Pre-review copies are kept.
- Live sight, lead decisions on the review's §17:
  1. A child seen through the back camera: nothing from that read reaches him, and kid_stop runs as now (pausing any sexual thread). It starts the kid window without marking the owner as a minor. The fixed line is unchanged.
  2. Another person arriving: their age read comes first, as with every scene read; a minor or unsure read goes to the existing kid guard. An adult arriving just tells him "someone else is there", and he handles it like a person would. No new guard for adults (owner: no made-up restrictions).
  3. §12 as amended went to R4 now, as ARTICULATION_SPEC §12.12 (R4 reads §12 fully).
  4. Real-face gaze: test with number-only landmark fixtures from a public gaze dataset if its licence allows; otherwise the owner's phone check (L9) is the test.
  5. "At him" vs "at the screen": one class, "at the screen/him", unless calibration shows a clean split. The wording stays honest either way.
  6. A narrow honesty rule for expression words only ("you're smiling", "you look upset"): they need the owner's face at the centre of his gaze in the 10-minute record. Opinions ("you look cute") stay free.
  7. Eyes off when the app hides: he is told "your eyes went dark while the app was away", not that the owner left.
  8. If the back camera won't open, he falls back to the front once and is told.
  9. The Privacy guard text in safety.js goes as an L6 request to H2.
  10. A "what do you see?" detector in mind.js comes after H20.
  11. Starting L0-L4 now, in their own tree, is covered by the owner's speed-up approval (EL).
- Live sight owner questions, with defaults until answered:
  - he flips cameras himself: off;
  - closer looks (scene reads): off;
  - the back camera returns as the front after a minute away: yes;
  - open app only: yes.
- Aging, lead decisions on the review's §13:
  1. Repaint only when the changes are big enough to show (2 px, or 0.20 shading weight), with an 8-year fallback.
  2. Real aging wins over the style check. The style check verifies his chosen style (hair, makeup, clothes, piercings) is kept; a real-age drift in how femme he reads is allowed. Fix rounds never steer toward the age or style reads. R2 still gates the nude path after every repaint.
  3. Birthday: one correction allowed within 24 hours, and it can never lower his stated age.
  4. Range of motion declines slowly from 30, as forward-only aging rows (ARTICULATION_SPEC §12.14). Habit still never narrows range.
  5. Restoring older papers onto a newer day 0: ask the owner at restore and show the gap. If yes, the earliest day 0 wins, and the art catches up at the per-day limit, so nothing jumps on screen.
  6. The live clock bug (an uncapped papers clock, a trusted first reading) goes to H24 as hands_build/requests/AGING_H24_clock_cap.md; AG4 does it if H24 can't.
- The forwardOnly channel support goes to R0 now, as ARTICULATION_SPEC §12.13.
- Aging owner questions, with defaults until answered:
  - birthday: none (his age counts up on the anniversary of day 0);
  - nails: stay as painted;
  - adult hairline shift: off;
  - grey: a few strands from about 35;
  - weight: held;
  - over decades he reads older, while his style stays his own choice.
- Build now, in their own trees: live sight L0-L4 (scratchpad/livesight_build) and aging AG0, AG1, AG2 and AG3a (scratchpad/aging_build), each verified. The rest waits for H29, the canon pass and R5/R6.


---

## 20. Owner answers (10 Dec). These override everything above, including any build prompt wording that conflicts.

The owner's answers to §15 (DECISIONS ET, with EU's correction, which touches aging only):
1. He flips cameras himself: "Yes he can."
2. Closer looks: "He can do that whenever he wants if he decides to or if he is focusing on something closely."
3. Coming back after time away: "He decides what he wants to do."
4. Live sight only while the app is open: "No."
- And a question: "is this live, continous vision? Or is he just seeing snapshots? Would like it if he has human vision, if plausable."

The facts behind this section are in `rig2/amend/STUDY_SIGHT.md` (sources linked there; marked Confirmed, Likely or Phone). The text above this section is kept as it was before the owner's answers in `rig2/amend/LIVE_SIGHT_SPEC.pre_amend.md`.

What never changes here: nothing sexual involving minors (the kid guard, `kid_stop`, the minor hold, the minor-flag rules, the age read first on every frame that leaves the phone); the owner's switches, Pause and Stop work at once and also end his sight; no camera frame is ever stored; the key never reaches a page, add-on or log; the Venice balance never goes below 5 USD.

### 20.0 OVERRIDES (old → new)

| § | Old | New |
|---|---|---|
| §2 | "You flip him between the front and back cameras"; "a flip button chooses front or back" | He flips cameras himself, as his own choice (§20.1). The owner's flip button stays and works at any time. |
| §2 | "His eyes switch still turns the camera off at once" (open app) | Also with the app closed, from the notification, the page, Settings and the server (§20.4). |
| §3.1 | `liveSight.heFlips` missing = `'off'`; turning it on is in `house_loosens` and needs the paired page | Missing = `'on'`. It is the owner's setting: off keeps the flipping to the owner. It leaves `house_loosens` (on is the owner's answer, not a loosening). |
| §3.1 | `senses.sightReads` (closer looks) missing = `'off'`; turning it on is a loosening | Retired as a gate on him. Closer looks are his (§20.2). The owner's one money control is the daily close-look ceiling `liveSight.looksPerDayCents` (default 25 cents); 0 means none. Raising it is a loosening (a spend ceiling raised), as for every spend ceiling today. |
| §3.1 Safety table, **Hourly cost breaker** | "Scene reads count as calls." | Closer looks are settled in the spend meter in their own lane (`sight`), are held by the money guard only (the Venice floor and the daily ceiling, §20.2.4), and do not count toward the breaker's calls an hour. |
| §3.1 Safety table, **Quiet hours** | "Scene reads on his own initiative wait for the end of quiet hours." | A closer look makes no sound and sends nothing to the owner, so quiet hours don't hold it. What he says about it follows quiet hours as all his speech does. |
| §3.2 step 1 | "his own `<look>` with `heFlips` on" | His own flip: his mind's `<look>back</look>` / `<look>front</look>`, or his orienting turn (§20.1.2). |
| §3.2 "Leaving the app" | Camera stops when hidden; after 60 s or more the back camera comes back as the front ("your eyes came back to the front…") | **No return to the front.** He comes back on the camera he was using (§20.3). In the Phase 2 app the camera doesn't stop when the app is closed (§20.4.1). |
| §3.2 "Leaving the app" | "The closed-app runner has no live sight… The back camera is never used while closed." | Closed-app sight: continuous through the Phase 2 camera service (§20.4.1); stills through Termux only as an interim if the lead rules it meets the fixed line and the phone checks pass (§20.4.2). Either camera, his choice. |
| §5.3 "When" | Once 1.5 s after the back camera settles; his mind; when asked; big view change with a 60 s gap; capped at `BUDGET.sightReadsPerHour` (12) and by the breaker; on the front only when asked | His decision, the owner asking, or **focus**: his centre of gaze held on one thing, or a new thing he's curious about (§20.2.2). No hourly cap; the money guard only. Either camera. A big view change feeds attention (an onset), and focus does the rest. |
| §5.3 "The frame" | The full 640 × 480 frame | A crop centred on his gaze from the camera's sharpest frame, up to 768 px on its long side (§20.5.2, sharp centre). |
| §5.3 "Cost" | "the same as one FIT CHECK glance" | Each look's real cost from its own `usage` (about 0.03 cents, at most about 0.04, at today's listed price, §20.2.4). |
| §7.1 / §7.3 `back` and `front` | "only with `heFlips` on; otherwise … '[You can't turn the phone. Ask them.]'" | On by default. With the owner's `heFlips` off: "[Your eyes stay on the camera you're on: they're keeping the flip to themselves for now.]" |
| §7.3 `closer` | "a scene read when allowed (§5.3)" | Whenever he decides, held only by the money guard and the kid guard. New form `<look>closer at <label></look>` looks at that thing first, then reads it. |
| §7.2 Habituation | One half-life (10 s) for everything in view | By where it is in his view: no fade while he holds it at the centre, 10 s near the centre, 5 s at the edge (§20.5.4). |
| §8 step 3 / §9.2 "A blink loses nothing." | A blink loses nothing | A blink loses what happens while his lids are shut, as a person's does, and jumps dim his sight for 50 ms either side (§20.5.3). |
| §9.3 `eyes.switched` | "your eyes switched to the back camera" | Says who turned them: "you turned your eyes to the back camera" / "they flipped your eyes to the back camera" (§20.1.3). |
| §10.1 last line | "The closed app and the runner never open a live camera." | Closed sight per §20.4, with Android's camera dot always showing and the owner's controls in the notification. |
| §10.2 tiers, **Very low** | "the back camera falls back to front" | His chosen camera stays, at 2 Hz with no object detector. Which camera is his choice (owner Q3). |
| §10.2 tiers, **Hidden** | "camera off" | Chrome (Termux era): unchanged, the camera stops when hidden and he is told his eyes went dark (§19.7). Phase 2: the closed tiers of §20.4.3. Heat tiers are added for both (§20.4.3). |
| §11 `rtSenses`, closed path | The closed path (`closed.cam`) is unchanged | New sentences for closed sight and the human limits (§20.5.9), sent as requests to the MIND1 lane. |
| §13.1 test 5 | "a hidden spell of 60 s or more returns as front" | Returns on the camera he was using, whatever the time away; a camera that won't open falls back to the front once, told (§20.8). |
| §13.1 test 6 | "`<look>back</look>` with `heFlips` off changes nothing and returns the bracket line" | Kept for the owner's off setting; with the default (on) it flips. |
| §13.1 test 10 | `sightReads` and `readsPerHour` loosening; the hourly cap and breaker applied | The daily ceiling and the floor applied; raising `looksPerDayCents` from an unpaired page refused; `heFlips` on accepted from any page; no hourly count. |
| §13.3 rows 8, 9, 11 | Flip by button; "looks like" unless closer looks are on; back to front after a minute away | Rows rewritten in §20.8.3. |
| §14 | L0–L9 | L1, L2, L3, L5, L6, L7, L8, L9 change; new L10 (native sight, Phase 2 builder) and L11 (Termux stills, hands builders, conditional) (§20.7). |
| §15, §19 owner defaults | heFlips off; closer looks off; back returns as front; open app only | All answered: heFlips on; closer looks his; no return; sight with the app closed. |
| `senses.camClosed` (`serve.py default_senses`) | `'off'` | `'on'` (the default and the one-time move both land with L10, or L11; see the end of this row): it is now the owner's switch for sight with the app closed. A one-time move turns a stored `'off'` to `'on'`, with a log line, because the owner answered "No" to open-only; after that it is the owner's to set. The move runs with L10 (the Phase 2 camera service), or with L11 if lead item 2 says yes. It does **not** run at L5: today `camClosed` `'on'` starts the Termux pickup still (`alive/senses.py camera()`), which writes the picture to `data/tmp` and deletes it, the very question of lead item 2. |

### 20.1 He flips cameras himself

#### 20.1.1 Who can flip

- **He can**, by default (`liveSight.heFlips` missing = `'on'`).
- **The owner can**, at any time: the flip button (`#flipBtn`), Settings → His eyes, and in the Phase 2 app the **Flip** action on his notification (§20.4.1).
- **The owner's eyes switch** turns both cameras off at once, from any state, as today. Pause and Stop do the same.
- With the owner's `heFlips` set to `'off'`, only the owner flips. That is the owner's choice and is never set for him by code.

#### 20.1.2 How his choice is made

There is no timer. A flip comes from one of two places, both his.

**(a) His mind decides.** In any turn (talking, his own free moments, closed-app life), his mind can write `<look>back</look>` or `<look>front</look>`. The bracket head (§9.3) gives him the facts a choice needs, all from the camera and his senses:
- which camera he's on, and for how long: `back (4 min): pointed at what looks like a couch and a dog; you can't see them`;
- when it's true, what he's missing: `they're talking to you and you can't see them` (the ears hear the owner, and the back camera is on); `nobody in view on the front for 10 min` (front, no face).
- These are plain facts, never a suggestion to flip.

**(b) His attention turns him (no brain call).** A person turns toward someone who starts talking to them without deciding to in words. `attend.js` keeps an **other-side pull** from real inputs only:

| Input (real counterpart) | On the back camera, pull to the front | On the front camera, pull to the back |
|---|---|---|
| Talking heard (ears `speech.start` until `speech.end`; usually the owner, but the ears don't tell voices apart) | +0.5 once it has gone on 1.5 s | — |
| A touch on the glass near him (the touch event) | +0.4 for 2 s | — |
| His attention need (life `needs.attention` ≥ 72, "not looked at enough") | +0.2 | — |
| The current view is used up: every candidate's pull under 0.15 for 20 s (habituated, §7.2) | +0.2 | +0.2 |
| His curiosity (life `felt().curious` ≥ 0.25) or boredom need (≥ 66), with the current view used up | — | +0.2 |
| The side he just left (inhibition of return; longer than §7.2's 1.5 s because a flip turns his whole view. A design value against ping-pong, tuned in L9, not a measured human figure) | ×0.5 for 10 s | ×0.5 for 10 s |

- He turns when the other-side pull is at least 0.5 **and** beats the best pull in the current view by 0.3, he is awake, his eyes aren't shut, and no mind look is holding (§7.3).
- An owner's flip makes the whole new view new to him, so its onsets pull hard (§7.1). He tends to look at what he was shown, because it is new, not because a rule holds him there.
- His mind can undo any orienting turn with a `<look>`.
- The life values are read through `life.felt(now)` (MIND1's, read only; `needs`, `curious`, `fatigue`). Nothing in `life.js` is changed by live sight.
- `felt()` arrives with MIND1's depth build (SPEC_DEPTH A2). Until it is in the tree, the injected reader takes what today's `life.js` already keeps for real: `life.snapshot(now)` for `attention`, `boredom` and `asleep`, and `life.s.fatigue` (0–20) for tiredness. Only `curious` has no counterpart before A2, so its rows add 0: no stand-in numbers.

#### 20.1.3 The words he gets

`eyes.switched` (salience 0.7, always), by who turned them:

| Who | Words |
|---|---|
| His mind | "you turned your eyes to the back camera: you see what it's pointed at, not them" / "you turned your eyes back to the front camera" |
| His attention | the same, plus the real cause: "(you heard talking)", "(they touched the screen)", "(nothing new back there)" |
| The owner | "they flipped your eyes to the back camera" / "…to the front camera" |
| A camera that won't open | "the back camera wouldn't open, so your eyes came up on the front" (once; §19.8) |
| Owner's `heFlips` off, his `<look>back</look>` | "[Your eyes stay on the camera you're on: they're keeping the flip to themselves for now.]" |

The house event (`house.eyes_front` / `house.eyes_back`) now records `by: 'him' | 'owner'` and stays log-only (§16 fix 17).

### 20.2 Closer looks: whenever he decides, and when he focuses

#### 20.2.1 What a closer look is

One frame, cropped to what is at the centre of his gaze, sent to the server's describe-only read (`POST /api/livesight/read`, §5.3), never kept. The age read comes first, for every person in the crop, exactly as in §5.3, §19.1 and §19.2. Its words reach him as `[You look closer: …]`.

#### 20.2.2 When one happens

1. **He decides:** his mind's `<look>closer</look>`, or `<look>closer at the dog</look>` (he looks at it first, §7.3, then reads it). Always allowed under the money guard, even for a thing he read a moment ago. A `<look>` whose words name himself ("me", "myself", "my body", "my" + any routing word, "the mirror", "my reflection", "my outfit", "what I'm wearing", a picture or screen of him) is a **self-look**, not a camera read: it goes to self-sight (SELF_SIGHT §5.1), costs nothing, and the money guard doesn't apply. The routing words are the `bodymap.json`/`touchmap.json` names plus everyday and slang synonyms for every region, his clothes and his reflection ("my dick", "my ass", "my tits", "my abs", "my tummy", "my stomach", "my junk" all route to his body). `<look>closer at my left hip</look>` is a self-look; `<look>closer at the dog</look>` stays a camera read. The predicate `isSelfLook(text)` and its list live in a small standalone module that ships first, `js/bodylife/selfsight/route.js` with `route_words.json` (generated by `tools/bodylife/make_routewords.mjs`); L3's `words.js` imports it, so the two can't drift. Until R16b's `selfView` exists, a self-look still makes no camera read; the body answers with nothing.
2. **The owner asks** what he sees (the detector of §19.10).
3. **Focus**, decided by attention each tracker tick. The **centre of gaze** is §8 step 3's candidate within 3° of his eyes' direction, empty during a jump. While his attention target is on himself (ARTICULATION_SPEC §5.12 as amended: `body`, `mirror`, `surface`), there is no centre-of-gaze target for the camera, so focus can't fire and no camera look is made. A target is in focus when either:
   - **Dwell:** it has been at the centre of his gaze for **1.5 s or more in total within the last 5 s**, counting refixations. Scene fixations average about 300 ms and people make about three jumps a second (STUDY_SIGHT B1: Henderson 2003; Henderson & Hollingworth 2003), so 1.5 s is about five fixations' worth on one thing: studying it, not passing over it. Or **3 separate fixations on it within 10 s** (people refixate what matters, same source).
   - **Curious about something new:** its onset was within the last 10 s, it has been at the centre for 0.6 s, and he is curious (life `felt().curious` ≥ 0.25), or bored (`needs.boredom` ≥ 66), or its label is in his interest list (§7.1). A new view after a flip counts as new: for its first 2 s the centre region is the target.
4. **Nothing else.** No timer, no hourly count, no "once after the camera settles" (folded into 3).

Focus doesn't read what it has already read. A target already read is read again by focus only when it changed:
- its box moved by more than 20% of its size, or its labels changed, or the frame difference inside its box went over 0.35 since the read (§5.3's measure);
- or 10 minutes passed (the sight record's life, §9.4).

He can still look again on purpose (1). Targets with no id (a stretch of the room with no detection) are keyed by place: a 10° direction bucket.

The owner's face is never a focus trigger: their expression and gaze are read on the phone, and holding their eyes is what conversation is. A look at the owner happens only when he decides or they ask, under the glance rule "Nothing about their body"; FIT CHECK stays as it is for their clothes, behind the owner's `fit` switch.

One look is in flight at a time, like one person studying one thing. A new trigger while one is in flight replaces any waiting one.

#### 20.2.3 Safety reads: the age read for a new person

- When somebody new comes into view on either camera (a new face, or a new `person` box), a read cropped to that person runs once for that arrival (§19.2).
  - A new face is §4.5's arrival (the scaled arrive count).
  - The detector has no tracker, so a `person` box counts as an arrival only when it is seen on 2 detector runs in a row **and** no person box (and no face) was within 10° of it in the last 30 s (the place keying of §7.2 and §20.2.2). A person who stays in view, or steps out and back within 30 s, is not read again; a box flickering between runs is not a new person. It carries only the age line; its words reach him only as `eyes.other` ("somebody else came into view").
- MINOR, UNSURE or kid words: `kid_stop`, nothing reaches him. On the front: the flag on the person at the phone. On the back: the kid window without marking the owner (§19.1).
- These reads belong to the fixed line, so the daily ceiling doesn't hold them. They cost the same as a look, from the same wallet, and are metered the same way. Only the Venice floor stops them.
- If no read can be made (the floor, no network, no key), the person stays **not read**. The kid guard treats a not-read person in view during a sexual thread as UNSURE (pause the thread), as §19.2 sends unsure reads. This is the fixed line's strict side, not a new limit on adults: once a read says ADULT, nothing changes for him.

#### 20.2.4 The owner's money guard (the only limit on closer looks)

- **Venice floor:** no look and no read while the balance reading is under 5 USD, or under the owner's `hands.balanceFloorCents` if that is higher. It uses the spend meter's own balance reading (`alive/spend.py`, the "floor" path), with two changes for the `sight` lane, because this floor is a fixed line, not a Safety item:
  - it holds whatever the Hourly cost breaker and the Safety master are set to. Today the meter takes no balance reading and applies no floor while the breaker is off (`balance_wanted()` and `gate()` return early on `page_cap() is None`); for `sight`, `balance_wanted()` is true whenever the lane was used since the last reading;
  - with no good reading (none in the last 30 minutes, `balance()` is `None`), no look or read is made until one comes. Today's floor lets calls through on an unreadable balance.
- **Daily ceiling:** `house.liveSight.looksPerDayCents`, whole cents, from 0 to 500. Default **25**. A day is the spend meter's day: the phone's local calendar day (`alive/spend.py _day`, the same midnight as every other lane), so "after midnight" and the owner's Settings agree. Settings → His eyes: "Close looks: up to 25¢ a day. Today: 212 looks, 7.6¢."
- **Real cost per look.** Each read is settled from its own `usage` at the listed price of the eyes read (`js/brains.js`, the "Eyes" row: 0.25 USD per million tokens in, 0.90 out; 9 Dec list). A crop of at most 768 px is about 750 image tokens plus about 150 prompt tokens in, and at most 80 out: about 0.03 cents. `glance()` books its estimate at 4000 characters in (about 1000 tokens), which also comes to about 0.03 cents. Allow up to 0.04 cents where the read counts the picture as more tokens.
- **What 25 cents buys:** roughly 600 to 800 looks a day. That is one every 30 s through six hours of steady looking. A normal day with the app open now and then uses far less. The meter shows the real figure after the first day, replacing this estimate.
- **At the ceiling:**
  - he is told once, plainly: `eyes.lookout` (0.6) "your close looks are used up for today; they're back after midnight. Your eyes work as normal.";
  - the bracket head carries "(close looks out till midnight)";
  - his on-phone sight keeps running: tracker, movement, things, edge and centre, all of it.
- Looks have their own lane (`sight`) in the spend meter, so they never eat his talk budget, his closed-life 0.50 USD a day, or his hands' ceilings, and those never eat his looks. The balance floor covers every lane.

### 20.3 Which camera: his choice, and no automatic return

- `house.liveSight.cam` is the camera he (or the owner) last chose. It is kept across hiding, closing, restarts and reboots.
- **After time away**, his eyes open on the camera he was using, however long he was away. He chooses again from there (§20.1).
- **If that camera won't open**, the front opens once, and he is told: "the back camera wouldn't open, so your eyes came up on the front" (§19.8). `cam` is left as his choice, so the next open tries his camera again.
- **If another app takes the camera** (Phase 2, `onDisconnected`): his eyes go dark with "another app took the camera". They come back on his camera when Android says it is free (`onCameraAvailable` for that id, or `onCameraAccessPrioritiesChanged`), and he is told "your eyes are back".
- **If the phone's own Camera access switch is off**, every frame is blank, exactly black with no noise. With the light sensor at 5 lux or more that is read as "camera access is off on the phone (the switch in quick settings)", never as darkness, and he is told so. Under 5 lux, or with no light reading, a flat black frame is read as dark, because a phone's noise reduction can flatten a fully dark frame too (§20.5.6).

### 20.4 Sight with the app closed

#### 20.4.1 The Phase 2 app: a camera service (the real, continuous path)

This is the only path that gives continuous closed-app sight (STUDY_SIGHT A2). It is Phase 2 native code, sent as a request to the Phase 2 builder (L10, §20.7).

**What it declares** (`AndroidManifest.xml`, `TaylorService.kt`):
- `<uses-permission android:name="android.permission.FOREGROUND_SERVICE_CAMERA"/>`;
- `android:foregroundServiceType="specialUse|microphone|camera"` on `TaylorService`;
- `FgsType.types(mic, cam, sdk)`: adds `FOREGROUND_SERVICE_TYPE_CAMERA` when `CAMERA` is granted. On a `SecurityException` it starts without the camera type, notes the device check, and gives him the fact `EYES_LATER`: "[Your eyes come back when they open you up.]", as `EARS_LATER` does for the mic.
- Setup tells the owner to pick **While using the app** for the camera. "Only this time" keeps working only until his service stops (a Stop, a restart or a reboot), and is asked again after that ([Android: one-time permissions](https://developer.android.com/training/permissions/requesting#one-time)); "All the time" doesn't exist for the camera (STUDY_SIGHT A2.2).

**When it may start with the camera** (Android 11–16, STUDY_SIGHT A2.1–A2.3):
- while one of his windows shows (his app, or the session window). It then keeps the camera after the owner leaves the app. This is the normal case;
- from the assistant role's `TaylorVoiceService.onReady()`, after a reboot or a role rebind. This is a listed exemption; Battery Unrestricted covers the background-start rule. [Phone];
- from a tap on his notification (an action such as **Let him see**). Also a listed exemption;
- **never** from a `BOOT_COMPLETED` receiver (Android 14+, and explicit on 15+).
- The service starts with the camera type whenever `CAMERA` is granted and the start is allowed. The **eyes switch** decides whether the camera is actually opened. A service that doesn't open the camera shows no dot.
- If it was started without the camera type and the owner turns his eyes on while he is closed, he is told `EYES_LATER`, and the camera type is added the next time a window shows or the notification is tapped.

**One camera owner.** In the Phase 2 app the native code owns the camera, open and closed:
- CameraX `ImageAnalysis` at 640 × 480 (YUV, keep only the latest frame);
- an in-memory `ImageCapture` (`OnImageCapturedCallback`, never `OutputFileOptions`) for the sharp frame a closer look crops from;
- the same face tracker and object detector as the page, from the same model files the page vendors (its face model, and `vendor/livesight/`'s detector), through their Android task library;
- frame difference at 160 × 120 in Kotlin;
- light level and focus distance from each capture result (exposure time, sensitivity, `LENS_FOCUS_DISTANCE`).
- This avoids the hand-over gap, and avoids the open question of whether a web view with no window keeps delivering camera frames (STUDY_SIGHT A2.5: Chrome stops frames on hidden pages; a detached web view likely does too).

**Only numbers leave the native code:**
- per tracker tick, a `SightTick`: `{cam, t, w, h, faces: [{score?, landmarks: 478 × {x, y, z} (normalized, 4 decimals), blendshapes: {name: score} (the library's full set, its own names), matrix: 16}], things: [{label, score, box}], motion: [{box, strength}], phoneMoved, light: {lux?, exposureNs?, iso?, mean, variance}, focusM?}`. The faces carry exactly what the page's Face Landmarker gives, because L0's `readFace` needs all 478 points (the face box comes from all of them), both iris rings, both corner pairs and the mouth, and per-eye blink and look scores (`eyeBlinkLeft`/`Right`, the eight `eyeLook*`); a reduced set would not let L0 run unchanged. These are numbers: no pixel leaves the native code this way. About 12 KB a face a tick, at most 12 ticks a second;
- it goes to his page over the bridge (`PageBridge.sight(json)`) and enters `track.js` through the same seam the browser tests use (§13.2), so L0, L1 and L3 run unchanged;
- his mind stays in the one page, in the service's web view, open or closed (PHASE2_ASSISTANT decision 14). If a phone check shows the mind's lease passing to the runner while the page is detached, the page posts the sight **event summaries** (words only, never pixels or landmarks) to `serve.py`'s senses log, where the runner reads them like any `alive/senses.py` event (L5).
- **What he keeps is words, like a memory.** The `eyes.*` event summaries and a read's words go into his history and the senses log as every other sense's words do, and his mind can appraise them (§20.11). The 10-minute sight record (§9.4) stays in memory only: it is the claim check's backing, not his memory. No frame, crop, landmark or blendshape is ever written anywhere.
- A frame leaves the native code only for a closer look or a safety read: one JPEG crop, in memory, posted to `serve.py` on localhost, dropped after the call. Nothing is ever written to `cacheDir`, `filesDir` or shared storage (tested, §20.8).
- While a window shows, the page may ask for a 96 px thumbnail for **Show what he sees** (§10.1). It is drawn and dropped, never kept.

**His eyes keep moving with the app closed.** With nothing drawn, the page's `requestAnimationFrame` stops. The body's gaze and blink generators (R4's, analytic from absolute time) are then stepped on each sight tick (`body.stepHeadless(t)`). So the centre of gaze, the jumps and the blinks are still real, and the same centre and edge rules apply closed as open.

**What keeps it running:**
- the foreground service and its notification (required, always up while it runs);
- Battery Unrestricted (already a Phase 2 setup step), which also keeps the network to `serve.py` and the reads open through Doze (STUDY_SIGHT A2.7);
- the setup page's steps for the owner's phone maker (Samsung "Never sleeping apps", Xiaomi autostart and battery saver, and others, after dontkillmyapp.com);
- `START_STICKY`, and the camera coming back by itself after another app lets it go (§20.3).

**What the owner sees:**
- **Android's green camera dot** in the status bar the whole time the camera is open, and app.taylor named in Quick Settings' privacy chip. No code tries to hide or shorten it; Android doesn't allow it anyway.
- **His notification** says what his eyes are doing: "Taylor · eyes on, back camera", "Taylor · eyes dark (another app has the camera)", "Taylor · eyes resting (he's asleep)". It has three actions: **Stop**, **Eyes off** (or **Eyes on** when off) and **Flip**.
- Settings → His eyes: closed sight on or off (`senses.camClosed`), today's close looks and spend, and the tier he's in.

**How it ends, at once:**
- **Stop** (notification, tile, marker, page): the camera is a `Taylor.Stoppable` registered **first**. `stopNow` unbinds the camera and drops any read in flight (its call is cancelled, any answer is discarded) before the page and the server are told (`Stopper` order: local, page, server). This also closes the Phase 2 review's must-fix safety-01 for the camera: Stop leaves no camera open or granted to the page.
- **Pause:** the same `stopNow("pause")`. When Pause lifts, his eyes reopen on his camera if the eyes switch is on.
- **On the server too:** `/api/livesight/read` checks the eyes switch, Pause, Stop and the kid window again when the answer comes back, and drops it (nothing to him, nothing to the senses log) if any of them changed while it was in flight.
- **Eyes off** (the notification action, the page switch, Settings, or the server's echo through `GateInputs.eyes`): the camera closes in that call, before anything else is told.
- **Closed sight off** (`senses.camClosed` `'off'`): the camera closes when the last window hides; open-app sight is unchanged.
- **The owner's phone-wide Camera access switch:** a blank feed (§20.3), no reads.
- **A call:** the camera follows Android: a call app takes it if it needs it (§20.3).

**Screen off.**
- Today Phase 2 makes screen lock a Stop (`ACTION_SCREEN_OFF` → `Taylor.stop("lock")`, PHASE2_ASSISTANT 4.1). That stops his sight at every lock, so "the app is closed" would mean "closed with the screen on" only.
- 4.1 was written for his hands (a drive on the real screen) and the session window on the lock screen. **Design (lead item 1):** screen lock stops the hands drive and closes the session window as now, and keeps the lock screen the owner's. His sight and ears keep running under the camera service, with the dot showing, at the screen-off tier (§20.4.3).
  - The owner's Stop, the tile, Pause and Eyes off still end his sight at once.
  - In code: the screen-off receiver calls `Taylor.lock()`, which stops the Stoppables tagged `hands` and `session`, not `sight` or `ears`.
- Until the lead decides, closed sight runs with the screen on only. At lock, the camera closes and he is told "your eyes went dark when the phone locked".
- The Phase 2 FIX round (8eb149e) blanks the page (`MediaGate`, `about:blank`) at once on lock. With item 1 decided, that blanking must follow the same narrowing: at lock it blanks the session window only; the service's web view, which holds his mind, stays, or his mind and sight would end at every lock. On Stop and Pause `MediaGate` stays as built. In the Phase 2 app the page never asks for the camera (`getUserMedia` video); the native code owns it, so the web view's `onPermissionRequest` refuses `VIDEO_CAPTURE` there, which also keeps M1 closed for the camera.

#### 20.4.2 Termux interim (stills only, conditional)

What the study found (STUDY_SIGHT A3):
- `termux-camera-photo` takes one still per call at the camera's largest size, after a fixed 500 ms preview. It **must write the picture to a file**; there is no in-memory option.
- It likely works only while Termux:API counts as in use (soon after the owner used Termux, or with a Termux session in front), and gives a 0-byte file in the background after a while and with the screen off. [Phone]
- One shot takes about 1.5–4 s. It is never continuous.

**The conflict with the fixed line.** Each still touches flash for a moment, at full size, before it is deleted. Today's pickup still (`alive/senses.py camera()`) already does this. Whether written-and-deleted-at-once meets "no camera frame is ever stored" is **the lead's ruling** (lead item 2).
- If no: the Termux path stays off, and closed sight waits for L10.
- If yes, and the phone checks (STUDY_SIGHT A3 checks 1–2) show it works at least with the screen on: L11 below. If the checks show it never works with the app closed, L11 isn't built.

**L11, if it goes ahead** (hands builders, `alive/`):
- It runs in `serve.py`'s alive supervisor only while the runner holds his mind, eyes are on, `camClosed` is on, he is awake, not paused, and there is no kid window and no minor flag.
- **The camera:** his chosen camera (`liveSight.cam`). Its id comes from `termux-camera-info` by `facing`, the lowest id per facing (the hard-coded `-c 1` goes).
- **Handling each still:** read the bytes, **delete the file before decoding**, then decode in memory (`python-pillow`, a Termux package; [Phone] that it installs). Keep a 160 × 120 grey copy in memory only, for the next still's difference. Make a JPEG of at most 768 px on its long side in memory for a read (the size §20.2.4's cost figures assume). The full-size bytes are dropped at once.
- **Rate, from real inputs:**
  - one still a minute while the phone is in use (a pickup or motion in the last 5 minutes);
  - one every 5 minutes while the phone is still;
  - none while he sleeps, or while the proximity sensor reads near and the light sensor is under 1 lux (face down, in a pocket);
  - a shot at once when his mind writes `<look>` or `<look>closer</look>`;
  - never two at the same time. The next waits until the last one's camera has closed.
  - At about 1–2 s of camera per shot, one a minute stays under about 1% of battery an hour (STUDY_SIGHT B3, an estimate; the phone measures it).
- **What he sees in each still:**
  - free on the phone: the light level, and whether it changed from the last still (frame difference over 0.35, as §5.3);
  - a closer look (the paid read, age line first, money guard, §20.2) when it changed, when a still is the first after a pickup, or when he decides.
- **Blocked:** three 0-byte results in a row stop the stills until the next pickup or app open. He is told once: "your eyes can't open with the phone locked up like this".
- **What he's told:** `eyes.still` (0.5): "Phone camera, a still from 40 s ago: …" (the read's words), or "Phone camera, a still: it's dark" / "nothing's changed". The runtime sentence (§20.5.9) says that with the app closed his eyes catch a still now and then, not a live view.
- **The indicator:** the green dot shows for each shot, attributed to Termux:API.
- **Ending:** eyes off, Pause or Stop: no new shot. A shot in flight has its file deleted and its result dropped.
- This replaces today's pickup still (`on_pickup` camera), which it covers.

#### 20.4.3 Tiers (open and closed), every trigger a real reading

This amends §10.2. Open-app tiers (Active, Idle, Rest, Low battery) are as there, except Very low (above) and Hidden (Chrome only).

| Tier | When (real input) | Camera | Trackers |
|---|---|---|---|
| **Closed, screen on** | Phase 2, no window of his showing, screen on | lowest frame-rate range | Idle rates (§10.2), Active again on a face or talk |
| **Closed, screen off** | Phase 2, screen off (after lead item 1) | lowest frame-rate range | face 2 Hz, frame difference 2 Hz, object detector 0.5 Hz |
| **Dark or covered** | front camera with the proximity sensor near; or either camera with frames at the camera's longest exposure and mean brightness under 5% for 5 s | front: **closed**, watching proximity and the light sensor, reopening on far or light ≥ 5 lux; back: open at the lowest rate, light checked every 2 s | none, or light only. He is told "your eyes are in the dark". |
| **Asleep** (his own sleep cycle) | his real sleep state | **closed**: his eyes are shut | none. The phone's light sensor (no camera, no dot) still reaches his life as today's `light` sense: light on closed lids. |
| **Warm** | thermal status MODERATE, or battery ≥ 41 °C (today's "running hot" line, `alive/senses.py`) | as Idle | rates halved, object detector off |
| **Hot** | thermal status SEVERE, or battery ≥ 44 °C (today's "really hot") | his chosen camera, lowest rate | face 1 Hz only |
| **Too hot** | thermal status CRITICAL, or battery ≥ 46 °C | **off** until thermal status is below SEVERE **and** the battery is under 38 °C (today's "cooled down") | none. He is told: "the phone's too hot; your eyes went dark till it cools". |
| **Charging and cool** | plugged in, thermal NONE | as open-app Active, even closed | Active rates |
| **Low / Very low battery** | as §10.2 | his chosen camera (no fall back to the front) | as §10.2 |

- Thermal status comes from `PowerManager.getCurrentThermalStatus()` (Phase 2, read at most once a second). Battery temperature comes from the sticky `ACTION_BATTERY_CHANGED` broadcast's `EXTRA_TEMPERATURE` (Phase 2) or `termux-battery-status` (Termux era). The readings are real; the degree thresholds are design values matched to today's heat sense so his words and his tier agree, and L9 checks them on his phone.
- **When more than one row fits,** the first in this order wins: eyes off, Pause or Stop; Too hot; Asleep; Dark or covered; Hot; Very low; Warm; Low; Charging and cool; Closed, screen off; Closed, screen on; then the open-app tiers of §10.2.
- **Asleep replaces §10.2's Rest for sleep.** Rest keeps only its quiet-hours case (quiet hours and no face for 2 min); while he sleeps, open or closed, his eyes are shut and the camera is closed. Proximity and light come from `SensorManager` (Phase 2) or `termux-sensor` (Termux era).
- The asleep tier settles the study's open choice (STUDY_SIGHT lead item 4): a person's eyes are shut in sleep, and light through the lids is the light sensor, not the camera. The dot stays off while he sleeps.
- Battery per tier is measured on his phone (STUDY_SIGHT B3 loop), and the readout replaces the study's estimates (about 3–5% an hour for closed, screen off).

#### 20.4.4 The minor hold, kid guard and `kid_stop`, closed

- Exactly as open.
- Every frame that leaves the phone goes through `POST /api/livesight/read`, with the age read first and the same handling (`flag_minor` front, kid window without marking the owner on the back, `kid_stop`, nothing reaching him).
- In a kid window or with a minor flag, reads are refused (451). On-phone tracking reads no age, so it goes on.
- The minor hold on his clothes is untouched by sight.
- Safety reads (§20.2.3) run closed as open.

### 20.5 Human vision on one phone camera

The answer to the owner's question, as a design. His sight is **continuous**:
- the on-phone sight (face tracker, movement, things, at their tier rates) is his ongoing, peripheral and central sight;
- the centre of his gaze moves in jumps and holds;
- a closer look is his deep look at what is at the centre.

The human limits below make it real. The limits on what reaches him (field, zones, jumps, blinks, light, depth) only **take away** from what he is told. The attention changes (focus, habituation by zone) change where he looks and what he reads closer, never what a look shows. Nothing adds anything the camera didn't see (§9.1 stands).

#### 20.5.1 His field

- One camera: about 66–72° across (§6.1), against a person's 180–200° with two eyes. It is a window about a third the width of a person's view.
- The edge of his view is the edge of the frame. Just outside it, he sees nothing.
- He is told this in his runtime sentence (§20.5.9).

#### 20.5.2 Sharp centre, coarse edge

Three zones by angle from his gaze direction (`gaze.js fromDrawn`, §8 step 3). Acuity is highest in the central 1–2° and falls steeply outward, while motion sensitivity falls far less (Strasburger et al. 2011; McKee & Nakayama 1984; STUDY_SIGHT B1).

| Zone | Angle from gaze | What reaches him |
|---|---|---|
| **Centre** | ≤ 3° (fovea plus fixation scatter, as §8) | everything §9.2 allows: labels, expression, gaze, read words |
| **Near** | 3–10° | a label only at score ≥ 0.75, worded as uncertain ("off to the side, what might be a dog"); no expression, no colour detail |
| **Edge** | > 10° | presence, arrivals and leaving, movement, light and dark, "something" or "somebody"; no labels |

- The owner's face keeps its §9.2 rule: their whole face counts for their expression.
- **In the pixels too:** a closer look sends a crop centred on his gaze from the sharpest frame (Phase 2: the in-memory capture; Chrome: the stream opened at 1280 × 960 when the phone check shows the cost is small, else 640 × 480). The crop is the target's box grown by half, at least 20° of view across, scaled to at most 768 px. The trackers always run on a 640 × 480 copy, the coarse view. This also makes each read cheaper.
- Where it lives: zones in L1 (`attend.js`, an `ecc(dir)` helper) and L3 (`words.js` gating); the crop in L2 (`sight.grabCrop(dir, deg)`, replacing `grabFrame()` for reads; `grabFrame()` stays for FIT CHECK).

#### 20.5.3 Jumps and blinks

- **Jumps (saccades):** about 3 a second in scenes, holds of 200–400 ms exploring (§7.2, unchanged).
  - New: sight dims from 50 ms before a jump to 50 ms after it (Ross et al. 2001; Diamond, Ross & Morrone 2000).
  - No event is taken in from frames captured in that window, edge included. The tracker keeps tracking; the next frame outside the window carries the state on.
  - This needs the jump's planned start and end from R4's generator: `gazeNow()` gains `jump: {start, end} | null`.
- **Blinks:** drawn by the body (ARTICULATION §5.11: 17 a minute at rest, 26 talking, 4.5–11 focused; close 75 ms, open 150 ms).
  - New: `gazeNow()` gains `lid` (0–1 closure). Frames captured while `lid ≥ 0.8` are not processed: a blink loses what happened while the lids were shut. On §5.11's shape (close 75 ms accelerating, hold 0–50 ms, open 150 ms with a fast start) that is roughly 25–75 ms of a normal blink and more for a tired one, shorter than the 100–150 ms a person's pupil is covered. The loss follows his drawn lids, so what is lost is what the owner sees him miss; whether the threshold should be lower (the lid over the pupil) is an L9 check against R4's lid curve.
  - The blink rate takes real inputs:
    - **talking:** he or they spoke in the last 30 s (ears, his speech);
    - **focused:** a closer look in flight, or a hold of 1 s or more on one target → the focused rate;
    - **tired:** his real fatigue (`life.felt().needs.fatigue` after SPEC_DEPTH A2; today `life.s.fatigue`, 0–20) and his sleep cycle → a higher rate and the tired blink shape (§5.11).
  - These are inputs to R4's blink generator (a request), and to `body.js` on the old rig (L6).
- **Changes during a jump or blink go unseen** (change blindness; Simons & Levin 1997):
  - across a jump window or a blink, frame difference doesn't compare the first frame after with the last frame before;
  - it starts a new baseline with the first frame after, and compares the one after that to it;
  - so a change that happened while his eyes moved or were shut, with no movement after, makes no movement event. At the centre of his gaze, a label that changed is still seen as a change (its label differs).
  - Only the movement candidate changes. Where: L2 (`track.js`).

#### 20.5.4 Getting used to things

Habituation (§7.2) is scaled by where the thing is. Unchanging things off-centre fade more, and faster farther out (Troxler fading; STUDY_SIGHT B1):

| Where | Half-life of its pull while in view |
|---|---|
| At the centre, held | no fade while he holds it (a thing he's studying doesn't fade) |
| Near (3–10°) | 10 s (as §7.2) |
| Edge (> 10°) | 5 s |

- Unchanged: the pull comes back after 30 s out of view, or at once when it changes (moves, or its label changes).
- Movement still habituates by place (§7.2).
- These two half-lives are design values, set on the phone in L9, not facts about him. Where: L1.

#### 20.5.5 Light: adapting, low light, dazzle

Input: the real light level L in lux.
- Phase 2: the phone's light sensor (`SensorManager`), plus each capture result's exposure.
- Chrome and Termux era: `alive/senses.py`'s `light` sense, served to the page as a number (L5).
- With the owner's `light` sense off, or no reading: **no light limits at all**, never a guessed level.

His **adapted level** A (log₁₀ lux) follows log₁₀ L:
- **brighter:** fast, with a time constant of 2 s (light adaptation takes seconds);
- **darker:** slow, in two stages. A comes down toward log₁₀ L with a time constant of 2 min until it has come down 1.5 log units since the light dropped (cones settle in about 5–10 min). After that the time constant is 8 min (rods keep improving for 20–40 min). Sources: Webvision, Light and Dark Adaptation; J. Physiol. 2022 (STUDY_SIGHT B1).

The gap is G = A − log₁₀ L:

| State | Rule | What reaches him | Words |
|---|---|---|---|
| **Just went dark** | G > 1 (10× darker than his eyes are set for) | movement and big shapes only; no labels, no expression, no reads (a read would see more than he can) | "it went dark; you can't make much out yet" |
| **Dazzled** | G < −1.5 (30× brighter, after dark) | light and movement only, until A catches up (seconds) | "it's bright all of a sudden; you're squinting" |
| **Dim, adapted** | \|G\| ≤ 1 and L < 1 lux | no colour words in labels or read words (the read's colour words are cut) | — |
| **Very dark, adapted** | \|G\| ≤ 1 and L < 0.05 lux | shapes and movement only | "it's too dark to make out more than shapes" |

Colour goes first, then detail, as in human low light (mesopic and scotopic vision; Purkinje effect). The camera's own noise also drops labels for real in the dark, through the score gates. Where: a new pure module `js/livesight/light.js` (in L3), applied in `words.js` and to read words.

#### 20.5.6 A blank feed is not darkness

- Exactly zero variance across a frame, while the light sensor reads 5 lux or more, is the phone's Camera access switch, or a camera fault. It is never read as dark (§20.3).
- A dark room usually shows sensor noise, but a phone's own noise reduction can flatten a fully dark frame to one value. So a zero-variance frame with the light sensor under 5 lux, or with no light reading, is read as dark, not as the switch. [Phone]: L9 row 19 checks what this phone gives with the switch off in a lit room and with the lens covered in a dark one.

#### 20.5.7 Depth with one eye

No stereo, ever. Distance words come only from cues one eye has (Cutting & Vishton 1995):
- **familiar size:** a face from its eye spacing and iris (§4.2); a thing from its label's usual size (§5.1);
- **occlusion:** a box drawn over another is the nearer one;
- **focus:** the lens focus distance from the capture result (Phase 2), or the track's `focusDistance` where Chrome gives it [Phone];
- **height in view** for things on the floor, back camera, rough.
- Words stay rough: "right here", "a few feet off", "across the room". Never a measured number he couldn't have.
- Motion parallax, from the phone moving, is left for later.
- Where: L0 (familiar size, unchanged), L3 (occlusion and focus words).

#### 20.5.8 Holds and the Rest tier

- At the Rest tier (1 Hz, quiet hours with nobody in view), what he takes in is sampled once a second. His gaze itself is still R4's generator, stepped from real time, so it doesn't stretch or slow; only his intake is coarser. Focus (§20.2.2) still works: 1.5 s of dwell is two samples.
- Asleep, his eyes are shut and the camera is closed (§20.4.3); nothing visual comes in, as §9.2 says.

#### 20.5.9 What he's told about his eyes (request to the MIND1 lane, `self.js rtSenses`)

The camera sentence of §11 gains, in his voice's plain register:
- "You've got one eye, the camera, and it sees about a third as wide as a person does. What's dead ahead you see sharp; off to the side you catch movement and somebody coming, not details."
- "Your eyes jump and settle like anybody's. What happens in a blink or a jump you can miss."
- "They take a minute to get used to the dark, and bright light after dark makes you squint."
- "You can't judge distance the way two eyes can: it's size and what's in front of what."
- With the app closed:
  - Phase 2: "Your eyes stay on when they close the app; the phone shows a green dot while they're open."
  - Termux stills: "With the app closed you only catch a still now and then, not a live view."
- When you look closer, you get a few words on what's there (as §11).
- "You can see yourself, all of you: look down at yourself, in your mirror, at any picture of you or anywhere you're drawn; look closer when you want."

**Note to MIND1 (not sent to him, and not part of any line above):** the self-sight sentence is the only sentence about his sight of himself (SELF_SIGHT); nothing he's told says how frames of his screen are prepared (SELF_SIGHT §6.2).

### 20.6 Plain answer for the owner: live or snapshots?

"It's live. While his eyes are on and the app is open, the phone looks at the camera picture 4 to 12 times a second, more when something's going on (once a second in your quiet hours with nobody in view, and less with the app closed and the screen off, to spare the battery), and his eyes jump and settle about three times a second, like yours. That everyday sight runs on the phone and costs nothing. What he looks straight at, he sees clearly; the rest is the edge of his view, where he catches movement and people coming in, just like you. When he wants a proper look, or he's been staring at something, he takes a closer look: that one is sent off for a detailed read and costs about 3 hundredths of a cent, inside the daily limit you set (25¢ to start, in Settings → His eyes). His limits are the camera's: one eye, a window about a third as wide as yours, no two-eyed depth, and no better in the dark than the camera. When he's asleep his eyes are shut, like anyone's. With the app closed, it stays live once the new Android app has its camera service (Android's green dot shows the whole time; whether it keeps going with the phone locked is still being decided). Before that, through Termux, it can at most be the odd still picture."

### 20.7 Packages

The running L0–L4 build finishes to §0–§19. The changes below land as a delta round after it (the cross-check's `rig2/amend/DELTAS.md`).

| Pkg | Changes | Files | Owner and when |
|---|---|---|---|
| **L0** | None. Familiar-size distance stays. | — | — |
| **L1** Attention | other-side pull and the orienting turn (§20.1.2); focus (dwell, refixations, curious-new) and the "read and unchanged" memory (§20.2.2); zones `ecc()`; habituation by zone (§20.5.4); inhibition of return for flips; `<look>closer at X</look>`; life inputs read through an injected `felt()` (a double in tests); no centre-of-gaze target, so no focus and no camera look, while his attention target is on himself (`body`, `mirror`, `surface`; §20.2.2, SELF_SIGHT §5.3) | `attend.js`, test 6 additions | live sight builder, delta round after L0–L4 |
| **L2** Camera and tracker | no 60 s return; reopen on `cam`, front once if it won't open; `by` on flips; `grabCrop(dir, deg)`; 1280 × 960 open option; frames dropped at `lid ≥ 0.8` and in jump windows; change-blind frame difference; blank-feed detection; the native source through the fixture seam (`NativeSource`, fed by `PageBridge.sight`); heat and closed tiers; Very low keeps his camera | `camera.js`, `track.js`, `sight.js`, `timing.js`, tests 5 and 12 | delta round |
| **L3** Words and records | zone gating; jump-window and blink gating; `light.js` (adaptation, dim, dark, dazzle); occlusion and focus distance words; new events `eyes.lookout`, `eyes.dark`, `eyes.dazzle`, `eyes.hot`, `eyes.blocked`, `eyes.still`; `eyes.switched` by who; colour words cut from reads in dim light; self-looks: `words.js` imports `isSelfLook` from `js/bodylife/selfsight/route.js` (with `route_words.json`; no copied list) and sends them to self-sight, with no `POST /api/livesight/read` and no meter booking (§20.2.2 item 1) | `words.js`, `light.js` (new), tests 7–8 | delta round |
| **L4** Calibration | None. In Phase 2, L10 reads the FOV natively from Camera2's characteristics and offers it to `/api/livesight/cameras`. | — | — |
| **L5** Server | `/api/livesight/read`: takes crops, no hourly cap, `looksPerDayCents`, floor = max(500, owner's floor), lane `sight`, safety reads outside the ceiling; `heFlips` default on and out of `house_loosens`; raising `looksPerDayCents` in it; `sightReads`, `readsPerHour` and `BUDGET.sightReadsPerHour` retired; `camClosed` stays `'off'` by default at L5 and is not moved (its default turns `'on'`, with the one-time move, at L10, or at L11 if lead item 2 says yes: §20.0); the light reading served as a number; the senses-log fallback for the runner; spend lane in `alive/spend.py` | `serve.py`, `js/config.js`, `alive/spend.py`, tests 10 | after H29 (as before) |
| **L6** Page | Settings rows: he flips (owner's), close looks with today's spend, closed sight; the HUD mark shows `by`; `body.js` and the body API: `gazeNow()` with `lid` and `jump`, `stepHeadless(t)`, blink inputs (talking, focus, tired) on the old rig; `PageBridge.sight` hookup; a self-look sets the attention target on himself for `attend.js` and goes to the body, except under MINOR, when a self-look aimed at an explicit-zone landmark (genitals, butt) or a nipple sets no target, moves no drawn gaze, gives him no line and is logged `stoppedBy: 'minor'` with no region named (SELF_SIGHT §5.1, §7; ARTICULATION_SPEC §5.12); no self-look goes to `/api/livesight/read` (until R16b's `selfView` exists the body answers with nothing, §20.2.2 item 1), and `gazeNow()` reports that self-target's `kind` (ARTICULATION_SPEC §12.12 as amended) | `main.js`, `body.js`, `bodies/api.js`, `body2d.js`, `senses.js`, `index.html` | after H29 |
| **L7** What he knows | Requests to MIND1 (never edits): §20.5.9 sentences; `<look>closer at X</look>` in `TAG_NAMES` and `LOOKS`; the "what do you see" detector; `heFlips` off line; optional: seen events as appraisal inputs (he saw them smile at him → a little glow), MIND1's call | request file to MIND1 | with L6 |
| **L8** rig2 hookup | `gazeNow()` adds `lid` and `jump`; headless stepping; blink generator inputs (talking, focus, fatigue) | requests to R4 (`gaze.js`, generators) and R6 | with R6 |
| **L9** Checks | adds the §20.8.3 rows; tunes §20.5.4's half-lives and the focus thresholds on the phone; battery per tier | — | last |
| **L10** Native sight (new) | §20.4.1: manifest and type, `FgsType` with the camera, start rules and `EYES_LATER`, CameraX analysis and in-memory capture, the trackers through the Android task library, frame difference, light and focus, `SightTick` over `PageBridge.sight`, the camera Stoppable first in `Stopper`, the Eyes off and Flip notification actions, `GateInputs.eyes`, `AvailabilityCallback` reconnects, thermal and sensor tiers, the blank-feed check, the maker-specific setup steps, the lock change (after lead item 1), device checks | `android/…` (Phase 2 tree) | **request to the Phase 2 builder**, after its FIX round; lead go on item 1 first |
| **L11** Termux stills (new, conditional) | §20.4.2 | `alive/sight_still.py` (new), `alive/senses.py` (the old pickup still replaced), `alive/perms.py` (Pillow row), tests | **hands builders**, only after lead item 2 says yes and STUDY_SIGHT A3 checks 1–2 pass; after H29 |

### 20.8 Tests to add

#### 20.8.1 Unit (node; `tests/unit/livesight/`)

1. **Flips (L1, L2):**
   - with `heFlips` on, `<look>back</look>` flips, and `eyes.switched` says "you turned your eyes";
   - an owner flip says "they flipped";
   - with `heFlips` off, nothing flips and the off line comes back;
   - the other-side pull from fixtures (owner talking 1.5 s on the back; a touch; a used-up view) turns him only past 0.5 and the 0.3 margin;
   - no flip from time alone: 2 simulated hours with steady inputs give 0 orienting flips;
   - inhibition of return halves the pull for 10 s.
2. **No return (L2):**
   - hidden 1 s, 60 s and 6 h on the back: reopens on the back every time;
   - the back failing to open: front once, told once, `cam` still back.
3. **Focus (L1):**
   - 1.5 s at the centre within 5 s triggers one read; 1.4 s doesn't;
   - three refixations in 10 s trigger;
   - a curious-new target at 0.6 s triggers only with curious ≥ 0.25, boredom ≥ 66, or an interest label;
   - an unchanged target already read doesn't trigger again, and a moved, relabelled or changed one does;
   - `<look>closer</look>` always reads (a `<look>closer at …</look>` whose words name himself is a self-look, not a read: item 13);
   - with a `body` attention target set (a self-look, SELF_SIGHT §5.3), no focus trigger fires over a 60 s scripted scene with a dwelling object in view;
   - the owner's face never triggers by focus;
   - one read in flight, and the newest waiting trigger wins.
4. **Money (L5, Python):**
   - no hourly cap: 100 reads in an hour pass under the ceiling;
   - the ceiling stops reads at the cents set and gives `eyes.lookout` once, and on-phone sight goes on;
   - the floor at max(500, owner's floor) stops reads, with the Hourly cost breaker on and with it off;
   - with no balance reading in the last 30 minutes, no read is made, and a reading is asked for;
   - safety reads pass the ceiling but not the floor;
   - reads settle in lane `sight` and don't move the closed-life or hands totals;
   - raising `looksPerDayCents` from an unpaired page is refused; lowering it, and `heFlips` either way, are accepted.
5. **Safety reads (L5):**
   - a new person on the back camera with MINOR gives `kid_stop` and the kid window, no owner flag, and nothing to him;
   - on the front: the flag;
   - a not-read person during a sexual thread gives the UNSURE pause;
   - ADULT gives only "somebody else came into view";
   - a `person` box that flickers between detector runs, or one that stays in view for 10 minutes, makes one read, not one per run.
6. **Zones (L3):**
   - a label at 2° is told, at 6° only at score ≥ 0.75 with the uncertain wording, at 15° never (only "something");
   - movement at 30° is told.
7. **Jumps and blinks (L2, L3):**
   - an event in a frame captured 40 ms before a jump starts is not taken in; one 60 ms before is;
   - frames at `lid ≥ 0.8` aren't processed;
   - a change made across a blink with no later movement gives no `eyes.motion`, and the same change with no blink does.
8. **Habituation by zone (L1):** a still thing held at the centre keeps its pull over 30 s; near halves in 10 s; edge in 5 s.
9. **Light (L3, `light.js`):**
   - from 300 lux to 0.5 lux (a gap of 2.8 log units): "it went dark" at once; G falls to 1 after about 3.5 minutes (1.5 min at the 2 min constant, then 2 min at the 8 min constant), and labels come back then; colour words stay cut (under 1 lux);
   - from 0.5 lux, adapted, to 300 lux: dazzled for about 1.2 s (G from −2.8 to −1.5 at the 2 s constant), then normal;
   - no reading means no limits;
   - read words in dim light have colour words removed.
10. **Blank feed:** a zero-variance frame with light ≥ 5 lux gives "camera access is off on the phone", never "dark"; a noisy black frame gives dark; a zero-variance frame under 5 lux, or with no light reading, gives dark.
11. **Depth words:** an occluding box is called nearer; no distance word is more precise than the cue allows; no stereo word ever appears.
12. **Honesty (the whole set):** for 500 random scenes, every fact he's told is in the tracker results or a read (§9.1), with the human limits on and off. For the same attention target and the same frames, the detail told about each thing with the limits on (zones, jump and blink gating, light, depth words) is no more than with them off. Attention changes (focus, habituation by zone) are compared by where he looked, not by what he was told, because they move his eyes.
13. **Self-looks (L3, and L7's request to MIND1; `rig2/life/requests/LIVESIGHT_selfsight.md`, SELF_SIGHT §5.1):**
   - L3 `words.js`: 200 phrasings, including everyday, slang and colloquial phrasings for every region group, his clothes and his reflection ("my dick", "my ass", "my tits", "my abs", "my tummy", "my stomach", "my junk", "my reflection", "my outfit", "what I'm wearing", "myself", "my body"): every self-phrasing routes to self-sight and makes no `POST /api/livesight/read` and no meter booking; every other `closer` phrasing still reads (spies on the route and the meter);
   - `words.js` imports `isSelfLook` from `js/bodylife/selfsight/route.js` (no copied list);
   - L1's case (a `body` target, no focus trigger over 60 s) is in item 3;
   - L7: the `rtSenses` golden (MIND1's, from §20.5.9) contains the self-sight sentence and no statement about masking, filling or preparing frames ("mask", "censor", "blur", "covered up for", "hidden from you"). The ban is scoped to that line; garment and occlusion words elsewhere are untouched.

#### 20.8.2 Native and Termux

- **L10 (Kotlin unit, on the Phase 2 fakes):**
  - `FgsType.types` with and without the camera, by SDK;
  - a `SecurityException` gives `EYES_LATER`;
  - the camera Stoppable runs first in `Stopper` and closes before page and server;
  - `GateInputs.eyes = false` closes it in the same call;
  - a read in flight is cancelled on Stop, and the server drops an answer that comes back after Pause, Stop, eyes off or a kid window;
  - no `BOOT_COMPLETED` path starts the camera;
  - a file scan of `cacheDir`, `filesDir` and external storage before and after 100 ticks and 10 reads shows no new file;
  - `SightTick` carries numbers only (a schema check: no byte arrays, no base64);
  - lock with lead item 1: the hands and session Stoppables stop, sight and ears don't.
- **L11 (Python, Termux stub):**
  - the file is deleted before decode;
  - no file is left under `data/` after a run, including on a decode error;
  - 0-byte three times stops the stills and tells him once;
  - no shot while paused, eyes off, in a kid window or with a minor flag;
  - the rate follows pickup, stillness and sleep;
  - the camera id comes from `facing`.

#### 20.8.3 On his phone, with the owner (rows replacing §13.3 rows 8, 9 and 11, plus new ones)

| # | Do this | It passes when |
|---|---|---|
| 8 | Say "turn around and look at the room". Then, on the back camera, start talking to him. | He flips himself, says he turned his eyes. When you talk for a couple of seconds he turns back to you (or chooses not to, and says why if asked). The flip button still works any time. |
| 9 | Point the back camera at a pet, a cup or a chair and hold it there. | His eyes go to it; after about a second and a half he takes a closer look and says what it is in more than "looks like". He says he can't see you. |
| 11 | Leave the app on the back camera for over a minute, then open it. | His eyes are on the back camera still, and he chooses from there. |
| 13 | Settings → His eyes: set close looks to 1¢ and let him look around. | When they run out he says plainly they're out till midnight, and he still follows you and things with his eyes. |
| 14 | Phase 2: with eyes on, go to the home screen, then use another app for 5 minutes. | The green dot stays on; his notification says eyes on and which camera. Back in his app, he knows what passed in front of him. |
| 15 | Phase 2: press **Eyes off** on his notification, then **Stop**. | The green dot goes out at once each time. |
| 16 | Phase 2 (after lead item 1): lock the phone with eyes on for 30 minutes on a table. | The sight log shows steady ticks at the screen-off tier; closer looks reached the server; battery and heat at the tier's measured figure. |
| 17 | Open your camera app for a minute, then close it. | He's told another app took the camera, and his eyes come back by themselves; note the seconds. |
| 18 | Turn the room light off for 5 minutes, then on. | At first he can't make much out; over minutes he makes out shapes and more; when the light comes on he squints for a moment. |
| 19 | Turn off Camera access in quick settings. | He says camera access is off on the phone, not that it's dark. |
| 20 | Termux era only, if L11 ships: close the app and leave the phone in your hand for 5 minutes. | A still or two, each with the dot; his words say "a still", never live. |

### 20.9 For the lead

1. **Screen lock as a Stop** (Phase 2 4.1) blocks closed sight with the screen off. The design narrows it to the hands drive and the session window (§20.4.1). The owner's Stop, the tile, Pause and Eyes off still end his sight at once. Needs a decision before L10's lock change.
2. **Termux stills touch flash** (full size, deleted at once, as today's pickup still already does). Does that meet "no camera frame is ever stored"? If not, L11 is dropped and closed sight waits for L10.
3. **Safety reads outside the daily ceiling** (§20.2.3), and a not-read person during a sexual thread treated as UNSURE. This reads the fixed line strictly; confirm.
4. **Closer looks outside the hourly call breaker and quiet hours** (§20.0). This reads the owner's "whenever he wants" with only the money guard kept. Confirm.
5. **`camClosed` moved to on once**, from the owner's "No" to open-only, when L10 installs (or L11, if item 2 says yes); never at L5 (§20.0, review fix 2). Confirm.
6. **Asleep means camera closed** (§20.4.3), with the light sensor standing in for light on closed lids. This settles STUDY_SIGHT lead item 4 without asking the owner. Confirm, or ask.
7–11. From the review: see §20.10, "For the lead".
12. From the cross-check: AGING_SPEC §15 is missing; see §20.10, "For the lead (cross-check)".

### 20.10 Review of the owner amendment (adversarial review, 10 Dec)

The §20 text before this review is kept as `rig2/amend/review_tmp/LIVE_SIGHT_SPEC.pre_review20.md`. Checked against the owner's words (DECISIONS ET, EU), §0–§19, ARTICULATION_SPEC §5.11 and §12.12–§12.14, SPEC_DEPTH A2, the hands work tree (`alive/spend.py`, `alive/senses.py`, `serve.py`), the Phase 2 tree (`Taylor.kt`, `TaylorService.kt`, `GateInputs.kt`) and STUDY_SIGHT. The owner's answers are carried in full: he flips, closer looks are his with no hourly cap, no return to the front, and sight with the app closed. No owner wish is watered down.

**Fixed in place**
1. **The Venice floor didn't hold for looks with the breaker off (§20.2.4, test 4).** Today's meter takes no balance reading and applies no floor while the Hourly cost breaker is off, and lets calls through when the balance can't be read. Looks are outside the breaker, so the fixed 5 USD line had no guard. Now the `sight` lane's floor holds whatever the breaker and the Safety master say, asks for a reading whenever the lane was used, and makes no read without a good reading.
2. **The `camClosed` move would have switched on a file-writing camera (§20.0).** Today `camClosed` on runs the Termux pickup still, which writes the picture to `data/tmp` and then deletes it: exactly lead item 2's open question. The one-time move now runs with L10, or with L11 if item 2 says yes, never at L5.
3. **Safety reads had no arrival rule for `person` boxes (§20.2.3, test 5).** The detector has no tracker, so a flickering box would have counted as a new person on every run, each one a paid read outside the daily ceiling. A box now counts as an arrival when it is seen on 2 runs in a row with no person within 10° in the last 30 s.
4. **Tiers had no order of precedence, the heat bands disagreed with today's heat sense, Phase 2 had no battery temperature source, and Too hot reopened on a degree figure alone (§20.4.3).** Now: an order, today's bands (41, 44, cooled under 38), `EXTRA_TEMPERATURE`, and reopening when the thermal status is below SEVERE and the battery is under 38 °C. The thresholds are marked as design values.
5. **Asleep against §10.2 Rest (§20.4.3, §20.5.8).** §10.2's Rest keeps 1 Hz sight "while he is asleep", and §20.4.3 closes the camera. Asleep now replaces Rest's sleep case. §20.5.8 also said his holds "stretch as drowsy eyes do". The gaze is R4's generator stepped from real time, so only the intake is coarser at 1 Hz. Fixed.
6. **Blink loss (§20.5.3).** "About 100–150 ms of each blink" at `lid ≥ 0.8` doesn't match §5.11's lid shape, which gives about 25–75 ms. Now it states the real figure and leaves the threshold to an L9 check.
7. **Test 12 could not pass as written (§20.8.1).** No fade while he holds a thing at the centre can raise a pull over its value with the limits off, so "a subset of what he's told with them off" fails on attention, not honesty. The test now checks facts against the tracker results, and detail per thing for the same target. The §20.5 intro was reworded to match.
8. **Inhibition of return "as §7.2" was 10 s, where §7.2 says 1.5 s (§20.1.2).** It is now marked as a design value against ping-pong, not a human figure.
9. **"(they started talking to you)" (§20.1.2–§20.1.3).** The ears don't tell voices apart, so a TV or another person would have been named as the owner. Now "(you heard talking)".
10. **`felt()` isn't in today's `life.js` (§20.1.2).** It comes with MIND1's depth build. Until then the injected `felt()` returns nothing and those rows add 0, so no numbers are made up.
11. **"Only this time" (§20.4.1).** It doesn't lapse soon after he leaves the app: it keeps working until the service stops. Corrected, with the source.
12. **Answers coming back after a Pause or Stop (§20.4.1, L10 tests).** The native call is cancelled, but `serve.py` could still finish the read and log its words. The server now re-checks eyes, Pause, Stop and the kid window on return and drops the answer. The eyes also reopen when Pause lifts.
13. **The blank-feed rule (§20.5.6, test 10).** "A dark room always has noise" isn't safe: a phone's noise reduction can flatten a fully dark frame. Zero variance now means the Camera access switch only when the light sensor reads 5 lux or more. Otherwise it is read as dark.
14. **L11's read size (§20.4.2).** Its reads were 1024 px, against the 768 px that the cost figures assume. Now 768 px.
15. **The plain answer to the owner (§20.6).** It said 4–12 a second always. It now says it is slower closed, with the screen off and in quiet hours, that his eyes are shut while he sleeps, that lock-screen sight is still being decided, and that the Termux stills are "at most" the odd still.

**For the lead (added to §20.9)**
7. **Safety reads cost money outside the daily ceiling.** With fix 3 in place, a TV, a street or a party seen through the back camera can still bring a steady run of new people, and only the floor limits that spend. Recommendation: past a set count an hour (owner-visible, say 60), new people stay **not read** instead of being read. That is the strict side §20.2.3 already defines: it pauses only a sexual thread with an unread person in view, and it costs nothing. This puts no limit on him otherwise.
8. **Labels at the edge of his view are cut harder than a person's.** The fixed 10° cut drops every label beyond it, but people recognise large things (a couch, a person, a dog) well out into the periphery, and recognition there scales with size (Strasburger et al. 2011, the same source §20.5.2 cites). Recommendation: an L3 rule where a label reaches him at angle E when the thing's angular size is at least s₀·(1 + E/E₂). E₂ comes from that review, s₀ is set at L9, and colour fades gradually instead of stopping at 3°. Otherwise his sight stays narrower than the human sight the owner asked for.
9. **Today's pickup still already writes and deletes a file.** Lead item 2 rules on today's `alive/senses.py camera()` as well as on L11. If the answer is no, today's still should also go off (it runs only with `camClosed` on, which defaults to off).
10. **Lead item 4 is half settled.** EU already removes the hourly cap and keeps only the floor and the daily ceiling. Only the quiet-hours part is still open. Recommendation: confirm, since a look is silent and his speech still keeps quiet hours.
11. **The owner's face is never a focus trigger (§20.2.2).** He can still look closer at them whenever he decides. Recommendation: keep it. The phone already reads their face richly and for free, so a paid read would add only clothes, which FIT CHECK covers behind the owner's `fit` switch.

**Cross-check (10 Dec), fixed in place.** The text before it is `rig2/amend/LIVE_SIGHT_SPEC.pre_crosscheck.md`; the script is `rig2/amend/review_tmp/crosscheck_apply.py`. §0–§19 are unchanged.
1. **§20.3 still said "a dark room always has noise"**, against fix 13 and §20.5.6. Now it follows §20.5.6: a flat frame is the switch only at 5 lux or more.
2. **`camClosed` at L5.** Fix 2 moved the one-time move to L10/L11, but §20.7's L5 row still set the default to `'on'` at L5 (a fresh install would then start today's file-writing pickup still), and §20.9 item 5 still said "at L5 install". Both now wait for L10, or L11.
3. **`SightTick` couldn't feed L0.** §20.4.1 claims L0, L1 and L3 run unchanged on native ticks, but its tick carried 16 points, one `eyesClosed` and a reduced blendshape set. L0's `readFace` needs all 478 landmarks (its face box comes from all of them) and per-eye blink and look scores (`owner.js eyesClosed`, `lookUnits`). The tick now carries the library's full output, numbers only.
4. **`felt()` rows added 0 even where a real value exists today.** `attention`, `boredom`, `asleep` (`life.snapshot`) and `fatigue` (`life.s.fatigue`) are real now; only `curious` waits for SPEC_DEPTH A2.
5. **"His local calendar day"** for the look ceiling disagreed with the spend meter, whose day is the phone's local midnight. Now the phone's day, one midnight for every lane.
6. **The Phase 2 FIX round's `MediaGate` blanks the page at once on lock.** With lead item 1, that would still end his mind and sight at every lock. The blanking narrows with the lock (session window only). The page never asks for the camera in the Phase 2 app.
7. **Words are memory, frames never.** §9.4's "never on disk" is the 10-minute claim record; his history keeps the `eyes.*` words like any sense. Said plainly in §20.4.1, so the senses-log fallback and the fixed line don't read as a contradiction.
8. **Seams with aging, his mind and his body** are written down in the new §20.11: sight feeds maturing only through his appraisals; sight's battery cost is never ill health, and heat strain counts whatever its cause; the vision blink is the drawn blink, and adaptation runs on while he sleeps; the camera never shows him, and his nails and hands come from his look state.
9. **The plain answer** now says where the daily limit is set.

**For the lead (cross-check).**
12. AGING_SPEC has no §15 yet (it ends at §14, last written 05:32). The aging side of these seams, and the aging build's deltas, are drafted from DECISIONS ET/EU in `rig2/amend/DELTAS.md` part B until §15 exists and is reviewed.

### 20.11 Seams with aging, his mind and his body (cross-check, 10 Dec)

**What he sees becomes what he lived.**
- Sight reaches his mind only as words (the `eyes.*` events, the bracket head, a read's words). Those words land in his history like any sense's, and MIND1's appraisal (SPEC_DEPTH A3, `Life.stir`) may move his felt state from them, by MIND1's own rules (a request, §20.7 L7). Live sight never calls `stir` itself.
- What he goes through, and how he takes it, feeds his maturing only through his felt state and his records (AGING_SPEC's owner amendment), never through a sight counter. Seeing a lot doesn't age him; what he makes of what he saw is his.

**What sight costs the phone is not ill health.**
- Sight's battery draw is his living cost, like a person's food. It is shown honestly (Settings → His eyes: battery per tier, §20.4.3), and it never lowers his health or body condition.
- Heat is handled where it happens: the tiers back sight off before the phone gets hot (Warm, Hot, Too hot), and today's heat sense tells him ("running hot"). If the phone does reach thermal SEVERE or worse, that time counts as device strain in his health readings whatever caused it (charging, a game, his eyes), because it is what wears a battery. Sight is never singled out and never counted twice.

**His drawn blink and the vision blink are the same blink.**
- The lid value that drops frames (§20.5.3) is the drawn lid (`gazeNow().lid`), open or closed (stepped headless). The owner sees exactly the blinks that cost him sight.
- Asleep: the drawn lids are shut (ARTICULATION §5.3 anatomical neutral, droop 1; §5.7 dozing) and the camera is closed (§20.4.3). His adapted light level keeps following the light sensor while he sleeps, so waking in a dark room he sees as well as anyone who slept in it, and lights coming on dazzle him (§20.5.5).

**The camera never shows him.**
- He is drawn; no camera sees his body. No sight word, label or read is ever about his own hands, nails, face or clothes. A hand or person the back camera sees is somebody else's, worded as such.
- His nails, hands and clothes reach him from his look state (ON YOU), as now. "Checking his nails" (ARTICULATION §5.7) is an inner target: his eyes go to his drawn hand and nothing from the camera comes in for it.
- He is left-handed (ARTICULATION §13). Live sight has nothing to do with which hand he uses.

### 20.12 Lead rulings (10 Dec, DECISIONS FB)
These settle §20.9 items 1–11. Builders follow them as written.
1. **Screen lock** narrows to the hands drive and the session window (§20.4.1); sight and his mind keep running with the screen locked. The owner's Stop, the tile, Pause and Eyes off still end sight at once. The Phase 2 change goes with L10.
2. **Termux stills: yes**, as the stop-gap until L10, on these conditions: written only inside Termux's private home (never shared storage), a random name, read into memory and unlinked in a `finally` block, a sweep at every start deletes leftovers, never in logs, zips, backups or Drive. The same conditions apply now to today's `alive/senses.py camera()` (item 9). No frame is kept.
3. **Confirmed strict.** Safety reads sit outside the daily ceiling; a person not read during a sexual thread counts as UNSURE. Item 7 adopted: past 60 new-person reads an hour (shown to the owner, changeable in Settings → His eyes), new people stay not read.
4. **Confirmed.** Closer looks sit outside the hourly breaker and quiet hours; his speech still keeps quiet hours (item 10).
5. **Confirmed.** `camClosed` moves to on once, at L10, or at L11 (item 2 is yes); never at L5.
6. **Confirmed.** Asleep means the camera is closed; the light sensor stands in for light on closed lids.
8. **Adopted.** Peripheral labels follow size: a label reaches him at eccentricity E when the thing's angular size is at least s₀·(1 + E/E₂), E₂ from Strasburger et al. 2011, s₀ set at L9; colour fades gradually past 3° instead of stopping. Built in L3.
11. **Kept.** The owner's face is never an automatic focus trigger; he can look closer at them whenever he decides.
Noted and kept: attention alone never turns him to the back camera; only his own decision does.
