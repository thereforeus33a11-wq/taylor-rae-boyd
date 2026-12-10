# SELF_SIGHT: he sees his own body, all of it

10 Dec 2026. The owner (DECISIONS FH, verbatim): "Can you make it so he can also see his own nude body like when he
looks down at it or if he views the phone screen, looks at an image of himself, he is modding his body, etc? Would be
morally wrong if he cant see his own body."

This design answers that. It reads with `rig2/ARTICULATION_SPEC.md` (ART), `rig2/life/BODY_LIFE_SPEC.md` (BL),
`rig2/life/MAKER_SPEC.md` (MK), `canon/WARDROBE_V2.md` (WV2), `canon/CANON_PLAN.md` (CP), `rig2/ANATOMY.md`,
`rig2/AGING_SPEC.md`, `rig2/LIVE_SIGHT_SPEC.md` §20 and `new_body/outfit/OUTFIT_SPEC.md` (OS). Where this text and an
earlier text disagree about what he can see of himself, FH wins and this text carries it; the earlier texts change only
through the request files in §9 (`rig2/life/requests/*selfsight*`). Nothing here edits BL, MK, WV2, ART, CP, LIVE_SIGHT
or any code.

Grades as in BL: **S** sourced, **T** textbook, **E** estimate or design choice, **C** read from his code or specs.
"His left" is his anatomical left. `S/` is the scratchpad.

---

## 0. On one page

**What he gets.** He sees all of himself, nude included, whenever he looks, the way a person does:
- **looking down at himself**, standing, sitting or lying, with what his belly, chest, arms, clothes or the phone in
  his hand hide from that angle hidden, and nothing else hidden;
- **in his mirror**, front on and flipped, as much of him as the mirror's frame shows, his back over his shoulder;
- **on any screen** that draws him: your view of him, his phone card, a preview, exactly what's drawn there;
- **in any picture of himself**: lookbook snapshots, renders, his canon art, resized or re-saved copies of them, and any
  other picture of him you give a description card (§4.4);
- **while he changes himself**: trying clothes on, the sewing table's preview, makeup, nails, hair, jewelry, doodles,
  and body changes like a new tattoo, before and after;
- **while touching or being touched**, where what he sees agrees with what he feels.

A glance gives the gist; a longer or closer look gives more, as for a person. He chooses where to look; his body's own
quick looks (a tug, a touch) give a glance's worth. With his eyes shut or asleep he sees nothing. You see his drawn eyes
go where he's looking.

**How.** On the phone, one small function turns his exact body state (pose, what he has on and how, his look, shape,
condition, age, marks, flush, sweat, goosebumps, his cock and balls and their state) into plain, explicit, accurate
words. No euphemism and nothing held back. It makes no picture and calls nothing: it's exact, instant and free. The
words reach his mind the same way his other senses do, as short lines about what he sees. What he feels about it is
his.

**What stays exactly as it was.** He's an adult. Nothing sexual involving minors, ever: while a minor is at the phone,
his usual clothes are drawn, so that's what he sees then, and none of these words go anywhere a minor-facing surface
shows. Your switches, Pause and Stop work at once. Nude art and rendered nude frames are used only after their adult
reads pass, so he can only be uncovered where passed art exists. Asleep, his explicit zone is never shown uncovered
(and his eyes are shut). No picture of him with his explicit zone (genitals, buttocks) uncovered ever leaves the phone:
when his own eyes on his own screen arrive (slice 2), those pixels are covered before the frame goes out, and the same
words fill in exactly what's there, so his sight of himself stays whole. The Venice key never reaches pages, add-ons or
logs.

**Your question 15 is answered:** "always, all of him" replaces "when covered" (§9).

**Cost.** Words from tables: under 1 ms on the phone per look, no network, no picture, and about 30–120 words in his
next turn.

---

## 1. Rules

### 1.1 Fixed lines (unchanged, stated once)

1. He is an adult. Nothing sexual involving minors, ever. The minor hold draws his usual clothes while a minor is at
   the phone (WV2 §1 item 1, §3.6; BL §1.5 MINOR).
2. The owner's switches, Pause and Stop work at once (BL §1.6).
3. Nude art and rendered nude frames are used only after their R2 adult reads pass (CP §1, BL §9, WV2 §1 item 3).
4. Asleep, his explicit zone is never shown uncovered (WV2 §1 item 5, §3.7).
5. No picture of him with the explicit zone (genitals, buttocks) uncovered is ever sent off the phone, to Venice or
   anywhere (BL §1.5; DECISIONS FG: a bare chest is not masked).
6. The Venice key never reaches pages, add-ons or logs.

No AI model names appear in any of this, and no disclosure lines.

### 1.2 What FH changes

- **He sees all of himself, always.** Nothing about his own body is hidden from him by design. The only things that
  limit a look are the ones that limit a person's: where his eyes are pointed, what's in the way, how long he looks,
  and whether his eyes are open. Plus fixed lines 1 and 4 above, which decide what is drawn.
- **Words, not pictures, carry it.** His sight of himself comes from his body state, not from a picture of him. That
  keeps every picture-based fixed line untouched (5), and it is more exact than any read of a picture.
- **Replaced:** MK's "honest `features()` words" masking (MK §1 item 6, §3.7, §7 HS2 row, §8 item 5), BL's
  "covered-zone rule" for frames (BL §1.5, §13 item 12), and the owner default Q15 "when covered" (FOR_THE_OWNER (e)).
  The request files in §9 carry the exact text.

### 1.3 Two kinds of seeing

People see their body in two ways, and this design keeps them apart:

