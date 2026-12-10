"""Geometry for squaring the front torso (v14 second pass).
All x/y in canvas pixels. Source = v14a images; target = squared pose.
C = body midline in the target (legs/feet are symmetric about ~800-804)."""
import numpy as np
from scipy.interpolate import PchipInterpolator
W, H = 1696, 2528
C = 800
HEAD_DX = -14      # integer: head/face shift (pixels kept exactly)
ARM_DX = -36       # integer: right arm + sleeve rigid shift
YS = 975           # seam row: above = mirrored torso, below = original pelvis (de-rotated)

def pchip(ys, vs):
    f = PchipInterpolator(np.array(ys, float), np.array(vs, float), extrapolate=True)
    return lambda y: f(np.clip(y, ys[0], ys[-1]))

# source midline of the drawn body (symmetry axis of each row's features)
#  collar/V tip 815, nipples 820.5, linea alba 783-786 (y700-760), navel 780,
#  tuft 787, button 776, crotch 799
m_src = pchip([380, 440, 540, 600, 625, 680, 740, 850, 930, 1000, 1053, 1110, 1180, 1200, 1260],
              [815, 815, 815, 819, 820, 806, 783, 780, 783, 786, 777, 787, 799, 800, 800])

# right torso outline (source, line centre) and its target
Rs = pchip([620, 640, 660, 670, 680, 690, 700, 710, 720, 730, 740, 750, 760, 770, 780, 790, 800, 810, 820, 830, 840,
            850, 860, 870, 880, 890, 900, 910, 920, 930, 940, 950, 960, 975, 980, 1000],
           [972, 967, 981, 977, 973, 969.5, 966, 963, 959, 956, 952.5, 949.5, 946.5, 943.5, 940.5, 937.5, 934.5, 933, 935.5,
            938, 940.5, 943, 944.5, 948.5, 954, 959, 964, 969, 973.5, 978, 982, 986, 990, 993, 997, 1001])
# (v14 pass 2: Rs = measured centre of the source outline, so the target outline equals Rt exactly)
Rt = pchip([620, 640, 660, 700, 760, 810, 860, 900, 930, 960, 975, 1000],
           [952, 947, 959, 955, 945, 942, 946, 962, 975, 989, 992, 1000])
# right sleeve: armpit seam (source x) for shirt rows; shirt front [m, seam] is compressed, seam..sleeve rigid
SEAM_S = pchip([440, 470, 520, 560, 600, 615], [990, 1000, 1000, 1000, 1000, 998])

def right_knots(y):
    """list of (x_target, x_source) knots for the right half of the torso layer at row y."""
    m = float(m_src(y))
    if y <= 600:
        s = float(SEAM_S(y)); return [(C, m), (s + ARM_DX, s)]
    if y >= 660:
        return [(C, m), (float(Rt(y)), float(Rs(y)))]
    # 600..660: blend the outer knot from the sleeve seam to the torso outline
    t = (y - 600) / 60.0; t = t * t * (3 - 2 * t)
    s0 = float(SEAM_S(600)); xs = (1 - t) * s0 + t * float(Rs(660)); xt = (1 - t) * (s0 + ARM_DX) + t * float(Rt(660))
    return [(C, m), (xt, xs)]

def row_map_right(y, xt):
    """inverse map: target x (array) -> source x, right half of the torso layer (rigid beyond the outer knot)."""
    k = right_knots(y)
    (t0, s0), (t1, s1) = k
    xs = np.where(xt <= t1, s0 + (xt - t0) * (s1 - s0) / (t1 - t0), xt + (s1 - t1))
    return xs

# pelvis de-rotation (rows >= YS-40 .. 1200): left and right hip outlines fixed, midline -> C
def pelvis_map(y, xt, Lh, Rh, Lt=None, Rt_=None):
    """inverse map target x -> source x in the pelvis rows; source outlines Lh/Rh land on Lt/Rt_ (default: unchanged)"""
    m = float(m_src(y))
    if Lt is None: Lt = Lh
    if Rt_ is None: Rt_ = Rh
    xs = np.where(xt < C, Lh + (xt - Lt) * (m - Lh) / (C - Lt), m + (xt - C) * (Rh - m) / (Rt_ - C))
    xs = np.where(xt < Lt, xt + (Lh - Lt), xs)
    xs = np.where(xt > Rt_, xt + (Rh - Rt_), xs)
    return xs

def left_target(y, Lh_y):
    """left hip outline target in the pelvis rows: meets the mirrored outline at YS, back to the source by YS+40"""
    if y >= YS + 40: return Lh_y
    mir = 2 * C - float(Rt(YS))
    t = np.clip((y - YS) / 40.0, 0, 1); t = t * t * (3 - 2 * t)
    return (1 - t) * (mir + (Lh_y - float(Lh_at_YS[0]))) + t * Lh_y
Lh_at_YS = [None]
