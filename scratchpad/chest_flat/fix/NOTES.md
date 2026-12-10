# Flat chest, review round 1 fix: front view, S tick

## What was wrong
Review round 1 failed the front for one small blocker. The small light tick above the "S" in "ERASE" had come loose from the top of the S. It floated 1-2 px above the S with a dark gap under it, and a stray light speck sat beside it at about x 905-907, y 673.

The cause: the edge of the tee-panel paste mask runs right through the tick, along the line (880,663) to (895,672) to (920,676). Above that edge, the final kept the canon pixels, which were not moved. Below it, the print had been moved by the smooth print warp, about -0.3 px in x and +1.4 px in y at this spot. That split the tick and the top of the S between the two.

## What I did
This was a local, deterministic pixel fix. No calls to the editing service were made, so it cost $0.

1. I took the current front final as the starting point. A copy is kept as `fix/prev_clothed_front.png` (md5 82ff00a6...).
2. In the small area around the tick, I took out the broken light strokes by inpainting the fabric under them.
3. I lifted the canon tick and the top of the S off the canon image. I moved them with the same warp field the rest of the print used (`front/pt/v2_flow.npy`) and laid them back with the same formula as the round-1 print transplant. The tick therefore moves with the S and rejoins it at the canon join.
   - The thin tick is resampled bicubic, so it keeps its canon brightness: peak 150, canon 150. Bilinear resampling would have dimmed it to 128.
   - The top of the S hands over to bilinear across rows 674-677, so it matches the rest of the S below it exactly.
4. I pasted the result back with a box weight that is 0 outside x 886-916, y 662-686.

Script: `fix/fix_tick.py`. Rebuilding with `python3 fix_tick.py OUT.png` gives a byte-identical file; I checked this.

## Result
- Final: `chest_flat/final/clothed_front.png`, 1664x2496 RGB, the same size and mode as the canon. md5 09af27cd2efebaac3cc43aaf0b171c99.
- Change against the previous final: 364 pixels, 66 of them by more than 8 levels.
  - The changed box is x 887-915, y 667-686 (inclusive).
  - This is inside the allowed box x 886-916, y 662-686. No pixel outside it changed.
- Change against the canon: the box is still x 660-1013, y 618-833, the same box as round 1.
- These crops have SHA-1 identical to the canon, and unchanged from the previous final:
  - head, face, hair and all face piercings, plus the choker (rows 0-600, full width)
  - choker and neck
  - both arms and gloves
  - midriff, navel skull, hips, jeans and boots
- The rest of the print outside the tick area is byte-identical to the previous final. That is the round-1 warp, so these crops still differ from the canon, as before.
- At 8x the tick now touches the top of the S as in the canon, with the same small dip at the join. The speck is gone (`proof/tick_8x_canon_prev_final.png`, and the `_boost` version with the darks lifted).

## Proof files (in `fix/proof/`)
- `proof.json`: md5s, sizes, changed boxes and the identity crops.
- `diff_mask_fix_vs_prev.png`: the changes against the previous final, full size.
- `diff_mask_fix_vs_prev_8x_with_allowed_box.png`: the same changes at 8x, with the allowed box drawn in red.
- `diff_mask_final_vs_canon.png`: all changes against the canon.
- `tick_8x_canon_prev_final.png`: canon, previous final and new final at 8x. The `_boost` version has the darks lifted.
- `tick_8x_canon_editout_prev_final.png`: the same three, plus the editing-service output in second place.
- `print_2x_canon_prev_final.png`: the print at 2x, in the same three versions.
- `chest_1x_canon_prev_final.png`: the chest at 1x, in the same three versions.
- `face_canon_vs_final.png`: the face, canon next to the final.

## Honest flaws
- The fabric under where the old tick sat is inpainted over a strip about 2-3 px wide. Its grain is a touch smoother than the fabric around it. I could not see this at 8x with the darks lifted.
- The tick is sharper (bicubic) than the rest of the print (bilinear) by a level or two at its edges. It is blended over rows 674-677 and does not show at 1x or 2x.
- Nothing else in the front was touched, so the round-1 nits still stand: the faint lighter oval behind the print, the soft outward bend at his right hem corner, and the redrawn drag folds.
- The side views and the back passed review and were not changed.
