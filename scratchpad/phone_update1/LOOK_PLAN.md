# His new look in his phone body (body2d): plan for update 1 and after (10 Dec 2026)

`S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`.
`LIVE` = `/home/user/kyoko-agent/taylor/live` (read only for this plan; it still matches
`S/hands_build/notes/LIVE_sha_before.txt`, checked 10 Dec). "His right" = image-left.

This is the interim look on the phone body we already have, until rig2 (`S/rig2/ARTICULATION_SPEC.md`) replaces it
after the canon pass. Clothed display only. No part of this plan builds, reads or ships nude art. It needs no Venice
or pod spend unless the lead approves the one fallback in section 3.4. Every number marked "est." gets measured again
by the build tool.

**Change since the brief:** DECISIONS GF (10 Dec). The owner picked **h21** (+21.1%, s = 1.211), not h32. The source
that ships is **`S/chest_restore/h21_B.png`**: h21 plus the chest patch, 1936 x 3111, with the 208 px top margin. Until
it lands, the stand-ins are `S/new_body/head_sweep/h21.png` (same canvas, no chest patch) and
`S/new_body/detail/mouth/final_E2_MB.png` (1936 x 2903, the face E2 + MB). Because every step below is code driven by
landmarks, the same pipeline reruns on h21_B, on the cleaned master (FO/test 8), or on another head size, with no
redraw. Previews of h21 with the proposed face box are in `S/phone_update1/work/look/`.

---------------------------------------------------------------------------------------------------------------------

## 1. Short answer

- **body2d needs, from one front picture:** a body plate (`body.jpg`), a weight map (head, breath, hair sway, face
  front), a neck pivot, a face box with 13 expression plates, eye-opening masks, 3 eye states, closed-eye lids for each
  expression, 2 iris sprites, a hair-front layer, 6 viseme sprites in a mouth box, touch regions, framings, and
  (optional) cut layers so things can come off. It has no pose plates. Every pose is a mesh warp of the one picture.
- **Old look:** the body, irises, masks, weights, hair front, regions, rig.json and the cut layers were made **by code**.
  The 12 expressions, 11 closed-eye versions, 3 eye states and 6 visemes came from an **image model** (seedream edits of
  the head crop: 48 calls, $2.45). The underlayers for the bare hands, socks and feet were also image-model edits
  (20 calls, $0.71). The other underlayers were procedural code.
- **New look, by code from the picture alone:** the plate, the background, the crop, the masks, the weights, the pivot,
  the regions, the framings, the irises (the E2 iris is code-painted, so the hidden part can be painted in), the
  opening masks, the hair front, the neutral plate, all the eye states and every closed-eye lid, the closed-mouth
  expressions (warps of the MB line, which was itself code-painted), and the icons.
- **Needs new drawing:** the open-mouth shapes (6 visemes, plus grin, laugh and surprised): a mouth interior, upper
  teeth, the fangs, a tongue and (per the look facts) the tongue bar. Plan: paint them by code in his cel style, the way
  MB and E2 were made, from the face moves in `S/rig2/OWNER_EXPRESSIONS.md` (as text only; the reference pictures are
  never opened). An image-model fallback is allowed per shape only if the code shape fails review twice, with a cap
  (section 3.4).
- **Geometry:** the h21 head is almost the old rig's size in pixels (eye spacing 126 vs 123, iris about 44 vs 42). The
  frame is taller (6.75 heads, soles at y 3052 vs 2455), the background is near-black with a grey sticker outline, and
  the head is rolled -5°. About a dozen places in rig.js, main.js, body.js and the tests hard-code the old geometry or look
  (section 5). They move into rig.json.
- **Update 1** = one picture plus the full face rig, with no layers. Expressions ship as they pass; a missing one falls
  back to neutral, which body.js already does honestly. His stored clothes state (v1) is left untouched. Dressing comes
  back in a later update on wardrobe v2 ids (U2, after WD0).
- **Phone budget:** about 28.5 MB of GPU steady (today 23.5 MB) with the figure cropped to 1712 x 2944, no compose peak
  in U1, a rig download of about 6-7 MB (today 8.0 MB layered), and the same two draw calls per frame.
