# BUILD_MOUTH: mouth variants MA ("more detail") and MB ("more detail + his look")

Owner, 10 Dec: "Can ya touch up his mouth too?" Built from MOUTH_SPEC.md. Everything was painted in code (numpy, scipy, PIL). No image model was used, so nothing was spent. No reference folders were opened, and nothing was written outside `new_body/detail/mouth/`. I looked at every view at 1x, 2x, 4x (Lanczos) and 8x (nearest), plus the head from the 900 px full figure.

## Files (all in new_body/detail/mouth/)
- `mouth_MA.png`, `mouth_MB.png`: full 1936x2903 RGB images on the **T7_E2** base. They differ from it only inside the mouth box (`measure/box.png`).
- `T8_E1_MA.png`, `T8_E1_MB.png`, `T8_E2_MA.png`, `T8_E2_MB.png`: the same patch on the round-4 T8 files.
  - Inside the box, T8_E1 and T8_E2 are identical to T7_E2 (checked).
  - Each T8 file differs from its own T8 base only in the mask pixels.
- `mouth_MA_4x.png`, `mouth_MB_4x.png`: 4x Lanczos crops of x 896-1004, y 406-472.
- `mouth_MA_mask.png`, `mouth_MB_mask.png`: full size, 255 where a pixel differs from T7_E2.
- `compare_now_MA_MB_{1x,2x,4x,8x}.png`: three panels each, T7_E2 (now) | MA | MB.
- The PNG chunks of every output are IHDR, IDAT and IEND only.
- Code is in `build/`:
  - `build_mouth.py OUTDIR` builds both variants;
  - `check.py OUTDIR` writes `checks.json`;
  - `view.py` and `zoom.py` make the look sheets;
  - `finalize.py` writes the files above.
- The final check numbers are in `build/checks_final.json`. The final build is `build/out3/`; `out1` and `out2` are earlier iterations.

## Method (both variants)
- **Tint.** Lip colour is a ratio tint over his own pixels, not a fill.
  1. Each layer is composited at 8x over a per-pixel skin reference: lit #FAE0D3 and shadow #D9A497, mixed by T5's own cel lightness `clip((blur(L,0.8)-185)/37,0,1)`.
  2. The result is area-averaged to 1x.
  3. The ratio to the reference multiplies T5's pixels.

  So his cel edges and grain stay exactly as painted.
- **Line protection.** Dark line pixels keep 75% of their own value (a "lineness" weight). The tint therefore does not lighten or move the line.
- **Fangs.** The fangs and their 1 px anti-alias ring are never painted. Tint fades to 0 over the 2 px next to them, which fixes the preview fault where the ring was tinted.
- **Matte limits pass.**
  - Raised chroma is capped at C* 25.6.
  - Brightening never goes above L* 92.5.
  - No raised channel goes above 252.
- **Box edge.** Changes fade to 0 over the outer 3 px of the box. 0 px change outside it, which fixes the preview's 12 and 108 px.
- **Locked in both:** the nose cel-shadow edge (x 930-942, y 412-428).

## MA: same expression, finished
Same line, same corners, same fangs. The layers follow spec §3:

| Area | What was painted |
|---|---|
| Upper lip | Cupid's bow: hu 4.6 / 4.1 / 4.9 at x 944.5 / 950 / 955.5, 0.9 at the corners. Soft top edge (erf, σ 0.6) and no outline. #EBB8AF lit / #CA8B83 shadow, opacity 0.78 in the middle to 0.40 at the corners, faded to 0 within 4 px of each corner. |
| Bow rim | #FBE5D9 at 0.35, x 941-962, lit side only. |
| Lower lip | Body #F5C7BD / #D6988E at 0.72. Roll #EDBFB4 / #CF9188 at 0.40. |
| Highlight | Matte, #FBDBD0 at 0.60 around (957, 435.4), tilted -5°. |
| Under-lip shadow | Lit side, #EDCABC at 0.42, x 951-985. |
| Philtrum | Groove #F6D8CC at 0.45 (x 950 to 949), plus a 0.30 ridge at x 954.5. |
| Corner pits | #B87C72 (his right), #CC9A8F (his left). |
| Line touch | The faint lit segment, x 954-969, was deepened in place along T5's own path toward #6E5D55. |

Both corner tips sit on fang pixels. The pits therefore reach only the few skin pixels outside the fang lock, which makes them very faint by design.

**MA measurements** (`checks_final.json`):

| Check | Result | Target |
|---|---|---|
| Changed pixels | 812, bbox x 910-994, y 415-448 | about 1,800-2,600 (see note 1) |
| Change outside the box | 0 | 0 |
| Change on the 517 fang px | 0 | 0 |
| Change on the nose lock | 0 | 0 |
| Line centroid, the 50 real-line columns outside the touch | max deviation 0.29 px | ±0.3 |
| Corner positions | unchanged | ±0.3 px |
| Line touch min L, x 954-969 | 138-146, from T5's 151-183 | 140 ±8 |
| Upper-lip core ΔE vs T5 | ΔE76 11.5 (ΔE2000 8.5) | 6-12 |
| Lower-lip core ΔE vs T5 | ΔE76 8.1 (ΔE2000 6.3) | 3-7: ΔE76 is 1.1 over (see note 2) |
| Highlight L* | 87.1, against 84.0 for the lower lip around it | lighter by 2-5 |
| Highlight vs lit skin | 87.1, below lit skin's 90.3 | never lighter than skin |
| Max chroma of changed px | 25.7 | ≤ 26 |
| Raised channels above 252 | 0 | 0 |
| Max L* of changed px | 92.51 (bow rim) | rim ≤ 92.5 |
| New px darker than L 55 | 0 | |
| Max ΔE2000 in the box | 12.4 | |

