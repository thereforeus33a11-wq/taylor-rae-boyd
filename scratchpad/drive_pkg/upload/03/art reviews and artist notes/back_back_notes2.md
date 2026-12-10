# Taylor back view, v14 (round 14, second pass): notes2

Seen from directly behind; HER LEFT is image-left. Start point: `clothed_v14a.png` / `bare_v14a.png`.

## Outputs (all in this folder)
- `clothed_v14.png`, `bare_v14.png`: 1664x2496 RGB, same canvas, pose, silhouette and position as v14a and v13.
- `compare_clothed_v13_v14.png`, `compare_bare_v13_v14.png`: the whole figure at half size, v13 | v14.
- `compare_details_{butt,butt2x,crotch,feet,hands,upper}_v13_v14.png`: detail crops, v13 | v14, for bare and clothed.

## How it was done
Every change is a small scripted stage in `tools2/`, and each stage writes a clothed/bare pair to `stages2/`. I checked every stage at 3-8x. The freckles were applied last, with the shared tool, onto the clean pair.

| stage | what |
|---|---|
| t01 | Lower back and buttocks repaint, bare. One continuous cel form, lighter and pinker than the tan, with a single crisp pale-to-tan step at the tan line (no lit-tan sliver). Hem, crescent tan line and waist tan line are mirror-symmetric targets (axis x 828.5). Clothed: hem warped to the symmetric curve, skin-side edge of the leg openings re-anti-aliased, visible skin taken from the new bare (identical skin in both images). |
| t02 (b-d) | Crotch. The inner contours are rebuilt: each cleft branch now flows into its inner-thigh line, both rim bands are kept, and the folds have tapered tails that end on the contour. The thigh-gap top is now a round arch. |
| t03 | Feet clean-up. Classes are cleaned per zone, each class is rebuilt from a smooth colour field, and the grey-mauve class is warmed to a pale shade. Ink is kept. The clothed image gets the result where it shows the same skin. Also removes the clothed speck at (724,2317). |
| t04a | Rim-band inner edges: the her-left knee step and the her-right outer-thigh jog become smooth anti-aliased edges, the same in both images. |
| t04b | Flecks: the her-right knee light-blue fleck, the forearm lilac pixels, and the clothed cuff-corner fleck. |
| t04c | Her-left waist outline (rows 846-906) thinned to the her-right weight. |
| t04d | Skin-side anti-aliasing on both hair-edge lines, bare. |
| t04e | Both sleeve tan lines anti-aliased (two-colour edge per column), bare. |
| t04f | Her-right shoulder-top kink and flank jog: the outline is redrawn on a smooth Hermite centre line, and the inside content is shifted to follow it. |
| t04g | Her-left wrist band tip given a clean taper (bare). Her-right clothed cuff band bulge removed. |
| t05 | Armpit and upper-arm pale shade warmed to the pale-shade palette (216,168,139), bare. Dark speck on the her-right shoulder rim band removed. |
| t06 | Thumbs mostly hidden (H2): visible length shortened and the tip lifted 22 px. A soft, lighter and pinker strip added along the palm edge of each bare hand. |
| t06b | Clothed her-right hem (x 960-1011): its skin-side edge was 0.5-0.8 px thinner than v13 and than the mirrored her-left after t01. The edge was moved down up to 0.65 px and repainted by coverage. |
| t06c | Bare her-right flank (1024-1072, 994-1082): a 1 px warm fringe between the outline and the rim band. Repainted as ink over the band colour. |
| t06d | Feet, second pass. On her left, the lighter block and the outer lobe beside the strap become tan (it is exposed skin). The pale strap mark is kept only under the strap's footprint. On her right, the clothed outer lobe now matches the bare (tan). |
| t06e | Clothed: the soft light streak of the leg rim band past both inner ankles, beside the strap, is replaced by the bare's clean tan. |
| t06f | Thumb outlines. The t06 compression had left 1-2.6 px kinks and a soft doubled row in the four thumb side lines, plus a 1-2 px step under each clothed cuff corner. Each side is redrawn row by row on a C1 Hermite centre line at the same 2.0 px weight, and the inner rim light moves with the line. The clothed thumbs get the same centre lines below the cuffs, and the glove/cuff pixels are protected. |
| t06g | Hair-strand fork above the lower back: the maroon blot (see linework item below). |
| t07 | Freckles with the shared tool `fix14/freckles/freckles14` (v14b), on the clean t06g pair, `erase=False`. Only lobes, extent, support and `upper` were tuned, in my copy `fmaps/back.json`. Render parameters are untouched. |

