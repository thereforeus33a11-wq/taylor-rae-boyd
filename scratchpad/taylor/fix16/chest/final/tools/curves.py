#!/usr/bin/env python3
"""curves.py (fix16 chest final; based on artist B's curves.py) - the 2D curves for the new front chest (left half, front px; the right
half is the mirror about x = 800).

  hem_top(x), hem_bot(x)  outer ink edges of the clothed hem band
  tan(x)                  lower edge of the pale strip = the bare tee-tan line
  ink path                lower-contour ink of the breast (centre line + core width)

v14 curves are kept at the side seam (x <= 686: the hem band there sits in the armpit
shadow and already agrees with the target within 3 px) and the target curves
(measure/target.json, from the side views) are used from x >= 700, with a smooth
blend in between. The ink keeps v14's lateral line above y 588 (it matches the side
within 2 px) and follows the target lower contour below, blended over y 588-606.
"""
import json
import os

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
BDIR = os.path.abspath(os.path.join(HERE, '..'))
CHEST = os.path.abspath(os.path.join(BDIR, '..'))
ROOT = os.path.abspath(os.path.join(CHEST, '..', '..'))
TARGET = json.load(open(os.path.join(CHEST, 'measure', 'target.json')))

X_KEEP, X_FULL = 682.0, 716.0     # v14 curves left of X_KEEP, target right of X_FULL
INK_JOIN_Y = 588.0                # v14 lateral ink kept above this row
JOIN_END = 614.0                  # new ink reaches the target path by this row
JOIN_W = 3.45                     # (unused in final)
LAT_BULGE = 0.9                   # extra outward bulge of the lateral ink (px), widest near y 604
LAT_Y0 = 590.0                    # the new lateral stroke leaves v14's line here
STRIP_TAPER = (766.0, 792.0)      # (unused) old 9 -> 4 px taper span
TAN_X0 = 756.0                    # tan line: 9 px strip up to here, then a smooth line to 4 px at x 800
STRIP_MIN = 4.0
CENTRE_DIP = 8.0                  # px from the apex level (605) to the centre (611)
CENTRE_V = 0.6                    # extra depth of the small V at the centre (px)
X_PEAK = 720.0                    # end of the lateral Hermite (zero slope); the hem is 605 +-0.5 over x 706-724
MED_EXP = 1.7                     # medial fall exponent (B: 2.0); a rounder arch over each breast
PEAK_LIFT = -0.4                  # peak level = target(716) + this


def _luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def _blend_w(x):
    t = np.clip((np.asarray(x, float) - X_KEEP) / (X_FULL - X_KEEP), 0, 1)
    return t * t * (3 - 2 * t)


