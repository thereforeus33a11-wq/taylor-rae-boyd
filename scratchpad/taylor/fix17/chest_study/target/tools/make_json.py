"""Write target.json (machine-readable chest target, revision 2) from geom17. Every number comes from geom17."""
import json
import numpy as np
import geom17 as G

OUT = ('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/'
       'chest_study/target/target.json')


def R(v, n=1):
    if isinstance(v, dict):
        return {str(k): R(x, n) for k, x in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)):
        return [R(x, n) for x in v]
    if isinstance(v, (float, np.floating)):
        f = float(v)
        return round(f, 3) if abs(f) < 2 else round(f, n)
    if isinstance(v, np.integer):
        return int(v)
    return v


def thin(pts, step=3.0):
    out = [pts[0]]
    for p in pts[1:-1]:
        if np.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= step:
            out.append(p)
    out.append(pts[-1])
    return out


chk = G.checks()
pc = chk['profile']
ORIG = {'A': '58a6821a (sitting, 3/4 10-20 deg)', 'B': '6df88b20 main (bike, 3/4 10-20 deg)',
        'S': '7570699c = 6df88b20 top strip (the only frontal bust)',
        'TR': '9a2d88df top-right = 0d02bfb4 (standing, ~18 deg; measured levelled)',
        'R': '12798f63 (low camera; lower limit)'}

shared = {
    'NF_nipple_to_fold': G.NF, 'hem_top_dy': G.HEM_TOP_DY, 'hem_bottom_dy': G.HEM_TOP_DY + G.BAND,
    'band': G.BAND, 'exposed_at_front': G.NF - G.HEM_TOP_DY - G.BAND, 'breast_top_dy_soft': G.TOP_DY,
    'lowest_point_dx_medial_front': G.LOW_DX, 'gap_at_hem_front': G.GAP,
    'apex_to_fold_dx_profile_P3_P2': G.HL_FOLD[0] - G.APEX_X,
    'crease_end_dy_front_and_profile': pc['crease_end_dy'],
    'evidence': {'NF': 'S 51, R 58, B 62, TR 71-78, A 77 @333; mean 64.6',
                 'hem_top_dy': 'S 13-14.6 (two independent scans; the only frontal bust), A 10, B 19, TR 20-23, R 24. '
                               'Rev 1 used the mean 17; both reviews showed the frontal drawing has the bumps sitting on '
                               'the hem, so rev 2 follows S',
                 'band': 'all originals 11.4-12.3 @333', 'breast_top': 'low confidence, N-30..N-48',
                 'gap': 'S 52-58.5, B 52, TR 54', 'lowest_point': 'A, B, S 0-8 px medial'},
    'rule': 'front and profile use these same nipple-relative heights (one 3D bust). After G1 place by these offsets '
            'from the nipple; see lead_amendments.G1 for the rigid chest field that makes G1 keep them.'}

