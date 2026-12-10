"""r1 band stage for her-left (bandpass.band_pass with this view's exclusions, junction tapers and hair)."""
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
from common import parse_points, poly_mask  # noqa: E402
import bandpass as BP  # noqa: E402
from hairx import hair_poly  # noqa: E402

NOBAND = {   # the band tapers to nothing here and old band material is refilled with skin
    "bare": ["640,1032;706,1032;706,1140;690,1176;640,1176"],      # mons: the tuft wisps run to and past the line (E), no band
    "clothed": ["640,1018;700,1018;700,1064;640,1064"],   # belly contour above the waistband: wisps (E)
}
NOTOUCH = {  # the band tapers towards these and they are left exactly as they are
    "bare": ["646,554;686,554;686,594;646,594"],          # nipple / areola cap at the breast apex (E)
    "both": [
        "784,452;834,452;834,479;813,481.5;807,479.5;797,470;784,461",   # front lock's tip, lock line and neck at the chest junction (v14)
        "630,2266;690,2266;690,2326;630,2326",              # far toes (own re-ink)
        "640,2318;700,2318;704,2345;800,2350;800,2412;640,2412",  # near toes and their pads (own re-ink)
    ],
}
NOT_OUTLINE = {   # interior lines ending on the outline: no band follows them in from the outline
    "both": ["679,637;730,640;730,652;679,648"],          # underbust crease
}
JUNCS = {
    "both": [
        (968.0, 1298.0, 1.5, 14.0, 0.35),   # gluteal fold corner: the band narrows into the fold
        (826.0, 546.0, 3.0, 28.0),          # the arm comes out from under the chest: its rim band starts here
        (862.0, 887.0, 1.0, 10.0),          # waist gap, lower tip
        (672.0, 642.0, 2.0, 10.0),          # underbust crease meets the outline
        (932.5, 993.0, 3.0, 20.0),          # forearm over the buttock top (T-junction)
        (806.0, 478.0, 3.0, 16.0),          # chest top meets the front hair lock / neck
        (912.0, 458.0, 3.0, 14.0),          # shoulder top meets the hair
    ],
    "bare": [
        (690.0, 1172.0, 2.0, 14.0),         # crotch: groin V-line meets the front contour
    ],
    "clothed": [
        (667.0, 603.0, 2.0, 12.0),          # shirt hem meets the front outline below the bust
        (690.0, 1198.0, 2.0, 12.0),         # front shorts hem meets the thigh
        (1016.0, 1148.0, 1.0, 5.0),         # back hem tip meets the buttock (the band runs up to the hem)
        (965.0, 2346.0, 2.0, 12.0),         # heel meets the sandal
    ],
}


APEX = (865.5, 775.0)
# one-sided tapers (x, y, r0, r1): only the band whose outward normal points +x (into the corner) narrows to nothing
SIDE_TAPERS = [(840.0, 2050.0, 2.0, 16.0)]   # shin V: the far leg's skin beside the near leg's line, below the V


def feet_map(X, Y, nx, ny):
    """soles and toe undersides (outward normal pointing down) have no rim band; at the waist gap's top apex the
    torso side's band (outward normal into the gap, +x) narrows into the V while the arm side's runs on"""
    o = np.full(X.shape, np.nan, np.float32)
    sole = (Y > 2255) & (ny > 0.55)
    o[sole] = 0.0
    d = np.hypot(X - APEX[0], Y - APEX[1])
    tors = (d < 26) & (nx > 0.2) & (X < APEX[0] + 2)
    t = np.clip((d - 3.0) / 22.0, 0, 1)
    o[tors] = (4.5 * t * t * (3 - 2 * t))[tors]
    # shin V: the far leg's own band (right of its line, outward normal -x) fades out up into the V's crotch
    cr = (Y > 2048) & (Y < 2112) & (X > 826) & (X < 841.0 + (Y - 2050) * 0.067) & (nx < -0.2)
    tc = np.clip((Y - 2058.0) / 34.0, 0, 1)
    o[cr] = (3.0 * tc * tc * (3 - 2 * tc))[cr]
    for (jx, jy, r0, r1) in SIDE_TAPERS:
        d = np.hypot(X - jx, Y - jy)
        m = (d < r1) & (nx > 0.2)
        t = np.clip((d - r0) / (r1 - r0), 0, 1)
        o[m] = np.fmin(np.where(np.isfinite(o), o, 9.0), 3.0 * t * t * (3 - 2 * t))[m]
    return o


def arm_front_poly(img, k):
    """a strip on the torso side of the arm's front line (y 548 / 676 .. the waist gap's apex), hugging the line's
    actual left edge: the line then reads as the arm's outline and gets the arm-side rim band (the strip itself is
    left untouched)"""
    from fix_r1 import ARM_FRONT
    L = img.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    gy = np.array([p[1] for p in ARM_FRONT] + [772.0]); gx = np.array([p[0] for p in ARM_FRONT] + [866.0])
    y0 = 548 if k == "bare" else 682
    left, far = [], []
    for y in range(y0, 775):
        x = float(np.interp(y, gy, gx))
        xs = np.arange(int(x) - 6, int(x) + 7)
        dk = L[y, xs] < 70
        if not dk.any():
            continue
        # the dark run nearest the guide; its left edge
        idx = np.nonzero(dk)[0]
        c = idx[np.argmin(np.abs(xs[idx] - x))]
        while c > 0 and dk[c - 1]:
            c -= 1
        left.append((xs[c] - 0.6, y))
    from scipy.ndimage import median_filter
    xl = median_filter(np.array([p[0] for p in left]), size=7, mode="nearest")
    ys = [p[1] for p in left]
    left = [(a, b) for a, b in zip(xl, ys)]
    far = [(a - (14.0 if b <= 762 else max(3.0, 14.0 - (b - 762) * 1.2)), b) for a, b in zip(xl, ys)]
    pts = left + far[::-1]
    return ";".join(f"{x:.1f},{y:.1f}" for (x, y) in pts)


