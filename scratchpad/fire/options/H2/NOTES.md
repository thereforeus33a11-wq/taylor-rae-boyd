# H2 "fire": show-off stance (front)

Built on H1 (the bite face). Clothed; fly closed and buttoned. 1664 x 2496, same grey background, weight-foot sole at y 2453.

## How it was made

- **Image redraw: refused, so not used.** The plan's front prompt (in `prompt_front.txt`, unchanged, "adult man, 22",
  H1 front as the only input, safe mode on) was refused by the service's content check on the main edit model and
  then on the general fallback model (`redraw_tries.json`). Nothing was generated and nothing was charged. Per the
  rules the prompt was not reworded and no third model was tried.
- **Pixel work instead, from canon pixels only.** The arms were cut out of H1 as rigid pieces (sleeve + upper arm,
  forearm, hand) and turned about measured joints; nothing was redrawn or scaled.
  - His right arm (image left): **hand on his waist, elbow out.** Upper arm turned 56 deg out (now 75 deg from
    vertical), forearm turned 77 deg, wrist bent so the gloved fingers point down along his side with a 14 deg lean.
    The thumb is tucked out of sight behind his waist.
  - His left arm (image right): **hangs loose** beside his thigh, turned 19 deg in from the A-pose, keeping the
    canon's slight elbow bend.
  - **Hip cocked** toward his right: the pelvis moves 24 px to image-left and tilts 7 px (his right hip up). His left
    knee eases in 14 px and that boot steps 14 px forward (down). Smooth warp, no tearing.
  - Head, hair, face, choker, tee and ERASE print are H1's pixels exactly (0 px changed above the tee hem). The
    weight boot is untouched. The other boot is the canon boot moved by a whole 14 px (0 px differ). The navel bar is
    re-stamped from canon at its new place.
  - Background where the A-pose arms were is refilled from a smooth background plus real background grain.
- **Chin up / head tilt: not done.** It would need a head resample; the head is kept byte-identical instead.
- His-left view: not made (the front has one guard miss, below).

## Guards (`guards.json`, `femme_guards.json`)

| Guard | Value | Limit | |
|---|---|---|---|
| Head layer identical to H1 | 0 px | 0 | pass |
| Head scale | 1.00 | 1.00 | pass |
| Head / weight-leg length | -0.31 % | +-2 % | pass |
| Shoulders | 443 | 443 +-2 % | pass |
| Hips (widest) | 504 -> 504 | >= -2 % | pass |
| Waist (narrowest) | 211 -> 211 | <= +3 % | pass |
| Arm widths | rigid canon pieces | <= +5 % | pass |
| Neck rows, throat zone, chest box | 0 px changed | 0 | pass |
| Midriff edges (no abs) | 1363 -> 1339 | <= +10 % | pass |
| Fly: skin px in fly box | 0 (base 0) | 0 | pass |
| Button found | match 0.033 | < 0.05 | pass |
| Placket line | dark (L 4-8) on every sampled row | L < 30 | pass |
| Skin between waistband and y 1180 (hands excluded) | 2536 -> 2365 | <= base | pass |
| Weight boot | 0 px changed | 0 | pass |
| Free boot = canon moved 14 px | 0 of 65,656 px differ | 0 | pass |
| **Hip hand** | centroid 24 px **below** the waistband top at that spot; 23 px lateral of the front-pocket line; 90 px from the fly; **74 px** from the chest box | centroid at/above waistband; >= 80 px from fly and chest | **MISS** |
| Face femme guards 1-4, 6, 8, 10, 12, 14-16 | identical to H1 | as H1 | pass |

About the miss: with the canon hand size (215 px wrist to fingertips) the two limits cannot both hold. A centroid at
the waistband puts the top of the hand within 80 px of the plan's chest box (x 700-970, y 600-830, which reaches down
to the tee hem). I chose the hand on the waist with the fingers on the side of the hip, lateral of the pocket. It is
nowhere near the fly or the chest itself.

## Flaws (looked at 1x, 2x, 1/3 and 1/6 next to the base)

1. **The elbow is high.** Hand at the waist with canon arm lengths forces the upper arm to 75 deg; it reads as a
   strong "hand on hip" but a bit wide and stiff at the shoulder.
2. **Joints are cut-and-turned pieces.** The elbow is a rounded cap with a faint seam; the wrist shows two thin red
   forearm outlines above the cuff. Both fine at full-body size, visible at 2x.
3. **The raised sleeve** has a small square hem corner and a black tee strip hanging at the armpit.
4. **Light from the old pose.** The arm shading and the white rim light are the A-pose's, now at new angles.
5. **The legs are still nearly symmetric.** The hip cock reads at 1/3 and 1/6, but a real bent knee or turned-out
   foot would need a redraw.
6. **No chin-up, no shoulder counter-tilt** (head kept byte-identical).
7. Face as H1: the smirk is weak and the face is paler than the shoulders.

## Files

`front.png`; `diff_front_vs_H1.png`; `check_*_base_vs_H2.png` (head and shoulders 1x, mid-body 1x, face 2x,
full body 1/3 and 1/6); `build_log.json` (joint angles, warp, navel shift); `guards.json`; `femme_guards.json`
(the reused set; its 17_* body checks fail by design because the body is re-posed); `prompt_front.txt`;
`redraw_tries.json`. Built by `fire/tools/build_h2.py` with `h2pose.py` and `h2seg.py`.
