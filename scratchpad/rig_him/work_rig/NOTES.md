# His rig, assembled (rig step)

> **Repaired after review 1:** see `repair/NOTES.md`. The rebuild now starts with `tools/flatten_bg_him.py`
> (background = the app's clear colour), and the builders read `repair/body_flat.png` instead of `body/body.png`.

This step turned the body and face steps' outputs into a drop-in replacement for `taylor/live/rig/`.
Subject: Taylor Rae Boyd, 22, a femboy man (he/him). The chain of truth is `venice_help/him/him_front_Apose.png`, then
`rig_him/body/body.png`, then `rig_him/face/aligned/*` (the picks in `face/aligned/picks.json`). No superseded images
and no old (female) rig art were used as inputs. The old pipeline scripts (`scratchpad/taylor/face/*.py`) were read
only. Copies adapted for him are in `rig_him/tools/`.

All paths below are relative to `scratchpad/rig_him/`.

## Outputs

- `rig/`: the drop-in rig. It has the same keys and file names that `js/rig.js` and `js/body.js` read, plus
  top-level `"subject": "taylor-him"` and a `_note` (the app ignores the note).
  - `rig.json`: image `body.jpg`, size 1664x2496, head_origin [525,40], plate_box [720,224,976,512],
    mouth_box [779,423,900,498], iris {size 84, r 18.12, scale 0.5, rest L [775.96,373.44] R [898.27,359.61]},
    13 plates, eyes half/wide/closed, mouths talk/A/E/F/O/U, 11 closed variants (no closed for laugh, which rig.js
    never blinks), weights {weights.png, scale 4, pivot [849,545]}, body `body.jpg`, and regions (from
    `body/regions.json`).
  - `body.jpg`: `body/body.png` saved at quality 90 with 4:4:4 sampling (481 KB).
  - `plates/<expr>.png` and `plates/<expr>_open.png`, `plates/closed_<expr>.png` (+ `_open`),
    `plates/eye_{half,wide,closed}.png` (+ `_open`) and `plates/eye_region.png`.
  - `mouths/<X>.png`, `iris_L.png`, `iris_R.png` (84x84 at 2x), `hair_front.png` and `weights.png` (416x624).
  - Iris keys: **L = image-left = HIS RIGHT eye** (under the black fringe). R = image-right = his left eye.
- `tools/`
  - `build_rig_him.py`: plates, eye states, closed variants, mouths, iris sprites, hair_front and rig.json.
  - `post_rig_him.py`: overlay alphas, `_open` masks, body.jpg, the weight map, and the weights/body/regions keys.
  - `preview_rig_him.py`: a Python mirror of rig.js compositing, used for the contact sheets and the gaze check.
  - `icons_him.py`: the icons.
  - `apptest_him.mjs`: the Playwright load test.
  - `apptest_sheets.py`: contact sheets of the app screenshots.
  - Rebuild: `python3 -I build_rig_him.py <rig_him> <out>`, then `python3 -I post_rig_him.py <rig_him> <out>`,
    `python3 -I preview_rig_him.py <rig> <preview> <rig_him>` and `python3 -I icons_him.py <rig_him>`.
- `preview/`
  - `contact_plates.png`: all 13 expressions, each at rest, blink, looking left/right/up/down, and saying A/O.
  - `contact_closed.png`, `contact_eyes.png`, `contact_mouths.png`.
  - `contact_gaze.png`: 7 gaze directions. Numbers in `gaze_check.json`.
  - `neutral_vs_body.png`, `contact_body.png`, `weights_rgb.png`, `weights_face_alpha.png`.
  - App screenshots: `apptest_live.png`, `apptest_exact.png`, `apptest_face_zoom.png`.
- `icons/icon-512.png`, `icons/icon-192.png`: head and shoulders from the composed neutral plate (gaze 0,0) on the
  canon grey background.
- `apptest/`
  - `live/`: the backup extracted from `phone_swap/live_backup_before_him.tgz`, with `rig/` replaced by mine and
    my `rigtest.html` added.
  - `shots/`: 45 screenshots and `report.json`.
- `work_rig/`: debug output (`build_report.json`, `build_masks.npz`, `overlay_alpha/`, hair masks, probes) and
  these notes.

## How it was built (main decisions)

- **Coordinates.** Aligned face images are a 1280 px crop at 2x, with origin (525,40):
  canon = 525 + x/2, 40 + y/2.
- **Iris detection and removal (plum-violet).**
  - Purple pixels: B-G >= 10, R-G >= 5, |R-B| <= 34, Y < 150, B >= 28.
  - Sclera: Y > 128, chroma < 32, B >= G-3. A 23 px closing takes in the pupil notch. A white piece only counts if it
    touches the iris, which rejects forehead gaps between fringe strands.
  - Iris disc fit with a free radius, coarse to fine.
  - `fix_lid` fits a quadratic lid line outside the pupil columns. This removes the pupil-top bump from the opening.
  - The sclera fill is shaded by distance below the smoothed lid line, so the lid shadow band is kept.
- **Iris sprites** are cut from the canon neutral eyes. They use the visible pixels plus a synthesized hidden top: each
  column is extended upward and darkened toward the lid, the round pupil is completed, the rim is darkened, and the
  catchlight is kept.
- **Hair mask.** The body step's hair mask was corrected for the face:
  - It had swallowed his right eye's upper liner and a 1 px pupil line. These were split out by tone: liner is about
    #070404 (Y 2-6), the fringe about #141313 (Y 17-23).
  - Warm brow pixels and specks under 12 px were dropped.
  - `hair_front.png` is the corrected canon hair (white, the black fringe over his right eye, the crimson lock and the
    long strand), limited to near the face.
- **Face alpha.**
  - The skin component, plus skin pieces in the fringe gaps, so his right brow region changes too.
  - Holes filled, then the eye region added.
  - Eroded 9 px and blurred 2.2 px, so the plate edge blends into the unchanged body.
- **Eye region.** The convex hull of the union of all eye openings, dilated, plus the liner wing. Each overlay
  (eye_*, closed_*) gets its own alpha: the eye region minus the brows of both the open and closed art. As a result,
  blinking never doubles a brow on angry or sad.
- **Mouth box.** The hull of every viseme change and every expression's mouth change, kept 6 px inside the jaw line.
  Visemes over grin and laugh therefore cover those mouths' corners.
- **Plate box.** The bounding box of the face alpha, **snapped outward to the 16 px grid** (see the app test below).
- **Weights** (same channel meaning as before):
  - R: head. 1 on the head, fading down the neck. Hanging hair is 0.35 to 0.92.
  - G: breath, centred on his chest (845,705).
  - B: hair sway on the hanging strands.
  - A: face front, centred at (838,405).
  - Pivot (849,545), at the neck.

## Checks

- **Gaze.** Gaze check over 15 eye sources (13 plates and eye half/wide) x 7 gazes: 0 iris pixels over anything but
  sclera, and 0 over hair. The minimum visible iris area is 396 px.
- **Neutral vs body.jpg.** The neutral plate composed at gaze (0,0) differs from body.jpg by mean 0.028 and max 111.
  The differences are only at the iris and lid antialiasing and in JPEG noise.
- **Contact sheets.** I reviewed every plate, closed variant, eye state, mouth and gaze on the contact sheets. He reads
  as a grown man throughout: no chibi features, no baby tears, jaw unchanged. He is clothed everywhere.
- **App load test** (Playwright chromium, 412x870 at dpr 2, `python3 -I -m http.server` on 127.0.0.1:42713):
  - **The real `index.html` cannot reach the rig without its server.** The backup's `main.js` calls `/api/boot`
    (its own `serve.py`) when Wake is pressed. Under a plain http.server that returns 404, and the app shows "The
    local server isn't answering. Start it in Termux with: python serve.py". No rig file is requested. The 2 console
    errors on that page are this 404 and that message, not rig errors. I did not run serve.py, because it needs her
    identity/persona files and keys.
  - **`rigtest.html` loads the rig through the app's own `js/rig.js` and `js/body.js`** (same canvas and views, with
    the Body live loop driving breath, blinks, eye moves and sway).
    - Results: rig ready, `subject` = `taylor-him`, 55 rig files fetched with 200, 0 rig 404s, 0 page errors and 0
      console errors.
    - The only console output was 3 SwiftShader "GPU stall due to ReadPixels" performance warnings caused by the
      screenshots.
    - `regionAt` returned navel, stomach, face, chest, arm, hair, hips, leg and null (air) at the probe points.
    - Screenshots: live bust idle, smile, grin, laugh, angry, surprised, shy, talking A and O, plus face and full
      views. Exact states: all 13 plates, blinks, lids, gaze directions, all 6 mouths, and roll/turn/breath/sway
      deformation.
  - **Bug the app test found and fixed.** rig.js builds the face mesh on a 16 px grid snapped *outward* from
    plate_box and samples the face canvas CLAMP_TO_EDGE. `hair_front.png` was opaque on its top, left and right
    edges, so a band of streaked hair showed above the forehead in the app (the Python previews cannot show this).
    - Fix 1: plate_box is now snapped to the grid, so the mesh is exactly the box.
    - Fix 2: hair_front fades to 0 over its outer 6 px. The body under it is the same hair.
    - Every other layer was pixel-identical after the rebuild. The streak is gone in the re-run, and the gaze and
      body checks are unchanged.

