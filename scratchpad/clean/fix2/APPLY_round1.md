# Clean master: apply step, fix round 1 (10 Dec)

## Result: masters built

| File | Size |
|---|---|
| `clean/master_2x/final_E1_MA_2x.png`, `final_E1_MB_2x.png`, `final_E2_MA_2x.png`, `final_E2_MB_2x.png` | 3872x5806, RGB, no metadata |
| `clean/master_1x/final_E1_MA_1x.png`, `final_E1_MB_1x.png`, `final_E2_MA_1x.png`, `final_E2_MB_1x.png` | 1936x2903, RGB, no metadata |

- **Method:** F, which is method E with the fixes below. Code is in `clean/master_work/code/` (`run_F.py`, `f_parts.py`, `build_master.py`). Settings and the item list are in `clean/master_work/build_info.json`, and the build log is `master_work/build_log.txt`.
- **Not yet done: the blind rater panel**, parts (a) to (c) of the bar. I cannot rate my own work blind, so this still needs an outside check. The old panel set in `clean/judge_E` holds E crops, not F, so it would need rebuilding from `master_work/master_crops/`.
- **Spend:** $0.18 in this step, 9 Venice upscale calls at $0.02 each, all logged in `new_body/spend.jsonl` with the tag `clean-master`. The workflow total is now **$0.28 of the $0.40 cap**. The balance after the calls was $128.06, well above the $25.30 floor.
- **No GPU pod was used.** I opened no excluded path.
- The previous APPLY (method E, not applied) is kept in `master_work/APPLY_round0_E.md`.

## Variants: the rule is kept

The shared art is built once from `final_E2_MB`. The E1 eyes and MA mouth are built once from `final_E1_MA`, using its own Venice tile, and are pasted only inside the boxes where the finals differ. I checked the pixel diffs of the masters:

- **E1 vs E2** differ only inside 881,313 to 1059,361 at 1x (4601 px), and inside 1762,626 to 2119,723 at 2x.
- **MA vs MB** differ only inside 905,417 to 999,463 at 1x (3071 px), and inside 1810,834 to 1999,927 at 2x.

These are the same boxes as the four current finals.

## Must-fix items, one by one

1. **No master existed.** Now built, as listed above.

2. **Colour failed the per-pixel reading on c1 and c2.** This is fixed, and both readings now pass. I measured it with the judge's (d) script, unchanged except that it reads crops cut from the real master files (`master_work/code/measure_d_F.py`, `master_work/master_crops/measure/metrics_d.json`):

   | Crop | IoU 1x / 2x | Edge shift (px) | New chains / blobs | dE00 worst region, per pixel | dE00 worst region, of region means | (d) |
   |---|---|---|---|---|---|---|
   | c1 face | 0.9999 / 0.9999 | 0.14 | 0 / 0 | 2.14 | 0.45 | pass |
   | c2 ears and choker | 0.9992 / 0.9997 | 0.14 | 0 / 0 | 2.65 | 0.20 | pass |
   | c3 hand and cuff | 0.998 / 0.9997 | 0.10 | 0 / 0 | 2.19 | 0.58 | pass |
   | c4 belt and navel | 0.9991 / 1.0 | 0.17 | 0 / 0 | 1.81 | 1.37 | pass |
   | c5 boot | 0.9986 / 0.9999 | 0.09 | 0 / 0 | 0.97 | 0.40 | pass |

   Two things fixed it:
   - **A contrast floor on the Venice detail.** Venice detail is now used only where the original's local range (5x5 at 1x) is at least 16 levels, at full weight from 32.
   - **The 1x master is the area downscale of the 2x, held to the original.** The rule is 1x = original + 0.65 x (downscale - original). A plain downscale (k = 1) would fail per pixel: 3.26 on c1, 4.06 on c2 and 3.33 on c3, plus one 8 px new edge chain on c2. That is because the per-pixel reading counts any crisping of 1x line work as a colour change.

   This is a deliberate trade. The 2x master carries the full crispness, and the 1x master carries 65% of the gain.

