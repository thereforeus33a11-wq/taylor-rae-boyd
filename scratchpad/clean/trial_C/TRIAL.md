# Trial C: code only (10 Dec)

No model, no Venice call, $0 spent. Everything ran on CPU. No reference folder was opened.

## What was run

Code is in `clean/trial_C/code/`. The pipeline is `run_C.py`, and it runs on each crop's box padded by 20 px from the final, then cut back to the box:

1. **Base** (`c_base.py`): cubic 2x, clamped to the min/max of the surrounding 1x pixels, so there is no overshoot. A halo-free sharpen comes next: an unsharp mask clamped to the local min/max. It is only applied on edges with at least 45 levels of contrast, so soft paint, flush and freckles are left as cubic.
   - A shock filter was tried and dropped. It posterised the skin and ate thin light shapes such as the sclera wedges (`look/tryb*_*.png`).
2. **Hard edges** (`c_edges.py`): between broad regions (hair/skin, tee/skin, strap/skin), each edge is re-drawn from a two-colour model. The coverage is smoothed along the edge to take out lumps, then re-ramped to a 1-px anti-aliased step at 2x. Thin features are excluded.
3. **Metal** (`c_metal2.py`): every item has explicit geometry that I measured on 8–14x gridded zooms (`look/g_*.png`). That means ellipses for balls, studs and domes, elliptical rings for hoops, triangles for the side spikes, cone = tip + elliptical base, a rounded-rectangle buckle frame and prong, and a spline for the nose hoop. Each is rendered with 8x supersampling.
   - Shading is the art's own pixels from well inside the new edge, pushed out to the edge, then median- and bilateral-cleaned.
   - The art's own bright spot is redrawn as a crisp small ellipse.
   - The old smeared halo around each item is inpainted from its surround.
   - The nose hoop is desaturated (the skin-pink cast is removed).
   - All geometry and highlights are listed in `items.json`.
4. **Line work** (`c_ink.py`): this step re-inks dark lines on light paint at 2x.
   - **Detection:** black top-hat, core darker than 115, depth at least 60, hysteresis.
   - **Centre lines:** skeleton chains, smoothed along the chain.
   - **Widths:** half-max width. Each chain's width is then scaled so its total darkness matches the original.
   - **Colour:** the chain's darkest core colour, de-blurred slightly.
   - **Paint under the old line:** inpainted.
   - Metal zones and sticker-outline pixels are excluded.
5. **Outline and background** (`c_outline.py`): the grey-170 sticker outline is regenerated at a uniform 5 px (10 px at 2x), anti-aliased, from the figure silhouette. The silhouette is the inner edge of the old band, unioned with the rebuilt metal. The background keeps its own 1x grain and fills newly uncovered pixels with the same grain.

**Outputs**, in `clean/trial_C/`:
- `<crop>_2x.png` and `<crop>_1x.png` (an area downscale of the 2x), for all five crops. The face crop was also run from the other three finals: `c1_face_E1_MA_*`, `c1_face_E1_MB_*`, `c1_face_E2_MA_*`.
- Stage images in `stages/`.
- Metrics in `metrics.json`, from `code/trial_C_measure.py`. These are the same metrics as trial B, plus a figure-only shift and a per-item check.

**Run time:**
- 3–9 s per crop. The whole image would take about 8–10 min on CPU.
- The metal geometry, though, is measured by hand per item. The whole figure has about 35 items, which is the real cost.

## Numbers

| Crop | Edge sigma, 1x units: original → C 2x (→ C 1x) | Energy beyond 1x, C / bicubic | Energy at 1/4–1/2, C / bicubic | Round-trip PSNR: all / figure only | Original edges with a C edge within 1 px | C edges with an original edge within 1 px | Overshoot > 10%: bicubic → C | New-structure area |
|---|---|---|---|---|---|---|---|---|
| c1 face | 0.65 → **0.26** (0.51) | 30x | 3.4x | 25.2 / 33.2 dB | 96% | 89% | 10.5% → 6.2% | 0.6% |
| c2 ears and choker | 0.59 → **0.26** (0.52) | 14x | 2.5x | 22.7 / 33.4 dB | 95% | 91% | 17.9% → 7.2% | 1.1% |
| c3 hand and cuff | 0.78 → **0.25** (0.52) | 10x | 2.1x | 25.7 / 33.2 dB | 97% | 92% | 18.0% → 4.2% | 0% |
| c4 belt, navel and hem | 1.94 → **0.44** (1.50) | 28x | 17x | 31.5 / 32.5 dB | 94% | 92% | 11.7% → 8.5% | 0.8% |
| c5 boot and jeans hem | 0.45 → **0.23** (<0.15) | 11x | 1.8x | 28.4 / 68.4 dB | 99% | 99% | 13.2% → 3.8% | 0.03% |
| c1 E1_MA / E1_MB / E2_MA | 0.63–0.64 → 0.26 | about 30x | about 3.3x | 25.2 / 33.2 dB | 96% | 89% | about 6% | 0.6% |

How to read the table:
- For comparison on the face, Venice (trial B) reached sigma 0.29 at 26.6 dB. CUGAN in the audit reached 0.27 at 34.7 dB.
- "All" PSNR is low mainly because the regenerated outline has a uniform width and position. The head's old band was 4 px and stair-stepped, so the new band sits up to about 1 px further out. "Figure only" PSNR leaves the outline and background out.

**Position:**
- Whole-crop phase correlation shows 0.5 px on c1. That is a measurement artefact: the plain clamped-cubic base stage shows the same 0.48, and four sub-windows of the face give ≤ 0.12 px.
- Figure-only shift is ≤ 0.05 px on c2–c5.

