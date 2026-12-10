# BUILD_EYES: eye detail on T5 (E1 "detail", E2 "his look")

User request: "Not using those images for his eyes, can you give more detail to his eyes? ... Want it more in line who and how him too."
The two owner reference images (detail_refs/ref1..., ref2...) were NOT opened, described or used for this job.
They did not go to any model and are not in any output.

## Outputs (all in new_body/detail/)
- eyes_E1.png, eyes_E2.png: full T5 size, 1936x2903 RGB. Only the IHDR, IDAT and IEND chunks are present (no metadata).
- eyes_E1_head4x.png, eyes_E2_head4x.png: the 4x head crop, 1632x1952. Source is T5 x 704-1112, y 56-544, Lanczos x4.
- eyes_sheet_draft.jpg: labelled sheet. It shows T5/E1/E2 eye strips at 4x, a 2x head crop, the full figure at 900px and a 400px thumbnail.
- Working files are in E/:
  - code: E/code (geom.py, render.py, measure.py, sheet.py, call.py, register.py)
  - model outputs: E/raw
  - registered comparisons: E/reg
  - prompts: E/prompts

## Method
1. **Crop.** The T5 head was cropped and Lanczos-upscaled 4x (E/t5_head4x.png).
2. **Model pass.** The 4x crop was the only input image. vimg.py edit was run at resolution 2K on 3 models x 2 variants, using the prompts in E/prompts/E1.txt and E2.txt. The prompts say "adult man", with no age number. No prompt was reworded, and no result was refused or blurred.
   Every output was registered back onto the crop with SIFT (E/reg/sheet_E1.jpg, sheet_E2.jpg).
   - seedream-v5-5-edit: eyes enlarged and rounded, lids raised, pupils turned into slits.
   - qwen-image-3-pro-edit: aspect ratio changed (1632x2040), eyes enlarged, pupils turned into slits.
   - grok-imagine-image-2-0-edit: face redrawn, and eye size and gaze changed.
   - Result: no model kept his eye shape and gaze, so no model pixels are used. Following the spec fallback, the detail was painted in code.
3. **Code paint at 4x** (E/code/render.py, geometry in E/code/geom.py).
   - **Geometry.** The opening polylines, iris ellipse and pupil were derived by hand from T5 class maps. Lid ink was told apart from dark iris with g/r = (G+1)/(R+1): lid ink is warm black with gr >= 0.35, and the dark iris has gr < 0.3.
   - **Iris layers.** Lid shadow, crimson body, a brighter lower pool, 18 radial fibres, a dark limbal ring, a broken lighter collarette, 4 flecks, a tall oval pupil with a rim, a sharp white superellipse catchlight (upper right) and a soft pink catchlight (lower left).
   - **Sclera.** Warm off-white sclera, a mauve-grey shadow under the lid, a pink inner corner and a waterline (on the sclera only).
   - **Upper lash line.** T5's own line was crisped. Tapered lash clumps were added on the outer third, plus fine serrations.
   - **Lower line.** A new thin, broken lower lash line, plus 3-4 small lower lashes at the outer corner.
   - **E2 only.**
     - The upper lid stroke is moved down by delta(x) with remap: peak 2.7-3.0 px at 1x over the iris, which is 0.08-0.09 of the iris diameter.
     - The inner closing stroke is frozen.
     - A wing polygon extends the outer tip to a needle point.
     - A rose-mauve wash sits along the top edge of the stroke.
     - Lashes are 1.6 px longer.
     - The lower lid is raised 1 px at the outer tail only.
4. **Composite.**
   - The 4x result is downscaled with INTER_AREA.
   - Mask: changed pixels, dilated and feathered, then clipped to the spec boxes (left eye x 962-1064, y 306-364; right eye x 864-936, y 318-364).
   - Exclusions: the fringe and lock over his right eye, the strand, the brow, and the sideburn (x > 1058).
   - Check: changed pixels are E1 4422 and E2 4723, all inside x 875-1058, y 307-364. Zero pixels changed outside the boxes. Zero hair pixels and zero dark brow pixels changed. Everything else is T5's pixels.

## Measurements
1x pixel scan with E/code/measure.py; results in E/measure.json. They are noisy to about +-1 px.

