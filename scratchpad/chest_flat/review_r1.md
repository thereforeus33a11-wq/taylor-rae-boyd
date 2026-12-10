# Chest-flat adversarial review, round 1 (8 Dec)

Reviewed: `chest_flat/final/clothed_{front,hisleft,hisright,back}.png` against the canon originals in `venice_help/turnaround/final/`. Every number below comes from my own crops and diffs (PIL/numpy/cv2). I did not rely on the editors' notes. My scripts and crops are in `chest_flat/review_r1/`. The evidence sheet is `chest_flat/review_r1/review_r1_sheet.png`.

## Verdict

| View | Result | Why |
|---|---|---|
| Front | **FAIL (minor; one local fix)** | The chest reads flat and everything outside the box is identical. The only blocker: the canon tick above the "S" is now detached from the S, with a stray speck (see the fix). |
| His left | **PASS** | Flat profile with an 8 px soft pec bow. Nothing else changed. Nits below (optional). |
| His right | **PASS** | Same as his left, and it matches his left. |
| Back | **PASS** | Byte-identical copy (same md5). No bust shows past the back silhouette. |
| Cross-view | **CONSISTENT** | The two sides agree within 1 px of bow and 2.6 deg of lean. The front shading agrees with the sides. |

## Integrity checks (all views)
- Every image is 1664x2496 RGB, the same as its original. The canon originals are untouched (front md5 939ed18b...). The back final has the same md5 as its original (98c11659...).
- Changed pixels (any change, inclusive coordinates):
  - **Front:** x 660-1013, y 618-833. 54,561 px, of which 11,363 change by more than 8 levels (x 665-1009, y 645-825).
  - **His left:** x 593-832, y 594-841. 39,367 px, of which 14,329 change by more than 8 levels.
  - **His right:** x 843-1055, y 569-814. 34,431 px, of which 12,095 change by more than 8 levels.
  - **Back:** 0 px.
  - These match the editors' reports exactly. Diff masks: `review_r1/dmask_*.png`. Overlays: `review_r1/ov_*.png` (yellow = changed, red = changed by more than 8 levels).
- SHA-1 crop checks, all IDENTICAL:
  - **Front:**
    - head, face, hair, all face piercings and choker (0,0,1664,600)
    - both arms and gloves (0,600,640,1700) and (1030,600,1664,1700)
    - midriff, navel skull, hips, jeans and boots (0,850,1664,2496)
  - **His left:**
    - head, face, piercings and choker (0,0,1664,590)
    - sleeve, arm and butt (840,0,1664,2496)
    - everything below the hem (0,845,1664,2496)
  - **His right:**
    - head, face, piercings and choker (0,0,1664,565)
    - sleeve, arm and butt (0,0,840,2496)
    - everything below the hem (0,818,1664,2496)
- The hips, butt and thighs are unchanged in every view.
- On his left, the only large changes outside the tee body are the neckline band and slits at y 650-673, which moved back with the chest surface. That is allowed upper-torso work. The hair strand and the sleeve are untouched.

## Front
**What passes:**
- At 1x, the bust is gone. There are no mound outlines, no under-curve shadow and no side bulges.
- The sides run straight into the hem corners. Tee body width:

  | y | Before (px) | After (px) |
  |---|---|---|
  | 770 | 373 | 345 |
  | 780 | 349 | 289 |
  | 790 | 294 | 285 |
  | 800 and below | unchanged | unchanged |

- No nipple-like blobs: a DoG search of the tee with the print masked finds nothing over 5 levels.
- The low-frequency shading is now one even lit band behind the print, darkening toward the hem. There is no under-curve crescent. See `front_lowfreq.png`.
- The seams at x about 690-700 and 980-1000 are invisible at 3x normal brightness (`front_Lseam.png`, `front_Rseam.png`).
- The neckline band, slits, thread spikes, sleeves, sleeve holes, hem hook/fang and hem corners are all original pixels.
- The letters keep their strokes and texture. Template match shows the print moved (+3,+2) at the first E, (-1,+2) at the S apex and (-3,+2) at the last E. The faint dash under R-A is kept.

