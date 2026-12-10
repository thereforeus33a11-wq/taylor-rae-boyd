"""Chest target geometry (fix17). All values in each view's own v14 pixel frame.

FRONT: 1696x2528, midline x 800, nipples (709,579) her right (image left), (891,579) her left.
HERLEFT: 1664x2496, faces image-left, nipple (667,576), apex tip x 663. G1 later moves the
whole chest (this target included) +14.5 px down. HERRIGHT = mirror u = 1663 - x.

Control points come from the originals (see CHEST_TARGET.md for the evidence of each).
"""
import numpy as np

MID = 800.0
NIP_R = (709.0, 579.0)
NIP_L = (891.0, 579.0)
NF = 65.0          # nipple -> fold (lowest under-curve), both views
HEM_BAND = 12.0    # hem band incl. ink, both views
NIP_HL = (667.0, 576.0)
APEX_HL_X = 663.0


def mirror_front(pts):
    return [(2 * MID - x, y) for (x, y) in pts]


def mirror_side(pts):
    return [(1663.0 - x, y) for (x, y) in pts]


def catmull(pts, n=12):
    """Centripetal-free uniform Catmull-Rom through the points, returns dense polyline."""
    p = np.asarray(pts, float)
    if len(p) < 3:
        return p
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-1])
    return np.asarray(out)


# ---------------------------------------------------------------- FRONT
# Hem top edge (outer ink), her right half, x 640 (torso side) -> 800 (centre V).
HEM_TOP_R = [(640, 613), (650, 610.5), (660, 607.5), (669, 604), (679, 600.5), (689, 598),
             (699, 596.5), (709, 596), (725, 595.5), (740, 595.3), (755, 595.5), (770, 596),
             (780, 597), (790, 598.3), (800, 599)]
HEM_TOP_FULL = HEM_TOP_R + mirror_front(HEM_TOP_R[::-1])[1:]


def hem_top_y(x):
    xs = [p[0] for p in HEM_TOP_FULL]
    ys = [p[1] for p in HEM_TOP_FULL]
    return float(np.interp(x, xs, ys))


def hem_bot_y(x):
    return hem_top_y(x) + HEM_BAND


HEM_BOT_FULL = [(x, y + HEM_BAND) for (x, y) in HEM_TOP_FULL]

# Under-curve, her right breast. Medial side = the mean of 58a6821a and 7570699c in
# u = m / m_end units (they agree), scaled to m_end 63 and NF 65; lateral side = 58a6821a
# (the clearest closed lateral end) in NF units, ending on the hem bottom at x 664.
UNDER_MEDIAL_R = [(772, 608.2), (771.3, 611.5), (768.9, 618), (765.7, 622.6), (762.6, 625.2),
                  (759.4, 627.8), (756.3, 629.7), (753.1, 631.7), (750, 633.6), (746.8, 635.2),
                  (743.7, 636.9), (740.5, 638.2), (737.4, 639.8), (734.2, 640.8), (731, 641.4),
                  (727.9, 642.4), (724.8, 643), (721.6, 643.7), (717, 644), (714, 644)]
UNDER_LATERAL_R = [(714, 644), (706.4, 643.6), (700, 642.4), (694, 640.3), (688.5, 637.6),
                   (683.5, 634.4), (679, 631.2), (675, 628), (671, 624.5), (667.2, 621.2),
                   (664, 618)]
UNDER_R = UNDER_MEDIAL_R[::-1][:-1] + UNDER_LATERAL_R  # lateral end first? keep medial->lateral below
UNDER_R = UNDER_MEDIAL_R + UNDER_LATERAL_R[1:]          # medial end -> lowest -> lateral end
UNDER_L = mirror_front(UNDER_R)

# Ink break (no line, tapered in and out), along the bottom like 58a6821a.
INK_BREAK_R = (697, 717)     # x range, her right
INK_BREAK_L = (2 * MID - 717, 2 * MID - 697)

# Bare only: contours that continue above the hem line (hidden by the shirt in the clothed).
MEDIAL_CONTOUR_R = [(772, 608.2), (773.5, 602), (774, 596), (773, 589), (770.5, 582),
                    (766.5, 575), (761, 569), (754, 564)]          # fades over the last 12 px
