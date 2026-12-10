"""Write target.json (machine-readable chest target) from geom17."""
import json
import numpy as np
import geom17 as G

OUT = ('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/'
       'chest_study/target/target.json')


def R(v, n=1):
    if isinstance(v, dict):
        return {k: R(x, n) for k, x in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)):
        return [R(x, n) for x in v]
    if isinstance(v, (float, np.floating)):
        f = float(v)
        return round(f, 3) if abs(f) < 2 else round(f, n)
    if isinstance(v, np.integer):
        return int(v)
    return v


def thin(pts, step=3.0):
    """Keep points about `step` px apart (plus the ends)."""
    out = [pts[0]]
    for p in pts[1:-1]:
        if np.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= step:
            out.append(p)
    out.append(pts[-1])
    return out


ORIG = {'A': '58a6821a (sitting, 3/4 10-20 deg, reclined)', 'B': '6df88b20 main (bike, 3/4 10-20 deg, arm raised)',
        'S': '7570699c = 6df88b20 top strip (frontal bust)', 'TR': '9a2d88df top-right = 0d02bfb4 (standing, ~18 deg)',
        'R': '12798f63 (low camera, arms down)'}

chk = G.checks()
front = {
    'frame': 'front v14, 1696x2528; her right = image left; her left = mirror x -> 1600 - x',
    'nipples': {'her_right': G.NIP_R, 'her_left': G.NIP_L},
    'hem': {
        'top_edge_rule': {'level_y': G.HEM_LEVEL, 'level_between_x': [709, 772, 828, 891],
                          'centre_v_dip_px': G.V_DIP, 'v_dip_shape': '3*(1-|x-800|/28)^1.5 for |x-800|<28',
                          'lateral_fall_px_vs_d': 'd = px lateral of the nipple column: 0.0044*d^2 (d<=40), '
                                                  '7.04+0.35*(d-40) (d>40); 4 @30, 7 @40, 10.5 @50, 14 @60, 17.2 @69',
                          'ends_at_torso_side_x': [G.HEM_X_END_R, 2 * G.MID - G.HEM_X_END_R]},
        'top_edge_points': G.HEM_TOP_PTS, 'bottom_edge_points': G.HEM_BOT_PTS, 'band_px': G.BAND,
        'band_build': 'outer ink to outer ink 12: top ink 1.5-2 px purple-maroon (80,0,34), red fill 8 px '
                      '(198,40,34), bottom ink 2 px dark (53,6,3)',
        'evidence': 'hem top N+17: S 14-15, B 19, TR 20-23, A 10, R 24 @333; 0.26 NF (originals 0.28-0.30 in 4 of 5). '
                    'Straight bridge with 2-4 px centre dip: S/7570699c. Fall 7 within 40 px lateral: 3q study 7-10, '
                    'S 3.5-5 per 30. Band 12: all panels 11.4-12.3 @333.'},
    'under_curve': {
        'her_right_visible': thin(G.UNDER_VIS_R), 'her_left_visible': thin(G.UNDER_VIS_L),
        'control_points_nf_units': {'origin': 'lowest point (715, 643.3); x medial +, y down; NF 64',
                                    'medial_du': G.MED_DU, 'medial_v': G.MED_V,
                                    'lateral_du': G.LAT_DU, 'lateral_v': G.LAT_V,
                                    'interpolation': 'uniform Catmull-Rom (geom17.catmull)'},
        'lowest_point': {'her_right': G.LOW, 'her_left': (2 * G.MID - G.LOW[0], G.LOW[1])},
        'medial_end_on_hem_bottom': {'her_right': G.MED_END_R, 'her_left': G.MED_END_L},
        'lateral_end_on_hem_bottom': {'her_right': G.LAT_END_R, 'her_left': G.LAT_END_L},
        'ink_lost_x': {'her_right': G.INK_LOST_R, 'her_left': G.INK_LOST_L},
        'evidence': 'consensus U of A, B, S, TR, R in NF units (study_other_angles/work/compare.json); medial '
                    'closure into the hem bottom ink in all 5; lowest point 0-8 px medial (A, B, S); gap 56 '
                    '(S 52-58.5, B 52, TR 54).'},
    'bare_outline': {
        'lateral_her_right': G.LAT_OUTLINE_R, 'lateral_ink_up_to_y': G.LAT_OUTLINE_INK_TO_Y,
        'medial_her_right': G.MED_OUTLINE_R, 'medial_ink_up_to_y': G.MED_OUTLINE_INK_TO_Y,
        'lateral_her_left': G.LAT_OUTLINE_L, 'medial_her_left': G.MED_OUTLINE_L,
        'breast_top_soft_y': G.BREAST_TOP_Y, 'breast_top_x_her_right': G.BREAST_TOP_X_R,
        'clothed': 'same lines exist under the shirt but are not drawn (dashed in the overlays)'},
    'exposed_underboob': {'her_right_polygon': thin(G.lune_polygon_r(), 4),
                          'her_left_polygon': thin(G.mirror_front(G.lune_polygon_r()), 4),
                          'area_px2_each': chk['lune_area_px2'],
                          'evidence': 'frontal S 1905, 7570699c 2007, B 2327; 3/4 TR 4156, A 5585 px2 @333; v14 2783'},
    'k5': {'clothed': G.K5_CLOTHED, 'bare': G.K5_BARE,
           'rule': 'G2 = B unchanged. Originals: spacing +-23-25 (mean 25), nipple bump 22-25 x 20-21, balls 10-15 '
                   'wide, bump bottoms 0-12 px above the hem top; balls 2-6 px lower than the nipple in S, TR, R '
                   '(user question 3).'},
    'logo_box_after_G7': G.LOGO_BOX,
    'tan': {
        'line_50pct': thin(G.tan_line_front(), 6),
        'w_px': 'hem_bottom + 9 on the breasts, thinning smoothly (cosine) to 4 at x 800 between x 770 and 830',
        'zones_bare': {'MED': 'everything the clothed shirt covers: both breasts above the line, the chest outside '
                              'the neckline V, the rib sides above the hem line',
                       'TAN': 'below the line (lower breast, sternum gap, ribs); the neckline V (RULES w -13)',
                       'PALE_R': 'none on the chest (PALE_R only as the colour of option O below)'},
        'rule_default_RULES_V15': 'soft S-ramp R 80 (G3 b) MED above / TAN below, 50 % at the line',
        'originals_option_O': 'crisp (1-3 px) strip of PALE_R lit (248,197,181) from the hem bottom to the line, '
                              'then full TAN; this is what all 5 drawings show (user question 1)'},
    'checks_in_originals_terms': {k: v for k, v in chk.items() if k != 'profile'},
}

