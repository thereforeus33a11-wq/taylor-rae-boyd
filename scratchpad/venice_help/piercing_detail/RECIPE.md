# Dimensional piercings: the locked recipe

User, 8 Dec: "I want you to give some detail to the vamp bites also. Id like because it reads better as piercings
instead of two black dots. Same applies to his other piercings. Shouldnt look flat cys they arent."

This file holds the exact, repeatable steps that give all 10 piercings (and, in nude art only, the nipple
barbells) the look in `final_proto/front_detailed.png`, for every image and rig part. Wording for the spec and the
prompts is in `SPEC_LINES.md`.

```
PD  = /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/piercing_detail
VH  = $PD/..                      (venice_help)
SCR = $VH/..                      (scratchpad; the rig is $SCR/rig_him/rig)
```

Run every command from `$PD` (`cd $PD`). The tools are in `$PD/tools/`. View configs are in `$PD/tools/views/`.

---

## 0. Status

| Item | State |
|---|---|
| Canon front | Done: `final_proto/front_detailed.png`. Checklist ALL PASS (140 checks, `final_proto/check_output.txt`). Only 4,717 px changed, all inside the 10 piece boxes. Canon md5 unchanged. |
| Sheets | `final_proto/crops_after.png` (each piece before and after at x6, with 2x and 1x insets), `head_1x.png`, `head_2x.png` (2x is about how the phone shows the rig plates). |
| Rig face plates and mouth sprites | Done on copies: `final_proto/rig_all/` holds 19 changed files:
- the neutral plate;
- 12 expression plates (angry, annoyed, grin, laugh, pout, sad, shy, smile, smug, surprised, think, worried);
- all 6 mouth sprites (A, E, F, O, U, talk).

The 11 `closed_*` and 3 `eye_*` plates have no piece under alpha > 0, so they stay as they are. `final_proto/rig_plate_detailed.png` = the neutral plate. Previews: `rig_preview.png`, `rig_body_preview.png`. Not installed (the rig owner installs). |
| Side and back views | Route tested on copies of `turnaround/final/clothed_hisleft.png`, `clothed_hisright.png` and `clothed_back.png`. All checks pass (`final_proto/views/check_views_output.txt`, sheet `final_proto/views/views_compare.png`). Full-size results were not kept (disk), so re-run one command per view to remake them (section 5). |
| v2 views, nude set | Not done. v2 is measured (section 6). The nude set does not exist yet (section 7). |
| Spend | 18 image-edit calls in this workflow, 0.918 USD in all (cap 2 USD). This stage: 4 calls (his-left x2, his-right, back), 0.204 USD. |

## 1. The look (what every piece must show)

**Light (from the canon):** a soft key from the front and above, a touch from image-left (his right). So every glint
sits at about **10-11 o'clock**, every form shadow is on the **lower-right**, and every piece on skin has a small
warm contact shadow under its lower-right. The light stays in picture space in every view: glints are always at
the upper-left of the picture, whichever way he faces. Pieces over the grey background cast nothing on it and
have **no pale halo**.

**Style:** his cel style. A thin dark warm outline, 2-3 flat tone steps, one crisp near-white highlight. No
airbrush, no photoreal chrome, no lens flare. Same place, count, colour, gauge and orientation as the canon.

