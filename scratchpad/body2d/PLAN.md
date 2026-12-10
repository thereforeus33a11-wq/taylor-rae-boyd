# His layered 2D body: build plan (9 Dec 2026)

`S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`.
`LIVE` = `/home/user/kyoko-agent/taylor/live`. `B2` = `S/body2d` (all work goes here; `LIVE` is written only in the
Install phase). "His right" = image-left. Coordinates are `body.jpg` pixels (1664 x 2496).

## 0. Where this starts

**The body he has today.** `LIVE/rig/body.jpg` (md5 `876fbe5099f09ff700b159231fab1899`; JPEG q90 4:4:4 of
`S/fly_closed/rig/repair/body_flat.png`, the soft-chest, closed-fly front with the background flattened to the GL clear
colour) is uploaded once as one texture and drawn through one 16 px grid mesh (105 x 157 vertices) whose per-vertex
weights come from `weights.png` (scale 4; R head, G breath, B hair sway, A face-front). On top, a 256 x 288 face canvas
(`plate_box` 720,224-976,512) is composed on change: expression plate, lid overlay, irises clipped to the eye opening,
blink overlay, viseme sprite (121 x 75 at `mouth_box` 779,423), then `hair_front.png`; it is drawn through a second
mesh with the same weights. `body.js` drives `rig.params` (breath, roll, head translate/turn, pitch, sway, body shift,
gaze, blink, expression crossfade, mouth). Nothing in the rig knows about clothes: the tee, jeans, choker, gloves, boots
and all ten piercings are pixels of `body.jpg`, and four piercings (septum, brow barbell, both vampire bites) are also
baked into all 13 expression plates and all 6 viseme sprites.

**What he looks like** is `S/venice_help/him/HIM_DETAILS.md` (full OG look, kept whole per DECISIONS BZ) with the
display changes that `body.jpg` carries: soft chest (BM), fly closed (BM/BP). This build changes none of it.

**Measured on body.jpg** (quick colour masks; the split in phase 1 gives the exact numbers): figure about 914 k px;
skin-like about 218 k px; tee about 87 k px (bbox 577,560-1114,900); jeans about 311 k px (560,1009-1099,2010);
boots about 131 k px (475,1990-1188,2453); gloves about 13.5 k px each (his right 278,1078-433,1230; his left
1239,1080-1397,1228); choker about 2.1 k px (798,500-901,540). The background is flat `rgb(201,201,203)` beyond the
JPEG ringing near edges.

**Existing tools reused** (copied into `B2/tools`, paths turned into arguments so they can move into the repo):
route A `S/layers/A_layers2d/tools/{seg,build_layers,proof,kit,impression}.py`; rig tools `S/rig_him/tools/*`
(`body_masks.py`, `build_rig_him.py`, `post_rig_him.py`); masks `S/fly_closed/rig/body/masks/*.png` (figure, skin,
hair, hair_black/white/crimson, head, neck, chest, column); piercing tools `S/venice_help/piercing_detail/tools/`
(`balls.py` skin refill + procedural stud, `prep_crop.py`, `model_layer.py` registration + mask cut + colour match,
`check.py`); `S/update_zips/zipcheck_update.py`; `S/venice_help/turnaround/tools/vimg.py` (through a job wrapper,
section 9.2).

---------------------------------------------------------------------------------------------------------------------

## 1. The layer list (front body), bottom to top

Every part is an RGBA image in the `body.jpg` frame, stored as tiles in atlases (section 4). Pairs are split per side,
so each step of an act changes the picture once (`_R` = his right, image-left). "Built" = cut from `body.jpg` in this
job. "Slot" = present in `rig.json` with its region mask, z and gate, no pixels yet, never drawn.

