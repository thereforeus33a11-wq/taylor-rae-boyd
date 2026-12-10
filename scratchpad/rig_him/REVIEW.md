# Rig review (his rig, rig_him/rig/)

## Review 1 (2026-12-08): independent check of rig/, preview/ and apptest/shots/

**Verdict: not ready. 3 must-fix items. Everything else passes or is a polish item.**
Reads as an adult: **clearly adult** on every plate.

### How I checked
- I did not trust the builders' notes or previews. I wrote my own compositor. It re-implements `live/js/rig.js`
  `composeFace` (plate, eye overlay, irises clipped by `_open`, blink alpha, mouth sprite at `mouth_box`, `hair_front`
  on top). I composited it over `body.jpg` and compared that with the canon `venice_help/him/him_front_Apose.png`,
  zoomed 2x to 6x and at phone scale. Phone scale is about 1.87 device px per image px for the `face` view and about
  1.06 for `bust`, measured from the app's own VIEWS on an 824 x 1740 screen.
- Helper files are outside rig_him: the compositor is in `scratchpad/rig_him_review_tools/comp.py` and the crops are
  in `scratchpad/rig_him_review_tmp/`. I made no Venice calls. The only file I wrote in rig_him is this one.
- I also read the builders' real-browser shots in `apptest/shots/`.

### MUST FIX (looks wrong on the phone)
1. **The background does not match the GL clear colour, so a band shows above the picture in every framing.**
   - `rig.js` clears to rgb(201,201,204). The old body.jpg background was rgb(201,201,200), so the area outside the
     picture was invisible.
   - His body.jpg keeps the canon grey: about rgb(177,175,173) at the top and rgb(193,190,188) at the bottom.
   - The app's VIEWS reach above y=0, so the default `bust` view shows a flat lighter band over the top ~16% of the
     screen with a hard edge (`apptest/shots/live_bust_idle.png`, `live_face.png`). The `full` view shows bands at
     the top and bottom and a 32 px strip at the right, because VIEWS.full is still 1696 x 2528.
   - The head weight R is 255 along the top row from x 568 to 1108, so the top edge moves with the head. When he
     rolls or turns, the band edge steps and tilts (`exact_deform_a.png`, `exact_deform_b.png`).
   - Fix, rig side (preferred, nothing in /home/user changes): flatten **only the background** of body.jpg (outside
     the figure mask, e.g. `masks/figure.png`) to rgb(201,201,204). The figure stays pixel-identical. Then check that
     `hair_front.png` and the plate edges have no dark grey halo over the new background.
   - Fix, app side: give rig.json a `bg` colour, have rig.js clear to it, and fix VIEWS for 1664 x 2496.
     The gradient makes a single clear colour imperfect at the bottom.
2. **closed_grin.png has a black blob on his left eyelid.** It is image-right, at about (912-925, 352-362), at the
   outer crease beside the liner wing. It shows on every blink during a grin, and at face scale it is a clear black
   blotch (`rig_him_review_tmp/blink_zoom.png`, `phone_scale.png`). Paint it out to the lid shadow colours.
3. **Dark pieces of the old iris rim stay under the iris on upward glances** in **smile** (his left eye), **sad**
   (both eyes), **smug** (both eyes) and **pout** (his left eye).
   - They sit at the bottom of the eye opening, about y 388-392 under his right eye and y 372-376 under his left.
   - They are just outside the `_open` mask, so the iris never covers them. At rest they merge with the iris rim.
   - At gaze y -2.4 to -2.8 (body.js `aside` up and `up`) they show as a small dark dash in the white of the eye.
     It is plain at face scale (`gaze_up_lids.png`, `phone_scale.png` smug).
   - Fix: repaint those few pixels as sclera or lid line and grow the `_open` mask over them.

### Checks that pass
- **Format:** PASS.
  - `"subject": "taylor-him"`. Every file rig.js builds from the keys exists (55 files).
  - Plates are 256x288, the same as plate_box. Mouths are 121x75, the same as mouth_box. Irises are 84x84.
    weights.png is 416x624 at scale 4. body.jpg is 1664x2496.
  - All 13 body.js FACES are plates. `closed` lacks neutral (eye_closed is used) and laugh (laugh never blinks), as
    the code expects. regions has every key body.js reads.
  - The builders' browser load: 55/55 rig requests OK, no page errors.
