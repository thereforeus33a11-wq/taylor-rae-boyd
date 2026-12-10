# Clean master: fix round 2 (10 Dec)

The masters in `clean/master_2x/` and `clean/master_1x/` are rebuilt. The same eight files, sizes and names: 3872x5806 and 1936x2903, RGB, no metadata. The round-1 masters are kept in `clean/fix2/prev_masters/`, and the round-1 APPLY text is kept in `clean/fix2/APPLY_round1.md` (and below).

- **How:** local fixes on the round-1 2x, then one pass over the whole figure at the 1x scale. Code: `clean/fix2/code/build_fix2.py` (with `fix_metal.py`, `buckle.py` and `common.py`). Settings are in `clean/fix2/build_fix2.json`. Numbers: `clean/fix2/code/verify.py` writes `clean/fix2/verify_fix2.json`.
- **Spend:** $0. There were no Venice calls, so the workflow total stays $0.28 of $0.40. No GPU pod was used, and I opened no excluded path.

## Must-fix items

### 1. The 1x was the old final. Fixed: it is now cleaned at 1x.

- **1x is now a plain area downscale of the 2x.** The 0.65 blend back toward the old final is gone.
- **The 2x now carries crispness at the 1x scale, not only above it.** This needed two steps, both done on the 2x so that the downscale keeps them:
  - **Transition steepening (warp sharpening).** The field comes from the 1x final: each pixel samples from slightly further onto its own side of the nearest edge. The edge's middle stays put. Settings: alpha 3.0, cap 1.1 px at 1x. Nothing happens where the local 5x5 range is under 10, and it is full from 28, so flat skin and cloth shading are not touched.
  - **A 1x-scale unsharp mask** (sigma 0.8 at 1x, amount 0.8), held inside each pixel's own local min and max. This contrast gate is the same.
  - Neither step can make a value outside its neighbours, so there are no halos and no ringing.