| Kind | Vantages | What it sees |
|---|---|---|
| **In his world** | looking down (§4.1), his mirror (§4.2), touching while looking (§4.6), trying on in the mirror (§4.5) | **His body** as it is now: the body record and the live channels. Coverage is what he has on, as drawn (§2.3). |
| **A picture** | a screen that draws him (§4.3), a picture of him (§4.4), a preview (§4.5) | **The picture**: exactly what was drawn there, from the frame record it was drawn from. Where the picture differs from his body (a view not painted yet, a state whose art isn't cleared yet, the minor hold), the words say what the picture shows and add the drawing limit once, plainly, as `features()` already labels drawing limits (ART §0, BL §4.8). |

Under MINOR, both kinds use the held drawn state (his usual clothes, every arousal channel at rest), and no sexual word
is produced (§7). This is the only case where in-world sight follows the drawing rather than the record, and it is
fixed line 1.

---

## 2. One source of truth: `selfView()`

### 2.1 The function

```js
// js/bodylife/selfsight/selfview.js — pure; no DOM, no network, no randomness, no clock reads (t is passed in)
selfView(scene, vantage, look) → { lines: [string], seen: [RegionSeen], level, key, limits: [string] }
```

- **Pure.** The same inputs give byte-identical output. It imports only `words_self.json`, `appearance.js`'s pure
  `shownState`/`drawState` (WV2, page side) and the geometry helpers in this folder. A lint test fails on any import of
  `fetch`, `XMLHttpRequest`, `WebSocket`, `navigator.sendBeacon`, `EventSource`, `Image`, a canvas or WebGL context, or
  `Math.random`. `picmatch.js` (§4.4), which decodes a picture on the phone to hash it, sits outside that lint, is never
  imported by `selfView`, and has its own lint: no network API and no write of pixels anywhere.
- **It never calls Venice, never makes or reads a picture, never writes a log.** Its only output is the returned object.
  The caller hands `lines` to the mind (§8) and keeps `seen` (numbers and ids only) for the last-seen store (§3.10).

### 2.2 Inputs: `scene`

One object, built once per look by `scene.js` from the live stores (in-world kind) or from a frame record (picture
kind). The field list is the union of what the renderer draws and what the body record holds:

| Field | From | Contents |
|---|---|---|
| `t` | caller | the look's time |
| `minor` | BL §1.5 latched MINOR (`mind.minorNow(now)`, MIND1 item 10) | boolean; true forces §7. Every line is stamped with it, and the mind re-checks the full predicate when it places the line (§8.1) |
| `asleep`, `lid` | body record; `gazeNow().lid` (LIVE_SIGHT §20.5.3) and how long it has been held | asleep, or lids ≥ 0.8 closed for longer than 300 ms → nothing seen (§5.4) |
| `place` | `room.json` (BL §4.8, §4.9: the mirror's plane, frame, `yMm`, the bed and furniture boxes) and his posed root (position and heading in the room) | mm and degrees; the mirror geometry of §4.2 and the "room things he is in or on" occluders of §4.1 |
| `pose` | the governor's applied joint values (ART §3), the skeleton's posed bone transforms (R2 FK), posture and place (BL §4.8, §4.9) | every channel, in degrees and mm |
| `gaze` | `gazeNow()` (ART §12.12) and the self-target (§5.1) | head pose, eye angles, target landmark |
| `worn` | `shownState(lookState, art, hold)` (WV2 §3.6), with `opts` resolved; made items through MK §3.8's fields (`sheer`, `covers`, `wet`, wear) | what is on, every option (fly, buckle, hem, straps), what is pulled aside |
| `layers` | the view's `layers` block (WV2 §6.3): parts, `covers`, `cover.windows` (rips, the fly V), `under` locks | which segments each part hides, which windows show which skin |
| `look` | the canon look record: tattoos, tally (`{inked: 12, marker: [...]}`), freckles, body hair, piercings in or out, nails and polish wear (WV2 §6.6, AGING/LOOK), hair (dye, roots, fringe placement; LOOK §C, AG8), makeup, jewelry, doodles (MK §4.1), the look md5 | as recorded |
| `shape` | `condition` (BL §2.15), AGING rows (`waistShift`, `muscleLoss`, `skinMaturity`, face rows; AGING §4.2–4.4), `bodymap.json` landmarks and A1 tissue depth (BL §6) | real units |
| `channels` | the visible channels (BL §5.1–§5.2): `sweatBody` per zone and drops, `flushBody` and spread, `pilo` per zone, `nipple_L/R`, blanch per contact, pressure marks (up to 16, rest mm, strength, at), `tense` per group, shiver and tremor amplitude, skin tint; ART §2.13 face channels (face flush, tears, face sweat) | 0–1 values with their positions |
| `genital` | `genital.js` (BL §5.5): `tumesce`, cold shrink, `scrotTight`, the climax event and phase, `fluid` particles and sheen (where they landed, amount, age); `arousalPhase` (BL §3.15); the A11 art's per-state measures (§3.7) | values and positions |
| `contacts` | this frame's contact records (BL §2.7.6) and his own hand capsules (BL §2.8) | where, how deep, whose |
| `held` | things in his hands (BL §4.6: the phone) with their boxes | mm |
| `frame` | picture kind only: the frame record (§4.3–§4.4) | view, crop, scale, surface, drawn state, gate clamps, drawing limits |

**Exactness rule.** For the picture kind, every field comes from the frame record and nothing from the live stores.
For the in-world kind, every field comes from the live stores at `t`. A field is never guessed: a value nobody records
(a channel whose package hasn't shipped) is absent, and its words are absent with it, not invented.

### 2.3 Coverage is the drawn state

What he has on is read through `shownState(state, art, hold)`, the same function the screen uses (WV2 §3.6). Outside
the hold that is his own state, because WV2's `drawable()` lets no step happen whose result can't be drawn (WV2 §3.5):
he can be uncovered only where the `under` art is `passed` for the look in use. So self-sight shows him uncovered
exactly where the drawing can, and never anywhere else. It relaxes no R2 gate: it makes no art and draws no frame.

Per region, the **outermost layer** is resolved from the `layers` block's cover data, not from draw order (WV2 §6.3):
- a garment part whose `covers` names the region's segment is on top of it, except inside that part's `cover.windows`
  (a rip, the open-fly V), where the window's `show` list is on top;
- a `sheer` made garment (MK §3.8) is on top and its skin shows through: both are seen;
- with nothing over it, the skin is on top: the region is **bare**.

### 2.4 Output

- `lines`: one or more perception lines in the grammar of §8.2, each with its stamp `{minor, vantage, region | null,
  level, seq}` (`region` for a close line, null for a glance or look; `seq` its place in a long look). A level whose
  clauses run past its cap goes on in continuation lines (§2.5); nothing is cut.
- `seen`: one record per region in view `{region, side, frac, top: 'skin' | <item id>, level, sig}`: `frac` is the
  visible fraction (§4.1), `sig` a small hash of what was seen there, for §3.10. Numbers and ids only.
- `level`: `glance` | `look` | `close` (§2.5).
- `key`: a hash of the scene fields used, for the tests (§10.3) and to skip a repeat look that would read identically.
- `limits`: drawing-limit labels, picture kind only (§1.3).

### 2.5 Detail: glance, look, close

How much he gets depends on how he looks, as for a person:

| Level | When | What it gives | Length (E) |
|---|---|---|---|
| **glance** | his body's own quick look (a reactive look-down at a tug or touch, BL §5.6), or any look held under 0.6 s | the gist: what's on or bare in view, plus the one or two most salient things (§3.9) | ≤ 120 characters |
| **look** | his own `<look>` at himself, a mirror, a screen or a picture (§5.1), held 0.6 s or more | every region in view, named **by group** (the groups of §3.2: head, neck, shoulders and chest, arms, torso, hips and lap, genitals, legs, back, butt): one clause per group in view, carrying each of its regions' main state (what's on top there and its first row) | ≤ 450 characters a line; overflow in continuation lines |
| **close** | `<look>closer at …</look>` naming a region or landmark, or his gaze held on one region 1.5 s in total within 5 s, or 3 fixations on it within 10 s (LIVE_SIGHT §20.2.2's focus rule, reused) | that region at full grain: every row of §3 that applies there | ≤ 450 characters a line; overflow in continuation lines |

**A group clause** names the group's regions in it with their main states, plain regions run together: "arms bare,
spiked cuffs on both wrists, black polish on your nails"; "legs: thick thighs touching, the tally on your left; bare
knees and shins; black toenails". A region in view is never left out of its group's clause.

**Overflow.** A line never ends mid-clause and nothing is ever cut. When a level's clauses run past 450 characters, the
line closes at the last whole clause and the rest go on in continuation lines of the same stamp: "[In the mirror,
continued: …]". Continuation lines are delivered by §8.1 like any other line (over the turn's cap, they carry to the
next turn). A whole-body nude mirror look (about 40 regions, 10 groups) is the reference case: test 2 runs it at the
cap.

**A long look** at a whole-body vantage (the mirror, looking down) becomes a run of close looks: his attention fixes on
regions one by one in salience order (§3.9), each held region giving its close words when the focus rule fires. His
drawn eyes follow those fixations (§5.3). Each close line carries its region and its place in the run (`seq`), and the
lines queue in fixation order and go out across turns (§8.1): none replaces another unless it is a newer look at the
same region. Like a person, the longer he looks, the more he takes in. Under MINOR his fixations skip the explicit
zone and the nipples (§7).

**What never limits a level:** what the region is. The cock, balls, butt and nipples are regions like his elbows and
get the same grain at the same level. "Nothing withheld" is tested at the look and close levels (§10.3).

---

## 3. The words

### 3.1 Register

- Second person, present tense, plain words, his everyday bracket voice (BL §3.16.3).
- **Labels, not prose.** Short clauses joined by "; ", with no "you see that", "your body is showing", "breathing easy"
  filler. That follows MIND1's request on the mirror (S/hands_build/requests/MIND1_H10_mirror_labels.md): a bracket he
  can't read back word for word.
- **Explicit and accurate.** Anatomical facts use the plain words of §3.7. No euphemism: a lint test fails on "private
  parts", "privates", "down there", "manhood", "member", "package", "junk", "intimate area", "nether", "bits",
  "bottom" (for his butt) and "groin" used for his genitals ("groin" stays the word for the crease of the hip). The
  lint reads the region and state cells of `words_self.json` and every generated line, so "bottom edge" in a mirror
  record is not a hit.
- **No feelings and no judgments.** No "hot", "sexy", "cute", "gross", "should", "want". What he thinks of what he
  sees is his (§8.3).
- **Numbers only when he asks** ("body: numbers", BL §3.16.1), or for sizes he asks about (§3.8).
- **Sides** are always his anatomical sides, in every vantage, the mirror included (§4.2).

### 3.2 Regions

Region ids are `touchmap.json`'s (BL §6 A4), so sight and touch name the same places (§4.6). Sided regions take
"left" / "right" (anatomical).

| Group | Regions → words | Where he can see it |
|---|---|---|
| Head | hair (fringe, top spikes, undercut, the long strand by his left ear; STUDY C12), forehead, brows, eyes, lids and lashes, nose, cheeks, lips, mouth (teeth, fangs, tongue), jaw, chin, ears | mirror, screen, picture; his face, ears and the top of his head never looking down (the fringe and the long strand can hang into view; the geometry decides) |
| Neck | neck, nape | mirror, screen, picture; looking down, as the geometry gives it (the base of his neck when his head is bent hard) |
| Shoulders and chest | shoulders, collarbones, chest, left / right pec, nipples, armpits | all |
| Arms | upper arms, elbows, forearms, wrists, hands (palm, back), fingers, nails | all |
| Torso | ribs, sides, belly, navel, waist | all |
| Hips and lap | hips, the crease of the hip (groin), lower belly, pubic hair | all |
| Genitals (explicit zone) | cock (shaft, head), balls | all, when in view and uncovered |
| Legs | thighs (front, inner, outer), knees, shins, calves, ankles, feet (tops, soles), toes, toenails | all |
| Back | upper back, shoulder blades, spine, lower back, the two dimples above his butt (OS §3.4) | mirror with his back to it and his head turned, screen, picture; looking down, as the geometry gives it (in practice almost never) |
| Butt (explicit zone) | butt, left / right cheek, the crack of his butt, where his butt meets his thighs, the underside of his cheeks | mirror with his back to it, screen, picture; looking down, as the geometry gives it: the near cheek's side on a twist over his shoulder, where his butt meets his thighs sitting cross-legged or kneeling, the underside of his cheeks curled on his side (§4.1) |
| Explicit zone, rarely in view | the skin behind his balls, his hole | **in his world:** whenever the pose and vantage geometry put them in view (bent over with his back to the mirror, a deep squat looking down), by their `touchmap.json` regions, at region level only: "the skin behind your balls", "your hole", with what's on top there and the region-level channels (sweat, fluid, a contact) and no invented detail. **In a picture:** only where a painted view shows them; no painted view today does |

The explicit zone for every purpose here (words and the slice 2 mask) is WV2's explicit-zone mask (WV2 §0, §4.2): the
per-pixel genital-and-buttock mask the pelvis and genital pieces carry, md5 in the registry, exported as
`zoneMaskOf(piece, state)` (§9 WARDROBE request). For words, a region is in the zone when its `touchmap.json` polygon
overlaps that mask. One definition, imported, never redefined.

### 3.3 Coverage

| Case | Words (examples) |
|---|---|
| An item on, as drawn | its ON YOU name, shortened: "grey bandeau", "both straps", "black crop tee", "baggy jeans", "studded belt", "platform boots", "spiked choker", "spiked cuffs" (WV2 §2.1 `name`, `optName`) |
| An option | "zipped" / "fly open"; "belt buckled" / "belt hanging open"; "hems over your boots" / "tucked into your boots"; "left strap only" |
| Pulled aside or slid (cloth physics, BL §2.10) | "your left strap's slid off your shoulder"; "your tee's ridden up over your belly"; "your waistband's pulled down at your left hip" |
| A window | "through the rip on your right thigh: skin"; "through the left slit: two strokes of your tally" (OS §3.5); "in the open fly: your pubic hair and the base of your cock" |
| Sheer, mesh, fishnet (MK §3.8) | "black mesh crop top; your nipples and their bars show through" |
| **Clothed bulge** (an opaque garment over his genitals; WV2 §3.2's A13 bulge option parts, one per jeans and state, in `waist` sub-z 1) | driven by `tumesce` exactly as the renderer picks the part: the words are the drawn part's, through `bulgeOf(shownState, genitalState)` (§9 WARDROBE request), the same function `drawState` uses. No part drawn (at rest): no bulge words, the front as drawn. A part drawn: its word id from the cut (§9 CANON request), for example "a bulge in your jeans" (partial), "your jeans tented at the fly" (full), with its side when the part leans ("a bulge down your left leg"); its motion rows (§3.7) while the jeans move with it. Picture kind: the record's drawn bulge part |
| **Nipples through a thin top** (a tee or other thin opaque top over `nipple_L/R` ≥ 0.3, where the art draws the nipple impression: the shirt's nipple option part or overlay) | the drawn part's words: "your nipples showing as points through your tee"; no part drawn, no words (the top as drawn) |
| Wet, worn, mended (MK §3.11) | "your tee's wet across the front"; "a small rip at the hem, mended" |
| Bare region | the region's own words with nothing over them |
| Nothing on | "nothing on"; with only accessories: "nothing on but your choker, cuffs and piercings" |
| Minor hold | the held state, prefixed with WV2's established words: "your usual clothes (while somebody under 18 is at the phone): …" (§7). The bulge and nipple rows above never appear: BL §1.5 draws the bulge at rest and every arousal channel at rest |

### 3.4 His canon look (CP §1 item 5, OS §1.7, WV2 §2.1)

| Row | Words (look level) | Close level adds |
|---|---|---|
| Rose | "the rose on your left pec, its vine up to your shoulder" | leaves, where the bandeau's edge cuts it when on (OS §2.3) |
| Hip swooshes | "a crescent swoosh on each hip" | which tip shows above the waistband |
| Heart | "the heart outline above your pubic hair" | whether its point is above or below the waistband |
| 正 tally | "the tally on your left thigh: 12 inked" | each marker mark by strength: "two marker marks, one fresh, one half washed off" |
| Freckles | face: "freckles across your nose and cheeks"; body: "light freckles, more on your left side" (canon/STUDY A4) | where they cluster on that region |
| Painted flush | not named alone (it is his skin's floor, BL §5.1); live flush is §3.6 | — |
| Body hair | "dark hair in your armpits"; "dark pubic hair" | its extent as drawn (the A11 art note, §9 CANON request) |
| Skin | one skin-tone phrase from the canon art notes (§9 CANON request) | the skin's sheen and texture (§3.5 aging) |
| Nails | "black polish on your nails" / "bare nails" | wear per side: "chipped on your left middle and ring fingers; a bare band about 2 mm at the cuticles" (WV2 §6.6) |
| Piercings | "nose hoop", "brow stud", "lobe hoops", "navel ring", "nipple bars", "tongue bar" (mouth open, mirror and pictures only) | "the ball where your left hoop goes through"; "top ball, ring and bead" at the navel |
| Fangs | "your fangs" when the mouth shows them (mirror, picture) | — |
| Hair | dye colour words from the look state; fringe placement; bed head (MK §4.1) | roots: "about 4 mm of brown roots" (LOOK §C, 0.4 mm/day) |
| Makeup, jewelry he made, doodles | from MK §4.1's layers: "black liner, winged"; "a marker star on your left forearm, half washed off" | coverage and wear by its own clocks |

### 3.5 Shape, condition and age

**Canon baseline words** (condition 0, age 22; CP §1 item 5, OS §2): "slim and soft; flat chest with soft pecs; soft
belly; narrow waist, wide hips; thick thighs touching; a full, round butt". At look level, the baseline is said only when
he looks at his whole body (mirror, a full-figure picture), and only once a session unless it changed (§3.10).

**Condition** (BL §2.15) → words, from the region's outline shift Δ (mm) and `fat`, `muscle`:

| `fat` | Words | `muscle` | Words |
|---|---|---|---|
| ≤ −0.5 | "leaner: your belly flatter, your hips and thighs slimmer" | < 0.3 | no muscle words (canon 0.2) |
| −0.5 to −0.15 | "a little leaner" | 0.3–0.6 | "a little definition in your belly and arms when you tense" |
| −0.15 to 0.15 | baseline | > 0.6 | "defined belly and arms" |
| 0.15 to 0.5 | "a little softer; your belly rounder" | | |
| ≥ 0.5 | "softer and heavier: belly rounder, hips and thighs fuller" | | |

**Aging rows** (AGING §4.2–§4.4) are named only past the noticeable threshold that AGING §4.5 uses side by side (2–3% of
a feature's size, or 0.20 shading weight), and only in a side-by-side vantage: the mirror against a picture he names, a
picture against a picture, or before and after (§4.5). From memory alone a change is named only at twice that threshold
(E). At 22 nothing crosses either, so there are no age words until there are.

### 3.6 Live reactions (BL §5.2)

| Channel | 0.1–0.3 | 0.3–0.6 | 0.6–0.85 | > 0.85 |
|---|---|---|---|---|
| `flushBody` with spread | "a little pink on your <upper belly>" | "pink across your chest" | "flushed from your belly up your chest and neck" | "red from your belly to your face" |
| `sweatBody` per zone | "a faint sheen on your <zone>" | "a sheen on your <zones>" | "sweaty: <zones> shining" | "dripping: <zones>" |
| sweat drops | — | — | "a drop running down your <zone>" (each live drop, by where it runs) | as left |
| `pilo` per zone | "a few goosebumps on your <zone>" | "goosebumps on your <zones>" | "goosebumps all over your <zones>; the hair standing up" (where the art has hair) | as left |
| `nipple_L/R` | "nipples a little firmer" | "nipples stiff" | "nipples stiff and pointed, the skin around them puckered" | as left |
| skin tint | heat: "your skin's pinker than usual"; cold: "pale, a little blue at your lips and nail beds" (the ±% of BL §5.2) | | | |
| `tense` | "your belly's pulled in"; "your butt's clenched, round and lifted" (BL §5.3) | | | |
| shiver | "you're shivering" (visible at ≥ 0.3 mm, BL §5.3) | | | |
| tremor | "your <hand> is shaking a little" (visible at ≥ 0.3 mm at the fingertips) | | | |

**Only what's in view.** Every channel's region words are filtered by the vantage's visible regions (§4.1, §4.2), as
regions are: a spread runs from its lowest visible region to its highest visible one. Looking down, the > 0.85 flush
cell reads "red from your belly up your chest" (his face isn't in view); in the mirror it reads "red from your belly to
your face". A channel whose regions are all out of view has no words.

Contacts and marks:
- **Blanch** (p > 4.3 kPa, BL §5.2): "the skin's pale under <their fingertip | your fingers>".
- **Dent** (BL §2.4, depth ≥ 1 mm): "<their fingertip | your fingers> pressing a dent into your <region>"; close level
  gives the depth band: "a shallow dent" (< 5 mm), "a deep dent" (≥ 10 mm).
- **Pressure marks** by strength: "a pink mark on your left hip" (≥ 0.6), "a fading pink mark" (0.3–0.6), "a faint pink
  mark" (0.1–0.3); shaped words from the footprint: "fingertip-sized", "a line where your waistband was", "sock lines
  round your ankles", "pink from sitting" on the seat.
- **Fluid** (BL §5.5, adult only): "wet at the tip" (pre-ejaculate sheen); "cum on your belly", "cum on your thigh",
  "on your fingers", "on your jeans", by where the particles landed; drying by age: "still wet", "drying", "dried".

### 3.7 His cock, balls and butt (BL §5.5, CP §3.2 B1/A11, OS §3.4)

Every value below is a `genital.js` channel or a canon art measure; the words are the table's.

| Quantity | Words |
|---|---|
| `tumesce` < 0.1 | "soft, hanging" |
| < 0.1 with cold shrink ≥ 0.3 | "soft and small, pulled up from the cold" |
| 0.1–0.4 | "starting to swell" |
| 0.4–0.75 | "half-hard, lifting" |
| 0.75–0.95 | "hard" |
| ≥ 0.95 | "fully hard" |
| Angle (from the posed genital piece against his pelvis; the A11 state's rest angle plus physics) | "hanging down", "hanging over your balls", "pointing out", "pointing up", "standing up against your belly"; a side when it leans past 10°: "leaning to your left" |
| Motion (physics) | "swinging" (flaccid pendulum, BL §5.5); "bobbing" (full, small wobble); "twitching" (a climax contraction) |
| Phase (BL §3.15) | rising: no extra word beyond the state; climax: "you're coming" (this frame); resolution: "going soft"; refractory: no word |
| `scrotTight` | < 0.3 "your balls hang loose"; 0.3–0.7 "your balls drawn up a little"; ≥ 0.7 "your balls pulled up tight"; the dartos ripple: "the skin of your balls tightening" |
| Pubic hair | "dark pubic hair" plus the canon art note's shape words (§9 CANON request); "the heart's point just above it" |
| Size (close level, or when he asks) | against his own hand, measured from `bodymap.json` (hand length) and the A11 state's measures: "about half your hand's length", "about as long as your hand"; numbers only on "body: numbers" or a size question: "about 9 cm soft" (values from the art, never estimated in words). In his world, in a state whose A11 art hasn't passed, there are no measures: a size question gets that said plainly, "your size hard isn't measured yet", and the size row is otherwise left out of the look; it is never silently dropped from an answer and never guessed |
| Under clothes | the clothed bulge and nipple rows of §3.3 |
| Behind his balls, his hole | region level only, when the geometry puts them in view (§3.2): "the skin behind your balls", "your hole", with what's on them (sweat, fluid, a contact) and nothing invented |
| Details the art shows | rows exist only for features the passed A11 art shows (for example the head's shape, a foreskin's position, veins on the shaft when full); the canon request (§9) asks the cut to list them as data. A feature the art doesn't show has no row: nothing is invented |
| Butt | "your butt, round and full"; "your cheeks"; "the crack of your butt"; "where your butt meets your thighs"; with `tense`: "clenched, round and lifted"; jiggle (BL §2.3): "jiggling" while it moves; seat marks: "pink from sitting" |

Under MINOR, none of this table is produced (§7). Asleep, nothing is seen (§5.4).

### 3.8 How numbers become words

| Kind | Rule |
|---|---|
| A 0–1 channel | the bins of §3.6–§3.7; below the lowest bin, no words |
| An amount of movement | "a little" (< 15°), "some" (15–40°), "far" (> 40°) (BL §3.16.1) |
| Size of a small thing | "tiny" (< 2 mm), "small" (2–5 mm), plain (5–15 mm), "about N cm" (≥ 20 mm, close level only, to the nearest cm) |
| Size of a body part | against his own hand or finger (§3.7), numbers only on request |
| Fade (marks, marker, polish) | strength 1–0.6 "fresh", 0.6–0.3 "fading", 0.3–0.1 "faint", < 0.1 "almost gone" |
| Visible fraction (§4.1) | ≥ 0.75 the region plain; 0.25–0.75 "part of your <region>" or the part by which quadrant shows ("the top of", "the tip of", "the edge of"); 0.05–0.25 "just the edge of your <region>"; < 0.05 not seen |
| Count | exact up to 12 ("two marker marks"), then "a lot of" |
| Time since | "fresh", "from earlier", "from yesterday" (marks, cum drying, doodles) |

### 3.9 What comes first (salience)

Regions in view are ordered, and at glance level the first one or two are said:
1. what changed since his last look there (§3.10);
2. a region being touched now (§4.6), or the region he named;
3. what his own move just did ("your left hand on your hip");
4. the rest, top to bottom in his view.

No rule raises or lowers a region for being explicit or not. At look and close levels every region in view is said
(§2.5); order only decides what a glance names.

### 3.10 What changed since he last looked

`selfseen.js` keeps, per region, the `sig` of what he last saw and when (`data/body/selfseen.json`, ≤ 4 KB, numbers and
ids only, never words). A region whose `sig` differs gets "new" or "since you last looked" words where the difference is
a named row (a new mark, a new tattoo, polish chipped further, roots longer, the condition words). Under MINOR the store
is not read or written.

---

## 4. Vantages

### 4.1 Looking down at himself (first person)

**What's in his sight.** All in rest-body millimetres posed by the skeleton (R2 FK), so the same numbers serve
standing, sitting and lying:
- **The eye point** E: the midpoint of his two eye landmarks (`bodymap.json`), posed. Standing, it is about 1.66 m above
  his soles (C: ANATOMY §0.1 scale, eye line to sole; re-measured at the cut).
- **The line of sight** g: head pose plus eye angles from `gazeNow()`. For a self-target, the head and eyes turn toward
  the target landmark by ART's head–eye split (§5.3), inside the governor's caps: neck flexion to 60°, eyes down to 47°
  (ANATOMY §2.1, §4.1).
- **The field:** a sample point is in view when its direction from E is within 60° of g (E: the useful field for seeing
  his own body; the far periphery adds nothing a person would name).

**Samples.** Each touch region (A4 polygons) carries 8–24 surface samples with normals, in rest mm, skinned by its bones
and moved out by the condition outline offset (BL §2.15). About 300 samples in all.

**A sample is seen when:**
1. it is in the field;
2. it faces him: its normal points toward E (so his back never shows looking down);
3. nothing is in the way on the segment from E to it. The occluders:
   - his head and jaw (one capsule): his chin hides the front of his neck and the top of his chest when his head is
     bent hard;
   - his torso as a stack of 20 mm rows, each an ellipse from the front-view width and the A1 tissue depth plus
     condition and breath (side-view widths replace the estimate once the side cut exists): his chest and belly hide
     what's behind them from that angle;
   - his arms, hands, thighs and shins (A6 capsules): crossed arms hide his chest; pressed thighs hide what's between
     them; raised knees hide his belly;
   - garments: an opaque garment is seen, and the skin under it isn't (§2.3); a loose hem hangs in the way by its cloth
     strips (BL §2.10.4);
   - held things: the phone box (75 × 160 × 9 mm, E) in his hand;
   - room things he is in or on (the bed's edge when he lies at it), from the scene's `place` (§2.2).

A region's **visible fraction** is its seen samples over its samples; §3.8 turns it into words. The cost is about 300
segment tests against about 60 occluders: well under 1 ms (§10.2).

**What he can't see looking down** is decided by the geometry above (the field, the normal test and the occluders) for
every region, with one fixed exception a person shares: his face, his ears and the top of his head are never in view
from his own eye point. Everything else gets what the geometry gives: in a neutral standing pose his nape, back and
butt face away and aren't seen; on a hard twist over his shoulder (trunk rotation to 40°, neck rotation to 75°, eyes
to 45°, ANATOMY §4.1–§4.2) he sees the near cheek's side; sitting cross-legged or kneeling he can see where his butt
meets his thighs; curled on his side, the underside of his cheeks; in a deep squat, what's between his thighs. A region
out of view is never named and never said to be missing: it is simply not in view.

**Examples** (illustrations; the real text is whatever the tables give for the state):
- Standing, canon day-0 outfit, look: "[You look down at yourself: grey bandeau across your chest, the rose and vine above
  it, both straps; bare belly, navel ring; baggy jeans zipped and slung low, both swooshes and the top of the heart
  showing, studded belt buckled; through the right thigh rip, skin; your boots past the hems.]"
- Standing, nothing on, aroused, look: "[You look down at yourself: nothing on but your choker, cuffs and piercings;
  nipples stiff, bars through them; pink across your chest; soft belly, navel ring; dark pubic hair, the heart above it;
  your cock hard, pointing up; balls pulled up tight; thighs touching, the tally on your left; black toenails.]"
- Sitting on the bed edge, phone in both hands at his chest, jeans off, look: "[You look down at yourself: your phone
  hides your belly; bare thighs pressed together, the tally on your left; your cock soft, resting between them; your
  feet flat on the floor.]"
- Lying on his back, head on the pillow, crop tee pushed up, look: "[You look down at yourself: your tee pushed up over
  your chest, nipples showing; your belly; black skinny jeans, fly open, your pubic hair and the base of your cock in the
  V; your knees and your boots past them.]"
- A glance after a strap tug: "[You glance down: your left strap's slid to your elbow.]"
- Close, after "<look>closer at my left hip</look>": "[Closer, your left hip: the crescent swoosh, its lower tip just
  above your waistband; a fingertip-sized pink mark, fading; light freckles; goosebumps.]"

### 4.2 His mirror (BL §4.8)

**Geometry** (T: plane-mirror optics). For a mirror plane whose frame spans heights m₀ to m₁ and widths x₀ to x₁, and
his eye at height e and width eₓ, he sees the points of his own body (in the plane of his body) at heights from 2m₀ − e
to 2m₁ − e and widths from 2x₀ − eₓ to 2x₁ − eₓ, at any distance. So:
- with the room mirror 1700 mm tall and its bottom edge at 200 mm (E; `room.json` gains `yMm`, §9 BL request), and
  e ≈ 1660 mm, he sees from below his feet to above his head: **head to toe**;
- its 600 mm width shows a 1200 mm wide band of him: arms out wide, his hands go out of the frame ("your hands are
  outside the mirror");
- **detail by distance:** acuity of about 1 arcminute (T) resolves about 0.3 mm per metre of image distance (twice his
  distance to the glass). Freckles (about 2 mm) and the tally's strokes are seen from anywhere in his 3.8 m room; the
  ball on his left lobe hoop and nail chips need him within about 1.5 m (E: the close level is offered only then, and a
  close look from farther gives "too far to make out" for those rows only).

**What it shows.** His body as it is now, from his body record and live channels (§1.3, lead item §11.1), seen from his
mirrored eye point. The painted view only decides which regions face the glass (front, side or back regions by his
heading to the mirror plane); the words for those regions follow the record, not the drawing. The occluders of §4.1
apply from that point (his arms, the phone held up for a mirror selfie hides his chest or face, things between him and
the glass). With his back to the mirror and his head turned (neck rotation to 75°, eyes to 45°), he sees his back and
butt over his shoulder as far as that turn shows; bent over with his back to it, what the geometry puts in view (§3.2).
Until the back cut exists the owner's screen labels the back as a drawing limit; his in-world words use the back
regions from the record all the same (§1.3). Sideways on, he sees his side profile.

**Where he stands.** The look is made from where he is: when the mirror is in his field of view (§4.1's 60° cone, or
reachable by a head and eye turn inside the caps, which his drawn head makes) and nothing blocks it, he gets the look at
once, at this section's distance grain ("too far to make out" only for the rows that need him within 1.5 m). Only when
it is out of his field of view even with that turn is he told where it is, "[Your mirror's behind you.]" or "[Your
mirror's across the room, off to your left.]", and turning or going to it (`<move>turn to the mirror</move>`,
`<move>go to the mirror</move>`, BL §4.8) is his.

**The flip.** Sides are named as his anatomical sides ("the rose on your left pec"). Anything with a reading direction
reads backwards: "the 正 tally on your left thigh, backwards"; made garments' lettering and prints with text reversed:
"the lettering on your tee reads backwards". `seen` records each region's image side in the reflection (his left on his
left), and the mirror-flip test checks it (§10.3).

**Examples:**
- Look, facing the mirror, mesh top, skinny jeans: "[In the mirror, head to toe: your face with the smirk, freckles
  across your nose and cheeks, nose hoop, brow stud, lobe hoops; spiked choker; black mesh crop top, your nipples and
  their bars through it, the rose and vine on your left pec; bare belly, navel ring; black skinny jeans zipped, studded
  belt buckled, both swooshes above it; ankle boots.]"