hl = {
    'frame': 'herleft v14, 1664x2496, faces image-left; G1 later moves the bust +14.5 (place by dy from the nipple)',
    'nipple': G.NIP_HL, 'bare_apex_x': G.APEX_X,
    'upper_pole_bare': G.HL_UPPER, 'upper_pole_dx_from_apex_by_s_above': dict(zip(G.UP_S, G.UP_DX)),
    'v14_upper_dx_for_comparison': G.V14_UPPER_DX,
    'lower_pole_bare': G.HL_LOWER, 'lower_pole_dx_by_s_below': dict(zip(G.LO_S, G.LO_DX)),
    'fold': G.HL_FOLD, 'ribs_below_fold_P1': G.HL_RIBS_P1, 'crease_side': G.HL_CREASE,
    'hem_top': G.HL_HEM_TOP, 'hem_bottom': G.HL_HEM_BOT, 'hem_front_edge': G.HL_HEM_FRONT_EDGE,
    'shirt_contour_clothed': {'above_knob': G.HL_SHIRT_UPPER, 'below_knob_to_hem': G.HL_SHIRT_BELOW_KNOB,
                              'below_hem': 'bare lower pole from y 605'},
    'k5': G.HL_K5,
    'tan_line_50pct': G.HL_TAN_LINE,
    'exposed_lower_pole_polygon': thin(G.hl_lune_polygon(), 4),
    'option_P2_user_decision': {'shift_x': -G.HL_P2_SHIFT, 'what': 'whole bust (upper pole, apex, knob, lower pole, '
                                'fold, hem front) 12 px toward image-left; the nipple x moves 663 -> 651'},
    'checks': chk['profile'],
    'evidence': 'no true-profile original exists. Lower pole: 3qA (9a2d88df) far silhouette scaled to NF 64 '
                '(hem end +5, fold +26..27 behind the apex). Hem front corners 2.5-6.6 behind the bare apex '
                '(3qA 5-7.5 @333). Upper pole: 3qA is fuller (+9 at s 25, +24 at s 41) but is a turned view; '
                'the target is rounder only near the apex and joins v14 at s 55.',
}
hr = {'rule': 'mirror of the herleft target, u = 1663 - x (RULES 4.5); herright v14a is NOT an exact mirror today '
              '(nipple 6 px higher, lower pole 4-5 px forward) and is rebuilt from herleft',
      'nipple': (1663 - G.NIP_HL[0], G.NIP_HL[1]), 'fold': (1663 - G.HL_FOLD[0], G.HL_FOLD[1]),
      'hem_top': G.mirror_side(G.HL_HEM_TOP), 'lower_pole_bare': G.mirror_side(G.HL_LOWER),
      'upper_pole_bare': G.mirror_side(G.HL_UPPER)}
