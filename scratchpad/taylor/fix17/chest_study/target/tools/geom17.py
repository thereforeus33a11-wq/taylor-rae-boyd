"""fix17 chest target, revision 2: geometry in each view's own v14 pixel frame.

FRONT   1696x2528, midline x 800, nipples (709,579) her right (image left) and (891,579) her left.
HERLEFT 1664x2496, faces image-left, nipple (667,576), bare apex (nipple tip) x 663.
HERRIGHT = mirror of herleft, u = 1663 - x.

Sources: the five independent original drawings only (CHEST_TARGET.md "Originals used"):
A 58a6821a, B 6df88b20, S 7570699c (= 6df88b20 top strip), TR 9a2d88df top-right (= 0d02bfb4), R 12798f63.
All "@333" numbers are scaled to one head height = 333 px. Our v14 frames are @333 within 1 px.

Revision 2 changes (see CHEST_TARGET.md "What changed from revision 1"): hem top N+14.5 (was 17); lateral
under-curve end 52-54 px lateral of the nipple; front breast top and profile upper-pole change both stop 38 px above
the nipple; bare lateral outline kept at x >= 654.5; hem and tan line run to the outline ink; profile rebuilt with
P3 (belly back 14 px) as the default, P1 = no silhouette change, P2 = bust 12 px forward; profile crease closes on the
hem bottom at the front's lateral-end height; profile hem front edge 1 px outside the bare skin.
"""
import json
import numpy as np
from PIL import Image

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/'

MID = 800.0
NIP_R = (709.0, 579.0)
NIP_L = (891.0, 579.0)
NY = 579.0
NS = 182.0

# ------------------------------------------------------------------ shared 3D bust (nipple-relative, @333)
NF = 64.0          # nipple -> fold at the nipple column; five-drawing mean 64.6 (S 51, R 58, B 62, TR 71-78, A 77)
HEM_TOP_DY = 14.5  # nipple centre -> hem top ink at the nipple column / profile front edge; S 13-14.6 (two
                   # independent scans), A 10, B 19, TR 20-23, R 24. Rev 1 had 17.
BAND = 12.0        # hem band, outer ink to outer ink (all originals 11.4-12.3 @333)
TOP_DY = -38.0     # breast top (soft, no ink), shared by front and profile; low confidence (N-30..N-48)
LOW_DX = 6.0       # lowest point of the U, medial of the nipple (A, B, S: 0-8)
GAP = 56.0         # sternum gap between the medial ends at the hem (S 52-58.5, B 52, TR 54)
V_DIP = 3.0        # hem centre V-dip (S 2-4)
W_STRIP_BREAST = 9.0   # tan-line 50 % point below the hem bottom on the breasts (RULES_V15 crop row; originals 7-10.5)
W_STRIP_MID = 4.0      # between the breasts (x 770-830); originals 3.5-5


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
HEM_LEVEL = NY + HEM_TOP_DY          # 593.5: level over both breasts (straight bridge)
MED_END_X_R = MID - GAP / 2          # 772


def hem_fall(d):
    """Hem drop lateral of the nipple column; d = px lateral of the nipple (>0 lateral).
    S 3.5-5 per 30 px; 3q study 7-10 within 40 px; about 18.5 by the torso outline (d 73)."""
    d = max(0.0, d)
    if d <= 40:
        return 0.0044 * d * d
    return 7.04 + 0.35 * (d - 40)


def hem_top_y(x):
    """Front hem top ink edge, both halves (mirror-symmetric about x 800)."""
    xr = x if x <= MID else 2 * MID - x
    if xr < NIP_R[0]:
        return HEM_LEVEL + hem_fall(NIP_R[0] - xr)
    dm = MID - xr
    if dm < GAP / 2:
        return HEM_LEVEL + V_DIP * (1 - dm / (GAP / 2)) ** 1.5
    return HEM_LEVEL


def hem_bot_y(x):
    return hem_top_y(x) + BAND


# The hem and tan line run into the torso outline ink: v14 outline ink x 634-637 / 963-966 at y 610-625.
HEM_X_END_R = 635.5
HEM_X_END_L = 2 * MID - HEM_X_END_R
_HX = [635.5, 640, 650, 659, 669, 679, 689, 699, 709, 740, 772, 786, 800]
HEM_TOP_PTS = [(x, round(hem_top_y(x), 2)) for x in _HX] + \
              [(2 * MID - x, round(hem_top_y(x), 2)) for x in _HX[::-1][1:]]
HEM_BOT_PTS = [(x, round(y + BAND, 2)) for (x, y) in HEM_TOP_PTS]

