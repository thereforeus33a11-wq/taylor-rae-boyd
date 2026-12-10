"""r1 band stage for her-right: bandpass.band_pass (snapshot of the her-left r1 tool, so both profiles get the same
band) with this view's own exclusions, junction tapers, hair and arm-front strip, measured on her-right pixels."""
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
from common import parse_points, poly_mask, luma  # noqa: E402
import bandpass as BP  # noqa: E402
from hairx_hr import hair_poly  # noqa: E402

NOBAND = {   # the band tapers to nothing here and old band material is refilled with skin
    "bare": ["957,1032;1023,1032;1023,1176;973,1176;957,1140"],   # mons: the tuft wisps run to and past the line (E)
    "clothed": ["963,1018;1023,1018;1023,1064;963,1064"],         # belly contour above the waistband: wisps (E)
}
NOTOUCH = {  # the band tapers towards these and they are left exactly as they are
    "bare": ["983,561;1010,561;1010,597;983,597"],          # nipple / areola cap at the breast apex (E), v14
    "both": [],
}
NOT_OUTLINE = {   # interior lines ending on the outline: no band follows them in from the outline
    "both": ["984,637;933,640;933,652;984,648"],          # underbust crease
}
JUNCS = {
    "both": [
        (695.0, 1298.0, 1.5, 14.0, 0.35),   # gluteal fold corner: the band narrows into the fold
        (837.0, 546.0, 3.0, 28.0),          # the arm comes out from under the chest: its rim band starts here
        (801.0, 887.0, 1.0, 10.0),          # waist gap, lower tip
        (991.0, 642.0, 2.0, 10.0),          # underbust crease meets the outline
        (823.0, 2048.0, 2.0, 16.0),         # shin V: far leg emerges behind the near leg
        (716.0, 1003.0, 2.0, 12.0),         # forearm over the buttock top (T-junction): the buttock's band ends
        (857.0, 479.0, 3.0, 16.0),          # chest top meets the front hair lock / neck
        (751.0, 458.0, 3.0, 14.0),          # shoulder top meets the hair
    ],
    "bare": [
        (973.0, 1172.0, 2.0, 14.0),         # crotch: groin V-line meets the front contour
    ],
    "clothed": [
        (996.0, 603.0, 2.0, 12.0),          # shirt hem meets the front outline below the bust
        (973.0, 1198.0, 2.0, 12.0),         # front shorts hem meets the thigh
        (647.0, 1148.0, 2.0, 12.0),         # back hem tip meets the buttock
        (698.0, 2346.0, 2.0, 12.0),         # heel meets the sandal
    ],
}
APEX = (797.5, 775.0)
ARM_FRONT = [(839, 548), (835.5, 556), (833.5, 564), (831.5, 572), (830, 580), (828.5, 588), (827.5, 596), (826.5, 604),
             (826, 612), (825.5, 620), (825, 628), (824, 636), (822.5, 644), (821.5, 652), (819.5, 660), (817.5, 668),
             (815.5, 676), (813.5, 684), (811, 692), (809, 700), (807, 708), (806, 716), (804, 724), (803, 732),
             (801.5, 740), (800, 748), (798, 756), (797, 764), (796, 772)]


def feet_map(X, Y, nx, ny):
    """soles and toe undersides (outward normal pointing down) have no rim band; at the waist gap's top apex the
    torso side's band (outward normal into the gap, -x on her-right) narrows into the V while the arm side's runs on"""
    o = np.full(X.shape, np.nan, np.float32)
    sole = (Y > 2255) & (ny > 0.55)
    o[sole] = 0.0
    d = np.hypot(X - APEX[0], Y - APEX[1])
    tors = (d < 26) & (nx < -0.2) & (X > APEX[0] - 2)
    t = np.clip((d - 3.0) / 22.0, 0, 1)
    o[tors] = (4.5 * t * t * (3 - 2 * t))[tors]
    return o


