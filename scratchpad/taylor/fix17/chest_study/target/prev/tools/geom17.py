"""fix17 chest target: geometry, in each view's own v14 pixel frame.

FRONT  1696x2528, midline x 800, nipples (709,579) her right (image left) and (891,579) her left.
HERLEFT 1664x2496, faces image-left, nipple (667,576), bare apex (nipple tip) x 663.
HERRIGHT = mirror of herleft, u = 1663 - x.  G1 later moves the profile bust +14.5 and the front +11:
place by the nipple-relative offsets (dy from the nipple) after G1, not by absolute y.

Every number is derived from the five independent original drawings (see CHEST_TARGET.md):
A 58a6821a, B 6df88b20, S 7570699c (= 6df88b20 top strip), TR 9a2d88df top-right (= 0d02bfb4), R 12798f63.
"""
import json
import numpy as np

MID = 800.0
NIP_R = (709.0, 579.0)
NIP_L = (891.0, 579.0)
NY = 579.0

# ------------------------------------------------------------------ shared 3D bust (nipple-relative)
NF = 64.0          # nipple -> fold (under-curve ink at the nipple column); 5-drawing mean 64.6 @333
HEM_TOP_DY = 17.0  # nipple centre -> hem top ink, at the nipple column / at the profile front end
BAND = 12.0        # hem band, outer ink to outer ink (all originals 11.4-12.3 @333)
TOP_DY = -36.0     # breast top (soft, no ink), N-36 (range N-30..N-48), low confidence
LOW_DX = 6.0       # lowest point of the U, medial of the nipple (frontal A/B/S +0.09..0.13 NF)
GAP = 56.0         # sternum gap between the medial ends at the hem (S 52-58, B 52, TR 54)
V_DIP = 3.0        # hem centre V-dip (S 2-4, 7570699c 4)
W_STRIP_BREAST = 9.0   # pale strip / tan-line 50 % point below the hem bottom, on the breasts
W_STRIP_MID = 4.0      # between the breasts (x 770-830)


def mirror_front(pts):
    return [(2 * MID - x, y) for (x, y) in pts]


def mirror_side(pts):
    return [(1663.0 - x, y) for (x, y) in pts]


def catmull(pts, n=10):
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


# ================================================================== FRONT
HEM_LEVEL = NY + HEM_TOP_DY          # 596: level over both breasts (straight bridge)
MED_END_X_R = MID - GAP / 2          # 772


def hem_fall(d):
    """Hem drop lateral of the nipple; d = px lateral of the nipple column (>0 lateral).
    S: 3.5-5 per 30 px; 3q: 7-10 within 40 px; about 17 by the side seam (d ~70)."""
    d = max(0.0, d)
    if d <= 40:
        return 0.0044 * d * d
    return 7.04 + 0.35 * (d - 40)


def hem_top_y(x):
    """Front hem top ink edge, both halves (mirror-symmetric about x 800)."""
    xr = x if x <= MID else 2 * MID - x          # fold her-left onto her-right half
    if xr < NIP_R[0]:
        return HEM_LEVEL + hem_fall(NIP_R[0] - xr)
    dm = MID - xr                               # distance from the midline
    if dm < GAP / 2:
        return HEM_LEVEL + V_DIP * (1 - dm / (GAP / 2)) ** 1.5
    return HEM_LEVEL


def hem_bot_y(x):
    return hem_top_y(x) + BAND


HEM_X_END_R = 640.0   # the hem reaches the torso side contour here (v14 torso side 632-640)
HEM_TOP_PTS = [(x, round(hem_top_y(x), 2)) for x in [640, 650, 659, 669, 679, 689, 699, 709, 740, 772, 786, 800,
                                                       814, 828, 860, 891, 901, 911, 921, 931, 941, 950, 960]]
HEM_BOT_PTS = [(x, round(y + BAND, 2)) for (x, y) in HEM_TOP_PTS]