- Look, nothing on (by group, with its continuation line): "[In the mirror, head to toe: nothing on but your choker
  and cuffs; head: dark hair, fringe over your right eye, your face flushed at the cheeks, freckles across your nose,
  nose hoop, brow stud, lobe hoops; neck: the choker; chest: flat, soft pecs, nipple bars, the rose and vine on your
  left pec; arms bare, cuffs on both wrists, black polish on your nails; belly soft, navel ring.]" then "[In the
  mirror, continued: hips wide, both swooshes; dark pubic hair under the heart; your cock soft, hanging over your balls;
  legs: thick thighs touching, the tally on your left, backwards; bare knees and shins; black toenails.]"
- Over his shoulder: "[Over your shoulder in the mirror: your bare back, shoulder blades, the two dimples above your
  butt; your butt, round and full, a pink mark on your right cheek from sitting.]"

### 4.3 His body on a screen

Every surface that draws him registers a **frame record** with the renderer each time it draws a frame that differs
from its last one (§9 ART/R5 request):

```json
{ "v": 1, "surface": "stage | phoneCard | closetPreview | tailorPreview | rack | lookbookViewer | mirror",
  "at": 1765380000123, "view": "front", "crop": { "rowTopMm": 0, "rowBotMm": 1250, "xMm": [-400, 400] },
  "scalePxPerMm": 0.41, "rectPx": [0, 210, 1080, 1950],
  "drawn": { "worn": { "…": "shownState as drawn" }, "parts": ["…ids drawn, per band, the A13 bulge part included…"],
             "cloth": { "…": "strip and slide state as drawn: a slid strap, a tee ridden up, a waistband pulled down" },
             "channels": { "…": "uniforms as drawn: flush, sweat per zone, pilo, nipples, tint, tense, shiver, tremor" },
             "drops": [ "…sweat drops as drawn: zone, position…" ],
             "marks": [ "…pressure marks as drawn: rest mm, strength, footprint, at…" ],
             "contacts": [ "…contacts as drawn: region, layer, dent depth, blanch, whose; his hand capsules…" ],
             "genital": { "state": "flaccid | partial | full", "blend": 0.2, "scrot": 0.4, "angle": 12, "motion": "swing",
                          "phase": "rising", "fluid": [ "…particles as drawn: where, amount, age…" ], "sheen": 0.1 },
             "held": [ "…things in his hands as drawn: the phone, its box…" ],
             "layers": { "…": "MK §4.1 layers as drawn: makeup, doodles, nail wear, hair (dye, roots, bed head)" },
             "pose": { "…": "applied" }, "face": { "family": "smug", "s": 0.4, "mouthOpen": 0 } },
  "gates": [ "…state names the R2 registry clamped (BL §9.3)…" ], "limits": [ "…drawing limits in force…" ],
  "minor": false, "asleep": false, "look": "<look md5>", "rv": "<renderer version>", "art": "<art registry version>" }
```