## Review items: v14a realism review
- **HIGH: top of both buttocks almost bare** (bare box 680,938,980,1005). **FIXED (t07).**
  - The lobes now centre on the tan line with iso-lines crossing it. There are irregular lobes up the outer and inner cheek, plus a broad light sprinkle over the whole top.
  - The extent goes up to y 940 with an irregular top edge.
  - Measured with the tool's 1x detector:
    - reviewer box: about 4.2 visible dots per 50x50 (was 0.6 / 0.9)
    - `upper` stat (y 940-1000): 8.5 on her left, 6.3 on her right (limits 3-9)
- **MED: diagonal sash along the tan line** (bare 595,995,1062,1240). **FIXED (t07).** The density is no longer a band parallel to the hem: the round lobes sit on the tan line and the patches above it break up the diagonal. Mid-cheek is 21.2 on her left and 18.5 on her right (limit 11-24); upper-inner cheek is about 10.9 / 8.1.
- **MED: doubled tan line / lit-tan lens, her left** (bare 672,1148,762,1224; clothed 655,1080,762,1224). **FIXED (t01).** Every column now goes from pale straight to tan in one step. Measured below the tan line on the clean stage:
  - her left: pale (g/r 0.78-0.82) then shade tan (g/r 0.62-0.64)
  - her right: pale then lit tan (g/r 0.68)
  - no lit-tan sliver on either cheek
- **LOW: shoulders sparser on the exposed upper arm** (bare 995,600,1090,722). **FIXED (t07).** The last shoulder lobe is now weight 1.0 with r (34,52). Covered vs exposed dots per 50x50: her left 3.10 vs 3.97, her right 4.15 vs 4.06.
- **LOW: lower back (hair tips to waist tan line) has no freckles** (bare 650,860,1010,930). **NOT CHANGED: spec.** DECISIONS B keeps freckles to the buttocks and shoulders. Adding a lower-back field is a spec change for the lead, and is listed for v15.
- **LOW: palm same tan as the back of the hand** (bare 430,1100,492,1240). **IMPROVED (t06).**
  - A soft strip along the thumb-side palm edge is lighter and pinker, about +11 lum versus the back of the hand on her left: strip (192,123,103) vs (181,109,90).
  - It is kept soft so it does not read as a patch, and the hands stay fully tan (DECISIONS I).
- **LOW: thumb plus only three fingertips** (bare 400,1235,495,1305). **NOT CHANGED.** This is v12's hand drawing, kept by H2. With the thumbs now mostly hidden, the gap the reviewer used to argue for a fourth tip is smaller. Adding an index finger is a geometry change I left for the lead.
- **LOW: grey-mauve patch on the outer her-left foot** (bare 620,2316,660,2386; clothed 624,2318,660,2386). **FIXED (t03 + t06d).** The patch is now tan exposed skin. The pale strap mark stays only under the strap, with a soft 1 px edge. The clothed image shows the same skin.
- **LOW: toeless forefoot wings** (bare 598,2318,752,2392). **NOT CHANGED.** The feet keep the shape under constraint E (flip-flop feet seen from behind, as in v12). A redesign would change the model.
- **LOW: crotch slot (flat top, parallel sides)** (bare 800,1198,858,1262). **IMPROVED (t02).** The top is now a round arch and the cleft branches flow into the thigh lines. It still reads as a fairly narrow rounded slot at 3x, but not at 1x.