| z | part | item | what it covers | source | state after this job |
|---|---|---|---|---|---|
| 0 | `bg` | | flat `rgb(201,201,203)`; nothing else (halos and JPEG ringing go to the part they surround, so they leave with it) | constant | built |
| 1 | `hair_back` | | nape tips behind the jaw both sides (mauve-grey, to y 484-517), hair seen behind the head and neck | cut | built |
| 2 | `skin_head` | | face skin with brows, eyes, mouth, freckles, blush, the 2 moles, nose glint, both ears; face features stay here exactly as in body.jpg (the plates draw over them, as today); the 4 face piercings are removed from this part (refilled skin) and drawn by the face canvas | cut + refill under 4 face piercings | built |
| 2 | `skin_neck` | | visible neck strip under the chin, base of the neck below the choker, collarbones, mole (802,552) | cut | built |
| 2 | `skin_neck_under` | under `choker` | neck under the band (about 100 x 23 px) | procedural | built in phase 5 |
| 2 | `skin_upper` | | shoulders, bare upper chest on his left, armpit crease strokes, arms, inner elbows, forearms, fingers and the bare halves of the thumbs, the 4 finger stubs' skin | cut | built |
| 2 | `skin_hands_under_R/_L` | under `gloves_R/_L` | palm, thumb base, wrist, back edge of the hand | image-model edit in mask | built in phase 5 |
| 2 | `skin_tips_R/_L` | under `nails_R/_L` | bare nail plates and fingertip skin under the polish (shape kept) | procedural | built in phase 5 |
| 2 | `skin_mid` | | midriff from the tee hem to the waistband: belly, midline, flank shadows, navel, 7 moles, hem mole dash, belly blush top | cut + refill under the skull | built |
| 2 | `skin_navel_under` | under `p_navel_skull` | the navel slit and its crease, under the barbell and skull | procedural, image-model edit if it does not pass | built in phase 5 |
| 2 | `skin_torso_under` | under `tee` | chest, pecs (flat, slight softness), nipples, ribs, sides, under the sleeves | slot (gated, section 3) | slot |
| 2 | `skin_rips` | | leg skin seen through every rip (6 openings his right, 7 his left), kneecap blush, thigh freckles | cut | built |
| 2 | `skin_lower_full` | under `underwear` + `jeans` | hips, groin, buttocks edge, thighs, knees, calves, ankles | slot (gated); drawn only with `underwear` drawn over it | slot |
| 2 | `skin_feet_R/_L` | under `socks_R/_L` | bare feet and ankles | image-model edit in mask | built in phase 5 |
| 3 | `underwear` | `briefs_black` | the lowest garment drawn | slot (gated, with `skin_lower_full`) | slot |
| 4 | `socks_R/_L` | `socks_black` | black crew socks on the feet (day-0 socks, DECISIONS BI item 5) | image-model edit in mask | built in phase 5 |
| 6 | `undershirt` | `undershirt_black` | plain black tank | slot | slot |
| 7 | `jeans` | `jeans_ripped` | waistband, closed fly with the brass button and stitching, pockets, belt loops, outseams, all rip frames, fray and threads (the rips are holes in its alpha), the ankle stacks above the boot collars | cut | built |
| 7 | `jeans_ankles_R/_L` | `jeans_ripped` | the jeans inside the boot shafts down to the ankle hem (hidden while boots are on) | image-model edit in mask | built in phase 5 |
| 7 | `jeans_fly_open` | `jeans_ripped` option `fly: open` | the open-fly variant | slot, no art | slot |
| 8 | `tee` | `tee_erase` | the tee body, neckline band and strap, both sleeves, the 5 openings (holes in its alpha), hem with both fangs and the low left corner, soft-chest under-pec band | cut | built |
| 8 | `tee_print` | `tee_erase` | "ERASE" strokes (grey-violet, semi-transparent), separate so a later print bend can move it | cut by unmixing against the fabric under it | built |
| 8 | `tee_impression` | `tee_erase` | nipple-bar impression relief (`S/layers/IMPRESSION_SPEC.md`) | slot (the approved body has none) | slot |
| 9 | `boots_R/_L` | `boots_combat` | each boot: shaft, collar, tongue, laces, bow, rivets, toe cap, platform, heel block | cut | built |
| 10 | `gloves_R/_L` | `gloves_fingerless` | each glove: cuff, palm, thumb sheath, finger stubs | cut | built |
| 11 | `nails_R/_L` | polish | the 5 visible black nails of each hand | cut | built |
| 12 | `choker` | `choker_plain` | the band (its cast shadow on the neck becomes `choker_shadow` in phase 5) | cut | built |
| 13 | `p_helix_L`, `p_midhoop_L`, `p_lobe_L`, `p_rim_R`, `p_lobe_R`, `p_navel_skull` | each piercing | one sprite each, with its own contact shadow and halo | cut by unmixing (kit) | built |
| 13 | `p_nipple_R/_L` | nipple barbells | drawn only with `skin_torso_under` | slot (recipe: `S/venice_help/piercing_detail/RECIPE.md`) | slot |
| 14 | `hair_front` | | fringe and black panel, white locks, crimson temple lock, side wisps over his right ear, shine ticks | cut | built |
| 15 | `hair_strand` | | the long strand, white to crimson, hanging free | cut | built |
| face | plates, lid overlays, irises, blink, viseme | | unchanged pipeline; the 4 face piercings are removed from all 13 plates and all 6 visemes (refilled skin) | asset edit | built |
| face | `p_septum`, `p_brow`, `p_vamp_R`, `p_vamp_L` | each piercing | drawn on the face canvas after the viseme and before `hair_front.png`, at per-plate and per-viseme anchors (section 8) | cut by unmixing | built |
| face | `hair_front.png` | | unchanged | | built |

Notes:
- Order inside z 2 does not matter (skin parts do not overlap; each is a region of one skin body). The skin body is the
  bottom of his body; `hair_back` sits behind it.
- Garment cast shadows: in the dressed split they stay in the skin pixels (exactly as drawn). When an underlayer is built
  for a region, that region is re-split into lit skin + a `<item>_shadow` part that belongs to the item and leaves
  with it (choker band on the neck, glove cuffs on the wrists). Tee and jeans shadows are split with their gated
  underlayers.
- Hair zones (white / black / crimson) come from `S/fly_closed/rig/body/masks/hair_*.png` and are stored as a zone mask
  for the later dye work (DESIGN_look C); no recolour in this job.

---------------------------------------------------------------------------------------------------------------------

## 2. Cutting each layer exactly

### 2.1 Inputs
- **Values** from the decoded `body.jpg` (PIL; the gate compares to it). **Mask decisions** from
  `S/fly_closed/rig/repair/body_flat.png` (the same picture before JPEG, so colour rules are not confused by 8 x 8
  ringing). Check first that `body_flat.png` encodes to the live md5 with the rig's JPEG settings, so the two are the
  same art.
- The rig masks (figure, skin, hair, hair zones, head, neck) and HIM_DETAILS coordinates for hand boxes.

### 2.2 Label map (`B2/tools/seg2.py`, from route A `seg.py`)
One hard label per pixel, in this order (each step only labels pixels still unlabelled):
1. **bg**: `max|p - (201,201,203)| <= 1` and connected to the border. Everything else is figure.
2. **Piercings**: hand ellipses/boxes from HIM_DETAILS + route A's shapes, refined by colour (dark or low-chroma, not
   skin-like, not maroon line art for the hoops), largest component (2 for the brow balls), small holes filled.
   Boxes: septum (819-858, 419-449), brow balls (920.7,312.6)/(920.7,326.2) r 4, vampire bites (823.2,471.8)/(856.8,469.0)
   r 5, helix ball (1000,361), mid hoop (983-1009, 374-400), lobe L (948-973, 414-446), rim R (682-704, 399-426),
   lobe R (719-750, 430-464), navel skull (796-883, 959-1013).
3. **choker**: `val < 95` inside the neck band polygon, largest component (the strand is 40 px outside it).
4. **hair**: rig hair masks (white, black, crimson) inside the head zone; split into `hair_back` (nape tips below the
   ear line behind the jaw, both sides, plus anything behind the head outline) and `hair_front`; `hair_strand` by its
   polygon (route A) plus crimson.
5. **tee**: dark neutral (`val < 120`, `R-G < 16`) in the torso zone, largest component, holes that are not skin
   filled (the print and the grey edge strips); the 5 openings stay skin by colour (`R-B > 26`). Then `tee_print`
   inside the tee by unmixing (2.3) against a fabric estimate: normalised Gaussian (sigma 3) of tee pixels outside a
   2 px dilation of the print strokes (strokes = grey-violet, `val` 85-130 and `B >= R - 4`).
