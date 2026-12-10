# H1 "bite": expression only (front)

Base: the closed-fly front (soft chest, fly closed), 1664 x 2496. Only the face changed; every pixel outside the face box (690, 290, 1000, 505) is byte-identical to the base (checked: 0 px). Head size, hair, makeup, piercings, freckles, moles, choker, outfit and body are untouched. Clothed, fly closed (the lower body is the base's own pixels).

Pure pixel work: no image-model calls, $0 spent.

## What changed

| Part | Base | H1 |
|---|---|---|
| Upper lids | open 22 / 21 px (his right / his left) | lowered 4 px over the iris, flat across it, smooth taper at the ends: open 18 / 17 px |
| Lower lash line, outer third | as drawn | up 1 px (his right), 2 px (his left, the smirk side) |
| Iris, pupil, eye white | - | unchanged (visible iris/pupil pixels 100% identical); the lid now covers the top of the pupil |
| Liner, wing, lashes | - | kept (liner thickness at non-pupil columns 7.36 -> 7.42 / 9.17 -> 8.73 px; wing dark px 163 -> 163) |
| His left brow (the visible one) | - | outer two-thirds lifted, 3 px at x 900-935, fading to 0 at the inner end (0.13 px at x 870) and at the hair (0.78 px at x 945). Not thickened (dark px 452 -> 447, -1.1%). Barbell moved with it and re-stamped round |
| Mouth | corners (820, 462) / (861, 459), width 42 | pout eased (lower-lip squash 0.90, stretch 1.05); his left corner up 3.5 px and out 1.5 px, his right corner up 2.5 px; corners now (819, 459) / (863, 455): 4 px lopsided; width 45; closed. 1 px smirk crease at 30 %, cheek above the corner bunched 1 px. Both bites re-stamped round (the old dot inpainted first, so no double dot) |
| Blush | strong pink across cheeks and nose | faint cheekbone flush: face redness 32.7 % of base, nose share 4.9 % (base 23.7 %), 51.2 % of what remains inside the cheekbone ovals (base 23.3 %) |

## E's two artifacts, fixed

- **Freckle rims:** the redness change is one smooth field applied to every skin pixel, freckles included, with no mask edge around any freckle. The white nose stud and the white hair strands get no protective margin either, so no dark or pink halo forms round them; only the septum ring keeps its 2 px margin (its own shading). Check over 132 cheek freckles: worst ring-minus-centre contrast change 3.57 levels (limit 4), 95th percentile 0.70.
- **Under-eye smudge:** the under-eye bands now shift with the cheek (warm shift toward the skin tone, never toward grey). Band vs cheek hue difference 0 deg (measurement step about 1.4 deg) on both eyes; band lightness 148.8 -> 189.7 (his right), 136.8 -> 181.4 (his left), never darker than base.

## Guards (guards.json)

All H1 guards pass: femme guards 1-4, 6-8, 10, 12, 14-17 (jaw outward 0.13 px, no jaw widening, chin, taper, throat and Adam's-apple zone untouched, shoulders 443, neck 147 / 166, nose outline 3 px, lips, lower-face spots, head scale 1.00, hair, tee and lower body byte-identical, fly box 0 px changed), plus 9' brow, 11' eyes, 12' smirk, 13' blush, the under-eye band, the freckle-rim check and the outside-mask check. The base run against itself passes the same femme set.

Reported only (replaced by the prime guards for H1, per the plan): the original guard 9 box does not follow the lifted brow (the brow moves out of its fixed top edge; 0.239 there); the original guard 11 liner metric counts the top of the pupil as liner, which the lowered lid now covers by design (non-pupil liner is kept, see above).

## Flaws and honest read

- **The smirk is weak.** Within the 4 px corner cap it reads at 1x as a slight lopsided, flat mouth rather than a clear smirk; at full-body 1/3 and 1/6 it is barely visible. The crease at 30 % is close to invisible. The bite mostly comes from the lowered lids and the raised brow.
- **The look reads as cool, bored, "unimpressed" more than cocky.** That fits his deadpan side; the cocky side would need the stance (H2) or a stronger mouth.
- **Face and shoulders no longer match in flush.** The face is now much paler than the base while the shoulders and elbows keep the base's strong pink flush with freckles (H1 is face-only by plan; H3 is where the body flush is lowered).
- **Freckles look greyer.** With the pink gone around them they read grey-brown rather than red-brown on the pale cheeks.
- **The lid covers the top of the pupil** (his right especially). That is the half-lidded look asked for, but it also hides part of the shine; the small catchlight was re-placed just under the new lid line.
- **Chin up was not done** (a pitch warp would change the face shape); left for the stance in H2.
- His-left view: not planned for H1.

## Files

- `front.png`: H1 front, 1664 x 2496.
- `diff_front.png`: changed pixels (white), 24,017 px, all inside x 701-959, y 299-480.
- `diff_front_x6_facecrop.png`: change size x6, face crop (x 660-1030, y 250-540).
- `check_head_shoulders_1x_base_vs_H1.png`, `check_face_2x_base_vs_H1.png`, `check_fullbody_third_base_vs_H1.png`, `check_fullbody_sixth_base_vs_H1.png`: base on the left, H1 on the right.
- `build_log.json`, `femme_guards.json`, `guards.json`.
- Built by `fire/tools/build_h1.py` (numbers in `fire/tools/h1.py`, paths via `fire/tools/base.py`).
