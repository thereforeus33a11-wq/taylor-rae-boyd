# Soft chest + closed fly on the phone rig: install notes

Scratchpad root below is `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`, written `$S`.
New files are in `$S/fly_closed/rig/`, at the same relative paths they have in `$S/rig_him/`.
The live app is `/home/user/kyoko-agent/taylor/live`, written `$LIVE`.
**Nothing in rig_him or the live app has been changed.** This folder is staged, ready to copy.

**This staging supersedes `$S/chest_flat/rig/`.** Do not install both. chest_flat/rig carries the flat chest; this one
carries the soft chest (the new canon front) and keeps the closed fly. If chest_flat/rig was already installed, the
"old md5" check in step 1 below will fail; then re-run section D against the new live files.

## What changed and why so little

- The rig body plate's source, `venice_help/him/him_front_Apose.png`, is **pixel-identical** to
  `venice_help/turnaround/final/clothed_front.png` (now the flat-chest canon, md5 09af27cd...). So the edit maps 1:1.
- `rig_him/body/body.png` is still the plate from before the chest work: closed fly, but the **old bust** in the chest box.
- `body/body.png` (new) = that plate with:
  - **54,508 chest px** from `chest_swell/final/clothed_front.png` (old bust -> soft chest). Box x 660-1013, y 618-833.
  - **482 fly px** at the two ends of the waistband. These are inside the fly edit mask: where the fly
    paste's soft edge let about 25-75% of the old open-V skin show through the new waistband (a faint pink tick at each
    end of the band). They now carry the fly tool's own drawn value at full weight. Box x 673-1001, y 1030-1072.
  - Total 54,990 px changed vs rig_him's body.png, box x 660-1013, y 618-1072. Nothing else.
  - The new plate is **byte-for-byte the same image** as `$S/fly_closed/final/clothed_front.png` (the canon front).
- Every downstream file was rebuilt with the rig's **own tools**, run from copies in `_work/rig_tools/` (md5-identical to
  `rig_him/tools/`): `body_masks.py`, `flatten_bg_him.py`, `post_rig_him.py`, `icons_him.py` (+ `preview_rig_him.py`,
  which icons_him.py runs).
  - First, each tool was run on rig_him's current body.png in a scratch tree, and it reproduced rig_him's current
    outputs **byte-for-byte**: all 11 masks, `repair/body_flat.png`, `repair/work/flatten_report.json`, both icons,
    `preview/weights_*.png`, and all 67 files of the rig dir after `post_rig_him.py` (body.jpg md5 afd198f1...,
    weights.png, rig.json, plates, mouths, irises, hair_front.png).
  - So every difference below comes from the plate change and nothing else.
- In the rig dir, **only `body.jpg` changes**. `rig.json`, `weights.png`, plates, mouths, irises and `hair_front.png` come
  out byte-identical (the weight map uses only the hair mask, which is unchanged, and fixed formulas).

## A. The phone app (`$LIVE`): 3 files

| Replace this live file | with | old md5 (now in live) | new md5 | new sha256 |
|---|---|---|---|---|
| `$LIVE/rig/body.jpg` | `$S/fly_closed/rig/rig/body.jpg` | afd198f15ddf233f552f6f87991b189c | 876fbe5099f09ff700b159231fab1899 | cc7e81a7b2b096720ad60cc2c50745ce32e4c6adedf6ec82550f5d2f33a7948a |
| `$LIVE/icon-512.png` | `$S/fly_closed/rig/icons/icon-512.png` | af21331d4df2d80cc063195e38086856 | 81ba71849c751cc1c4e9b00620b5c937 | 640722a49668fbe9509818afd57b201d4a68aea74d22433effb388166c7f83df |
| `$LIVE/icon-192.png` | `$S/fly_closed/rig/icons/icon-192.png` | 374b2790666db24ea849f2dcccc12404 | 60e6f2542f1940c8b2fb8b6c3f34437c | 34b85a88b52c17218504d9a85003bea87f5719cd5c9b86d2aa367522df9a864f |

