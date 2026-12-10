# His rig: repair after review 1

This step fixed the 3 must-fix items from `rig_him/REVIEW.md` (Review 1) and rebuilt `rig_him/rig/` and the previews.
Subject: Taylor Rae Boyd, 22, a femboy man (he/him). Source of truth: `venice_help/him/him_front_Apose.png`. I read
`HIM_DETAILS.md` in full first. No superseded images and no old (female) rig art were used. The identity details on the
"Never drift" list (fringe over his right eye, crimson lock over his left temple, plum-violet eyes, 2 moles under his
left eye, freckles, blush, septum ring, 2 black vampire bites, black barbell in his left brow, ear piercings, closed pout
at rest) are untouched: this step changed only background pixels, a few eye-opening pixels and blink-overlay alphas.

All paths below are relative to `scratchpad/rig_him/`.

## What was wrong and what I did

### 1. Background band (body.jpg grey did not match the GL clear colour)
- Cause: `rig.js` clears to `gl.clearColor(0.79, 0.79, 0.8)` = rgb(201,201,204). His body.jpg kept the canon grey (about
  rgb(178,175,174) at the top, 185,181,180 at the bottom), so every view that reaches outside the image showed a band.
- Fix, rig side only: new tool `tools/flatten_bg_him.py` writes `repair/body_flat.png`.
  - Background pixels 5+ px from the figure (`body/masks/figure.png`) are set to exactly rgb(201,201,204). The canon's
    mottle and its slight top-to-bottom gradient are gone.
  - In the edge band (up to 4 px outside and 3 px inside the mask) each pixel gets the colour shift
    (new bg - local old bg) instead, weighted by how much background it carries. Anti-aliased edge pixels and the
    canon's thin pale outline halo keep their look against the new background, so there is no grey rim.
  - Figure pixels 4+ px inside the mask are pixel-identical to `body/body.png` (report: 0 of 843,580 changed).
  - `build_rig_him.py` (hair_front, neutral plate source) and `post_rig_him.py` (body.jpg) now read
    `repair/body_flat.png`. `body/body.png` itself was not modified.
- Result in the real browser (`tools/bandcheck_him.py`, background-like pixels in the screenshots):
  - before: median 28-30 levels off the clear colour, row jumps of 17-35 levels at the band edge in every view;
  - after: median 1 level off in every view (bust, face, full, rolled/turned head). The remaining edge-column jumps
    are where the figure itself crosses those columns.
  - `repair/work/band_before_after.png` shows before/after for live bust, live face, live full and exact_deform_b.
- Edge check: `repair/work/flat_edges.png` (hair spike, ear hoop, arm, sleeve fray before/after) and
  `repair/work/app_face_edges.png` (browser face view): no grey halos on hair_front or the plate edges.

### 2. closed_grin "black blob" on his left eyelid
- Cause: it was not in the art. c_grin's dark outer lid crease (about x 922-932, y 352-355) passed the brow colour
  test, so the blink overlay's alpha had a hole cut there. On every grin blink the open grin eye (liner and sclera)
  showed through the hole as a black blotch. The c_grin art itself is clean (`repair/work/src_cmp.png`).
- Fix: in `build_rig_him.py`, `drop_in_eye()` drops "brow" pieces that lie mostly inside the hull of the eye openings
  (`EYE_HULL1`). Only closed_grin's overlay changed from this. `repair/work/after_grin_blink.png` shows the grin blink at
  0, 0.25, 0.5 and 1: a clean closed lid.

### 3. Dark iris-rim leftovers under the iris on upward glances
- Cause: where the old iris's dark bottom rim touched the lower lid, the colour masks left a shallow notch in the lower
  edge of the eye opening. Those rim pixels stayed in the plate outside `_open`, so a raised iris uncovered them as a
  dark dash in the white of the eye.
- Fix: `fix_bottom()` in `build_rig_him.py`, run after `fix_lid()` for every open-eye plate and eye state.
  - It bridges notches in the opening's lower edge with the smallest concave curve over the per-column bottoms, 1 px (2x)
    short of it so the lower lid line is never painted. It works only under the iris (disc r+6), never in the hair, at
    most 8 px (2x) deep.
  - `sclera_fill` then paints the added pixels with the sclera model, and the `_open` mask grows over them.
  - Pixels added (2x): smile R 51 / L 8, sad 35 / 22, smug 30 / 63, pout R 94, laugh 21 / 5, shy 13 / 5, think 12 / 7,
    grin 1 / 5. None for neutral, angry, annoyed, surprised, worried, eye_half and eye_wide.
- New check `tools/rimcheck_him.py` counts dark plate pixels inside the bridged lower edge but outside `_open`, which are
  the pixels a raised iris uncovers. Old rig: **49** (smile R 5, sad 1+7, smug 10+8, pout R 7, as the review said, plus
  laugh 1+6, shy 1+2, think 1). New rig: **0**.
- Visual: `repair/work/after_rim_R.png` and `after_rim_L.png` (gaze up and "aside up", both eyes) and
  `after_others.png`.