def measure_v14_curves():
    """Sub-pixel v14 hem top / bottom outer edges (clothed) and tan line (bare) for
    x 640..800 (left half)."""
    c = np.asarray(Image.open(os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png')).convert('RGB')).astype(float)
    b = np.asarray(Image.open(os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png')).convert('RGB')).astype(float)
    Yc, Yb = _luma(c), _luma(b)
    xs = np.arange(640, 801)
    top, bot, tan = [], [], []
    for x in xs:
        col = Yc[560:680, x]
        rgb = c[560:680, x]
        band = (rgb[:, 0] - rgb[:, 1] > 40) | (col < 70)
        idx = np.nonzero(band)[0]
        runs = [r for r in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1) if len(r) >= 8 and r[0] >= 4]
        if not runs:
            top.append(np.nan); bot.append(np.nan); tan.append(np.nan)
            continue
        r = runs[0]
        i0, i1 = r[0], r[-1]
        # top: crossing between the shirt above and the ink, at the half level
        above = col[max(i0 - 3, 0):i0].max()
        ink = col[i0:i0 + 3].min()
        lv = (above + ink) / 2
        j = i0
        while j > 0 and col[j - 1] < lv:
            j -= 1
        # interpolate crossing between j-1 (>= lv) and j (< lv)
        y0 = j - 1 + (col[j - 1] - lv) / max(col[j - 1] - col[j], 1e-6)
        top.append(560 + y0 + 0.5)
        # bottom: first bright (strip) row after the band, crossing at the half level
        j = i0 + 10
        while j < len(col) - 1 and col[j] < 140:
            j += 1
        inkb = col[max(j - 3, 0):j].min()
        lv = (col[j] + inkb) / 2
        kk = j - 1
        while kk > i0 and col[kk] >= lv:
            kk -= 1
        y1 = kk + (lv - col[kk]) / max(col[kk + 1] - col[kk], 1e-6)
        bot.append(560 + y1 + 0.5)
        # tee-tan line = lower edge of the clothed pale strip (the bare image's own
        # pale/tan step is broken where v14's old lower-contour ink crosses it, x 676-686)
        # first tan row below the band bottom: R-G step, half level of R-G
        y_start = int(np.floor(560 + y1 + 0.5)) + 2
        rg = c[y_start:y_start + 40, x, 0] - c[y_start:y_start + 40, x, 1]
        yy = np.nonzero((rg > 48) & (Yc[y_start:y_start + 40, x] > 90))[0]
        if len(yy) == 0 or yy[0] < 1:
            tan.append(np.nan)
            continue
        t0 = yy[0]
        hi, lo = rg[t0], rg[max(t0 - 2, 0)]
        lvt = (hi + lo) / 2
        yt = t0 - 1 + (lvt - rg[t0 - 1]) / max(rg[t0] - rg[t0 - 1], 1e-6)
        tan.append(y_start + yt + 0.5)
    top, bot, tan = map(np.array, (top, bot, tan))
    for a in (top, bot, tan):
        bad = ~np.isfinite(a)
        a[bad] = np.interp(xs[bad], xs[~bad], a[~bad])
    # smooth (5-px running median then 7-px mean) to remove AA wobble and ink knots
    from scipy.ndimage import median_filter, uniform_filter1d
    sm = lambda a: uniform_filter1d(median_filter(a, 5, mode='nearest'), 7, mode='nearest')
    return xs.astype(float), sm(top), sm(bot), sm(tan)


def target_curve(key, sub):
    pts = np.array(TARGET[key][sub], float)
    pts = pts[pts[:, 0] <= 800.0]
    return PchipInterpolator(pts[:, 0], pts[:, 1])


class Curves:
    def __init__(self):
        self.xv, t14, b14, n14 = measure_v14_curves()
        self.v14 = dict(top=t14, bot=b14, tan=n14)
        self.tt = target_curve('hem', 'top_edge')
        self.tb = target_curve('hem', 'bottom_edge')
        self.tn = target_curve('strip', 'lower_edge')

    def _mix(self, x, v14key, tgt):
        """v14 curve at the side seam (x <= X_KEEP); from there one smooth arch over the
        breast: a cubic Hermite from v14's value and slope at X_KEEP to the target apex
        level at X_PEAK (zero slope), then a convex u^2 fall into the V between the breasts."""
        x = np.asarray(x, float)
        xm = np.where(x > 800, 1600 - x, x)          # mirror for the right half
        xm = np.maximum(xm, 648.0)                   # v14 curves are unreliable at the seam
        v = np.interp(xm, self.xv, self.v14[v14key])
        x0 = X_KEEP
        y0 = float(np.interp(x0, self.xv, self.v14[v14key]))
        m0 = float(np.interp(x0 + 1, self.xv, self.v14[v14key]) - np.interp(x0 - 1, self.xv, self.v14[v14key])) / 2
        y1 = float(tgt(716.0)) + PEAK_LIFT
        L = X_PEAK - x0
        t = np.clip((xm - x0) / L, 0, 1)
        h00, h10, h01 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2
        lat = h00 * y0 + h10 * m0 * L + h01 * y1
        uu = np.clip((xm - X_PEAK) / (800.0 - X_PEAK), 0, 1)
        med = y1 + (CENTRE_DIP - PEAK_LIFT) * uu ** MED_EXP
        out = np.where(xm <= x0, v, np.where(xm <= X_PEAK, lat, med))
        # small V at the centre (v14 has a notch where the two arches meet)
        return out + CENTRE_V * np.clip(1 - (800 - xm) / 10.0, 0, 1) ** 2

    def hem_top(self, x):
        return self._mix(x, 'top', self.tt)

    def hem_bot(self, x):
        return self._mix(x, 'bot', self.tb)

    def tan(self, x):
        """Tee-tan line = hem bottom + strip width. v14's strip width at the seam eases to
        9 px by the arch peak, then thins smoothly to 4 px between the breasts
        (RULES_V15 crop-hem row, x 770-830)."""
        x = np.asarray(x, float)
        xm = np.maximum(np.where(x > 800, 1600 - x, x), 648.0)
        hb = self.hem_bot(x)
        w14 = np.interp(xm, self.xv, self.v14['tan'] - self.v14['bot'])
        w9 = float(self.tn(716.0) - self.tb(716.0))
        a = np.clip((xm - X_KEEP) / (X_PEAK - X_KEEP), 0, 1)
        a = a * a * (3 - 2 * a)
        w = (1 - a) * w14 + a * w9
        out = hb + w
        # between the breasts: one smooth line from the 9 px strip at TAN_X0 to a 4 px
        # strip at the centre (zero slope there, so the two halves meet without a notch)
        x0 = TAN_X0
        y0 = float(self.hem_bot(x0) + w9)
        m0 = float(self.hem_bot(x0 + 1) - self.hem_bot(x0 - 1)) / 2
        y1 = float(self.hem_bot(800.0) + STRIP_MIN)
        L = 800.0 - x0
        t = np.clip((xm - x0) / L, 0, 1)
        h00, h10, h01 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2
        mid = h00 * y0 + h10 * m0 * L + h01 * y1
        return np.where(xm > x0, mid, out)

    def ink_path(self):
        """Lower-contour ink, left breast: array of (x, y, width) samples, lateral -> medial.
        Lateral part (y 583 -> 615.8): starts on v14's kept lateral line (x = 655.64 +
        0.107 (y - 580.5), same slope), bows OUTWARD by LAT_BULGE px (widest near y 603) and
        joins the target lower contour at (657.5, 615.8) with the target's slope. Then the
        target path to the medial end (782.5, 615.8). Width: 2.9 at the join with v14's line,
        2.8 down the lateral side, 2.2 at the lowest point, 1.4 ten px before the medial end,
        then a round taper over the last 6 px."""
        tp = np.array(TARGET['left']['lower_contour_ink']['points'], float)
        v14x = lambda yy: 655.64 + 0.107 * (np.asarray(yy, float) - 580.5)
        k0 = int(np.nonzero(tp[:, 1] >= 615.0)[0][0])          # (657.5, 615.8)
        tpp = tp[k0:]
        # target from the join on, dense by arc length
        seg = np.hypot(np.diff(tpp[:, 0]), np.diff(tpp[:, 1]))
        s_ = np.concatenate([[0], np.cumsum(seg)])
        # smooth the polyline (PCHIP in arc length) so the dense path has no corners
        ss = np.arange(0, s_[-1] + 1e-9, 0.2)
        px = PchipInterpolator(s_, tpp[:, 0])(ss)
        py = PchipInterpolator(s_, tpp[:, 1])(ss)
        # lateral part: Hermite x(y) from v14's line to the join, minus an outward bulge
        y0, y1 = LAT_Y0, float(tpp[0, 1])
        x0, m0 = float(v14x(y0)), 0.107
        x1 = float(tpp[0, 0])
        m1 = float((tpp[1, 0] - tpp[0, 0]) / (tpp[1, 1] - tpp[0, 1]))
        yl = np.arange(y0, y1, 0.2)
        t = (yl - y0) / (y1 - y0)
        L = y1 - y0
        h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
        xl = h00 * x0 + h10 * L * m0 + h01 * x1 + h11 * L * m1
        a_, c_ = 3.0, 1.8                                   # bump t^a (1-t)^c, peak at t = a/(a+c)
        bump = t ** a_ * (1 - t) ** c_
        bump /= (a_ / (a_ + c_)) ** a_ * (c_ / (a_ + c_)) ** c_
        xl = xl - LAT_BULGE * bump
        # on v14's line from y 583 to LAT_Y0 (overlaps the kept v14 ink)
        ypre = np.arange(583.0, y0, 0.2)
        px = np.concatenate([v14x(ypre), xl, px])
        py = np.concatenate([ypre, yl, py])
        # widths by arc length
        sa = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))])
        nl = len(ypre) + len(yl)
        s_join = float(sa[nl])
        i_low = nl + int(np.argmax(py[nl:]))
        s_low, s_end = float(sa[i_low]), float(sa[-1])
        w = np.interp(sa, [0.0, 10.0, s_join, s_low, s_end - 10.0, s_end - 6.0],
                      [2.9, 2.8, 2.8, 2.2, 1.4, 1.2])
        tail = sa > s_end - 6.0
        u = np.clip((sa[tail] - (s_end - 6.0)) / 6.0, 0, 1)
        w[tail] = np.maximum(1.2 * np.sqrt(np.clip(1 - u ** 2, 0, 1)), 0.35)
        return np.stack([px, py, w], 1)


if __name__ == '__main__':
    C = Curves()
    for x in range(640, 801, 10):
        print(x, 'v14 top %.1f bot %.1f tan %.1f' % (np.interp(x, C.xv, C.v14['top']), np.interp(x, C.xv, C.v14['bot']),
                                                   np.interp(x, C.xv, C.v14['tan'])),
              '| new top %.1f bot %.1f tan %.1f' % (C.hem_top(x), C.hem_bot(x), C.tan(x)))
    p = C.ink_path()
    print('ink', p[::25].round(1).tolist())
