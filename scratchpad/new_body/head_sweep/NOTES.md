# Head-size sweep (DECISIONS FN): build notes

Source: new_body/detail/mouth/final_E2_MB.png (1936x2903). Code only (numpy/scipy/OpenCV/PIL/skimage), $0, no image model.
Rerun: `python3 build.py [--src master.png --out dir] [--only h21,hog]`. Reference hints are in the 1936 px frame and
scale with the master's width; every landmark below is re-measured from the master, so the 2x master can be rerun.

## Files
- h08.png, h16.png, h21.png, h32.png, h44.png, hog.png: 1936x3111, s = 1.08 / 1.16 / 1.211 / 1.32 / 1.44 / 1.534
- now.png: final_E2_MB on the same canvas (same 208 px top margin)
- measure.json: per variant skull top, chin, sole, skull-to-chin, skull-to-sole, heads tall, outline bbox, checks
- check/<name>_head.png (head, neck, choker at 1:1), check/<name>_full_small.jpg (900 px tall)
- work/: params.json (all measured landmarks), build_log.txt, mask_debug.png, per-variant layer dumps
- zz_chk/corner_R_all_v2.png, corner_L_all_v2.png: both jaw corners, now + six variants, rows at 1x / 2x / 4x;
  corner_R_prefix_vs_fix.png: right corner before / after fix round 2 (`python3 work/make_corner_sheets.py --pre work/pre_notchfix`)
- work/build_before_notchfix.py and work/pre_notchfix/ (pngs, measure.json, build log): the build before fix round 2

## Landmarks (source frame, y down)
- Centre line / pivot x = 950.6: the crossing of the two fitted jaw lines (12 rows each, y 479-490, sub-pixel dark minima,
  mean residual 0.3 / 0.4 px).
- Chin / pivot y = 495.2. The jaw lines cross under the strap at y 498.6 (extrapolated); the chin skin meets the strap top
  edge on the centre line at y 491.8. Following DM ("the two jaw lines converge at the top edge of the choker strap";
  DM chin 495), the chin is the midpoint of those two, 495.2.
- **Pivot = (950.6, 495.2)**, i.e. canvas (950.6, 703.2) after the 208 px top margin.
- Skull top 157.8: circle fit to the outer edge of the shaved-side cranium (DM method: rows 177-378, edge 60-145 px right
  of the centre line, points at the window edge dropped; 98 points, rms 1.3 px, centre held on the centre line).
  DM had 159.3 (±3), so the source measures 7.963 heads here vs 7.997 in DO: a 1.5 px skull-top difference, systematic for
  every variant.
- Soles 2842 / 2846 (lowest interior row of each boot), mean 2844.
- Neck under the jaw: side lines at x 905.1 (left) and 1011.0 (right), vertical from y 477 / 461 (jaw corners) to the strap
  top (row 492). Sticker outline: grey 170, width 5.0 px (fitted by regenerating it at trial widths and matching the original).
- Line weights (ink coverage mass / centre-line length): head 3.80 px, body (arm/forearm skin lines) 4.33 px, ratio 1.14.

## Masks
- Figure / outline / interior: the T5 method (dark border-connected = background), plus two fixes:
  (1) enclosed background pockets (the black gap between the left locks, the neck and the shoulder) are background
  (dark region, near-black, ringed by outline grey);
  (2) the outline band must be outline-coloured (neutral grey) as well as within 5.5 px of the edge, so thin lock tips keep
  their own pixels.
- Old neck = skin under the jaw lines (skin regions in the neck box cut off from the face by the jaw line and touching the
  strap top) plus the dark run just outside it on each row (the neck side lines).
- Head piece = interior above the strap top (row 492) minus the old neck, plus the left locks hanging below it (x < 868,
  y < 534) connected to the head. One component, 98k px: all hair and locks, skull, face, ears, both earrings, brow
  piercing. The chin's last row is carried 4 px down under the strap, and the strap stays in front of it after scaling
  (so the chin V still meets the strap edge).