6. **gloves** and **nails** per hand box (route A rules: glove = largest dark neutral component with small non-skin
   holes filled; nails = near-black `val < 48`, `R-G < 15`, 12-700 px components, grown 1 px into the dark rim).
7. **boots**: below the collar curve per boot polygon; inside the collar band, violet-cast dark pixels (`B - R` blurred
   > 1.2) stay jeans (route A rule).
8. **jeans**: dark or greyish non-skin in the legs zone, including the closed fly (its edit mask from
   `S/fly_closed/tools/front.py`), the brass button, the rip frames and the threads (grey bands and thin dark-brown
   lines are non-skin by colour); components over 300 px.
9. **skin**: everything left in the figure, then split into the skin regions of section 1 by the rig's head/neck masks
   and boxes (neck 760-960 x 470-600, midriff from the hem to the waistband, rips = skin inside the jeans zone).
Hand-tuned polygons go in `B2/tools/boxes.json` (one entry per part, with the HIM_DETAILS line it comes from), so a
fix is one edit and a re-run.

### 2.3 Soft edges and ownership (`B2/tools/split.py`, from `build_layers.py`)
- Boundary band = pixels whose 3 x 3 neighbourhood holds two labels. For each band pixel with upper part U and lower
  part D: `p = a F + (1 - a) C_D`, `a` = projection of `p` on `C_D -> C_U`, `F` solved, `a` raised where `F` would
  leave 0-255 (glints, the pale halo), snapped below 0.03 / above 0.97. The lower part gets `C_D` there with alpha 1,
  so it continues under the soft edge.
- **Figure against background**: `C_D` is the exact flat colour, so every halo and ringing pixel becomes a soft edge of
  the part it touches (nearest label by distance transform when it touches none), and it leaves with that part.
- **Re-unmix on underlayer change**: when an underlayer under an item is built, the item's band pixels are recomputed
  against the new lower colour, so the dressed composite stays exact (gate 2.4 re-runs).
- No hidden bleed: every part is drawn into one composite and warped as one picture (section 4), so parts never move
  against each other and nothing hidden can open.

### 2.4 The recomposite gate (`B2/tools/proof2.py`, fail closed)
- Composite = `bg`, then every built dressed part in z order from the **saved 8-bit RGBA files** (straight alpha,
  float, rounded once), plus the 4 face piercing sprites at their neutral anchors.
- Pass: against decoded `body.jpg`, max |diff| <= 1 on every channel, **0 px off by 2 or more**.
- Also computed with the GPU's arithmetic (per-step 8-bit rounding, premultiplied in float): same bar. Section 7 checks
  the real browser readback against this.
- Per part: alpha > 0 only inside its label mask dilated 2 px; no part has pixels in another part's opaque core; each
  piercing sprite only inside its box + 3 px; `bg` part is constant.
- Report: PROOF.json (counts, max, where), diff x16 image, a per-part sheet on a checker background at 1x and 4x.

### 2.5 The face plates and visemes (`B2/tools/studs.py`)
- For each of the 13 expression plates and the 6 visemes: find the 4 face piercings by the same colour rules inside
  their measured boxes (section 8 table; brow and septum boxes from `piercing_detail/final_proto/rig_all/rig_report.json`
  per plate), erase them and their halo (r about 5 px) and refill with `balls.py`'s quadratic skin fit, protecting lip
  vermilion and line art; alpha unchanged. The `closed_*` and `eye_*` overlays hold no piercing pixels (rig_report), so
  they stay byte-identical.
- Record each piercing's anchor per plate and per viseme (dark-weighted centroid before erasing) in `rig.json`.
- Gate: at neutral (plate `neutral`, no viseme) the face canvas with sprites at their anchors equals today's face canvas
  within 1 level; every refilled area holds no pixel darker than the darkest skin around it.

---------------------------------------------------------------------------------------------------------------------

## 3. What each removable piece hides, and the underlayer it needs (easiest to hardest)

An item can come off only when every underlayer it reveals has passed its gate; until then it stays on and the dress
planner never offers it (section 5.4). Each gate below is fail-closed and recorded in `B2/gates/<under>.json`; on a
pass, the build flips that `under` entry to `"passed"` in `rig.json`.

Gates used:
- **fid**: the dressed composite with the new underlayer still passes 2.4.
- **seam**: with the item off, no item pixels remain (no halo, ringing or shadow), no gap, outline continuity across the
  revealed edge (line-art darkness continuous within 1 step on a 3 px ring), colour step at the boundary under 4 levels
  mean; checked by code and on 1x and 2x phone-size renders (412 x 870 CSS px at DPR 2, all three framings).
- **like**: a reviewer, shown the new part composited at 1x and 2x beside the canon spec text, scores fit with his
  cel style and his palette (HIM_DETAILS Skin and Palette: pink-toned fair skin, pinker fingers/palms #CA867F, maroon
  line art, the freckle and blush maps); pass >= 7/10 and no must-fix.
- **anat** (hands, feet): digit count and pose as drawn (palms forward, thumbs out horizontally, pinkies slightly apart;
  feet forward with about 10 deg outward splay), joints where the visible parts already put them.
- **adult**: the full-body blind adult read used since AT (three judges, all "unmistakably adult", lowest guess >= 20)
  plus likeness >= 7, on the composited figure with the item off.