**Metal items** (local shift of a box around each item, result against original, in 1x px):
- Most are 0.0–0.45 px.
- These are 0.5–1.2 px:
  - left-ear ball: −0.9;
  - choker inner spike R: −1.16;
  - choker inner spike L: 0.54;
  - prong: 0.59 vertical.
- Mean lightness of each item box is within 1–2 L*, except the left-ear hoop (+4.5 L*: its hole now reads lighter).
- **Counts are exact by construction:**
  - head: brow 1, nose 1, right ear 1 hoop, left ear 1 ball + 1 hoop;
  - choker: 4 spikes + 1 stud;
  - cuff on his right wrist: 2 spikes + 3 studs;
  - navel: 1 ball + 1 ring + 1 bead;
  - buckle: 1 frame + 1 prong, black.

**Colour, ΔE2000 of region means** (6 k-means regions per crop):
- Skin, hair, clothes and background: 0.0–0.6.
- Sticker-outline grey: 0.9–1.0, because the band is now flat 170 everywhere.
- c4 belly shadow region: 1.54 (dL +1.9), from the tee-hem fringe described below.
- Pixels with ΔE > 5: 7% (c1), 10% (c2), 6% (c3), 4% (c4), 2% (c5). These sit at edges, the outline, re-inked lines and metal.

**Freckles** (blob count at 1x against the 2x result):
- c1: 72 of 111 original dots matched within 1.5 px, with 57 unmatched dots in C.
- c2: 85 of 128 matched, 49 unmatched.
- The dots got slightly crisper edges, so the detector splits and moves some of them. They are not rings, and they are not recoloured.

## What I saw (1x `look/all_1x.png`, 2x `look/*_2x_cmp.png`, 4x `look/z4_*.png`, 8x `look/z8_*.png`, `look/z8_sheet.png`)

**What works:**
- **Sticker outline:** clean, uniform, smooth on every crop. The stair-steps and wobble on the head, hand and boot are gone, and the stray grey bits are gone.
- **Silhouettes and hard edges:** hair strands against skin, the strap, the tee and belt edges, the boot and jeans edges are crisp with no halos. Overshoot is lower than bicubic everywhere.
- **Boots and jeans** (c5): crisp and faithful. Nothing was invented, and the folds and toe highlight are unchanged.
- **Metal silhouettes:** every item now has a clean, crisp edge, in its place and at its size. The choker, cuff, navel ring and buckle read clean at 1x and 2x.

**What fails sameness or cleanliness:**
1. **Re-ink changes line weight. This is the biggest problem** (`z4_eyes`, `z4_mouth_fangs`, `z4_hand_nails`).
   - **His right eye:** the lid line and the hair strand crossing it became heavier and black, with a blob where the strand meets the lid. His left eye's lower lid line is now a thick dark stroke where the original is faint.
   - **Fangs:** the outlines got thicker, and the left fang has a dark blob where it joins the mouth line. That changes the fang shape.
   - **Hand:** the knuckle creases and finger contours went from soft brown to hard dark lines, and the face-on nail got a dark smudge on its edge.
   - The weight-matching per chain is not enough, because hysteresis pulls in faint parts that are then drawn at the strong colour. **As it stands, re-ink is not acceptable on the face or hands.**
2. **Metal interiors look blotchy and posterised at 4–8x.** The median plus bilateral on the art's own shading leaves flat patches:
   - the cuff dome highlight became a ragged shape;
   - the navel bead has dark smears;
   - the choker stud is flatter;
   - the nose hoop became a darker, hard-faceted shape. It is heavier than the original and still includes the nose-wing line.
   - Clean silhouettes, mushy insides.
3. **Tee hem** (`z4_teehem`): a new thin pink-brown line runs along the skin just under the hem. This is invented structure from the edge re-render: three colours meet there (black tee, dark-red hem fringe, skin).
4. **Ear hoops** (`c1_lear_8x`, `z4_rear`): the bottom of each hoop is now a clean ring, but where it used to merge into the outline band, the band now runs around it with a gap. The left-ear hoop's hole reads lighter (+4.5 L*).
5. **Choker:** the neck contour lines running down from under the strap came out heavier (re-ink again). The two inner spikes are up to 1.2 px off where I measured their tips.
6. **Not reached:** the nose-wing line was not separated from the nose hoop. The tee and jeans seams were not re-inked: they are dark on dark, and the detector is light-surround only. They only got the edge sharpen.

**Invented:**
- the tee-hem fringe line (c4);
- blob joins at the lid/strand crossing and the fang/mouth-line join (c1);
- re-ink dashes where faint lines were pulled in.

**Lost:**
- the softness of the knuckle creases, lower lid and neck lines (they became hard);
- the subtle gradient inside the cuff dome, bead and choker stud.

**Warped:**
- the left fang outline (its join);
- the inner choker spikes (up to 1.2 px);
- the left-ear ball (0.9 px).

**Haloed:** none measurable. Overshoot is lower than bicubic on every crop.

## Verdict

**As a whole method, C does not pass.** It is the crispest of the trials so far (edge sigma 0.23–0.26 on four of the five crops, with no halos), but code re-ink alters line weight on the face, fangs and hands, and code metal interiors are blotchy.

**Keep these parts of C for the build:**
- outline and background regeneration;
- the clean metal silhouettes, with geometry in `items.json` and the halo inpaint;
- the clamped halo-free sharpen on high-contrast edges.

**Don't use these:**
- code re-ink, unless it is limited to lines that are already dark and isolated and a person signs off on every chain;
- art-median metal interiors.

**Suggested hybrid:** a model base (CUGAN conservative or waifu2x swin) for paint, lines and metal interiors, with C's metal silhouette masks used to cut clean edges and remove halos, then C's outline and background on top.