front = {
    'frame': 'front v14, 1696x2528 (HH 331); her right = image left; her left = mirror x -> 1600 - x',
    'nipples': {'her_right': G.NIP_R, 'her_left': G.NIP_L},
    'hem': {
        'top_edge_rule': {'level_y': G.HEM_LEVEL, 'level_between_x': [709, 772, 828, 891],
                          'centre_v_dip_px': G.V_DIP, 'v_dip_shape': '3*(1-|x-800|/28)^1.5 for |x-800|<28',
                          'lateral_fall_px_vs_d': 'd = px lateral of the nipple column: 0.0044*d^2 (d<=40), '
                                                  '7.04+0.35*(d-40) (d>40); 4 @30, 7 @40, 14 @60, 18.8 @73.5',
                          'ends_at_outline_ink_x': [G.HEM_X_END_R, G.HEM_X_END_L]},
        'top_edge_points': G.HEM_TOP_PTS, 'bottom_edge_points': G.HEM_BOT_PTS, 'band_px': G.BAND,
        'band_build': 'outer ink to outer ink 12: top ink 1.5-2 px (80,0,34), red fill (198,40,34), bottom ink 2 px '
                      '(53,6,3)',
        'change_vs_v14': {'at_nipple_column_top': '599 -> 593.5 (5.5 px up)', 'at_x680_top': '612 -> 597.2',
                          'at_outline_x635.5_top': 'v14 621-635 at x 665/650 -> 612.3 at the outline',
                          'band': '14-15 -> 12', 'v14_hem_highest_at_x750': 'v14 red top 596 at x 750, 594 top ink',
                          'centre_dip': 'v14 7 -> 3'},
        'bump_gaps_to_hem_top': {'nipple_bump': chk['nipple_bump_bottom_to_hem_top'],
                                 'medial_ball_bump_x732': chk['medial_ball_bump_bottom_to_hem_top_x732'],
                                 'lateral_ball_bump_x686': chk['lateral_ball_bump_bottom_to_hem_top_x686'],
                                 'originals_S': 'nipple 3.7-4.5, inner ball 4, outer ball 0'},
        'evidence': 'straight bridge with a 2-4 px centre dip: S/7570699c and TR. A arches about +25 over the near '
                    'breast and B has a step; both come from the camera turn (near-front study). Fall 7 within 40 px '
                    'lateral: 3q study 7-10, S 3.5-5 per 30 px. Band 12: all panels 11.4-12.3 @333.'},
    'under_curve': {
        'her_right_visible': thin(G.UNDER_VIS_R), 'her_left_visible': thin(G.UNDER_VIS_L),
        'control_points_nf_units': {'origin': 'lowest point (715, 643.3); x medial +, y down; NF 64',
                                    'medial_du': G.MED_DU, 'medial_v': G.MED_V,
                                    'lateral_du': G.LAT_DU, 'lateral_v': G.LAT_V,
                                    'interpolation': 'uniform Catmull-Rom (geom17.catmull); medial end on the hem '
                                                     'bottom at x 772'},
        'lowest_point': {'her_right': G.LOW, 'her_left': G.LOW_L},
        'medial_end_on_hem_bottom': {'her_right': G.MED_END_R, 'her_left': G.MED_END_L},
        'lateral_end_on_hem_bottom': {'her_right': G.LAT_END_R, 'her_left': G.LAT_END_L,
                                      'px_lateral_of_nipple': chk['lateral_end_px_lateral_of_nipple'],
                                      'evidence': 'S: arm still 11-13 below the hem bottom 46 px lateral of the '
                                                  'lowest point; target 18.4 (rev 1 closed 6 px sooner)'},
        'ink': {'rgb_range': [[42, 76], [7, 21], [2, 6]], 'R_12798f63': (45, 6, 0),
                'width_px': '1 at the lateral end, 2.5-3 lower-lateral and lower-medial, 1-1.5 where it climbs into '
                            'the hem', 'lost_section_x': {'her_right': G.INK_LOST_R, 'her_left': G.INK_LOST_L}},
        'evidence': 'consensus U of A, B, S, TR, R in NF units (study_other_angles/work/compare.json); medial closure '
                    'into the hem bottom ink in all 5.'},
    'bare_outline': {
        'lateral_her_right': G.LAT_OUTLINE_R, 'lateral_ink_up_to_y': G.LAT_OUTLINE_INK_TO_Y,
        'medial_her_right': G.MED_OUTLINE_R, 'medial_ink_up_to_y': G.MED_OUTLINE_INK_TO_Y,
        'lateral_her_left': G.LAT_OUTLINE_L, 'medial_her_left': G.MED_OUTLINE_L,
        'breast_top_soft_y': G.BREAST_TOP_Y, 'breast_top_x_her_right': G.BREAST_TOP_X_R,
        'lateral_min_x': chk['bare_lateral_outline_min_x'],
        'vs_v14_lateral_line': 'v14 bare breast ink (centre) is at x 652 / 655 / 656 / 658 / 661 at y 566 / 578 / '
                               '590 / 602 / 614. The new line is 17 px medial at y 566, 7 at y 578, 1 at y 590, '
                               'crosses it near y 592, and is 3-6 px lateral at y 602-614. It never comes closer than '
                               '15 px to the torso side ink (x 634-641). v14\'s junction ink running into the armpit '
                               '(x 641-653, y 550-566) is erased; above y 582 the new line is a soft form edge only.',
        'clothed': 'same lines exist under the shirt but are not drawn (dashed in the overlays)'},
    'exposed_underboob': {'her_right_polygon': thin(G.lune_polygon_r(), 4),
                          'her_left_polygon': thin(G.mirror_front(G.lune_polygon_r()), 4),
                          'area_px2_each': chk['lune_area_px2'],
                          'evidence': 'frontal S about 2000, B 2327; 3/4 TR 4156, A 5585 px2 @333; v14 2783. Larger '
                                      'than rev 1 (2735) because the hem rose 2.5 px and the lateral end moved out.'},
    'shading_relative_to_base_map': {
        'base': 'the base colour of every lune pixel is the tan map value tone(e) of the chosen Q1 option (default: '
                'RULES_V15 soft ramp). Shading multiplies that base; it never sets an absolute colour.',
        'default_lune_colours_at_nipple_column': chk['default_ramp_rgb'],
        'default_e_at_nipple_column': chk['default_ramp_e'],
        'core_shadow': {'width_px': G.CORE_SHADOW_PX, 'rule': 'just above the crease line, up to 50 % toward the '
                        'local shade tone (tone(e, lit=False)); at the peak this is about x(0.90,0.86,0.83)'},
        'lit_oval': {'her_right': G.LIT_OVAL_R, 'rule': 'x(1.03,1.11,1.14) at the centre, Gaussian falloff; half '
                     'strength (x(1.015,1.055,1.07)) under the soft default'},
        'light_line_under_crease_optional': {'px': [1, 2], 'rule': 'x(1.02,1.05,1.07) (preview); S reaches '
                                             'x(1.06,1.16,1.24)'},
        'never': ['specular spots', 'a dark slab or band', 'airbrush gradients', 'cast shadow on the ribs (front)']},
    'k5': {'clothed': G.K5_CLOTHED, 'bare': G.K5_BARE, 'Q3_alternative_clothed': G.K5_Q3_ALT,
           'gaps_Q3_alt': {'lateral_ball_bump_to_hem': chk['Q3alt_lateral_ball_bump_bottom_to_hem_top'],
                           'medial_ball_bump_to_hem': chk['Q3alt_medial_ball_bump_bottom_to_hem_top']},
           'rule': 'G2 = B unchanged (default). Originals: spacing +-23-25, nipple bump 22-25 x 20-21, balls 10-15 '
                   'wide. In S the outer ball is 9-11 @333 lower than the nipple (on the hem), the inner about 2; TR '
                   '5-6, R 4 (user question 3).'},
    'logo_box_after_G7': G.LOGO_BOX,
    'tan': {
        'line_50pct': thin(G.tan_line_front(), 6),
        'at_nipple_column': chk['tan_line_at_nipple_column'], 'at_centre': chk['tan_line_at_centre'],
        'w_px': 'hem_bottom + 9 on the breasts, thinning smoothly (cosine) to 4 at x 800 between x 770 and 830; runs '
                'to the outline ink at x 635.5 / 964.5',
        'zones_bare': {'MED': 'everything the clothed shirt covers: both breasts above the line, the chest outside '
                              'the neckline V',
                       'TAN': 'below the line (lower breast, sternum gap, ribs); the neckline V (RULES w -13)'},
        'default_soft': 'RULES_V15 crop row: e = 0.4 + 0.6/(1+exp(-(d-w)/(80/4.4))), MED above / TAN below, 50 % at '
                        'the line (G3 b, R 80). No visible edge.',
        'option_C': 'crisp 2 px edge at the same line; strip above it MED (DECISIONS L5 Q1) in clothed and bare; TAN '
                    'below.',
        'option_C_plus': 'crisp edge AND the strip painted (246,201,180) in the CLOTHED image only (the originals\' '
                         'pale strip, 243-252,191-214,162-187); the bare image keeps MED so the strip is never lighter '
                         'than the skin the shirt covers. A tone change, not only an edge change.',
        'withdrawn': 'rev-1 option O (PALE_R strip in both images): contradicted DECISIONS L5 Q1 and made the bare '
                     'strip lighter than the covered skin.'},
    'shirt_form_option_F': {'what': 'faint grey crescent on the shirt following the bare outline under it, from about '
                                    '20 px above the nipple into the hem, max 38 % of (163,166,181); never a slab',
                            'default': 'off (S/7570699c shows plain white); user question 4',
                            'evidence': 'A, B, TR show a crescent 18-30 px wide @333, starting 19-27 px above the '
                                        'nipple'},
    'checks_in_originals_terms': {k: v for k, v in chk.items() if k != 'profile'},
}