3. **Weak areas from the last APPLY:**
   - **Navel ring and balls:** now crisp-edged. The metal halo was being inpainted from the item's own dark interior, which smeared a soft dark ring back around each new edge. It is now inpainted only from outside the item, with a wider halo on skin: 5 px at 2x, and 7 px for the navel ring. There are still faint pale arcs under the ring and inside its hole. Those are the art's own light rim on the skin, so I kept them.
   - **Brow stud:** crisp edge, and the faint light ring is gone (same halo fix).
   - **Buckle corner highlights:** each highlight is now capped at the mean brightness of the art's own highlight core, and at the art's total highlight light. The prong and bottom highlights now peak at 119 and 105 (the original has 119 and 102), against E's 134 and 132. The top-left corner reads close to the original.
   - **Outline band:** now crisp. C's two-colour edge re-render runs only on the transition pixels inside the band and its two edges, keeping each edge's half-way point in place, so the IoU holds (table above).
   - **Skin by the nose and mouth:** the streaks are mostly gone because of the contrast floor. The trade is that the lower-lip light area stays as soft as the original.
   - **Nose stud: still the same plain grey teardrop, now with a clean crisp edge.** Its true shape (stud, hoop or faceted) **is the owner's decision.** I did not change its shape.

4. **Full figure:**
   - **Venice:** 8 tiles of 700 px (the face tile is 700x718 and the boot tile 700x889) with at least 48 px overlap cover every figure pixel (`master_work/venice/plan.json`, `raw_t*.png`). There is one more tile for `final_E1_MA` on the face tile's box.
   - **Venice output:** these large tiles come back more conservative than trial B's small crops. There is less redrawing (no reshaped nose stud), but they are slightly less crisp.
   - **Metal outside the five crops:** the right wrist cuff was the only metal outside the crops. I measured it at 6x on a grid: 2 dome studs at 1535.3,1199.3 and 1493.2,1228.6 (about 8.3 px radius), plus 2 side spikes. They are rebuilt with the same metal step. I found no other metal: the jeans show no rivets or button outside the buckle.

## What I looked at

Sheets are in `clean/master_work/look/`, original vs master:
- 1x: `x05_full.png`, `x1_upper.png`;
- 2x: `z2_hair`, `z2_tee`, `z2_jeans`, `z2_boots`, `z2_rhand`, `z2_lhand`;
- 4x: `z4_rcuff`, `z4_eye_E1`, `z4_mouth_MA`, `z4_outline`;
- 8x: `z8_iris`, `z8_lash`, `z8_nails`, `z8_earstud`.

Crop sheets against E are in `master_work/trial_F/`: `z4_navel`, `z4_buckle`, `z4_cuff`, `z4_choker`, `z8_brow`, `z8_nose`, `z4_mouth`, `z2_face`.

**Seen as cleaner, same design:**
- lash, lid and brow lines, the iris edge and catchlight, and the fangs;
- hair strand edges and the outline band;
- choker spikes and stud, both cuffs (studs, spikes and dome), the ear hoops, brow stud and navel ring;
- belt and buckle edges, the jeans seams and pocket stitching, the boot edges, and the nail tips.

The face, expression, freckles, flush, body shape, pose, clothes and colours are unchanged at 1x.

**Still to note:**
- **At 1x** the gain is real but modest (65% of the 2x gain, see item 2).
- **Above the E1 left eye**, the art's faint lid-crease line is now a clearer thin line. It is the original's own line, sharpened, not a new one.
- **Small pale arcs** remain around the navel top ball and bead. They come from the art's light rim.
- **The large Venice tiles** give slightly less crisp detail than the small trial-B tiles did. The fix for that would be more, smaller tiles, which needs budget: $0.12 is left of the cap.