- **body.jpg**
  - 1664x2496, baseline JPEG, quality 90, 4:4:4: the same settings as before. 316,057 bytes (was 317,320).
  - Decoded, it differs from the current live file in 55,807 px, all in two boxes:
    chest x 656-1023, y 616-847 (54,551 px) and waistband ends x 672-1007, y 1024-1071 (1,256 px), i.e. the changed
    pixels padded to whole JPEG blocks. 0 px changed anywhere else.
  - Head, face, hair, arms, gloves, midriff, navel skull, legs and boots decode identically (SHA-1 per crop).
  - JPEG noise: chest box 1.17 mean (old 1.39), fly box 1.18 (old 1.19).
- **Icons**
  - Same sizes (512x512, 192x192). Only the bottom rows change, where the tee neckline enters the head-and-shoulders crop
    (crop y 50-650 overlaps the chest edit at y 618-650). icon-512: 1,955 px in box x 115-265, y 483-511, at most 9 levels.
    icon-192: 269 px, at most 8 levels. Barely visible.
  - Optional for the smallest install. A phone that already added the app to its home screen may keep the old launcher
    icon until it is re-added.
- **The live app needs nothing else.**
  - `$LIVE/rig/` is byte-identical to `$S/rig_him/rig/` today (all 67 files checked), and the rebuild changes only body.jpg.
  - No service worker; `serve.py` sends `Cache-Control: no-store`, so the phone loads the new body.jpg on next open.
  - The live app is not under git, so back up before you copy.

```bash
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
LIVE=/home/user/kyoko-agent/taylor/live
# 1. check the live files are still the ones this was built against (expect the three "old md5" values above)
md5sum $LIVE/rig/body.jpg $LIVE/icon-512.png $LIVE/icon-192.png
# 2. back up, then copy
mkdir -p $S/fly_closed/rig/_live_backup && cp -p $LIVE/rig/body.jpg $LIVE/icon-512.png $LIVE/icon-192.png $S/fly_closed/rig/_live_backup/
cp $S/fly_closed/rig/rig/body.jpg $LIVE/rig/body.jpg
cp $S/fly_closed/rig/icons/icon-512.png $LIVE/icon-512.png
cp $S/fly_closed/rig/icons/icon-192.png $LIVE/icon-192.png
# 3. verify (expect the three "new md5" values above), then run the shipped-rig test
md5sum $LIVE/rig/body.jpg $LIVE/icon-512.png $LIVE/icon-192.png
(cd $LIVE && node --test tests/unit/body/rigship.test.mjs)
```

If step 1 shows a different live `rig/body.jpg`, another job has changed the plate since. **Do not copy.** Re-run section D.

## B. rig_him (`$S/rig_him`): the rig's source tree

Required: these keep the rig's sources in step with what ships. A rebuild from rig_him without them would bring back the
old bust (and the band-end skin tick).

| rig_him path (replace) | new file in `$S/fly_closed/rig/` | what changed |
|---|---|---|
| `rig/body.jpg` | `rig/body.jpg` | the shipped plate (see A) |
| `icons/icon-512.png`, `icons/icon-192.png` | `icons/...` | see A |
| `body/body.png` | `body/body.png` | 54,508 chest px + 482 waistband-end px; the source of everything below |
| `repair/body_flat.png` | `repair/body_flat.png` | Background flattened to rgb(201,201,204). 55,109 px changed: chest x 656-1022, y 618-841 (54,627) and waistband ends x 673-1001, y 1030-1072 (482). Only the flatten step's 1-level edge anti-aliasing beside the narrower tee lies outside body.png's change. |
| `repair/work/flatten_report.json` | same | Pixel counts only. Far background exact clear colour: 0 px off. Inner figure px changed: 0. |
| `body/masks/figure.png` | same | 197 px, x 680-989, y 772-800: the silhouette follows the slimmer tee sides |
| `body/masks/chest.png`, `column.png`, `column_rgb.png` | same | 41 px each, x 698-989, y 780-800 |
| `body/masks/skin.png` | same | 2 px on the arm edge at x 672-673, y 776-779 |

