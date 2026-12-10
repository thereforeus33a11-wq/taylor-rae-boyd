# Flat chest on the phone rig: install notes

Scratchpad root below is `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`, written `$S`.
New files are in `$S/chest_flat/rig/`, at the same relative paths they have in `$S/rig_him/`.
The live app is `/home/user/kyoko-agent/taylor/live`, written `$LIVE`.
**Nothing in rig_him or the live app has been changed yet.** This folder is staged, ready to copy.

The front view passed review (review_r2: all four views pass). The rig plate uses exactly that chest.

## What changed and why so little

- The rig body plate's source, `venice_help/him/him_front_Apose.png`, is **pixel-identical** to
  `venice_help/turnaround/final/clothed_front.png`. So the chest edit maps 1:1, with no warp or registration.
- `body/body.png` (new) = the old plate with the 54,597 chest pixels of `chest_flat/final/clothed_front.png` pasted in.
  - Changed box: x 660-1013, y 618-833. This is the same pixel set as the reviewed front.
  - The fly edit (x 657-1006, y 1010-1250) does not overlap the chest box and is kept.
- Every downstream file was rebuilt with the rig's **own tools**: `body_masks.py`, `flatten_bg_him.py`,
  `post_rig_him.py`, `preview_rig_him.py`, `icons_him.py`, `body_regions.py` and `apptest_him.mjs`.
  - First, each tool was run on the old inputs, and it reproduced the old outputs **byte-for-byte**: masks, body_flat.png,
    body.jpg (same md5), weights, rig.json, previews and icons.
  - So every difference below comes from the chest change and nothing else.
- Face plates, eye states, blink plates, mouths, irises, `hair_front.png`, `weights.png` and `rig.json` do **not** change.
  - The plate box is y 224-512, which is above the chest.
  - The weight map uses only the hair mask, which is unchanged, plus fixed formulas.
  - A full `post_rig_him.py` re-run on a copy changed only `body.jpg`.

## A. The phone app (`$LIVE`): 3 files

| Replace this live file | with | old md5 (now in live) | new md5 | new sha256 |
|---|---|---|---|---|
| `$LIVE/rig/body.jpg` | `$S/chest_flat/rig/rig/body.jpg` | afd198f15ddf233f552f6f87991b189c | abbff45940ab333303b991f013eea91b | 2c5a80dbe59540a16e8967939f64978f2c9e6045c29a3e68cba651eae65e8da2 |
| `$LIVE/icon-512.png` | `$S/chest_flat/rig/icons/icon-512.png` | af21331d4df2d80cc063195e38086856 | 989f9de920d1d0d72f3267fed1499720 | ce368a15d86460de541d02237f6b3af6f135a409543dacfd7e9c86a3e5b2937d |
| `$LIVE/icon-192.png` | `$S/chest_flat/rig/icons/icon-192.png` | 374b2790666db24ea849f2dcccc12404 | 3b44c307381d81bb09ce62d20ddd3d88 | 51e371407671f14d4b2c521a0437f5f1e6e02595fbdb3ded1b17d2286006a206 |

- **body.jpg**
  - It is 1664x2496, baseline JPEG, quality 90, 4:4:4: the same settings as before. 316,236 bytes (was 317,320).
  - The decoded pixels differ only in x 656-1023, y 616-847, which is the chest box padded to whole JPEG blocks.
  - Everything else decodes identically to the current live file.
- **Icons**
  - Same sizes as before (512x512 and 192x192).
  - Only the bottom rows change, where the tee neckline enters the head-and-shoulders crop (crop y 50-650 overlaps
    the chest edit at y 618-650). icon-512: 1,994 px in its bottom 29 rows, at most 11 levels. icon-192: 273 px.
    The difference is barely visible.
  - These are optional if you want the smallest install. If you install them, a phone that already added the app to its
    home screen may keep the old launcher icon until the app is re-added. No one is likely to notice either way.
- **The live app needs nothing else.**
  - `$LIVE/rig/rig.json`, the plates, mouths, irises, `hair_front.png` and `weights.png` are already correct. Today
    `$LIVE/rig/` is byte-identical to `$S/rig_him/rig/`, all 67 files checked.
  - There is no service worker, and `serve.py` sends `Cache-Control: no-store`, so the phone loads the new body.jpg the
    next time the app opens.
  - The live app is not under git (`taylor/.gitignore` is `*`), so back up before you copy.