## Review items: v14a linework review
- **MED: clothed hem lost its skin-side anti-aliasing, both cheeks** (clothed 600,1074,808,1240 and 850,1074,1064,1240). **FIXED (t01 re-edge + t06b).**
  - The skin-side edge is anti-aliased along the whole leg opening.
  - The her-right weight is matched to the her-left one: mean hem weight 4.66 px, v13 4.54.
- **MED: inner-thigh lines thinner, aliased, wobbly, with band notches at y about 1300** (clothed and bare 795,1240,860,1306). **FIXED (t02d).** The lines are redrawn as smooth tapered strokes at v13 weight, with even rim bands and no notch.
- **MED: bare her-left outer-ankle pale wedge with ghost band** (bare 634,2314,660,2380). **FIXED (t03 + t06d).**
- **LOW: grey-violet smear by the her-left medial heel line** (bare 708,2315,724,2362). **FIXED (t03).** The clothed image's matching light streak was fixed in t06e.
- **LOW: bluish blob at the her-right medial heel line tip** (bare 922,2334,937,2356). **FIXED (t03; clothed t06e).**
- **LOW: her-right outer-ankle pale streak** (bare 1000,2316,1022,2348). **FIXED (t03; tick at 1001-1007, 2383-2390 removed in t06d).**
- **LOW: clothed speck (724,2317).** **FIXED (t03).** Now (197,199,206), the rim-band colour.
- **LOW: her-left outer-knee rim band, rectangular step** (clothed and bare 638,1698,648,1722). **FIXED (t04a).**
- **LOW: thigh-gap top, flat rounded rectangle with a heavy untapered line** (bare 803,1228,853,1250). **IMPROVED (t02d).** The top is a round arch, and the line tapers to the fold weight where the folds meet it.
- **LOW: her-left waist outline too heavy, drops at y about 905** (clothed and bare 672,836,694,912). **FIXED (t04c).** It is now the her-right weight with no drop.
- **LOW: her-right outer-thigh band edge aliased, with a 1 px jog** (clothed and bare 1074,1182,1082,1228). **FIXED (t04a).**
- **LOW: gluteal-fold tails aliased, with blunt ends** (bare 958,1236,984,1248 and 659,1234,700,1248). **FIXED (t02d).** The tails are now tapered strokes.
- **LOW: fold-end split pixel and grey fleck** (clothed 792,1235,798,1241). **FIXED (t02d).**
- **LOW: hair-edge lines without skin-side AA** (bare 686,440,716,575 and 968,440,1006,600). **FIXED (t04d).** The maroon fringe pixels at 972-975, 452-458 are gone too.
- **LOW: her-right shoulder-top kink and lump** (bare 1024,446,1036,460). **FIXED (t04f).**
- **LOW: freckle on the rim band** (bare 1053,521,1059,529). **FIXED (t05 speck + t07).** No freckle pixel touches or neighbours a rim-band pixel in either image (checked).
- **LOW: sleeve tan lines stair-stepped, with a notch** (bare 600,603,668,634 and 1012,602,1062,628). **FIXED (t04e).**
- **LOW: feet outlines uniform 4-5 px; weight jumps at the ankles** (bare 598,2298,1014,2340). **NOT CHANGED.**
  - This is the v12/v13 feet line. Re-inking all four ankle joins to taper from 3 to 4-5 px is a redraw of the feet outlines that I could not do cleanly in this pass.
  - Left for v15. It is low, and the joins read fine at 1x.
- **LOW: salmon lit-tan zone below the tan line, both cheeks** (bare 640,1120,795,1236). **FIXED (t01).** Same fix as the realism/onmodel tone-stack items.
- **LOW: blurred, mottled lower-back shading, pre-existing** (clothed and bare 640,840,1010,945). **FIXED (t01).** The lower back is now one clean cel tone with soft form shading (compare_details_upper).
- **LOW: dark maroon blot between two hair-strand tips, pre-existing since v12** (clothed 866,836,877,847, same in bare). **FIXED (t06g).**
  - The strand outline forked at y 835 into two lines with a 1-2 px near-black maroon wedge between them.
  - It is now one line, at the same weight, running from the line above into the right side of the curled tip. The tan strand fills over the old wedge.
  - The curl's top cap is kept and its corner rounded.
  - I also tried two simpler versions: tan or hair-shade fill between the two lines, and dropping only one line. At 3x they read as a light fleck in the line or as a shelf, so I did not keep them.
