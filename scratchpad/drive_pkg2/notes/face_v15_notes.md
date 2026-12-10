# Front view: square-on head (v15face)

The request: "her face seems off... oriented wrong... glitching. Should be facing straight ahead towards us."

In v14 the head was tilted 5 degrees (eye line -5.06 deg). It was also turned slightly, so the two irises differed in size (401 vs 484 px) and both irises sat off-centre in their eye openings. The mouth sat 13 px right of the eye midpoint, and the jaw and chin were asymmetric.

## Outputs (1696x2528, same size as v14)
- `clothed_v15face.png`: v14 clothed with the new head.
- `bare_v15face.png`: v14 bare with the same new head, without the visor (see the decision below).
- `compare_whole_v14_vs_v15face.png`: whole figure, v14 vs new, clothed and bare.
- `compare_head_v14_vs_v15face.png`: head close-up, v14 vs new.
- `compare_head_guides_v14_vs_v15face.png`: the same close-up with guides. Magenta is the centre line x=800; blue lines mark the eye line y=274 and the chin y=411.
- `compare_head_v15face_vs_OG.png`: the new heads next to the original comic panels.
- `regression_diffmap_clothed.png` and `regression_diffmap_bare.png`: changed pixels in red (pink where the change is 8 levels or less).

## Measurements (tools/final_measure.py on the full images)
| | v14 (clothed = bare) | v15face (clothed = bare) |
|---|---|---|
| eye line | -5.06 deg | -0.03 deg |
| iris areas L / R | 401 / 484 px | 475 / 482 px |
| eye midpoint x | 801.2 | 799.6 |
| iris offset in its eye opening | -1.9 / -7.7 px | -0.4 / +0.7 px (gaze straight at the viewer) |
| mouth centre x | 814.5 | 803.4 |
| chin vertex | (804, 407) | (799.5, 411) |
| ink mirror symmetry of the face (measure.py) | 0.40 | 0.82 |
| inter-iris distance | 103.7 | 108.1 |

The figure's centre axis is x=800: v14's neck and collar are an exact mirror about x=800.

## Method
1. **Generation.** I used Venice multi-image edits through gen5.py. Image 1 was the v14 head-and-shoulders crop. Images 2-4 were references: the OG comic page 2 front panel, the OG face close-up, and the user's front head. The prompt is `in/p2.txt`, batch b2. I also ran batches a1 and b1. The models tried were seedream-v5-5-edit, nano-banana-pro-edit, kling-v4-image-edit, gpt-image-2-edit and flux-3-image-edit. I picked `gen/b2__seedream-v5-5-edit__1.png` for its straightness and because it stays on-model: aqua eyes with a white four-point star, neutral closed mouth with no fang, freckle band under the eyes that is lighter on the nose, ahoge, two-tier red visor with the maroon image-left end, lock across the image-left cheek, sun-bleached blonde hair with no darker crown, tapered brush ink, cel shading, blue-grey rim band. No model refused anything, and no prompt was reworded.
2. **Placement** (`tools/place.py`). This is a similarity transform, not a shirt registration, because the models changed the head's size relative to the body. The inter-iris distance is scaled to 108, which is v14's head size, about 104. The eye line is rotated level (source angle -0.12 deg), and the eye midpoint goes to (800, 274). Resampling is done at 2x with INTER_AREA.
3. **Neck and shoulder join** (`tools/warp.py`). A thin-plate spline warp moves pixels vertically only and only below y 380, fading in over 30 px. It pulls the generated shoulder tops, the hair bottoms over the trapezius, the collarbone line and the sternal notch onto v14's lines. The generated shoulders had sat about 20 px low. The face and upper hair are not moved.
4. **Composite** (`tools/composite.py`):
   - The region above a boundary polyline takes the new head. The polyline runs along v14's shoulder tops, hair-bottom line, neck sides, collarbone line and sternal notch, and it is mirror-symmetric about x=800 like v14's neck.
   - The new layer is matted against its own background.
   - v14 background pixels are kept wherever neither the old head nor the new head covers them. Elsewhere the background uses v14's own background texture, so there is no flat patch.
   - The old head's faint outline halo is removed. This includes the ghost of the old ahoge.
   - In a 2.5 px band above the boundary, v14's boundary ink line is re-matted over the new content. Old lines that arrive at the boundary from above are dropped.
   - The new neck shadow is toned to v14's neck shadow, which was 8-11 levels lighter, so the join inside the shadow cannot be seen.
5. **Bare head** (`tools/make_bare_gen.py`, `tools/build_final.py`):
   - I ran a visor-removal edit of the chosen generated head (prompt `in/pv.txt`, seedream, `genv/v1__seedream-v5-5-edit__0.png`, ECC-aligned). It is blended in only where the visor was, using a feathered mask with an exact zero outside, so the rest of the generated image is untouched.
   - Both layers then go through identical placement and warp.
   - In the final bare image, every head pixel outside the visor area is copied from the clothed result. Above the shoulders, the clothed and bare images now differ only inside x 642-928, y 86-283, which is the visor area.

## Decision: the bare head has no visor
The task said "same head in clothed and bare" and "the red visor as now". However, v14 bare had no visor: its head carried hair where the visor is, and the v14 heads were not identical. The other bare views also leave the visor off, as part of the clothing layer. So the bare head is the same drawing as the clothed head (same face, eyes, freckles, lock, ahoge, outline and neck) with the visor taken off and hair drawn where it was. If the visor should also appear on the bare base, copy the clothed head region into the bare image (rows 0-436): the two are pixel-identical apart from the visor.

## Regression (v14 vs v15face; see the diffmaps)
- Changes are confined to x 565-1035, y 1-479, which covers the head, the neck and the hair framing them. Everything else is pixel-identical to v14.
- Changes below y 441:
  - anti-aliasing along the boundary line;
  - the neck and collarbone area inside the polygon, x 703-897, down to the sternal notch at y 479.
- The left collar corner (x 638-702, y 441-470) is replaced by a mirror of v14's clean right corner. v14 had old hair remnants over the left trim, and the neck and collar are an exact mirror about x=800 there.
- Bare only: a faint ghost shirt-seam line on both shoulder tops beside the neck (rows 451-454, x 615-662 and 938-985) is removed by vertical interpolation.

## Remaining / for review
- The visor's maroon image-left end sits slightly lower than the right end. This is on-model with the OG two-tier visor, but at a glance it can read as a slight tilt. The face itself is level.
- The ahoge is wider than the spec's 0.26 head height, about the same as v14.
- The face is about 3% shorter from eye line to chin relative to eye spacing (1.27 vs 1.31 for v14). The chin is at 411 vs 407.
- The bare image's tan V strip at the neck corners is unchanged from v14.
- The side and back views were not touched. Check that their head size and visor height still match: the eye line is at y 274 (v14 eyes were at 266-275, tilted).