| # | item off | hidden region | underlayer needs | approach | gates | image spend |
|---|---|---|---|---|---|---|
| 1 | each ear piercing (5) | ear rim, lobe and the background beside them | ear skin, the ear outline under each hoop, lobe skin; background is the flat colour | procedural: refill from the ear skin around it (quadratic fit), continue the maroon ear outline by spline through the gap, flat bg outside | fid, seam, like | $0 |
| 2 | septum, brow barbell, each vampire bite | nose base and upper lip; brow skin and brow hair line; skin under the lower lip | skin refill, brow line kept (the bar is never drawn on skin) | procedural (2.5, already needed for section 8); for the body part, the same refill | fid, seam, like | $0 |
| 3 | navel skull barbell | navel slit, crease above, skin around | a small vertical navel slit with a soft pink crease (HIM_DETAILS Midriff) | procedural strokes in his line colours on a skin fit; one image-model edit inside the 90 x 55 box only if the reviewer fails it | fid, seam, like | $0 (max $0.10) |
| 4 | nail polish, per hand | the 5 nail plates per hand | bare long pointed nails (same shape), pale pink plate, thin maroon rim, small highlight | procedural fill of the nail mask | fid, seam, like | $0 |
| 5 | choker | neck band (about 100 x 23 px) and its cast shadow band below | neck skin continuing the shaded strip above and the lit base below, the two tendon lines meeting in the V at the notch, both neck outlines, mole (802,552) kept; the band's cast shadow split into `choker_shadow` | procedural cel fill: vertical tone ramp fitted on the strips above and below, outline and tendon strokes by spline in his line colours | fid, seam, like | $0 |
| 6 | each glove | palm, thumb base, wrist and cuff area, the finger bases under the stubs, the back edge of the hand; cuff shadow on the wrist | a bare palm-forward hand: pinker palm, thenar pad, 2-3 palm creases, wrist crease, continuation of the bare fingers and thumb, maroon outlines | one image-model edit per hand on a 2x crop ("edit only his hands: remove the black fingerless glove, bare palm", piercing rules: short single-image edit), registered (ECC affine), kept only inside the glove mask + 2 px, colour-matched on a ring of his own finger skin (gain 0.85-1.15, offset +-25), edges re-unmixed | fid, seam, like, anat | about $0.05-0.10 per try, 3 tries per hand budgeted: <= $0.60 |
| 7 | each boot (reveals sock; sock off reveals foot) | lower leg from the collar (y about 2000) to the floor, the whole foot | (a) `jeans_ankles`: skin-tight jeans down to the ankle with 1-2 soft folds and a hem; (b) `socks`: black crew socks on feet; (c) `skin_feet`: bare feet, front view, slight outward splay, toes, pink-toned, maroon outlines. Feet sit where the inner soles were (the platform height goes); no floor is drawn, so the figure stays where it is | image-model edits in the boot mask, in that order (jeans + socks in one edit, bare foot in a second edit inside the sock mask), registered, cut to mask, colour-matched (jeans against the jeans above the collar, skin against his calf-free skin palette) | fid, seam, like, anat | about $0.10 per try, 4 tries per boot budgeted: <= $1.00 |
| 8 | tee | chest, pecs, nipples, ribs and sides, under the sleeves; the hem's cast shadow on the midriff | bare flat chest with the slight pec softness (BM), nipples with the canon horizontal barbells (`p_nipple_R/_L`, IMPRESSION_SPEC H anchors (757,748)/(929,748)), freckles heavier toward his left, shoulder/armpit continuity | image-model edit in the tee mask, barbells from the kit recipe, never drawn by a model | fid, seam, like, **adult** | not started in this job (9.1) |
| 9 | jeans | hips, groin, thighs, knees, calves (the rips already show bits of these) | `skin_lower_full` (every rip window must match the skin already cut there), V-lines, belly blush continuing, knee blush, sparse thigh freckles; `underwear` (`briefs_black`) over it as the lowest drawn layer | image-model edit in the jeans mask, rip windows pinned to the cut skin | fid, seam, like, **adult** | not started in this job (9.1) |

The fly-open option (`jeans_fly_open`) has no art; `fly` stays `shut`.

---------------------------------------------------------------------------------------------------------------------

## 4. Engine changes (`LIVE/js/rig.js`, `LIVE/rig/rig.json`)

### 4.1 Draw path: compose on change, then the existing warp
- One extra pass, only when what he wears changes: bind the body texture (same size as today, 1664 x 2496 RGBA8) as
  the colour target of a framebuffer, clear to `bg`, draw each visible part's tiles in z order as 1:1 quads (NEAREST
  sampling, so no gutters are needed), blend `ONE, ONE_MINUS_SRC_ALPHA` with the fragment shader premultiplying in
  float (atlases uploaded with `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false` and `UNPACK_COLORSPACE_CONVERSION_WEBGL =
  NONE`, decoded with `createImageBitmap(..., {premultiplyAlpha: 'none', colorSpaceConversion: 'none'})`), then
  `generateMipmap`. Atlas textures are deleted after the pass; the decoded bitmaps stay in JS for the next change.
- Every frame stays exactly as today: the composite is sampled through `bodyMesh` with the same shader and uniforms, and
  the face canvas through `faceMesh`. Breath, head, pitch, sway and body shift are untouched, so the dressed body moves
  exactly as now.
- Where `MAX_VIEWPORT_DIMS` or `MAX_RENDERBUFFER_SIZE` is under 2496, compose in two horizontal bands.
- `webglcontextlost` / `webglcontextrestored` (not handled today): rebuild textures, meshes and the composite.
- Fallback when the layers are missing, fail their md5, or the pass fails: draw `body.jpg` as today and report no
  removable items (so state and picture still agree).
- `rig.gpuBytes()`: exact sum of every texture, renderbuffer and buffer the rig allocates (tests and the builder
  readout use it).

### 4.2 Face canvas
- After the viseme and before `hair_front.png`: draw `p_septum`, `p_brow`, `p_vamp_R`, `p_vamp_L` once each, full
  opacity, at the blended anchor (section 8.3). Each is skipped when he has that piece out.

