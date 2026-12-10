# Chest-flat adversarial review, round 2 (8 Dec)

Reviewed: `chest_flat/final/clothed_{front,hisleft,hisright,back}.png` against the canon originals in `venice_help/turnaround/final/`. Every number below comes from my own crops and diffs (PIL/numpy/cv2). I did not rely on the editors' notes or proof files. My scripts and crops are in `chest_flat/review_r2/`. The evidence sheet is `chest_flat/review_r2/review_r2_sheet.png`.

## Verdict

| View | Result | Why |
|---|---|---|
| Front | **PASS** | The chest reads flat. There are no bust outlines, no underbust curve and no side bulges. The round-1 blocker is fixed: the S tick joins the S again and the stray speck is gone. Nothing outside the tee front panel changed. |
| His left | **PASS** | Flat profile with a 9.4 px soft pec bow. It is not concave. Nothing outside the chest/tee/upper-chest box changed. |
| His right | **PASS** | Flat profile with an 8.1 px soft pec bow. It is not concave and it matches his left. |
| Back | **PASS** | A byte-identical copy of the canon. No bust shows past the back silhouette. |
| Cross-view | **CONSISTENT** | Both sides have the same bow within 1.3 px and the same chord-relative shape. The faint front pec cue agrees with an 8-9 px profile bow. |

No view fails, so there are no required fixes. The optional nits are listed at the end.

## Integrity (all views)
- **Size and mode:** every final is 1664x2496 RGB, the same as its canon.
- **Canon untouched:** the canon md5s are unchanged (front 939ed18b..., back 98c11659...).
- **Back:** the final has the same md5 as the canon, so 0 pixels changed.

**Changed pixels, final vs canon** (my diffs, inclusive coordinates):

| View | Any change: box | Pixels | Over 8 levels: box | Pixels |
|---|---|---|---|---|
| Front | x 660-1013, y 618-833 | 54,597 | x 665-1009, y 645-825 | 11,384 |
| His left | x 593-832, y 594-841 | 39,367 | x 626-824, y 595-840 | 14,329 |
| His right | x 843-1055, y 569-814 | 34,431 | x 854-1023, y 570-813 | 12,095 |
| Back | none | 0 | none | 0 |

- **Front:** the counts are 36 any-change and 21 over-8 pixels above round 1. That is the tick fix, inside x 887-915, y 667-686.
- **Diff overlays:** `review_r2/ov_*.png` (yellow = changed by 1-8 levels, red = changed by more than 8). On the front, the change covers only the tee front panel and the print. The neckline band, slits, sleeves and torn hem are outside it.

**SHA-1 crop checks:** all IDENTICAL except the one row marked below. Details are in `review_r2/shas.json`.

| View | Crop | Box |
|---|---|---|
| Front | head, face, all face piercings, choker | (0,0,1664,600) |
| Front | his right arm and glove | (0,600,640,1700) |
| Front | his left arm and glove | (1030,600,1664,1700) |
| Front | midriff, navel skull, hips, jeans, boots | (0,850,1664,2496) |
| Front | neckline band | (640,560,1060,617) |
| Front | image-left sleeve | (560,600,659,840) |
| Front | image-right sleeve | (1014,600,1120,840) |
| Front | hem band | (640,834,1060,880) |
| His left | head, face, piercings, choker | (0,0,1664,594) |
| His left | sleeve, arm, butt | (833,0,1664,2496) |
| His left | below the hem | (0,842,1664,2496) |
| His left | background in front | (0,0,593,2496) |
| His right | head, face, piercings, choker | (0,0,1664,569) |
| His right | sleeve, arm, butt | (0,0,843,2496) |
| His right | below the hem | (0,816,1664,2496) |
| His right | background in front | (1056,0,1664,2496) |
| Back | whole image | (0,0,1664,2496) |

The exception is his left, crop (790,540,850,640):
- I checked it because the red hair strand hangs there. It differs, but only at x 790-801, y 598-639, by at most 11 levels. Those pixels are upper-chest skin and freckles that moved back with the neckline.
- The strand itself, at about x 804-824, y 575-610, is visually identical at 7x (`hl_strand7x.png`). No red-hair pixel changed.

