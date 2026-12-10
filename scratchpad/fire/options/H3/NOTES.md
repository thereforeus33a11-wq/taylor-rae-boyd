# H3 "fire + soft adult cues" (front)

H2's stance and placement exactly (same pose numbers, same cut-outs), with option E's light adult-femme cues re-run by
E's recipe on the H1 head and body in canon coordinates (none of E's pixels and no open-fly image used).
Clothed; fly closed and buttoned.

## Added from E

- Iris and pupil 0.94 about their centres. Eye white 4 % darker, shine pulled 50 % toward the white. No catchlight added.
- Visible wing (his left) +3 px along its own direction.
- Cupid's bow: centre dip 1.5 px, peaks 0.5 px, faint upper-lip line at 0.35. Lower lip squashed to E's 0.88.
  Both bites re-stamped round (moved 0.2 px).
- Cheekbone contour at 0.07.
- Shoulders and elbows: **60 %** of the pink flush kept (smooth-field method, freckles inside the mask, so no rims).
- Collarbone strokes at 50 %.
- H1's lids and smirk win where they overlap E's (E's 2 px lid and level mouth corners dropped). After the iris
  rebuild, H1's lid and liner pixels were put back above the lid line (1,028 px), and 150 px of new eye white right
  under the lid got the lid shadow. That removed white "ticks" at the iris corners.

## Not taken (stepped back)

- **E's chin +4 px, lower-cheek taper and 4 px head lift.** With them, guard 13' failed (cheekbone share 0.448 vs
  >= 0.50, nose share 0.071 vs <= 0.06; at half strength 0.473 / 0.060). So H3 has no chin change, and the head is not
  moved at all.
- E's under-eye darkening (the smudge) and E's lower-lip shine change.

## Guards (`guards.json`)

Everything passes except the same **hip-hand miss as H2** (centroid 24 px below the waistband top, 74 px from the chest
box). The pose is identical, so the body numbers equal H2's: shoulders 443, hips 504, waist 211, fly 0 skin px with
the button found, 0 skin px added under the waistband, weight boot unchanged, free boot a whole-pixel move.

| Face guard | H3 | Limit |
|---|---|---|
| Iris scale | 0.94 | >= 0.88 |
| Eye opening (his right / his left) | 18 / 17 | >= 17 |
| Smirk corner difference | 4 px | <= 4 |
| Mouth width | 45 | <= 47 |
| Lower / upper lip | 1.83 | >= 1.1 |
| Face redness kept | 33.1 % | >= 18 % |
| Nose share | 4.8 % | <= 6 % |
| Inside cheekbone ovals | 50.1 % | >= 50 % (just) |
| Under-eye band hue vs cheek | -1.4 deg / within 3 | +-3 deg; band not darker than base |
| Freckle rims (worst change): face 132 freckles | 3.57 | <= 4 |
| shoulders 163 freckles | 0.96 | <= 4 |
| elbows 78 + 53 freckles | 2.47 / 0.73 | <= 4 |
| Jaw, chin, taper, neck, Adam's-apple zone, nose outline, hair | as base / H1 | pass |
| Throat edge px | 574 | <= 575 (collarbones add edges; close to the limit) |

## Flaws (looked at 1x, 2x, 1/3 and 1/6 next to the base and next to H2)

1. **Very close to H2.** The differences (smaller iris, softer flush on shoulders and elbows, faint collarbones, a
   small cupid's bow) are hard to see at 1/3 and almost gone at 1/6.
2. **Iris rim:** the 0.94 iris leaves a thin new white ring around the iris. Clean at 1x; a hint of it at 4x.
3. Cheekbone share is right at its limit (50.1 %) and the throat-edge count is 1 under its limit.
4. All of H2's pose flaws carry over (high elbow, joint seams, old-pose shading, nearly symmetric legs, no chin-up).

## Files

`front.png`; `diff_front_vs_H2.png`, `diff_front_vs_H2_x6_crop.png` (40,712 px changed vs H2, box x 444-1104,
y 335-1010); `check_*_base_vs_H3.png` and `check_*_H2_vs_H3.png`; `build_log.json`; `guards.json`;
`femme_guards.json`. Built by `fire/tools/build_h3.py` (uses `build_h2.py`).