def arm_front_poly(img, k):
    """a strip on the torso side (right) of the arm's front line, hugging the line's actual right edge: the line then
    reads as the arm's outline and gets the arm-side rim band (the strip itself is left untouched)"""
    L = luma(img.astype(np.float32))
    gy = np.array([p[1] for p in ARM_FRONT] + [775.0]); gx = np.array([p[0] for p in ARM_FRONT] + [795.5])
    y0 = 548 if k == "bare" else 666
    right = []
    for y in range(y0, 775):
        x = float(np.interp(y, gy, gx))
        xs = np.arange(int(x) - 6, int(x) + 7)
        dk = L[y, xs] < 70
        if not dk.any():
            continue
        idx = np.nonzero(dk)[0]
        c = idx[np.argmin(np.abs(xs[idx] - x))]
        while c < len(xs) - 1 and dk[c + 1]:
            c += 1
        right.append((xs[c] + 0.6, y))
    from scipy.ndimage import median_filter
    xr = median_filter(np.array([p[0] for p in right]), size=7, mode="nearest")
    ys = [p[1] for p in right]
    right = [(a, b) for a, b in zip(xr, ys)]
    far = [(a + (14.0 if b <= 762 else max(3.0, 14.0 - (b - 762) * 1.2)), b) for a, b in zip(xr, ys)]
    pts = right + far[::-1]
    return ";".join(f"{x:.1f},{y:.1f}" for (x, y) in pts)


def _polys(shape, D, k):
    m = np.zeros(shape[:2], bool)
    for key in (k, "both"):
        for p in D.get(key, []):
            m |= poly_mask(shape, parse_points(p))
    return m


PRE = {}
EXTRA = {"notouch": {}, "noband": {}, "juncs": {}, "stop": {}, "keep": {},
         # never painted, not excluded (no taper): the background wedge above the buttock line at the forearm T
         "nodom": {"both": ["710,958;729,958;731,990;728,994.5;724,997;710,1007"]}}


def clothing_stop(ctx):
    """clothed: clothing (v14 bare and clothed differ, and the pre-band images differ too), opened so thin band
    differences do not count; the band march stops there and never paints it"""
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    dv = ndi.binary_opening(np.abs(bb - bc).max(-1) > 40, iterations=2)
    pb_ = PRE.get("bare", ctx.img["bare"]).astype(int)
    dc = ndi.binary_opening(np.abs(pb_ - ctx.img["clothed"].astype(int)).max(-1) > 40, iterations=2)
    return ndi.binary_dilation(dv & dc, iterations=1)


NECK_LOCKS = "829,440;1000,440;1000,450;940,450;910,469;885,481;872,483.5;860,481;850,479;829,478"


def run(ctx, k, only=None, keep=None, debug=False):
    img = ctx.img[k]
    if k == "bare":
        PRE["bare"] = img.copy()
    stop = None
    if k == "clothed":   # clothing, and the torso skin right under the shirt's hem beside the arm (no band there)
        stop = clothing_stop(ctx) | poly_mask(img.shape, parse_points("845,652;826.5,652;824.5,684;845,684"))
    for p in EXTRA["stop"].get(k, []) + EXTRA["stop"].get("both", []):
        m = poly_mask(img.shape, parse_points(p))
        stop = m if stop is None else (stop | m)
    hx = hair_poly(ctx.img["bare"], img.shape)
    hp = poly_mask(img.shape, parse_points(NECK_LOCKS))   # the front locks at the neck
    nt = _polys(img.shape, NOTOUCH, k) | _polys(img.shape, EXTRA["notouch"], k)
    ex = _polys(img.shape, NOBAND, k) | _polys(img.shape, EXTRA["noband"], k) | nt
    afp = poly_mask(img.shape, parse_points(arm_front_poly(img, k)))
    juncs = JUNCS["both"] + JUNCS.get(k, []) + EXTRA["juncs"].get("both", []) + EXTRA["juncs"].get(k, [])
    kp = keep
    km = _polys(img.shape, EXTRA["keep"], k)
    if km.any():
        kp = km if kp is None else (kp | km)
    nd = _polys(img.shape, EXTRA["nodom"], k)
    kw = dict(not_outline=_polys(img.shape, NOT_OUTLINE, k), excl=ex, juncs=juncs, hair_seeds=[(613, 600)],
              hair_poly=hp | hx, nodom=hx | nt | afp | nd, bw_map=feet_map, only=only, keep=kp, stop=stop)
    if debug:
        return BP.band_pass(img, ctx.prot(k), debug=True, **kw)
    out, ch, info = BP.band_pass(img, ctx.prot(k), **kw)
    print(f"   [band] {k}: {info}")
    return out