hl = {
    'frame': 'herleft v14, 1664x2496 (HH 334), faces image-left. G1 later moves the bust +14.5; with the proposed '
             'rigid field every point below moves by exactly +14.5 in y.',
    'nipple': G.NIP_HL, 'bare_apex_x': G.APEX_X,
    'upper_pole_bare': G.HL_UPPER,
    'upper_pole_gain_vs_v14_outer_edge': dict(zip(G.UP_S, G.UP_GAIN)),
    'upper_pole_note': 'v14 outer edge (5-row median) minus the gain, only between s 8 and s 38 above the nipple '
                       '(= the shared breast top N-38). Stops below the collar trim (meets the contour at s 42-56). '
                       'Gain measured against the OUTER ink edge (rev 1 overstated it by using the ink midline).',
    'lower_pole_bare': G.HL_LOWER, 'lower_pole_dx_by_s_below': dict(zip(G.LO_S, G.LO_DX)),
    'fold': G.HL_FOLD,
    'options': {
        'P3_default': {'what': 'silhouette edit: the stomach front contour moves back 14 px from y 645 to 960, cosine '
                               'ease back to v14 by y 1060 (shorts waistband 1074 unchanged); navel notch and K2 '
                               'piercing move back with it. Nipple x kept.',
                       'ribs_and_stomach_contour': G.HL_RIBS_P3, 'fold': G.HL_FOLD, 'crease': G.HL_CREASE,
                       'bust_leads_stomach_bare': pc['P3_bare_apex_leads_belly'],
                       'bust_leads_stomach_clothed_knob': pc['P3_clothed_knob_tip_leads_belly'],
                       'needs': 'lead sign-off (torso silhouette in clothed and bare herleft and herright); fix16 '
                                'outline strokes rewritten (lead_amendments.P3_outline_strokes)'},
        'P2_alternative': {'what': 'whole bust (upper pole, apex, knob, lower pole, fold, hem front, crease) 12 px '
                                   'toward image-left; torso = v14. Moves the nipple x 663 -> 651 (breaks the '
                                   'keep-nipple rule).', 'shift_x': -G.HL_P2_SHIFT,
                           'bust_leads_stomach_bare': pc['P2_bare_apex_leads_belly'],
                           'bust_leads_stomach_clothed_knob': pc['P2_clothed_knob_tip_leads_belly']},
        'P1_not_recommended': {'what': 'no silhouette change below the hem: v14 lower pole and torso; fold on the v14 '
                                       'line; no carved notch', 'fold': G.HL_FOLD_P1, 'crease': G.HL_CREASE_P1,
                               'bust_leads_stomach_bare': pc['P1_bare_apex_leads_belly'],
                               'bust_leads_stomach_clothed_knob': pc['P1_clothed_knob_tip_leads_belly'],
                               'verdict': 'still unlike every original (bust level with the stomach)'}},
    'projection_evidence': 'No true-profile original exists. The 27 px apex-to-fold depth is an ESTIMATE: it gives a '
                           'chord-method projection of 50 at s 50 (v14 43), inside the three-quarter study\'s advice '
                           '50-57, and under P3 it equals v14\'s under-bust line + 14. Rev-1 depths read off the turned '
                           '9a2d88df silhouette are withdrawn.',
    'hem_top': G.HL_HEM_TOP, 'hem_bottom': G.HL_HEM_BOT, 'hem_front_edge': G.HL_HEM_FRONT_EDGE,
    'hem_rule': 'front edge = bare contour - 1 px (1 px outside the skin); depth z behind the front edge maps to the '
                'front lateral distance d by z = 1.7 d, so the profile hem falls exactly as the front hem; ends at x '
                '834 under the arm outline (ink 835-838)',
    'crease_rule': 'the front lune\'s lateral branch seen from the side; ends ON the hem bottom at the front lateral-end '
                   'height (dy %.1f both; mismatch %.1f)' % (pc['crease_end_dy'], pc['crease_vs_front_dy_mismatch']),
    'shirt_contour_clothed': {'above_knob': G.HL_SHIRT_UPPER, 'below_knob_to_hem': G.HL_SHIRT_BELOW_KNOB,
                              'below_hem': 'bare lower pole from y 603', 'note': 'tucks under the tip; no forward '
                              'flare (v14 flared to x 653 at y 608)'},
    'k5': G.HL_K5,
    'print_move': 'the JIM\'S DELIVERY print (RULES bbox x 678-753, y 546-589) is scaled x0.90 about its top-left and '
                  'moved 6 px back: new bbox about x 684-750, y 546-585, so it clears the knob, the near-ball bump and '
                  'the new hem top (590.5-593 there)',
    'tan_line_50pct': G.HL_TAN_LINE,
    'exposed_lower_pole_polygon_P3': thin(G.hl_lune_polygon('P3'), 4),
    'checks': pc,
}
hr = {'rule': 'mirror of the herleft target, u = 1663 - x (RULES 4.5)',
      'nipple': (1663 - G.NIP_HL[0], G.NIP_HL[1]), 'fold': (1663 - G.HL_FOLD[0], G.HL_FOLD[1]),
      'hem_top': G.mirror_side(G.HL_HEM_TOP), 'hem_bottom': G.mirror_side(G.HL_HEM_BOT),
      'lower_pole_bare': G.mirror_side(G.HL_LOWER), 'upper_pole_bare': G.mirror_side(G.HL_UPPER),
      'crease': G.mirror_side(G.HL_CREASE), 'ribs_P3': G.mirror_side(G.HL_RIBS_P3),
      'v14a_offsets': 'herright v14a is not an exact mirror today: it is forward of the mirrored herleft by '
                      + ', '.join('%s px at y %s' % (v, k) for k, v in pc['herright_v14a_forward_of_mirrored_herleft_px']
                                  .items()),
      'build': 'see lead_amendments.RULES_4_5'}