- **Identity** (13 plates, half/wide/closed eye states, 11 closed plates, 6 mouths): everything below is right.
  - Black fringe over **his right** eye (image-left). Crimson lock above **his left** temple. The long strand.
  - **2 moles under his left eye only**. Dense freckles on the nose and cheeks. Strong blush.
  - Silver septum ring. **2 black vampire bites**, on every plate and every mouth sprite, following the lower lip.
  - **Black vertical barbell in his left brow**, 2 balls, moving with the brow.
  - Ear hoops and studs unchanged.
  - Plum-violet irises with a dark upper half and a magenta crescent. The catchlight is only in his right pupil
    (iris_L), as in the canon.
  - Neutral at rest matches the canon eye for eye (`canon_vs_rest.png`). Brows are dark and low, angled to the nose.
- **Adult reading:** every expression reads as a grown man. Nothing chibi, no tears, and the jaw never changes.
  - The softest are `surprised` and `eye_wide` (round doe eyes; surprised also has a small "o" mouth). They still
    read adult with the liner, piercings and canon jaw. If anything is toned down, narrow those two a little.
- **Registration:** PASS.
  - Against neutral, differences stay on the brows, eyes, mouth, vampire bites and the under-eye moles. The hair,
    nose, septum ring, jaw line and ears do not move.
  - Every plate has the same alpha matte: 0 on the plate border and 255 under every eye opening, so there is no
    rectangle seam and no canon iris shows through.
  - On the plate edge band the composite matches the canon to JPEG noise (mean 2.4).
- **Irises:** they stay inside the openings at every gaze body.js produces (x +-5.5, y -2.8 to +3.8). They are hidden
  under the fringe strands, and hair_front is drawn on top. shy and think rest off-centre on purpose.
- **Mouth sprites:** they blend with no visible edge (alpha is 0 on the sprite border) and fully cover the expression
  mouth, including grin and laugh.
  - The shapes suit lip sync: talk (slightly open), A (open jaw, studs drop with the lip), E (wide, teeth),
    F (teeth on lower lip), O (round), U (pucker). Neutral is the closed or M shape.
- **Body:** PASS.
  - body.jpg differs from the canon only in x 659-1005, y 1011-1239 (the fly). Elsewhere it is JPEG-identical
    (mean 2.9, about quality 90, no visible artefacts).
  - The fly is closed cleanly: waistband with a centre brass button, a J-stitch placket, the seam over the crotch.
    No skin or hair shows in the V. Fully clothed. All 7 navel moles are still visible.
- **Touch regions:** on the right parts (`regions.png`, using body.js `regionAt` order).
  - navel is on the skull barbell, stomach is the bare midriff, and chest covers the choker, shirt and upper chest.
  - The arm lines follow both arms and the hand boxes cover both gloved hands.
  - hair covers the hair, hips the jeans hips, and leg runs from the thighs to the boots.
- **Weights:** the channels are sensible. R covers the head plus the background around it, G the chest, B the long
  strand and A the face. The deform shots show no tearing on the figure.

### NICE TO FIX
- Blurred brow fragments sit in the triangular gap under the fringe (his right brow) in angry, surprised, pout,
  annoyed, sad and worried. Angry also has a small ghost brow stub. At face scale they read as soft dark smudges
  (`rbrow_zoom.png`).
- Small blink-plate faults:
  - closed_sad: the lower ball of the brow barbell is doubled (3 balls during a blink).
  - closed_angry: his left brow's inner end fades out during the blink.
  - closed_surprised and closed_worried: faint ghost lid creases.
- The top edge of the iris is a dashed or stair-stepped light line against the upper liner on surprised, worried,
  eye_wide and (faintly) neutral. Feather the `_open` top edge or tuck it under the liner by 1 px.
- iris_R (his left eye) has a small curled light hook at the upper left of the pupil and a dark vertical band inside
  its left rim. Both irises have a faint horizontal seam across the middle. These are minor at phone scale. The canon
  has no distinct catchlight in his left pupil.
- Waistband ends: pink skin shows through the new band at both hips, at about (672-680, 1030-1045) and
  (995-1003, 1030-1050). The lapel-rim remnants are faint. Barely visible at bust scale.