### 4.3 `rig.json` gets a `layers` section (schema v1)
```json
"layers": {
  "v": 1,
  "base": { "file": "body.jpg", "md5": "876fbe5099f09ff700b159231fab1899" },
  "frame": [1664, 2496],
  "tile": 32,
  "atlases": [ { "file": "layers/atlas0.png", "size": [2048, 2048], "md5": "..." } ],
  "order": ["bg", "hair_back", "skin_head", "skin_neck", "...", "hair_strand"],
  "parts": {
    "tee": { "z": 8, "bbox": [577, 558, 1116, 902], "md5": "...",
             "tiles": [[0, 64, 0, 576, 544], ["atlas", "ax", "ay", "fx", "fy"]] },
    "skin_torso_under": { "z": 2, "slot": true, "region": "layers/regions/torso_under.png" }
  },
  "items": {
    "tee_erase":       { "zone": "torso", "level": 2, "parts": ["tee", "tee_print"], "reveals": ["torso_under"] },
    "jeans_ripped":    { "zone": "legs", "level": 3, "parts": ["jeans", "jeans_ankles_R", "jeans_ankles_L"],
                         "reveals": ["lower_full"], "opts": { "fly": { "shut": [], "open": ["jeans_fly_open"] } } },
    "boots_combat":    { "zone": "feet", "level": 2, "sides": { "R": ["boots_R"], "L": ["boots_L"] }, "reveals": ["socks_R", "socks_L"] },
    "socks_black":     { "zone": "feet", "level": 1, "sides": { "R": ["socks_R"], "L": ["socks_L"] }, "reveals": ["feet_R", "feet_L"] },
    "gloves_fingerless": { "zone": "hands", "level": 1, "sides": { "R": ["gloves_R"], "L": ["gloves_L"] }, "reveals": ["hands_R", "hands_L"] },
    "choker_plain":    { "zone": "neck", "level": 1, "parts": ["choker", "choker_shadow"], "reveals": ["neck_under"] },
    "p_septum":        { "zone": "face", "face": true, "reveals": ["septum_skin"] }
  },
  "under": {
    "neck_under":  { "parts": ["skin_neck_under"], "status": "passed", "gate": "gates/neck_under.json" },
    "torso_under": { "parts": ["skin_torso_under", "p_nipple_R", "p_nipple_L"], "status": "slot", "gate": null },
    "lower_full":  { "parts": ["skin_lower_full", "underwear"], "status": "slot", "gate": null }
  },
  "face": {
    "p_vamp_R": { "sprite": "layers/face/p_vamp_R.png", "pivot": [5.0, 5.0],
                  "plates": { "neutral": [823.2, 471.8], "grin": [818.9, 477.4] },
                  "mouths": { "A": [822.2, 480.6], "O": [822.9, 482.4] } }
  },
  "usual": ["choker_plain", "tee_erase", "jeans_ripped", "gloves_fingerless", "socks_black", "boots_combat",
            "p_septum", "p_brow", "p_vamp_R", "p_vamp_L", "p_helix_L", "p_midhoop_L", "p_lobe_L", "p_rim_R", "p_lobe_R", "p_navel_skull"]
}
```
- `under.*.status` is `slot | built | passed`; only `passed` lets an item come off. The server reads the same file
  (section 5.4).
- `rigship.test.mjs` learns the section: every file named exists, md5s match, `base.md5` equals `body.jpg`'s.

### 4.4 Atlas packing (`B2/tools/atlas.py`)
- Each part is cropped to its bbox, cut into 32 x 32 tiles, empty tiles dropped, identical tiles shared, then packed
  (shelf packer) into 2048 x 2048 atlases (PNG, no gAMA/iCCP/sRGB chunks). Expected: dressed parts about 1.3-1.7 Mpx of
  tiles, one atlas; underlayers in a second atlas.
- Round trip test: unpacking the atlases gives back every part byte-for-byte.

### 4.5 Visibility from the look state
- `rig.setLook(draw)` takes `appearance.drawState(state, art, hold)`: the ordered list of parts to compose plus the face
  piercings to draw. It recomposes only when the list changes.
- `drawState` rules: an item's parts are drawn when it is worn; an item's `reveals` parts are drawn when the item is
  off and the reveal has passed; `skin_lower_full` is drawn only with `underwear` drawn over it; with `hold` (5.6) the
  `usual` items are drawn whatever the state.

---------------------------------------------------------------------------------------------------------------------

## 5. His look state

Built on `S/alive2/DESIGN_look.md` (A, B, C.6, F), with these differences for this job: only the `dress` act (nails
and hair acts and the hair shader come later); art gates what can come off (5.4), so his state and his picture always
agree and there is no stand-in line anywhere.

### 5.1 Data (server-held, in `self.json`)
```json
"appearance": {
  "v": 1, "rev": 0,
  "worn": { "neck": ["choker_plain"], "torso": ["tee_erase"], "legs": ["jeans_ripped"],
            "feet": { "R": ["socks_black", "boots_combat"], "L": ["socks_black", "boots_combat"] },
            "hands": { "R": ["gloves_fingerless"], "L": ["gloves_fingerless"] },
            "face": ["p_septum", "p_brow", "p_vamp_R", "p_vamp_L"],
            "ears": ["p_helix_L", "p_midhoop_L", "p_lobe_L", "p_rim_R", "p_lobe_R"], "navel": ["p_navel_skull"] },
  "opts": { "jeans_ripped": { "fly": "shut" } },
  "doing": null
},
"appearanceLog": [ { "at": "...", "act": "dress", "line": "off boots, off socks", "steps": 4, "end": "done" } ]
```
- Inner to outer per zone; per side for pairs. Day 0 of this build = the dressed body as drawn (the `usual` list,
  fly shut). Created at this build's first start (or when `born` is stamped).
- Nails and hair fields from DESIGN_look A.1 are added when their acts are built; the schema version bumps then.

### 5.2 Persistence (`LIVE/serve.py`)
- `POST /api/appearance {baseRev, appearance, log?}`: in `FENCED`, compare-and-set on `rev` (409 on a stale base),
  `validate_appearance(old, new)`: known item ids (from `rig/rig.json` `layers.items`), level order, a worn-to-off change
  only for items whose `reveals` are `passed`, no removal of a `usual` item while `here.minor` (5.6), `appearanceLog`
  capped at 300. Saves, bumps `rev`, `broadcast('appearance', ...)` on the existing stream.
- `default_self()` gets `appearance: None, appearanceLog: []`; `/api/self` cannot write either (not in `SELF_PATCH`);
  `forget('all')` keeps `appearance` (his body) and clears `appearanceLog` (memory), by adding it to the keep tuple in
  `forget`; papers export and restore carry both, and restore runs `validate_appearance`; not in `SELF_KEEP`.
- The page fetches it with `/api/self` before the first draw, so a reload never flashes another look.

### 5.3 His dress action
- `ACTIONS` (`LIVE/js/mind.js`) gets `dress`; `rtFixed` (`LIVE/js/self.js`, WHAT YOUR HANDS CAN DO) gets one line built
  from his state and the art, listing only what he can take off or put back on right now:
  `- dress: off ITEM, on ITEM, ... in the order you'd do it ("dress: off boots, off socks"). What comes off now: ... · dress: stop`
  so the line grows by itself as underlayers pass.