# Under-curve (her right). U in NF units from the lowest point; medial half closes into the hem bottom at the gap
# (all five drawings); lateral half flattened in rev 2 so it meets the hem 52-54 px lateral of the nipple (S: 46 px
# out from the lowest point the curve has risen only ~11 px and is still 11-13 below the hem bottom).
LOW = (NIP_R[0] + LOW_DX, NY + NF + 0.3)   # (715, 643.3)
MED_DU = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
MED_V = [1.005, 0.998, 0.978, 0.945, 0.9, 0.84, 0.765, 0.672, 0.552]
LAT_DU = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1]
LAT_V = [0.999, 0.99, 0.975, 0.953, 0.923, 0.883, 0.825, 0.74, 0.63, 0.5, 0.37]


def _under_raw_r():
    med = [(LOW[0] + du * NF, NY + v * NF) for du, v in zip(MED_DU, MED_V)]
    med.append((MED_END_X_R, hem_bot_y(MED_END_X_R)))          # medial end ON the hem bottom ink
    lat = [(LOW[0] - du * NF, NY + v * NF) for du, v in zip(LAT_DU, LAT_V)]
    return lat[::-1], med


def _lateral_end(dense_lat):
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
    vis = [lat_end] + [tuple(p) for p in dense if p[0] > lat_end[0] + 0.3]
    hidden_lat = [tuple(p) for p in dense if p[0] < lat_end[0]]
    return vis, lat_end, hidden_lat, full


UNDER_VIS_R, LAT_END_R, UNDER_HIDDEN_LAT_R, UNDER_CTRL_R = build_under_r()
UNDER_VIS_L = mirror_front(UNDER_VIS_R)
LAT_END_L = (2 * MID - LAT_END_R[0], LAT_END_R[1])
MED_END_R = (MED_END_X_R, hem_bot_y(MED_END_X_R))
MED_END_L = (2 * MID - MED_END_R[0], MED_END_R[1])
LOW_L = (2 * MID - LOW[0], LOW[1])


def under_y_r(x):
    u = np.asarray(UNDER_VIS_R)
    return float(np.interp(x, u[:, 0], u[:, 1]))


# Bare only: the breast outline continued above the hem line (under the shirt in the clothed image).
# Rev 2: kept at x >= 654.5 (v14 mounds are already too wide; no second contour hugging the torso side), ink only
# up to y 582, then soft form edge up to the breast top at N-38.
def _lat_outline_r():
    xe, ye = LAT_END_R
    pts = [(xe, ye)]
    rel = [(-0.5, -4.5), (-0.7, -10.0), (-0.4, -16.0), (0.5, -22.0), (1.8, -28.0), (3.9, -34.0), (6.5, -40.0),
           (9.7, -46.0), (13.6, -52.0), (18.2, -57.5), (23.5, -62.5), (29.5, -67.0), (36.0, -70.5)]
    for dx, dy in rel:
        pts.append((round(xe + dx, 2), round(ye + dy, 2)))
    return pts


LAT_OUTLINE_R = _lat_outline_r()
LAT_OUTLINE_INK_TO_Y = 582.0
MED_OUTLINE_R = [MED_END_R, (773.4, 600.0), (774.0, 594.0), (773.8, 588.0), (772.6, 582.0), (770.4, 576.0),
                 (767.0, 570.0), (762.6, 564.5), (757.0, 559.0), (750.5, 554.0)]
MED_OUTLINE_INK_TO_Y = 592.0
BREAST_TOP_Y = NY + TOP_DY       # 541, soft
BREAST_TOP_X_R = (676.0, 752.0)
LAT_OUTLINE_L = mirror_front(LAT_OUTLINE_R)
MED_OUTLINE_L = mirror_front(MED_OUTLINE_R)

# Ink: one lost section on the lower-medial part (R, A)
INK_LOST_R = (LOW[0] + 0.35 * NF, LOW[0] + 0.60 * NF)       # x 737.4-753.4
INK_LOST_L = (2 * MID - INK_LOST_R[1], 2 * MID - INK_LOST_R[0])

# Shading on the lune (originals A, TR, S): placed in the exposed area; colours are RELATIVE to the base map (rev 2)
LIT_OVAL_R = {'centre': (LOW[0] - 2.0, round(hem_bot_y(NIP_R[0]) + 0.48 * (LOW[1] - hem_bot_y(NIP_R[0])), 1)),
              'size': (37, 14)}
CORE_SHADOW_PX = (5, 8)