- grin and closed_grin show mildly pointed canines. This is invented, since the canon never shows teeth. It is the
  user's call.
- App side (for the job editing live/, nothing for the rig):
  - VIEWS.face should be about [618,180,440,420] for him.
  - VIEWS.full should be [0,0,1664,2496].
  - `PITCH.center` should be about [837,367].
  - The shader breath centre `cc` should be about (845,700).
  - body.js FACE text says the laugh has "eyes squeezed shut", but his laugh eyes are open, narrowed, and never blink.
  - Unit tests will fail once this rig.json is installed: `tests/unit/body/body.test.mjs` (the test at line 58 asserts
    rig.json regions == the old DEFAULT_REGIONS and plate_box == the old face box) and
    `tests/unit/body/rig.browser.mjs` (asserts the old navel/stomach). They need his values. This does not affect
    the phone.

## Review 2 (2026-12-08): re-check after the repair

**Verdict: PASS. No must-fix items left.** All 3 must-fix items from Review 1 are fixed, and nothing regressed.
Reads as an adult: **clearly adult** on every plate (the art is unchanged since Review 1).

### How I checked
- I did not rely on the repair notes. I diffed every file in `rig/` against `repair/prev_rig/`, re-ran my own compositor
  (`scratchpad/rig_him_review_tools/comp.py`, a re-implementation of rig.js `composeFace`), zoomed 3x to 8x, and read the
  regenerated browser shots in `apptest/shots/`. My crops are in `scratchpad/rig_him_review_tmp/r2/`. No Venice calls.
  The only file I wrote in rig_him is this one.
- What changed since Review 1: body.jpg (background), hair_front.png (17 edge pixels with alpha), the bottom few pixels of
  the eye openings in smile, grin, laugh, sad, shy, smug, think and pout (plate + `_open`), and blink-overlay alpha around
  the lower brow-barbell ball and in closed_grin. neutral.png changed only in RGB where alpha is 0. rig.json content,
  mouths, irises and weights.png are identical.

### Review 1 must-fix items
1. **Background band: FIXED.**
   - Far background in body.jpg decodes as rgb(201,201,203) (3.2 M px), 1 level off the clear colour rgb(201,201,204) in
     blue only. That is not visible.
   - In the new browser shots, the top 8 rows of bust, face and full views (and the rolled/turned head shots) are exactly
     rgb(201,201,204), and the full view's bottom and right strips match too. No band and no hard edge are left
     (`r2/shots_small.png`, `r2/live_face_top.png`, `r2/deform_b_head.png`).
   - Edges: at 4x the boot, sole, glove, nail, hair-spike and strand-tip outlines look like the canon's, with the pale
     halo kept and no grey rim (`r2/edges_4x.png`). The outer 2 px of the hair line art are a little lighter, which
     cannot be seen at phone scale.
   - Figure pixels 4 or more px inside the mask match the previous body.jpg to JPEG noise (mean 0.15). The fly region is
     unchanged (mean 0.06) and still clothed and closed (`r2/fly_prev_new.png`).
   - No plate, blink overlay or hair_front pixel with alpha above 0 lies over background, so no old grey is baked into
     any layer. Neutral composite vs body.jpg: differences only inside the eye openings (my iris resampling); elsewhere
     it is JPEG noise. No seams.
2. **closed_grin black blob: FIXED.** The grin blink at 0.4, 0.7 and 1 shows a clean closed lid on his left eye, with no
   dark patch at the outer crease (`r2/blink_zoom6.png`, `r2/blinks_full_0.png`).
3. **Iris-rim leftovers: FIXED.** I composited all 13 plates plus eye_half and eye_wide at gaze (0,0), (0,-3.0/-3.2)
   and (+-4.6,-2.4), both eyes, at 4x and 7x. There is no dark dash in the white below a raised iris in smile, sad,
   smug, pout or any other plate (`r2/gazeup_0..3.png`, `r2/gz7_0..1.png`). The builders' `rimcheck_him.py` gives
   0 now and 49 on `repair/prev_rig`. I read it; it only reads files.