NEAR_SHIN = [(840.5, 2050), (842.0, 2060), (843.4, 2070), (843.8, 2080), (844.5, 2090), (845.5, 2100), (846.0, 2110),
             (846.6, 2120), (847.5, 2130), (847.5, 2170), (847.1, 2180), (846.9, 2190), (846.0, 2200), (845.0, 2210),
             (844.0, 2220), (842.6, 2230), (840.4, 2240), (838.0, 2246)]


def strip_poly(img, guide, y0, y1, width=14.0, end_taper=None, thr=70):
    """a strip on the left of a near-vertical line (rows y0..y1-1) hugging the line's actual left edge; the strip
    is nodom: the line then reads as an outline for the skin on its right (which gets the rim band)"""
    L = img.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    gy = np.array([p[1] for p in guide], float); gx = np.array([p[0] for p in guide], float)
    left = []
    for y in range(y0, y1):
        x = float(np.interp(y, gy, gx))
        xs = np.arange(int(x) - 6, int(x) + 7)
        dk = L[y, xs] < thr
        if not dk.any():
            continue
        idx = np.nonzero(dk)[0]
        c = idx[np.argmin(np.abs(xs[idx] - x))]
        while c > 0 and dk[c - 1]:
            c -= 1
        left.append((xs[c] - 0.6, y))
    from scipy.ndimage import median_filter
    xl = median_filter(np.array([p[0] for p in left]), size=7, mode="nearest")
    ys = [p[1] for p in left]
    wf = (lambda yy: width) if end_taper is None else end_taper
    pts = [(a, b) for a, b in zip(xl, ys)] + [(a - wf(b), b) for a, b in zip(xl, ys)][::-1]
    return ";".join(f"{x:.1f},{y:.1f}" for (x, y) in pts)


def _polys(shape, D, k):
    m = np.zeros(shape[:2], bool)
    for key in (k, "both"):
        for p in D.get(key, []):
            m |= poly_mask(shape, parse_points(p))
    return m


PRE = {}


def clothing_stop(ctx):
    """clothed: clothing (v14 bare and clothed differ, and the pre-band images differ too), opened so thin band
    differences do not count; the band march stops there and never paints it"""
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    dv = ndi.binary_opening(np.abs(bb - bc).max(-1) > 40, iterations=2)
    pb = PRE.get("bare", ctx.img["bare"]).astype(int)
    dc = ndi.binary_opening(np.abs(pb - ctx.img["clothed"].astype(int)).max(-1) > 40, iterations=2)
    return ndi.binary_dilation(dv & dc, iterations=1)


def run(ctx, k, bandaid=None, only=None, keep=None, debug=False):
    img = ctx.img[k]
    if k == "bare":
        PRE["bare"] = img.copy()
    stop = None
    if k == "clothed":   # clothing, and the torso skin right under the shirt's hem beside the arm (no band there)
        stop = clothing_stop(ctx) | poly_mask(img.shape, parse_points("818,652;836.5,652;838.5,684;818,684"))
    hx = hair_poly(ctx.img["bare"], img.shape)
    hp = poly_mask(img.shape, parse_points("690,440;811,440;811,468;800,476;690,478"))   # the front lock only
    nt = _polys(img.shape, NOTOUCH, k)
    ex = _polys(img.shape, NOBAND, k) | nt
    from fix_r1 import bandaid_region
    ba, xr_ba = bandaid_region(img)     # the band-aid's end: untouched, its border lines are no outline
    ba_no = ndi.binary_dilation(ba, iterations=3)
    for i_, y_ in enumerate(range(1640, 1720)):
        if np.isfinite(xr_ba[i_]):
            ba_no[y_, : int(np.floor(xr_ba[i_] + 1.0))] = False
    nt = nt | ba
    afp = poly_mask(img.shape, parse_points(arm_front_poly(img, k)))
    # the near shin's line below the shin V: the far leg lies behind it, the near leg's rim band runs on down
    afp |= poly_mask(img.shape, parse_points(strip_poly(img, NEAR_SHIN, 2056, 2244, width=10.0)))
    juncs = JUNCS["both"] + JUNCS.get(k, [])
    kw = dict(not_outline=_polys(img.shape, NOT_OUTLINE, k) | ba_no, excl=ex, juncs=juncs, hair_seeds=[(1050, 600)], hair_poly=hp | hx, nodom=hx | nt | afp, bw_map=feet_map,
              only=only, keep=keep, stop=stop)
    if debug:
        return BP.band_pass(img, ctx.prot(k), debug=True, **kw)
    out, ch, info = BP.band_pass(img, ctx.prot(k), **kw)
    print(f"   [band] {k}: {info}")
    return out