# K5 (G2 = B), unchanged rule; Q3 alternative = follow the curve (S: inner ball ~2 lower, outer ball touches the hem)
K5_CLOTHED = {
    'her_right': {'nipple': (709, 579), 'balls': [(686, 579), (732, 579)]},
    'her_left': {'nipple': (891, 579), 'balls': [(868, 579), (914, 579)]},
    'nipple_bump_wh': (22, 19), 'ball_bump_wh': (12, 10)}
K5_Q3_ALT = {'her_right': {'balls': [(686, 588), (732, 581)]}, 'her_left': {'balls': [(868, 581), (914, 588)]},
             'note': 'outer (lateral) ball 9 px lower so its bump bottom (593) touches the hem top; inner (medial) '
                     'ball 2 px lower (S 7570699c)'}
K5_BARE = {'balls': [(698, 579), (720, 579), (880, 579), (902, 579)], 'ball_d': 4, 'bar_w': 1.5}
LOGO_BOX = (866, 521, 928, 564)


def strip_w(x):
    d = abs(x - MID)
    if d >= 30:
        return W_STRIP_BREAST
    return W_STRIP_MID + (W_STRIP_BREAST - W_STRIP_MID) * (1 - np.cos(np.pi * d / 30.0)) / 2.0


def tan_line_y(x):
    return hem_bot_y(x) + strip_w(x)


def tan_line_front():
    xs = list(np.arange(HEM_X_END_R, HEM_X_END_L + 0.01, 2.0))
    if xs[-1] < HEM_X_END_L:
        xs.append(HEM_X_END_L)
    return [(float(x), round(tan_line_y(x), 2)) for x in xs]


def lune_polygon_r():
    xs = np.arange(LAT_END_R[0], MED_END_R[0] + 0.01, 1.0)
    top = [(float(x), hem_bot_y(x)) for x in xs]
    bottom = UNDER_VIS_R[::-1]
    return top + bottom


# ---- tones (RULES_V15 2.1) and the soft crop ramp (RULES 3.1 / 3.2, G3 b: R 80)
PALE_R = np.array((248.0, 197.0, 181.0))
PALE_R_SH = np.array((212.0, 156.0, 138.0))
TAN = np.array((227.0, 160.0, 136.0))
TAN_SH = np.array((179.0, 113.0, 90.0))
MED = np.array((239.0, 181.0, 161.0))
MED_SH = np.array((198.0, 137.0, 116.0))
R_RAMP = 80.0


def tone(e, lit=True):
    P, Tn = (PALE_R, TAN) if lit else (PALE_R_SH, TAN_SH)
    return P ** (1 - e) * Tn ** e


def e_soft(d, w=W_STRIP_BREAST, R=R_RAMP):
    """d = px below the hem bottom edge (d < 0 = under the shirt). MED above, TAN below, S-ramp."""
    a = 1.0 / (1.0 + np.exp(-(d - w) / (R / 4.4)))
    return 0.4 + 0.6 * a


def e_crisp(d, w=W_STRIP_BREAST):
    """Option C / C+: crisp 2 px edge; the strip above it is MED (DECISIONS L5 Q1), TAN below."""
    a = np.clip((d - w) / 2.0 + 0.5, 0.0, 1.0)
    return 0.4 + 0.6 * a


# ================================================================== HERLEFT (profile)
NIP_HL = (667.0, 576.0)
APEX_X = 663.0
HY = 576.0
HL_BG = (202, 202, 202)


def _v14_outer_edge(path, y0=480, y1=1100):
    a = np.array(Image.open(T + path).convert('RGB')).astype(int)
    out = {}
    for y in range(y0, y1):
        row = a[y, 560:900]
        dif = np.abs(row - np.array(HL_BG)).max(1)
        idx = np.nonzero(dif > 8)[0]
        out[y] = float(560 + idx[0]) if len(idx) else None
    return out


V14_BARE_EDGE = _v14_outer_edge('herleft/bare_v14.png')
V14_CLOTHED_EDGE = _v14_outer_edge('herleft/clothed_v14.png')


def v14_x(y, clothed=False):
    E = V14_CLOTHED_EDGE if clothed else V14_BARE_EDGE
    y0 = int(np.floor(y))
    a, b = E[y0], E[y0 + 1]
    return a + (b - a) * (y - y0)


def _smooth_v14(y):
    """v14 bare outer edge, 5-row median (removes the 1 px stair-steps)."""
    vals = sorted(V14_BARE_EDGE[int(round(y)) + k] for k in range(-2, 3))
    return vals[2]


