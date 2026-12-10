# Artist C: front chest fix (v16chest)

## Scope

- Only the front chest changes, clothed and bare. Both images are 1696x2528, in the v14 frame.
- All changed pixels are inside measure/allowed_mask.png. Bare changes 24,536 px and clothed changes 16,958 px. The union is 28,161 px, all inside the 48,899 px mask.
- Everything outside the mask is pixel-identical to v14. qgate check d reports 0 changed pixels outside the mask.
- The head, neck and hair are untouched. The changed bbox is x 642-958, y 513-676.
- The nipples and areolae are pixel-identical to v14 (r = 14 discs at x 709 and 891, y 579).
- No piercings and no shirt bumps (K5). No chest freckles.
- The bare image is a neutral anatomical reference for rigging.

## Outputs

- clothed_v16chest.png, bare_v16chest.png: the results.
- mask.png: changed pixels (bare or clothed, white). mask_bare.png and mask_clothed.png show each one.
- compare_bare_3x.png, compare_clothed_3x.png: v14 on the left, C on the right. Box 625,495-975,690, 3x nearest.
- levels_front_side.png: front C next to her-left side v14 with level lines, for bare and clothed.
- qgate_bare.json/.txt, qgate_clothed.json/.txt: both PASS.
- crossview.md and crossview.json: my levels compared with the side views and the target.

## Result levels (front px)

- Top 535. Nipple 579. Hem 605/618 at the apex. Tan line 627. Fold ink 650-651.
- Width 132.5. Height 115 (side 116).
- Side levels are 535.2 / 581.2 / 605.2 / 618.2 / 651.2. All levels are within target tolerance.

## Steps to reproduce

Run everything from fix16/chest/C. Python 3 with numpy, scipy, opencv and Pillow. The build steps are deterministic. Step 6 was re-run and gave pixel-identical images.

1. `python3 measure_old.py`
   - This measures v14's per-column bare tan line, clothed hem top and hem bottom.
   - It writes work/old_lines.json.
2. `python3 build_base.py`
   - This writes the paint-over guides work/base_bare.png and work/base_clothed.png.
3. Generation inputs (gen/in). From the base, v14 and her-left side v14:
   - Front crop box 520,424-1080,797, resized to 2240x1492 with Lanczos. This gives guide_* and v14_*.
   - Side crop 540,419-1000,792, resized to 1380x1119. This gives side_*.
   - Prompts are in gen/prompt_bare.txt and gen/prompt_clothed.txt. They are not reworded.
4. Generations, with the shared script taylor/gen5.py (Venice edit models). The proxy adds the key. No key is read or stored.
   - Order of references: guide, side, v14.
   - `RATIO=3:2 RES=4K MAXSIDE=3072 python3 ../../../gen5.py gen/out clothed gen/prompt_clothed.txt gen/in/guide_clothed.png,gen/in/side_clothed.png,gen/in/v14_clothed.png seedream-v5-5-edit:2 nano-banana-pro-edit:2 flux-3-image-edit:2`
   - `RATIO=3:2 RES=4K MAXSIDE=3072 python3 ../../../gen5.py gen/out bare gen/prompt_bare.txt gen/in/guide_bare.png,gen/in/side_bare.png,gen/in/v14_bare.png seedream-v5-5-edit:2 nano-banana-pro-edit:2 flux-3-image-edit:2`
   - nano-banana-pro-edit and flux-3-image-edit refused the bare prompt (HTTP 422). I switched models and kept the prompt the same:
   - `RATIO=3:2 RES=4K MAXSIDE=3072 ... bare ... seedream-v5-5-edit:2`
   - `RATIO=3:2 RES=2K MAXSIDE=3072 ... bare ... seedream-v5-pro-edit:2 qwen-edit-uncensored:2 qwen-image-3-pro-edit:1`
   - gen/out/log.jsonl has every call and every refusal.
   - Generations are not exactly repeatable. The two that were used are kept in gen/out and gen/reg.
5. `python3 register.py`
   - This does an ECC affine fit of each generation onto the crop box. The fit uses only pixels outside the 6 px dilated mask.
   - It writes gen/reg/<name>.png, <name>_4x.npy and report.json.
6. `FINAL=1 python3 build_base.py`
   - This writes work/final_bare.png and work/final_clothed.png.
   - The defaults are the final settings: GENB=bare__qwen-image-3-pro-edit__0, GENC=clothed__seedream-v5-5-edit__1, INKSCALE 0.92, FORMK 0.7, RIMK 0.97, LENSF 0.50, RFW 3.6, JA 676, JB 706.
7. `cp work/final_bare.png bare_v16chest.png; cp work/final_clothed.png clothed_v16chest.png`
8. Gate: `python3 ../tools/qgate_chest.py <kind>_v16chest.png --ref ../../../fix14/front/<kind>_v14.png --json qgate_<kind>.json`
9. Compares: `python3 sbs.py ../../../fix14/front/<kind>_v14.png <kind>_v16chest.png compare_<kind>_3x.png 625,495,975,690 3`
10. `python3 levels.py`: writes crossview.json and levels_front_side.png.
11. `python3 mkmask.py`: writes mask.png, mask_bare.png and mask_clothed.png. It also checks that every change is inside the mask.

