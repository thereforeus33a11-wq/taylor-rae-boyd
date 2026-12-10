# Trial D: hybrid (10 Dec)

No Venice call, $0 spent, no GPU pod. Everything ran on CPU. No reference folder was opened. Everything is under `clean/trial_D/`.

## What was run

Code: `code/run_D.py` (driver), `code/d_parts.py` (new parts), `code/d_models.py` (model runner, same as trial A). C's modules are imported from `trial_C/code/`. Each crop's box is padded by 24 px, processed, then cut back.

1. **Base (trial A's models, not Venice).** Trial B (Venice) was rejected for redrawing, so the base is the trial A pair:
   - Real-CUGAN conservative 2x within about 1.5–3 px of strong edges (C's 45-level gate), on dark line work, and on dark-on-dark edges in clothing (belt, loops, jeans, boots).
   - waifu2x swin 2x everywhere else (skin paint, flush, freckles, fabric interiors).
   - swin only, no CUGAN, inside trial A's three zones: tee hem, skin side of the belt top, navel.
   - The blend is then clamped to the original's local 3x3 range, so CUGAN's ringing cannot add halos.
2. **C's hard-edge re-render**, changed so only the transition pixels are replaced. C also repainted the flat paint beside the edge with a colour from further away, which is what drew C's pink-brown line under the tee hem (and the same line on the belt top). The new version is also clamped to the base's local range. It is still kept off the tee hem.
3. **Key lines (the "re-ink").** C's drawn strokes were not used as drawn, because they changed line weight. Instead:
   - **Ink-weight lock:** every dark line's depth is scaled so its darkness, summed over about 1.5 px (1x), matches the original. This takes back CUGAN's heavier lids and brows. About 3–6% of face and hand pixels were lightened and under 1% darkened.
   - **Along-stroke clean:** line pixels are averaged along the stroke direction only (structure tensor), so lumps, dashes and blobs along a line even out while the cross-section stays crisp. It switches off at junctions (such as the hair strand crossing the lid) and in flat paint. It was active on 2–12% of pixels.
   - Lids, lashes, brows, fangs, mouth line and hair outline go through these two steps. The figure outline is C's regenerated sticker outline. Clothing seams get a clamped (halo-free) sharpen inside dark clothing, kept away from strong edges.
4. **Metal:** C's geometry (`items.json` from C, unchanged positions and sizes) cuts the clean silhouette and C's halo inpaint removes the old smear. New in D:
   - The interior is the model's own interior, pushed out to the new edge: CUGAN for brow, ears, choker and cuff; swin for the nose hoop and all three navel pieces (CUGAN bent or squared those).
   - Highlights keep the art's own shape and total brightness, with a crisp edge. C's median and bilateral smoothing is gone, along with its blotches.
   - The buckle and prong get a 1 px halo zone, not 3, so no skin is pulled into the belt.
5. **Outline and background:** C's, unchanged.
6. **Variants:** the E2_MB base is built once. Each other variant is built and then pasted only inside its eye/mouth difference mask (12–28% of the face crop). Outside the mask, the pixels are identical to E2_MB (max difference 0).

Outputs: `<crop>_2x.png` and `<crop>_1x.png` (area downscale) for all five crops, plus `c1_face_E1_MA_*`, `c1_face_E1_MB_*`, `c1_face_E2_MA_*`. Each stage is in `stages/`, as are the maps (CUGAN weight, edge gate, ink ratio, along gate, paste masks). Metrics are in `metrics.json` (`code/trial_D_measure.py`, the same metrics as B and C) and timings in `items.json`.

**Run time:** per crop, CUGAN takes 2–8 s, swin 4–21 s and the code steps 4–11 s. The whole image would take roughly 25–35 min on CPU, unless the models are tiled. The real cost is still C's hand-measured metal geometry. All the metal is inside the five crops and is already measured.

## Numbers (D, with C in brackets)

| Crop | Edge blur, 1x units: original → D 2x (D 1x) | Detail beyond 1x vs bicubic | Round trip: all / figure only | Original edges kept within 1 px | D edges on an original edge | Overshoot > 10%: bicubic → D | New structure |
|---|---|---|---|---|---|---|---|
| c1 face | 0.65 → 0.30 [0.26] (0.54) | 19x [30x] | 25.9 / **35.9** dB [25.2 / 33.2] | 89% [96%] | 96% [89%] | 10.5% → 7.5% [6.2%] | 0.6% [0.6%] |
| c2 ears and choker | 0.59 → 0.28 [0.26] (0.53) | 5x [14x] | 23.1 / **36.9** [22.7 / 33.4] | 92% [95%] | 94% [91%] | 17.9% → 9.5% [7.2%] | 1.1% [1.1%] |
| c3 hand and cuff | 0.78 → 0.27 [0.25] (0.90) | 5x [10x] | 26.8 / **38.9** [25.7 / 33.2] | 94% [97%] | 98% [92%] | 18.0% → 6.9% [4.2%] | 0% [0%] |
| c4 belt, navel and hem | 1.94 → 0.96 [0.44] (1.79) | 10x [28x] | 37.9 / **39.8** [31.5 / 32.5] | 96% [94%] | 91% [92%] | 11.7% → 8.0% [8.5%] | 0% [0.8%] |
| c5 boot and jeans hem | 0.45 → 0.25 [0.23] | 10x [11x] | 28.9 / 47.4 [28.4 / 68.4] | 96% [99%] | 96% [99%] | 13.2% → 2.5% [3.8%] | 0.03% |
| c1 E1_MA / E1_MB / E2_MA | 0.63–0.64 → 0.30 | about 19x | 25.9 / 35.9–36.1 | 89% | 96% | about 6.5% | 0.6% |

How to read the table:
- The "all" round trip is still held down by C's regenerated outline, which has a uniform width. "Figure only" leaves out the outline and background. D is 2.5–7 dB more faithful than C there on every crop, and above CUGAN alone on the face (34.7 dB).
- D is a little less crisp than C: 0.27–0.30 against 0.25–0.26 on c1–c3. It is much less crisp on c4, where most of the soft area is in the swin-only zones.

**Position:**
- Figure shift is ≤ 0.04 px on c2–c5.
- c1 reads 0.49 px whole-crop, the same measuring artefact C had (C's plain cubic stage shows the same).

**Metal items** (local shift, 1x px):
- Most are 0.0–0.4 px.
- These are 0.5–0.8 px: left-ear ball −0.79, choker inner spike L 0.75 and R −0.5, cuff side spike R −0.71, cuff cone stud 1 −0.68 vertical.
- These come from C's geometry, which D keeps.
- Counts are exact and the same as C.

**Colour, ΔE2000 of region means:**
- Skin, hair, clothes, metal and belt: 0.0–0.6.
- Outline grey: 1.0–1.3 (the flat 170 band, as in C).
- One dark region on c3: 2.1.
- Pixels with ΔE > 5: 6% (c1), 9% (c2), 5% (c3), 1% (c4), 2% (c5). That is lower than C on c1, c3 and c4. These pixels sit at the outline, edges and metal.

**Freckles:** the detector matches 64 of 111 on c1 and 57 of 128 on c2 (C: 72 and 85). By eye at 6x (`z6_freckles.png`), every dot is in place with the same size and colour, slightly softer than the original. None became a dash, as two did with plain CUGAN. The detector also counts flush blobs, which are softer in swin.

## What I saw

Views:
- 1x: `look/all_1x.png` (original | C | D).
- 2x: `look/*_2x_cmp.png`.
- 4x: `look/z4_*.png`.
- 8x: `look/z8_*.png` (original | CUGAN | C | D).
- Extras: `z6_choker`, `z6_freckles`, `z8_armedge`, `z4_buckle_v2`, `z3_shaft_v2`, `z6_belttop_stages`.

**Fixed from C:**
- **Eyes:** no lid/strand blob, and the lower lid line is back to near the original weight (CUGAN alone made it heavier).
- **Fangs and mouth line:** crisp, same shape, no blob at the join, outline weight as the original.
- **Hand:** knuckle creases and finger contours stay soft brown, the nails are clean and the tips are separated, and there is no smudge on the nail edge.
- **Metal interiors:** smooth, with no blotches.
  - Cuff dome, cone studs and spikes: clean, with the art's own highlight shapes. This is the best metal result so far.
  - Choker stud and right spikes: clean.
  - Navel: ring round and even, bead and top ball clean. It keeps the original shading, with no kink and no dark rim.
  - Buckle: crisp frame, and the inner top highlight is as faint as in the original.
- **Tee hem and belt top:** no invented fringe line.
- **Belt and loops:** crisper than the original, and no stitch or grain was added.
- **Boots and jeans:** crisp and faithful.
- **Neck lines under the choker:** not heavier.

**Still not right:**
1. **Nose hoop.** It is a clean, neutral grey teardrop in C's spline outline, but still not a hoop, because the source has no hoop structure. The original's pale patch at its top left is dimmer. It needs a decision on its true shape, since none can be recovered from the art.
2. **Choker inner spike L:** its white highlight stripe is weaker than the original's.
3. **Swin-only zones stay soft:** tee hem, the skin side of the belt top, and the skin around the navel. They are faithful but not crisp (c4 edge blur 0.96). Crisping them needs a code re-ink of those three edges, with the transition-only re-render, checked by eye.
4. **Ear hoops (from C):** where the hoop bottom meets the outline, the band runs around it with a thin gap. The left-ear hoop's hole reads lighter (+4.7 L*).
5. **Small items:**
   - a stray light speck by the tip of choker outer spike L (an original stray pixel, now brighter);
   - a faint lighter ring around the brow stud, from the halo inpaint.
6. **Overshoot:** lower than bicubic on every crop, but a bit above C on c1–c3 (CUGAN's edges inside the clamp).

**Invented:** nothing found by eye at 4–8x. Measured new structure is ≤ 1.1% and sits on the regenerated outline and metal edges.

**Lost:**
- the original's grain inside flat fabric where CUGAN is used (now smooth);
- part of the brightness of two metal highlights (nose patch, choker spike L stripe).

**Warped:** none beyond C's geometry offsets (≤ 0.8 px, listed above).

## Verdict

D is the best result so far for faithfulness, and it is nearly as crisp as C:
- Figure round trip is 36–40 dB against C's 32.5–33.4.
- No re-ink blobs, no line-weight change, no blotchy metal, and no fringe lines.

It is usable as the method for the full clean master, with three follow-ups:
- re-ink the three swin-only edges (tee hem, belt top, navel surround) with the transition-only re-render;
- decide the nose hoop's shape;
- restore the choker spike L highlight and fix the ear-hoop/outline join.

C's drawn-stroke re-ink should stay out. The ink-weight lock plus the along-stroke clean does that job without changing weight.