# Upper pole (bare): v14 outer edge minus a fullness gain, only between s 8 and s 38 (shared breast top N-38),
# so the change stays below the collar trim (meets the contour at y 520-534 = s 42-56). The nipple itself (s -8..8)
# is kept from v14.
UP_S = [8, 10, 15, 20, 25, 30, 35, 38]
UP_GAIN = [1.5, 3.0, 4.6, 5.2, 4.8, 3.6, 1.6, 0.0]   # px fuller (toward image-left) than v14's outer edge


def hl_upper_points():
    pts = []
    for s in range(38, 7, -1):
        y = HY - s
        g = float(np.interp(s, UP_S, UP_GAIN))
        pts.append((round(_smooth_v14(y) - g, 2), float(y)))
    return pts                                   # top -> nipple


HL_UPPER = hl_upper_points()

# Lower pole (bare) for the default P3 and for P2 (same shape relative to the torso): a convex lower pole from the
# apex to the fold 27 px behind it at N+64. The 27 px follows from the projection the three-quarter study predicts
# for a true profile (43-70, advice 50-57): with the fold at +27 the chord-method projection (study_ours method,
# breast top ~50 above the nipple) is ~51 (v14: ~44). Under P3 the fold is v14's under-bust line + 14.
# It is NOT read off the turned 9a2d88df silhouette (rev-1 method, withdrawn). Low-medium confidence.
LO_S = [8, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 59, 62, 64]
LO_DX = [0.4, 0.8, 1.8, 2.9, 4.3, 5.9, 8.0, 10.3, 13.0, 16.0, 19.5, 22.6, 25.2, 27.0]
HL_LOWER = [(APEX_X + dx, HY + s) for s, dx in zip(LO_S, LO_DX)]
HL_FOLD = (APEX_X + 27.0, HY + NF)               # (690, 640)

# P3 (default, a silhouette edit in the outline pass): the abdomen front contour moves back 14 px from the fold
# (y 645) to y 960, then eases back to v14 by y 1060 (shorts waistband 1074 unchanged). Navel notch and the K2
# piercing move back with the contour (y unchanged).
P3_SHIFT = 14.0


def p3_shift(y):
    if y < 645:
        return 0.0
    if y <= 960:
        return P3_SHIFT
    if y >= 1060:
        return 0.0
    t = (y - 960) / 100.0
    return P3_SHIFT * 0.5 * (1 + np.cos(np.pi * t))


def hl_ribs_p3(y0=641, y1=1070, step=5):
    pts = [(HL_FOLD[0], 641.0)]
    for y in range(645, y1 + 1, step):
        pts.append((round(_smooth_v14(y) + p3_shift(y), 2), float(y)))
    return pts


HL_RIBS_P3 = hl_ribs_p3()

# P1 (not recommended): no silhouette change below the hem; v14 lower pole and torso; fold on the v14 line.
HL_FOLD_P1 = (round(_smooth_v14(640), 1), 640.0)
# P2 (alternative; moves the nipple x 663 -> 651): bust 12 px forward, torso = v14.
HL_P2_SHIFT = 12.0

# ---- profile hem: front edge 1 px outside the bare skin; depth z behind the front edge maps to the front view's
# lateral distance d by z = 1.7 d, so the profile hem falls exactly as the front hem does around the breast.
Z_PER_D = 1.7


def hl_lower_x(y, option='P3'):
    """bare front contour x at row y below the nipple (lower pole)."""
    s = y - HY
    if option == 'P1':
        return _smooth_v14(y)
    return APEX_X + float(np.interp(s, [0] + LO_S, [0] + LO_DX))


HL_HEM_TOP_Y0 = HY + HEM_TOP_DY                  # 590.5
HL_HEM_BOT_Y0 = HL_HEM_TOP_Y0 + BAND             # 602.5
HL_HEM_FRONT_TOP = (round(hl_lower_x(HL_HEM_TOP_Y0) - 1.0, 2), HL_HEM_TOP_Y0)
HL_HEM_FRONT_BOT = (round(hl_lower_x(HL_HEM_BOT_Y0) - 1.0, 2), HL_HEM_BOT_Y0)
HL_HEM_X_END = 834.0                              # under the arm's front outline (ink 835-838)


def hl_drop(z):
    d = z / Z_PER_D
    d_side = NIP_R[0] - HEM_X_END_R              # 73.5: the front hem ends at the torso outline here
    if d <= d_side:
        return hem_fall(d)
    return hem_fall(d_side) + 0.03 * (z - d_side * Z_PER_D)


def hl_hem_top_y(x):
    return HL_HEM_TOP_Y0 + hl_drop(max(0.0, x - HL_HEM_FRONT_TOP[0]))


