# RESULT_MOUTH: his mouth touch-up (MA "more detail", MB "more detail + his smirk")

Owner, 10 Dec: "Can ya touch up his mouth too?" (and 9 Dec: "he isnt shy and modest, thats for sure"). Decision log: CN, CQ, CW, EA, ED, EE.

Everything was painted in code (numpy, scipy, PIL) on T5's own mouth geometry. No image model was used and nothing was spent. No reference folders were opened, and no owner reference is in any sheet.

## Finals (all in new_body/detail/mouth/)
- **Base:** T8. `v4/T8_E2.png` exists and `v4/RESULT4.md` gives the final checker verdict as **pass, must_fix: []**, so the mouth went onto T8, not T7.
- **Mouth box check first** (`measure/box.png`, 5,343 px): T7_E1 = T8_E1, T7_E2 = T8_E2, T8_E1 = T8_E2 and T7_E2 = T8_E1 inside the box, with 0 px differing in each pair. One patch therefore fits all four bases.
- **The four finals:**

  | File | Base | Mask px | Pixels changed vs its T8 base | Changed outside mask / box |
  |---|---|---|---|---|
  | `final_E1_MA.png` | `v4/T8_E1.png` | 812 | 812 | 0 / 0 |
  | `final_E2_MA.png` | `v4/T8_E2.png` | 812 | 812 | 0 / 0 |
  | `final_E1_MB.png` | `v4/T8_E1.png` | 3,174 | 3,174 | 0 / 0 |
  | `final_E2_MB.png` | `v4/T8_E2.png` | 3,174 | 3,174 | 0 / 0 |

  - Each final is `T8_E{1,2}` with `mouth_{MA,MB}.png`'s pixels pasted inside `mouth_{MA,MB}_mask.png`.
  - Each is 1936x2903 RGB, with PNG chunks IHDR, IDAT and IEND only (metadata stripped).
  - Each is byte-for-byte equal in pixels to the builder's `T8_E{1,2}_{MA,MB}.png`.
  - Numbers are in `final_work/finals.json` and the code is in `final_work/finals.py`.
- **Owner sheet: `mouth_options.jpg`** (2400x2276).
  - Rows "Now", "MA · more detail" and "MB · more detail + his smirk": crop x 840-1060, y 396-482 at 4x Lanczos, from nose tip to chin.
  - Below them, the three faces at portrait size (crop x 810-1170, y 150-530), all on T8_E2 (E2 eyes).
  - Code: `final_work/sheet.py`.
- **Looked at:**
  - the sheet;
  - all four finals at 1x (`final_work/look_1x.png`), 2x (`look_2x.png`), 8x nearest (`look_8x_E1.png`) and full figure (`look_full.png`);
  - the sheet's 4x rows.

  What I saw:
  - E1 and E2 carry the same mouth.
  - MB reads as a closed one-sided smirk at 1x and on the full figure. MA reads as the same expression with a more finished upper lip and lower lip.
  - No seam, halo or stray mark is visible, and nothing outside the mouth moved.

## What each variant changes
Both variants:
- tint his own pixels; they are not fills, so his cel edges and grain stay;
- are matte (C* ≤ 25.7 for new paint, no specular dot, no outline round the lips);
- change 0 px outside the mouth box and 0 px on the nose's cel edge;
- leave the chin outline, jaw, face outline and nose exactly as they were.