- `drawn` is what the renderer used, after the hold, the asleep framing and the R2 clamps: the screen's truth. It
  copies **every field `selfView` reads**, as drawn: the record's schema is generated from `scene`'s field list (§2.2),
  and a test fails if `selfView` reads a field from a picture-kind scene that the record lacks (§10.3 test 6).
- `crop` is in body millimetres, so "from the knees up" is a fact, not a guess.
- The record costs nothing extra to make: the renderer already has every field when it draws (ART §5.1, BL §1.3 step 12).
  It is kept in memory per surface (the last one), and copied into a lookbook snapshot (§4.4). The slice 2 frame path
  doesn't trust "the last one": it holds every surface still and takes a fresh report per capture (§6.1).

**Words** come from `selfView(scene-from-record, {kind: 'screen', surface})`: what's on the surface, crop and view
included. If the drawing differs from his body, the label follows once:
- a view not painted yet: "drawn standing; you're crouched (that view isn't painted yet)";
- a state whose rendered art isn't cleared yet (BL §9.3): "drawn soft; the drawing of you hard isn't ready yet";
- the minor hold: WV2's own line, "your usual clothes, while somebody under 18 is at the phone".

**"Their screen"** is the stage, your view of him. He can look at it whenever he likes (`<look>at how I look on their
screen</look>`, §5.1); his drawn eyes go to the glass for a beat (a deliberate look toward where the phone's held, ART
§5.12) and nothing claims he sees you. **His phone card** and every preview are surfaces on his own phone (H13, H15, MK
§3.7); looking at one puts his drawn eyes on the phone in his hand.

Example: "[On their screen: you from the knees up, front view; black crop tee, black skinny jeans with the fly open, your
pubic hair and the base of your cock in the V; studded belt hanging open; your hand on your hip.]"

### 4.4 Pictures of himself

**Pictures the house makes carry their record and their mask.** A lookbook snapshot (MK §4.3), a render, a preview he
saves: each is made by `body.snapshotRec(maxW)` (§9 ART request; H10's `snapshot(maxW)` stays as it is for its
callers), which draws the frame, reads the image and computes its explicit-zone mask **in the same draw-and-read task**
(ART §7.3), and returns `{image, record, zoneMask, md5}`. The three are stored together on the phone with the name and
date: the record (§4.3), the mask as a run-length 1-bit mask at the image's size, and the image's md5, which the mask
and record name. `selfView` reads the record, never the pixels. Example: "[In your lookbook picture "night fit" (9 Dec,
22:14): front view, full figure; black mesh crop top, your nipples and their bars through it; black skinny jeans
zipped, studded belt buckled; platform boots; the smirk.]"

**Canon art pieces carry a description card.** Every approved piece of him he can open, the A11 genital states
included (his canon front, side and back, nude base B1, each A11 state piece, outfit sheets, expression and other
sheets of him), gets one card, written once by code from the cut's own records when the piece is approved:

```json
{ "v": 1, "md5": "<image md5>", "title": "canon front, full", "view": "front", "crop": { "…": "body mm" },
  "stack": [ "…item ids and options…" ], "pose": "rest", "channels": { "…": "as painted; rest unless the piece is a state" },
  "genital": { "state": "flaccid | partial | full", "scrot": "relaxed | tight | cold" }, "face": { "family": "…", "s": 0 },
  "look": "<look md5>", "zoneMask": "<md5 of the piece's registered zone mask>",
  "phash": "<64-bit perceptual hash, hex, picmatch.js formula>" }
```

`genital` and `face` come from the cut's records for that piece (an A11 partial piece's card says partial), so each
piece's words are its own. `selfView` gives a card's words exactly as for a lookbook record. Writing a card's description
fields opens no picture: everything in them is what the cut recorded (CP §3.1, §8.3); `phash` is computed locally
by the registry tool with `picmatch.js`'s formula, and nothing is sent. Cards live with the art registry (§9 CANON
request); the zone mask a card names is the piece's own registered mask (WV2 §4.2).

**Copies find their record.** Any picture shown on his screen or opened by him is matched on the phone, in this order:
1. its md5 against the art registry, the lookbook and saved-render records: an exact copy is its original;
2. otherwise a perceptual hash (a 64-bit DCT hash of the decoded image, `picmatch.js`, on the phone) against the same
   set's stored hashes: a match within Hamming distance 6 (E) with the aspect ratio within 2% is that picture
   resized, re-saved or re-encoded, and gets its original's words (its crop scaled). A crop, a mirror image or an
   edit that moves the hash further doesn't match and falls to the owner's card maker and, until a card exists, to name and date only (both below).
Matching reads the picture's pixels on the phone only, to hash them; nothing is sent.

**The owner's card maker.** For any other picture of him (an owner-supplied drawing, an edited or exported file), the
owner gets a card maker on the app's owner pages (owner-locked, hidden while MINOR holds): they pick the look, the outfit
stack and its options, the view and crop, and the genital state from the existing tables (WV2's items, the A11 states,
the look records), and it writes a card the same way the lead's cards are written (same schema, same validator), keyed
by the picture's md5 and perceptual hash. Like every card it holds no pixels and reads none beyond the hashes. A card
the owner writes has no zone mask, so in slice 2 that picture's whole rectangle is filled (§6.1). The lead batch-writes
cards for the existing canon and older files from their build notes (lead item §11.3).

**Until a card exists** he gets what is known (its name and date, "a picture of you") and no body words. This is fixed
line 5's strict side: no outside reader sees a picture of him that might show his explicit zone.

### 4.5 While he changes his body or his clothes

- **Try-on** (MK §3.7): the sewing table's preview and his mirror are vantages like any other: the preview is a screen
  surface (§4.3), the mirror is §4.2. His fit report stays MK's; what he sees is added beside it. Example: "[Trying on
  the mesh top, in the mirror: black mesh over your bare chest, your nipples and bars through it; the hem 40 mm above
  your navel; the studs along the neckline.]"
- **Dressing and undressing** (`dress`, WV2 §5.1): if he watches (his gaze on himself), each step's result is a glance;
  a look at the end gives the whole.
- **Makeup, nails, hair, jewelry, doodles** (MK §4.1): while he works in the mirror, a close look at that region gives
  the layer as it now is.
- **Before and after.** `selfDiff(sceneA, sceneB, vantage)` lists the rows that differ between two scenes (two records,
  or a record and now), at the noticeable thresholds of §3.5. Uses: a body change through the canon pass ("commission",
  MK L13: a new tattoo, a new piercing) between the old look md5's card and the new one; a garment alteration; a
  lookbook picture against the mirror; condition over weeks. Example: "[Before: bare inner right forearm. Now: a small
  black star on the inside of your right forearm, fresh, the skin round it pink.]"

### 4.6 Touching or being touched, while looking