| | eye | upper/lower edge at iris centre (y) | height at iris centre | max height | mean height over iris cols | opening width | iris width |
|---|---|---|---|---|---|---|---|
| T5 | L (his left, image right) | 328 / 350 | 23 | 24 | 20.94 | 65 (971-1035) | 35 |
| T5 | R (fringe side) | 338 / 358 | 21 | 25 | 19.24 | 36 visible (879-914) | 36 |
| E1 | L | 329 / 350 | 22 | 23 | 21.19 | 64 (972-1035) | 35 |
| E1 | R | 338 / 358 | 21 | 25 | 19.71 | 36 (879-914) | 36 |
| E2 | L | 331 / 350 | 20 | 20 | 18.84 | 64 (972-1035) | 35 |
| E2 | R | 341 / 358 | 18 | 23 | 17.26 | 35 (880-914) | 33 visible* |

- Iris diameter (painted ellipse, 1x): left 35.6 x 35.6, right 35.0 x 38.0. It is the same ellipse in T5, E1 and E2.
- Iris centre spacing: T5 103.5, E1 104.5, E2 103.0. The difference is measurement noise from the pupil and catchlight; the centres were not moved.
- Gaze, iris size, opening width and the red colour family are unchanged.
- E1 opening height is the same as T5's to within 1 px. E2 is about 10% lower over the iris, which is the intended heavier lid.
- \* In E2 the lowered lid covers the widest iris row on the right eye. The ellipse itself is unchanged.

## Spend
All Venice calls went through vimg.py, wrapped by E/code/call.py, which enforces the 3.00 USD job cap and the 25 USD floor. Every call is logged in detail/spend.jsonl.

| call | model | cost |
|---|---|---|
| E1 | seedream-v5-5-edit | 0.051 |
| E2 | seedream-v5-5-edit | 0.051 |
| E1 | grok-imagine-image-2-0-edit | 0.10 |
| E2 | grok-imagine-image-2-0-edit | 0.10 |
| E1 | qwen-image-3-pro-edit | 0.09 |
| E2 | qwen-image-3-pro-edit | 0.09 |

- Eye pass: 6 calls, 0.482 USD.
- The whole detail job, logged in detail/spend.jsonl, is 11 calls for 0.864 USD. That includes the earlier candidate A/B runs at 0.382.
- Balance: the lowest reported was 28.92 USD. vimg status after the calls showed last_balance 29.013. It never went below 25.

## Known flaws
- **Wing length.** The wing is only about 2-3 px longer at 1x, not the 5 px in the spec, because the sideburn hair starts at x ~1059 and is protected. On the right eye the wing is not visible because it sits under the lock.
- **Lash length.** The inner lash clumps are 4.6 px at 1x, a little short of the spec's 0.15-0.25 D range. The outer clumps reach 6.9 px.
- **Lighter skin by the lines.** The crisped lid lines lose T5's soft darker fringe, so the skin right next to the lines reads slightly lighter.
- **Right-eye flick.** The small inner flick on the right eye (x 911-924) is slightly fragmented.
- **Lower-line step.** There is a small step in the left lower line near x 999.
- **Subtle wash.** The E2 rose-mauve wash is subtle and barely visible at full-figure scale.
- **E2 wing tip patch.** Near the E2 wing tip there is a small patch of estimated skin that is slightly lighter.
- **Skin and crease tints.** The warm lid shadow tints a few skin pixels above the lid by 4 levels or less. T5's own inner crease marks are slightly tinted.
- **Not in the image.** Anything in the spec beyond eyes and lids (for example plum eyes or moles) was not added.
- **Detail at small sizes.** At the 400px thumbnail the extra detail mostly reads as a brighter catchlight and a crisper line. The iris fibres only show at 2x or more.

## Fix round (10 Dec)
Code-only round. No Venice calls: vimg.py status read 29.013 USD balance and 12.064 spent before the round, and the same after. Nothing was added to spend.jsonl. The owner references were not opened or used.
- Code: E/code/render2.py, a copy of render.py with the fixes below. Measurements: E/code/measure2.py writes E/measure2.json. Working outputs: E/work2_*. Scratch views: F/.
- Overwritten: eyes_E1.png and eyes_E2.png (1936x2903, IHDR/IDAT/IEND only), eyes_E1_head4x.png and eyes_E2_head4x.png (1632x1952), and eyes_sheet_draft.jpg.