# Under-curve (her right). Consensus U of the five drawings in NF units, measured from the lowest point
# (study_other_angles/work/compare.json), medial half closed A-like into the hem bottom at the gap.
LOW = (NIP_R[0] + LOW_DX, NY + NF + 0.3)   # (715, 643.3)
MED_DU = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
MED_V = [1.005, 1.0, 0.985, 0.96, 0.93, 0.885, 0.82, 0.73, 0.60]
LAT_DU = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
LAT_V = [0.998, 0.98, 0.952, 0.912, 0.86, 0.795, 0.725, 0.645, 0.56, 0.47]


def _under_raw_r():
    med = [(LOW[0] + du * NF, NY + v * NF) for du, v in zip(MED_DU, MED_V)]
    med.append((MED_END_X_R, hem_bot_y(MED_END_X_R)))          # medial end ON the hem bottom ink
    lat = [(LOW[0] - du * NF, NY + v * NF) for du, v in zip(LAT_DU, LAT_V)]
    return lat[::-1], med


def _lateral_end(dense_lat):
    """First crossing of the lateral side with the hem bottom (walking out from the lowest point)."""
    for i in range(len(dense_lat) - 1, 0, -1):
        x0, y0 = dense_lat[i]
        x1, y1 = dense_lat[i - 1]
        if y1 <= hem_bot_y(x1) and y0 > hem_bot_y(x0):
            t = (y0 - hem_bot_y(x0)) / ((y0 - hem_bot_y(x0)) - (y1 - hem_bot_y(x1)))
            return (x0 + t * (x1 - x0), y0 + t * (y1 - y0))
    return tuple(dense_lat[0])


def build_under_r():
    lat, med = _under_raw_r()
    full = lat + med
    dense = catmull(full, 12)
    i_low = int(np.argmin(np.abs(dense[:, 0] - LOW[0])))
    lat_end = _lateral_end([tuple(p) for p in dense[:i_low + 1]])
    # visible under-curve = from the lateral end to the medial end
    vis = [lat_end] + [tuple(p) for p in dense if p[0] > lat_end[0] + 0.3]
    hidden_lat = [tuple(p) for p in dense if p[0] < lat_end[0]]
    return vis, lat_end, hidden_lat, full


UNDER_VIS_R, LAT_END_R, UNDER_HIDDEN_LAT_R, UNDER_CTRL_R = build_under_r()
UNDER_VIS_L = mirror_front(UNDER_VIS_R)
LAT_END_L = (2 * MID - LAT_END_R[0], LAT_END_R[1])
MED_END_R = (MED_END_X_R, hem_bot_y(MED_END_X_R))
MED_END_L = (2 * MID - MED_END_R[0], MED_END_R[1])

# Bare only: the breast outline continued above the hem line (hidden under the shirt in the clothed image).
LAT_OUTLINE_R = [LAT_END_R, (656.5, 614.0), (653.0, 609.5), (650.8, 603.5), (649.8, 597.0), (649.8, 590.0),
                 (650.6, 583.0), (652.3, 576.0), (655.0, 569.0), (658.6, 562.5), (663.0, 556.5), (668.0, 551.0),
                 (673.5, 546.5)]
LAT_OUTLINE_INK_TO_Y = 566.0     # ink tapers out by here (going up); above it, form shading only
MED_OUTLINE_R = [MED_END_R, (773.4, 602.0), (774.0, 596.0), (773.8, 590.0), (772.6, 584.0), (770.4, 578.0),
                 (767.0, 572.0), (762.6, 566.5)]
MED_OUTLINE_INK_TO_Y = 594.0     # short tapered ink just above the hem line; above it, shading only
BREAST_TOP_Y = NY + TOP_DY       # 543, soft
BREAST_TOP_X_R = (676.0, 752.0)  # soft upper boundary of the mound (shading), her right
LAT_OUTLINE_L = mirror_front(LAT_OUTLINE_R)
MED_OUTLINE_L = mirror_front(MED_OUTLINE_R)