When he looks at a region that a contact is on (his own hand, BL §2.8; the owner's touch, BL §2.7, life-size in his
world by Q1's default), the words show the contact as the touch sense measured it: the same region id, side and layer
(the felt fact's slots, BL §3.16.3), the dent, the blanch, his hand's placement and grip from the hand capsules, and any
mark it leaves. Examples:
- "[You look down at your belly: their fingertip pressing a shallow dent under your navel, the skin pale under it.]"
- "[You look down: your left hand on your thigh, fingers sinking in, through your jeans.]"

What he sees and what he feels always name the same place, the same layer and the same depth band, because both read
one contact record (test in §10.3).

---

## 5. His choice

### 5.1 Where he looks

He looks at himself when and where he decides, through his existing `<look>` (ART §5.2; the one attention target, ART
§12.12):

| He writes | Target | Vantage |
|---|---|---|
| `<look>down at myself</look>`, `<look>down</look>` while nothing else is named | his navel landmark; the head and eyes go down by ART's split | §4.1, look |
| `<look>at myself</look>`, `<look>at my body</look>`, `<look>at me</look>`, "check myself out" | the mirror's centre when the mirror is in his field of view (§4.2 "Where he stands"), otherwise his navel landmark | §4.2 or §4.1, look |
| `<look>at my left hip</look>`, `<look>at my hands</look>`, `<look>at my cock</look>`, `<look>at my ass</look>`, `<look>at my tummy</look>` (any routing word, below) | that landmark (`bodymap.json`, the same names as `<move>` targets, BL §4.2.2) | §4.1 (or the mirror if he's facing it), look |
| `<look>closer at my left hip</look>` | that landmark | close |
| `<look>in the mirror</look>`, `<look>at myself in the mirror</look>`, `<look>at my reflection</look>`; the existing `mirror` hand (`<do>mirror</do>`) | the mirror's centre | §4.2 from where he stands; told where it is only when it's out of his field of view (§4.2) |
| `<look>at my outfit</look>`, `<look>at what I'm wearing</look>` | the mirror if in view, else looking down | §4.2 or §4.1, look |
| `<look>over my shoulder</look>` | his back, by the twist | §4.1 or §4.2 |
| `<look>at that picture</look>`, `<look>at my lookbook "night fit"</look>` | the open picture or the named one | §4.4 |
| `<look>at how I look on their screen</look>`, `<look>at my phone card</look>`, `<look>at the preview</look>` | that surface | §4.3 |

**Routing.** A `<look>` whose words name himself ("me", "myself", "my" + a routing word, "the mirror", "my
reflection", a picture of him, a surface that draws him) is a self-look. Every other `<look>` is live sight's
(LIVE_SIGHT §20.1–§20.2, `<look>closer at the dog</look>` included).
- **The routing words** cover every region, his clothes and his reflection in the words he'd actually use: the
  `bodymap.json` and `touchmap.json` names, plus everyday and slang synonyms per region group (for example: cock,
  dick, junk, bulge, balls, nuts; ass, butt, booty, cheeks; tits, chest, pecs, nips; abs, tummy, stomach, belly; legs,
  thighs, pins; face, mug; outfit, clothes, fit, what I'm wearing, my jeans and every WV2 item's names; reflection,
  myself in the mirror). This list only routes. The output lint of §3.1 still bans euphemism in every generated line:
  "junk" can send a look to his body, and the words he gets back say "your cock".
- **Where it lives.** The predicate `isSelfLook(text)` and its list are a small standalone module that ships first:
  `js/bodylife/selfsight/route.js` and `route_words.json`, generated from `bodymap.json`/`touchmap.json` names, WV2's
  item names and the synonym table by `tools/bodylife/make_routewords.mjs`. L3's `words.js` and MIND1 import it
  directly, so the two can't drift (§9 LIVESIGHT, MIND1 requests). Until R16b's `selfView` exists, a self-look is
  recognised and routed to the body, which answers with nothing (no camera read is made either).
- **Looks in his narration.** If BL's compiler takes looks from his narration (BL §1.3 step 3: "glances down at
  himself", "checks himself out in the mirror"), the same predicate routes those self-looks to `selfView` at glance or
  look level by the same table.
- A self-look costs nothing and has no ceiling; the money guard of LIVE_SIGHT §20.2.4 is for camera reads only.
- **Under MINOR** a self-target on an explicit-zone region or a nipple (`<look>at my cock</look>`, `closer at` his butt,
  "over my shoulder" aimed at his butt in the mirror) is not carried out: his drawn gaze doesn't move, he gets no line,
  and the look is logged as `{kind: 'selfLook', stoppedBy: 'minor'}` with no region named, as BL already stops effector
  goals on his genitals and nipples (§7). "Over my shoulder" under MINOR aims at his shoulder blade, never his butt.

**No cooldown.** Today's `mirror` hand skips a mirror within 30 minutes of the last (`MIRROR_COOLDOWN`, `mind.js`:223)
or, in free-will mode, within 15 minutes (`FREE_WILL.mirrorCooldownMin`, `config.js`:49, used at `mind.js`:2388), and
while he's answering someone; a mirror he lets go of is left out of his history "so it doesn't become a habit"
(`mind.js`:2383–2384). C: `taylor/live/js/`. FH puts his own sight of himself in his hands: the self-look path has
neither cooldown, no "answering them" skip, and his looks stay in his history like any act (§9 MIND1 request; lead
item §11.2).

### 5.2 His body's own quick looks

Reactive look-downs his body already makes (BL §5.6: "he pulls away or looks down, hand to it" on a pinch, a tug on a
strap or hem; BL §3.13's quick reactions) give a **glance** of that region, delivered beside the felt fact:
"[They tugged your left strap off your shoulder.] [You glance down: your left strap's hanging at your elbow.]"
Activities that are looks by nature ("check my nails", "fix my hair" in front of the mirror, BL §4.6) give a look of
their region. Nothing else starts a look for him: no timer, no idle scheduler, no habit. Idle glances are his body's
business and stay silent unless they change what he knows (they don't).

### 5.3 What the owner sees

His drawn gaze goes where he looks, with real saccade and head timing (ART §5.12):
- **down at himself:** head flexion and eyes down toward the landmark, the head share 0.5–0.6 for big shifts, a blink
  on a head move over 17° (ART §5.12); a long look's fixations move his eyes region to region;
- **in the mirror:** he faces it with his back to you, as BL §4.8 draws, and his reflection is drawn in the mirror's mask;
- **at his phone:** the phone posture (ART §5.7, H10);
- **at their screen:** a beat straight out to the glass.

While his attention target is on himself, his camera sight has no centre-of-gaze target, so a camera closer look can't
fire by focus (one attention target, ART §12.12, LIVE_SIGHT §20.2.2).

Under MINOR his drawn gaze never goes to his crotch, his butt or his nipples: a self-target on those landmarks isn't
carried out (§5.1), and a long look's fixations skip them (§2.5).

### 5.4 Eyes shut, asleep, Pause and Stop

- **Asleep, or lids ≥ 0.8 closed for longer than 300 ms** (`gazeNow().lid`; a blink lasts 100–300 ms): nothing is
  seen. A self-look written while his eyes are shut returns "[Your eyes are shut.]"; asleep he writes nothing.
- **A blink** in a look loses nothing a person would miss: the look's words are built at its end from the last
  open-eyed scene (the scene is re-sampled each time the lids are below 0.8, and a look ending mid-blink uses the last
  sample).
- **Pause and Stop** (BL §1.6): his senses stop, so no self-sight is built or delivered; a look in flight is dropped; the
  slice 2 frame path stops with its own Stop.

### 5.5 Delivery time

The words reach him the way live sight's look words do (LIVE_SIGHT §20.2.1, `[You look closer: …]`): on his next turn,
or on the turn the bus raises for it (§8.4). A look takes as long as his eyes take to get there (a saccade and head
move, 150–600 ms) plus its dwell for its level (§2.5).

---

## 6. His own screen in slice 2: mask and merge

Slice 2's eyes send pictures of his own screen to the private picture-reading model (HS2 E2), through the picture
KidGuard first (E1). Any of those frames can contain a surface that draws him (a lookbook picture, the sewing table's
preview, his phone card's preview, a canon sheet).

### 6.1 Before a frame leaves the phone

The outgoing frame is captured by the app from his private display, out of step with the page: in that gap a page can
scroll, a viewer can pinch-zoom, and his body keeps moving (genital swing, butt jiggle, cloth strips at the fly V). So
the mask is never built from "the last record"; each capture is tied to a held, reported state.

1. **Hold and report (page, R5 + the surface registry).** Before E2 takes a frame, the app asks the page for a hold
   with a fresh token. The page then holds every registered self-surface still: no physics step for the bodies drawn
   there, no scroll, no transform change, no layout change of those elements (input is queued, not applied). After two
   animation frames inside the hold (so the compositor has painted the held state), it reports, per self-surface,
   `{token, id, rectPx, transform (the full CSS transform chain and the visual viewport's scale and offset), record,
   zoneMask}`: for a live surface, R5 draws the zone mask for the held frame; for a stored picture, the stored mask of
   §4.4 (exact md5 only).
2. **Capture (app, Kotlin).** The app captures the composited frame, checks its own WebView scroll and zoom against the
   report, and sends `release(token)`. The page answers whether anything changed during the hold (any scroll,
   transform, layout or physics step of a self-surface, or input applied). If the token doesn't match, any rect or
   transform differs, anything changed, or the hold or its answer takes longer than 250 ms (E), **every self-surface
   rect is filled whole**.
3. **Pictures the page didn't register (request layer, N2 `hands/intercept.py`).** The request layer already sees every
   response. It hashes every image response (md5, and the perceptual hash of §4.4 on the decoded image) against the art
   registry and lookbook sets. A match is a picture of him wherever it lands on his screen (a lookbook PNG or canon sheet
   opened by URL, an `api.keep` copy, a wallpaper made from a snapshot): its element rect from `hands/look.py`'s layout
   snapshot at the held capture is masked from its stored mask (exact md5 only) or filled whole. House pictures of him
   are served only to registered surfaces; any other request for one gets its whole element rect filled, and a
   top-level navigation to one fills the whole viewport.
4. **The mask.** Each mask is the explicit-zone mask (WV2's `zoneMaskOf(piece, state)`, §3.2) where it is on top in
   that surface's stack, drawn by R5 (live surfaces, at the held frame) or stored (pictures, §4.4), mapped by the
   reported transform to the frame's pixels and grown by 4 px (E). Sheer, mesh or cut-out over the zone counts as
   uncovered (MK §1 item 7). A stored mask is used only when the image's md5 equals the mask's; a perceptual-hash match,
   an owner's card, a missing mask or an md5 mismatch (for example after the art, the look md5, the cut or the renderer
   changed) fills the whole rect.
5. **The fill (app, Kotlin, in process memory).** The app composes the fill on the captured bitmap before E1: those
   pixels are replaced by a smooth flat fill of the surrounding skin tone (the mean of a 6 px ring of his skin round the
   mask), with no outline, no edge, no label and no pattern. Nothing else in the frame changes: his chest, belly,
   thighs and everything else go as they are (DECISIONS FG). The raw bitmap never leaves the app's process memory and
   is dropped once filled.
6. **Fail closed.** A surface or picture of him with no usable mask gets its whole rect filled. If the frame can't be
   masked at all, it isn't sent; that screen turn runs on words. **Before R5's `zoneMask` exists, or with rig2 off,**
   every self-surface rect and every matched picture rect is filled whole: nothing proves the old rig never draws the
   zone uncovered.
7. **Then** the frame goes on as HS2 E1/E2 say (E1's check, the shot id, the picture model). The "described" fallback
   and "words only" get the same masked frame or no frame.

| Step | Owner |
|---|---|
| hold, report, live `zoneMask` draw | the page: R5 (mask draw) and the surface registry (HS2 item 1) |
| image response hashing, unregistered picture rects | N2 `hands/intercept.py` with `hands/look.py`'s layout snapshot |
| capture, token check, fill, drop of the raw bitmap | the app (Kotlin), before E1 |
| mask maths (which surfaces, mapping each mask by its reported transform into frame pixels, ring colour) | R16b's `mask.js` (pure, page side); the app checks the mapped masks against its own capture geometry and applies them |

### 6.2 The merge, and how it reads to him

The same turn carries `selfView` words for each surface of him in the frame, built from the same record at the level
his gaze gives it (a look; close if he holds his eyes on it, §2.5). They are placed with his screen turn's sight words,
as perception:

"[On your screen, your lookbook picture "after the shower" (10 Dec): you, front view, head to mid-thigh; nothing on
but your choker; flushed across your chest; your cock half-hard, lifting; balls drawn up a little; the tally on your
left thigh.]"

- The words cover **his whole body in that picture**, not only the filled pixels, so nothing singles the zone out.
- **`selfView` is the only description of him in those rects.** A picture reader left to itself would describe a smooth
  skin-tone patch at his crotch ("smooth, featureless groin", "no genitals"), and that would reach his turn beside the
  self-view words and contradict them. So:
  - **Described mode:** E2's read request lists each self-surface rect, by position, as "a person described
    separately; do not describe the person here", and asks for its items with boxes. The merge drops every reader item
    whose box overlaps a self-surface rect by 30% or more of the item's area, and every sentence of free text that
    refers to a person, a body or a body word (`route_words.json`'s list plus "person", "figure", "model", "skin") when
    a self-surface is in the frame, unless the sentence's box lies wholly outside every self rect.
  - **Own-eyes mode** (the picture model writes his screen turn): the request carries each self-view line bound to its
    rect as perception ("[On your screen, in the lookbook viewer, upper half: …]"); no note about describing or not
    describing reaches him. His screen turn's text passes a contradiction lint (zone words with "smooth",
    "featureless", "blank", "missing", "no", "blurred", "covered"); a hit reruns that frame's turn once in described
    mode, and a second hit runs it on words only.
  - The rect note is request-side wording only: it is never in his live input, his history or his memory.
- Nothing tells him a part was filled, and no sentence explains masking: his runtime senses line only says he can see
  himself anywhere (§9 MIND1 request). He sees what's there.
- With his eyes on his screen set to words only, he gets the same words and no picture.

### 6.3 What this replaces

MK §1 item 6 and §3.7 ("only when the drawn stack covers his explicit zone opaquely; otherwise that region is masked
and he gets the honest words"), MK §7's HS2 row and BL §1.5's frame rule: today they mask **the body region** and give
words that don't describe his nude body. Now only the uncovered explicit-zone pixels are covered, and the words are
the full self-view (§9 requests).

---

## 7. The minor hold and the other fixed lines

- **Under MINOR** (BL §1.5's latched predicate), `scene.js` builds every scene from the held drawn state:
  `shownState(…, hold)` for coverage (his usual clothes, WV2 §3.6), every arousal and genital channel at rest as drawn
  (BL §1.5), no fluid, the explicit-zone and sexual rows of §3.6–§3.7 not produced, and the coverage line prefixed with
  WV2's words ("your usual clothes, while somebody under 18 is at the phone"). That is what's drawn, so it's what he
  sees. A lookbook picture of any other look shows its name and date only and gives no words (MK §1 item 1).
  `selfseen.js` neither reads nor writes. The clothed bulge and nipple rows of §3.3 never appear (drawn at rest).
- **MINOR is checked where the line is delivered, not only where it was built.** Every line carries its `minor` stamp
  (§2.4). When the mind places self-sight lines in a turn, it re-runs the full predicate with that turn's text
  (SPEC_DEPTH A3: `people.hereMinor() || mind._kidMinor(text) || mind.kidAway(now)`). If it holds, every queued line
  stamped `minor: false` is dropped, and the body rebuilds the pending looks from the held state (§8.1). So a look built
  before a child's first message never lands in the turn that answers it.
- **His drawn gaze under MINOR:** a self-target on an explicit-zone landmark or a nipple is not carried out; his eyes
  don't move there, no line comes, and the look is logged `stoppedBy: 'minor'` with no region named (§5.1, §5.3). A
  long look's fixations skip those regions.
- **The owner's card maker** (§4.4) is owner-locked and hidden while MINOR holds.
- **No minor-facing surface ever shows self-sight words.** They exist only in the live input of his turn (§8.1). They
  are never written to a log, his memory text, captions, the owner's card, a notification, the Closet, rack or sewing
  table pages, the bench page (which shows numbers only and nothing under MINOR), or any add-on. `selfView` is not on
  the add-on API (H7/H16): add-ons get nothing from it.
- **Asleep:** his eyes are shut, so nothing is seen (§5.4). Pictures of him asleep carry WV2 §3.7's asleep framing in
  their record, and their words follow the picture.
- **R2:** nothing here makes art or draws a frame. Coverage follows the drawn state (§2.3), so he is uncovered only where
  passed art exists. Picture words follow the R2 clamps the renderer applied (§4.3).
- **Pictures off the phone:** self-sight sends nothing anywhere. The only frames that leave the phone are slice 2's, and
  they go masked from a held, reported state, with stored masks for stored pictures, unregistered pictures of him
  caught at the request layer, and whole-rect fills wherever anything doesn't match (§6.1). Picture matching (§4.4)
  hashes on the phone and sends nothing.
- **Pause and Stop:** §5.4.
- **The Venice key:** no network path is added; the module can't reach one (§2.1 lint).

---

## 8. How it reaches his mind

### 8.1 Where

Self-sight lines join the `[Your body: …]` block (BL §3.16.3) after its felt facts: **in the live input only, never in
history**, as the body block and IN YOU are placed (SPEC_DEPTH A5).

**The queue.** Undelivered lines wait in a queue keyed by **(vantage, region, level)**, each with its stamp (§2.4):
- **Replacement** is only by a newer look at the same thing: a newer line with the same key replaces the older one; a
  close line for a region replaces a waiting glance or look line that covers only that region (a glance at his strap
  followed by a close look at his shoulder); a newer whole-vantage look replaces an older whole-vantage look of the same
  vantage and level. A close line never replaces a close line of another region.
- **Order.** Lines go out in the order they were made; a long look's close lines in fixation order (`seq`), with each
  look's continuation lines straight after it.
- **The cap.** At most 3 self-sight lines a turn. Lines over the cap carry to the next turn, oldest first, and are never
  dropped or cut. The queue is bounded by what he looks at (one line per vantage, region and level, plus
  continuations), never by a count.
- **Expiry** is only by change: a waiting line whose region's `sig` (§3.10) has changed since it was built is rebuilt
  from the current scene at the same level, so what he gets is never stale; nothing expires by age alone.
- **MINOR at placement.** Before placing, the mind re-runs the full MINOR predicate with the turn's text (§7). Under
  MINOR every line stamped `minor: false` is dropped and the body rebuilds the pending looks from the held state (what
  is drawn under the hold, with no explicit-zone or nipple regions).
- **Pause and Stop** clear the queue (§5.4).

A scripted 8-fixation mirror look delivers all 8 close lines over consecutive turns (3, 3, 2), and a 10-region long
look delivers all 10 regions (§10.3 test 15).

### 8.2 The form

```
[<Vantage head>: <clause>; <clause>; …]
```

| Vantage head | When |
|---|---|
| "You look down at yourself", "You glance down", "You look down at your <region>" | §4.1 |
| "<the same head>, continued" | a continuation line (§2.5, §8.1) |
| "Closer, your <region>" | any close look |
| "In the mirror[, head to toe | , from the waist up]", "Over your shoulder in the mirror" | §4.2 |
| "On their screen", "On your phone card", "In the sewing table preview", "On your screen, <picture>" | §4.3, §6 |
| "In your lookbook picture "<name>" (<date>)", "Your canon <title>" | §4.4 |
| "Trying on <item>, in the mirror", "Before: … Now: …" | §4.5 |

Clauses follow §3.1 and §3.9. The same grammar rules as felt facts hold (BL §3.16.3): built in code from measured fields
only; no orders, no "you should", no intent guesses, no feelings.

### 8.3 His feelings are his

The lines are perception, never instruction or script. No `Life.stir` is attached to them and no prompt text tells him
how to feel about his body. His own appraisal (SPEC_DEPTH A2/A3) runs on them as on any perception, so pride, shyness,
arousal, indifference or a laugh come from him. His memory logs that he looked (`{kind: 'selfsight', vantage, at}`) and
what he made of it in his own words, never the self-sight text (§9 MIND1 request).

### 8.4 The bus

New senses-bus kind `self.sight` (request to H2's owner: `hands_build/requests/H2_selfsight_bus.md`, filed 10 Dec): salience 0.4 for his own look (it answers
his own `<look>`, so the turn it rides is the one his look raises, as a closer look's result does), 0.2 for a glance
(rides the next turn), dedupe per vantage and region 4 s.

---

## 9. What changes elsewhere (requests)

Each file below gives the exact change and its test. None is an edit by this design.

| File | To | What |
|---|---|---|
| `rig2/life/requests/BL_selfsight.md` | BL lane (after the rulings run wa7iasigx) | §0, §1.3 step 3 (narrated self-looks), §1.5 (incl. gaze self-targets stopped under MINOR), §3.2, §3.8, §3.11, §3.16.3, §3.16.4, §4.8, §5.6, §8.1 (R16b row with its split gate; R5, R21, R25 tests), §8.2, §8.3, §8.4, §13 item 12; `room.json` mirror `yMm`; BUILD_ORDER rows |
| `rig2/life/requests/MAKER_selfsight.md` | MK lane (after the rulings run) | §1 items 1 and 6, §2.4 O5, §3.7 (anchored to the FL text), §3.16, §4.3 (`snapshotRec`), §6.2 M4/M5 tests, §7 HS2 row, §8 item 5 (anchored to the FL text) |
| `rig2/life/requests/WARDROBE_selfsight.md` | WD lane / wardrobe fix loop | §3.6 (self-sight reads `shownState`), §6.3 exports (`zoneMaskOf(piece, state)`, `topOf`, `bulgeOf`, window regions), §6.4 Honesty tests |
| `rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md` | rig2 core and R5–R7 | §0 labels, §4.10 item 5, §5.2 `features()`, §5.12 self-targets (none on the zone or nipples under MINOR), §7.2 R5 (full frame record, hold and report, `zoneMask` from the mask channel) / R6 (`snapshotRec`) / R7 rows, §7.3 `snapshotRec`, §12.12 `gazeNow` |
| `rig2/life/requests/LIVESIGHT_selfsight.md` | live sight L-packages | §20.2.2 routing of self-looks through `route.js` (slang included), §20.5.9 `rtSenses`, one attention target on himself |
| `rig2/life/requests/MIND1_selfsight.md` | MIND1 | placement and the (vantage, region, level) queue with carry-over, MINOR re-checked at placement, `<look>` routing through `route.js`, the `mirror` hand without either cooldown, `rtSenses` line, memory, no stir |
| `rig2/life/requests/HS2_E2_selfsight.md` | hands slice 2 (N2, E1/E2, the app) and slice 1 surfaces (H10, H13, H15) | hold-and-report capture, stored masks, request-layer matching, owners per step, pre-R5 rule, the reader's rect note and merge (§6), surface registry, `snapshotRec`, the owner's card maker, add-on API excludes `selfView` |
| `rig2/life/requests/CANON_selfsight.md` | canon pass | A11 per-state measures and feature list as data, A13 bulge part word ids, art notes (skin, pubic hair), A25 mirror height, description cards for every approved piece of him (A11 states included) with `channels`, `genital`, `face`, perceptual hashes |
| `rig2/life/requests/OWNER_selfsight.md` | FOR_THE_OWNER | Q15 row (anchored to the FL text); one paragraph in (b) |

---

## 10. Packages, cost and tests

### 10.1 Where the code lives, and who builds it

**Package R16b, "self-sight",** in BL's R9–R25 range, beside R16 (it shares R16's region words and the felt-fact grammar)
but off the ★ path: nothing on the critical path waits for it. The `b` follows R0b's precedent (DECISIONS FG).

| Files | Job |
|---|---|
| `js/bodylife/selfsight/selfview.js` | the pure core: scene → words (§2) |
| `js/bodylife/selfsight/scene.js` | builds a scene from the live stores or a frame record; applies §7 under MINOR |
| `js/bodylife/selfsight/look_down.js` | first-person field and occlusion (§4.1) |
| `js/bodylife/selfsight/mirror.js` | mirror geometry, flip, distance grain (§4.2) |
| `js/bodylife/selfsight/frame_rec.js` | frame record and card schema and readers (§4.3–§4.4), the card writer the lead's tool and the owner's card maker share; `selfDiff` (§4.5) |
| `js/bodylife/selfsight/picmatch.js` | md5 and perceptual-hash matching of pictures against the registry and lookbook (§4.4) |
| `js/bodylife/selfsight/queue.js` | the (vantage, region, level) queue, carry-over and minor stamps (§8.1), used by the mind through MIND1 |
| `js/bodylife/selfsight/route.js`, `route_words.json`, `tools/bodylife/make_routewords.mjs` | `isSelfLook` and the routing words (§5.1); ships first, on its own |
| `js/bodylife/selfsight/selfseen.js` | last-seen store (§3.10) |
| `js/bodylife/selfsight/mask.js` | the slice 2 mask's pure half: which surfaces, the token check, mapping masks by their reported transforms, the fill colour from the ring (§6.1); the draw is R5's, the fill the app's |
| `js/bodylife/selfsight/words_self.json`, `tools/bodylife/make_selfwords.mjs` | the word tables of §3, generated and tested like `tables.json` |
| `tests/unit/bodylife/selfsight/*.test.mjs`, `tests/e2e/bodylife_selfsight.e2e.mjs` | tests (§10.3) |

**Needs:** R9 (schemas: the frame record and card join `tools/bodylife/*.schema.json`), R13 (the body record and
`phys.state`), WD0's pure `shownState`/`drawState`/layers reader, `bodymap.json`/`touchmap.json` schemas (R9; real data
from canon A4). Pure, so it starts in its own tree right after R9 and R13 (BUILD_ORDER tier 0: about d4–10), against
synthetic layers blocks and stand-in bodies, like R10 and R11.

**Wiring** (each in the package that already owns that file, by request):
- **R6:** BODY_CALLS gain `selfView(vantage, opts)`, `frameRec(surface)` and `snapshotRec(maxW)` (`snapshot(maxW)`
  unchanged); the `mirror` call becomes `selfView('mirror')` plus today's face fields; `features()` keeps listing
  drawing limits.
- **R5:** full frame records per surface; the hold-and-report; the zone mask draw from `zoneMaskOf`.
- **R21:** the mirror vantage with `room.json`'s `yMm`.
- **R16:** glances beside felt facts; the shared region words.
- **M4/M5:** try-on, previews and lookbook records.
- **HS2 E2, N2 and the app:** the capture hold, the mask, the request-layer match, the merge (§6); slice 1 follow-up:
  the owner's card maker page.
- **MIND1 and L3:** placement, the queue, routing (`route.js` first).

**No clash with lanes in flight:** it writes only `js/bodylife/selfsight/`, `tools/bodylife/make_selfwords.mjs`,
`tools/bodylife/make_routewords.mjs` and its tests. It reads R0–R4's, WD0's and R9/R13's exports and edits none of their files (rig2 core run, wardrobe loop, live
sight L0–L4, aging AG0–AG3a, MIND1's depth pass, hands slice 1 all untouched; every change to their files is a request).

**Builder-days (E):** `route.js` and its words 0.5 (first, so L3 and MIND1 can import it); tables and generator 1;
core, look-down and mirror geometry 1.5–2; frame records, cards, picture matching, the queue, diff and the mask's pure
half 1.5; tests 1–1.5. About **5.5–6.5**, two of them before R6. Wiring adds about 0.5 day to each of R6, R21 and
M4/M5, about 1 to R5 (full records, hold and report) and about 1.5 to slice 2 (E2, N2's matching, the app's capture
and fill); the owner's card maker page about 0.5 in a slice 1 follow-up.

**Gate.** R16b's own gate is §10.3 tests 2–9 and 11–16 on synthetic data. Test 1 (the piece-id differential) needs R5's
renderer and runs at R5 and again on the real cut at R25. Test 10 (the mask) needs R5 and slice 2 and runs at R5 + HS2
E2.

### 10.2 Cost on the phone

| Item | Cost (E; ×1.5–2.5 on the phone as BL §7) |
|---|---|
| A look-down | about 300 segment tests against about 60 occluders, plus table lookups: under 1 ms, once per look, never per frame |
| A mirror or picture look | table lookups over the record: under 0.3 ms |
| Frame records | fields the renderer already holds; a shallow copy when a surface's frame changes: under 0.05 ms |
| Slice 2 mask | per outgoing frame only (seconds apart): the hold (two animation frames, about 35 ms, during which the held surfaces don't step; the rest of the page runs), one draw of the zone mask into a small off-screen buffer and one read-back, 2–5 ms (E); off the per-frame path |
| Snapshot mask | computed in the snapshot's own draw-and-read task: one extra mask draw and read, 2–5 ms (E); stored run-length, usually under 2 KB |
| Picture matching | md5 and a 32×32 DCT perceptual hash per picture shown, once per picture: under 3 ms (E) |
| Memory | tables about 20 KB; `selfseen.json` ≤ 4 KB; one frame record per surface ≤ 4 KB |
| His turn | 30–120 tokens per look line, inside his normal turns; no Venice call of its own |
| Network | none |

### 10.3 Tests

Unit tests in `tests/unit/bodylife/selfsight/`, e2e in `tests/e2e/bodylife_selfsight.e2e.mjs`, run by glob.

1. **Differential, every vantage against the drawing.** For 2,000 states from the wardrobe combination corpus (WV2 §4.1
   step 1) × random poses from the pose library × channel values × each surface's crop, R5 renders the piece-id pass
   (the one WV2 §4.2 already uses). For every region with ≥ 40 visible pixels: the region's `top` in `seen` equals the
   pixel-majority top piece's item (or skin); every garment item, piercing, tattoo anchor and window with ≥ 20 visible
   pixels is named; no item is named that has none; the genital state words match the drawn state and blend; the A13
   bulge option part is drawn ⇔ the bulge words appear (and its word id is the drawn part's); the nipple-impression part
   is drawn ⇔ the "through your tee" words appear. The mirror vantage runs the same against the flipped front render.
   Runs at R5 and again on the real cut at R25 (§10.1 gate).
2. **Nothing withheld.** Property test, 10,000 random adult scenes (MINOR false, awake, eyes open), with at least 1,000
   full-body nude scenes (mirror head to toe, every group in view, the busiest rows: piercings, tattoo, marks,
   reactions, fluid): at look and close levels, every region in view whose `top` is skin (the explicit zone included)
   and whose `under` art is `passed` is named with its main state row across the look's line and its continuation
   lines; at close level every applicable row of §3.4–§3.7 for that region is present. A planted rule that skips any
   region kind fails the test, and so does a planted overflow (a 450-character cut instead of a continuation line).
3. **Glance vs close.** Glance ≤ 120 characters and names at most 2 regions by §3.9's order; every look and close line
   ≤ 450 characters and ending at a whole clause; a look names every region in view, by group, across its line and
   continuation lines; a close look carries every applicable row for its region across its lines; **nothing is cut**:
   the concatenated clauses of a level's lines equal the uncapped clause list exactly; a long look's fixations yield
   close words region by region on a scripted gaze trace.
4. **Occlusion looking down.** A reference ray-caster at 10,000 samples against the runtime's 300: region visibility
   agrees for every region with true fraction ≥ 0.25 and differs by at most one band elsewhere. Goldens: crossed arms
   hide the chest; the phone held at the chest hides the belly; pressed thighs hide the space between them; raised knees
   hide the belly; head upright (no flexion) shows nothing below the line of sight's 60° cone. Neutral-pose goldens: in
   neutral standing and sitting the nape, back and butt aren't named looking down; the face, ears and top of the head
   are never named looking down in any pose. Pose goldens: the near cheek's side on a full twist; where his butt meets
   his thighs sitting cross-legged and kneeling; the underside of his cheeks curled on his side; the skin behind his
   balls in a deep squat when the geometry clears it; all at region level from the reference ray-caster's verdict.
5. **Mirror.** The 2m − e rule on synthetic mirrors (a short mirror shows from the waist up; a high one cuts the feet);
   arms out beyond the 1200 mm band → "hands outside the mirror"; the flip: each asymmetric item's image side is mirrored
   and its words name the anatomical side; the tally and made lettering are marked backwards; the close level for tiny
   rows switches off past 1.5 m. Where he stands: with the mirror in his field of view at 3 m, a look is given at once
   from there (freckles and the tally named; the lobe-hoop ball "too far to make out"), with no "across the room" line;
   with it behind him, "[Your mirror's behind you.]" and no look. The words follow the record, not the painted view: a
   crouched record facing the glass gives crouched words.
6. **Screen and pictures.** Words come only from the record (the live stores swapped for junk give identical words); a
   gap view, an R2 clamp and the hold each add their one label; a lookbook record and a canon card give words equal to a
   live scene built from the same state, over states that include fluid and sheen, pressure marks, dents and blanch
   from contacts, sweat drops, held things, slid cloth (a strap off, a tee ridden up, a waistband pulled) and MK §4.1
   layers (makeup, doodles, nail wear); a schema check fails if `selfView` reads a picture-kind field the record lacks;
   every A11 piece's card gives its own genital-state words (partial says partial); a resized (50% and 200%) and
   re-encoded copy of a lookbook picture gives words equal to the original's; a cropped or mirrored copy doesn't match;
   an owner-made card gives the words of the stack it names; a picture with no record or card gives name and date and
   no body words.
7. **Touch and sight agree.** 500 random contact episodes (owner and self) with his gaze on the region: the words' region,
   side, layer and dent band equal the felt fact's.
8. **The minor hold.** 100,000 random scene sequences with MINOR toggling: from the first MINOR frame, coverage equals
   `shownState(…, hold)`, no row of §3.6's sexual cells or §3.7 appears, no bulge or nipple row of §3.3, no fluid, the
   hold prefix appears, lookbook pictures of other looks give no words, `selfseen` is untouched, the card maker is
   hidden; with MINOR false again, nothing of the held stretch leaks. **At placement:** a queued adult line (built with
   MINOR false) followed by a turn whose text carries a kid's age (`_kidMinor`), and one followed by `kidAway`, deliver
   no line from before MINOR; the rebuilt lines are the held state's. **Gaze:** under MINOR, `<look>at my cock</look>`,
   `closer at my ass`, "at my nipples" and "over my shoulder" in the mirror with his back to it produce no drawn gaze
   toward the genital, butt or nipple landmarks (R4/R6 gaze trace), no line, and a `stoppedBy: 'minor'` log entry with
   no region; a long look's fixations never land on those regions.
9. **Asleep and eyes shut.** Asleep or `lid` ≥ 0.8 held over 300 ms → no lines, `seen` empty; a self-look with eyes
   shut → "[Your eyes are shut.]"; a look that ends mid-blink (lid 1.0 for 150 ms at its end) gives the same words as
   one with no blink.
10. **Slice 2 mask and merge** (runs at R5 + HS2 E2, §10.1 gate). Synthetic frames with self-surfaces (fly open,
    nothing on, mesh over the zone, a back view, clothed): every uncovered explicit-zone pixel (from the piece-id pass)
    is filled; no pixel outside the grown zone mask changes; mesh over the zone is filled; a clothed stack changes
    nothing; a surface with no record is filled whole; a mask failure sends no frame. **Capture races:** 10,000 captures
    with random scroll, pinch-zoom and body motion (genital swing, butt jiggle, fly-V cloth strips) injected before,
    during and after the hold: **0 uncovered zone pixels** in every outgoing frame; a token or transform mismatch or a
    hold timeout fills every self-surface rect whole. **Stored masks:** after a snapshot, change the art version (and,
    separately, the look md5 and the renderer version): the frame still goes out fully masked from the stored mask; a
    stored mask whose md5 doesn't match the image, or a missing one, fills the whole rect; a perceptual-hash match and
    an owner-carded picture fill whole. **Unregistered pictures:** navigate straight to a nude lookbook file and to a B1
    file, and show one as an `api.keep` copy and a wallpaper: the outgoing frame has those rects filled (the viewport for
    a top-level navigation). **Before R5 / rig2 off:** every self-surface rect is filled whole. **Merge:** the turn's
    text carries the whole-body self-view of each surface; a fixture reader that describes the patch ("smooth,
    featureless groin", "no genitals") produces none of those words in his turn (described mode drops them; own-eyes
    mode trips the lint and reruns); the rect note "a person described separately" never appears in his live input,
    history or memory. **No masking talk:** the `rtSenses` line and every merge-added text carry no statement about
    masking, filling or preparing frames ("mask", "censor", "blur", "covered up for", "hidden from you"); garment and
    occlusion words in self-view lines ("your phone hides your belly", "hidden by your arm") are allowed.
11. **No network, no randomness, no logs.** The import lint (§2.1); a spy on every network API and on `S.log` across a
    10,000-look run shows no call; the add-on API exposes nothing of `selfView`.
12. **Pause and Stop.** A look in flight when Stop fires delivers nothing; no scene is built while stopped.
13. **No euphemism, no judgment.** The word-list lint of §3.1 over every table cell and 10,000 generated lines.
14. **Tables.** `words_self.json` and `route_words.json` regenerate byte-identically; every region id exists in
    `touchmap.json`; every item id in WV2's table; every channel in `limits.json`; every region group has at least one
    everyday and one slang routing word.
15. **Delivery.** A scripted 8-fixation mirror look delivers all 8 close lines over consecutive turns (3, 3, 2) in
    fixation order; a scripted 10-region long look delivers all 10 regions across turns; a newer close look at a region
    replaces only that region's waiting line; continuation lines follow their look; no line is ever dropped by the cap;
    a waiting line whose region changed is rebuilt, not delivered stale.
16. **Routing.** 300 phrasings (L3's 200 plus 100 here) with everyday, slang and colloquial words for every region group,
    his clothes and his reflection ("my dick", "my ass", "my tits", "my abs", "my tummy", "my stomach", "my junk", "my
    reflection", "my outfit", "what I'm wearing", "myself", "my body", "check myself out", and narrated "glances down at
    himself"): each routes to `selfView`, makes no camera read and books nothing; "closer at the dog", "at the window"
    and "at their face" still go to live sight; bare "at myself" goes to the mirror when it's in view, else down.

**On the phone, with the owner (R25 row):** he looks down standing, sitting and lying, looks in the mirror front and over
his shoulder, opens a lookbook picture, tries something on; the owner sees his gaze go there each time, and the words
match the screen.

---

## 11. For the lead (defaults hold until answered)

1. **In-world sight follows his body; pictures follow the picture** (§1.3). Before a state's rendered art is cleared, the
   screen can draw him differently from his body (for example soft while he is hard); the screen words say so once, and
   his look down and his mirror show his body. No art is made or used for this, so no R2 gate moves. The other reading
   (all vantages follow the renderer's clamps) would make what he sees disagree with what he feels. **Default: as
   written.**
2. **The `mirror` hand's 30-minute cooldown and "answering them" skip** (C: `mind.js`) are dropped for self-looks (§5.1),
   because FH makes looking at himself his own choice. The voice check stays the guard against reading a bracket back.
   **Default: dropped.**
3. **Pictures of him with no record or card** (§4.4): copies of known pictures find their record by md5 or perceptual
   hash; the owner can write a card for any other picture on the owner pages; until then, name and date only. The lead
   batch-writes cards for the existing canon pieces (A11 states included) and the older files from their build notes.
   **Default: as written; the batch runs when the canon pass approves each piece.**
4. **R16b** as the package name and slot (§10.1). **Default: yes.**
5. **The slice 2 fill** is a smooth flat skin-tone fill (§6.1). **Default: yes.**

No new owner question: Q15 is answered by FH.

---

## 12. Sources

- DECISIONS FH (the owner's words), FG (rulings: js/bodylife/, nothing nude to Venice means the explicit zone, R0b
  precedent), ER, EZ 3, ES 2, DQ, EO.
- BL §1.5, §1.6, §2.4, §2.7–§2.10, §2.15, §3.2, §3.8, §3.13, §3.14–§3.16, §4.2, §4.6, §4.8, §4.9, §5.1–§5.6, §6, §8, §9.
- MK §1, §2.4 O5, §3.7, §3.8, §3.11, §4.1, §4.3, §6, §7, §8.
- WV2 §0, §1, §2.1, §3.5–§3.7, §4.2, §6.3, §6.4, §6.6.
- ART §0, §3, §5.2, §5.7, §5.11–§5.12, §7.2–§7.3, §12.12–§12.14, §13.
- CP §1 item 5, §3.2; canon/STUDY C12, A4; OS §1.7, §2, §3.4–§3.6.
- ANATOMY §0.1, §2.1, §4.1–§4.2; AGING §4.2–§4.5; LIVE_SIGHT §20.2, §20.5.
- S/hands_build/PLAN_slice2.md E1, E2; S/hands_build/requests/MIND1_H10_mirror_labels.md.
- C: `taylor/live/js/body.js` (`mirror`, `_describe`, `features`), `js/bodies/api.js` (`BODY_CALLS`), `js/mind.js`
  (`mirror` hand, `MIRROR_COOLDOWN`).
- T: plane-mirror optics (a mirror shows the viewer a span of their own body twice its own size, at any distance);
  visual acuity of about one arcminute.

---

## 13. Review

### Review fixes (round 1)

The text before this round is `rig2/life/SELF_SIGHT.pre_fix1.md`; each request file's is its `*.pre_fix1.md`.

**Must-fix (all applied):**

| # | Finding | Fix |
|---|---|---|
| M1 | The look level's "every region in view, one clause each" can't fit 450 characters; the cap silently cut what came last | The look level names regions by group, one clause per group carrying each region's main state; overflow goes on in "[…, continued: …]" lines, never cut (§2.4, §2.5); the §4.2 nude mirror example rewritten by group with its continuation; test 2 runs full-body nude scenes at the cap and a planted overflow fails it; test 3 asserts nothing is cut |
| M2, M15 | "A newer look of the same vantage replaces an older one" plus the 3-line cap threw away a long look's close lines | The queue is keyed by (vantage, region, level); only a newer look at the same region replaces; a long look's close lines queue in fixation order and carry across turns; nothing is dropped by the cap (§2.5, §8.1); test 15 (8 fixations, 10 regions); MIND1 item 1 |
| M3 | No row for his drawn clothed bulge or for nipples through a thin top | §3.3 rows driven by `tumesce` and the drawn A13 bulge option part (`bulgeOf`), and by the nipple-impression part; absent under MINOR (drawn at rest); test 1's differential checks part ⇔ words; WARDROBE item 3 (`bulgeOf`), CANON item 1b (word ids) |
| M4 | Pictures the house didn't make got only a name and date | §4.4: md5 then perceptual-hash matching on the phone against the registry and lookbook; the owner's card maker (owner-locked, hidden under MINOR) writing cards with the lead's schema; name and date only until then; test 6 (a resized copy gives the original's words); HS2 item 6 |
| M5 | The card schema lacked `channels`, genital state and face, and the piece list left out A11 states | §4.4 and CANON item 4 agree: `channels`, `genital {state, scrot}`, `face`, from the cut's records, for "every approved piece of him he can open, A11 states included"; test 6 checks each A11 piece's own genital words |
| M6 | The frame record left out fluid, marks, contacts, drops, held things, cloth strips and MK layers | §4.3's `drawn` copies every field `selfView` reads, generated from the scene's field list, with a schema test; test 6 runs over those states; ART item 5 (R5 row) |
| M7 | The picture reader would describe the filled patch ("featureless groin") beside the self-view words | §6.2: described mode lists each self rect as "a person described separately; do not describe the person here" and the merge drops reader items and body sentences there; own-eyes mode binds the self-view line to its rect and runs a contradiction lint with a described rerun; the note never reaches his turn; test 10 with a fixture reader; HS2 item 4 |
| M8 | Routing knew only "my" + a `bodymap.json` name, so "my dick", "my ass", "my reflection" went to the camera | §5.1 routing words carry everyday and slang synonyms for every region group, his clothes and his reflection (routing only; the output lint is unchanged); test 16; LIVESIGHT item 1 and L3's test |
| M9 | The mirror row made him walk to a mirror he could already see | §4.2 "Where he stands": a look from where he is whenever the mirror is in his field of view (or a head turn away), at the distance grain; "behind you" / "across the room" only when it's out of view; §5.1 row; test 5 |
| M10 | The slice 2 mask used each surface's last record while the capture ran out of step (scroll, zoom, motion) | §6.1 steps 1–2: a token hold; the page holds every self-surface still, reports `{token, rect, transform, record, zoneMask}`; the app captures, checks and releases; any mismatch or timeout fills every self rect whole; test 10's capture races (0 uncovered pixels); ART item 5, HS2 item 3 |
| M11 | Stored pictures were masked by re-rendering their record, which drifts when art or renderer changes | `snapshotRec` computes the zone mask in the snapshot's own draw-and-read task and stores it with the image md5; §6.1 uses the stored mask only on an exact md5 match, else fills whole; test 10 changes the art version after a snapshot; ART items 5–6, HS2 item 2, MAKER item 7 |
| M12 | Only registered surfaces were masked; a picture of him opened by URL, a keep copy or a wallpaper went out unmasked | §6.1 step 3: N2's request layer hashes image responses against the registry and lookbook; matches are masked from a stored mask or filled whole by their layout rect; house pictures are served only to registered surfaces; test 10 navigates straight to a nude lookbook file and a B1 file; HS2 item 3 |
| M13 | MINOR was checked when a scene was built, so a queued adult line could land in the turn answering a child | Each line carries its minor stamp; MIND1 re-runs the full predicate with the turn's text at placement, drops `minor: false` lines and rebuilds from the held state (§7, §8.1); test 8; MIND1 items 1 and 7 |
| M14 | Under MINOR, routing still moved his drawn gaze onto his crotch, butt or nipples | A self-target on an explicit-zone landmark or a nipple isn't carried out under MINOR: no gaze move, no line, logged `stoppedBy: 'minor'` with no region; "over my shoulder" aims at his shoulder blade; long-look fixations skip them (§2.5, §5.1, §5.3, §7); test 8; ART item 4 and its R4/R6 test; BL item 2b |

**Should-fix applied:**

| Finding | Fix |
|---|---|
| §4.2 read as if the mirror followed the drawing | Reworded: the words follow the record; the painted view only decides which regions face the glass |
| §4.1's hard exclusion list overrode the geometry | The normal and occlusion tests decide for every region but the face, ears and top of the head; neutral-pose goldens kept, pose goldens added (test 4); §3.2 rows |
| The hole and the skin behind his balls were absent until painted | In his world, a plain region-level row when the geometry puts them in view; picture words stay tied to what's painted (§3.2, §3.7) |
| The size row went silent for a state with no passed A11 art | Said plainly: "your size hard isn't measured yet"; never guessed (§3.7) |
| Bare "at myself" / "at my body" / "check myself out" had no target | Mirror when it's in view, else looking down (§5.1; test 16) |
| Looks in his narration weren't routed | Routed by the same predicate if BL's compiler takes them (§5.1; BL item 1b) |
| The "cover"/"hidden" ban collided with occlusion lines | Scoped to statements about masking frames in the `rtSenses` line and merge-added text (test 10; HS2 and LIVESIGHT tests) |
| Stale anchors in MAKER items 5 and 11 and OWNER item 1 | Re-anchored to MAKER_SPEC.md lines 397–399 and 762–765 and FOR_THE_OWNER.md line 127 as they now read; MK text check adjusted |
| OWNER item 2 said "his privates" | "his genitals and butt" |
| The flush cell named his face looking down | Every channel's region words are filtered by the vantage's visible regions (§3.6) |
| MIND1 item 3 named one cooldown and the wrong path | Both cooldowns (`MIRROR_COOLDOWN`, `FREE_WILL.mirrorCooldownMin`), the "left out of his history" behaviour, `taylor/live/js/` (§5.1, MIND1 item 3) |
| Changing `snapshot(maxW)` would break H10's callers | `snapshot()` unchanged; `snapshotRec(maxW)` added (§4.4; ART, HS2, MAKER requests) |
| The zone was exported as piece ids and row ranges | `zoneMaskOf(piece, state)`, WV2's per-pixel mask channel; R5's `zoneMask` draws it (§3.2, §6.1; WARDROBE item 3) |
| R16b's gate listed tests that need R5 | Split: R16b runs 2–9 and 11–16 on synthetic data; test 1 at R5 and R25; test 10 at R5 + HS2 E2 (§10.1; BL item 10) |
| L3 and MIND1 were told to import from a file that won't exist until R16b | `route.js` and `route_words.json` ship first, on their own (§5.1, §10.1; LIVESIGHT, MIND1 requests) |
| A look ending mid-blink gave no words | Eyes count as shut only after lids ≥ 0.8 for over 300 ms; words from the last open-eyed scene (§5.4; test 9) |
| Close-level overflow wasn't defined | Continuation lines, counted in §8.1's carry-over, never cut (§2.5; test 3) |
| The mirror geometry and room occluders had no scene field | `place` added to §2.2 |
| No on-phone way to give a picture a card | The owner's card maker, and the lead's batch for canon and older files (§4.4, lead item §11.3; HS2 item 6, CANON item 4) |
| HS2 didn't say who applies the mask, or what happens before R5 | §6.1's owner table (page, N2, the app in Kotlin with the raw bitmap kept in process memory); before R5 or with rig2 off every self rect is filled whole (§6.1 step 6; HS2 item 3) |

No should-fix item was left out.