Pixel classes changed by more than 8 levels:
- No red-hair pixel changed in any view.
- On the front, skin changed in 12 px only, at x 665-672, y 770-779. That is the antialiased edge where the old bust overlapped the arm line.
- The hips, butt, thighs and jeans are byte-identical in every view.

## Front (PASS)
- **1x read:** the tee lies flat (`front_chest_1x.png`).
  - The two mound outlines, the rounded highlights and the underbust "smile" curve at about y 795-810 are gone. With the darks lifted 4x, only a few short horizontal hem-stitch dashes remain at y about 810. The canon has the same dashes (`front_hem3x_boost.png`).
- **Side edges:** both sides taper smoothly into the original hem corners.

  | y | 770 | 780 | 790 | 800 | 810 | 820 |
  |---|---|---|---|---|---|---|
  | His right side (image-left), x | 693 | 694 | 696 | 697 | 706 | 708 |
  | His left side (image-right), x | — | — | 984 | 979 | 973 | 970 |

  - The side lines are not scooped.
  - A thin wedge of background now opens between the image-left sleeve tip and the torso from y about 770. That is the correct result of a narrower torso.
  - The edge halo is about 200-207 against a background of 176. That is the same halo style as the canon edges (`front_Lside4x.png`, `front_Rside4x.png`). There is one 229 px at the very tip of the wedge (x 692, y 770). It is invisible at 1x.
- **Shading:** I blurred the tee luminance with the print masked out (`front_lowfreq.png`).
  - The result is one central lit oval behind the print that falls off evenly to the sides and the hem, like a cylinder torso. There are no two lobes and no lower crescent.
  - Peak 29 at the centre, 13-16 at the sides and hem. The canon peaked at 31.
- **Print:** all five letters are intact, with the strokes and texture of the canon (`front_print2x.png`).
- **S tick (the round-1 blocker): fixed.** Connected components of luminance > 60 in x 884-920, y 660-692:

  | Version | Components | What they are |
  |---|---|---|
  | Canon | 1 | the S and tick together |
  | Previous final | 3 | the detached tick, a speck at (905,673), and the S |
  | This final | 1 | the S and tick together |

  The tick's peak brightness is 147, the same as the canon. The join has the same small dip as the canon, offset about +1 px down, the same as the rest of the S (`front_tick6x.png`, `front_tick6x_boost.png`).

## His left (PASS)
- **Profile:** front contour per row from my own background segmentation. Chord from the tee top front to the hem front: (768,600) to (662,835).
  - Lean is 24.3 deg, the same as the canon.
  - The largest forward deviation is +9.4 px at y 677, which is the soft pec. The canon bust was +69.8 px at y 725.
  - The largest inward deviation is -0.8 px, so it is not concave.
  - Deviation every 15 rows: 0, 3.9, 5.9, 7.9, 7.2, 9.3, 8.6, 7.0, 4.4, 2.8, 1.2, 1.4, 1.6, 1.0, 0.3, 0.5.
