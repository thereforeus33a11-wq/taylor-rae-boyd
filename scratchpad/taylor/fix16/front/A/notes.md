# Artist A: v16face (front, clothed and bare)

## Result

- clothed_v16face.png and bare_v16face.png. Both are 1696x2528.
- qgate passes on both. straight.py passes on both, with hand landmarks.
- No image model was used. Every face pixel comes from v14.
- The face is the same in both images. Only the visor and its shadow differ.
- Nothing outside measure/allowed_mask.png changed (qgate e = 0 on both).
- To rebuild everything and re-run both tools: `bash A/run_all.sh` (about 80 s).
- A clean re-run gives byte-identical images.

## Check numbers

qgate, clothed (v14 ref -> mine):
- a: edge width median 1.470 -> 1.497; p75 1.596 -> 1.634; ink luma 15.7 -> 17.8.
- b: Laplacian variance 100.0 % of v14.
- c: 84 dots (ref 83). Top-83 contrast 42.75 (ref 42.64).
- d: skin saturation -0.5 %, iris +1.6 %.
- e: 0 pixels changed outside the mask.

qgate, bare (v14 ref -> mine):
- a: edge width median 1.478 -> 1.497; p75 1.600 -> 1.631; ink luma 16.7 -> 18.0.
- b: Laplacian variance 100.3 %.
- c: 84 dots, top-83 contrast 42.75.
- d: skin -0.2 %, iris +1.6 %.
- e: 0 pixels changed outside the mask.

straight.py (same on both):
- Eye line 0.0 deg. Iris widths 28 / 28. Eye openings 55.6 / 56.5 wide and 22 / 22 high.
- Gaze L -0.036 and R +0.027 of the eye width. The limit is 0.05.
- Nose tip -1.0 px, mouth +0.5 px, chin -0.5 px from x = 800. The mouth is at -0.7 deg.
- Cheek ratios: 0.987 at y 299, 0.987 at y 328, 0.981 at y 355.
- Jaw mirror error: rms 1.08 px, max 1.2 px.
- Neck -0.2 px. Notch 0.0 px.

## One deviation from the plan

- The plan said to de-roll the whole head about the neck.
- Measure showed the skull, the neck and the eyes-to-chin line are already upright. Only the features and the visor were rolled.
- Rotating the whole head would have moved the chin by about 12 px.
- So I de-rolled the features in place: the eyes, brows, nose and mouth. I rebuilt the jaw by mirroring.

## Axis

- The mirror is an exact pixel mirror: column i goes to column 1599 - i.
- In pixel-index terms its axis is x = 799.5. In pixel-edge terms it is x = 800.0.
- That is why some offsets read -0.5 px.

## Steps (scripts in A/scripts, run in this order)

1. **s1_freckles.py.** Finds v14's freckle dots in the cheek band and saves their footprints.
   - It also saves a dot-free copy of the skin under the right eye, made by a harmonic fill.
   - Step 3 uses that copy so the eye move does not drag dots along.
   - No dots are changed in the final image by this step.
2. **s2_jaw.py.** Rebuilds the jaw, the chin and the image-right face edge.
   - First it makes a helper copy of the image-left side. On it:
     - the outline hidden under the lock (y 336-360) is redrawn as a fitted stroke, using v14's own measured stroke profile;
     - the chin is redrawn as a short, blunt, symmetric stroke with the jaw's profile.
   - The image-right side is then the pixel mirror of that helper copy, outside the face only. That covers the outline with its rim light, the neck shadow, the neck line, and the hair behind the neck.
   - Inside the new outline, the right cheek keeps its own skin and freckles.
   - The black wedge is gone.
3. **s3_eyes.py.** Fixes the eyes and brows.
   - The right iris moves 3 px left inside its opening. This is an exact per-row run shift; the lids stay.
   - The right eye, its lid crease and its brow are rotated +4.99 deg about (801.0, 270.6), then moved +1.9 px.
   - Resampling is 4x Lanczos on premultiplied alpha, clamped to the bilinear 3x3 range (no ringing). Then comes edge-limited sharpening (sigma 0.8, amount 0.8), clamped to each pixel's 3x3 input range.
   - The left eye and brow are the exact pixel mirror of the processed right ones.
   - The old eyes and brows were cleared first:
     - skin by an exact Laplace fill from the skin around it;
     - hair, only where thick old ink sat, by a fill along the hair-strand direction.
   - The skin/hair edge line at each temple was redrawn through the cleared part as a fitted stroke. Its path is the measured edge; its profile comes from its own visible parts.
   - The central bang and the lock go back on top as v14 pixels.