| # | Piece | Method | Look | Key parameters |
|---|---|---|---|---|
| 1 | Septum ring | Model layer (seg) | Bright polished round tube: white stripe upper-left, dark core, dark tips into the nostrils, faint shadow below. The brightest metal on the head (median luma 82 vs hoops 44-51). | group mouth2 (758,384)-(922,512); seg sat 24, L 70, dil 2.0; ROI box (819,419.5)-(858,449); profile views add `halo` |
| 2 | Brow barbell (2 balls) | Procedural stud x2 | Glossy black beads, glint upper-left, contact shadow; the bar is never drawn on the skin; the brow line passes between them untouched | d 7.0 px (canon about 6: **+17%**), centres (920.7,312.6) and (920.7,326.2); old_r 3.2; protect brow rows 315.6-323.4; seat_ang 90 (top) / -90 (bottom) |
| 3 | Vampire bite, his R (image-left) | Procedural stud | Glossy black bead: crisp white glint at 10-11 o'clock, dark lower-right, warm reflected rim, pink-brown contact shadow, no halo | d 7.2 px (canon dot about 5-6: **+20%**), centre (823.7,472.3); old_r 3.0; protect lip |
| 4 | Vampire bite, his L (image-right) | Procedural stud | Same as #3, same size; glint also upper-LEFT (one light for both) | d 7.2, centre (857.2,469.4); old_r 3.0; protect lip |
| 5 | Upper-helix ball | Model layer (diff) + halo | Glossy black ball with a white glint and its short silver post into the rim | group left2 (880,280)-(1040,460); diff 26, dil 0.75; ROI ellipse (1000.2,361.0, 8.2,7.6) |
| 6 | Mid-helix hoop | Model layer (diff) + smooth + halo | Thick dark gunmetal tube: one wide white stripe, dark core, darker end at the hole | left2, ROI box (983.5,374.6)-(1009,400.5) |
| 7 | Lobe hoop, his L | as #6 | as #6, back arc showing | left2, ROI box (948,414)-(973,445.5) |
| 8 | Rim hoop, his R | as #6 | as #6 (short thick banded ring, edge-on) | right2 (640,360)-(800,500), ROI box (682,399)-(704.5,426) |
| 9 | Lobe hoop, his R | as #6 | as #7 (a matching pair) | right2, ROI box (719,430)-(749.5,463.5) |
| 10 | Navel barbell + skull | Model layer (seg) + warm | Sculpted skull: domed cranium with a crescent glint upper-left, cheekbones, **warm-black** sockets (about #0C0809, never teal), exactly 4 teeth; shaded end balls; small cast shadow below-right | group navel2 (760,930)-(916,1040); seg sat 26, L 75, dil 2.5; ROI box (796,959)-(883,1013) |

Only the vampire bites and the brow balls changed size, and on purpose: the old dots read as "two black dots".
Every other piece keeps its canon size and place (centres within 0.4 px).

### What each method does

- **Model layer** (`model_layer.py`, `make_view.py`): the view crop is upscaled x4 (`prep_crop.py`). The edit model
  redraws only the jewellery (prompts in section 8). Its output is registered back onto the view with affine ECC
  (cached in `warp_<tag>_<group>.json`). Each piece is cut out with a soft mask inside a hand ROI:
  - `seg` = jewellery colours (low saturation or dark), for pieces on skin;
  - `diff` = what the model changed, for pieces over hair or the grey background.
  A robust per-channel gain/offset (gain clipped 0.85-1.15, offset ±25), fitted on a ring just outside the mask,
  matches the model's colours to the view. The feather is 0.5 px.
- **Procedural stud** (`balls.py`): an SDF sphere rendered at 8x and box-downsampled. Light (-0.50, -0.60, 0.62).
  Palette:
  - outline #120707;
  - lit #4A3D42, core #221717, dark #0B0607;
  - specular #FFFFFF with edge #E9E4E8 (threshold 0.962);
  - warm reflected crescent #6E4F54 (rim 25-135°);
  - 1-px warm outline, seat crescent (k 0.75), warm contact shadow (shadow (0.74,0.58,0.60), dx 0.85, dy 1.05, grow 0.4, blur 0.3).
  The old dot and its pale halo are erased first and refilled from a quadratic skin fit. Line art and lip
  vermilion are protected.
- **Fixes** (`fixes.py`):
  - `halo`: removes the pale 1-2 px halo on the grey background. A pixel only counts as halo if it is connected
    to the open background, so the white stripes inside hoops and white hair strands are safe. The halo is
    refilled from the background 3.5-9 px away.
  - `smooth`: bilateral cel flattening of the tube texture, on mid-tones only (35-200): d 5, sigma colour 60,
    sigma space 1.5, 3 passes.
  - `warm`: pushes teal darks to his warm black: k (0.28, -0.12, 0), deepen 0.35, luma 30-90, saturation up to 45.
- **Guard**: `make_view.py` resets every pixel outside the config's piece boxes to the input. It writes
  `OUT_diff.npz` and `OUT_report.json`.

## 2. Tools

| Tool | Does |
|---|---|
| `pd_common.py` | Paths, the piece table (centres, guard boxes), `safe_out()` (refuses to write into protected paths) |
| `measure.py IMG [--ball ID X Y]... [--brow XT YT XB YB] [--win SX SY]` | Step 0 for any image: which piece boxes are still pixel-identical to the canon (transplant those), and the real centres of the black balls |
| `transplant.py --in IMG --out OUT [--base B] [--front F] [--pieces ...] [--box ID x0 y0 x1 y1]` | Exact copy of finished pieces onto an image that holds the same pixels as the base in those boxes (default base = canon, front = `front_detailed.png`) |
| `prep_crop.py IMG x0 y0 x1 y1 OUT` | Crop + x4 Lanczos (the model's input) |
| `model_call.sh PROMPT IN OUT "note"` | The one image-edit call (2K, about 0.05 USD), output only under `$PD` |
| `find_changes.py --cfg CFG --g GROUP --tag TAG` | Registers the model output and prints each changed region with a suggested ROI and guard box |
| `make_view.py --cfg views/<view>.json [--in IMG] [--out OUT]` | The whole recipe for one view: model layer + fixes + studs + guard |
| `rig_apply.py --out DIR [--plates ...] [--mouths ...]` | Rig face plates and mouth sprites (section 4) |
| `rig_body.py --tmp DIR [--jpg OUT.jpg] [--keep]` | Rig `body.jpg` (section 4) |
| `rig_preview.py OUTDIR PREVIEW.png names...` | Before and after strips for plates and sprites |
| `sheets.py [--before] [--after] [--out]` | `crops_after.png`, `head_1x.png`, `head_2x.png` |
| `check.py` | The runnable checklist (section 9) |
| `spec_dryrun.py` | Dry run of every `SPEC_LINES.md` edit on in-memory copies (counts, caps) |
| `zoom.py OUT x0 y0 x1 y1 Z IMG...` | Nearest-neighbour zoom of the same box in several images |
| `balls.py`, `model_layer.py`, `fixes.py`, `render.py`, `paintlib.py` | Libraries |

Kept model sources (the model's redraws the recipe re-uses; do not delete):

| Folder | Contents |
|---|---|
| `src_model/` | Canon front: `in_<g>.png`, `o*_<g>.png`, warps, prompts `p_*.txt` |
| `src_views/hisleft/` | his-left view; `o2_face.png` is kept (`o1` made the septum dark) |
| `src_views/hisright/` | his-right view; `o1_face.png` |
| `src_views/back/` | back view; `o1_ears.png` |

## 3. Safety rules (every run)

- **Never write to these:**
  - `him/him_front_Apose.png`;
  - `turnaround/final/`, `turnaround/v2/`;
  - `/home/user/kyoko-agent/taylor/live`;
  - `$SCR/rig_him`.

  `safe_out()` refuses them. Every output goes under `$PD`.
- Work only on copies. Hand finished files to the owner of each set to install.
- Keep files small: about 3 GB of disk is free. Delete full-size test outputs after the check (keep the sheets and
  reports). Delete files one by one; never glob `rm -rf`.
- Spend: about 0.05 USD per model call. Check `turnaround/spend.jsonl` against the workflow cap before a batch.
- No model names in files meant for the user.

## 4. Canon-aligned images and the rig

### 4.1 Canon front (re-make, or a re-made canon)

```
python3 tools/make_view.py --cfg views/front.json          # -> final_proto/front_detailed.png (+ _diff.npz, _report.json)
python3 tools/sheets.py                                    # -> crops_after.png, head_1x.png, head_2x.png
python3 tools/check.py                                     # -> ALL PASS
```

The run is deterministic: it re-uses `src_model/` and the cached warps, and makes no model call.

### 4.2 Any image that still holds the canon's pixels at the pieces

This covers `turnaround/final/clothed_front.png` (pixel-identical to the canon) and a re-made canon whose head and
navel were not touched (for example the flat-chest canon). Run:

```
python3 tools/measure.py IMG                               # "boxes identical to canon" must list the pieces you want
python3 tools/transplant.py --in IMG --out $PD/<set>/<name>.png      # pieces whose box differs are SKIPPED, never forced
python3 tools/check.py --front $PD/<set>/<name>.png --rig /none --before IMG   # section B must pass
```

Checked: `transplant.py` on `clothed_front.png` gives a result pixel-identical to `front_detailed.png`.

For a skipped piece (box differs), use the model route (section 5) for that piece only.

### 4.3 Rig face plates and mouth sprites (the studs move with the lower lip)

```
python3 tools/rig_apply.py --out final_proto/rig_all               # all plates and mouth sprites
cp final_proto/rig_all/plates/neutral.png final_proto/rig_plate_detailed.png
python3 tools/rig_preview.py final_proto/rig_all final_proto/rig_preview.png plates/neutral plates/smile plates/laugh plates/sad mouths/A mouths/O mouths/talk
python3 tools/check.py                                             # section C must pass
```

How it works:

- **Neutral plate** (holds the canon's pixels): an exact transplant from the front (899 px). It is pixel-identical
  to the front (check C5).
- **Every other plate and every mouth sprite** (expressions moved the lip and brow):
  - Each vampire bite is found again on that image: the dark, small, round blob nearest its canon place, within
    ±15 px across and ±18 px down. It is repainted with the same stud at the found centre. Found moves were up to
    11.8 px.
  - The brow pair is found as a pair, one ball above the other, 11-18 px apart (moves up to about 14 px).
  - The septum never moves. It gets the front's septum as a decal: jewellery pixels copied, skin pixels
    multiplied by the front/canon ratio (keeps the plate's own skin, adds the contact shadow). The decal is
    clipped to the image, which matters for mouth sprites.
- **Alpha is never touched.** Pieces under alpha 0 are skipped. The `*_open.png` files are eye-opening masks, not
  plates, and are skipped. `eye_region` is skipped.
- **New or changed plates or mouths:**

  ```
  python3 tools/rig_apply.py --out final_proto/rig_all --plates NAME --mouths X
  ```

  If `rig_report.json` says `NOT FOUND`, the stud is hidden or moved more than the window. Zoom the plate. If the
  stud is visible, raise `sx`/`sy` in `find_ball` for that run and re-check. Never place a stud where the plate
  shows none.

### 4.4 Rig `body.jpg` (ear hoops, helix ball, navel, and the face pieces under the plates)

```
python3 tools/rig_body.py --tmp final_proto/body_tmp --jpg final_proto/rig_all/body.jpg
```

What it does:

- Checks that `rig_him/body/body.png` equals the canon in each piece box. A box that differs is skipped and
  reported.
- Transplants the front's pixels into a copy of `body.png`.
- Widens a copy of the figure mask by the new jewellery pixels (89 px). Without this, the flatten step would pull
  the new edges toward the app's clear colour.
- Runs the rig's own `flatten_bg_him.py` on the copy and exports JPEG quality 90, 4:4:4.
- Writes `final_proto/rig_body_preview.png` and deletes the tmp folder (keep it with `--keep`).

**Never** run the model layer on `body.jpg` itself. Its flattened background makes grey boxes.

### 4.5 Installing (for the rig owner, not done here)

Copy `final_proto/rig_all/plates/*.png`, `mouths/*.png` and `body.jpg` over the same names in the rig. Only the
files that changed are in `rig_all/`. Then run the rig's own review.

## 5. Any other view: the model route (v2, side, back, three-quarter, nude, future images)

Tested end to end on three views. Their configs are the templates to copy:

| View | Config |
|---|---|
| Front | `views/front.json` |
| His-left profile | `views/clothed_hisleft_test.json` |
| His-right profile | `views/clothed_hisright_test.json` |
| Back | `views/clothed_back_test.json` |

### Steps

1. **Measure.** Run:

   ```
   python3 tools/measure.py VIEW [--ball 3 X Y] [--ball 4 X Y] [--brow XT YT XB YB] [--win 18 20]
   ```

   Pass the approximate places from a zoom: `python3 tools/zoom.py $PD/work_<view>/z.png x0 y0 x1 y1 5 VIEW`.
   - Boxes that are pixel-identical to the canon (or to another finished base) will be transplanted (step 9).
   - Note the found ball centres for the studs.

2. **Crop groups.** Use one group per area, at most about 330 x 250 view px (x4 = 1320 x 1000), with 30+ px of
   margin around every piece. The front uses 4 groups: mouth, his-left brow and ear, his-right ear, navel. A
   profile uses 1 group (face and ear). The back uses 1 group (both ears).

3. **Model input.** Run:

   ```
   python3 tools/prep_crop.py VIEW x0 y0 x1 y1 src_views/<view>/in_<g>.png
   ```

4. **Prompt.** Copy the matching prompt from section 8 to `src_views/<view>/p_<g>.txt`. Change only the piece list
   to what that view shows (section 6).

5. **Model call.** Run:

   ```
   bash tools/model_call.sh src_views/<view>/p_<g>.txt src_views/<view>/in_<g>.png src_views/<view>/o1_<g>.png "piercing_detail: <view> <g>"
   ```

   About 0.05 USD each.

6. **Look before using it.** Make a before and after at half size, or zoom. Re-roll as `o2`, `o3` with a sharper
   prompt if any of these happened:
   - the septum came out dark (state "bright polished silver");
   - a piece moved, changed size or count, or extra jewellery appeared;
   - fangs or teeth appeared (add "No fangs, no teeth.");
   - the shading is busy or flat;
   - a hair strand that crosses a piece changed.

   The model may change things outside the jewellery, such as a strand's colour. That is fine as long as no ROI
   includes it.

7. **Config.** Copy the nearest tested config to `views/<view>.json`. Set `input`, `output` (under
   `$PD/final_proto/<set>/`), `src`, `groups` and `tag`. Then run:

   ```
   python3 tools/find_changes.py --cfg views/<view>.json --g <g> --tag o1
   ```

   It prints each changed region with `roi` and `box`. Use them for the jewellery regions only, and leave out
   hair, strands and lips. Settings per piece:

   | Piece | Config entry |
   |---|---|
   | Septum | `"seg": {"sat": 24, "L": 70, "dil": 2.0}`; `"fixes": []` on the front, `["halo"]` in profile (it sits over the background) |
   | Helix ball | `"diff": 26, "dil": 0.75, "fixes": ["halo"]`; ROI ellipse about 6 px radius |
   | Hoops #6-#9 | `"diff": 26, "dil": 0.75, "fixes": ["smooth", "halo"]` |
   | Navel | `"seg": {"sat": 26, "L": 75, "dil": 2.5}, "fixes": ["warm"]` |
   | Nipple barbells (nude only) | `"seg": {"sat": 26, "L": 75, "dil": 2.0}, "fixes": ["warm"]` |
   | Vampire bite stud | `{"id": 3 or 4, "c": [found x, y], "d": 7.2, "old_r": 3.0, "protect": "lip"}` |
   | Brow stud pair | two entries `{"id": 2, "c": [...], "d": 7.0, "old_r": 3.2, "protect": ["brow", top_y + 3.0, bottom_y - 2.8], "seat_ang": 90}` (top) and `-90` (bottom) |
   | `boxes` | Every piece id, plus any id that step 9 will transplant (the checker needs it) |

   A vampire bite that is partly behind the lip curve (the far bite in a three-quarter view) is **not** a full
   disc. Draw it with the model layer (`diff`, ROI around it, `fixes: []`), not as a stud.

8. **Run.**

   ```
   python3 tools/make_view.py --cfg views/<view>.json
   ```

   In the report, `changed_outside_boxes_before_guard` should be 0 or small. The studs' `glint_clock` should be
   9.5-11.5 and `contact` negative.

9. **Transplant** what was identical in step 1, onto the make_view output:

   ```
   python3 tools/transplant.py --in OUT --out OUT --pieces 10      # example: the v2 navel
   ```

   It reads the output and writes it back once. The guard left those boxes untouched, so they still equal the base.

10. **Check.**

    ```
    python3 tools/check.py --no-front --rig /none --view views/<view>.json OUT
    ```

    It must print ALL PASS. Then look at a before and after zoom of every piece (section 9, manual items).

11. **Sheet + cleanup.** Make a before and after sheet for the owner (as `final_proto/views/views_compare.png`).
    Hand over the full-size result. Delete test copies one by one.

The tested results (his-left o2, his-right o1, back o1; every check passed):

| View | Pieces | Stud glints | Contact |
|---|---|---|---|
| his-left | #1 (+halo), #2 pair, #4, #5, #6, #7 | 10.7-10.8 o'clock | -13 to -27 |
| his-right | #1 (+halo), #3, #8, #9 | 10.0 o'clock | -11 |
| back | #5, #6, #7, #8, #9 (69 halo px removed on #7) | n/a | n/a |

Tube textures stay at or below 8.8. In the back view, the strand below #7 is untouched.

## 6. Which pieces show in which view (profile and back rules)

His right = image-left when he faces us. In the back view, his left ear is image-LEFT.

| View | Shows | Hidden | Notes |
|---|---|---|---|
| Front | all 10 | none | groups as `front.json` |
| Three-quarter | #1, both bites (the far one partly behind the lip curve), #2 if his left side is near, near ear's pieces, far ear only if visible, #10 | far ear mostly | far bite: model layer, not a stud |
| His-LEFT profile (faces image-left) | #1 edge-on (silver tube in front of the lip, over the background: `halo`), #2 pair, #4 near bite, #5 ball + post, #6, #7 | #3, #8, #9 | config `clothed_hisleft_test.json`; group face (640,250)-(960,500) |
| His-RIGHT profile (faces image-right) | #1 edge-on (`halo`), #3 near bite, #8, #9 | #2 (far brow), #4, #5, #6, #7 | config `clothed_hisright_test.json`; group face (700,250)-(1020,500); #3 at (944.7,446.2) |
| Back | his left ear (image-left): #5 on the rim, #6, #7 (back arcs); his right ear (image-right): #8, #9 | all face pieces, #10 | config `clothed_back_test.json`; group ears (670,280)-(1000,450); the long strand hangs below #7 and must stay outside every ROI |
| Nude (any angle) | as the clothed view of the same angle + the 2 nipple barbells where the chest is seen | in clothed art the nipple barbells never show as metal (at most a soft bump under a tight top) | section 7 |

Count: exactly 10 pieces in clothed art. The small dark dashes inside the helix fold of his left ear are line art,
not piercings. Never add any.

## 7. v2 views and the nude set

### 7.1 Revised-face v2 views (`turnaround/v2/final/`)

Measured with `measure.py`:

- The v2 front's **navel box is pixel-identical to the canon**. Transplant it after `make_view` (step 4 below):

  ```
  python3 tools/transplant.py --in OUT --out OUT --pieces 10
  ```

- Every **head piece** box differs (400-1,574 px each), because the face revision redrew them. So they take the
  model route. Found centres:

  | Piece | v2 centre | Move vs canon |
  |---|---|---|
  | #3 | (821.8, 470.2) | 2.9 px |
  | #4 | (859.1, 467.1) | 2.9 px |
  | #2 brow pair | (919.8, 316.6) and (920.1, 330.6) | about 4 px lower |

  The brow protect band is 319.6-327.8.

v2 front steps:

1. Copy `views/front.json` to `views/front_v2.json`. Set `input` to `turnaround/v2/final/clothed_front_v2.png`,
   `output` to `final_proto/v2/clothed_front_v2_detailed.png` and `src` to `src_views/front_v2`. Keep the same
   groups (the pieces moved only 2-5 px).
2. Make 4 model calls with the front prompts:
   - `mouth2` with `p_mouth4`;
   - `left2` with `p_left2` (tag o2, for #5);
   - `left2` with `p_left5` (tag o5, for #6 and #7);
   - `right2` with `p_right4`.

   About 0.20 USD.
3. Set ROIs and boxes from `find_changes.py`. Set the stud centres from the table above. Keep box 10.
4. Run `make_view`, then transplant #10, then `check.py --no-front --view ...`.
5. For any later image that shares the v2 front's pixels (for example a nude front made from it), run
   `transplant.py --base clothed_front_v2.png --front <finished v2 front> --in <that image>`. Pass one
   `--box ID x0 y0 x1 y1` per piece, taken from `views/front_v2.json`, because the v2 pieces sit 2-5 px away from
   the canon boxes.

The phone rig is built on the canon front (section 4). If it is ever rebuilt on the v2 face, `rig_apply.py` needs
the v2 front and the v2 centres in place of the canon ones (`CANON` and `PIECES` in `pd_common.py`).

**v2 side and back views.** Compared pixel by pixel with `turnaround/final`, using the tested configs' boxes:

| v2 view | Same as `turnaround/final` | What to do |
|---|---|---|
| `clothed_back_v2.png` | Identical file (same md5) | Copy `views/clothed_back_test.json` and change only `input` and `output`; the kept model source applies as is (0 model calls). |
| `clothed_hisleft_v2.png` | Ear pieces #5, #6, #7 identical; #1, #2, #4 boxes differ (the face was redrawn) | Remake the his-left result with `make_view` (no call). Transplant #5-#7 with `transplant.py --base turnaround/final/clothed_hisleft.png --front <that result> --pieces 5 6 7 --box 5 904 324 940 357 --box 6 896 357 937 388 --box 7 850 394 892 440`. Then run the model route (section 5) for #1, #2 and #4 with a new face crop (1 call). |
| `clothed_hisright_v2.png` | #8 identical; #9 box has 36 px different at its edge; #1 and #3 differ | Transplant #8 the same way (`--box 8 726 356 758 383`). Model route for #1, #3 and #9 (1 call). |

The order is the same as in section 5:

1. Run `make_view`. Its config lists the model-route pieces, plus boxes for the transplanted ids.
2. Transplant onto its output with `--in OUT --out OUT`.
3. Run `check.py --view`.

### 7.2 Nude set (when it exists; today `turnaround/v2/nude_*` hold notes only)

1. Run `measure.py` on each nude view.
   - If its head or navel boxes are pixel-identical to the finished clothed view of the same angle, transplant
     them with `--base <clothed view> --front <finished clothed view>`.
   - Otherwise use the model route (section 5) with that angle's config.
2. **Nipple barbells** (canon in nude art; HIM_DETAILS note §AR/§AS/§AO).
   - Look: a small horizontal silver barbell through each nipple, 2 balls each, on his flat chest. Drawn like the
     navel balls: white glint upper-left, dark lower-right, warm contact shadow, no halo. Smaller than the navel
     balls (those are about 12 px).
   - Method: one crop group around the chest with prompt `p_nipples.txt` (section 8). In the config, give each
     barbell an ROI box from `find_changes.py`, with `seg` sat 26, L 75, dil 2.0 and fixes `["warm"]`.
   - Check: D2-D8 pass for both barbells, and by eye both are horizontal, silver, 2 balls each, and the same size.
3. Clothed images never show nipple metal. Never run the nipple step on a clothed view.

## 8. Prompts (all of them: the exact files)

Every prompt says: redraw only the jewellery, same cel style, light from the upper left, the same bold outlines,
same places and sizes, keep everything else exactly the same.

**Front, `src_model/p_mouth4.txt`** (513 chars, used for #1):
> Anime face drawing, close-up of the nose and mouth. Redraw only the silver septum ring as a thick round polished tube with simple bold cel shading: a thick black outline, one wide crisp white highlight stripe along the upper left of the tube, one dark core band below it, and a small soft shadow on the skin under the ring; its two ends go up into the nostrils as small dark tips. Keep the shading simple and bold, no extra stripes. Same place and size. Keep everything else exactly the same. No fangs, no teeth.

**Front, `src_model/p_left2.txt`** (719 chars, used for #5; its brow balls were replaced by the studs):
> Anime drawing, close-up of the eyebrow and ear. Redraw only the jewelry so it looks three-dimensional, same cel-shaded style, light from the upper left, with the same bold dark outlines as the rest of the drawing. The two black balls of the eyebrow piercing: glossy black beads with a bold white highlight at the upper left and a tiny shadow on the skin; no bar visible between them. The black ball on top of the ear: glossy black with a white highlight, its short silver post going into the ear rim on its left. The two ear hoops: thick dark gunmetal rings with a crisp white highlight stripe, a dark core and a darker inner edge where they enter the ear. Same places and sizes. Keep everything else exactly the same.

**Front, `src_model/p_left5.txt`** (515 chars, used for #6 and #7):
> Anime drawing, close-up of the eyebrow and ear. Redraw only the two silver hoops on the ear (the small hoop through the ear rim and the thick hoop in the earlobe) as dark gunmetal rings with simple bold cel shading: a thick black outline, one wide crisp white highlight stripe along the upper left of the tube, one dark core band beside it, and the inner edge darker where the ring goes into the ear. Keep the shading simple and bold, no extra stripes. Same places and sizes. Keep everything else exactly the same.

**Front, `src_model/p_right4.txt`** (484 chars, used for #8 and #9):
> Anime drawing, close-up of the ear. Redraw only the two ear hoops (the small hoop on the ear rim and the thick hoop in the earlobe) as dark gunmetal rings with simple bold cel shading: a thick black outline, one wide crisp white highlight stripe along the upper left of the tube, one dark core band beside it, and the inner edge darker where the ring goes into the ear. Keep the shading simple and bold, no extra stripes. Same places and sizes. Keep everything else exactly the same.

**Front, `src_model/p_navel2.txt`** (615 chars, used for #10):
> Anime drawing, close-up of a navel piercing. Redraw only the jewelry so it looks three-dimensional, same cel-shaded style, light from the upper left, with the same bold dark outlines as the rest of the drawing: a polished silver horizontal barbell with two silver balls and a small silver skull charm in the middle. The skull: domed cranium with a crisp highlight at the upper left, deep dark eye sockets, small cheekbones, a small nose hole and exactly four teeth. The balls: a bold white highlight at the upper left. A soft shadow on the skin below. Same place and size. Keep the skin and moles exactly the same.

**His-left profile, `src_views/hisleft/p_face2.txt`** (799 chars; tested, kept output o2):
> Anime drawing, side view close-up of his face and ear. Redraw only the silver jewelry so it looks three-dimensional, same cel-shaded style, light from the upper left, with the same bold dark outlines as the rest of the drawing. The septum ring: a thick round tube of bright polished silver with one crisp white highlight stripe, a thin dark core line and a soft shadow on the lip below. The two ear hoops: thick round dark gunmetal tubes with one wide crisp white highlight stripe along the upper side, a dark core band and a darker end where they go into the ear. The black ball on top of the ear: glossy black with a white highlight at the upper left and its short silver post going into the ear rim. Keep the shading simple and bold. Same places and sizes. Keep everything else exactly the same.

**His-right profile, `src_views/hisright/p_face.txt`** (727 chars; tested, kept output o1):
> Anime drawing, side view close-up of his face and ear. Redraw only the silver jewelry so it looks three-dimensional, same cel-shaded style, light from the upper left, with the same bold dark outlines as the rest of the drawing. The septum ring: a thick round tube of bright polished silver with one crisp white highlight stripe, a thin dark core line and a soft shadow on the lip below. The two ear hoops (the small hoop on the ear rim and the thick hoop in the earlobe): thick round dark gunmetal tubes with one wide crisp white highlight stripe along the upper side, a dark core band and a darker end where they go into the ear. Keep the shading simple and bold. Same places and sizes. Keep everything else exactly the same.

**Back, `src_views/back/p_ears.txt`** (659 chars; tested, kept output o1):
> Anime drawing, back view close-up of the back of his head and both ears. Redraw only the silver jewelry so it looks three-dimensional, same cel-shaded style, light from the upper left, with the same bold dark outlines as the rest of the drawing. The hoops on both ears: thick round dark gunmetal tubes with one wide crisp white highlight stripe along the upper side, a dark core band and a darker end where they go into the ear. The small ball on the rim of the left ear: glossy dark with a white highlight at the upper left. Keep the shading simple and bold. Same places and sizes. Keep the hair, the long white and red strand and the skin exactly the same.

**Nude only, `p_nipples.txt`** (not yet tested; write it into `src_views/<nude view>/`):
> Anime drawing, close-up of a flat male chest. Redraw only the two nipple piercings so they look three-dimensional, same cel-shaded style, light from the upper left, with the same bold dark outlines as the rest of the drawing: a small horizontal polished silver barbell through each nipple with a round silver ball at each end, each ball with a crisp white highlight at the upper left and a tiny soft shadow on the skin below. Same places and sizes. Keep the skin, the chest shape and everything else exactly the same.

**Three-quarter views:** use the front prompts for each group. Add "the far vampire-bite ball is partly hidden
behind the curve of the lip" when a group shows it.

## 9. Checklist (a checker can run this)

### Automated (all must pass)

```
cd $PD
python3 tools/check.py                                                  # A safety, B front, C rig  -> ALL PASS (140)
python3 tools/check.py --no-front --rig /none --view views/<view>.json OUT.png [--view ...]   # D, any other view -> ALL PASS
python3 tools/spec_dryrun.py                                            # SPEC_LINES edits still apply -> DRY RUN OK
md5sum $VH/him/him_front_Apose.png                                      # 9fa1cbe291c218a381587a751c89ff5b
```

What the checks cover:

| Section | Checks |
|---|---|
| A | The canon md5 is unchanged, and no output is inside a protected path. |
| B (front) | **B1** size. **B2** all 10 pieces changed. **B3** 0 px changed outside the 10 boxes. **B4-B7** each of the 4 beads: brightest ≥ 210 in the upper-left at 9:30-11:30; upper-left ≥ 12 brighter than lower-right; no pale halo (≤ skin + 3); contact shadow ≤ -10. **B8** bead centres within 1 px of the canon. **B9** both bites the same size (±0.5 px). **B10** every metal piece has a white stripe ≥ 220 and a dark core ≤ 60. **B11** hoop texture ≤ 1.35 × canon. **B12** ≤ 4 halo px left on the background around #6-#9. **B13** septum brighter than the hoops. **B14** #7 and #9 match. **B15** skull sockets are warm near-black (R ≥ G, R ≥ B, ≤ 30), never teal. |
| C (rig) | **C1** alpha untouched. **C2** every expected stud found. **C3** every repainted bead passes the bead test (glint UL, form, contact vs ring or skin). **C4** `rig_plate_detailed.png` = the neutral plate. **C5** the neutral plate's pieces are pixel-identical to the front. |
| D (views) | **D1** size. **D2** every configured piece changed. **D3** 0 px changed outside the config's boxes. **D4** every stud passes the full bead test. **D5** stripe and core. **D6** texture ≤ max(1.35 × input, 13.5). **D7** ≤ 4 halo px left. **D8** "warm" pieces have warm darks. |

### Manual (look at these; each is a yes or no)

1. `final_proto/crops_after.png`, at the 1x insets:
   - every piece reads as 3D jewellery, not a dot or a flat stroke;
   - the bites and the brow balls are glossy beads with the glint at the upper-left and the shadow at the
     lower-right;
   - the hoops and the septum are round tubes;
   - the skull has sockets, 4 teeth and a domed cranium.
2. `final_proto/head_2x.png` (phone size): the vampire bites read as piercings, not "two black dots".
3. No pale halo around #5-#9 on the grey background, nor around the septum in profile.
4. Nothing else changed: the lip line, the brow line, the hair strand next to #7 (white, then crimson), the freckles
   and moles near the pieces.
5. Count and places match HIM_DETAILS: 10 pieces in clothed art, on the right sides (image-left = his right).
6. Rig (`final_proto/rig_preview.png`):
   - in every mouth sprite and expression the bites sit just under the lower lip and move with it;
   - the brow balls sit on the brow line;
   - the septum is identical in all of them.

   And in `final_proto/rig_body_preview.png`, the ears and navel match the front.
7. Side and back (`final_proto/views/views_compare.png`):
   - only the pieces in the section 6 table show;
   - the near bite is a glossy bead;
   - the strand in the back view is untouched.

## 10. Known limits (not fixed; decide or accept)

- **#9 texture:** the lobe hoop's texture is 13.2 against the canon's 10.3. It passes (limit 13.9), but it is the
  busiest hoop at 6x zoom. At 1x it reads clean.
- **Stud size:** the bites and brow balls are 17-20% bigger than the old dots, on purpose. Rig expression plates
  that had 5-px dots now carry 7.2-px beads, so the beads are a touch larger than those plates' own drawing.
- **Septum in profile:** its texture rises (his-left 15 → 25), because the model adds the stripe and core where the
  old one was flat grey. This is intended detail; D5 checks it.
- **Rig finder:** it finds studs within ±15/18 px of the canon. A future expression that moves the lip further
  needs a wider window.
- **Model route:** every new view needs 1-4 model calls (about 0.05 USD each) and a look before use. The model can
  change non-jewellery things inside its crop (it made the back view's strand red); the ROIs keep that out, so
  never take an ROI from `find_changes.py` without looking.
- **Untested:** the nipple prompt and the three-quarter route. Test them on the first image that needs them.
- **Spec conflict:** `PIERCING_STYLE.md` still says "exactly 10, none added in the nude set". HIM_DETAILS §AR (later)
  makes the nipple barbells canon in nude art. Follow §AR.