back = {'note': 'no original shows her chest from behind. The widest bare front outline is x 655 / 945, inside the '
                'torso sides (634-641 / 959-966), and the arms and hair hide the bust-level torso sides in the back '
                'view: no change to the back. P3 changes the herleft/herright stomach contour only (side views).'}

lead = {
    'G1': {'problem': 'G1 runs on the merged base (chest included). Its literal herleft chest field (PCHIP 451->451, '
                      '575.5->590, 614->626, 888->888) squeezes the profile bust: hem top dy %.1f, hem bottom %.1f, '
                      'band %.1f, NF %.1f (front 64), exposed %.1f.' % (
                          pc['G1']['literal']['hem_top_dy'], pc['G1']['literal']['hem_bottom_dy'],
                          pc['G1']['literal']['band'], pc['G1']['literal']['fold_dy_NF'],
                          pc['G1']['literal']['exposed']),
           'proposed_field': 'PCHIP knots 451->451, 530->544.5, 540->554.5, 650->664.5, 660->674.5, 888->888: exactly '
                             '+14.5 over y 540-650 (max deviation %.3f px), so the bust keeps the shared offsets '
                             '(14.5 / 26.5 / 64).' % pc['G1']['proposed_rigid']['max_deviation_from_rigid_14.5_over_y540_650'],
           'crop_hem_row': 'G1\'s crop-hem row now: %s. The target puts the crop hem bottom at '
                           '%.1f below the crown (front centre) and %.1f (profile, rigid field). Proposed new row: '
                           'about 529 +/- 8 (the profile fails 537 +/- 8 by 1 px), i.e. hem bottom at N+25..30 as in '
                           'the originals.' % (
                               pc['G1']['G1_row_now'], pc['G1']['front_crop_hem_bottom_centre_below_crown_78'],
                               pc['G1']['proposed_rigid']['profile_crop_hem_below_crown_89'])},
    'RULES_4_5': {'problem': 'RULES 4.5 restores the herright clothed chest box (x 895-1015, y 520-600; 610 after G1) '
                             'from the frozen herright v14a, which would undo every clothed change of this target, '
                             'and the box would cut the new hem (inside the box it spans y 590.5-617, i.e. 605-632 after G1).',
                  'proposed': 'restore source = the NEW herleft clothed chest with the print painted out, mirrored '
                              '(u = 1663 - x); box x 895-1015, y 520-635 in the post-G1 frame where RULES 4.5 applies it. The '
                              'herright v14a offsets (5-9 px) are then gone by construction.'},
    'P3_outline_strokes': {'file': 'fix16/outline/herleft/bare_curves.json and clothed_curves.json',
                           'strokes': ['bellyF (y 611-877)', 'bellyF2 (893-1053)', 'lowBreastB (568-674)',
                                       'nippleB (542-617)', 'chestB (479-579)',
                                       'underbust hand stroke (690,643.4)->(674,641.2)'],
                           'rewrite': 'to HL_UPPER / HL_LOWER / HL_RIBS_P3 / HL_CREASE (P3); herright mirrored'},
    'herleft_print': 'scale x0.90 and move 6 px back (herleft.print_move); herright follows through RULES 4.5.'}