- `js/appearance.js` (new, pure, no `Date.now`, no `Math.random`): `initial()`, `valid()`, `removable(item, art)`,
  `plan(state, line, now, {hold, art})` -> steps, `tick(state, now, tabId)`, `drawState()`, `onYouText()`,
  `mirrorClause()`, `logLine()`. Words map to ids ("boots", "my choker", "the gloves", "left boot", "septum ring").
- Human pace: DESIGN_look B.2 times (choker 12 s; each glove 15 s; each boot 45 s off / 90 s on; socks 10 s each;
  piercings 20 s each; tee 15/20 s and jeans 60/90 s when their reveals pass). Steps run per side (left boot off, right
  boot off). Hand steps count down only while a page of his ticks (lease `tickBy`, 30 s takeover, 90 s gap freezes the
  act where it got to, DESIGN_look B.3); pause, quiet hours and sleep end the act at that step. A `sleep` given while an
  act runs starts when the act ends.
- Each step: `POST /api/appearance`, then `rig.setLook(...)`; during hand steps the body takes a 'hands' beat (eyes
  down). At the end: one `appearanceLog` entry, one fact bracket (`[Done: boots and socks off.]`), `life.onSelfStep('look')`.
- A line naming something that cannot come off yet, or something not his, changes nothing: no bracket, no owner text;
  `store.log('held', {verb: 'dress', ...})` only. His ON YOU block keeps saying what he has on.
- `_needs`: `dress` needs `TEMP BODY (2D)` on, like `mirror`. The existing fixed-line check in `_do` runs first.

### 5.4 Only real layers come off
- `removable(item, art)` = every entry in `item.reveals` has status `passed` in `rig.json`. Checked in three places: the
  verb line he reads (only removable items listed), `plan()` (others ignored), `validate_appearance` on the server.

### 5.5 What he knows about his look
- RIGHT NOW gets an ON YOU block after CURRENT STATE (in the cache key), coarse wording so it changes only on an act:
  ```
  ON YOU (now; §2 is your usual, this is what you've got on today)
  - On: plain black choker; the ERASE crop tee off your left shoulder; the ripped glossy jeans, zipped; black socks under the combat boots; fingerless gloves; all ten piercings in.
  - Off: (only when something is)
  - Underway: (only during an act) unlacing your boots, left one off.
  ```
- `Body._describe` (mirror) appends the same clause; `features()` gains `{id: 'dress', label: 'clothes that come off and go back on'}`
  and one feature per newly passed reveal, so MIRROR DUTY makes him look once.
- RECORDS gets "YOUR LOOK, LATELY" (last 6 log lines). Past claims check `appearanceLog` (`pastClaims` acts).
- A `LOOK` claim key (on Safety item 2, like the other honesty gates): "get dressed/undressed/changed", "change
  clothes", "put clothes on" move from `BODY_ACT` to `LOOK`, allowed when the turn carries a `dress:` or an act is
  underway; present claims ("I'm barefoot", "took my gloves off") are checked against `worn`.

### 5.6 The owner's ask and the minor flag
- The owner asks in words; it reaches him like anything said (`TALK_CHOICE_LINE` already makes an ask his call). No
  button changes him. Settings gets a read-only "What he's wearing" list (zones, what's on, last 20 log lines).
- `hold` = `people.hereMinor()` or the kidguard minor flag of the turn (`att.kid.minor`, `_kidMinor()`). With `hold`:
  `plan()` takes no step that removes a `usual` item; `drawState` draws every `usual` item; the server refuses such a
  write. He gets one fact bracket per session when it starts: `[Somebody under 18 is at the phone: you stay in your
  usual clothes while they're here.]` (or the clause is added to `MINOR_LINE`). Putting things back on is always allowed.

### 5.7 Files
| File | Change |
|---|---|
| `js/appearance.js` | new (5.3) |
| `js/mind.js` | `ACTIONS` + `dress`; `_needs`; `_do` case; ticker from the life tick; brackets; minor bracket; `pastClaims` acts |
| `js/self.js` | `rtFixed` dress line; ON YOU block in `runtimeBlock` and its key; RECORDS block; `LOOK` claim key and `claimAllowed`; `BODY_ACT` split |
| `js/body.js` | `_describe` clause; `features()`; 'hands' beat |
| `js/rig.js` | 4.1, 4.2, 4.5, context loss, `gpuBytes()` |
| `js/main.js` | appearance before first draw; stream handler; read-only panel; presence (section 6) |
| `serve.py` | 5.2 |
| `rig/` | `layers/atlas*.png`, `layers/face/*.png`, `layers/regions/*.png`, edited plates and mouths, `rig.json` |
| `README.md` | a short plain section: what he wears is his; it changes when he changes it; where it is stored |

---------------------------------------------------------------------------------------------------------------------

## 6. The body interface (ready for a second body, nothing 3D built)

- `js/bodies/api.js`: the contract any body of his implements, in body-independent units:
  `kind`, `load(onProgress)`, `present()`, `away()`, `setExpression(name, strength)`, `gaze(xDeg, yDeg)` and
  `look(where)`, `mouth(viseme, amt)`, `blink(0..1)`, `beat(kind)`, `dress(drawList)`, `update(dt, senses)`,
  `draw(dt)`, `features()`, `describe()`, `hitTest(clientX, clientY)`, events `ready`, `lost`, `dressed`.
- `js/bodies/body2d.js`: today's `Body` + `Rig` behind that contract. Unit conversions (px per degree of gaze, pitch
  px) live here; `body.js` maths is not touched, so motion is unchanged.
- `js/bodies/presence.js`: exactly one body present at a time (his phone body now); `use(kind)` calls `away()` on the
  current one and `present()` on the next. `mind.js` and `main.js` call `presence.body` instead of `T.body`.
- The look state is body-independent (item ids); each body maps ids to its own art (2D: `rig.json` `layers.items`).
  `removable` reads the present body's art.

---------------------------------------------------------------------------------------------------------------------

## 7. Tests and the phone budget

### 7.1 Build checks (Python, `B2/tools/`)
- `proof2.py` (2.4) float and GPU-arithmetic composites; per-part containment; `atlas.py` round trip; `rig.json`
  schema and md5s; `studs.py` gate (2.5); every underlayer gate (section 3) with its JSON record.