### Also fixed (nice-to-fix item, same code)
- **Brow barbell ball doubled during blinks** (closed_sad showed 3 balls). The balls' near-black cores read as liner,
  so they were not kept out of the blink overlays, and each closed variant drew its own lower ball beside the open
  plate's. `balls1()` now finds the 2 balls (round dark blobs of 4-8 px at x ~916-920) in both images of every overlay
  pair, and they get their own tight keep-out (ball plus halo, light feather; a wide soft edge reached the open sad
  eye's liner and left a soft dark trace). Every blink now shows exactly 2 balls (`repair/work/after_barbell3.png`).
  This changed the overlay alphas of closed_annoyed/grin/pout/sad/shy/smile/smug/think/worried and eye_closed/half/wide
  only around the lower ball (y 330-348).

## What did not change
- `rig.json` has the same content as before (checked as parsed JSON): subject `taylor-him`, plate_box [720,224,976,512], mouth_box
  [779,423,900,498], iris size/r/rest, every plate's iris centres, weights, regions.
- Same 55 rig files, same sizes. Mouths, iris sprites, weights.png and every expression plate except the few eye-bottom
  pixels listed above are pixel-identical to the previous rig (I diffed every file; the previous rig is kept in
  `repair/prev_rig/`).

## Rebuild order
```
cd scratchpad/rig_him
python3 -I tools/flatten_bg_him.py .                 # repair/body_flat.png (must run first)
python3 -I tools/build_rig_him.py . rig              # plates, eyes, closed, mouths, irises, hair_front, rig.json
python3 -I tools/post_rig_him.py . rig               # overlay alphas, _open RGBA, body.jpg, weights, regions
python3 -I tools/preview_rig_him.py rig preview .    # contact sheets, gaze check, neutral vs body
python3 -I tools/icons_him.py .
python3 -I tools/rimcheck_him.py rig                 # must print total 0
# app test: copy rig/ into apptest/live/rig, serve apptest/live with python3 -I -m http.server, then
node tools/apptest_him.mjs http://127.0.0.1:<port> apptest/shots
python3 -I tools/apptest_sheets.py apptest/shots preview
python3 -I tools/bandcheck_him.py apptest/shots
```
I built into `repair/stage/rig` first, diffed every file against `repair/prev_rig`, then copied it into `rig/`.

## Checks after the rebuild
- Gaze check (15 eye sources x 7 gazes): 0 iris pixels over non-sclera, 0 over hair (`preview/gaze_check.json`).
- Neutral at gaze (0,0) vs body.jpg: mean 0.028, the same as before.
- Rim check: 0 (was 49).
- App test (Playwright, scratch copy of the backup app in `apptest/live`, `python3 -I -m http.server` on 127.0.0.1):
  `rigtest.html` loads the rig through the app's own `js/rig.js` and `js/body.js`. Ready, subject `taylor-him`,
  55 rig files fetched with 200, 0 rig 404s, 0 page errors. The only console output is the SwiftShader "GPU stall due
  to ReadPixels" warnings from the screenshots. Touch regions resolve as before. The real `index.html` still stops at
  Wake with a 404 from `/api/boot`, because its `serve.py` was not run (as in the rig step).
- Previews and sheets regenerated: `preview/contact_*.png`, `preview/gaze_check.json`, `preview/neutral_vs_body.png`,
  `preview/apptest_live.png`, `preview/apptest_exact.png`. The old previews, screenshots and icons are in
  `repair/prev_preview/`, `repair/prev_shots/` and `repair/prev_icons/`.
- Icons rebuilt from the neutral plate. They now sit on the flat rgb(201,201,204) background, not the canon grey.
- Adult reading and clothing: unchanged art. He reads as a grown man in every live and exact shot, fully clothed
  (body.jpg keeps the closed fly).

## Venice calls
None. **0 calls, $0.** Last recorded balance per `vimg.py status`: $51.17 (its counters, 103 calls and about $4.90, cover
every job that used the tool).

## Uncertain or left open
- **JPEG decode is rgb(201,201,203), 1 level off in blue.** libjpeg's integer YCbCr decode cannot produce
  exactly (201,201,204) at 4:4:4 (I checked the reachable combinations; the nearest are (201,201,203) and
  (202,202,204)). A 1-level blue step is not visible. A PNG body would match exactly but would be much larger.
- The sad blink keeps a barely visible hairline trace under the lower ball at 4x zoom. It is not visible at face scale.
- Nice-to-fix items not done (they need art changes or are the user's call):
  - blurred brow fragments in the fringe gap over his right brow (angry, surprised, pout, annoyed, sad, worried);
  - closed_angry's inner-brow fade, and faint ghost creases in closed_surprised and closed_worried;
  - the dashed light top edge of the iris on surprised, worried and eye_wide;
  - iris_R's light hook and the faint seam in both irises;
  - the translucent pink rectangles at both waistband ends (body step's fly art, about (672-680, 1030-1045) and
    (995-1003, 1030-1050)); faint at bust scale;
  - grin and closed_grin's mildly pointed canines (user's call); surprised/eye_wide are the softest eyes.
- App side, for the job editing `live/` (I changed nothing there): with the background now matching the clear colour,
  the stale `VIEWS.full` (1696x2528) no longer shows bands, but the review's other app notes still apply
  (VIEWS.face about [618,180,440,420], PITCH.center about [837,367], breath centre about (845,700), the laugh text, and
  the two unit tests that assert the old regions and plate_box).

## Hygiene
- Nothing was written, moved or deleted under `/home/user/kyoko-agent/`. I only read `taylor/live/js/rig.js` and
  `js/main.js` to confirm the clear colour and views.
- No git commits.
- The local http.server was stopped after the test.
- Tool backups from before this step: `repair/work/build_rig_him.before_repair.py`,
  `repair/work/post_rig_him.before_repair.py`.