4. **s4_nose_mouth.py.** Fixes the nose and mouth.
   - The nose is rotated +4.99 deg about its tip. Its tip moves to (799.0, 329.5).
   - The mouth is rotated +6.70 deg about its centre. It is centred on x = 800 at y 356.
   - Both use the same resampling and sharpening as step 3.
   - The old nose and mouth were cleared by a Laplace fill from the skin. Freckle dots were not used as fill sources.
   - The mouth stays one thin closed line, with no teeth and no fang.
5. **s5_visor.py** (clothed only). Builds the clothed head from the finished bare head, so the face matches.
   - The visor is v14's own image-right half, the half with no side band, plus its exact pixel mirror. The crown peak and the brim are centred and the brim tips are level.
   - The visor's outer anti-aliased ring is unmixed against the bare hair under it. It then sits cleanly on the new left side.
   - The cast shadow is v14's shadow shape on the right half, mirrored, so its edge is level and symmetric.
   - A per-column band under the brim is shaded fully. Its edge is smoothed (sigma 1.4) and then made a crisp ramp again.
   - The shadow colour is v14's own: a per-channel multiply K = (0.779, 0.716, 0.662), measured from v14 bare to v14 clothed pixel pairs. It is capped at v14's flat shadow colour so highlights do not shine through.
   - Hair that the old left brim tip covered comes from v14 bare at the same place.
6. **s6_freckles.py.** Puts back dots.
   - The new right face edge comes in by up to 14 px, and the nose moved. 11 of v14's dots were lost.
   - 8 of them were put back. Each one uses its own v14 footprint, as a colour ratio to the skin, moved by whole pixels with no resampling.
   - Outer-cheek dots keep their distance to the face edge. Dots by the nose moved with the nose.
   - A dot could shift up to 6 px more to stay clear of non-skin and of other dots.
   - The 3 faintest could not be placed.
   - No dot was mirrored. The list is in work/freckles_moved.json.
   - Two faint outer dots moved 21-23 px inward.
7. **s7_landmarks.py.** Builds the landmark json for straight.py.
   - Its sources: straight.py's own points; the right outline measured on the image; v14's checked left outline plus the drawn hidden part; the chin from the outline bottom; the brow ends from the ink.
   - The left inner eye corner sits under the lock. It is the mirror of the right one and is listed as occluded.
8. **s8_outputs.py.** Writes the two finals, the compares and the guides.

## Files in A/

- clothed_v16face.png and bare_v16face.png: the results.
- compare_head3x_clothed.png and compare_head3x_bare.png: v14 | mine | v15face at 3x.
- compare_figure.png: the whole figure, v14 against mine, both versions.
- guides_clothed.png and guides_bare.png:
  - the centre line x = 800 (magenta);
  - the eye line through the irises (yellow);
  - the left outline and its mirror (cyan), drawn over the right outline (magenta).
- qgate_clothed.json and qgate_bare.json.
- straight_clothed.json, straight_bare.json, straight_overlay_*.png and landmarks_*.json.
- run_all.sh, scripts/, and work/ (intermediates and debug zooms).

## Known limits

- The hair mass and skull are centred near x 822, not 800. The hair silhouette was not moved.
  - Only the visor is centred. Its band ends sit inside the hair outline on both sides.
- A few thin v14 hair strands cross near the outer eye corners and the brow tips. They show as short dark ticks at full zoom. They are v14's own strands.
- The shadow multiply is a colour operation. It is not in the listed set of moves. It reproduces v14's own shadow (mean error about 4 levels on v14's right half).
- In clothed, the hair under the visor shadow now matches the bare hair strands, shaded. In v14 clothed that hair was drawn a little differently.