LATERAL_CONTOUR_R = [(664, 618), (660.5, 611), (657.5, 604), (655.5, 597), (654.3, 590),
                     (654, 583), (654.5, 576), (656, 569), (658.5, 562)]  # fades from ~570
MEDIAL_CONTOUR_L = mirror_front(MEDIAL_CONTOUR_R)
LATERAL_CONTOUR_L = mirror_front(LATERAL_CONTOUR_R)
BREAST_TOP_Y = 546           # soft, no ink (nipple - 33)
EQUATOR_Y = 595              # widest point of each breast (lateral 654, medial 774)

# K5, G2 = B (unchanged rule)
K5_CLOTHED = {'her_right': {'balls': [(686, 579), (732, 579)], 'nipple': (709, 579)},
              'her_left': {'balls': [(868, 579), (914, 579)], 'nipple': (891, 579)},
              'nipple_bump_wh': (22, 19), 'ball_bump_wh': (12, 10)}
K5_BARE = {'balls': [(698, 579), (720, 579), (880, 579), (902, 579)], 'ball_d': 4,
           'bar_px': 1.5}

# Tan line on the bare (RULES_V15 3.2 crop row, kept): 50 % point at hem bottom + w,
# w = 9 on the breasts, thinning smoothly to 4 at x 800 between x 770 and 830.
def crop_w(x):
    d = abs(x - MID)
    if d >= 30:
        return 9.0
    return 4.0 + 5.0 * (1 - np.cos(np.pi * d / 30.0)) / 2.0


def tan_line_front():
    xs = np.arange(640, 961, 2.0)
    return [(float(x), hem_bot_y(x) + crop_w(x)) for x in xs]


# ---------------------------------------------------------------- HERLEFT
HL_LOWER_POLE = [(663, 576), (663.5, 582), (664.5, 588), (666, 593), (668.5, 599), (671, 605),
                 (674, 611), (678, 618), (682, 625), (686, 631), (689, 636), (692, 641)]
HL_FOLD = (692, 641)
HL_RIBS = [(692, 641), (691.5, 648), (690, 656), (687.5, 665), (684, 675), (679.5, 686),
           (674, 698), (668, 710), (664, 720), (661.5, 728), (661, 735)]
HL_UPPER_POLE_KEEP = [(705, 540), (697, 545), (690, 550), (684, 555), (678, 560), (672.5, 565),
                      (667, 570), (664, 574), (663, 576)]
HL_HEM_TOP = [(666, 593), (680, 595.5), (695, 599), (710, 602), (725, 604), (740, 605.5),
              (760, 607), (780, 608), (800, 609), (835, 610)]
HL_HEM_BOT = [(671, 605)] + [(x, y + HEM_BAND) for (x, y) in HL_HEM_TOP[1:]]
HL_CREASE = [(692, 641), (700, 640.5), (710, 639), (720, 636.5), (730, 633), (740, 628.5),
             (746, 625)]
HL_TAN_LINE = [(676, 614), (680, 616.5), (695, 620), (710, 623), (725, 625), (740, 626.5),
               (760, 628), (780, 629), (800, 630), (835, 631)]
HL_K5 = {'clothed_knob': {'centre_y': 576, 'height': 21, 'apex_x': 659},
         'clothed_near_ball_bump': {'centre': (668, 577), 'h': 10, 'w': 12},
         'bare_near_ball': {'centre': (667, 577), 'd': 4}}
# Option P2 (user decision): whole bust 12 px further forward (moves the nipple x).
HL_P2_SHIFT = 12
HL_P2_LOWER = [(x - HL_P2_SHIFT, y) for (x, y) in HL_LOWER_POLE]
HL_P2_RIBS = [(680, 641), (679.5, 648), (678, 656), (675.5, 665), (672, 675), (668, 686),
              (665, 697), (664, 705)]
HL_P2_UPPER = [(697, 545), (688, 550), (679, 555), (670.5, 560), (662.5, 565), (656, 570),
               (652, 574), (651, 576)]