colours = {
    'tokens': {'PALE_R': (248, 197, 181), 'PALE_R_shade': (212, 156, 138), 'MED': (239, 181, 161),
               'MED_shade': (198, 137, 116), 'TAN': (227, 160, 136), 'TAN_shade': (179, 113, 90),
               'tone_e': 'PALE_R^(1-e) * TAN^e (RULES_V15 2.1)'},
    'under_curve_ink': front['under_curve']['ink'],
    'silhouette_ink': 'near-black, 2-5 px (ours 3 px is fine)',
    'shirt_white': (236, 234, 235), 'shirt_side_wedges': [[161, 167], [164, 167], [179, 182]],
    'shirt_crescent_option_F': (163, 166, 181),
    'strip_option_C_plus_clothed': (246, 201, 180),
    'k5_bump': {'rules_v15': {'ink': '#140B0E', 'shadow': '#A9BACB'}},
}

questions = [
    'Q1 crop-hem tan edge: S = keep the soft fade (default, RULES_V15); C = crisp edge, strip MED (the tan the user '
    'chose for skin under the shirt); C+ = crisp edge AND the strip painted as light as the drawings in the clothed '
    'image only (a colour change, not only an edge change; bare keeps MED).',
    'Q2 side view: P3 (recommended) pulls the stomach line back 14 px and keeps the nipple; P2 moves the bust 12 px '
    'forward (moves the nipple); P1 leaves it (still unlike the drawings).',
    'Q3 K5 ball bumps: level (G2, default) or follow the curve (inner about 2 px lower, outer 9 px lower so it touches '
    'the hem; S 7570699c).',
    'Q4 shirt shading over each breast: plain white (S, default) or a faint grey crescent (A, B, TR; option F).']