```bash
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
LIVE=/home/user/kyoko-agent/taylor/live
# 1. check the live files are still the ones this was built against (expect the three "old md5" values above)
md5sum $LIVE/rig/body.jpg $LIVE/icon-512.png $LIVE/icon-192.png
# 2. back up, then copy
mkdir -p $S/chest_flat/rig/_live_backup && cp -p $LIVE/rig/body.jpg $LIVE/icon-512.png $LIVE/icon-192.png $S/chest_flat/rig/_live_backup/
cp $S/chest_flat/rig/rig/body.jpg $LIVE/rig/body.jpg
cp $S/chest_flat/rig/icons/icon-512.png $LIVE/icon-512.png
cp $S/chest_flat/rig/icons/icon-192.png $LIVE/icon-192.png
# 3. verify (expect the three "new md5" values above), then run the shipped-rig test
md5sum $LIVE/rig/body.jpg $LIVE/icon-512.png $LIVE/icon-192.png
(cd $LIVE && node --test tests/unit/body/rigship.test.mjs)
```

If step 1 shows a different live `rig/body.jpg`, another job has changed the plate since then. **Do not copy.** Re-run this
job's build (below) on the new plate.

## B. rig_him (`$S/rig_him`): the rig's source and review tree

Required: these keep the rig's sources in step with what ships. A rebuild from rig_him without them would bring the
bust back.

| rig_him path (replace) | new file in `$S/chest_flat/rig/` | what changed |
|---|---|---|
| `rig/body.jpg` | `rig/body.jpg` | the shipped plate (see A) |
| `icons/icon-512.png`, `icons/icon-192.png` | `icons/...` | see A |
| `body/body.png` | `body/body.png` | 54,597 chest px; the source of everything below |
| `repair/body_flat.png` | `repair/body_flat.png` | Background flattened to rgb(201,201,204). 54,716 px changed, box x 656-1022, y 618-841. Only 169 px outside the chest edit changed, each by exactly 1 level (edge anti-aliasing beside the new background). |
| `repair/work/flatten_report.json` | `repair/work/flatten_report.json` | Pixel counts only. Far background is exact clear colour: 0 px off. Inner figure px changed: 0. |
| `body/masks/figure.png` | `body/masks/figure.png` | 197 px: the silhouette follows the flatter tee sides (187 px became background, 10 px figure) |
| `body/masks/chest.png`, `column.png`, `column_rgb.png` | same names | 41 px each, at the tee sides at y 780-800 |
| `body/masks/skin.png` | `body/masks/skin.png` | 2 px on the arm edge at (672-673, 776-779) |

Unchanged, verified identical by re-running the tools: `body/masks/hair*.png`, `head.png`, `neck.png`,
`body/regions.json` (byte-identical), `rig/rig.json`, `rig/weights.png`, `rig/plates/*`, `rig/mouths/*`, `rig/iris_*.png`
and `rig/hair_front.png`.

Review and preview images (optional, but otherwise they show the old bust):

| rig_him path (replace) | new file | note |
|---|---|---|
| `preview/contact_body.png` | same | 6 expressions on the full upper body |
| `preview/apptest_live.png`, `preview/apptest_exact.png` | same | sheets from the new browser run |
| `apptest/shots/*` (46 files incl. `report.json`) | `apptest/shots/*` | new Playwright run (see C) |
| `body/review/body_small.png` | same | exact recipe (LANCZOS 1/3) |
| `body/review/regions_overlay.png`, `regions_hitmap.png` | same | from `body_regions.py` |
| `body/review/masks_column.png`, `masks_skin.png`, `masks_hair.png` | same | The originals had no script, so I fitted their recipe (overlay alpha 0.55). New = old + (recipe(new) - recipe(old)), so every unchanged pixel stays byte-exact. |
| `_peek_apptest_live.jpg` | same | downscale of the new apptest_live.png |

Optional, not used by the app or the rig build. They only matter for future face generations: `face/head640.png`,
`face/head1280.png` and `face/aligned/neutral.png` (a byte copy of head1280).
- Each is a crop of the canon down to y 680, so it included the top of the old bust in its bottom rows (canon y 618-679).
- The new copies are cut from the flat front. Only those rows differ.
- `face/aligned/*` (the other expressions) and `face/gen/*` still show the old bust in their bottom rows. Those are
  generated images. Only their face area inside the plate box (y 224-512) is ever used, so they were left alone.

Not replaced, and why:
- `preview/contact_plates.png` and `contact_closed.png` are stale in rig_him, but for a different reason. They predate the
  18:11 smug-stud fix (`plates/smug.png`), so the smug row differs from a fresh render. That has nothing to do with the
  chest. With the current rig they render the same before and after this change.