There is **no lip-piercing metal** in the mouth box: the two pale triangles at the corners are his fangs (spec §0, decision log DB/DC/DD, plus earlier readers' "cute fangs"). The task's piercing rule was applied to the fangs.

- **MA · more detail (812 px):** same line, same corners, same fangs, same expression. It adds:
  - a soft matte upper lip with a defined cupid's bow;
  - a faint pale rim above the bow;
  - a lighter, fuller lower lip with a matte sheen and a soft under-lip shadow on the lit side;
  - a faint philtrum groove;
  - soft corner pits;
  - a deeper stroke on the faint lit stretch of line (x 954-969), which fixes the old "faint upper lip" complaint.

  The fangs are untouched (0 of 517 px changed).
- **MB · more detail + his smirk (3,174 px):** a closed, sly, lopsided half-smirk.
  - His own line, lip shading and both fangs are warped together column by column:
    - his right side (image left) is flattened to level, which removes the old droop that read sulky;
    - his left side (image right, the lit side) rises and ends in a new tapered curl, about 6.6 px above level, about 7 px of asymmetry between the corners.
  - Additions: a short level tail at his right corner and a faint smirk dimple past the curl.
  - Then all of MA's tone layers are applied on the new line, with the upper and lower lip slightly thinner on the smirk side.
  - The fangs are sheared vertically only, so they hang from the new line as the same fangs. They keep their outline, fill and wall width, and the pixel count changes by +6.0% and +5.1%.
  - The curl now sits 3-5 px clear of the fangs, which eases the old "crowding the corners" complaint. No teeth band.

## Independent checker's verdict
`{"verdict":"pass","must_fix":[]}`. The checker's notes, verbatim:

> I checked mouth_MA.png and mouth_MB.png against T7_E2.png and MOUTH_SPEC.md, in numpy and by eye at 1x, 2x, 4x (Lanczos), 8x and 12x (nearest), and on the head from the 900 px full figure. Both pass every criterion. I found no must-fix.
>
> Numbers (my own, not the builder's):
> - **Outside the mouth box:** 0 px changed in MA and 0 in MB (box = measure/box.png, 5,343 px).
> - **Nose-edge lock** (x 930-942, y 412-428): 0 px changed in both.
> - **Changed pixels:** MA 812, bbox x 910-994, y 415-448. MB 3,174, bbox x 905-998, y 415-462.
> - **T8 files:** all four T8_E{1,2}_{MA,MB} differ from their v4 base only inside the box, and inside it they equal mouth_MA or mouth_MB.
> - **Piercings:** there is no lip metal in the box. The spec (§0) treats the two pale triangles as his fangs, and the art agrees.
>   - MA: 0 of the 517 fang px changed.
>   - MB: both fangs sheared vertically only, with no horizontal move. Their walls, fill and outline look like the same fangs at 8x and 12x. The left fang's top now runs level at y 436-437 and joins the line with no skin gap.
> - **MB line path** (argmin per column):
>   - his right end: about (910, 438) with min L 150. Level there is 437.4, so it sits 0.6 px below level.
>   - level run: x 913-940 at y 436-438.
>   - centre dash: (950, 434), unmoved.
>   - rising side: 956/432, 966/430, 990/428, 994/425, then the tip at (995, 424). That is about 6 px above level, with about 7 px asymmetry between the corners.
>   - the old corner at (912-914, 444) is cleaned, with no ghost. The old right line end at (988-990, 431-433) is lightened by 55-121, also with no ghost.
> - **Matte:**
>   - MA: max C* 25.7. Max L* 92.5, on one bow-rim pixel at (955, 426). No raised channel goes above 252. No isolated bright dots.
>   - MB: the over-limit pixels (C* 27.9, L* up to 95.9, 120 px with a raised channel above 252) are lit skin and line pixels moved by the warp. Lit skin in T7 already reaches mean RGB 242. No new specular dot.
>   - Neither variant looks glossy or like lipstick at 4x.
> - **Seams:** a high-pass map at 6x (check/hp_MA_6x.png, check/hp_MB_6x.png against check/hp_T7_6x.png) and difference maps (check/diff_MA_6x.png, check/diff_MB_6x.png) show no seam, halo, patch, hard straight edge or stray mark.
>   - The warp's compression above the lip and stretch below are clean.
>   - MB's only changes within 3 px of the box edge are the dimple at x 997-998, y 421-430. They fade by L 9 → 3 → 0 toward x 999, with no visible cut.
>
> By eye:
> - **MA** keeps the exact expression. At 4x and 8x it shows a defined soft upper lip with a bow, a lighter matte lower lip and a slightly firmer lit stretch of line. The tones look painted in the face's style. At 1x and 2x the change is subtle.
> - **MB** reads at 1x, 2x and on the figure as a closed, sly, lopsided half-smirk: his right corner flat, his left curled up past the fang. It reads smug and confident, not sulky, shy, coy or grinning.
>   - The flick is a smooth tapered curl with no kink at 12x (check/flick_dimple_12x.png).
>   - The fangs read as the same fangs.
>
> Non-blocking notes for the lead:
> 1. **MB step at the centre break, x 940-947.** The flattened his-right segment sits at y 436 and the unmoved centre dash at y 434, so at 8x and 12x the line steps up about 2 px across the light break (check/centre_12x.png). The break hides it at 1x to 4x, and the spec places it there (yB 435.7 at 943, then yA). Worth watching if a reader says the line looks broken.
> 2. **MA lower-lip colour change:** 8.1 by ΔE76 against the spec's 3-7. It passes by ΔE2000 at 6.3, and it doesn't look too strong at 4x.
> 3. **MA size:** 812 px against the spec's guess of 1,800-2,600. The read is still a finished mouth.
> 4. **MB left fang pixel count:** +6.0%, right at the ±6% limit. This follows from the spec's shear.
> 5. **MB smirk dimple:** at most L -9, so it is nearly invisible.
> 6. **Next steps:** the spec's character-fit checker and the blind read of MA against MB have not been run yet.

The checker's crops are in `new_body/detail/mouth/check/`.

## Blind vibe read (3 context-free readers, unblinded)
- **Key** (`vibe_key.json`, crop x 840-1090, y 268-503 at 4x, faces ordered by the crop's sha256; I re-checked the hashes):
  - face_1 = **MB**
  - face_2 = **MA**
  - face_3 = **Now** (T7_E2; the same mouth as T8)
- **Means** (0-10; `final_work/vibe_means.json`):

| Version | Smug | Sulky | Shy | Confident | Bitchy | Flirty | Femme | Masculine |
|---|---|---|---|---|---|---|---|---|
| Now | 3.33 | 6.67 | 2.33 | 4.67 | 6.33 | 2.00 | 6.67 | 3.33 |
| MA · more detail | 4.33 | 5.67 | 2.00 | 5.67 | 6.33 | 2.67 | 6.67 | 3.33 |
| **MB · + his smirk** | **7.67** | **2.00** | **1.33** | **7.67** | 5.33 | **5.67** | **7.67** | **2.33** |

- **Readers' words:**
  - **MB:**
    - "Knowing, half-lidded smirk ... right corner hooked up into a one-sided smile, a soft pink upper lip, and both fangs resting over the lower lip. Playful and teasing; the most appealing and feminine of the three."
    - "Sly half-lidded smirk ... lopsided smile. Both fangs show ... playful and mischievous."
    - "Knowing half-lidded smirk ... small lopsided smile ... self-satisfied and teasing."
  - **MA:**
    - "Unimpressed and a bit cold ... flat line with no upward hook, slanting down slightly ... faint pout or deadpan ... resting-bitch-face or mildly annoyed."
    - "Unimpressed, deadpan ... flat with a slight downturn, close to a pout ... bored or annoyed."
    - "Unimpressed and deadpan ... Cool and a bit cold."
  - **Now:**
    - "Sulky and grumpy ... a slight frown or pout ... slightly heavier and less feminine around the mouth."
    - "a bit more pouty and sulky ... faint pucker ... grumpy or displeased more than smug."
    - "Bored and pouty ... sulky or annoyed."
- **Reading:**
  - MB does what was asked, and it matches the earlier rounds (CW: sly smirk at smug 7.2-7.6, sulky ≤ 0.8). It is the most smug, confident, flirty and femme, and the least sulky and shy.
  - MA lifts smug and confident by 1 over Now and lowers sulky by 1, but it still reads deadpan, pouty and cold, which is the "shy/modest/sulky" read the owner wanted gone. Bitchy stays the same (6.33).
  - Readers mentioned the fangs in every face. No reader said glossy, lipstick, broken line or stray mark.
- **Lead's lean:** MB, which fits canon "a permanent smirk or sneer" and "isnt shy and modest". MA is the option if he wants the current resting face kept.

## Still open
1. **Owner's pick:** MA or MB, plus E1 or E2 (the eyes, from round 4). He gets `mouth_options.jpg` together with `v4/detail_before_after.jpg` and `v4/eyes_options.jpg`, as promised in EE.
2. **R2 two-panel age read** on the picked face, before the canon views (EE). Not run here.
3. **The character-fit checker** (spec §5) was not run as its own pass. The blind vibe read covers the character read.
4. **Checker's non-blocking notes:**
   - MB's 2 px step at the centre light break, visible only at 8x and 12x;
   - MA's lower-lip ΔE76 of 8.1;
   - MB's left fang at +6.0%.

   Tuning windows are in BUILD_MOUTH.md (the geom.py env vars), if the owner asks for a bigger or smaller curl.
5. **Canon text is out of date:** the identity file §1 still says "two black studs just under your bottom lip" and "a closed dusty-rose pout". That predates the new head, and the art wins. The lines below replace them once the owner picks.
6. **Expressions:** the rig and expression plates (rig2 / ARTICULATION_SPEC) should take the picked mouth as his rest face.

## Canon text for his look docs
Each block replaces the old mouth lines (studs, dusty-rose pout).

**If MA is picked:**
- Mouth: closed, matte, natural-skin lips with no lipstick look. The upper lip has a soft defined cupid's bow, and the lower lip is fuller and lighter with a matte sheen. One soft painted mouth line, no outlined lips.
- Resting expression: cool and deadpan, with the line arching slightly lower on his right. It reads unimpressed and a little cold.
- Fangs: two small pale fangs, warm grey-white with a dark brown outline, rest over the lower lip near each corner, and show even with his mouth closed. No lip piercings. His face piercings are the brow stud, nose stud/ring and ear hoops.

**If MB is picked:**
- Mouth: closed, matte, natural-skin lips with no lipstick look. The upper lip has a soft defined cupid's bow, and the lower lip is fuller and lighter with a matte sheen. One soft painted mouth line, no outlined lips.
- Resting expression: a sly, lopsided, closed half-smirk. His right corner sits level, and his left corner curls up past the fang with a faint dimple. It reads smug, knowing, teasing and self-satisfied, never shy or sulky. This is his default face, his "permanent smirk".
- Fangs: two small pale fangs, warm grey-white with a dark brown outline, hang from the lip line and rest over the lower lip, one near each corner, with clear space between each fang and the corner. They show even with his mouth closed. No lip piercings. His face piercings are the brow stud, nose stud/ring and ear hoops.