Note 1: 812 counts only real changes. The preview's 2,478 also counted pixels whose grain the flat-fill preview had smoothed away.

Note 2: the lower lip passes 3-7 in ΔE2000 but is 1.1 over in ΔE76. The spec does not say which ΔE it means.

**Look:**
- At 4x and 8x: a defined soft matte upper lip with a visible bow, and a faint, fuller, lighter lower lip with a soft matte sheen. The faint upper-lip stretch is now carried by the line.
- No outline, no gloss, same expression.
- At 1x and 2x the difference is small: the mouth reads a little more finished and pinker.

## MB: closed sly lopsided half-smirk, fangs kept
1. **One vertical warp, column by column,** moves T5's line, lip shading and both fang units together, using `geom.delta`.
   - Per column, the rigid band runs from yA-7 to yA+20.
   - Above it, skin is compressed into the space the lip leaves. Below it, skin is stretched to fill.
   - The map is monotonic and returns exactly to identity at y ≥ 415 (and ≥ 429 under the nose lock) and at 3 px above the box bottom. There is no fold or ghosting, so the chin outline is never reached.
   - Horizontally, the shift is held past each corner and faded out over x 904-907 and x 994-997.
   - Resampling is cubic B-spline clamped to the two source neighbours, with no ringing. Against an 8x box average it keeps the fang walls and fill crisp: right fang fill ΔE 3.54 → 2.66.
2. **Flick (his left).** A cubic Hermite from the root (989.0, on the warped line, tangent to it) to the tip (995.5, 423.3), with tip slope -1.3. The curve is smooth with no kink at 8x.
   - Width (FWHM): 2.6 → 2.4 (x 991.5) → 0.8.
   - Colour #5F4F47 → #8A6E64.
   - Opacity 0.95 → 0.80 → 0.35.
   - It is drawn by distance to the curve, so the width is perpendicular to the stroke.
3. **Tail (his right).** Level at y 438.0 from x 913 to 910, FWHM 2.4 → 0.7, #754942, opacity 0.9 → 0.35.
4. **Smirk dimple.** A soft #D8A89C crescent at 0.28 around (996.7, 425.7), for x ≥ 994. There is no pit on that side.
5. **Tone.** All MA layers re-run on the new path, with corner tips 910.0 and 995.5. On the smirk side the upper lip is ×(1-0.25k) and the lower lip ×(1-0.20k). His right pit is at (910.5, 438). The line touch is on the warped path. The moved fangs are locked against tint.

**MB measurements:**

| Check | Result | Target |
|---|---|---|
| Changed pixels | 3,174, bbox x 905-998, y 415-462 | 3,000-3,800 |
| Change outside the box | 0 | 0 |
| Change on the nose lock | 0 | 0 |
| His right corner | tip about (910.3, 438.0); level there is 437.38, so 0.6 px below | 0 to 1.5 below |
| His left corner | tip (995.5, about 423.4); level is 429.94, so 6.6 px above | +4.5 to +7.0 |
| Asymmetry between the corners | 7.2 px | ≥ 5 |
| Clear line past the fang | about 3 px on his right (fang outer edge x 913, tip 910), 5 px on his left (fang edge x 990, tip 995.5) | 3 / 5 |
| Gap between fang and line | none on either fang (checked by eye at 8x, not measured) | none |

**Fang checks (T5 → MB):**

| | Left fang (his right) | Right fang (his left) | Limit |
|---|---|---|---|
| Tip | (924, 458) → (924, 454) | (980, 451) → (980, 448) | |
| Outline min L | 65 → 66 | 75 → 78 | ±10 |
| Wall width | 2.58 → 2.50 px | 3.33 → 3.50 px | ±0.3 |
| Fill ΔE76 | 1.9 | 2.7 | ≤ 3 |
| Pixel count | 167 → 177 (+6.0%) | 214 → 225 (+5.1%) | ±6% |

The left fang is right at the ±6% limit. Its outer wall is about 2 px longer because the shear lifts its outer top 6.3 px and its tip only 4.3 px: that comes from the spec's geometry, not from blur.

**Pixels from T5 that went over a limit:**
- 4 px darker than L 55 at (926-927, 437-439).
- 120 px with a channel above 252.
- Chroma 27.9 on the moved line at x 930-934.

All of these are T5's own pixels moved by the warp (the fang top, the line, and lit skin grain), not new paint. The new tone itself stays within C* 25.6, L* 92.5 and 252.

**Look:**
- At 1x, 2x and on the 900 px figure: a closed, sly, lopsided smirk. His left corner curls up, his right sits flat, and the droop and sulk are gone. The fangs are present and it is not a grin.
- At 4x and 8x: the flick reads as his own line curling (same colour and width at the root, tapering), not a pasted tick. Both fangs are the same fangs, sheared to hang from the level line.
- The his-right tail adds a short clear stretch of line past the left fang.

## Left for the checkers and readers
- Spec §5 calls for the independent likeness/craft and character-fit checkers and the blind vibe read on MA vs MB. None of these were run in this build step.
- MB tuning windows if asked: his left corner +4.5 to +7.0 (now +6.6); FLICK 4.0-5.5; XE 994.5-996.5. Set them through the geom.py env vars MB_FL, MB_XE, MB_RIN and MB_RF, then re-run `build/build_mouth.py`.