- **LOW: light-blue fleck at the her-right outer knee** (clothed and bare 1008,1693,1015,1707). **FIXED (t04b).**
- **LOW: lilac/pink pixels where the band starts on the her-right inner forearm** (clothed 1032,795,1042,815). **FIXED (t04b, both images).**
- **LOW: rim-band bulge under the her-right cuff corner** (clothed 1056,590,1070,606). **FIXED (t04g).**
- **LOW: her-right flank kink at y about 970** (bare 1012,962,1026,980). **FIXED (t04f).**
- **LOW: her-left wrist band bright tip, beaded outline** (bare 486,1086,496,1112). **FIXED (t04g).** The tip now fades out and the brightest pixel dropped from 226 to 212.

## Review items: v14a on-model review
- **MED: three-tone stack under the her-left crescent** (clothed and bare 672,1150,796,1242). **FIXED (t01).** There is one pale-to-tan step (see the realism item for the measurements).
- **MED: hem and crescent tan line not mirror-symmetric** (clothed 880,1130,975,1245; bare 880,1150,975,1245). **FIXED (t01, t06b).** Mirrored about x 828.5:
  - **Hem skin-side edge:** at x 640-780, her left vs mirrored her right now differ by at most 1.3 px (v14a up to 21 px).
  - **Bare tan line:** at x 640-760 the two sides differ by at most 1 px. At the cleft bottom (x 780) the difference is 6 px, where the fold geometry differs.
- **MED: waistband about 50 px higher than in the side views** (clothed 650,924,1010,975). **NOT CHANGED: lead decision.** Moving the waistband changes the shorts' cut across views, which is outside this back-view fix. It is flagged for the lead and v15.
- **MED: thumbs fully visible, fat, separate** (bare 460,1180,498,1242 and 1158,1180,1205,1242). **FIXED (t06 + t06f).** Each thumb shows only a short rounded tip on the body side, as H2 asks ("mostly hidden"), with smooth outlines.
- **LOW: clothed thumbs fully exposed** (clothed 462,1185,500,1240 and 1172,1185,1200,1240). **FIXED (t06 + t06f).** They have the same geometry as the bare thumbs below the cuff, and the junctions with the cuff corners are clean.
- **LOW: crisp regular arc of the lit area on the her-left cheek** (bare 658,940,706,1162). **FIXED (t01).** The light falls off over the cheek as one form, with no crisp ellipse and no nested band.
- **LOW: no lighter or pinker palm** (bare 405,1120,500,1250). **IMPROVED (t06).** See the realism palm item.
- **LOW: freckle ridge along the old hem diagonal, both cheeks** (bare 590,1000,800,1225 and 870,1000,1060,1215). **FIXED (t07).**
  - The field is rounder, and at 1x no band runs parallel to the hem.
  - On her right, the 50x50 cell at x 975-1025, y 1125-1175 now measures 17 per 50x50, below its neighbours. The dense lower-outer lobe sits further out, mirroring her left.
  - Measured at the top of the buttock:
    - top_L 5.4 and top_R 4.1 per 50x50
    - reviewer box 4.2
    - upper-inner 10.9 / 8.1
- **LOW: grey-mauve block on the her-left foot** (bare 626,2328,664,2382). **FIXED (t03 + t06d).**
- **LOW: dark brown wedge in the her-right outer lobe** (bare 1002,2362,1034,2388). **FIXED (t03).**
- **LOW: cool grey-mauve armpit/upper-arm shade, both sides** (bare 600,530,680,640 and 990,530,1065,640). **FIXED (t05).** Warmed to the pale-shade palette (216,168,139).
- **LOW: thigh gap as a squared slot** (bare 804,1228,852,1250). **IMPROVED (t02d).** It now has a round arch top.
- **LOW: flat sacral / upper-buttock tone** (bare 700,945,960,1060). **FIXED (t01).** There is form shading over the top of the glutes, and the flat 243,207,180 plate is gone.
- **LOW: clothed cuff-corner fleck** (clothed 596,1073,606,1081). **FIXED (t04b).**
- **LOW: calf check for H1** (bare 598,1780,1058,2000). **NO CHANGE NEEDED.** The back calves match spec 5.62 HH (peak y about 1900). The reviewer's own numbers make the front view the outlier, which is outside this view.

