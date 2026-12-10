# Artist B: front head, landmark warp of v14's own pixels

Scope: the front view head only. Inputs: `fix14/front/clothed_v14.png` and `bare_v14.png` (1696x2528).
L = image-left (her right). R = image-right (her left).
No image model was called. Every face pixel is a v14 pixel: either rotated or warped once at 4x, or pasted exactly.
I wrote only in `fix16/front/B/`. I did not open cb07da2d. I did not use a86af2a7 or 5c2650c6.

## Results

- `clothed_v16face.png`, `bare_v16face.png`: 1696x2528. Changes are inside `measure/allowed_mask.png` only (qgate e: 0 px outside).
- qgate: PASS on both (`qgate_clothed.json`, `qgate_bare.json`).
  - Ink edge width median 1.42 / 1.45 px (v14 1.47 / 1.48). p75 1.57 / 1.57 (v14 1.60). Ink blackness 11.7 / 12.5 (v14 15.7 / 16.7).
  - Laplacian 113 % / 106 % of v14.
  - Freckles 86 dots (v14 83). Contrast 46.1 (v14 42.6).
  - Skin and iris saturation within 1 % of v14.
- straight.py with `landmarks_*.json`: PASS on both (`straight_clothed.json`, `straight_bare.json`, overlays `straight_overlay_*.png`).
  - Eye line 0.05 deg. Iris widths 28 / 28 (sub-pixel 27.3 / 27.8). Eye midpoint -0.5 px.
  - Nose tip -0.5 px. Mouth centre 0.0 px. Mouth line 0.0 deg. Chin 0.0 px.
  - Cheek ratios 0.966 / 0.991 / 0.994. Jaw mirror rms 0.68 px, max 1.5 px.
  - Gaze L 0.006, gaze R 0.016 of the eye width.
  - Eye opening height ratio 0.957 (L 23, R 22 px). v14 has the same 23 / 22.
- Pictures:
  - `compare_head_3x_clothed.png`, `compare_head_3x_bare.png`: v14 | B | v15face at 3x, nearest neighbour.
  - `compare_figure.png`: whole figures, clothed row and bare row.
  - `guides_clothed.png`, `guides_bare.png`: axis x 800, eye line, irises, mouth, nose tip, chin, both outlines and the L outline mirrored about x 800.

## How to reproduce

Run from `fix16/front/B/`. Python 3 with numpy, scipy, opencv, Pillow.

```
python scripts/build_field.py        # writes work/field.npz, work/ctrl_points.json, work/field_vectors.png (about 30 s)
python scripts/render.py             # writes bare_v16face.png, then clothed_v16face.png (about 35 s)
for k in clothed bare; do
  python scripts/landmarks.py ${k}_v16face.png landmarks_$k.json
  python ../tools/qgate.py ${k}_v16face.png --json qgate_$k.json
  python ../tools/straight.py ${k}_v16face.png --landmarks landmarks_$k.json --json straight_$k.json --overlay straight_overlay_$k.png
done
python scripts/make_sheets.py        # compares and guides
```

The run is deterministic. Defaults: `CROWN_SHIFT=-20`, `NECK_TOP_DY=4`, `SHARP_AMT=0.35`, `IRIS_L_S=1.035`.
Switches for tests: `TAG=name` writes to `work/` instead; `NOJAW=1`, `NOVISOR=1` skip those steps.

## Method, step by step

1. Lift the small marks (`lift.py`).
   - Freckle dots: darker reddish spots on skin, 7+ levels under the local median, small and round. Dots that touch outline ink are left alone. 87 dots.
   - Nose marks and the mouth line: pixels inside small polygons that differ from the local skin.
   - Each mark is kept as a delta layer: v14 minus the local skin. The skin under it is a normalised Gaussian average of the skin around it.
   - `v14_clean` is v14 with those marks replaced by that skin.
2. Build one warp field (`build_field.py`). It is a thin-plate spline fitted exactly to 1684 control point pairs.
   - Eye band (both eyes, liner, brows): one rigid group. Rotate +4.99 deg about the iris midpoint (801.0, 270.6), then shift -1 px. The R iris box gets an extra -2 px so it sits in the middle of its opening.
   - Face outline: each v14 outline point goes to the target curve from `measure/target_outline.csv`. Near the eyes each side keeps its own de-rolled width (so the eye band stays rigid). From face-frame v 30 to 52 it blends to the symmetric half-width. Below y 305-340 the match is by normal projection. Points hidden under the lock are skipped.
   - Anchors that do not move: the allowed-mask edge, the neck lines x 756.5 and 843.5 from y 408 down, the neck below the jaw. The top of the L neck line keeps its x.
   - Hair silhouette: moved left 20 px at the skull top (y 120 and up), fading to 0 at y 330. The crown was centred on x 820. It is now centred on x 800 (measured 799-801 at y 90-140).
   - The field is evaluated on a 2 px grid and cubic-upsampled. Largest move 26.5 px (the crown). The eye band moves up to 10.5 px.
