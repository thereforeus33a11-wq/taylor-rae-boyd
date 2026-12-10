# Clean master for Taylor's front art: result (10 Dec, fix round 3)

## What the owner gets

- **2x masters (3872x5806, RGB):** `clean/master_2x/final_E1_MA_2x.png`, `final_E1_MB_2x.png`, `final_E2_MA_2x.png`, `final_E2_MB_2x.png`.
- **1x masters (1936x2903):** `clean/master_1x/final_*_1x.png`. Each 1x is a plain 2x2 area downscale of its 2x (largest difference 0.5 levels).
- **Before/after sheet:** `clean/clean_before_after.jpg` (2400 wide). It is built from final_E2_MB and its master. Rows: face (2x), brow and nose piercings (4x), ear hoop and choker (4x), hand with cuff and nails (3x), belt, buckle and navel ring (3x), boot and jeans hem (2x), and the full figure. Each row is labelled "Before" / "After". It has no reference images.
- **Nothing about his design changed.** The face, expression, eyes, mouth, fangs, freckles, flush, body, pose, hair, clothes, colours and piercing count and positions are all the same.

## What was done, in order

1. **Round 1 (method F)** built the base 2x:
   - a Venice upscale at creativity 0, as a high band on the art's own edges only, limited to each pixel's local range so it cannot add halos;
   - a rebuild of the hard metal: piercings, spikes, studs, rings and buckle;
   - the eyes and mouth built once per variant and pasted only inside the boxes where the finals differ.
2. **Round 2** made the 1x crisp as well. It steepened edges with a small warp, plus a 1x-scale unsharp mask held inside each pixel's local min and max, so no value can overshoot. It also refit the navel ring, cuff cones and buckle to the art's own edges, and refilled the navel skin.
   - Details are in `clean/APPLY.md`.
   - Code is in `clean/master_work/code/` and `clean/fix2/code/`.
3. **Round 3 (this step)** fixed the checker's two must-fix items. Only those two places changed: 4196 pixels at 2x and 1262 at 1x per file, inside the 2x boxes (1831,2168)-(1954,2300) and (2040,990)-(2095,1036). The code is `clean/fix3/code/fix3.py` and `apply.py`, and the settings are in `clean/fix3/fix3_params.json`.
   - **Navel bead:**
     - It is redrawn as its own sphere at the art's spot and size: centre (1891, 2195.5) at 2x, metal radius 15 px, and a dark outline out to 17 px. I measured these on the final.
     - The shading inside is the art's own ball shading, sharpened inside its local range. That keeps its single bright highlight.
     - The dark outline runs all the way round, so the ball is now separate from the ring. The old bump that flowed into the ring, and its side fillets, are replaced by the surrounding skin.
   - **Ring band:** the ring keeps its size, thickness and position from round 2. The band now has:
     - dark edges (down to 0.70 brightness at the very edge, back to full 2.6 px in);
     - one narrow light highlight (width about 1.6 px at 2x) running along the band. It follows the position where the art's own shading is brightest, and it is weaker where the art's band is flat.
   - **Right outer choker spike:**
     - It is redrawn as a sharp triangle with crisp dark edge lines (2.6 px wide at 2x), on the art's own edge lines. Tip at (2082, 1008.7).
     - The inside keeps the master's metal shading, with the white highlight under the top edge.
     - The grey smear under the lower edge and round the tip is now flat sticker-outline grey. The small light bits of the art below the spike are kept.

## Method and why

- **The blur is in the source picture itself,** not something we added. So a plain upscale cannot fix it, and a free generative redraw changes his face; the blind panels caught that (`JUDGE_G.md`).
- **So the master works by tightening edges that already exist** (warp steepening and a range-clamped sharpen). Hard metal, which is simple geometry, is redrawn on the art's measured shapes.
- **Everything is kept inside local value ranges,** which is why there is no ringing, no halo and no added grain.

## Checks (all on the current files)

- **Sizes and format:** the four 2x files are 3872x5806 RGB and the four 1x files are 1936x2903 RGB. Each 1x matches the 2x area downscale within 0.5 levels.
- **Four-way difference check:** the masters still differ only in the eye boxes (2x 1757,622-2123,728; 1x 879,311-1061,363) and the mouth box (2x 1809,834-2002,931; 1x 904,417-1001,465). The round-3 patch is the same in all four files.
- **Seen at 1x, 2x, 4x and 8x:** `clean/fix3/look/v_navel_1x.png`, `v_choker_2x.png`, `v_navel_4x.png`, `v_spike_8x.png`, `n_bead8x.png` and `n_spike6x.png`.
  - The bead reads as a separate ball at every scale.
  - The ring reads as metal.
  - The spike has a sharp tip and a clean lower edge.
- **Earlier numbers still hold everywhere else.** These are from round 2 (`fix2/verify_fix2.json`), on 1x E2_MB.
  - Energy in the top frequency band, original → master:

    | Region | Original | Master |
    |---|---|---|
    | Face | 1.01 | 1.83 |
    | Hands | 0.98 | 1.58 |
    | Outline and boots | 3.99 | 6.12 |
    | Hair | 2.01 | 3.79 |
    | Belt | 0.91 | 1.20 |
    | Torso | 0.33 | 0.58 |

  - Edge width at 1x falls from about 2.2 px to about 2.0 px, which is the floor of that measure. At 2x it is 1.0–1.1 px.
- **The independent checker (previous pass) passed everything except the two items fixed here:**
  - the silhouette overlaps at IoU 0.9996;
  - the average colour shift is under 0.1 levels;
  - there are no seams;
  - grain is the same as a plain enlargement;
  - face, expression, eyes, freckles and flush are unchanged.
- **Checker verdict on round 3: not yet re-run.** Its last verdict was fail, on exactly these two items.

## Spend and rules

- **This step:** $0, with no Venice calls and no GPU pod.
- **Workflow total:** $0.28 of the $0.40 cap (14 upscale calls in round 1, logged in `new_body/spend.jsonl` with the tag clean-master). The balance stayed above $128.
- **I opened no excluded path.** I wrote only under `clean/`.
- The round-2 masters are kept in `clean/fix3/prev_masters/`.

## Still imperfect

- **The blind rater panel has not been run on these masters.** The G-round panel judged other methods, and its weak spot was the face.
- **The nose piece is a crisp grey teardrop.** In the source it is only a grey smear, so its true shape is the owner's call.
- **The navel ring outline is a little heavier and darker than the soft source** (see the belt row of the sheet). Its size matches the art's edges, but it reads bolder at 1x.
- **The bead outline is an even dark ring.** This is in the art's outlined style, but drawn cleaner than the source's soft shading.
- **The small, blurry bluish-white bits of the source** below the choker spike and near the cuffs are kept as they are, not reinterpreted.
