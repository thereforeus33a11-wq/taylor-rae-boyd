# Face variants for his rig (Taylor Rae Boyd, "taylor-him"): notes

Job: the face variants only (12 expressions, 11 closed-eye expressions, 3 eye states, 6 mouth shapes), registered to the
canon head crop. Nothing under /home/user/kyoko-agent/ was written. Nothing was committed.

Source of truth: `venice_help/him/him_front_Apose.png` (1664 x 2496, md5 in crop.json). I read HIM_DETAILS.md in full
before starting and checked every kept image against its "Never drift" face items: the black fringe over his right eye
(image-left), the crimson lock above his left temple (image-right), the long white-to-crimson strand, plum-violet
heavy-lidded eyes with the wing, exactly 2 moles under his left eye (image-right), freckles and blush, the silver septum
ring, the 2 black vampire-bite studs, the black vertical barbell in his left brow, his ear piercings, and closed lips on
the neutral. No superseded image and no old female rig art was used as input.

## Files

| Path | What |
|---|---|
| `crop.json` | crop origin in the canon (525, 40), size 640, and the scale-2 mapping used everywhere below |
| `head640.png` | the canon head crop, 1:1 |
| `head1280.png` | the same crop, 2x Lanczos. This is the model input, the registration target, and the neutral |
| `prompts/` | one prompt file per call (`<slot>.txt` for the first try, `<slot>__tN.txt` for retry wording; `_long_v1/` is the first prompt set, used only for the first smile call) |
| `gen/` | raw seedream outputs, re-saved as real PNG (Venice returns JPEG bytes), 2048 x 2048; `calls.jsonl` logs every call |
| `reg/` | every output after the global registration (1280 x 1280), plus `scores.json` |
| `aligned/` | the kept picks: `x_<expr>.png`, `c_<expr>.png`, `e_<state>.png`, `v_<mouth>.png`, `neutral.png`, `picks.json` (slot to file, plus source try, pin offsets and notes per slot), `pin_report.json` |
| `contact.png` | contact sheet of every aligned pick, with the neutral at the start of each section. A `*` marks a slot with a note in picks.json |
| `../tools/` | `prompts.py` (v2 short prompts), `prompts_long_v1.py` (the first, discarded set), `gen_face.py` (runs vimg.py in parallel, with a hard 48-call stop), `register.py` (adapted from the old taylor/face/register.py), `pin.py`, `sheet.py`, `finalize.py` |

All aligned images are 1280 x 1280 RGB at scale 2: `canon_x = 525 + x/2`, `canon_y = 40 + y/2`.

## What I did

1. **Crop.** A 640 px square from the canon at (525, 40) to (1165, 680): the whole hair (tip at canon y 72), both
   ears, the choker and the shoulders down to the shirt neckline. Upscaled 2x (Lanczos) to 1280 for the model.
2. **First prompt set (discarded).** The first smile call used a long prompt (about 1700 characters) that described
   his whole look again. Seedream redrew the image: it reframed it (head larger and lower), made the face longer, turned
   the brow bar silver and moved the moles. So I rewrote the prompts in a short form: "Edit only his X: ... He is a
   22-year-old adult man; keep his face shape, jaw and age exactly as they are. Keep everything else in the image
   pixel-identical: ..." With these, seedream kept the framing pixel-exact in 41 of the other 47 calls (the 6 misframed ones are in the call table).
3. **Generation.** seedream-v5-5-edit, resolution 2K, aspect 1:1, all through
   `venice_help/turnaround/tools/vimg.py edit`. Every prompt says he is a 22-year-old adult man. The closed-eye `c_`
   versions use the kept, registered `x_` image as their input, so they keep that expression's mouth and brows.
   No refusals, no blurred images, no content flags.
4. **Registration, stage 1 (`register.py`).** As in the old register.py: an ECC affine fit (OpenCV, 300 iterations)
   on the parts that should not move: the hair, ears and top of the neck, everything above 1280-y 900 except a dilated
   ellipse over the face. When ECC from the identity start leaves a large error, a SIFT + RANSAC similarity fit on the
   same region gives the starting warp. For 41 of 48 outputs the fit came out as the identity (seedream kept the
   framing); the 7 that needed a real warp (the long-prompt smile, annoyed t1, v_A t1 and laugh t1-t4) were all
   rejected for other reasons too. For the kept picks, the head-region error after the fit is 1.3 to 1.9 grey levels (out of 255) for
   first-generation edits and 2.3 to 3.1 for the closed-eye and laugh second-generation edits.