### Fixes
1. **His right eye: the band is back.**
   - Cause: T5's near-black band (#0C0100) has g/r < 0.3, so the first pass classed it as iris and repainted it as red.
   - Fix: a band-bottom polyline taken from T5 (y ~341.6 over x 884-900, 340.6-341 at x 902-905). The opening above it is painted solid (#140808 to #1E080B) in both variants.
   - The iris lid-shadow ramp now starts below the band. In E2 the band moves down with the lid by the same delta as his left eye (about 2.7 px over the iris). That gives E2 R the same added heaviness as E2 L.
   - The sclera of the right eye is now T5's own shaded pixels; it is no longer repainted #ECE5E4.
   - Result:
     - Band (x 884-902, y 337-341) mean L: 11.6 in E1, against 8.8 in T5 (old E1 18.6).
     - The visible red iris starts at y ~342, as in T5. In E2 it starts at ~344.
     - Visible sclera, by the measure.py rule: right eye 69 px in both variants. 23 of those are the main catchlight. The sclera pixels themselves are exactly T5's 46 (old E1 211, old E2 195).
2. **Seam on the right eye's outer end.**
   - For x < 887 the whole right-eye edit fades back to T5 (smoothstep 879.5 to 887.5, blurred), lashes excepted.
   - With T5 sclera kept there is no flat white, no straight edge and no black vertical line at x 881.
3. **Lower lid line.**
   - The line now runs on a smoothed path between the opening edge and T5's own line path.
   - It is drawn as a faint continuous base, plus irregular brush segments 5-13 px long. Each segment has tapered ends; the breaks between segments are 0.6-1.9 px. Width and height jitter slowly along the line.
   - Under the line is a soft brown underlayer (#6E4B47) and a lid-rim fill, so the breaks never show pale gaps.
   - T5's dark iris-bottom remnants under the left iris are removed (the old stepped black sliver).
   - The 3-4 evenly spaced lower ticks are now 2-3 short, soft, curved flicks, each with its own length, angle and alpha.
   - **Halo.** The flat 0.4 smudge is replaced by a soft dark fringe (blur sigma 3.5 at 4x) around every outer edge of the upper stroke, including the wing tip, inside the eye's x span. The skin no longer jumps from the crisp line to a lighter band.
4. **E2 rose-mauve wash.**
   - The vertical ramp now runs from 12% to 75% of the crease-to-lid distance (minimum span 4 px), and the wash stops 0.5-2 px above the lid edge.
   - On his left eye it fades out horizontally between x 1041 and 1052, before the sideburn at x 1059. The alpha is blurred (sigma 4.5 at 4x).
   - The rectangle at x 1046-1058, y 324-330 is gone: wash dL there is 0 to -8 except where the lashes sit. The 15% under-lash wash is also feathered.
5. **Lesser fixes.**
   - **Iris fibres.** The 18 hard spokes are now 28 soft Gaussian radial strokes (0.36-0.58 px, 26-42% opacity, staggered starts, slight curve). The collarette is a soft ring with gentle density changes in place of hard-ended gaps.
   - **Upper lashes.** The clumps have irregular spacing, length, angle and base width, plus one twin clump per eye. The serrations have random spacing (1.2-3.6 px), random height and slant, and about 22% are skipped.
6. **E2 strand.** Over the lowered right lid the fringe strand now continues straight down in its own colour into the lid. It no longer copies the old lid-blend row, which had left a grey block.

### Hard limits (checked on the 1x outputs)
- **Locked pixels.** Changed pixels: E1 4375, E2 4617. All lie inside x 878-1058, y 307-364; 0 are outside the eye boxes.
- **Size and gaze.** Iris width 35 (L) and 36 (R), the same as T5. Iris centre spacing 104.5, against 103.5 in T5; that is ±1 px measurement noise, the painted ellipses are unchanged. Opening width: L 64, R 36. Gaze and red colour family are unchanged.
- **Heights.**
  - E1 L opening is 22 px at the iris centre (T5 23).
  - E2 L is 20.
  - For the right eye, measure2 now reads 17 (E1) and 15 (E2), against T5's 21. The difference is classification only: the restored band is painted #140808 (g/r ≥ 0.3), which the measure counts as stroke, while T5's #0C0100 band is counted as iris. Measured to the visible red iris, the E1 right eye starts at y ~342, as in T5.

### Still open
- The strand foot in E2 is hand-continued, so at 4x+ it shows faint edge lines.
- His right eye's iris is redder and more detailed than T5's dull iris. That is E1's intent; it is no brighter in the sclera or band.
- The E2 wash is still subtle at full-figure size.
- The wing is still 2-3 px longer, not 5 px, because of the sideburn.