back = {'note': 'no original shows her chest from behind (05b4bed0, 9a2d88df and f0e82b9e back panels are '
                'butt/legs). At the target size the breast never passes the torso outline in the front view '
                '(widest bare outline x 650 / 950 against the torso sides x 638 / 962), and the arms and hair hide '
                'the bust-level torso sides in the back view, so nothing changes in the back. Re-check only if a '
                'later silhouette pass narrows the torso by more than ~12 px per side.'}
shared = {'NF_nipple_to_fold': G.NF, 'hem_top_dy': G.HEM_TOP_DY, 'hem_bottom_dy': G.HEM_TOP_DY + G.BAND,
          'exposed_at_front': G.NF - G.HEM_TOP_DY - G.BAND, 'breast_top_dy_soft': G.TOP_DY,
          'lowest_point_dx_medial_front': G.LOW_DX, 'gap_at_hem_front': G.GAP,
          'apex_to_fold_dx_profile': G.HL_FOLD[0] - G.APEX_X,
          'note': 'front and profile use the same nipple-relative heights; after G1 (front +11, profile +14.5) '
                  'place both by these offsets from the nipple (G1 field x0.95 below the apex would otherwise '
                  'shorten the profile lower pole by ~3 px)'}
colours = {
    'under_curve_ink': {'rgb_range': [[42, 76], [7, 21], [2, 6]], 'R_12798f63': (45, 6, 0),
                        'width_px': '1-3 tapered: ~1 at the lateral end, 2.5-3 lower-lateral and lower-medial, '
                                    '1-1.5 where it climbs into the hem; one lost section ~16 px'},
    'silhouette_ink': 'near-black, 2-5 px (ours 3 px is fine)',
    'core_shadow_above_crease': {'px': G.CORE_SHADOW_PX, 'rgb_S': [[200, 215], [128, 150], [100, 128]],
                                 'rgb_A': (195, 122, 91)},
    'lit_oval_on_lune': {'her_right': G.LIT_OVAL_R, 'rgb': [(239, 177, 151), (231, 176, 150)]},
    'light_line_under_crease_optional': {'px': [1, 2], 'rgb_S': [[241, 243], [182, 185], [162, 164]]},
    'underboob_mid_tone': {'rgb': [[226, 230], [153, 164], [126, 137]], 'token': 'TAN lit (227,160,136)'},
    'pale_strip_originals': {'rgb': [[243, 252], [191, 214], [162, 187]], 'use': 'PALE_R (248,197,181)'},
    'sternum_skin': [[215, 231], [157, 168], [130, 142]],
    'shirt_white': (236, 234, 235), 'shirt_form_shadow': [[161, 167], [164, 167], [179, 182]],
    'k5_bump': {'ink_arc': [(21, 34), (18, 28), (25, 35)], 'shadow': [(166, 178), (166, 173), (178, 179)],
                'rules_v15': {'ink': '#140B0E', 'shadow': '#A9BACB'}},
    'no': ['specular spots on the breasts', 'a dark slab or band', 'airbrush gradients', 'medial crescent in the '
           'front view (3/4 only)', 'cast shadow on the ribs in the front view (far breast in 3/4 only)'],
}
data = {
    'meta': {'what': 'fix17 chest target from the ORIGINALS only', 'units': 'px in each view\'s v14 frame; '
             'front HH 331, side HH 334 (= @333 within 1 px)', 'originals': ORIG,
             'not_used': ['af7a4a11 and 2ce65b02 (renders)', 'feedback markups (8f87779f only for what was circled)',
                          'cb07da2d never opened'],
             'rules_kept': ['nipple positions', 'K5 / G2 = B', 'PALE_R', 'RULES_V15 tan logic (default)', 'G7 logo'],
             'tool': 'target/tools/geom17.py (geometry + checks), draw17.py, make_overlays.py, make_evidence.py'},
    'shared_bust_nipple_relative': shared,
    'front': front, 'herleft': hl, 'herright': hr, 'back': back, 'style_colours': colours,
    'user_questions': [
        'Q1 crop-hem strip: crisp PALE_R strip then full tan (originals) vs soft MED->TAN ramp R 80 (RULES_V15 G3 b, '
        'from the user\'s L5 Q5 "soft T-shirt lines").',
        'Q2 side view projection: belly x 661 is 2 px in front of the nipple apex 663; originals show the bust well '
        'past the torso. Options: leave (P1), bust 12 px forward (P2, moves the nipple), belly back 10-15 px in the '
        'silhouette pass (P3).',
        'Q3 K5 ball bumps: level (G2) or 3 px lower than the nipple bump (S, TR, R).'],
}
json.dump(R(data, 1), open(OUT, 'w'), indent=1)
print(OUT)