5. **Registration, stage 2 (`pin.py`).** Seedream sometimes redraws the inside of the face a few px higher or lower
   while the head outline stays put. The nose tip and septum ring are found by normalised cross-correlation of the
   neutral's template (search window ±36 px). When the offset is over 0.6 px, a smooth Gaussian-weighted local warp
   (sigma 52 px, zero away from the nose) moves it back. The `v_` mouths also pin both visible eyes (none needed it in
   the final picks). Applied offsets, at 1280 scale: surprised (0.5, 7.4) and c_surprised (0.3, 7.8), laugh 4.9,
   angry 3.2, c_angry 2.5, think and c_think 1.5, grin and c_grin 1.7, the rest under 1 or none. **Nose residual after
   pinning: at most 0.55 px at 1280 scale, that is under 0.3 canon px, for every pick.** Eyes in `v_` picks: under
   0.3 px. Hair-region difference from the neutral stays at 1.6 to 3.5 grey levels for every pick (just re-encoding
   noise), so no hair, fringe or ear piercing moved.
6. **Review.** I looked at every output at face scale and zoomed in on the mouth and nose. I rejected anything
   off-model (see the call table), then checked the finished contact sheet again.

## Picks (no slot left empty)

| Slot | Kept try | Note |
|---|---|---|
| x_smile | t2 | |
| x_grin | t3 | teeth clenched; the canines look slightly pointed where they meet the lower teeth (mild, left as drawn) |
| x_laugh | t5 | **retouched**, see below. Built from the grin |
| x_angry | t1 | nose pinned 1.6 canon px |
| x_annoyed | t2 | |
| x_sad | t1 | gaze slightly down, no tears |
| x_shy | t1 | looks aside toward image-right (his left), small closed smile |
| x_smug | t1 | subtle: half-lidded, slightly lopsided closed smile |
| x_surprised | t1 | nose pinned 3.7 canon px |
| x_think | t1 | eyes to image-right |
| x_worried | t2 | |
| x_pout | t1 | |
| c_angry ... c_worried | t1 (c_grin t2) | each from the kept x_ image |
| e_half | t1 | |
| e_wide | t2 | t1 was too subtle |
| e_closed | t1 | |
| v_talk, v_F, v_U | t1 | |
| v_A | t2 | |
| v_E | t3 | |
| v_O | t2 | |

## Every Venice call

All calls were seedream-v5-5-edit at 2K, $0.051 each. That is **48 calls, $2.448**. The shared ledger's balance went
from 54.38 before my first call to 51.17 after my last one (2 calls from another job landed in between). Balance is
from the response header, as logged by vimg.py.

