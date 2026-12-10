#!/usr/bin/env python3
"""curves.py - the 2D curves for the new front chest (left half, front px; the right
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
STRIP_TAPER = (766.0, 792.0)      # 9 px strip -> 4 px between the breasts
STRIP_MIN = 4.0
CENTRE_DIP = 8.0                  # px from the apex level (605) to the centre (611)
CENTRE_V = 0.6                    # extra depth of the small V at the centre (px)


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
        x = np.asarray(x, float)
        xm = np.where(x > 800, 1600 - x, x)          # mirror for the right half
        xm = np.maximum(xm, 648.0)                   # v14 curves are unreliable at the seam
        v = np.interp(xm, self.xv, self.v14[v14key])
        t = tgt(np.clip(xm, 640, 800))
        # one arch over each breast: the target's apex level (605 at x 713-720), then a
        # convex fall into the V between the breasts (v14 and the OG pages show the V;
        # the target's near-flat medial half reads as a straight band)
        xa = 716.0
        base_c = float(tgt(xa))
        uu = np.clip((xm - xa) / (800.0 - xa), 0, 1)
        arch = base_c + (t - base_c) * 0.0 + CENTRE_DIP * uu ** 1.6
        t = np.where(xm > xa, arch + (t - base_c) * 0.0, t)
        # small V at the centre (v14 has a notch where the two arches meet)
        t = t + CENTRE_V * np.clip(1 - (800 - xm) / 10.0, 0, 1) ** 2
        w = _blend_w(xm)
        return (1 - w) * v + w * t

    def hem_top(self, x):
        return self._mix(x, 'top', self.tt)

    def hem_bot(self, x):
        return self._mix(x, 'bot', self.tb)

    def tan(self, x):
        """Tee-tan line = hem bottom + strip width. The strip is 9 px on each breast and
        thins smoothly to 4 px between the breasts (RULES_V15 §3 crop-hem row, x 770-830)."""
        x = np.asarray(x, float)
        xm = np.where(x > 800, 1600 - x, x)
        t9 = self._mix(x, 'tan', self.tn)
        hb = self.hem_bot(x)
        k = np.clip((xm - STRIP_TAPER[0]) / (STRIP_TAPER[1] - STRIP_TAPER[0]), 0, 1)
        k = k * k * (3 - 2 * k)
        w = (t9 - hb) * (1 - k) + STRIP_MIN * k
        return hb + w

    def ink_path(self):
        """Lower-contour ink, left breast: list of (x, y, core width). Starts on v14's
        lateral ink at y 586 (same centre and width), joins the target path by y 606, ends
        at the medial taper."""
        tp = np.array(TARGET['left']['lower_contour_ink']['points'], float)
        tw = np.array(TARGET['left']['lower_contour_ink']['core_width_px'], float)
        # v14 lateral ink centre (measured, y 586..606)
        v14c = {586: 655.75, 588: 656.0, 590: 656.08, 592: 656.44, 594: 656.64, 596: 656.94, 598: 657.03,
                600: 657.3, 602: 657.6, 604: 657.9, 606: 658.2}
        # target from the first point at or below y 586
        k0 = int(np.nonzero(tp[:, 1] >= 586)[0][0])
        tpp, tww = tp[k0:], tw[k0:]
        # dense resample by arc length
        seg = np.hypot(np.diff(tpp[:, 0]), np.diff(tpp[:, 1]))
        s = np.concatenate([[0], np.cumsum(seg)])
        ss = np.arange(0, s[-1], 0.2)
        px = np.interp(ss, s, tpp[:, 0])
        py = np.interp(ss, s, tpp[:, 1])
        pw = np.interp(ss, s, tww)
        # blend the x of the first part toward v14's line (y 586-606)
        yk = np.array(sorted(v14c))
        xv = np.interp(py, yk, [v14c[k] for k in yk])
        wb = np.clip((py - 586.0) / 20.0, 0, 1)
        wb = wb * wb * (3 - 2 * wb)
        lat = py < 640
        px = np.where(lat, (1 - wb) * xv + wb * px, px)
        # width: v14 line is ~2.9 px across here; ease into the target widths
        pw = np.where(lat, (1 - wb) * 2.7 + wb * pw, pw)
        # prepend a short overlap segment up to y 583 on the v14 line (hidden in it)
        pre_y = np.arange(583.0, py[0], 0.2)
        pre_x = np.interp(pre_y, [583, 586], [655.4, 655.75])
        px = np.concatenate([pre_x, px])
        py = np.concatenate([pre_y, py])
        pw = np.concatenate([np.full(len(pre_y), 2.7), pw])
        return np.stack([px, py, pw], 1)


if __name__ == '__main__':
    C = Curves()
    for x in range(640, 801, 10):
        print(x, 'v14 top %.1f bot %.1f tan %.1f' % (np.interp(x, C.xv, C.v14['top']), np.interp(x, C.xv, C.v14['bot']),
                                                   np.interp(x, C.xv, C.v14['tan'])),
              '| new top %.1f bot %.1f tan %.1f' % (C.hem_top(x), C.hem_bot(x), C.tan(x)))
    p = C.ink_path()
    print('ink', p[::25].round(1).tolist())