## Extra fixes from my own sweep (not in the reviews)
- **t06b:** clothed her-right hem was slightly thin after t01 (see the stage table).
- **t06c:** bare her-right flank, a 1 px warm fringe between the outline and the band.
- **t06d / t06e:** feet. A pale blob at the top of the her-left strap mark, the clothed her-right outer lobe that was pale while the bare was tan, the her-right outer-ankle tick, and the rim-band streak beside both clothed straps.
- **t06f:** thumb outline kinks left by t06, and the clothed cuff-corner steps.
- **t07 support:**
  - The butt supports start 3 px under the clothed waistband top, so no dot sits on the pale waist strip.
  - The her-left shoulder support now stays 3-5 px inside the hair-edge line. One dot had landed on the hair strand at (671,663), in both images.
  - No dot sits on hair, rim band or ink in either image (checked).

## Checks
- **Regression guard (DECISIONS A)**, `tools2/regguard.py` vs v14a. Maps are in `work/rg_*_v14a.png`.
  - Every changed region is one of the stages above:
    - shoulders/hair edges
    - lower back to thighs
    - forearm flecks
    - wrist
    - hands
    - knees
    - feet
  - "Ink that got lighter" clusters only where a line was intentionally replaced or removed:
    - old hem/fold/crotch lines
    - the long thumbs
    - the waist outline thinning
    - the shoulder lump
    - the hair-fork line
  - The head and face are unchanged (0 px).
- **Against v13** (diff > 3, because v14a had normalised the background by ±1), `work/rg_*_v13.png`. Same regions plus the v14a changes.
- **Silhouette containment** (bare figure outside the clothed silhouette, border-connected background, ±8 tolerance): 328 px (v14a 401, v13 754). These are 1-2 px outline anti-aliasing, and the deepest ones are the pre-existing her-right hip.
- **Freckle tool acceptance:** 81 checks, 0 failed.
  - butt_herleft:
    - crescent clothed mean 31.95 (28-45)
    - tan_near 18.9 (12-25)
    - tan_far 8.2 (0-10)
    - upper 8.45 (3-9)
    - mid 21.2 (11-24)
  - butt_herright: crescent 32.7, tan_near 24.2, tan_far 6.4, upper 6.3, mid 18.5.
  - View tan_near left/right difference: 0.283 (limit 0.3).
  - Shoulders within all limits.
  - Files: `work/freckles_layer_v14.npz`, `work/freckles_dots_v14.json`, `work/freckles_stats_v14.json`.
- **Final 3x tile sweep:**
  - Bare: all rows.
  - Clothed: all rows with content that differs from the bare (the head and legs are pixel-identical to the bare).
  - The areas changed after the sweep were re-checked at 3x and 8x: thumbs (t06f), hair fork (t06g) and her-left shoulder dots.

## Still open (for the lead / v15)
1. Lower-back freckles: needs a spec change (DECISIONS B).
2. Waistband height vs the side views: needs a lead decision across views.
3. Index finger / three fingertips: kept from the v12 geometry (H2).
4. Toeless forefoot wings: constraint E.
5. Feet outline weight steps at the four ankle joins.
6. The thigh-gap top is round now but still a fairly narrow slot at 3x.
7. Minor pre-existing details seen in the sweep, left as they were:
   - a 1 px stair-step on the her-right calf band edge (y 2030-2090)
   - faint light strips along some band inner edges
   - a her-left shoulder-top outline stair-step visible only at 6x
   - the clothed her-right inner-ankle rim band continuing beside the strap (kept as rim style)