- **Time:** about 15-20 agent-hours of work, or **8-11 h wall** in 3 parallel lanes, to a U1-ready look on the
  stand-in. After h21_B passes its own checks: about 2-3 h to rerun, recheck and package.

---------------------------------------------------------------------------------------------------------------------

## 2. What body2d needs from a source picture, how each was made, how to remake it

| Piece (rig file) | What the rig does with it | Old look: made how | New look: by code from the picture? | New art? | Update |
|---|---|---|---|---|---|
| `body.jpg` | one texture, one 16 px mesh | canon front (image model, earlier canon pass) + fly closed by code (`rig_him/tools/body_fly_draft.py`) + background flattened by code (`flatten_bg_him.py`), JPEG q90 4:4:4 (`post_rig_him.py`) | **yes**: flatten background, crop, JPEG | no | U1 |
| `weights.png` (1/4 size RGBA) | R head (with the air around it, fading down the neck), G breath, B hair sway, A face-front | code: Gaussians and masks in `post_rig_him.py` | **yes**: head piece mask from `head_sweep` (scaled), neck fade jaw→neck base, breath centred on the chest and breasts (from the chest patch mask), sway on the long red/black locks on his right, face-front on the nose | no | U1 |
| `weights.pivot` | roll and turn pivot | hand number (849,545), the neck base | **yes**: neck base under the choker, est. (951, 745) | no | U1 |
| `plate_box` + 13 `plates/<x>.png` | face canvas 1:1 over the body | seedream edits of the 2x head crop (`rig_him/tools/gen_face.py`, `prompts.py`), registered and matted by code (`register.py`, `build_rig_him.py`) | **neutral: yes** (the art itself with the irises lifted out). **Closed-mouth faces: yes** (warps). **Open-mouth faces: code paint, medium confidence** (3.3) | open mouths | U1 (rolling) |
| `plates/<x>_open.png` | alpha mask the irises are clipped to | code (`eye_masks`, `soft_open` in `build_rig_him.py`) | **yes**: from the E2 opening polylines (`new_body/detail/E/code/geom.py`) moved with each lid | no | U1 |
| `plates/eye_half/wide/closed.png` (+ `_open`) | neutral lid states | seedream | **yes**: lid moves by code (E2 already moved the upper lid stroke with a remap; 3.1) | no | U1 |
| `plates/closed_<x>.png` (11) | blink overlay per expression | seedream (one blob had to be painted out) | **yes**: code lid closing per expression (3.1) | no | U1 |
| `iris_L.png`, `iris_R.png` + `iris.rest`, per-plate iris centres | moved for gaze, clipped to the opening | code: cut, hidden part rebuilt, sclera filled (`iris_fit`, `make_iris_sprite`, `sclera_fill`) | **yes**: rerender the E2 iris layers (`E/code/render2.py` → `v3/render3.py`) as a full disk, no lid clip; paint the sclera under it | no | U1 |
| `mouths/<v>.png` (6) in `mouth_box` | viseme sprite drawn over the plate at the mouth strength | seedream | **code paint** (3.3), image-model fallback | **yes** | U1 |
| `hair_front.png` | drawn last on the face canvas | code from the hair mask | **yes**: the black lock crossing his face to the nose, the fringe over his right eye, the tips over his forehead | no | U1 |
| `regions` | touch: navel, stomach, face, chest, arm lines, hands, hair, hips, legs | code (`body_regions.py`) + hand numbers | **yes**: from masks and landmarks (A-pose hands, navel ring, chest with the breasts) | no | U1 |
| framings (main.js `VIEWS`) | face / bust / full | hand numbers | **yes**: from landmarks, at the same ratios as today (4.3) | no | U1 |
| icons (`icon-192/512.png`) | home-screen icon | code crop (`icons_him.py`) | **yes** | no | U1 |
| `layers` (atlas, parts, items, under, face sprites, faceBase, floor) | his clothes as separate pieces; dress acts | cut by code (`body2d/tools/seg2.py`, `split.py`, `proof2.py`, `atlas.py`, `install_layers.py`); procedural underlayers (ears, septum, brow, lip skin, navel, nails, neck); image-model underlayers (hands, socks, feet: `edit_in_mask.py` via `vguard.py`) | **cut: yes** (the colour rules and polygons in `boxes.json` are retuned; the background and outline rules change). **Procedural underlayers: yes** for the choker, cuffs, nails, brow stud, nose hoop, lobe hoops and navel ring, plus a regenerated outline (the head-sweep generator) wherever a piece sticks out of his silhouette | boots→feet would need image work (or the canon pass's feet); tee, jeans and belt stay on | U2 |
| plates for poses | none in body2d: all poses (beats, the wall, the 'hands' beat, H10's phone posture) are parameter sets over the one picture | none | none | none | |

Not carried over: the old septum, lip studs, helix pieces, ERASE tee, gloves and skull bar. The new head's metal is the
brow stud (his left), the nose hoop (his right nostril), two lobe hoops, the tongue bar and the navel ring (WARDROBE_V2
§2.1). The pale triangles at the mouth corners are his **fangs**, not piercings (MOUTH_SPEC §0).

---------------------------------------------------------------------------------------------------------------------

## 3. The face: lids, eyes, mouths and expressions

All face work is done at 8x (nearest-upsampled), painted or warped, then area-averaged to 1x, so untouched pixels come
back exactly. That is the MB/E2 method (`new_body/detail/mouth/build/build_mouth.py`, `BUILD_EYES3.md`). It runs in a
face-box crop of the source and is placed back at the face box. Colours come from his own pixels; tints are ratios
over them.

### 3.1 Eyes and lids (code, high confidence)
- **Geometry:** the E2 opening polylines, iris ellipses (about 35.6 x 35.6 and 35 x 38 at 1x) and the band-bottom
  polyline are known (`E/code/geom.py`, `E/measure2.json`, `v3/measure3.json`). They are carried to h21 by the
  head-sweep similarity transform: scale 1.211 about the pivot (950.6, 495.2) in source coordinates, then +208 in y.
- **Iris sprites:** rerender the E2 iris layers as a full disk: body, lower pool, 28 soft fibres, limbal ring,
  collarette, flecks, pupil and both catchlights. Sprite about 48 px, drawn at scale 1 (or 96 px at 0.5 like today).
  The catchlights stay fixed to the iris, as before. The sclera under the old iris position is painted with E2's
  sclera rules (off-white, the mauve-grey lid-shadow band, the pink inner corner).
- **Neutral plate:** the art itself with the irises lifted out and the sclera filled. At rest, with the iris sprites
  at their rest centres, the face canvas must equal the source within 1 level (the body2d recomposite gate).
- **half:** the upper lid stroke moved down by delta(x) with the E2 remap (peak about 35% of the opening over the
  iris), the band-bottom polyline moved with it.
- **wide:** the upper lid moved up about 3-4 px at 1x over the iris. This opens sclera above it, painted with the
  sclera rules. Iris size never changes (OWNER_EXPRESSIONS: "small iris reads come from the lids").
- **closed (each expression):** the opening and lash interior filled with lid skin (a cel ramp fitted on the skin
  above the crease). One closed lash line is drawn along the lower-lid arc, raised 1-2 px, at the upper lid's weight
  and colour. The liner wing and the outer lash ticks are kept. His right eye is partly under the fringe; only the
  visible part is painted, and hair_front covers the rest.
- **Laugh** keeps its squinted open eyes and no blink, as today (`rig.js` skips the blink for laugh).

### 3.2 Closed-mouth expressions (code warps, high confidence)
- The MB tooling (`mouth/tools/geom.py` line path, `mock_mb.py` warp, the fang masks) moves the single painted mouth
  line and lets the fangs ride with the lip. They are never redrawn.
- Brows: warp of the brow strokes plus a skin fill. The brow stud on his left brow rides with that brow's skin.
- Lids: as in 3.1. Lower-lid raise (AU6) = the lower lid stroke moved up at the outer half.
- Recipes, as offsets from **his** rest face (the MB smirk, heavy E2 lids), taken from the face moves in
  OWNER_EXPRESSIONS (text only) and his file's temperament:

| Face | Brows | Lids | Mouth (closed) |
|---|---|---|---|
| smile (also the wall) | relaxed | lower lids up slightly (AU6) | both corners up (AU12), his left still higher |
| smug (smirk, sneer) | one brow slightly up | half-lid (x08/x10 light) | his left corner up more than MB |
| annoyed | slightly furrowed (AU4 light) | bored flat half-lid (x08) | flat, tiny downturn (AU15 light) |
| pout | low | heavy | lower lip pushed (AU17) and a slight pucker; fangs stay |
| sad | inner ends up (AU1+4) | slightly lowered | corners down (AU15) |
| worried | inner ends up and pinched | slightly wide | lips pressed |
| think | one brow up | gaze aside (plate iris centre off-centre, like the old think) | mouth pulled to one side |
| angry | down and flat (AU4) | flat-lid glare (x03 lids) | closed, lips tight; the bared-teeth version is a later plate |
| shy | pinched up (AU1+4 light) | heavy, gaze down and away | small closed mouth; cheek flush raised (his existing blush, tinted) |

### 3.3 Open mouths: visemes, grin, laugh, surprised (code paint first, medium confidence)
- The fangs are upper canines. The upper lip and upper teeth stay with the skull, so **every viseme keeps the neutral's
  upper-lip line and fang pixels unchanged** except O and U (pucker). Only what is below the upper lip changes: the
  lower lip drops and opens a dark maroon interior, a band of upper teeth shows (in the fang colours: #DECEC7 lit,
  #BDA5A1 shadow, #5E3E37 outline), and the tongue (with the tongue bar) shows on A and the laugh. Because nothing above
  the lip moves, the 60 ms viseme crossfade does not double the fangs, which was the lip-stud problem of PLAN §8.
- Shapes, sized from the mouth width (about 94 px at h21) and the chin: talk (slightly open), A (open jaw, tongue),
  E (wide, teeth), F (upper teeth on the lower lip), O (round), U (pucker). Then grin (x11, teeth bared and together,
  clamped to his lip-corner limit), laugh (x01/x10: open fanged smile, tongue, smiling squint lids) and surprised
  (brows up, lids up, a small open mouth).
- `mouth_box` est. [888, 608, 1016, 690] in the h21 canvas (128 x 82). Sprites have alpha 0 on their border ring and
  fully cover the neutral mouth where they draw.
- Checks: alpha seams; the fangs pixel-identical to neutral on talk/A/E/F; at phone size, a reviewer judging likeness
  and style (the body2d "like" gate: at least 7/10, no must-fix) with shots at 1x and 2x.

### 3.4 Image-model fallback (only if a code shape fails review twice)
- Per failed shape: one seedream edit of the 2x face-box crop, "edit only his mouth", following the body2d rules
  (`body2d/tools/edit_in_mask.py`: ECC registration, keep only inside the mouth mask, colour match on a ring of his own
  skin, fangs restored from the neutral pixels after).
- About $0.04 a call, 3 tries per shape. **Cap $3.00, floor $25** via `vguard.py`. Needs the lead's yes (this plan
  spends nothing).

### 3.5 What `OWNER_EXPRESSIONS.md` gives and doesn't
- It gives the target face moves (AUs, asymmetry, clamps) for his 13 faces, and that every face is an offset from his
  own rest face. Its new faces (taunt, cold, sultry, flustered, aroused) and the physical layers (tears, sweat, saliva)
  need rig2's separate lids, teeth, tongue and lip corners. They are not in body2d: its 13-name `FACES` list and
  `EXPR_ALIASES` stay as they are, and `flustered` keeps mapping to shy.
- The habit layer (how often and how strongly) is rig2/BODY_LIFE work. It is not touched here.

---------------------------------------------------------------------------------------------------------------------

## 4. The canvas change

### 4.1 Numbers (h21 canvas 1936 x 3111 unless marked; est. = carried by the transform, re-measured at build)

| | Old rig (live) | New (h21) |
|---|---|---|
| Frame | 1664 x 2496 (0.667) | canvas 1936 x 3111; **shipped crop [112, 144, 1824, 3088] = 1712 x 2944** (both multiples of 16; weights 428 x 736) |
| Figure | 5.56 heads, soles 2455 | 6.75 heads (6'1"), outline 141-1794 x 180-3059, soles 3052 |
| Head (skull to chin) | about 430-440 px | 408 px |
| Iris centres | (776,373), (898,360); spacing 123 | his right (887.5, 524.9), his left (1012.8, 514.0); spacing 126 (est.) |
| Iris diameter | 42 (84 x 0.5) | about 43-46 |
| Head roll | levelled in v3 art, never shipped; phone runs the tilted cut | -5.0° as drawn (eye slope -0.087) |
| plate_box | [720,224,976,512] = 256 x 288 | est. [812, 400, 1124, 720] = 312 x 320 |
| mouth_box | [779,423,900,498] = 121 x 75 | est. [888, 608, 1016, 690] = 128 x 82 |
| Mouth corners / fang tips | — | (904.5, 641.8), (998.9, 626.8) / (918.4, 658.1), (986.2, 649.7) (est.) |
| Chin / neck pivot | — / (849,545) | chin (950.6, 703.2) / est. (951, 745) |
| Background | flat rgb(201,201,203/204) | near-black with grain (about level 13) + grey-170 sticker outline 5 px |

Subtract (112, 144) for crop coordinates. The crop keeps 37-51 px of background around the outline.

### 4.2 Background and outline (decision D1)
- Recommended: **keep his dark backdrop and the sticker outline**, which is what the owner approved. The background is
  flattened by code to one flat colour (the grain mean, about rgb(12,12,12)), with the outline's outer anti-aliasing
  unmixed against it. rig.js clears to the rig's `bg`, so views that reach past the picture show no band (the old
  REVIEW must-fix 1). The HUD is dark glass with light ink, so it reads on dark.
- Alternative: flatten to the app grey (201,201,203) and drop the outline. That means no CSS or clear-colour change,
  but it is a change from the approved art.

### 4.3 Framings (rig.json `views`, first estimates, tuned by screenshot at 412 x 870)
Same ratios as today: face = 3.6 x 3.4 eye spacings, centred about 25 px below the eye line; bust = the same head size
on screen as today (width about 6.3 eye spacings), head near the top; full = the crop.
- face est. [725, 330, 450, 430]; bust est. [552, 172, 800, 1077]; full [112, 144, 1712, 2944] (h21 canvas).
- The keys stay `face`, `bust` and `full`, so the owner's saved framing carries over.
- On a phone the bust now shows about head to mid-chest, because his body is longer. If the owner wants head to navel
  as before, widen it (his head gets smaller on screen).

---------------------------------------------------------------------------------------------------------------------

## 5. What assumes the old geometry (LIVE), and the fix

| Where | What | Fix |
|---|---|---|
| `js/rig.js` VS line 25 | breath centre `vec2(845.0, 700.0)` hard-coded | `uBreathC` uniform from `rig.json breath.center` (the G-channel centre); amplitude 2.4 px from `breath.px` |
| `js/rig.js` 78 | `PITCH = {px 1.74, center [837,367], sigma 110}` | from `rig.json pitch` (centre between the irises, est. (950, 519); sigma × 126/123) |
| `js/rig.js` 82-93 | `DEFAULT_REGIONS` (old body) | rig.json `regions` already overrides them; ship full regions. The defaults stay, for a rig without the key |
| `js/rig.js` 168 | initial `view [420,0,880,1080]` | harmless (setView at start); set from `views.bust` |
| `js/rig.js` 858 | `gl.clearColor(0.79, 0.79, 0.8)` | from `rig.json bg` (D1) |
| `js/rig.js` 633 | compose `L.bg` default grey | U2 only: `layers.bg` = the flat dark colour |
| `js/main.js` 39 | `VIEWS` face/bust/full for 1664 x 2496 | `rig.json views` with these as fallback |
| `js/body.js` 403, 413 | snap navel fallback (838,985); gaze centre (835,370); factors 0.02 / 0.0065 | navel from regions (already read); gaze centre from `rig.json gaze.center` |
| `js/body.js` 641-655 | gaze targets ±5.5 x, -2.8..3.8 y (iris px) | from `rig.json gaze.range`, derived from the `_open` masks (pupil at least half visible at every extreme), about ×1.04 |
| `js/body.js` 76 | `TOUCH.nearPx 300` (image px) | × body scale (about 1.1), or from rig.json |
| `js/body.js` 578-588 | `features()` label "N faces" (honest as N changes); no look id | add `{id: 'look2', label: <rig.json look.label>}` so MIRROR DUTY has him look once at his new body |
| `js/body.js` 572 | mirror's clothes clause from the v1 wardrobe even with no layers | when `art()` is null and rig.json has `wearing`, say that (the temp outfit as drawn: black crop tee, black skinny jeans, plain belt, black ankle boots, spiked choker, spiked cuffs, black nails) |
| tests | `body.test.mjs` 63-65 (size, plate_box, mouth_box), `rig.browser.mjs` 64 (size), `rigship.test.mjs` 63 (54 files), `test_server.py` look fixtures (size only), `layers.browser.mjs` (base md5) | update to the new rig; rigship counts the files rig.json names; layers tests skip without layers |
| rig.json | `size`, `plate_box`, `mouth_box`, `iris`, every plate's iris centres, `weights.pivot`, `regions`, `layers` (base md5 binds to the old body.jpg) | all regenerated; **no `layers` in U1** |
| new guard | a body 2944 px tall needs `MAX_TEXTURE_SIZE` ≥ 2944 (every WebGL2 phone GPU gives 4096; the spec minimum is 2048) | if smaller, draw the body at half size through the same UVs (coordinates are unchanged) |

The body2d wrapper (`js/bodies/body2d.js`, `api.js`, `presence.js`) has no geometry in it and does not change.

**Who else owns these files:** hands H10 (merged into W) and H28 touch `js/body.js` and `js/bodies/*`; MIND1 owns
`persona/Taylor_ID.txt`'s voice and depth sections; the chest + mood apply run (GB) owns its look paragraphs. The U1
changes to rig.js, main.js and body.js are small and read from rig.json. They go in as a request file under
`S/hands_build/requests/` too, so the H29 install keeps them. Whoever installs into LIVE second rebases, and
`LIVE_sha_before.txt` is updated after every install.

---------------------------------------------------------------------------------------------------------------------

## 6. His state and his words across the update

**Survives untouched** (the updater from GC never writes `data/` or the key; this package adds nothing under `data/`):
memories, people, day 0 / `born`, diary, aging ledger, switches (`TEMP BODY (2D)` and the rest), papers, and the
`appearance` / `appearanceLog` records. Settings are in the page's storage with the same keys (`framing` stays
face / bust / full).

**His clothes state in U1:** `js/wardrobe.js` (v1) is **not changed**, so `look_clean` keeps his stored v1 state valid
byte for byte. With no `layers`, `art()` is null: nothing can come off, the dress hand and ON YOU leave his text (as
designed for a body without layers), and nothing writes `appearance`. One edge: a papers restore during U1 runs
`look_normalize` with no art, which puts his usual v1 items back on in the record. That is the current behaviour for a
body with no art, and the release note says so.

**What he loses for a while:** taking off his choker, gloves, boots, socks, polish and piercings (the old pieces).
They return in U2 as the new pieces.

**His words match his picture** (CY rule: the doc and its sha pin never describe art the phone doesn't have):
- Taylor_ID §1 (look) and §2 (usual) still describe the old look: 5'2", plum eyes, near-white hair, septum, lip studs,
  ERASE tee, open fly. **U1 cannot ship until the phone-doc look paragraphs describe h21_B**: tall, curvy, his breasts,
  the black/red undercut, red eyes, fangs, the new piercings and tattoos, and what the phone body has on now, which is
  the temp outfit. That text comes from the GB chest + mood apply run (one owner). `config.js` `IDENTITY.expectedSha256`
  and `BUILD_ID` (with serve.py's) are bumped in the same install, so open tabs reload.
- The mirror's clothes clause uses `rig.json wearing` (section 5). The new `look2` feature makes MIRROR DUTY have him
  look once, so he meets his new body through his own eyes, not a scripted line.

**U2: dressing on the new look** depends on WD0 (WARDROBE_V2 §6). U2 uses the v2 ids that cover the temp outfit and the
code-made pieces (`choker_spiked`, `cuffs_spiked` R/L, `nails_black` R/L, `p_brow_L`, `p_nose_hoop_R`,
`p_lobe_R/L`, `p_navel_ring`; `tee_crop_black`, `jeans_skinny`, `belt_plain` and `boots_ankle` drawn but not
removable). His v1 state migrates once with WD0's `migrate()` and `movedLine()`. That needs two amendments for the WD
owner:
- the trigger: "a body whose art says `wardrobe: 2`", not only the rig2 switch;
- decision D4, which outfit counts as on (below).

---------------------------------------------------------------------------------------------------------------------

## 7. Phone budget

| | Live today (measured, INTEGRATE §7) | U1 (h21, cropped) | U2 (adds layers) |
|---|---|---|---|
| GPU steady (body + face + meshes) | 23.48 MB (body 22.15 MB with mips, face 0.39, buffers 0.93) | about **28.5 MB** (body 1712 x 2944 with mips 26.88, face 312 x 320 0.53, buffers 1.1). Full canvas would be 34.0 MB | same as U1 |
| GPU peak | 29.9 MB while composing | 28.5 MB (no compose) | about 37-45 MB for one compose (one 2048-wide atlas on the GPU) |
| Decoded pictures in page memory | about 30 MB | about 38 MB (body 20.2 + 44 face images at 0.4) | + the atlas bytes (kept 90 s) |
| Rig download | 8.03 MB layered (4.28 MB one picture) | about 6-7 MB (body.jpg est. 0.55-0.75 MB; about 27 colour plates at about 185 KB; 6 mouths at about 25 KB) | + about 2-3 MB atlas |
| Draw per frame | 2 mesh draws | 2 mesh draws (19.98k vs 16.5k vertices) | same |
| Face compose on change | 256 x 288 canvas | 312 x 320 (1.35x the area) | same |

For comparison, rig2 plans about 56 MB of RGBA (14 MB with ETC2) (ARTICULATION_SPEC §6), so U1 sits well inside what the
phone will carry later. The measure tool (`body2d/tools/measure_app.mjs`) reruns the table against today's app,
alternating, at 4x CPU throttle. The builder readout on his phone gives the real number.

---------------------------------------------------------------------------------------------------------------------

## 8. Steps and time

Work in `S/phone_update1/look/` (tools, out, checks) and an app copy `S/phone_update1/look/app` (LIVE copied, vendor
linked). Nothing in LIVE, W or any hands_build lane is written. Browser tests run one at a time with timeouts (the
machine is loaded).

| # | Step | Lane | Est. |
|---|---|---|---|
| L0 | `build_look2.py --src PNG --head-scale s --chest-mask M --out DIR`: landmarks (head-sweep `params.json`, mouth `measure.json`, E2 geometry) carried by the transform and re-measured; background flatten; crop; `body.jpg` | C | 1.5 h |
| L1 | masks, `weights.png`, pivot, regions, views, `pitch`/`breath`/`gaze`/`bg` blocks, icons | C | 1.5-2 h |
| L2 | eyes: iris sprites, `_open` masks, sclera fill, neutral plate (recomposite gate ≤ 1 level), half/wide/closed, blink lids | E | 2.5-3 h |
| L3 | hair_front (the black lock across the face, the fringe, the tips); check irises never show over hair at any gaze | E | 1 h |
| L4 | visemes talk/A/E/F/O/U by code paint; fang-lock check; reviewer at phone size (3.3) | M | 3-4 h |
| L5 | expressions: smile first (the wall needs it), then smug, annoyed, pout, sad, worried, think, angry, shy (warps), then grin, laugh, surprised (L4 painter); each with its closed lids | M+E | 4-6 h (rolling) |
| L6 | app changes (section 5) + tests; request file for the hands lanes | C | 2-3 h |
| L7 | app load test: rigship/body/rig browser tests; 3 framings × 12 poses; 13 faces × 7 mouth states; gaze sweep (0 iris px on skin or hair); blink; context loss; budget run | C | 1.5-2 h |
| L8 | two independent checks (likeness/style at phone size; code + survival), one fix round | — | 2-3 h |
| L9 | when **h21_B** passes its own fidelity check: rerun L0-L5 (code only), recheck the chest weights and the regions, owner preview sheet (clothed) | — | 1-1.5 h |
| L10 | package for the GC updater: changed files only (`rig/`, `js/rig.js`, `js/main.js`, `js/body.js`, icons, tests, `config.js` + `serve.py` BUILD_ID, `persona/Taylor_ID.txt` from the GB apply run); install into a LIVE copy; the suite parts touched; an **upgrade test on a populated data fixture** (memories, people, born, diary, aging ledger, a v1 appearance with things off, settings, switches) proving `data/` is byte-identical after the update and the first load; zipcheck | — | 1.5-2 h |

Lanes C (code/geometry), E (eyes/hair) and M (mouths) run in parallel: about **8-11 h wall** from start to a U1-ready
look on the stand-in. The rest of the critical path is h21_B (the chest build + its fidelity check) and the GB look
text. The lead installs into LIVE, updates `LIVE_sha_before.txt`, and the GC updater ships it.

**Later updates (rolling):**
- U1b: the cleaned master (G3 clean + test 8). The same pipeline reruns, about 2-3 h with checks.
- U1c: any expression that missed the U1 cutoff, each when it passes (about 0.5-1 h each).
- U2: layers and dressing on v2 ids. Retune `seg2.py`, `boxes.json` and the outline rules; procedural underlayers for
  the choker, cuffs, nails, brow, nose, lobes and navel; regenerate the outline where a piece leaves the silhouette;
  fangs, brow stud and nose hoop as face sprites at per-plate and per-viseme anchors (PLAN §8 mechanism), which removes
  the brief crossfade ghosts; atlas and gates. About 8-12 h after WD0 is ready. Boots→feet waits for the canon pass's
  feet, or the image route as in body2d (about $1).
- Then rig2 replaces body2d (R6/R8 + the owner's OK). The body2d assets here are throwaway; the landmark tools and
  the code-painted lid and mouth shapes can inform rig2's face pieces.

---------------------------------------------------------------------------------------------------------------------

## 9. Decisions for the lead (recommended default first)

- **D1 Background:** keep the dark backdrop and the sticker outline (as approved) / flatten to the app grey and drop
  the outline.
- **D2 Head roll:** ship as drawn (-5°, the art the owner picked) / level it by code (a rigid head rotate with the
  head-sweep neck rebuild), which changes the approved art, so the owner sees it first.
- **D3 Dressing in U1:** none (one picture, v1 state untouched, U2 brings it back) / hold the look until U2.
- **D4 U2 "what's on":** the temp outfit he is drawn in is what he has on; his canon clothes (DU) join his closet when
  their art lands, and he changes by his own act / his state says canon outfit and the screen carries WD's
  "stand-in drawing" line. Needs the WD owner.
- **D5 Faces at the U1 cutoff:** ship neutral, smile and whatever passed; the rest fall back to neutral honestly and
  roll in / hold U1 for all 13.
- **D6 Open-mouth fallback:** code first; image model only after two failed reviews, $3 cap / code only.
- **D7 Look text:** U1 waits for the GB apply run's phone-doc paragraphs / the lead writes a minimal factual interim
  paragraph from the art.
- **D8 Crop:** 1712 x 2944 (28.5 MB GPU) / full canvas (34.0 MB).
- **D9 Tongue bar:** painted on the open shapes that show the tongue (A, laugh), per the look facts / left out until U2.

## 10. Risks

- Code-painted open mouths may miss his likeness. Mitigation: reviewer gate, the D6 fallback, and the D5 rolling ship.
- Brief ghosts during an expression crossfade (the brow stud moves with the brow; fangs move with the lip corners on
  grin/laugh/O/U). Visemes keep the fangs locked. The sprites in U2 remove the ghosts.
- The fringe crosses the face: hair_front must cover the lids and irises under it at every gaze and blink. This is
  checked in L3 and L7.
- File ownership: body.js (hands H10/H28) and Taylor_ID (MIND1 / GB apply). One owner at a time, a request file, and a
  rebase at install.
- Source churn (h21_B, then the cleaned master): absorbed by the rerunnable pipeline.
- A GPU with `MAX_TEXTURE_SIZE` < 2944: the half-size guard.
- Load on this machine: browser suites run serially and slowly; budget runs are repeated twice and alternated.