## What build_base.py does

All geometry comes from measure/target.json: the lower contour ink path and widths, the closed mound outline, the hem top and bottom edges, and the strip lower edge. Her left side is the mirror of her right about x = 800.

Bare:
1. Old ink removal.
   - The old lateral contour, the medial hatch and the old fold lines are found: luma < 115, plus 2 px of AA where luma < 186.
   - The old hatch inside the mound below y 600 is also taken (luma < 165).
   - Pixels within 3 px of ink outside the mask are kept.
   - The rest is filled with cv2 Telea inpainting. All dark pixels in the box are masked, so no ink bleeds into the fill.
2. Pale-zone warp, vertical only.
   - Upper slope: D = +10 px at y 537, falling to 0 in the nipple band 566-592. This lifts the soft top from 545 to 535.
   - Lower part: a stretch-only remap per column. It moves the old tan line onto the new one (T_my).
   - T_my is the target strip edge. It joins v14's line with a Hermite blend over xl 666-700.
   - The field is smoothed along x (sigma 2.5) and faded to 0 within 8 px of the mask edge.
3. Tan zone below the new tan line.
   - Lower pole core shadow #C47A5F.
   - A lens of #D48C72 on each pole (centre x 722 and its mirror, a = 47).
   - A 3.6 px reflected band #D08A70 above the ink.
   - A two-tone cel cast shadow under the ink: #C4806A for the first 3.2 px, then #BB765D, up to 7.5 px thick.
4. Rim shade along the lower and outer curve (0.97), faded by y and x.
5. Form from the generation.
   - From qwen-image-3-pro-edit, only a smooth luma ratio is kept.
   - It is clipped to 0.95-1.035 and applied only on the lower pole, at 0.7.
   - It is kept away from the areolae (r = 22).
   - Nothing else from any generation is used on the bare.
6. New lower contour ink.
   - The target path is smoothed (sigma 5). It starts on the tip of the existing junction hook so the line does not fork.
   - Width is the target width x 0.92. Colour is v14 ink #120B09.
   - It is drawn as a union of disks at 8x supersampling, which gives a 1 px AA edge.
7. The areola discs are copied back from v14.

Clothed:
1. The v14 shirt is stretched down to the new hem top (TOPN).
2. The hem band is re-drawn on the target arch.
   - This runs per column, at 8x8 supersampling.
   - Each column uses its own v14 band profile (median over ±3 columns).
   - Then come the v14 band inks (#3A0705 top, #1E0402 bottom), the 1 px highlight, and v14's strip colour.
   - TOPN and BOTN join v14's hem with a Hermite blend over xl 676-706.
3. Lateral joint (xl 666-676). v14's own band and strip are kept, with the old thin contour inpainted out.
4. Below the tan line, the bare image's skin is used, so clothed and bare agree there.
   - The new contour ink shows only below the hem band.
5. Valley folds.
   - These are taken from the seedream clothed generation (x 740-800, y 566-614, mirrored).
   - They are thresholded and re-drawn as flat #D0CEDA shapes with a 1 px AA edge.
   - They stay above the hem and clear of the logo.
6. The logo and collar are untouched.

## Generations: used and not used

- Used:
  - bare__qwen-image-3-pro-edit__0: only the lower-pole form ratio.
  - clothed__seedream-v5-5-edit__1: only the valley fold shapes.
- Not used: all other generations.
  - Most of them grew the breasts into large globes or moved the nipples.
  - Some dropped the tan zones, or added blue rims or soft texture.
- Refused: nano-banana-pro-edit and flux-3-image-edit, on the bare prompt only.
- Never opened: cb07da2d.

## Gate (qgate_chest.py)

| check | bare | clothed |
|---|---|---|
| a1 edge width, median | 1.454 (ref 1.516) | 1.42 (ref 1.395) |
| a2 edge width, p75 | 1.574 (ref 1.601) | 1.572 (ref 1.58) |
| a3 blackness | 12.9 (ref 12.9) | 12.9 (ref 16.9) |
| b1 sharpness, matched tiles | 1.331 (32 tiles) | 0.994 (72 tiles) |
| c saturation | +0.16 % | +0.59 % |
| d outside the mask | 0 | 0 |
| e seams | 1 / 0 | 0 / 0 |

Both PASS.

## Known caveats

- The hem is flatter than v14's M shape. The target asks for this.
- The valley folds are a new shirt detail. v14 had none.
- The new contour ink is heavier than v14's thin clothed underbust line. It is the target width x 0.92, up to about 3.2 px.
- The medial ink ends rise into the pale zone, as the target path draws them. A faint rim shade continues a few px above each end.
- At x 781-783 and its mirror (817-819), y 628-629, there is a tiny residue of the old hatch: about 5-8 luma darker. It cannot be seen at 1x.
- In the strip, the clothed image keeps v14's flat strip colour. It is about 8 luma off the bare pale zone. v14 was about 12 off.
- The gate cannot judge style or anatomy. A human look is still needed.