| # | Slot | Try | Input | Balance after | Kept | Why not kept |
|---|---|---|---|---|---|---|
| 1 | x_smile | 1 | head1280 | 54.31 | no | long v1 prompt: reframed, longer face, silver brow bar, moles moved |
| 2 | x_smile | 3 | head1280 | 54.19 | no | probe of aspect "auto"; fine but nose 2 canon px off, t2 better |
| 3 | x_smile | 2 | head1280 | 54.25 | KEPT | |
| 4 | x_shy | 1 | head1280 | 54.01 | KEPT | |
| 5 | x_angry | 1 | head1280 | 53.89 | KEPT | |
| 6 | x_annoyed | 1 | head1280 | 53.95 | no | zoomed out (head about 75% size); registration could not recover it |
| 7 | x_sad | 1 | head1280 | 53.82 | KEPT | |
| 8 | x_grin | 1 | head1280 | 54.07 | no | pointed fangs; nose 3 canon px off |
| 9 | x_smug | 1 | head1280 | 53.76 | KEPT | |
| 10 | x_laugh | 1 | head1280 | 54.13 | no | vampire fangs; face interior 12 canon px higher; one eye nearly shut |
| 11 | x_worried | 1 | head1280 | 53.58 | no | read as sullen/angry (brows down), not worried |
| 12 | x_think | 1 | head1280 | 53.64 | KEPT | |
| 13 | x_pout | 1 | head1280 | 53.52 | KEPT | |
| 14 | e_half | 1 | head1280 | 53.46 | KEPT | |
| 15 | e_closed | 1 | head1280 | 53.34 | KEPT | |
| 16 | x_surprised | 1 | head1280 | 53.70 | KEPT | |
| 17 | e_wide | 1 | head1280 | 53.40 | no | too subtle to read as "wide" |
| 18 | v_O | 1 | head1280 | 53.03 | no | nose 10 canon px higher, eyes 2.4 px higher (pinning worked but squashed the O) |
| 19 | v_E | 1 | head1280 | 53.09 | no | pointed fangs, read as a grin |
| 20 | v_A | 1 | head1280 | 53.21 | no | face interior 10 canon px higher |
| 21 | v_talk | 1 | head1280 | 53.27 | KEPT | |
| 22 | v_U | 1 | head1280 | 52.97 | KEPT | |
| 23 | v_F | 1 | head1280 | 53.15 | KEPT | |
| 24 | v_E | 2 | head1280 | 52.48 | no | small fangs |
| 25 | x_laugh | 2 | head1280 | 52.60 | no | fangs; face interior 13 canon px lower |
| 26 | v_A | 2 | head1280 | 52.60 | KEPT | |
| 27 | x_worried | 2 | head1280 | 52.78 | KEPT | |
| 28 | x_grin | 2 | head1280 | 52.66 | no | small fangs |
| 29 | x_annoyed | 2 | head1280 | 52.72 | KEPT | |
| 30 | c_sad | 1 | reg/x_sad__t1 | 52.11 | KEPT | |
| 31 | c_pout | 1 | reg/x_pout__t1 | 52.05 | KEPT | |
| 32 | c_smile | 1 | reg/x_smile__t2 | 52.29 | KEPT | |
| 33 | c_smug | 1 | reg/x_smug__t1 | 52.42 | KEPT | |
| 34 | c_shy | 1 | reg/x_shy__t1 | 52.17 | KEPT | |
| 35 | c_angry | 1 | reg/x_angry__t1 | 52.36 | KEPT | |
| 36 | c_think | 1 | reg/x_think__t1 | 52.23 | KEPT | |
| 37 | c_surprised | 1 | reg/x_surprised__t1 | 51.99 | KEPT | |
| 38 | e_wide | 2 | head1280 | 51.74 | KEPT | |
| 39 | v_E | 3 | head1280 | 51.81 | KEPT | |
| 40 | x_laugh | 3 | reg/v_A__t2 | 51.68 | no | fangs; nose 8 canon px off |
| 41 | x_grin | 3 | head1280 | 51.93 | KEPT | |
| 42 | c_annoyed | 1 | reg/x_annoyed__t2 | 51.62 | KEPT | |
| 43 | c_worried | 1 | reg/x_worried__t2 | 51.93 | KEPT | |
| 44 | x_laugh | 4 | reg/x_grin__t3 | 51.56 | no | fangs; whole image drifted (registration error 7.8) |
| 45 | c_grin | 1 | reg/x_grin__t3 | 51.56 | no | also opened the mouth into a fanged laugh |
| 46 | x_laugh | 5 | reg/x_grin__t3 | 51.44 | KEPT | small fangs, trimmed by retouch |
| 47 | c_grin | 2 | reg/x_grin__t3 | 51.38 | KEPT | |
| 48 | v_O | 2 | head1280 | 51.17 | KEPT | |

(Numbering follows the order of `gen/calls.jsonl`; calls in the same batch ran in parallel.)

## Uncertain / for the user to judge

- **Seedream puts pointed canines (anime fangs) on him whenever his teeth show.** The canon never shows his teeth, so
  this is an invented trait. "No fangs" wording got the grin and the "ee" mouth to flat teeth, but every laugh kept
  them. In the kept laugh I trimmed the two canine tips with OpenCV inpainting (188 px at 1280 scale, boxes in
  finalize.py). It looks clean at 4x zoom, but it is a hand retouch of generated art. The grin and c_grin still show
  mildly pointed canines where the teeth meet. If the user wants no fangs at all, those two need another try.
- **The laugh is built from the grin, not from the neutral.** Four laugh tries from the neutral or the "ah" mouth all
  moved the inside of the face by 4 to 13 canon px. The kept laugh is a big open grin with the eyes narrowed and the
  irises showing. It is less open-mouthed than a full belly laugh.
- **c_angry brows are calmer than x_angry's** (the furrow relaxes in the closed-eye version). Other closed-eye
  versions keep their brows closely. If the rig uses the closed plates only inside an eye-region mask, as the old
  post_rig.py did, this does not show. If it swaps the whole face plate during a blink, the brows will jump on angry.
- **Local warps:** surprised and c_surprised had the nose drawn about 3.7 canon px high. It was pinned back with a
  small local warp, invisible at normal size.
- **e_wide** has big round startled eyes. It still reads as him and adult to me, but it is the most "doll-like" frame.
- **x_smug** is a subtle smirk, not a strong one-sided sneer.
- **Closed-eye frames** are second-generation edits, so they are very slightly softer than the first-generation ones.
- The head crop includes his bare shoulders and the top of the black shirt, exactly as in the canon. All of it is
  clothed, and nothing below the shirt neckline is in any image.
- All 48 allowed calls are used. Any further retry needs a new budget.
