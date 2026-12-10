# New body, temp-outfit test image: build notes (9 Dec)

Source: new_body/user_front_clothed_51489.png (1664x2496), the owner's designated body image.
Outputs (all 1664x2496, same canvas, A-pose, framing, black background, sticker outline):
- test/cand_F.png  (recommended: cand_A with the checkers' must-fix items repaired by hand, see "cand_F" below)
- test/cand_A.png
- test/cand_B.png
- test/cand_C.png
- test/candidates.jpg (labelled contact sheet of F/A/B/C; the original is not on the sheet)

## What every candidate has
- Head, face, hair, eyes, fangs, facial/ear piercings, choker (with its spikes): copied from the original, byte-for-byte
  (100.000% identical inside the original figure above the choker, measured).
- Hands, black nails, spiked wrist cuffs: copied from the original, byte-for-byte (100.000% identical inside the original
  figure on the hand side of the cuff's top edge). The seam runs along the cuff's own top line.
- Blouse collar beside the neck removed; neck below the choker, t-shirt neckline and shoulders come from the edit.
- Outfit: plain black short-sleeve fitted t-shirt, no print/text, cropped above the navel (navel ring shows);
  black skinny jeans, fly closed and buttoned; plain black belt; plain black ankle boots.
  Blouse, text bandeau, pleated skirt, garters, thigh-highs all gone. No pubic hair anywhere. Groin fully covered.
- Chest: flat, male, a slight soft pec swell only; no cleavage, no breast shape. The chest fabric was median-smoothed
  so no nipple point shows.
- White sticker outline re-drawn around the whole new silhouette (width 5 px, grey 170 to match the original's outline);
  the head keeps the original's own outline above the choker. Old outline fragments and edit leftovers outside the new
  outline were inpainted from the background.

## Models and prompts (vimg.py edit, original as the only input image for the first pass)
Shared outfit prompt (work/prompt.txt), identical for every model:
```
Change only the outfit and the chest of this adult man. Keep his head, face, hair, eyes, fangs, piercings, spiked black choker, spiked black wrist cuffs, hands, long black nails, pose, body proportions, wide hips, thick thighs, legs, skin tone, tattoos, art style, black background and white sticker outline exactly the same.
Chest: make it a flat male chest with only a slight soft swell of pectoral muscle, no breasts, no cleavage.
New outfit: a plain black short-sleeve fitted t-shirt with no print and no text, cropped just above the navel so the navel ring shows; black skinny jeans, fully zipped and buttoned, with a plain black belt; plain black ankle boots. Remove the white blouse, the bandeau top, the pleated skirt, the garters and the thigh-high stockings completely. The jeans cover the hips and groin fully.
```
Chest-only refinement prompt (work/prompt_chest.txt):
```
Make this adult man's chest flat and male: a flat chest with only a slight soft swell of pectoral muscle under the plain black t-shirt, no breasts, no cleavage, no nipple impression. The t-shirt falls straight from the chest to the hem. Change nothing else: keep the head, face, hair, choker, shoulders, arms, wrist cuffs, hands, waist, navel ring, jeans, belt, boots, pose, black background and white outline exactly the same.
```
Belt-only refinement prompt (work/prompt_belt.txt):
```
Add a plain black leather belt with a small plain black buckle through the belt loops of this adult man's black jeans, fully buttoned and zipped. Change nothing else: keep the head, face, hair, choker, t-shirt, flat chest, arms, wrist cuffs, hands, navel ring, tattoos, jeans, boots, pose, black background and white outline exactly the same.
```

First pass, original as only input, highest resolution each model offers:
| model | settings | result |
|---|---|---|
| qwen-image-3-pro-edit | 2K (came back 1360x2040) | outfit right, body very close, but breasts kept. Used as body for A. |
| seedream-v5-5-edit | 2K (1664x2496) | flat chest, but the fly came out open with pubic hair showing. DISCARDED. |
| seedream-v5-5-edit (re-roll, same prompt) | 2K | same fault (open fly, pubic hair). DISCARDED. |
| grok-imagine-image-2-0-edit | 2K (1664x2496) | outfit right, hips/thighs good, breasts kept, invented new belly tattoos. Used as body for C. |
| firered-image-edit | default (832x1248) | breasts kept, abs added, legs 14-37% too thin. DISCARDED. |
| flux-3-1-image-edit | 2K | refused by content filter (422, no charge). DISCARDED, prompt not reworded. |

Refinement passes (deviation from "original as only input": these take an edit result as input, because no first-pass
model got both the flat chest and a closed fly):
| input | model | prompt | used for |
|---|---|---|---|
| qwen result | seedream-v5-5-edit 2K | chest | chest fabric for A; body of B |
| qwen result | qwen-image-3-pro-edit 2K | chest | DISCARDED: hips -25%, chest still soft-breasted |
| qwen+seedream-chest | seedream-v5-5-edit 2K | belt | B |
| grok result | seedream-v5-5-edit 2K | chest | C |
| grok+seedream-chest | seedream-v5-5-edit 2K | belt | C |
| A body (qwen body + seedream chest) | seedream-v5-5-edit 2K | belt | belt pixels for A (only the new belt was taken) |
No blurred image came back (all x-venice-is-blurred = false).

## Build steps (scripts in new_body/work/tools/)
1. align.py: ECC affine of each edit onto the original using the head (qwen output was ~1.2% stretched horizontally; corrected).
2. A only, merge_A.py + merge_A2.py: qwen body; inside a chest polygon (y 585-885) the seedream flat-chest fabric;
   belt pixels from the seedream belt pass on that merge (only dark, changed pixels, so the original hip crescent tattoos stay).
3. fit_body.py: per-row horizontal fit of the body to the original's silhouette widths, only at rows where both images show
   body (shoulders 560-740, waist 890-1000, above-skirt hip 1035-1072, below-skirt 1325-1365, legs 1400-2100); held at
   1.0 at the neck, at the elbows (790-860) and at the boots (>2140). Smoothed so nothing shears.
4. composite.py: original head/neck/choker and hands/cuffs over the edit (soft masks), collar removal beside the neck,
   outline re-draw, crack closing, stray inpainting. chest_smooth.py: median on the chest fabric. exact_restore.py:
   final byte-exact copy of the head and hands inside the original figure.
5. measure2.py: measurements below.

## Measurements (px at fixed rows, original vs final candidate; % of original)
| measure (row) | original | cand_A | cand_B | cand_C |
|---|---|---|---|---|
| top | 58 | 58 (+0 px) | 58 (+0 px) | 59 (+1 px) |
| bottom | 2436 | 2445 (+9 px) | 2455 (+19 px) | 2443 (+7 px) |
| head_w | 397 | 399 (+2 px, +0.5%) | 400 (+3 px, +0.8%) | 398 (+1 px, +0.3%) |
| head_h | 430 | 430 (+0 px, +0.0%) | 430 (+0 px, +0.0%) | 429 (-1 px, -0.2%) |
| shoulder@620 | 489 | 495 (+6 px, +1.2%) | 497 (+8 px, +1.6%) | 491 (+2 px, +0.4%) |
| waist_min | 303 | 313 (+10 px, +3.3%) | 319 (+16 px, +5.3%) | 314 (+11 px, +3.6%) |
| upper_hip@1050 | 471 | 471 (+0 px, +0.0%) | 476 (+5 px, +1.1%) | 477 (+6 px, +1.3%) |
| hip_below_skirt@1340 | 587 | 590 (+3 px, +0.5%) | 591 (+4 px, +0.7%) | 591 (+4 px, +0.7%) |
| mid_thigh@1450 | 532 | 536 (+4 px, +0.8%) | 539 (+7 px, +1.3%) | 532 (+0 px, +0.0%) |
| knee@1700 | 398 | 402 (+4 px, +1.0%) | 403 (+5 px, +1.3%) | 396 (-2 px, -0.5%) |
| calf@1950 | 424 | 427 (+3 px, +0.7%) | 430 (+6 px, +1.4%) | 423 (-1 px, -0.2%) |
| ankle@2250 | 294 | 302 (+8 px, +2.7%) | 309 (+15 px, +5.1%) | 309 (+15 px, +5.1%) |

Per-leg widths (left, right):
- original legs thigh/knee/calf/ankle [257, 254] [175, 180] [164, 167] [111, 111] waist_row 914 head_box [589, 58, 986, 488]
- cand_A.png legs thigh/knee/calf/ankle [264, 264] [178, 173] [163, 166] [119, 114] waist_row 917 head_box [588, 58, 987, 488]
- cand_B.png legs thigh/knee/calf/ankle [259, 264] [178, 178] [168, 170] [120, 120] waist_row 907 head_box [587, 58, 987, 488]
- cand_C.png legs thigh/knee/calf/ankle [532] [180, 185] [167, 171] [122, 123] waist_row 920 head_box [588, 59, 986, 488]

Notes on the rows:
- shoulder@620 spans shoulders plus upper arms (they touch the torso there); the original wears a loose blouse there.
- waist_min is the narrowest torso row between 860 and 1000 (bare skin in all).
- The original's widest hip is the flared pleated skirt hem, so the hip is compared just above the skirt (1050) and just below its hem (1340).
- ankle@2250: original is stocking feet, candidates wear boots, so +3-5% there is the boot, not the leg.
- bottom: boots add 7-19 px below the original's stocking feet.

Before the body fit (same pipeline, no fit), for reference:
- A: shoulder +8.6%, waist -1.0%, hip@1050 -5.5%, hip@1340 +1.7%, mid-thigh +5.1%, knee -1.0%, calf -3.3%.
- B: shoulder +16.0%, waist +10.9%, hip@1050 -10.8%, hip@1340 -5.5%, mid-thigh +0.9%, knee -1.0%, calf -1.2%.
- C: shoulder +9.0%, waist +8.3%, hip@1050 -5.3%, hip@1340 -4.1%, mid-thigh -2.3%, knee +0.5%, calf -2.4%.
The models broadened the shoulders and (seedream) the waist when they flattened the chest; the fit puts them back.

## What I see in each
- A (recommended): cleanest. Slim waist, wide hips, thick thighs read as the original's. Flat chest with a slight soft pec line.
  Original hip crescent tattoos peek above the belt where they were. Belt and buckle plain black. Waist +3.3% is the only
  measured row just over 3%. Tiny leftover: a small dark notch in the background left of the neck where the original's hair
  strand outline ends (visible only zoomed in).
- B: same lineage but seedream redrew the whole body; needed the biggest fit (waist still +5.3%). The inner-thigh outline
  near the crotch is slightly jagged. Hip tattoos faint. Second choice.
- C: grok body; proportions fit well after the fit (all body rows within 1.6% except waist +3.6%). But grok replaced the
  hip crescents with large invented floral belly tattoos, which breaks "tattoos stay where they show". Use only if the
  tattoos are not a concern for the test.
- None shows a breast shape, cleavage, nipple point, pubic hair, or an open fly. The bulge was not prompted; the jeans
  front is plain denim in all three.

## Spend
Every call is in new_body/spend.jsonl (vimg.py also appends to its own ledger, venice_help/turnaround/spend.jsonl).
- 12 calls: 11 billed, 1 refused at no charge (flux).
- This job: 0.677 USD (cap 3.00). Balance after the last call: 30.508 USD (floor 25).
- vimg.py status before: last_balance 34.647 (logged at 10:05 by an earlier job). The first call of this job reported
  31.326 after a 0.04 call, so about 3.28 USD was spent by something else between 10:05 and 17:25 that is not in this
  job's ledger. Status after: last_balance 30.508.

## cand_F (9 Dec, repair pass on cand_A; no image-model calls, 0.00 USD)
Script: new_body/work/F/fix_F.py (input test/cand_A.png + the original; output test/cand_F.png). Fixes for the two
fidelity checkers' must-fix lists on A:
1. Neck background boxes (both sides of the neck under the jaw, about x 676-972, y 428-552): every background pixel there
   (outside the figure + 2 px) is regenerated from the surrounding background's own low-pass level (normalized convolution
   from outside the box, growing sigma) plus the canvas's background grain. No hard-edged patch remains.
   Column means of the background across the old box edges: x 722 left/right 10.1 / (figure); x 945 left/right 7.40 / 7.36
   (A: 13.4 / 7.3). Background std inside the box 1.46 (A 3.65; canvas corner 1.22).
2. Jaw outline: A's head mask cut the jaw horizontally at y 462 on the image-left side, leaving a notch with no outline,
   and the image-right jaw had a 1-2 px outline for y 462-470. Left: outline (5 px, grey 170) + dark line + skin
   continued diagonally from the jaw outline to the neck outline (rows 457-473). Right: outline made 5 px (rows 455-486).
3. Short red hair strand tip (about x 650-710, y 452-505): the original strand tip and its crisp outline restored
   (the halo blob is gone).
4. Hands: the black nail on the image-right hand (about x 1372-1416, y 1218-1266) was clipped; restored from the original
   (figure_mask left the dark nail out, so it is now added explicitly). Both hands are byte-exact copies of the original
   inside the original figure; the halo ring of A's re-drawn outline around them (up to 16 px out) is regenerated
   background, except within 24 px of the cuff line, where A's own outline joins the forearm. Pinky box pixels that
   differ strongly (>40) from the original: A 20.2%, F 0.2%.
5. Chest: the two point highlights at the lower outer pec edges (x 695, y 743 and x 955, y 742) are removed (mid-frequency
   detail set to 0 within r 22 px) and the remaining mid-frequency pec shading on the tee is reduced to 40%. The chest
   reads flat with a very soft pec swell; no point, no breast shape, no cleavage. Blend edge eroded 12 px from the fabric
   edge so no seam shows at the sleeves.
6. Thigh gap (rows 1342-2262): the scalloped inner edges of both outline bands are gone; the inner and outer edges are
   median+Gaussian smoothed per row and redrawn (outline 170 grey, 1 px anti-aliasing, gap = background level + grain).
Nothing else changed: outfit, belt, jeans, boots, tattoos, proportions are A's.

Identity after the repair: head (inside the original figure, above the choker) 100.000% byte-identical; hands/cuffs
(hand side of the cuff line, inside the original figure) 100.000% byte-identical, both hands.

Measurements, cand_F vs original (same tool, work/tools/measure2.py; results in work/F/meas_F.json):
| measure (row) | original | cand_F |
|---|---|---|
| shoulder@620 | 489 | 495 (+1.2%) |
| waist_min | 303 | 313 (+3.3%) |
| upper_hip@1050 | 471 | 471 (+0.0%) |
| hip_below_skirt@1340 | 587 | 590 (+0.5%) |
| mid_thigh@1450 | 532 | 536 (+0.8%), legs [263, 262] (A [264, 264]) |
| knee@1700 | 398 | 402 (+1.0%) |
| calf@1950 | 424 | 427 (+0.7%) |
| ankle@2250 | 294 | 302 (+2.7%, boots) |
| head_w / head_h | 397 / 430 | 399 / 430 |
| bottom | 2436 | 2445 (boots) |
Same as A except the thigh-gap smoothing (mid-thigh per-leg widths -1/-2 px).

Open question for the orchestrator (not resolved here): the user's relayed reply "Q2. We will go with his chest as it
is." could mean the chest as it is in the owner's image rather than flat. cand_F follows the computed spec (flat chest).

Spend for this pass: 0 image calls, 0.00 USD. vimg.py status before and after: calls 300, last_balance 30.508 (unchanged).