## Venice calls

None. This step made **0 Venice calls and spent $0**. The art came from the face and body steps. Per
`vimg.py status`, the last recorded balance is $51.17. Its counters (103 calls, about $4.90) cover every job using
the tool, not this step.

## Uncertain / for the app job

These are app code tuned for the old body. I changed nothing under `/home/user/kyoko-agent/`.

1. `main.js` VIEWS `face: [640,110,440,420]` sits a little high for him. His face centre is about (838,400), so
   something like [618,180,440,420] would frame him better. `bust` is fine.
2. `rig.js` `PITCH.center [815,300]` should be about [835,372] for him (between his eyes).
3. The shader breath centre `cc (858,640)` should be about (845,700). The weight map's G channel already centres on
   his chest.
4. The `body.js` touch gaze centre `(x-815, y-270)` should be about (835,370) for his eyes.
5. Rest gaze gy 0.6 puts the iris 0.6 px below the canon position. This is invisible, but (0,0) is exactly the canon.
6. rig.js never blinks `laugh`, and body.js swaps laugh to grin "because laugh eyes are shut". **His laugh eyes are
   open (squinted)**, so a laugh will not blink. That is harmless, but `c_laugh` does not exist, so the skip is
   needed as long as the code stays like this.
7. The face touch region is kept as the body step's [700,315,1010,506], not the plate box.

Other notes:

- The plate box starts at y 224 because of bare forehead skin between the fringe strands.
- Inherited from the face step:
  - Grin and laugh keep their cheek creases during visemes (they read as smile lines).
  - smileHold 0.6 shows a lightly doubled mouth. That is the app's intended blend.
  - A blink at 0.5 is a crossfade by design.
  - The face step retouched the fangs on laugh. Grin and c_grin keep mildly pointed canines.
  - e_wide is the most doll-like eye state.
  - x_smug is subtle.
- The full `index.html` was not driven end to end, because it needs serve.py and the persona/keys. The rig was proved
  through the app's own modules in `rigtest.html` instead.

## Hygiene

- Nothing was written, moved or deleted under `/home/user/kyoko-agent/`. I only read `taylor/live/js/*.js`,
  `rig/rig.json`, the manifest and the icons.
- No git commits.
- The backup archive was extracted into its own folder (`apptest/live`). It was only served as static files and read
  with `python3 -I`. My scripts are in `tools/`.