# Ink: one lost section on the lower-medial part (R, A), mirror-symmetric unless the light says otherwise
INK_LOST_R = (LOW[0] + 0.35 * NF, LOW[0] + 0.60 * NF)       # x 737.4-753.4
INK_LOST_L = (2 * MID - INK_LOST_R[1], 2 * MID - INK_LOST_R[0])

# Lit oval on the lune (A, TR): upper middle of the exposed underside, below the pale strip
LIT_OVAL_R = {'centre': (LOW[0] - 2, 627.0), 'size': (37, 14)}
CORE_SHADOW_PX = (5, 8)

# K5 (G2 = B), unchanged rule
K5_CLOTHED = {
    'her_right': {'nipple': (709, 579), 'balls': [(686, 579), (732, 579)]},
    'her_left': {'nipple': (891, 579), 'balls': [(868, 579), (914, 579)]},
    'nipple_bump_wh': (22, 19), 'ball_bump_wh': (12, 10)}
K5_BARE = {'balls': [(698, 579), (720, 579), (880, 579), (902, 579)], 'ball_d': 4, 'bar_w': 1.5}

# Logo (G7, already decided in RULES_V15 5.4): bbox x 866-928, y 521-564, bottom >= 4 px above the
# her-left nipple bump top (579 - 9.5 = 569.5). Originals: logo bottom 0-5 px above the near nipple bump.
LOGO_BOX = (866, 521, 928, 564)


def strip_w(x):
    """RULES_V15 crop row: w 9 on the breasts, thinning smoothly to 4 between x 770 and 830."""
    d = abs(x - MID)
    if d >= 30:
        return W_STRIP_BREAST
    return W_STRIP_MID + (W_STRIP_BREAST - W_STRIP_MID) * (1 - np.cos(np.pi * d / 30.0)) / 2.0


def tan_line_front():
    xs = np.arange(640.0, 960.5, 2.0)
    return [(float(x), round(hem_bot_y(x) + strip_w(x), 2)) for x in xs]


def lune_polygon_r():
    """Exposed underboob, her right: hem bottom (lateral end -> medial end) then under-curve back."""
    xs = np.arange(LAT_END_R[0], MED_END_R[0] + 0.01, 1.0)
    top = [(float(x), hem_bot_y(x)) for x in xs]
    bottom = UNDER_VIS_R[::-1]
    return top + bottom


# ================================================================== HERLEFT (profile)
NIP_HL = (667.0, 576.0)
APEX_X = 663.0          # bare nipple tip
HY = 576.0

# Upper pole (bare skin contour), s px above the nipple row -> x offset from the apex.
# Rounder at the apex (3qA far silhouette: +0.8 at s 8, +4 at 16, +9 at 25, +16 at 33, +24 at 41, +34 at 49),
# joined smoothly into our v14 chest line at s 55 (v14: +10 at s 10, +21 at 20, +34 at 30, +54 at 40, +80 at 55).
UP_S = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]
UP_DX = [0, 0.8, 3.5, 8.0, 13.5, 20.0, 27.5, 36.0, 45.5, 56.5, 68.5, 80.0, 89.0]
HL_UPPER = [(APEX_X + dx, HY - s) for s, dx in zip(UP_S, UP_DX)][::-1]       # top -> apex
V14_UPPER_DX = {0: 0, 5: 2, 10: 10, 15: 15, 20: 21, 25: 27, 30: 34, 35: 42, 40: 54, 45: 64, 50: 73, 55: 80, 60: 89}