**Blocker (FAIL reason): the S tick is detached.**
- Canon: the small light tick at x 895-903, y 668-675 joins the top of the S at about (902-905, 673-675). This is the "Ś" quirk in HIM_DETAILS.
- In the final, the S was warped by (dx -1, dy +2) but the tick was not.
  - It now floats 1-2 px above the S with a dark gap at y 674-675.
  - A separate stray light speck sits at x 905-907, y 673.
- At 8x it reads as a broken, jagged mark (`review_r1/front_Stick.png`, `front_Stick_3way.png`). The Venice output itself had a clean tick, so the damage came in during the print transplant. The notes say "letter quirks are exact", which is not true for this tick.

**Fix (deterministic, about 25x20 px, no API call):**
1. Work on a copy of `final/clothed_front.png`. In the box x 888-914, y 664-682, rebuild the tee background under the light strokes:
   - mask = luminance above 45, dilated 2 px;
   - inpaint (cv2.INPAINT_TELEA, radius 3), or fill with the median tee colour of the 3 px ring around the mask.
2. Take the original canon pixels from x 890-915, y 664-681. Shift them by (dx -1, dy +2) so they land at x 889-914, y 666-683.
3. Composite with alpha = clip((L_orig - 30) / 40, 0, 1), feathered 1 px. This restores the tick and its join to the S at the same offset as the rest of the S.
4. Check:
   - nothing changes outside x 886-916, y 662-686;
   - an ASCII or 8x crop shows the tick touching the S apex, as in the canon;
   - the rest of the proof still holds (changed box stays inside 660-1013 x 618-833).

**Optional nits (not blocking):**
- A faint lighter oval behind the print and slightly darker sides. Visible only with the darks lifted (`front_chest_boost.png`).
- On his right (image-left), the new side edge bends gently outward into the original hem corner at about x 697-703, y 795-805. Visible at 3x only.
- The drag folds at x 650-700, y 650-785 are redrawn in the same place, not the original pixels. They look in style.
- Pec softness from the front is barely there: 2-4 levels on black. That is acceptable for "slight softness", and the sides carry it.

## His left (PASS)
**Profile** (front contour per row, measured from the canon `clothed_hisleft.png` and the final):

| Measure | Before | After |
|---|---|---|
| Projection ahead of the neck–stomach chord, (803,560) to (669,870) | 90.3 px, max at y 721 | 26.6 px, max at y 678 |

- **Shape vs the chord from the tee front top (768,600) to the hem front (658,840):** +3.8, +7.7, +7.5, +8.3, +7.2, +4.0, +0.8, +0.7, +0.5, -0.7, -1.8, 0 (every 20 rows). That is an 8 px soft pec bow at y 640-700, then a straight fall to the hem.
- It is not concave or scooped: the largest inward deviation is 1.8 px.
- Lean is 24.6 deg from vertical. The hem stands about 11 px ahead of the stomach.
- **Edge style matches the canon:**
  - inside: dark core about 7 at 2 px, then the tee at about 25;
  - outside: light halo +18/+15 at 2-3 px. The canon's halo is identical, so it is not a composite halo.
- The rim band about 13-15 px inside the edge is the same as the canon's.
- The rebuilt background is clean at 1x. At 8x contrast there is slight streaking within about 25 px of the edge (`hl_bg8x.png`), which is invisible in normal viewing.
- No underbust fold, no side-bust curve and no leftover shading on the lower tee.