uncertainties = [
    'Breast top and upper pole: low confidence (originals crop or hide them); N-38 is set, not measured.',
    'Hem height spread N+10..24 across the originals; rev 2 follows the frontal S (14.5), not the mean (17).',
    'Profile depth (apex to fold 27) is an estimate from the three-quarter study\'s projection advice; no true side '
    'view exists.',
    'Perkiness (F5): the nipple sits at 0.63 of the bare breast height; A/B crescent tips suggest about 0.76. Not changed.',
    'Torso: S measures 0.976 HH at fold level, ours about 1.02 (about 4 % wider). Small; not used to explain the bust.',
    'The rough paint in the evidence sheet is a judging aid, not production art.',
    'Ink and colour ranges come from 5 JPEG drawings; ranges are given rather than single values.']

data = {
    'meta': {'what': 'fix17 chest target, revision 2, from the ORIGINALS only', 'revision': 2,
             'units': 'px in each view\'s v14 frame (front HH 331, side HH 334 = @333 within 1 px)', 'originals': ORIG,
             'not_used': ['af7a4a11 and 2ce65b02 (renders)', 'feedback markups (8f87779f viewed only for what was '
                          'circled)', 'cb07da2d never opened'],
             'rules_kept': ['nipple positions (front 709/891,579; herleft 667,576, apex 663)', 'K5 / G2 = B (default)',
                            'PALE_R', 'RULES_V15 soft tan ramp (default)', 'DECISIONS L5 Q1 (MED under the shirt)',
                            'G7 logo'],
             'previous_version': 'target/prev/',
             'tools': 'target/tools/geom17.py (geometry + checks), mock17.py (rough paint), draw17.py, '
                      'make_overlays.py, make_evidence.py, make_json.py, make_md.py'},
    'shared_bust_nipple_relative': shared,
    'front': front, 'herleft': hl, 'herright': hr, 'back': back, 'style_colours': colours,
    'lead_amendments_proposed': lead,
    'user_questions': questions,
    'uncertainties': uncertainties,
}
json.dump(R(data, 1), open(OUT, 'w'), indent=1)
print(OUT)