# Lower pole (bare), s px below the nipple row. 3qA far silhouette scaled to NF 64:
# (+5, 27.5) hem end, (+10.7, 39.4), (+15.7, 49), (+20.6, 56.5), (+25.5, 63.2), fold (+27, 64).
LO_S = [0, 5, 10, 15, 20, 25, 29, 35, 40, 45, 50, 55, 59, 62, 64]
LO_DX = [0, 0.2, 0.8, 1.8, 2.9, 4.3, 5.6, 8.0, 10.3, 13.0, 16.0, 19.5, 22.6, 25.2, 27.0]
HL_LOWER = [(APEX_X + dx, HY + s) for s, dx in zip(LO_S, LO_DX)]
HL_FOLD = (APEX_X + 27.0, HY + NF)               # (690, 640)

# Chest wall / ribs below the fold, default P1 (nipple and belly kept): runs down and forward into the
# existing v14 belly line (x 661 at y 740).
HL_RIBS_P1 = [(690.0, 641.0), (689.0, 650.0), (687.0, 660.0), (684.5, 670.0), (681.0, 680.0), (677.0, 690.0),
              (673.0, 700.0), (669.5, 710.0), (666.0, 720.0), (663.0, 730.0), (661.5, 740.0), (661.0, 750.0)]

# Crease (IMF) seen from the side: the U's lateral half, from the fold back and up to the hem bottom.
HL_CREASE = [(690.0, 640.5), (700.0, 640.2), (712.0, 639.0), (724.0, 636.6), (736.0, 633.0), (746.0, 629.0),
             (754.0, 625.0), (760.0, 621.5), (763.5, 619.3)]

# Hem (top ink) from the front end back to the arm's front edge (x ~840): front end N+17, falling
# ~20 px by the side seam, matching the front view's fall of 17.5 by the torso side.
HL_HEM_TOP = [(665.5, 593.0), (675.0, 593.4), (690.0, 594.4), (705.0, 595.8), (720.0, 597.8), (735.0, 600.2),
              (750.0, 602.8), (765.0, 605.4), (780.0, 607.8), (795.0, 609.8), (810.0, 611.4), (825.0, 612.4),
              (840.0, 613.0)]
HL_HEM_FRONT_EDGE = [(665.5, 593.0), (669.6, 605.0)]   # band end slants back: pulled under the apex
HL_HEM_BOT = [(669.6, 605.0)] + [(x, y + BAND) for (x, y) in HL_HEM_TOP[1:]]


def hl_hem_bot_y(x):
    xs = [p[0] for p in HL_HEM_BOT]
    ys = [p[1] for p in HL_HEM_BOT]
    return float(np.interp(x, xs, ys))


HL_TAN_LINE = [(x, round(y + W_STRIP_BREAST, 2)) for (x, y) in HL_HEM_BOT]

# Clothed shirt contour over the bust: bare + 1 px above the knob, K5 knob at the apex, then pulled back
# under the apex to the hem front corner (no forward flare).
HL_SHIRT_UPPER = [(x + 1.0, y) for (x, y) in HL_UPPER if y <= HY - 11]
HL_K5 = {'clothed_knob': {'centre_y': 576, 'height': 21, 'tip_x': 659},
         'clothed_near_ball_bump': {'centre': (668, 577), 'w': 12, 'h': 10},
         'bare_near_ball': {'centre': (667, 577), 'd': 4}}
HL_SHIRT_BELOW_KNOB = [(662.5, 587.0), (664.0, 590.0), (665.5, 593.0)]

# Option P2 (user decision; moves the nipple): whole profile bust 12 px forward.
HL_P2_SHIFT = 12.0


def hl_lune_polygon():
    """Exposed lower pole in profile: hem bottom (front corner -> crease end), crease, lower pole back up."""
    xs = np.arange(669.6, HL_CREASE[-1][0] + 0.01, 1.0)
    top = [(float(x), hl_hem_bot_y(x)) for x in xs]
    crease = HL_CREASE[::-1]
    lower = [p for p in HL_LOWER if p[1] >= 605.0][::-1]
    return top + crease + lower


def poly_area(pts):
    p = np.asarray(pts, float)
    return float(0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1))))