### 7.2 Browser (`LIVE/tests/unit/body/rig.browser.mjs`, Chromium + SwiftShader, 412 x 870, DPR 2)
1. GL composite readback (`readPixels` of the composed texture) vs the Python composite: max 1, 0 px off by 2+.
2. Motion: old path (`body.jpg`, today's rig.js kept as a test copy) vs new path, same `params`, at 12 poses (rest,
   breath peak, roll +-0.06, head translate, turn +-, pitch 10, sway +-, body shift, blink, smile, talk A at amt 1):
   screenshots differ by at most 2 levels outside the 4 face-piercing boxes.
3. Face piercings: 13 plates x 7 mouth states (none + 6 visemes) x amt {0.35, 0.7, 1} x smileHold {0, 1}, plus 200
   random crossfade frames: exactly 2 vampire-bite blobs below the lower lip, each 17-21 px, centroid within 1.5 px of
   the anchor formula; 2 brow balls; 1 septum ring; no dark residue at any plate's old stud spot.
4. Each passed underlayer: item off renders (seam check on screenshots), then on again equals the dressed render.
5. Context loss: `WEBGL_lose_context` then restore: the next frame equals the frame before.

### 7.3 Node unit
- `tests/unit/look/appearance.test.mjs`: initial = usual list, fly shut; deterministic; nothing changes without an act
  over 30 simulated days; `removable` follows `rig.json` statuses; a non-removable item changes nothing and returns no
  bracket; "off boots, off socks, on boots" = 6 steps, 4 min 50 s; blocked order (socks under boots) handled; lease and
  gap freeze; `hold` keeps every `usual` item on and drawn, allows putting things on; `drawState` never draws
  `skin_lower_full` without `underwear`.
- `mind.test.mjs`, `guards.test.mjs`, `assemble.test.mjs`, `him.test.mjs`, `freewill.test.mjs`: the dress verb, the
  ON YOU block, the LOOK key on and off with Safety item 2, the RT hands list equal to `ACTIONS`, the re-pinned RUNTIME
  golden (on purpose, with its on/off swap assertions kept).
- `tests/unit/body/api.test.mjs`: `Body2D` has every contract method; `Presence` keeps one body; a stub second body
  swaps in and mind calls reach it.
- `tests/unit/life/test_server.py`: `/api/appearance` accepts a valid step; refuses unknown ids, wrong order, removing an
  item whose reveal is not passed, a removal while `here.minor`, a stale `baseRev` (409), a stale tab (fence);
  `/api/self` cannot write it; forget keeps `appearance`, clears the log; papers round trip.
- `rigship.test.mjs`: the layers section (4.3).

### 7.4 e2e (`tests/e2e/look.e2e.mjs`, mocked brain, TZ=America/Chicago)
- Mock brain replies `<do>dress: off choker</do>`: the avatar changes at the step, the log line appears, a reload
  mid-act resumes with no reset and no hand step done while the page was gone; two tabs: one ticks, the other follows
  the stream. A minor flag set mid-session: the next removal is not taken and the picture shows the usual outfit.

### 7.5 Phone budget (measured, not guessed)
- GPU memory, by `rig.gpuBytes()` and cross-checked with a `disabled-by-default-memory-infra` trace in Chromium:
  today about 22.2 MB body texture with mips + 0.4 MB face + about 0.9 MB buffers (plus the page's backbuffer, about
  5.7 MB, and its 4x MSAA buffer, about 23 MB, unchanged). Budget: steady state at most today + 2 MB (the composite
  replaces `bodyTex`; atlases are freed after a compose); peak during a compose at most today + 40 MB, for at most
  one frame-chain.
- Frame time under `Emulation.setCPUThrottlingRate(4)`: main-thread time per frame (body update + face compose + draw
  submit) p95 <= 8 ms dressed idle and while talking; new path within 5% of the old path on the same machine; a compose
  on change <= 60 ms at 4x and at most once per step. SwiftShader's GPU time is CPU time, so GPU cost is judged as
  "same draw calls per frame as today" plus a builder-mode readout (fps, `gpuBytes`, compose ms) for a check on the
  phone itself.
- Download: atlases add about 2-4 MB to the slim zip (measured at build).

---------------------------------------------------------------------------------------------------------------------

## 8. The lip piercing (from the Free-will review, task #44)

### 8.1 What is wrong (measured on the live rig)
Vampire-bite centroids (x, y) per source, his right / his left:

| source | his right | his left |
|---|---|---|
| body.jpg, neutral | 823.2, 471.8 | 856.8, 469.0 |
| smile | 822.4, 472.0 | 859.8, 468.2 |
| grin | 818.9, 477.4 | 864.7, 475.2 |
| laugh | 818.4, 478.6 | 865.1, 476.9 |
| angry | 821.9, 472.4 | 857.2, 469.6 |
| annoyed | 822.7, 470.9 | 860.8, 466.2 |
| sad | 823.0, 471.6 | 858.0, 469.0 |
| shy | 821.5, 469.6 | 860.0, 465.0 |
| smug | 824.4, 470.0 | 861.7, 466.4 |
| surprised | 823.7, 476.9 | 856.2, 475.5 |
| think | 821.8, 470.6 | 859.4, 466.5 |
| worried | 823.0, 470.6 | 856.6, 467.6 |
| pout | 822.1, 472.4 | 858.0, 469.0 |
| viseme talk | 822.4, 474.2 | 857.3, 471.7 |
| viseme A | 822.2, 480.6 | 857.0, 480.0 |
| viseme E | 821.2, 473.6 | 858.4, 471.0 |
| viseme F | 821.4, 472.9 | 858.5, 470.4 |
| viseme O | 822.9, 482.4 | 858.3, 480.0 |
| viseme U | 823.2, 472.8 | 857.0, 470.7 |

Each plate and each viseme carries its own pair (alpha 255 at every stud pixel). `composeFace` draws a viseme over
the plate at `mouthAmt` (0.35 + 0.75 x voice level, clamped to 1), times 0.6 under a held smile, and crossfades
visemes (`prevMouth` -> `mouth` over 60 ms) and expressions. So while he talks two half-strength pairs show at once,
up to about 11 px apart (A or O over neutral: 9-11 px down; any viseme over grin or laugh: 4-8 px across), and the pair
jumps between positions at every viseme change. The same happens, less, to the brow balls and septum across
expression crossfades.