def checks():
    """Recompute the target's own numbers in the originals' terms."""
    out = {}
    under = catmull(UNDER_R, 8)
    xs, ys = under[:, 0], under[:, 1]
    low_i = int(np.argmax(ys))
    out['lowest'] = (round(float(xs[low_i]), 1), round(float(ys[low_i]), 1))
    out['nipple_to_fold'] = round(float(ys[low_i]) - 579, 1)
    out['hem_top_at_nipple'] = hem_top_y(709) - 579
    out['hem_bot_at_nipple'] = hem_bot_y(709) - 579
    fold_at_nip = float(np.interp(709, xs[::-1], ys[::-1])) if xs[0] > xs[-1] else None
    out['fold_at_nipple_column'] = round(fold_at_nip, 1)
    out['exposed_at_nipple'] = round(fold_at_nip - hem_bot_y(709), 1)
    out['exposed_fraction_of_NF'] = round(out['exposed_at_nipple'] / NF, 2)
    out['hem_top_fraction_of_NF'] = round(out['hem_top_at_nipple'] / NF, 2)
    out['chord'] = 772 - 664
    out['nipple_along_chord_from_medial'] = round((772 - 709) / 108.0, 2)
    flat = xs[ys >= ys[low_i] - 2]
    out['flat_bottom_px'] = round(float(flat.max() - flat.min()), 1)
    out['flat_bottom_fraction'] = round(out['flat_bottom_px'] / 108.0, 2)
    chord_y = 618 + (608.2 - 618) * (out['lowest'][0] - 664) / 108.0
    out['depth_below_chord'] = round(float(ys[low_i]) - chord_y, 1)
    out['depth_over_half_chord'] = round(out['depth_below_chord'] / 54.0, 2)
    m = np.array(UNDER_MEDIAL_R)
    a = np.degrees(np.arctan2(m[3, 1] - m[0, 1], m[0, 0] - m[3, 0]))
    out['medial_rise_deg_first_14px'] = round(float(a), 0)
    a2 = np.degrees(np.arctan2(m[8, 1] - m[3, 1], m[3, 0] - m[8, 0]))
    out['medial_side_deg_next_11px'] = round(float(a2), 0)
    out['gap_at_hem'] = 2 * (800 - 772)
    # gap opening below the hem bottom
    for dy in (10, 20):
        yy = 608.2 + dy
        xm = float(np.interp(yy, m[:, 1], m[:, 0]))
        out[f'gap_{dy}px_below_hem'] = round(2 * (800 - xm), 1)
    # exposed lune area (hem bottom to under-curve), px^2
    area = 0.0
    for x in np.arange(664, 772.01, 0.5):
        yu = float(np.interp(x, xs[::-1], ys[::-1]))
        area += max(0.0, yu - hem_bot_y(x)) * 0.5
    out['exposed_lune_area_px2'] = round(area)
    out['hem_centre_dip'] = round(hem_top_y(800) - min(hem_top_y(x) for x in range(700, 801)), 1)
    out['hem_fall_30px_lateral'] = round(hem_top_y(679) - hem_top_y(709), 1)
    out['hem_fall_40px_lateral'] = round(hem_top_y(669) - hem_top_y(709), 1)
    out['hem_fall_at_torso_side'] = round(hem_top_y(640) - hem_top_y(709), 1)
    out['bump_bottom_to_hem_top_nipple'] = round(hem_top_y(709) - (579 + 9.5), 1)
    out['ball_bump_bottom_to_hem_top'] = [round(hem_top_y(686) - 584, 1), round(hem_top_y(732) - 584, 1)]
    out['hem_bottom_centre_front_below_crown'] = round(hem_bot_y(800) - 78.5, 1)
    # profile
    lp = np.array(HL_LOWER_POLE)
    out['hl_tuck_apex_to_fold'] = HL_FOLD[0] - APEX_HL_X
    out['hl_tuck_hem_bottom_to_fold'] = HL_FOLD[0] - 671
    out['hl_hem_front_end_behind_apex'] = [666 - APEX_HL_X, 671 - APEX_HL_X]
    out['hl_nipple_to_fold'] = HL_FOLD[1] - 576
    out['hl_exposed_front'] = HL_FOLD[1] - 605
    out['hl_hem_at_arm_below_nipple'] = 610 - 576
    out['front_hem_at_side_below_nipple'] = hem_top_y(640) - 579
    return out


if __name__ == '__main__':
    import json
    print(json.dumps(checks(), indent=1))