- `apptest/live/rig/` is the test's scratch copy of an older rig (before the smug fix). It is not what ships.
- `repair/prev_*` and `work_rig/*` are history and debug output.

All checksums (new md5, new sha256, md5 of the rig_him file each one replaces): `$S/chest_flat/rig/CHECKSUMS.txt`.

## C. Checks run

- **Pixel confinement** (`proof/proof.json`, masks `proof/diffmask_*.png`, overlay `proof/diff_overlay_body_jpg.png`):
  - body.png changed only in x 660-1013, y 618-833.
  - body_flat.png changed only in x 656-1022, y 618-841.
  - body.jpg (decoded) changed only in x 656-1023, y 616-847.
  - In all three, SHA-1 is identical old vs new for:
    - head, face and hair (rows 0-599);
    - the face box;
    - the brow barbell, septum ring, vampire bites, both ear-hoop areas and the choker;
    - both arms and gloves outside the box;
    - midriff and navel skull, jeans, hips, legs and boots;
    - background left and right.
  - All sizes are unchanged (1664x2496 RGB).
- **Matches the reviewed front exactly:**
  - body.png equals `chest_flat/final/clothed_front.png` on every changed pixel.
  - body_flat.png equals it on 53,809 of 54,176 chest figure pixels. The other 367 are the flatten step's edge band,
    within 3 px of the new tee outline, shifted toward the app's background colour as designed.
  - JPEG noise over the chest box is 1.19 mean (the old plate had 1.39).
- **No grey left behind:** 0 canon-grey background patches near the chest (same scattered edge pixels as the old plate,
  largest 6 px). 4x zoom of both tee sides: `proof/sides_4x.png`. The edges are clean, with no halo.
- **Visual:**
  - `proof/chest_before_after_1x.png`: old body.jpg, new body.jpg and the reviewed front.
  - `proof/full_before_after.png`.
  - `proof/contact_body_before_after.png`.
  - `proof/icons_before_after.png`.
  - `proof/app_bust_before_after.png`: real-browser bust view, before and after, plus the full view.
- **Browser** (Playwright, headless Chromium, local `http.server` on 127.0.0.1, stopped afterwards):
  - The rig's `apptest_him.mjs` with its scratch app (symlinks to `rig_him/apptest/live`, with `rig/` = current rig +
    new body.jpg). Rig ready, subject `taylor-him`, 55/55 rig files 200, 0 page errors, regions resolve as before.
    `index.html` stops at Wake with the usual `/api/boot` 404, because `serve.py` is not running, as in the rig step.
  - Same harness against the **current live** `js/` (read-only symlinks, index part skipped): same result.
    Shots: `proof/shots_livejs/`.
- **Live unit test:** `tests/unit/body/rigship.test.mjs` run from a staging copy pointed at the new rig and icons: 5/5 pass.
- **Breathing:** rig.js lifts the chest by 2.4 px and widens it by 0.6% at full breath, with the weight map centred on his
  chest. On the flat chest this reads as breathing, not as a swell, so the weights were left as they are.

## D. Rebuild (if the plate changes again)

```bash
S=...; W=$S/chest_flat/rig/_work
python3 -I $W/tools/make_body.py $S                                   # body/body.png (asserts the 1:1 mapping)
python3 -I $S/rig_him/tools/body_masks.py $S/chest_flat/rig/body/body.png $W/masks_new
python3 -I $S/rig_him/tools/flatten_bg_him.py $W/rh_new                # rh_new = symlinks to the new body.png + masks
# body.jpg: Image.open(body_flat).save(q=90, subsampling=0, optimize=True), the same line as post_rig_him.py
python3 -I $W/tools/review_sheets.py $S; python3 -I $W/tools/proof.py $S
```

Work files, logs and the staging trees are in `$S/chest_flat/rig/_work/`. Nothing under `rig_him/` or `taylor/live/` was
written. No image generation calls were made ($0).

## Known nits

- The touch region `chest` [672,506,1016,860] was sized for the old torso. The chest box now takes in a sliver of
  background beside the tee sides (about x 672-693 at y 770-800). Touch boxes were always this
  coarse, and the arm capsules behind it are unchanged. I left regions as they are, so rig.json and the unit tests do not
  move.
- The masks_* review sheets are rebuilt from a fitted recipe (mean error 0.03-0.2 levels against the old sheets), applied
  as a delta, so unchanged pixels are exact.