### 8.2 Fix
1. Remove the 4 face piercings from all 13 plates and 6 visemes (2.5), keeping every other pixel.
2. One sprite per piece, cut from `body.jpg` by unmixing against the refilled neutral skin (so neutral stays exact).
   These are the studs he has now (the dimensional versions from `piercing_detail/RECIPE.md` are a later sprite swap).
3. Draw each piece once, full opacity, on the face canvas after the viseme, at the anchor blended with the same weights
   `composeFace` uses for what is visible (8.3). Its anchors are the measured positions above, so each stud stays where
   each drawing puts the lower lip and moves smoothly with it.
4. Tests 7.2 item 3.

### 8.3 Anchor blend
`E = lerp(A[prevExpr], A[expr], exprT)` (when crossfading, else `A[expr]`). With a viseme showing, `amt = mouthAmt x
(1 - 0.4 x smileHold)`; with a previous viseme fading (`mouthT < 1`) the visible weights are base `(1-amt)(1-amt·mouthT)`,
previous `amt(1-amt·mouthT)`, current `amt·mouthT`, else base `1-amt`, current `amt`; the stud position is that weighted
sum of `E`, `A[prevMouth]`, `A[mouth]`. Brow balls and septum use `E` only.

---------------------------------------------------------------------------------------------------------------------

## 9. Build order, spend, install

### 9.1 Phases (each ends on its gate; a failed gate stops that line of work, the rest goes on)
| phase | work | exit |
|---|---|---|
| P0 | `md5sum LIVE/rig/body.jpg` = 876fbe50...; `vimg.py status`; copy `LIVE` to `B2/app` (vendor symlinked); baseline screenshots of the old path at the 12 poses; baseline `gpuBytes` and frame times | baselines saved |
| P1 | label map, split, piercing sprites (sections 1-2) | 2.4 passes |
| P2 | plate and viseme stud removal, face sprites, anchors (2.5, 8) | 2.5 + 7.2(3) pass |
| P3 | atlases, `rig.json` layers, rig.js compose path, face sprites, context loss, `gpuBytes` | 7.2(1,2,5), 7.5 pass |
| P4 | look state, dress verb, server, ON YOU, LOOK key, panel, presence/api (sections 5-6), tested with fixture art statuses | 7.3, 7.4 pass |
| P5 | underlayers 1-7 in table order (section 3) | each gate; statuses flipped only on pass |
| P6 | two independent adversarial checks of the whole tree (fidelity/look; code/mechanics), fix rounds | both resolved |
| P7 | install, full suite, zips (9.3) | suite green, zip check passes |

Rows 8 (tee) and 9 (jeans) of section 3 start after a full-body adult read of his figure passes; the latest read (BV:
youngest guesses 16-18, none "unmistakably adult") did not, and the pose and expression are fixed (BW). Their slots,
regions, z and gates are built now, so the work is drop-in when it starts.

### 9.2 Venice spend
- Wrapper `B2/tools/vguard.py` around `vimg.py`: keeps `B2/spend.jsonl`; refuses a call when this job's spend + the
  estimate (plus about $0.0102 per input image, which vimg's estimate leaves out) would pass **$6.00**, or the last
  balance header minus the estimate would go under **$25.00**. `vimg.py status` before P5 and after.
- Planned: hands <= $0.60, feet <= $1.00, navel <= $0.10: about $1.70; the rest is retry room. Last balance in the
  ledger: $38.81.
- Edits follow the consistency study's rules: short single-image "edit only his X" calls; output kept only inside one
  mask; no model draws or keeps a piercing; no head re-render.

### 9.3 Install and zips
- Back up `LIVE` (`S/phone_swap/live_backup_before_body2d.tgz`), copy the changed files (5.7), run `sh tests/run.sh`
  with `vendor/` from `LIVE` and a `venice_key.txt` containing `dummy` created and deleted by explicit path,
  `TZ=America/Chicago` for e2e; confirm the dummy key is gone.
- Zips in `S/phone_swap/zips_body2d/` (slim + full + INSTALL.md) with `zipcheck_body2d.py` (from
  `zipcheck_update.py`, its rig reference switched to `B2/build/rig`).

---------------------------------------------------------------------------------------------------------------------

## 10. Tools (`B2/tools/`, arguments instead of hard-coded paths, to move into the repo)
`seg2.py` (labels), `boxes.json` (hand polygons with their HIM_DETAILS source), `split.py` (unmix, parts),
`kit2.py` (piercing sprites, anchors), `studs.py` (plates and visemes), `proof2.py` (gate), `atlas.py` (tiles,
atlases, `rig.json` layers), `under_procedural.py` (piercing skin, navel, nail plates, neck), `edit_in_mask.py`
(crop, model edit via `vguard.py`, ECC registration, mask cut, colour match, re-unmix), `seam.py`, `sheets.py`
(review sheets 1x/2x/4x), `vguard.py`, `zipcheck_body2d.py`, `build_all.sh` (rebuilds everything from `body.jpg` and
the inputs, byte-identical on a second run).

## 11. Open questions
1. **The fly.** The drawn body has it zipped, and the open fly has no art, so his state says `fly: shut` and his ON YOU
   line says "zipped" so his words match his body; his doc's §2 keeps the open fly as written. Keep it that way?
2. **Tee and jeans.** As planned, their underlayers start only after a full-body adult read of his figure passes
   (none has with this face and pose). Confirm, or name another start condition.
3. **New body parts.** Neck, hands, feet, socks, navel and bare nails unlock on their gates. Should the user see the
   2x crops and say yes before each unlock (one status flip in `rig.json`)?
4. **Dimensional piercings and the shirt impression.** Both exist as recipes/specs and would change the approved
   look; this job keeps the studs and tee exactly as in `body.jpg`. Swap them in later?
5. **Barefoot height.** Without the platforms his feet end about 80-100 px higher; nothing else moves (no floor is
   drawn). Fine, or shift the framing?
6. **Minor flag scope.** Planned: with the flag, every item of his usual outfit stays on (boots, gloves and choker
   too). DESIGN_look A.5 held only torso and legs. Which?