def hl_hem_bot_y(x):
    if x <= HL_HEM_FRONT_BOT[0]:
        return HL_HEM_BOT_Y0
    return HL_HEM_BOT_Y0 + hl_drop(max(0.0, x - HL_HEM_FRONT_TOP[0]))


_HLX = [HL_HEM_FRONT_TOP[0]] + list(np.arange(675.0, HL_HEM_X_END, 15.0)) + [HL_HEM_X_END]
HL_HEM_TOP = [(round(float(x), 2), round(hl_hem_top_y(x), 2)) for x in _HLX]
HL_HEM_BOT = [HL_HEM_FRONT_BOT] + [(round(float(x), 2), round(hl_hem_bot_y(x), 2)) for x in _HLX[1:]]
HL_HEM_FRONT_EDGE = [HL_HEM_FRONT_TOP, HL_HEM_FRONT_BOT]
HL_TAN_LINE = [(x, round(y + W_STRIP_BREAST, 2)) for (x, y) in HL_HEM_BOT]

# ---- profile crease: the front lune's lateral branch seen from the side. Height at each step = the front's
# under-curve height at the same lateral distance from the lowest point; it ends ON the profile hem bottom at the
# same height as the front lateral end (rev-1 stopped 2.2 px short).
D_LAT_END = NIP_R[0] - LAT_END_R[0]               # lateral end, px lateral of the nipple (front)
Z_CREASE_END = Z_PER_D * D_LAT_END
X_CREASE_END = HL_HEM_FRONT_TOP[0] + Z_CREASE_END


def hl_crease(fold_x):
    k = (X_CREASE_END - fold_x) / (LOW[0] - LAT_END_R[0])
    pts = []
    for dl in np.linspace(0, LOW[0] - LAT_END_R[0], 12):
        y = under_y_r(LOW[0] - dl)
        pts.append((round(fold_x + k * dl, 2), round(y - (LOW[1] - (HY + NF)), 2)))
    pts[-1] = (round(X_CREASE_END, 2), round(hl_hem_bot_y(X_CREASE_END), 2))
    return pts


HL_CREASE = hl_crease(HL_FOLD[0])
HL_CREASE_P1 = hl_crease(HL_FOLD_P1[0])

# Clothed: shirt over the upper pole = bare + 1 px; K5 knob at the apex; below the knob the shirt runs to the hem
# front corner (tucked, no forward flare).
HL_SHIRT_UPPER = [(round(x - 1.0, 2), y) for (x, y) in HL_UPPER if y <= HY - 11]
HL_K5 = {'clothed_knob': {'centre_y': 576, 'height': 21, 'tip_x': 659},
         'clothed_near_ball_bump': {'centre': (668, 577), 'w': 12, 'h': 10},
         'clothed_near_ball_bump_Q3_alt': {'centre': (668, 585), 'w': 12, 'h': 10},
         'bare_near_ball': {'centre': (667, 577), 'd': 4}}
HL_SHIRT_BELOW_KNOB = [(661.5, 586.5), (662.6, 588.5), HL_HEM_FRONT_TOP]


def hl_lune_polygon(option='P3'):
    fold_x = HL_FOLD[0] if option != 'P1' else HL_FOLD_P1[0]
    crease = HL_CREASE if option != 'P1' else HL_CREASE_P1
    xs = np.arange(HL_HEM_FRONT_BOT[0], crease[-1][0] + 0.01, 1.0)
    top = [(float(x), hl_hem_bot_y(x)) for x in xs]
    lower = [(hl_lower_x(y, option), float(y)) for y in np.arange(HL_HEM_BOT_Y0, HY + NF + 0.01, 1.0)]
    return top + crease[::-1] + lower[::-1]


def poly_area(pts):
    p = np.asarray(pts, float)
    return float(0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1))))


# ================================================================== G1 interaction (herleft chest field)
def g1_field(kind):
    from scipy.interpolate import PchipInterpolator
    if kind == 'literal':      # G1_DECISION 5.3 as written
        return PchipInterpolator([451, 575.5, 614, 888], [451, 590, 626, 888])
    # proposed: rigid +14.5 over the whole bust (y 540-650), PCHIP with doubled knots so 540-650 is exactly rigid
    return PchipInterpolator([451, 530, 540, 650, 660, 888], [451, 544.5, 554.5, 664.5, 674.5, 888])