- Body = everything else inside the figure. It is never resampled: it is pasted from the source, and outside the zone the
  head/neck change (old + new head, neck, outline, ~12 px margin, feathered 2 px) the original pixels are kept as they
  are, outline included. Checked: all body pixels not covered by hair are identical (measure.json body_pixels_identical
  = 1.0); below source row 544 nothing differs from now.png in any variant.

## Transform
- Head: scaled as one rigid piece by s about the pivot with PIL Lanczos (premultiplied alpha, sub-pixel source box, so the
  pivot maps exactly to itself).
- Neck (jaw to choker): rebuilt. Skin texture = the old neck skin with its lines removed, each column extended upward
  (keeps the under-jaw shadow), the rest inpainted (Telea). Each row is scaled horizontally about the centre line by
  f(y) = 1 + (s-1)(1-t)^2, t = 0 at that side's scaled jaw corner and 1 at the strap top: the top width follows the scaled
  jaw, the base at the choker is unchanged (f = 1), and the flare is concentrated under the jaw (a fillet, not a straight
  cone). Side lines redrawn anti-aliased along the warped centre lines at the body's weight (4.33 px), colour of the old
  neck lines (45, 22, 22). The choker is untouched.
- Jaw/neck join (fix round 1): above its scaled jaw corner each side line is vertical (f = s) and is carried up, with the
  neck skin beside it, until the scaled head covers the whole line width (head alpha >= 0.5), plus one row of overlap
  under the head. The neck line therefore starts at the jaw contour (dark meets dark), and the few rows between the
  scaled jaw and the old neck top are neck, not outline. Before this, the right side left a 5-8 row gap there that the
  regenerated outline filled: a grey bar across the top of the neck line, reaching 8-14 px into the skin at h32-hog.
  Rows added (left, right; measure.json neck_join_rows_above_jaw_corner): h08 1.5/5.3, h16 1.1/5.5, h21 1.2/5.8,
  h32 1.2/7.1, h44 1.0/7.0, hog 1.3/7.7. The change is local: vs the pre-fix build, 58 px (h32) / 61 px (hog) differ,
  all inside x 879-1050, y 641-677.
- Jaw/neck corner (fix round 2, right side): a fidelity check found a stair-step notch in the outline at the right jaw
  corner (h32/h44/hog; smaller at h08-h21): the outline ran down the jaw, jogged 4-8 px sideways along a flat ledge,
  then went on down the neck, with a dark tooth of jaw ink above the jog; the neck line's top looked squared off.
  Cause: the old right neck line leans out at its top (centre ~1014.5 at row 456 vs 1011.0 = dR at the strap), so the
  head piece, cut along it, ends at the corner in a short flat bottom (rows 455/456, x 1012-1017.5) whose outer end
  lies past the rebuilt line's outer edge (which sits at the base offset dR*s + lw/2). Overhang at the junction
  (measure.json neck_corner_ledge.R.overhang_px): h08 4.9, h16 5.7, h21 5.8, h32 7.1, h44 7.3, hog 8.3 px.
  Fix: where the jaw overhangs the line's outer edge by >= 2.5 px (k-scaled) at the junction row (lowest row where the
  head reaches past the line), the line's outer edge is redrawn: it leaves the jaw contour at the row where the jaw
  diagonal ends (first row above the junction whose edge is >= 2 px further out, i.e. just above the short
  near-vertical bit at the bottom of the scaled corner), runs along the chord and joins its own path at row ye with
  that path's slope (cubic Hermite, no kink; ye = junction + max(2.5 D, rows to the scaled jaw corner + 1.5 D),
  14-22 rows). The line keeps its width and colour and is drawn at least up to that row, under the jaw ink above it.
  Then a grey-level closing of the silhouette (disk r 2 px) within 8 px of that point, the added pixels painted
  neck-line ink, before the outline is regenerated. Result: one stroke from the jaw ink down the neck, and the outline
  turns from the jaw into the neck as one smooth concave curve, in all six variants (zz_chk/corner_R_all_v2.png).
  The left corner has no ledge (overhang 1.1-1.6 px, growing ~1 px per row: an ordinary V), is left as it was, and is
  pixel-identical to the pre-fix build. Px changed vs the pre-fix build (all at the right corner, none at x < 950 or
  y >= 700): h08 133 (x 1012-1031, y 651-673), h16 142 (1015-1039, 646-674), h21 141 (1017-1041, 646-670),
  h32 152 (1022-1051, 639-667), h44 181 (1025-1059, 635-664), hog 215 (1027-1065, 630-664); now.png identical.
  Pixels under the head (head alpha >= 0.98) change by at most 3 levels. measure.json: body_pixels_identical 1.0,
  old_head_exposed_not_bg_or_ring 0, skull top / chin / soles / heads tall / bbox unchanged; only
  neck_join_rows_above_jaw_corner (right side now 10.3-14.7 rows, the line runs further up under the jaw ink),
  old_head_exposed_px (slightly lower) and the new neck_corner_ledge entry differ.
