"""Write CHEST_TARGET.md (revision 2). Every number is read from geom17 / checks(), so the MD and target.json agree."""
import numpy as np
import geom17 as G

OUT = ('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/'
       'chest_study/target/CHEST_TARGET.md')
c = G.checks()
p = c['profile']
g1l, g1r = p['G1']['literal'], p['G1']['proposed_rigid']


def f(v, n=1):
    v = round(float(v), n)
    return ('%d' % v) if v == int(v) else ('%.*f' % (n, v)).rstrip('0').rstrip('.')


def pts(seq, n=1):
    return ' '.join('(%s,%s)' % (f(x, n), f(y, n)) for x, y in seq)


def thin(seq, step=6.0):
    out = [seq[0]]
    for q in seq[1:-1]:
        if np.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) >= step:
            out.append(q)
    out.append(seq[-1])
    return out


hem_top = [q for q in G.HEM_TOP_PTS if q[0] <= 800]
ramp = c['default_ramp_rgb']
ramp_e = c['default_ramp_e']
leads = p
md = f"""# CHEST_TARGET (fix17, revision 2): one measured chest from the originals

All numbers are px in each view's own v14 frame: front 1696x2528 (HH 331) and herleft 1664x2496 (HH 334). Both equal "@333" within 1 px.
- `target.json` is the machine-readable copy. `tools/geom17.py` is the single source: it holds the geometry and `checks()`, and both this file (`tools/make_md.py`) and the JSON (`tools/make_json.py`) are generated from it.
- `evidence_sheet.png` shows your originals, ours now, the target lines, and a rough painted preview of the target and every option.
- `overlays/` holds the target lines over our front and herleft art, clothed and bare, at 1x and 2x.
- Revision 1 is kept in `prev/`.

## Originals used

Five independent drawings, measured at HH 333:

| Tag | Original | View |
|---|---|---|
| A | 58a6821a | sitting, 3/4 |
| B | 6df88b20 main panel | bike, 3/4 |
| S | 7570699c (= the 6df88b20 top strip) | the only frontal bust |
| TR | 9a2d88df top-right panel (= 0d02bfb4, pixel-identical) | standing, about 18 deg; measured levelled |
| R | 12798f63 | low camera; used as the lower limit |

- af7a4a11 and 2ce65b02 are renders and were not used. Feedback markups were not used as truth. cb07da2d was never opened.
- Rules kept: the nipple positions (front (709,579) / (891,579); herleft (667,576), apex x 663); K5 / G2 = B as the default; PALE_R; the RULES_V15 soft tan ramp as the default; DECISIONS L5 Q1 (MED under the shirt); the G7 logo box.

## What changed from revision 1

- **Hem top N+14.5** (was 17), following the frontal S (13-14.6, two scans). The nipple bump now sits {f(c['nipple_bump_bottom_to_hem_top'])} px above the hem (S 3.7-4.5; rev 1 7.5). Exposed underside {f(c['exposed_at_nipple_column'])} px = {f(c['exposed_over_NF'], 3)} NF (originals 0.51-0.71).
- **Lateral end** of the under-curve {f(c['lateral_end_px_lateral_of_nipple'])} px lateral of the nipple (was 48); chord {f(c['chord_over_NS'], 3)} NS.
- **Hem and tan line run to the outline ink** (front x 635.5 / 964.5; profile x 834, under the arm ink).
- **Tan options:** rev-1 option O (PALE_R strip in both images) is withdrawn. New options C (crisp edge, MED strip) and C+ (crisp edge, light strip in the clothed image only). Q1 now says the colour changes too.
- **Lune shading is relative to the tan map** (no absolute TAN mid tone any more).
- **Front breast top and profile upper-pole change both stop 38 px above the nipple**, below the collar trim.
- **Bare lateral outline kept at x >= 655**; its crossing with v14's line is stated.
- **Side view rebuilt.** P3 (stomach line back 14 px, nipple kept) is the default; P2 (bust 12 px forward) the alternative; P1 is now "no silhouette change" and is marked not recommended. The 27 px depth is re-derived from the three-quarter study's projection advice and labelled an estimate; depths read off the turned 9a2d88df silhouette are withdrawn.
- **Profile crease closes on the hem bottom** at the front's lateral-end height; **profile hem front edge 1 px outside the skin**; herleft print x0.90, 6 px back.
- **Lead amendments proposed** for G1 (rigid chest field, crop-hem row) and RULES 4.5 (restore source and box).
- **Q3** restated with the real ball offsets; **Q4** (faint shirt shading) added. A rough painted preview of every option is on the evidence sheet.

## 0. Shared bust (the same 3D bust in every view, nipple-relative)

| | dy from nipple | Evidence (@333) |
|---|---|---|
| Breast top (soft, no ink) | {f(G.TOP_DY)} | low confidence (N-30..N-48); front soft top and the end of the profile upper-pole change |
| Hem top (front at the nipple column; profile front edge) | **+{f(G.HEM_TOP_DY)}** | S 13-14.6 (frontal), A 10, B 19, TR 20-23, R 24 |
| Hem bottom | **+{f(G.HEM_TOP_DY + G.BAND)}** (band **{f(G.BAND)}**) | band 11.4-12.3 in all panels |
| Fold / lowest point (NF) | **+{f(G.NF)}** | S 51, R 58, B 62, TR 71-78, A 77; mean 64.6 |
| Exposed at the nipple column | **{f(c['exposed_at_nipple_column'])}** ({f(c['exposed_over_NF'], 3)} NF, {f(c['exposed_over_band'], 2)} bands) | 0.51-0.71 NF |
| Crease meets the hem bottom (front lateral end; profile crease end) | **+{f(c['lateral_end_dy'])}** both | mismatch {f(p['crease_vs_front_dy_mismatch'], 2)} |
| Profile apex to fold | {f(p['apex_to_fold_dx_P3'])} px back | estimate, see 2b |

G1 later shifts the art (front +11, profile +14.5). With the rigid field proposed in section 4 every chest point moves by the same amount and these offsets hold in both views.

## 1. FRONT

Nipples (709,579) her right and (891,579) her left; mid x 800; her left mirrors her right (x -> 1600 - x).

### 1a. Hem (crop-top band)

- **Top edge rule:**
  - y **{f(G.HEM_LEVEL)}** level from x 709 to 772 and from 828 to 891 (straight over both breasts);
  - centre V-dip {f(G.V_DIP)} px at x 800, shaped 3*(1-|x-800|/28)^1.5;
  - lateral fall with d = px lateral of the nipple column: 0.0044 d^2 (d <= 40), 7.04 + 0.35 (d - 40) beyond; 4 @30, 7 @40, 14 @60, 18.8 at the outline ink (x 635.5 / 964.5).
- **Top points (her right; her left mirrors):** {pts(hem_top, 2)}.
- **Bottom points:** the top + {f(G.BAND)} everywhere: hem bottom {f(c['hem_bottom_at_nipple_column'])} at the nipple column, {f(c['hem_bottom_centre_x800'])} at the centre.
- **Band build:** top ink 1.5-2 px (80,0,34); red fill (198,40,34); bottom ink 2 px (53,6,3).
- **What changes against v14** (v14 measured at x 709: top ink 599, red 601-609, bottom 613):
  - at the nipple column the top moves up only {f(599 - c['hem_top_at_nipple_column'])} px (599 -> {f(c['hem_top_at_nipple_column'])});
  - the big change is at the sides: v14's top edge is 612 at x 680, 621 at x 665 and 631 at x 650; the target's is {f(G.hem_top_y(680))}, {f(G.hem_top_y(665))} and {f(G.hem_top_y(650))} ({f(612 - G.hem_top_y(680), 0)}, {f(621 - G.hem_top_y(665), 0)} and {f(631 - G.hem_top_y(650), 0)} px higher), and it ends at {f(c['hem_top_at_outline_x635.5'])} on the outline ink (x 635.5);
  - band 14-15 -> 12; centre dip 7 -> 3. v14's hem is highest at x 750 (top ink 594, red 596), 41 px medial of the nipple.
- **Evidence:** the straight bridge with a 2-4 px centre dip comes from S and TR. A arches about +25 over the near breast and B has a step; both come from the camera turn. The fall (7 within 40 px) comes from the 3q study (7-10) and S (3.5-5 per 30 px).
- **Shirt:** white (236,234,235); side wedges (161-167,164-167,179-182) along the lateral outline. Form shading over the breast is option F (1g).

### 1b. Under-curve (visible lower outline = the crease), her right

- **Lowest point** ({f(c['lowest_point'][0])}, {f(c['lowest_point'][1])}): {f(c['lowest_vs_nipple_dx_medial'])} px medial of the nipple (A, B, S 0-8).
- **Lateral end** ({f(c['lateral_end'][0])}, {f(c['lateral_end'][1])}) on the hem bottom: {f(c['lateral_end_px_lateral_of_nipple'])} px lateral of the nipple, dy {f(c['lateral_end_dy'])}.
- **Medial end** ({f(c['medial_end'][0])}, {f(c['medial_end'][1])}): the curve **closes up into the hem bottom ink**, as in all 5 originals (v14 stops 18 px short).
- **Visible points:** {pts(thin(G.UNDER_VIS_R))}.
- **Construction:** NF units, origin at the lowest point; medial du 0..0.8 with v {', '.join(f(v, 3) for v in G.MED_V)}; lateral du 0.1..1.1 with v {', '.join(f(v, 3) for v in G.LAT_V)}; uniform Catmull-Rom. Consensus U of A, B, S, TR and R (`study_other_angles/work/compare.json`).
- **Shape checks:** chord {f(c['visible_chord'])} ({f(c['chord_over_NS'], 3)} NS); nipple at {f(c['nipple_along_chord_from_medial'], 3)} along the chord from the medial end; flat bottom {f(c['flat_bottom_over_chord'] * 100, 1)} % of the chord; depth / half-chord {f(c['depth_over_half_chord'], 3)}; medial rise {f(c['medial_rise_deg_last_10px'])} deg, lateral rise {f(c['lateral_rise_deg_first_10px'])} deg; 46 px lateral of the lowest point the curve is still {f(c['lateral_below_hem_bottom_46px_out'])} below the hem bottom (S 11-13 and then hidden); gap {f(c['gap_at_hem'])} at the hem (S 52-58.5, B 52, TR 54), {f(c['gap_10px_below_hem'])} at 10 px below, {f(c['gap_20px_below_hem'])} at 20 px below.
- **Her left:** the mirror; lateral end ({f(G.LAT_END_L[0])},{f(G.LAT_END_L[1])}), medial end ({f(G.MED_END_L[0])},{f(G.MED_END_L[1])}), lowest point ({f(G.LOW_L[0])},{f(G.LOW_L[1])}).
- **Ink:** dark red-brown (42-76,7-21,2-6), R samples (45,6,0); 1 px at the lateral end, 2.5-3 px lower-lateral and lower-medial, 1-1.5 px where it climbs into the hem; **one lost section** x {f(G.INK_LOST_R[0])}-{f(G.INK_LOST_R[1])} her right and x {f(G.INK_LOST_L[0])}-{f(G.INK_LOST_L[1])} her left.

### 1c. Exposed underboob region and its shading

- Each lune covers **{c['lune_area_px2']} px^2**, {f(c['lune_width_at_half_depth'])} px wide at half depth (polygon `front.exposed_underboob`). v14 2783; frontal originals about 2000-2327; 3/4 originals 4156-5585.
- **Base colour = the tan map** of the chosen Q1 option. Under the default soft ramp at the nipple column (e and colour):

  | Below the hem bottom | +0 | +9 | +19 | +{f(c['exposed_at_nipple_column'], 0)} (fold) |
  |---|---|---|---|---|
  | e | {' | '.join(f(v, 3) for v in ramp_e.values())} |
  | colour | {' | '.join(str(tuple(v)) for v in ramp.values())} |

  The lower breast never becomes full TAN (RULES 2.2).
- **Shading multiplies the base** (it never sets an absolute colour):
  - **core shadow** 5-8 px just above the crease, up to 50 % toward the local shade tone (about x(0.90,0.86,0.83) at the peak);
  - **lit oval** centred at ({f(G.LIT_OVAL_R['centre'][0])},{f(G.LIT_OVAL_R['centre'][1])}), {G.LIT_OVAL_R['size'][0]}x{G.LIT_OVAL_R['size'][1]} (her left mirrored), x(1.03,1.11,1.14) at the centre; half strength under the soft default;
  - optional **light line** 1-2 px just under the crease, x(1.02,1.05,1.07) (S reaches x(1.06,1.16,1.24)).
- No specular spots, no airbrush, no dark band, no cast shadow on the ribs in the front view.

### 1d. Bare outline (her right; her left mirrors it)

- **Lateral line:** {pts(G.LAT_OUTLINE_R)}. Ink up to y {f(G.LAT_OUTLINE_INK_TO_Y)}; above that a soft form edge only. Minimum x {f(c['bare_lateral_outline_min_x'])}.
- **Against v14's breast line** (ink centre x 652 / 655 / 656 / 658 / 661 at y 566 / 578 / 590 / 602 / 614): the new line is 17 px medial at y 566, 7 at y 578, 1 at y 590, crosses it near y 592 and is 3-6 px lateral at y 602-614. It stays at least 15 px from the torso side ink (x 634-641), so the two contours never crowd. **Erase** v14's junction ink running into the armpit (x 641-653, y 550-566).
- **Medial line:** {pts(G.MED_OUTLINE_R)}. Ink up to y {f(G.MED_OUTLINE_INK_TO_Y)} (new; v14 has no inner line).
- Soft breast top y {f(c['breast_top_y'])} (N{f(G.TOP_DY)}). Bare width {f(c['bare_width_lateral_to_medial'])} px ({f(c['bare_width_over_NS'], 3)} NS); height top to fold {f(c['breast_height_top_to_fold'])}; nipple at {f(c['nipple_height_fraction_from_fold'], 3)} of the height above the fold.
- In the clothed view the same lines exist under the shirt but are not drawn.

### 1e. Tan (bare art; the pattern follows the clothed shirt)

- **50 % tan line** = hem bottom + w: w 9 on the breasts, thinning smoothly (cosine) to 4 at x 800 between x 770 and 830; it follows the hem fall and runs to the outline ink. y {f(c['tan_line_at_nipple_column'])} at the nipple columns, {f(c['tan_line_at_centre'])} at the centre.
- **MED** (239,181,161): everything the clothed shirt covers. **TAN** (227,160,136): below the line, and the neckline V (RULES w -13, unchanged).
- **Default (RULES_V15 crop row, G3 b):** soft S-ramp, e = 0.4 + 0.6 / (1 + exp(-(d - w) / (80/4.4))); no visible edge.
- **Option C:** a crisp 2 px edge at the same line; the strip above it is MED (DECISIONS L5 Q1) in both images.
- **Option C+:** crisp edge AND the strip painted (246,201,180), as light as the originals' strip (243-252,191-214,162-187), **in the clothed image only**; the bare image keeps MED so the strip is never lighter than the skin the shirt covers. This changes the colour, not only the edge.
- All five originals show a crisp light strip; the user's earlier picks (MED under the shirt, soft T-shirt lines) give the default. This is Q1.

### 1f. K5 and logo

- **Clothed (G2 = B, default):** nipple bumps (709,579) and (891,579), 22x19; ball bumps (686,579), (732,579), (868,579), (914,579), 12x10. Bump bottom to hem top: nipple {f(c['nipple_bump_bottom_to_hem_top'])}, medial ball {f(c['medial_ball_bump_bottom_to_hem_top_x732'])}, lateral ball {f(c['lateral_ball_bump_bottom_to_hem_top_x686'])} (S: 3.7-4.5, 4 and 0).
- **Q3 alternative (follow the curve, S):** her right balls (686,588) and (732,581), her left (868,581) and (914,588): outer ball 9 px lower so its bump touches the hem ({f(c['Q3alt_lateral_ball_bump_bottom_to_hem_top'])} px), inner 2 px lower ({f(c['Q3alt_medial_ball_bump_bottom_to_hem_top'])} px). In S the outer ball is 9-11 @333 lower, the inner about 2; TR 5-6, R 4.
- **Bare:** balls (698,579), (720,579), (880,579), (902,579); 4 px balls on a 1.5 px bar.
- Bump ink #140B0E, shadow #A9BACB (RULES_V15). Logo after G7: x 866-928, y 521-564, above the bumps as in A, B, S and TR.

### 1g. Shirt form shading (option F, Q4)

- Default **off**: S shows plain white over the bust.
- Option: a faint grey crescent following the bare outline under the shirt, from about 20 px above the nipple into the hem, at most 38 % of (163,166,181); never a slab. A, B and TR show 18-30 px wide crescents starting 19-27 px above the nipple.

## 2. HERLEFT profile (faces image-left). Herright = mirror, u = 1663 - x

Nipple (667,576); bare apex x 663. There is no true-profile original: the heights come from section 0, the depth is an estimate (2b).

### 2a. Side options (the bust must stick out past the stomach, as in every original)

| Option | What changes | Bust leads stomach, bare / clothed knob | Nipple x |
|---|---|---|---|
| **P3 (default)** | stomach contour back {f(G.P3_SHIFT)} px from y 645 to 960, cosine ease back to v14 by y 1060 (waistband 1074 unchanged); navel notch and K2 piercing move with it | **{f(p['P3_bare_apex_leads_belly'])} / {f(p['P3_clothed_knob_tip_leads_belly'])}** | kept |
| P2 | whole bust 12 px forward; torso = v14 | {f(p['P2_bare_apex_leads_belly'])} / {f(p['P2_clothed_knob_tip_leads_belly'])} | 663 -> 651 (breaks the rule) |
| P1 (not recommended) | no silhouette change below the hem; v14 lower pole and torso; fold on the v14 line ({f(p['fold_P1'][0])},{f(p['fold_P1'][1])}) | {f(p['P1_bare_apex_leads_belly'])} / {f(p['P1_clothed_knob_tip_leads_belly'])} | kept |

- v14 today: the stomach (x {f(p['v14_belly_min_x_y700_800'])}, y 700-800) is {f(p['v14_belly_ahead_of_bare_apex'])} px **ahead** of the bare apex; the clothed shirt flares to x {f(p['v14_clothed_most_forward_x'])}.
- **P3 stomach contour** (bare; clothed below the hem is the same): {pts(thin(G.HL_RIBS_P3, 20))}.
- P3 is a torso-silhouette edit in the clothed and bare herleft and herright: it needs the lead's sign-off and the fix16 outline strokes rewritten (section 4).

### 2b. Lower pole and fold (P3 and P2)

- **Points:** {pts(G.HL_LOWER)}; from the apex (663,576).
- **Fold** ({f(G.HL_FOLD[0])},{f(G.HL_FOLD[1])}): {f(p['apex_to_fold_dx_P3'])} px behind the apex at dy +64. Under P3 this is v14's under-bust line + 14; 20 px below the fold the ribs sit {f(p['P3_ribs_20px_below_fold_behind_apex'])} px behind the apex.
- **Depth is an estimate.** The three-quarter study predicts a true-profile projection of 43-70 (advice 50-57). Chord method (breast top at s 50 to the fold): P3/P2 {f(p['chord_projection_top_s50_P3_P2'])}, P1/v14 {f(p['chord_projection_top_s50_P1_v14'])}. Rev-1 x-offsets from the turned 9a2d88df silhouette are withdrawn.
- **Crease round the side (P3):** {pts(G.HL_CREASE)}. It is the front lune's lateral branch seen from the side and ends **on the hem bottom** at dy {f(p['crease_end_dy'])}, the same as the front's lateral end. P1 crease: same heights from ({f(G.HL_CREASE_P1[0][0])},{f(G.HL_CREASE_P1[0][1])}).
- Exposed lower-pole region: {p['lune_area_px2_P3']} px^2 (P3); {p['lune_area_px2_P1']} (P1).

### 2c. Upper pole (bare)

- v14's outer ink edge minus a fullness gain, only from s 8 to s 38 above the nipple (the shared breast top), so the change stays below the collar trim (which meets the contour at s 42-56). The nipple itself (s -8..8) is v14's.

  | s above the nipple | {' | '.join(str(s) for s in G.UP_S)} |
  |---|{'---|' * len(G.UP_S)}
  | px fuller than v14 (outer edge) | {' | '.join(f(v) for v in G.UP_GAIN)} |

- **Points (top to nipple):** {pts(thin(G.HL_UPPER, 5))}.
- Low confidence: the turned TR is fuller still, but it is a turned view.

### 2d. Hem, shirt and print

- **Hem front edge** {pts(G.HL_HEM_FRONT_EDGE, 2)}: 1 px outside the bare skin; the corners sit {f(p['hem_front_corner_behind_bare_apex'][0])}-{f(p['hem_front_corner_behind_bare_apex'][1])} px behind the bare apex and {f(p['hem_front_corner_behind_knob_tip'][0])}-{f(p['hem_front_corner_behind_knob_tip'][1])} behind the knob tip.
- **Hem top:** {pts(G.HL_HEM_TOP, 2)}. Depth z behind the front edge maps to the front's lateral distance d by z = 1.7 d, so the profile hem falls exactly as the front hem ({f(p['hem_top_drop_at_x834'])} px by x 834). It ends at x 834, under the arm's front outline (ink 835-838).
- **Hem bottom:** the top + 12, from ({f(G.HL_HEM_FRONT_BOT[0], 2)},{f(G.HL_HEM_FRONT_BOT[1])}) to ({f(G.HL_HEM_BOT[-1][0])},{f(G.HL_HEM_BOT[-1][1], 2)}).
- **Clothed contour:** above the knob the bare upper pole + 1 px; knob tip x 659 (K5); below the knob {pts(G.HL_SHIRT_BELOW_KNOB, 2)}; below the hem the bare lower pole. The shirt **tucks under the tip** (v14 flared forward to x 653).
- **Print** (RULES bbox x 678-753, y 546-589): scale x0.90 about its top-left and move 6 px back, to about x 684-750, y 546-585, so it clears the knob, the near-ball bump and the new hem top (590.5-593 there).

### 2e. Tan and K5 (profile)

- **Tan 50 % line** = hem bottom + 9: {pts(thin(G.HL_TAN_LINE, 30), 1)}. Same rule and options as the front.
- **K5 clothed:** knob centre y 576, height 21, tip x 659; near-ball bump (668,577) 12x10 (Q3 alternative (668,585)). **Bare:** near ball (667,577), d 4.

### 2f. Herright

- Mirror the herleft target (u = 1663 - x): nipple (996,576); fold ({f(1663 - G.HL_FOLD[0])},{f(G.HL_FOLD[1])}); hem front edge ({f(1663 - G.HL_HEM_FRONT_TOP[0], 2)},{f(G.HL_HEM_FRONT_TOP[1])}); P3 stomach contour mirrored.
- herright v14a is not an exact mirror today: it is forward of the mirrored herleft by {', '.join('%s px at y %s' % (f(v), k) for k, v in p['herright_v14a_forward_of_mirrored_herleft_px'].items())}. The build in section 4 (RULES 4.5 amendment) removes this by construction.

## 3. BACK

- No original shows her chest from behind. The widest bare front outline is x 655 / 945, inside the torso sides (634-641 / 959-966), and the arms and hair hide the bust-level torso sides in the back view.
- **No change to the back.** P3 changes only the side-view stomach contour.

## 4. Amendments proposed to the lead (RULES_V15, G1_DECISION and the fix16 curves are not changed here)

1. **G1 chest field (herleft, mirrored for herright).**
   - Problem: G1 runs on the merged base, chest included. Its literal field (PCHIP 451->451, 575.5->590, 614->626, 888->888) squeezes the profile bust: hem top dy {f(g1l['hem_top_dy'])}, hem bottom {f(g1l['hem_bottom_dy'])}, band {f(g1l['band'])}, NF {f(g1l['fold_dy_NF'])} against the front's 64, exposed {f(g1l['exposed'])}.
   - Proposed: PCHIP knots 451->451, 530->544.5, 540->554.5, 650->664.5, 660->674.5, 888->888. This is exactly +14.5 over y 540-650 (max deviation {f(g1r['max_deviation_from_rigid_14.5_over_y540_650'], 3)} px), so the bust keeps 14.5 / 26.5 / 64.
   - **Crop-hem row:** G1's row is 537 +/- 8 below the crown, which is v14 front's own value, not measured on the originals. The target puts the crop hem bottom at {f(p['G1']['front_crop_hem_bottom_centre_below_crown_78'])} below the crown (front centre) and {f(g1r['profile_crop_hem_below_crown_89'])} (profile), so the profile would fail by 1 px. Proposed row: about **529 +/- 8** (hem bottom at N+25..30, as in the originals).
2. **RULES 4.5 (herright clothed chest restore).**
   - Problem: the restore box (x 895-1015, y 520-600; 610 after G1) is filled from the frozen herright v14a. That would undo every clothed change here (knob, tuck, hem front corner, upper pole), and the box would cut the new hem, which spans y 590.5-617 inside the box (605-632 after G1).
   - Proposed: restore from the **new herleft clothed chest with the print painted out, mirrored** (u = 1663 - x); box x 895-1015, y 520-635 in the post-G1 frame.
3. **P3 outline strokes** (only if the user picks P3, the default): rewrite in `fix16/outline/herleft/bare_curves.json` and `clothed_curves.json` the strokes `bellyF` (y 611-877), `bellyF2` (893-1053), `lowBreastB` (568-674), `nippleB` (542-617), `chestB` (479-579) and the `underbust` hand stroke (690,643.4)->(674,641.2), to the 2b/2c/2a curves; herright mirrored. This is a torso-silhouette change and needs the lead's sign-off.
4. **Herleft print** x0.90 and 6 px back (2d); herright follows through item 2.

## 5. Uncertainties

1. **Breast top and upper pole are low confidence.** The originals crop or hide them; N-38 is set, not measured.
2. **Hem height spread.** The originals range from N+10 to N+24. Revision 2 follows the frontal S (14.5), not the mean (17).
3. **The profile depth is an estimate.** No true side view exists; 27 px comes from the three-quarter study's projection advice (2b).
4. **Perkiness.** The nipple sits at {f(c['nipple_height_fraction_from_fold'], 2)} of the bare breast height; the A and B crescent tips suggest about 0.76. Not changed; the evidence conflicts.
5. **Torso width.** S measures 0.976 HH at fold level, ours about 1.02 (about 4 % wider). This is small and is not used to explain the bust.
6. **The painted preview is rough.** It is a judging aid, not production art (`tools/mock17.py`).
7. **Line weights and colours** come from 5 JPEG drawings; ranges are given rather than single values.

## 6. Questions for the user

1. **Q1, the tan edge under the crop top.** Your drawings show a crisp, light strip (about 9 px) under the hem, then tan. Our rule (your earlier picks: medium tan under the T-shirt, soft T-shirt lines) fades softly. Choose: **S** = keep the soft fade (default); **C** = crisp edge, strip in the medium tan; **C+** = crisp edge and the strip painted as light as in your drawings, in the clothed picture only (a different colour, not just a different edge).
2. **Q2, the side view.** In our side view the stomach sticks out as far as the nipple; in your drawings the bust clearly sticks out past it. **P3** (recommended) pulls the stomach line back 14 px and keeps the nipple; **P2** moves the whole bust 12 px forward; **P1** leaves it, which still does not look like your drawings.
3. **Q3, the two small bumps beside each nipple bump.** Keep them level (the rule you approved), or let them follow the curve as in your front-on drawing (inner one about 2 px lower, outer one 9 px lower so it touches the hem)?
4. **Q4, shading on the shirt.** Your sitting, bike and standing drawings show a light grey shadow on the shirt following each breast; the front-on drawing is plain white. Add a faint version, or keep the shirt plain white (default)?

## Files

- `CHEST_TARGET.md` (this file) and `target.json`.
- `evidence_sheet.png` (2360x3890). Rows: 1 your originals; 2 ours now; 3 target lines over ours; 4 rough paint of the target next to your front drawings; 5 the front options (C, C+, Q3, Q4) and v14; 6 your standing drawing and the side options P3, P3 bare, P2, P1. Then the legend, what changes in plain words, and the questions.
- `overlays/overlay_{{front,herleft}}_{{clothed,bare}}_{{1x,2x}}.png`.
- `tools/geom17.py` (geometry + `checks()`), `mock17.py` (rough paint), `draw17.py`, `make_overlays.py`, `make_evidence.py`, `make_json.py`, `make_md.py`.
- `prev/`: revision 1 (MD, JSON, sheet, overlays, tools).
"""
open(OUT, 'w').write(md)
print(OUT, len(md))