# ================================================================== checks in the originals' terms
def checks():
    o = {}
    u = np.asarray(UNDER_VIS_R)
    i_low = int(np.argmax(u[:, 1]))
    o['lowest_point'] = [round(float(u[i_low, 0]), 1), round(float(u[i_low, 1]), 1)]
    o['lowest_vs_nipple_dx_medial'] = round(float(u[i_low, 0]) - NIP_R[0], 1)
    fold_nip = float(np.interp(NIP_R[0], u[:, 0], u[:, 1]))
    o['nipple_to_fold_at_nipple_column'] = round(fold_nip - NY, 1)
    o['hem_top_below_nipple'] = round(hem_top_y(NIP_R[0]) - NY, 1)
    o['hem_bottom_below_nipple'] = round(hem_bot_y(NIP_R[0]) - NY, 1)
    o['exposed_at_nipple_column'] = round(fold_nip - hem_bot_y(NIP_R[0]), 1)
    o['hem_top_over_NF'] = round((hem_top_y(NIP_R[0]) - NY) / (fold_nip - NY), 3)
    o['exposed_over_NF'] = round((fold_nip - hem_bot_y(NIP_R[0])) / (fold_nip - NY), 3)
    o['exposed_over_band'] = round((fold_nip - hem_bot_y(NIP_R[0])) / BAND, 2)
    o['nipple_to_hem_top_over_band'] = round((hem_top_y(NIP_R[0]) - NY) / BAND, 2)
    o['lateral_end'] = [round(LAT_END_R[0], 1), round(LAT_END_R[1], 1)]
    o['medial_end'] = [round(MED_END_R[0], 1), round(MED_END_R[1], 1)]
    chord = MED_END_R[0] - LAT_END_R[0]
    o['visible_chord'] = round(chord, 1)
    o['chord_over_NS'] = round(chord / 182.0, 3)
    o['nipple_along_chord_from_medial'] = round((MED_END_R[0] - NIP_R[0]) / chord, 3)
    o['nipple_to_lateral_end'] = round(NIP_R[0] - LAT_END_R[0], 1)
    o['nipple_to_medial_end'] = round(MED_END_R[0] - NIP_R[0], 1)
    flat = u[u[:, 1] >= u[i_low, 1] - 2.0]
    o['flat_bottom_px'] = round(float(flat[:, 0].max() - flat[:, 0].min()), 1)
    o['flat_bottom_over_chord'] = round(o['flat_bottom_px'] / chord, 3)
    cy = LAT_END_R[1] + (MED_END_R[1] - LAT_END_R[1]) * (u[i_low, 0] - LAT_END_R[0]) / chord
    o['depth_below_chord'] = round(float(u[i_low, 1] - cy), 1)
    o['depth_over_half_chord'] = round(float(u[i_low, 1] - cy) / (chord / 2), 3)
    o['lowest_along_chord_from_medial'] = round(float(MED_END_R[0] - u[i_low, 0]) / chord, 3)

    def end_angle(points, arc=10.0):
        p = np.asarray(points, float)
        L = 0.0
        for k in range(1, len(p)):
            L += float(np.hypot(*(p[k] - p[k - 1])))
            if L >= arc:
                dx, dy = p[k] - p[0]
                return round(float(np.degrees(np.arctan2(abs(dy), abs(dx)))), 1)
        return None
    o['medial_rise_deg_last_10px'] = end_angle(u[::-1])
    o['lateral_rise_deg_first_10px'] = end_angle(u)
    o['gap_at_hem'] = round(2 * (MID - MED_END_R[0]), 1)
    for dy in (10, 20):
        yy = MED_END_R[1] + dy
        med = u[i_low:]
        xm = float(np.interp(yy, med[::-1, 1], med[::-1, 0]))
        o[f'gap_{dy}px_below_hem'] = round(2 * (MID - xm), 1)
    o['lune_area_px2'] = round(poly_area(lune_polygon_r()))
    # width of the lune at half its depth
    half_y = hem_bot_y(NIP_R[0]) + o['exposed_at_nipple_column'] / 2
    left = u[:i_low + 1]
    right = u[i_low:]
    xl = float(np.interp(half_y, left[:, 1], left[:, 0]))
    xr = float(np.interp(half_y, right[::-1, 1], right[::-1, 0]))
    o['lune_width_at_half_depth'] = round(xr - xl, 1)
    o['hem_centre_dip'] = round(hem_top_y(MID) - hem_top_y(NIP_R[0]), 1)
    o['hem_fall_30px_lateral'] = round(hem_top_y(NIP_R[0] - 30) - hem_top_y(NIP_R[0]), 1)
    o['hem_fall_40px_lateral'] = round(hem_top_y(NIP_R[0] - 40) - hem_top_y(NIP_R[0]), 1)
    o['hem_fall_at_torso_side_x640'] = round(hem_top_y(640) - hem_top_y(NIP_R[0]), 1)
    o['nipple_bump_bottom_to_hem_top'] = round(hem_top_y(709) - (579 + 9.5), 1)
    o['ball_bump_bottom_to_hem_top'] = round(hem_top_y(686) - (579 + 5), 1)
    o['bare_widest_lateral_x'] = min(p[0] for p in LAT_OUTLINE_R)
    o['bare_width_lateral_to_medial'] = round(max(p[0] for p in MED_OUTLINE_R) - o['bare_widest_lateral_x'], 1)
    o['breast_height_top_to_fold'] = round(fold_nip - BREAST_TOP_Y, 1)
    o['nipple_height_fraction_from_fold'] = round((fold_nip - NY) / (fold_nip - BREAST_TOP_Y), 3)
    o['tan_line_at_nipple_column'] = round(hem_bot_y(NIP_R[0]) + strip_w(NIP_R[0]), 1)
    o['tan_line_at_centre'] = round(hem_bot_y(MID) + strip_w(MID), 1)
    # profile
    p = {}
    p['apex_to_fold_dx'] = HL_FOLD[0] - APEX_X
    p['fold_dy'] = HL_FOLD[1] - HY
    p['hem_top_front_dy'] = HL_HEM_TOP[0][1] - HY
    p['hem_bottom_front_dy'] = HL_HEM_BOT[0][1] - HY
    p['hem_front_corner_behind_apex'] = [HL_HEM_FRONT_EDGE[0][0] - APEX_X, HL_HEM_FRONT_EDGE[1][0] - APEX_X]
    p['hem_front_corner_behind_knob_tip'] = [HL_HEM_FRONT_EDGE[0][0] - 659, HL_HEM_FRONT_EDGE[1][0] - 659]
    p['hem_drop_front_to_x840'] = HL_HEM_TOP[-1][1] - HL_HEM_TOP[0][1]
    p['exposed_at_front'] = HL_FOLD[1] - HL_HEM_BOT[0][1]
    p['tuck_hem_bottom_to_fold'] = [HL_FOLD[0] - 669.6, HL_FOLD[1] - 605.0]
    p['upper_slope_deg_apex_to_s40'] = round(float(np.degrees(np.arctan2(45.5, 40))), 1)
    p['upper_slope_deg_v14_apex_to_s40'] = round(float(np.degrees(np.arctan2(54, 40))), 1)
    p['upper_dx_vs_v14'] = {s: round(dx - V14_UPPER_DX[s], 1) for s, dx in zip(UP_S, UP_DX)}
    p['apex_ahead_of_ribs_20px_below_fold'] = round(float(np.interp(660, [q[1] for q in HL_RIBS_P1],
                                                                  [q[0] for q in HL_RIBS_P1])) - APEX_X, 1)
    p['apex_ahead_of_belly_x661'] = 661 - APEX_X
    p['lune_area_px2'] = round(poly_area(hl_lune_polygon()))
    o['profile'] = p
    return o


if __name__ == '__main__':
    print(json.dumps(checks(), indent=1))