# ================================================================== checks in the originals' terms
def chord_projection(fold_x, top_s=50.0):
    """Chord method (study_ours): apex distance in front of the line from the breast top (contour at s = top_s)
    to the fold, measured at the nipple row."""
    yt = HY - top_s
    xt = _smooth_v14(yt) - float(np.interp(top_s, UP_S, UP_GAIN))
    xf, yf = fold_x, HY + NF
    xc = xt + (xf - xt) * (HY - yt) / (yf - yt)
    return round(xc - APEX_X, 1)


def checks():
    o = {}
    u = np.asarray(UNDER_VIS_R)
    i_low = int(np.argmax(u[:, 1]))
    o['lowest_point'] = [round(float(u[i_low, 0]), 1), round(float(u[i_low, 1]), 1)]
    o['lowest_vs_nipple_dx_medial'] = round(float(u[i_low, 0]) - NIP_R[0], 1)
    fold_nip = float(np.interp(NIP_R[0], u[:, 0], u[:, 1]))
    o['nipple_to_fold_at_nipple_column'] = round(fold_nip - NY, 1)
    o['hem_top_at_nipple_column'] = round(hem_top_y(NIP_R[0]), 1)
    o['hem_bottom_at_nipple_column'] = round(hem_bot_y(NIP_R[0]), 1)
    o['hem_top_below_nipple'] = round(hem_top_y(NIP_R[0]) - NY, 1)
    o['hem_bottom_below_nipple'] = round(hem_bot_y(NIP_R[0]) - NY, 1)
    o['exposed_at_nipple_column'] = round(fold_nip - hem_bot_y(NIP_R[0]), 1)
    o['hem_top_over_NF'] = round((hem_top_y(NIP_R[0]) - NY) / (fold_nip - NY), 3)
    o['exposed_over_NF'] = round((fold_nip - hem_bot_y(NIP_R[0])) / (fold_nip - NY), 3)
    o['exposed_over_band'] = round((fold_nip - hem_bot_y(NIP_R[0])) / BAND, 2)
    o['lateral_end'] = [round(LAT_END_R[0], 1), round(LAT_END_R[1], 1)]
    o['lateral_end_px_lateral_of_nipple'] = round(NIP_R[0] - LAT_END_R[0], 1)
    o['lateral_end_dy'] = round(LAT_END_R[1] - NY, 1)
    o['medial_end'] = [round(MED_END_R[0], 1), round(MED_END_R[1], 1)]
    chord = MED_END_R[0] - LAT_END_R[0]
    o['visible_chord'] = round(chord, 1)
    o['chord_over_NS'] = round(chord / NS, 3)
    o['nipple_along_chord_from_medial'] = round((MED_END_R[0] - NIP_R[0]) / chord, 3)
    flat = u[u[:, 1] >= u[i_low, 1] - 2.0]
    o['flat_bottom_px'] = round(float(flat[:, 0].max() - flat[:, 0].min()), 1)
    o['flat_bottom_over_chord'] = round(o['flat_bottom_px'] / chord, 3)
    cy = LAT_END_R[1] + (MED_END_R[1] - LAT_END_R[1]) * (u[i_low, 0] - LAT_END_R[0]) / chord
    o['depth_below_chord'] = round(float(u[i_low, 1] - cy), 1)
    o['depth_over_half_chord'] = round(float(u[i_low, 1] - cy) / (chord / 2), 3)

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
    x46 = u[i_low, 0] - 46
    o['lateral_rise_46px_out_from_lowest'] = round(float(u[i_low, 1]) - under_y_r(x46), 1)
    o['lateral_below_hem_bottom_46px_out'] = round(under_y_r(x46) - hem_bot_y(x46), 1)
    o['gap_at_hem'] = round(2 * (MID - MED_END_R[0]), 1)
    for dy in (10, 20):
        yy = MED_END_R[1] + dy
        med = u[i_low:]
        xm = float(np.interp(yy, med[::-1, 1], med[::-1, 0]))
        o[f'gap_{dy}px_below_hem'] = round(2 * (MID - xm), 1)
    o['lune_area_px2'] = round(poly_area(lune_polygon_r()))
    half_y = hem_bot_y(NIP_R[0]) + o['exposed_at_nipple_column'] / 2
    left, right = u[:i_low + 1], u[i_low:]
    xl = float(np.interp(half_y, left[:, 1], left[:, 0]))
    xr = float(np.interp(half_y, right[::-1, 1], right[::-1, 0]))
    o['lune_width_at_half_depth'] = round(xr - xl, 1)
    o['hem_centre_dip'] = round(hem_top_y(MID) - hem_top_y(NIP_R[0]), 1)
    o['hem_fall_30px_lateral'] = round(hem_top_y(NIP_R[0] - 30) - hem_top_y(NIP_R[0]), 1)
    o['hem_fall_40px_lateral'] = round(hem_top_y(NIP_R[0] - 40) - hem_top_y(NIP_R[0]), 1)
    o['hem_top_at_outline_x635.5'] = round(hem_top_y(HEM_X_END_R), 1)
    o['hem_top_at_x680'] = round(hem_top_y(680), 1)
    o['hem_top_centre_x800'] = round(hem_top_y(MID), 1)
    o['hem_bottom_centre_x800'] = round(hem_bot_y(MID), 1)
    o['nipple_bump_bottom_to_hem_top'] = round(hem_top_y(709) - (579 + 9.5), 1)
    o['medial_ball_bump_bottom_to_hem_top_x732'] = round(hem_top_y(732) - (579 + 5), 1)
    o['lateral_ball_bump_bottom_to_hem_top_x686'] = round(hem_top_y(686) - (579 + 5), 1)
    o['Q3alt_lateral_ball_bump_bottom_to_hem_top'] = round(hem_top_y(686) - (588 + 5), 1)
    o['Q3alt_medial_ball_bump_bottom_to_hem_top'] = round(hem_top_y(732) - (581 + 5), 1)
    o['bare_lateral_outline_min_x'] = round(min(p[0] for p in LAT_OUTLINE_R), 1)
    o['bare_width_lateral_to_medial'] = round(max(p[0] for p in MED_OUTLINE_R) - o['bare_lateral_outline_min_x'], 1)
    o['bare_width_over_NS'] = round(o['bare_width_lateral_to_medial'] / NS, 3)
    o['breast_top_y'] = BREAST_TOP_Y
    o['breast_height_top_to_fold'] = round(fold_nip - BREAST_TOP_Y, 1)
    o['nipple_height_fraction_from_fold'] = round((fold_nip - NY) / (fold_nip - BREAST_TOP_Y), 3)
    o['tan_line_at_nipple_column'] = round(tan_line_y(NIP_R[0]), 1)
    o['tan_line_at_centre'] = round(tan_line_y(MID), 1)
    o['lit_oval_centre_her_right'] = list(LIT_OVAL_R['centre'])
    # default soft ramp values on the lune at the nipple column
    hb = hem_bot_y(NIP_R[0])
    o['default_ramp_e'] = {f'+{d}': round(float(e_soft(d)), 3) for d in (0, 9, 19, int(round(fold_nip - hb)))}
    o['default_ramp_rgb'] = {f'+{d}': [int(round(c)) for c in tone(float(e_soft(d)))]
                             for d in (0, 9, 19, int(round(fold_nip - hb)))}
    # profile
    p = {}
    p['apex_x'] = APEX_X
    p['fold_P3'] = list(HL_FOLD)
    p['fold_P1'] = list(HL_FOLD_P1)
    p['apex_to_fold_dx_P3'] = HL_FOLD[0] - APEX_X
    p['apex_to_fold_dx_P1'] = round(HL_FOLD_P1[0] - APEX_X, 1)
    p['chord_projection_top_s50_P3_P2'] = chord_projection(HL_FOLD[0])
    p['chord_projection_top_s50_P1_v14'] = chord_projection(HL_FOLD_P1[0])
    p['chord_projection_top_s38_P3_P2'] = chord_projection(HL_FOLD[0], 38.0)
    p['chord_projection_top_s38_P1_v14'] = chord_projection(HL_FOLD_P1[0], 38.0)
    p['fold_dy'] = HL_FOLD[1] - HY
    p['hem_top_front_dy'] = HL_HEM_TOP_Y0 - HY
    p['hem_bottom_front_dy'] = HL_HEM_BOT_Y0 - HY
    p['hem_front_edge'] = [list(HL_HEM_FRONT_TOP), list(HL_HEM_FRONT_BOT)]
    p['hem_front_edge_outside_bare_px'] = [round(hl_lower_x(HL_HEM_TOP_Y0) - HL_HEM_FRONT_TOP[0], 2),
                                           round(hl_lower_x(HL_HEM_BOT_Y0) - HL_HEM_FRONT_BOT[0], 2)]
    p['hem_front_corner_behind_bare_apex'] = [round(HL_HEM_FRONT_TOP[0] - APEX_X, 1),
                                             round(HL_HEM_FRONT_BOT[0] - APEX_X, 1)]
    p['hem_front_corner_behind_knob_tip'] = [round(HL_HEM_FRONT_TOP[0] - 659, 1), round(HL_HEM_FRONT_BOT[0] - 659, 1)]
    p['hem_top_drop_at_x834'] = round(hl_hem_top_y(HL_HEM_X_END) - HL_HEM_TOP_Y0, 1)
    p['crease_end'] = [round(X_CREASE_END, 1), round(hl_hem_bot_y(X_CREASE_END), 1)]
    p['crease_end_dy'] = round(hl_hem_bot_y(X_CREASE_END) - HY, 1)
    p['front_lateral_end_dy'] = round(LAT_END_R[1] - NY, 1)
    p['crease_vs_front_dy_mismatch'] = round(p['crease_end_dy'] - p['front_lateral_end_dy'], 2)
    p['exposed_at_front'] = round(HL_FOLD[1] - HL_HEM_BOT_Y0, 1)
    p['upper_gain_vs_v14_outer_edge'] = {s: round(float(np.interp(s, UP_S, UP_GAIN)), 1) for s in (10, 15, 20, 25,
                                                                                                    30, 35, 38, 40)}
    belly_v14 = min(_smooth_v14(y) for y in range(700, 800))
    p['v14_belly_min_x_y700_800'] = belly_v14
    p['v14_belly_ahead_of_bare_apex'] = APEX_X - belly_v14
    p['P3_belly_x'] = belly_v14 + P3_SHIFT
    p['P3_bare_apex_leads_belly'] = belly_v14 + P3_SHIFT - APEX_X
    p['P3_clothed_knob_tip_leads_belly'] = belly_v14 + P3_SHIFT - 659
    p['P2_bare_apex_leads_belly'] = belly_v14 - (APEX_X - HL_P2_SHIFT)
    p['P2_clothed_knob_tip_leads_belly'] = belly_v14 - (659 - HL_P2_SHIFT)
    p['P1_bare_apex_leads_belly'] = belly_v14 - APEX_X
    p['P1_clothed_knob_tip_leads_belly'] = belly_v14 - 659
    v14_clothed_min = min(V14_CLOTHED_EDGE[y] for y in range(560, 640))
    p['v14_clothed_most_forward_x'] = v14_clothed_min
    p['ribs_20px_below_fold_P3'] = round(_smooth_v14(660) + P3_SHIFT, 1)
    p['P3_ribs_20px_below_fold_behind_apex'] = round(_smooth_v14(660) + P3_SHIFT - APEX_X, 1)
    p['lune_area_px2_P3'] = round(poly_area(hl_lune_polygon('P3')))
    p['lune_area_px2_P1'] = round(poly_area(hl_lune_polygon('P1')))
    # herright v14a vs mirrored herleft v14 (outer edge, both bare)
    hr = np.array(Image.open(T + 'herright/bare_v14a.png').convert('RGB')).astype(int)
    diffs = {}
    for y in list(range(560, 570, 5)) + list(range(595, 640, 5)):
        row = hr[y, 760:1110]
        dif = np.abs(row - np.array((201, 201, 201))).max(1)
        idx = np.nonzero(dif > 8)[0]
        u_edge = 760 + idx[-1]
        diffs[y] = round(V14_BARE_EDGE[y] - (1663 - u_edge), 1)
    p['herright_v14a_forward_of_mirrored_herleft_px'] = diffs
    # G1 interaction
    g = {}
    for kind in ('literal', 'proposed_rigid'):
        f = g1_field('literal' if kind == 'literal' else 'rigid')
        nip = float(f(HY))
        r = {'nipple_y': round(nip, 1),
             'hem_top_dy': round(float(f(HL_HEM_TOP_Y0)) - nip, 1),
             'hem_bottom_dy': round(float(f(HL_HEM_BOT_Y0)) - nip, 1),
             'band': round(float(f(HL_HEM_BOT_Y0) - f(HL_HEM_TOP_Y0)), 1),
             'fold_dy_NF': round(float(f(HY + NF)) - nip, 1),
             'exposed': round(float(f(HY + NF) - f(HL_HEM_BOT_Y0)), 1),
             'profile_crop_hem_below_crown_89': round(float(f(HL_HEM_BOT_Y0)) - 89, 1)}
        if kind != 'literal':
            ys = np.arange(540, 651)
            r['max_deviation_from_rigid_14.5_over_y540_650'] = round(float(np.max(np.abs(f(ys) - ys - 14.5))), 3)
        g[kind] = r
    g['front_crop_hem_bottom_centre_below_crown_78'] = round(hem_bot_y(MID) - 78, 1)
    g['G1_row_now'] = "537 +/- 8 below the crown (v14 front's own crop-hem row, not measured on the originals)"
    p['G1'] = g
    o['profile'] = p
    return o


if __name__ == '__main__':
    print(json.dumps(checks(), indent=1))