3. Warp (`warp.py`, `render.py`).
   - `v14_clean` is resampled once: Lanczos 4x up, cubic remap with the 4x field, Lanczos down.
   - Edge-limited sharpen: unsharp sigma 0.8, amount 0.35. Each pixel is clamped to the min and max of its v14 source 3x3 neighbourhood. So no halo and no new extremes.
   - The L iris gets a 3.5 % horizontal stretch about its centre, composed into the same field. After the de-roll its lid clip read 26.3 px wide against 27.8 px for the R iris. Horizontal only, so the lids do not move up or down.
   - Where the field is zero, the exact v14 pixels are kept.
4. Paste the marks back.
   - Nose: exact pixels, whole-pixel shift (+10, -1). Tip (789.5, 329.5) to (799.5, 328.5).
   - Mouth: rigid rotation 6.7 deg, centre moved from (813.0, 355.65) to (800.0, 356.4). Rendered at 4x with the same clamped sharpen. It stays closed and thin.
   - Freckles: each v14 dot is pasted with its exact pixels at a whole-pixel offset from the forward field. Nose-bridge dots move half with the nose. A dot that would land on ink or another dot tries spots up to 3 px away. 85 of 87 found a spot.
   - Top-up: 6 single copies of strong v14 dots, placed near where v14 dots map to, until the band count is v14 + 3. Each source dot is used once. No pattern is mirrored or repeated.
5. Jaw (`jaw.py`).
   - The black wedge is gone.
   - Chin: columns near the chin move by whole pixels so the chin line follows y = 405.2 - k(800 - x)^2, matching its sub-pixel phase.
   - The R jaw from the chin to x 855 is the mirror of the clean L jaw line about x 800 (whole pixels, feathered 5 px).
   - The corner from the R cheek outline to the mirrored jaw is one fitted spline stroke. Ink colour and width are measured from v14 (L jaw 2.0 px, R cheek 1.85 px; the width tapers between them). The hair behind it is v14 hair stretched per column at 4x and clamped.
6. Visor, clothed only (`visor.py`).
   - Its top, middle and bottom curves are traced on v14 and smoothed (degree 5 polynomial). Each gets a symmetric target (even polynomial) about x 800, with both tips level.
   - This second spline is composed with the main field, so the visor is resampled once.
   - Then the left half of the visor is replaced by the mirror of the right half. Both ends show the same narrow side panel. The brim reads frontal.
   - Hair that the old, rolled visor covered or shaded, above or beside the new visor, is taken from the bare render at the same place. That is v14 bare hair under the same field. Under the brim the clothed shadow stays.
7. Composite inside the allowed mask only.

The bare image goes through steps 1-5 and 7 with the same field. So the face is the same in both images.

## Landmarks used by straight.py (`landmarks.py`)

- Irises: straight.py's own detector. Sub-pixel widths are recorded too.
- Eye corners, liner wings, brows: v14 hand points moved by the rigid eye transform. `eye_L.in` is still under the lock, so it is an estimate (as in v14).
- Eye top and bottom: measured at the iris column.
- Nose and mouth: v14 hand points moved by the same shift and rotation that rendered them.
- Face outlines and chin: traced on the result. Each point is the skin-side 50 % crossing into the ink. Rows where the lock lies on the L outline (6 rows) keep the field-moved v14 point and are listed as occluded.
- Neck and notch: v14 values (unchanged).
- straight.py without `--landmarks` fails: its automatic outline follows the lock edge and a cheek shading line. The overlay shows this. The json is the measured set.

## Things that are as v14, or not fixed

- The lock still hides the L inner eye corner and part of the L cheek-jaw corner. This is her design.
- The brows keep their v14 lengths. The R brow's inner end is 16 px from the axis, the L one 30 px. I did not mirror a brow.
- The cheek tops differ by 3 px (L 87.6, R 84.6 px from the axis at y 300). The rest of the outline is symmetric.
- Below the crown the hair mass stays wider on the image-right (centre 810-818 at y 200-300), as in v14.
- The visor's top corners have small hair-strand tips. There is a tiny dark notch where the brim's bottom line meets the hair at the centre.
- The face is a little crisper than v14 (Laplacian 106-113 %) and the ink a little blacker (11.7 vs 15.7). This comes from the clamped sharpen.

## Scripts (`scripts/`)

- `common.py`: paths, crop (600, 0, 1060, 500), axis 800, load and save.
- `build_field.py`: control points and the thin-plate spline field.
- `warp.py`: the 4x warp and the edge-limited sharpen.
- `lift.py`: lifting freckles, nose and mouth.
- `render.py`: the full render for both images.
- `jaw.py`: chin, mirrored jaw, corner stroke.
- `visor.py`: visor levelling, centring and mirroring.
- `landmarks.py`: the landmarks json for straight.py.
- `make_sheets.py`: the compare and guide pictures.
- `test_warp.py`: an early test of the warp alone. Not used for the result.

`work/` holds test renders (t2-t19c), the field and per-image render logs (`render_*_v16face.json`). `look/` and `check/` hold zooms and checks from the iterations.