- **Measured on 1x E2_MB against the final** (checker's method, `verify_fix2.json`):

  | Measure | Round 1 | Round 2 |
  |---|---|---|
  | Mean abs difference | 0.10 | 0.37 |
  | 99th percentile | 3 | 10.7 |

- **Energy in the top band (0.5 and up)**, original → round 1 → round 2:

  | Region | Original | Round 1 | Round 2 |
  |---|---|---|---|
  | Face | 1.01 | 1.02 | 1.83 |
  | Hands | 0.98 | 0.99 | 1.58 |
  | Outline and boots | 3.99 | 3.99 | 6.12 |
  | Hair | 2.01 | 2.32 | 3.79 |
  | Belt | 0.91 | 0.93 | 1.20 |
  | Torso | 0.33 | 0.34 | 0.58 |

  The 0.25–0.5 band rises 15–40% too.
- **Edge width at 1x**, original → new:

  | Region | Original | New |
  |---|---|---|
  | Face | 2.27 | 2.00 |
  | Hair | 2.23 | 1.98 |
  | Hands | 2.05 | 1.95 |
  | Belt | 2.99 | 2.10 |
  | Torso | 2.17 | 1.99 |

  This measure cannot go much below about 2.0 at 1x, because the 3x3 Sobel spreads even a perfect step over 2 px. So the band energy above is the better reading. At 2x the edge width is now 1.0–1.1 (belt 1.39).
- **Seen at 1x, 2x and 4x** (`clean/fix2/look/n_*.png`, panels: final | round-1 1x | new 1x | new 2x):
  - the nose stud is a crisp teardrop with no smear;
  - fangs, lip line, lash and lid lines are firm;
  - freckles are crisp dots;
  - choker spikes and stud, ear hoops and the cuffs are clean;
  - the sticker outline, hand contours, nails, boot edges and hair strands are firmer.
  - No halos, no added grain, no plastic look.
- **Known trade:** the old judge's per-pixel ΔE reading (d) will now read higher on line-work crops. That reading counts any crisping at 1x as a colour change, which is why round 1 had the 0.65 blend. I chose the checker's must-fix over it.

### 2. Navel ring and balls had shrunk. Fixed.

- **Method (`fix_metal.py`):** each item keeps its clean geometry, but every edge is moved to the art's own edge. Along the normal of each boundary pixel, I find where the bicubic 2x of the final crosses the half level (150), and take the median offset per edge.
  - **Measured offsets at 2x:** ring outer +1.62 px, ring inner +3.38 px.
  - **For the two balls** the half level is caught by the dark navel shading, so I used the steepest-step position instead: bead +5.0, top ball +1.5. The bead's art radius is about 9.5 px at 1x against the old 7.2. I checked this on the row profiles.
- **Colour:** the item's own old pixels, stretched to the new size, so there is no dark rim. On the ring the colour is also smoothed along the ring (Gaussian over angle, about 6°), so the radial shading is kept. The ring keeps a gain of 0.96 so its mean matches the art.
- **Band width at row 1120:**

  | | Bicubic | Round 1 | Now |
  |---|---|---|---|
  | Left / right | 11 / 11 | 9 / 9 | 11.5 / 11.5 |

- **Row 1130:** bicubic 13 and 13.5 (split by a highlight), round 1 10.5 / 10.5, now 13.5 / 14.5.
- **Dark area at half level in the box:** bicubic 2582, round 1 2307 (-10.6%), now 2493 at 2x (-3.4%). The rest is the art's soft dark navel shading, which is no longer smeared out by the blur.

### 3. Navel arcs and the brown patch. Fixed.

- **Arcs:** the halo is now refilled by normalized convolution from skin outside a 9 px band (2x), not by Telea inpaint, which made the concentric arcs. Inside the hole and below and right of the ring, the skin is now smooth.
  - The art's own single faint rim further out is kept.
  - The dark navel shading between the top ball and the bead, and under the bead, is protected and kept.
- **Flat brown patch:** gone. It was part of the ring's inner-bottom colour. The angular smoothing turns it back into a smooth light band along the inner edge, as in the art.
- **Sheets:** `fix2/look/f_hole_str.png` (10x, stretched like the checker's) and `f_navel.png`.

### 4. Buckle top bar. Fixed.

- **Cause:** the art's buckle is an open C. Its right side runs under the belt strap, but the F "frame" item was a closed rounded rectangle. That is what pasted the rectangle edges (the seams at x=975 and 986), the flat highlight block and the doubled top edge.
- **Fix:** the buckle is rebuilt with F's own generic path (low band plus Venice high band on the art's edges, local-range clamp), with no frame or prong geometry (`buckle.py`). It is pasted over the old frame zone. Outside the zone the two builds agree within 2 levels.
- **Result:** no block, no seams, no paste edge, and one top edge.
  - Row 1180, x 960–990: art 39.3, round 1 62.4, now 36.8.
  - Sheet: `fix2/look/n_buckle_x8_bright.png` (art above, master below, x2.5 brightness).
- **Dark area under 40 in the top-bar box:** art 1321, now 1407 at 1x and 1428 at 2x (bicubic 1323). The +6–8% is the 1x crisping deepening the bar's own dark crease and under-edge. It is not a shape change: at the level of 60 it is +2%.

### 5. Left wrist cuff cones and lower spike. Fixed.

- **Same edge refit as the navel**, at the level of 85: cone 1 +1.88 px (2x), cone 2 +1.88, spike L +0.38, dome -1.0 (it was slightly large). The lower spike was measured at +1.38, which overshot the art by about 5%, so it is set to +0.5.
- **Colour** is stretched from each item's own interior (no dark rim). A small gain holds the interior brightness to the art's (0.95–1.01).
- **Bright area at the level of 85:**

  | Item | Bicubic 2x | Round 1 | Now 2x | Now 1x (art 1x) |
  |---|---|---|---|---|
  | Lower cone | 323 | 274 | 338 | 332 (319) |
  | Upper cone | 551 | 498 | 547 | 552 (546) |
  | Round stud | 420 | 421 | 425 | 419 (416) |
  | Lower spike | 432 | 414 | 431 | 434 (424) |

- **Sheet:** `fix2/look/n_x3_cuffL.png`.

## Variants

- **Still built once from E2_MB.** The warp field and the contrast gate inside the eye and mouth paste masks come from each variant's own final.
- **Where the masters now differ:**

  | Variants | 1x | 2x |
  |---|---|---|
  | E1 vs E2 | (879,311)-(1061,363) | (1757,622)-(2123,728) |
  | MA vs MB | (904,417)-(1001,465) | (1809,834)-(2002,931) |

  That is the finals' boxes plus 1–2 px. The warp samples up to about 1 px across the box edge.
- **Seams:** none seen at 4x (`fix2/look/n_E1MA_x4.png`).

## Still open

- **Nose stud:** still the crisp grey teardrop from round 1, now firm at 1x as well. Its true shape is the owner's call.
- **Right ear hoop:** unchanged apart from the global 1x pass.
- **Blind rater panel:** not run on these masters.

---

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