### Also fixed
- Brow barbell during blinks: every blink plate now shows exactly 2 balls (closed_sad had 3). A faint pink trace under
  the lower ball in the sad blink shows only at 6x.

### Re-checked, still passing
- **Format:** `"subject": "taylor-him"`. rig.js asks for 54 images plus rig.json, and every one exists at the right size
  (plates and hair_front 256x288, mouths 121x75, irises 84x84, weights 416x624, body 1664x2496). The browser load got
  55/55 rig requests with 200, ready, and 0 page errors.
  - The live `js/rig.js` and `js/body.js` have changed since the apptest copy: pronouns, `sneer`/`smirk` mapped to
    `smug`, snap off, and a `drawn` flag tied to RIG_SUBJECT `taylor-him`. They still read the same rig keys, so this rig
    loads there unchanged.
- **Identity:** every expression and eye state matches the canon. The fringe is over his right eye and the crimson lock
  above his left temple. There are 2 moles under his left eye, plus freckles and blush. The septum ring, the 2 black
  vampire bites, the black barbell in his left brow and the ear hoops are all there. The irises are plum-violet. The 6
  mouth sprites are unchanged (`r2/exprs_all.png`, `r2/mouths.png`).
- **Adult reading:** every frame reads as a grown man. Surprised and eye_wide are still the softest.
- **Touch regions** are unchanged and on the right parts.

### NICE TO FIX (none of these would look wrong on the phone)
- New observation, present before the repair too: during every blink, a small grey ghost of the open liner wing tip
  shows over the white strand beside his left eye, at about (952-962, 340-350), about 6x8 px (`r2/wingtip.png`). It is
  barely noticeable in a 150 ms blink.
- Still open from Review 1:
  - brow smudges in the fringe gap over his right brow (angry, surprised, pout, annoyed, sad, worried);
  - closed_angry inner-brow fade, and ghost creases in closed_surprised and closed_worried;
  - the dashed light top edge of the iris (surprised, worried, eye_wide);
  - iris_R's light hook and the seams in both irises, plus a dark vertical band that shows in eye_wide;
  - pink showing through both waistband ends;
  - pointed canines in grin and closed_grin (the user's call).
- App side, for the job editing live/ (not the rig):
  - VIEWS.face about [618,180,440,420] (the face is off-centre in `live_face.png`);
  - VIEWS.full [0,0,1664,2496]. With the matching background this is now cosmetic only;
  - PITCH.center about [837,367] (live still has [815,300]);
  - breath centre about (845,700);
  - the laugh text "eyes squeezed shut" (still in live body.js);
  - the two unit tests that assert the old regions and plate_box.

## Fix 3 (2026-12-08): vampire bites on every face

The user's name for his lip piercing is **vampire bites** (older notes said "snake bites"): 2 black glossy ball studs
just under the lower lip, one just inside each mouth corner, mirrored; his left (image-right) stud has the brighter glint.

- Audit: all 13 face plates at rest, all 6 mouth sprites over every face at full strength (78), all 11 blink plates and
  the 3 eye states over their face. Blink and eye plates have alpha 0 over the mouth, so their studs come from the face.
  Sheets: `scratchpad/freewill/rig_studs/before.png` and `after.png`; tools in `freewill/rig_studs/tools/`.
- One miss, and Reviews 1 and 2 above missed it: **`plates/smug.png` had no stud on his right (image-left)**, so the smug
  face and its blink showed one stud. Fixed: the stud is copied from `plates/smile.png` (the same lip corner shape)
  and moved by (+2, -2) px to plate (104.4, 246.0): about 8 px under smug's lower lip, mirroring his left stud as in
  smile. 109 RGB pixels changed, alpha unchanged, same size and mode. The original is in `freewill/rig_studs/orig/`.
  `rig/` here and `taylor/live/rig/` are byte-identical again.
- Every other face and mouth sprite already had both studs under the lower lip. In the jaw-open sprites (A, O) the
  studs drop with the lip.
- Not plate art: while he talks, rig.js draws the mouth sprite at 35-100% strength over the face. At partial strength
  the face's studs and the sprite's studs both show faintly (4 half-strength studs for a moment). Fixing that needs a
  rig.js change: for example, draw the studs as their own layer, or draw the sprite at full strength in small discs
  around both stud pairs.
