# Detail pass, round 4 (fixes): T8

## Files (all in new_body/detail/v4/)
- `T8_E1.png`, `T8_E2.png`: the final images, 1936x2903 RGB. Their PNG chunks are IHDR, IDAT and IEND only. They come from the round-4 build plus fix round 1 (`r5/build5.py`).
- `detail_before_after.jpg` (2400x6175): T5 against **T8_E2**. E2 is shown because it fits his heavy-lidded, bored, smug look. Rows: full figure, face, shoulder and arm (image left), abdomen, hand (image left).
- `eyes_options.jpg` (2400x3789): the eyes at 4x, labelled "Now", "E1 · more detail" and "E2 · more detail + his look". Below them are the three faces at portrait size, all on the T8 skin.
  - "Now" is T8_E1 with the 2,748 eye-paint pixels put back to T5. It is T5's eyes on the T8 skin.
  - Inside the protected eye boxes it equals T5, except for 148 px at y 366-371. Those are the fix-4 cheek pixels, which the T8 skin should show.
- Code:
  - `sheets/sheets8.py` is `v3/T7work/sheets7.py` pointed at T8. The lead-only round_compare sheet was dropped.
  - `work/build4.py` and `r5/build5.py` are the build.
- Look views of the sheets are in `sheets/look/`.
- No sheet contains the owner's references or any crop of them. The reference folders were not opened.

## What changed from round 3 (T7 -> T8)
All of it was painted in code (numpy, PIL), with no image model and 0 USD. Proportions, outline, pose, clothes, metal, tattoos, background, eye geometry and silhouette are unchanged.

1. **Contour halos:** T5's ink is restored along the body contours below y 500. A pixel that is fully ink is exactly T5. Anti-aliased edges take the new skin colour only in proportion to the skin they hold. The pale sliver on the image-left forearm is gone.
2. **Elbow crease ticks:** redrawn as soft, warm, tapered hairlines (#502726 at 0.22).
3. **Neck and sternum:** the red tendon strokes became soft brown shading.
4. **Image-left cheek:** T5's greenish-grey smudge is now warm skin.
5. **Face freckles:** the same 47 dots, warmer (terracotta) and a bit stronger, so they read at portrait size. They are still uneven, and lighter on the shadow side.
6. **Body flush:** soft warm-pink discs on the elbows, crooks, knuckles and fingertips, skin only.
   - Fix round 1 moved the image-right elbow disc onto the arm and matched it to the left.
   - It also re-centred the knuckle and tip discs on finger skin.
7. **E2 only:** the smudgy lash flick on his right eye is now a clean thin stroke.
8. **Flank shade:** moved from salmon toward warm peach, with the belly depth kept.

## Checker verdict (final): pass, must_fix: []
"Both images pass. Nothing must be fixed."

- **Fix 6, 21x21 core over T5:**

  | Elbow | a* T5 → T8 | L* T5 → T8 |
  |---|---|---|
  | Left | 9.0 → 19.2 | 86.1 → 79.1 |
  | Right | 9.1 → 18.8 | 86.0 → 79.4 |

  The two elbows read as matching soft warm pink discs, with no seams or contour edge at 4x and 8x. The right knuckles show soft pink spots and the tips are pinker at 2x.
- **Protections:** no changed pixel is darker than L* 55.3, and nothing changed above y 900 or in the eye boxes. E1 and E2 differ only in the same 3,399 eye pixels.
- **Fix 1:** 99.9% of the dark pixels that changed are back within 3 levels of T5.
- **Items 1-5, 7 and 8:** checked again by eye, all pass. The checker's crops are in `check/r5/`.

## Sheets looked at
- **detail_before_after:** T8_E2 reads as the same painting as T5 at full figure.
  - The face shows warm freckles, a soft blush and E2's lowered lids.
  - The arm has fine freckles fading upward, and the elbow flush is soft.
  - The abdomen has flank planes, a centre groove and a deeper navel.
  - The hand has the clean T5 contour, pink tips and knuckle flush.
- **eyes_options:** the three 4x rows differ only in the eyes, and the portrait faces share the same skin. E2's heavier lids read clearly at portrait size.

## Still open (non-blocking)
- **Fix 6:** at 8x the image-right index-knuckle discs show a faint round edge. They are fine at 1-2x.
- **Ink:** 512 ink pixels below y 500 are slightly lightened (+3 to +6 L*). They are soft anti-aliased edges with no halo. T7 had 8,798.
- **Neck shade:** it is faint at 1x. Raise `NECK_OP` in `work/build4.py` to bring it back.
- **Carried from round 3:**
  - E1/E2 left-eye lash tips are a little sharp at 8x.
  - The E2 wing is about 2 px longer than T5's tip, not 5.
  - One cheek freckle at x 991-994, y 364-366 has a flat top, visible only at 8x.
- **Owner's pick:** the owner still picks E1 or E2. E2 is the lead's suggestion.