- Hair over the body: the head layer is drawn on top of everything, so any lock that falls over the shoulder or tee covers
  it with its own dark edge. In these six variants the left locks come down to the shoulder outline but do not cover any
  tee pixels (0 px in every variant, measure.json body_pixels_under_hair). Their outlines merge with the shoulder's.
- Outline: regenerated around the union of new head, neck and body: 5.0 px, grey 170, anti-aliased from a 2x supersampled
  distance map (the T5 generator). Background where the old head/outline was: fresh grain matched to the original
  (level 13); elsewhere the original background pixels.
- Canvas: top margin 208 px for every variant (hog's outline top lands at y 41, i.e. 40 px margin + rounding).

## Line weight (s > 1.2)
Scaled head lines are s x 3.80 px; target is the body's 4.33 px. Skipped where the excess is under 0.4 px (h08-h21).
Above that: ink coverage = luminance valley depth under a grey closing (disk radius ~ half the scaled line width + 2;
wide dark masses such as the black hair fill are not valleys and are untouched). Coverage is eroded at 4x supersampling
(disk 0.5 / 1.0 / 1.5 px total for h32 / h44 / hog) and pixels are moved toward the closed (under-line) colour in
proportion. Safeguards: each line's skeleton keeps full coverage (no line can vanish); silhouette contour lines are thinned
from the inside only (outer edge kept, so the outline still meets dark ink and the silhouette does not move); a feathered
protect mask (brows, lashes, eyes, brow piercing, freckles, nose, blush, mouth, fangs, both earrings) gets no thinning, so
the face is exactly the same, only bigger.
Result (nominal interior line px): h32 5.01 -> 4.51, h44 5.47 -> 4.47, hog 5.82 -> 4.32 (body 4.33). Silhouette lines lose half that.

## Checks
- Old head peeking out: old head + its outline (dilated 2 px) not covered by the new head, neck or body was tested
  for anything other than background or new outline: 0 px in every variant. Zooms of the locks, ear, jaw and choker show
  no leftovers.
- Heads tall: all within 0.03 of 1 + 6.997/s (see measure.json; misses -0.017 to -0.027, all from the 1.5 px skull-top
  difference above). No variant misses by more than 0.05.

## Known imperfections
- The jaw/neck join: fixed (see Transform, fix rounds 1 and 2). The neck lines run up into the jaw contour on both
  sides in every variant; the right-corner stair-step is gone (fix round 2). The right corner is now one smooth
  concave curve rather than the sharper V of now.png: with the scaled jaw the neck flares inward right under the
  corner at nearly the jaw's own slope, so there is no near-vertical neck edge for a V to form against. The neck
  flares visibly under the jaw at h44/hog; that is the "top width follows the scaled jaw" rule.
- Thinning is subtle at 1:1; at 3-4x the thinned contours are a little softer than the unthinned ones.
- Head outline pixels are regenerated (anti-aliased); the source kept T0's stair-stepped head outline. The jaw contour at
  hog shows slight stair-stepping in the regenerated outline at 3x.