Unchanged, verified byte-identical by re-running the tools: `body/masks/hair*.png`, `head.png`, `neck.png`,
`body/regions.json`, `rig/rig.json`, `rig/weights.png`, `rig/plates/*`, `rig/mouths/*`, `rig/iris_*.png`,
`rig/hair_front.png`, `preview/weights_*.png`. The fly change sits wholly inside the jeans: no mask moves there.

Not rebuilt in this staging (they only show the plate; none is read by the app or the rig build):
`preview/contact_*.png`, `preview/apptest_*.png`, `apptest/shots/*`, `body/review/*`, `_peek_*.jpg`,
`face/head640.png`, `face/head1280.png`, `face/aligned/neutral.png`. They still show the old bust. If you want them in
step, chest_flat/rig's `review_sheets.py` and the apptest harness can be pointed at this plate.

All checksums (new md5, new sha256, md5 of the rig_him file each one replaces): `$S/fly_closed/rig/CHECKSUMS.txt`.

## C. Checks run

- **Pixel confinement** (`proof/proof.json`, masks `proof/diffmask_*.png`):
  - body.png changed only in x 660-1013, y 618-833 (chest) and x 673-1001, y 1030-1072 (inside the fly mask).
  - body_flat.png changed only in x 656-1022, y 618-841 and x 673-1001, y 1030-1072.
  - body.jpg (decoded) changed only in x 656-1023, y 616-847 and x 672-1007, y 1024-1071.
  - In all of them, SHA-1 is identical old vs new for: rows 0-597 (head, face, hair, ears, piercings), arms and gloves
    left of x 640 and right of x 1024, midriff and navel skull (y 848-999), legs and boots (y 1264 down).
  - All sizes unchanged (1664x2496 RGB; masks L).
- **Matches the canon front exactly:** body.png == `$S/fly_closed/final/clothed_front.png` on every pixel.
- **Fly stays clothed:** in the fly mask, no skin-coloured pixels remain except the belly skin above the waistband (which
  continues from outside the mask) and the brass button. Zipper-like bright pixels in the mask: 4 (the button glint).
- **Live unit test:** `tests/unit/body/rigship.test.mjs` run from a scratch copy of `js/`, `rig/` (+ new body.jpg),
  the manifest and the new icons: 5/5 pass.
- **Visual:** new body.jpg looked at 1:1 over the chest and waist and downscaled; both icons at 1:1. No fly before/after
  images were made.

## D. Rebuild (if the plate changes again)

```bash
S=...; W=$S/fly_closed/rig/_work; SH=/dev/shm/flyc
python3 -I $S/fly_closed/tools/front_bleed.py $S $SH/fb        # fly tool copy on the canon; asserts it reproduces body.png
python3 -I $S/fly_closed/tools/front.py $S $SH/fb              # fly_closed/final/clothed_front.png
python3 -I $W/tools/make_body.py $S $SH/fb                     # body/body.png (asserts == the canon front)
bash $W/tools/build_trees.sh $S $SH/rig                        # rig tools on OLD (repro check) and NEW trees
# then copy rh_new/{body/masks,repair,rig/body.jpg,icons} into fly_closed/rig and run
python3 -I $W/tools/proof.py $S
```

Logs: `_work/*.log`; rig-dir md5 lists: `_work/md5_old_rig.txt`, `_work/md5_new_rig.txt`. Scratch trees were in
`/dev/shm` and removed. Nothing under `rig_him/`, `venice_help/` or `taylor/live/` was written. No image generation; $0.

## Known nits

- The touch region `chest` [672,506,1016,860] was sized for the old torso; it now takes in a sliver of background
  beside the tee sides (about x 672-693, y 770-800). Left as is, so rig.json and the tests do not move.
- Review/preview images in rig_him (section B, last paragraph) were not rebuilt.