- **Smoothness:** the largest second difference of the contour is 2 px (the canon's is 3). There are no kinks or jogs.
- **At 1x** (`hl_chest_1x.png`): the bust is gone and the tee falls nearly straight to the original torn hem. The neckline, its two torn slits with their thread spikes, and the hem are all present.
- **Tee interior:** with the darks lifted 4x (`hl_inner_boost4.png`) the tone is even, 20-23 down to the hem. There is no underbust band.
- **Rebuilt background:**
  - The mean is within 2 levels of the untouched background next to it.
  - Fine grain matches (high-pass std at sigma 1.5: 0.42 vs 0.39).
  - At 6x contrast there are faint streaks within about 25 px of the edge, and no ghost of the old bust outline (`hisleft_bg6x.png`). They are invisible at normal brightness.

## His right (PASS)
- **Profile:** chord (890,575) to (985,812).
  - Lean is 21.8 deg (the canon's is 21.6).
  - The largest forward deviation is +8.1 px at y 643. The canon bust was +71.6 px at y 686.
  - The largest inward deviation is -1.3 px.
  - Deviation every 15 rows: 0, 2.8, 4.6, 6.5, 7.4, 7.4, 6.4, 5.5, 3.6, 0.8, 0.8, -0.1, -0.1, -0.2, -0.2, 0.8.
- **Smoothness:** the largest second difference is 1 px.
- **At 1x** (`hr_chest_1x.png`): flat. The strap and neck junction and the join into the original hem tooth are clean (`hr_top2x.png`, `hr_bot2x.png`).
- **Tee interior:** the tone goes from about 28 at y 660-730 to about 16 at y 760-800, a 10-level ramp over about 25 rows. The canon has the same ramp in the same rows.
  - There is no edge and no curve, and the silhouette above it is straight, so at 1x it reads as the lower tee in shade, not an underbust fold.
  - It is visible only with the darks lifted (`hr_inner_boost4.png`).
- **Rebuilt background:** the mean is within 1 level of the untouched background. Fine grain matches (0.39 vs 0.38). At 6x contrast there are faint arc streaks (`hisright_bg6x.png`), invisible at normal brightness.

## Back (PASS)
- Byte-identical to the canon.
- The tee sides under the sleeves taper with no bulge. Body width per row:

  | y | 760 | 790 | 830 |
  |---|---|---|---|
  | Width (px) | 279 | 259 | 245 |

- See `full_back.png`.

## Cross-view consistency (CONSISTENT)
| Measure | His left | His right |
|---|---|---|
| Pec bow (px) | 9.4 | 8.1 |
| Bow peak, rows below the tee top | 77 | 68 |
| Lean (deg) | 24.3 | 21.8 |
| Lean in the canon (deg) | 24.3 | 21.6 |
| Inward deviation (px) | -0.8 | -1.3 |

- The two sides agree within 1.3 px of bow. The lean difference comes from the canon drawing, not from this job.
- **Front vs sides:**
  - The front carries only a faint, even pec cue on black, which agrees with an 8-9 px profile bow.
  - The front tee body is about 288 px wide at y 790, down from 296. The sides show no lateral bust either.
- **Front vs back:** at the rows nobody edited (y 820), the front tee is 262 px wide and the back is 251. The canon drawing already had that gap.
- **Half-scale torso sheet** (`final_torsos_half.png`): all four views read as the same flat-chested slim man in the same cropped tee.

## Optional nits (not blocking; for the user or a later pass)
1. **Sides, boxy hang:** the original hem was kept, so it stands about 11-12 px ahead of the stomach. In profile the tee reads a little boxy and tented toward the hem. Both sides match, so leave it unless the user wants the hem to hug the stomach.
2. **His left, slits squeezed:** the two neckline slits at about (766,646) and (788,660) are narrower than the canon (`hl_slits6x.png`). They are still clearly torn lens-shaped slits with their thread spikes.
   - If this view is touched again, re-paste the canon slit shapes unsqueezed: source boxes x 745-765, y 644-662 and x 776-799, y 658-675.
   - Centre them on the current centroids, using a luminance-keyed alpha.
3. **His left, rim band:** a faint lighter band runs 10-15 px inside the new front edge. It is left over from the old bust rim light and reads as the tee's lit edge.
4. **Front, faint shading:**
   - A faint lighter oval behind the print and slightly darker sides show only with the darks lifted 3-4x (`front_chest_boost3.png`).
   - The pec cue from the front is 2-4 levels on black, so it is barely there. The sides carry the softness.
5. **Front, other leftovers** (unchanged from round 1, not visible at 1x):
   - The drag folds at x 650-700, y 650-785 are redrawn in the same place, not the canon pixels.
   - The image-left edge bends gently outward into the original hem corner at y about 800.
6. **Rebuilt background on the sides:** it has slightly more mid-frequency variation than the untouched background (high-pass std at sigma 8: 1.75 vs 0.96). It shows only at 6x contrast.

## Round 3 work order
None required. All four finals can go forward as the new flat-chest canon. The HIM_DETAILS chest text still says the old chest; updating it is the separate text-patch job.