**Optional nits:**
- The neckline slits are squeezed sideways:

  | Slit | Before | After |
  |---|---|---|
  | 1 | (747,646), 16x15, 106 px | (766,646), 12x15, 62 px |
  | 2 | (778,660), 19x13, 80 px | (788,660), 13x13, 52 px |

  Both are still clearly lens-shaped torn slits with their thread spikes (`hl_slits.png`). If round 2 touches this view anyway, re-paste the canon slit shapes unsqueezed (source boxes x 745-765, y 644-662 and x 776-799, y 658-675), centred on the new centroids (772,653) and (794,666). Use a luminance-keyed alpha over the tee.
- The tee reads slightly boxy, with the hem standing about 11 px ahead of the stomach. This is consistent with his right, so leave it unless the user asks.

## His right (PASS)
| Measure | Before | After |
|---|---|---|
| Projection ahead of the neck–stomach chord, (875,550) to (973,860) | 89.8 px, max at y 695 | 25.7 px within the chest rows (max at y 800), 28.4 px including the untouched hem tooth at y 826 |

- **Shape vs the chord from (888,572) to (985,812):** +3.9, +6.8, +7.8, +8.7, +6.6, +4.5, +1.4, +0.3, +0.2, +0.2, +0.1, 0. That is an 8.7 px soft pec bow at y 612-672, then straight. It is not concave.
- Lean is 22.0 deg. The hem stands about 12 px ahead of the stomach.
- **Edge style matches the canon:**
  - inside: core 5 at 2 px, then a rim at about 30 at 6-7 px;
  - outside: halo +19 at 2 px. The canon's halo is identical.
- The strap and neck junction at x 860-900, y 560-600 is clean (`hr_strap.png`).
- The join into the original hem tooth at y 812-815 is smooth.
- The rebuilt background is clean at 1x. At 8x contrast there are faint arc streaks (`hr_bg8x.png`), which are invisible in normal viewing.

**Nit:** low on the tee front (about x 905-970, y 755-805), the tee is about 10 levels darker (lum 14-16) than the upper chest (25-29). The canon has the same tone there, and the editor left it alone. With the darks lifted (`hr_inner_boost.png`) it shows as a soft shadow band. At normal brightness it reads as the tee in shadow near the hem, not as an underbust fold. Not blocking.

## Back (PASS)
- Unchanged (same md5).
- Under the sleeves, the tee sides taper with no bust bulge:

  | y | Left x | Right x |
  |---|---|---|
  | 760 | 681 | 958 |
  | 800 | 695 | 946 |
  | 840 | 720 | 944 |

## Cross-view consistency (CONSISTENT)
- **Sides vs each other:**

  | Measure | His left | His right |
  |---|---|---|
  | Pec bow (px) | 8.3 | 8.7 |
  | Bow location (y) | 640-700 | 612-672 |
  | Lean (deg) | 24.6 | 22.0 |
  | Hem ahead of stomach (px) | 11 | 12 |
  | Projection vs the neck–stomach chord (px) | 26.6 | 25.7 |

  The bow on his right sits higher because his right neckline is higher (the strap), which matches the canon design.
- **Front vs sides:** the front shows only a faint pec cue and an even lit band, which agrees with an 8 px profile bow.
- **Front vs back:**

  | Measure | Front (px) | Back (px) |
  |---|---|---|
  | Tee body width, y 790 (edited row) | 285 | 257 |
  | Tee body width, y 820 (untouched row) | 260 | 249 |
  | Tee body width, y 840 (untouched row) | 253 | 224 |

  The front was already wider than the back at the rows nobody touched, so the gap is from the original drawing, not from this job. The edit narrowed the front at y 770-790.
- No view still reads as a bust at normal distance (`full_front.png`, `full_hisleft.png`, `full_hisright.png`).

## Round 2 work order
1. **Front only:** the S-tick fix above. Keep the 1x proof set: changed box, diff mask, identical-crop SHAs, and a before/after 8x crop of x 885-915, y 660-690.
2. **His left (optional, only if touched anyway):** re-paste the slits unsqueezed as described.
3. No changes to his right or the back.
