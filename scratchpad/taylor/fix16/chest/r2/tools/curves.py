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

X_KEEP, X_FULL = 668.0, 716.0     # round 2: v14 hem left of X_KEEP (C1 join), new arch right of it
INK_JOIN_Y = 588.0                # v14 lateral ink kept above this row
JOIN_END = 614.0                  # (unused in round 2)
JOIN_W = 3.45                     # (unused)
LAT_BULGE = 0.0                   # round 2: no bulge (it made the S-wobble); see ink_path
LAT_Y0 = 583.0                    # the new lateral stroke leaves v14's line here
LAT_YM = 592.0                    # lateral contour vertical (inflection) here
LAT_N = 2.45                      # superellipse exponent of the lateral-lower quarter (fit to target.json, rms 0.8 px)
STRIP_TAPER = (766.0, 792.0)      # (unused)
TAN_X0 = 756.0                    # tan line: 9 px strip up to here, then a smooth line to 4 px at x 800
STRIP_MIN = 4.0
CENTRE_DIP = 8.0                  # px from the apex level to the centre
CENTRE_V = 0.6                    # extra depth of the small V at the centre (px)
HEM_PEAK_Y = 604.8                # arch apex level (target 605 at x 709-712)
HEM_TR = (-3.0, 6.0)              # curvature change window around the arch apex (lateral -> medial)
BAND_H = 13.75                    # band thickness at the apex, perpendicular (v14's own: 13.6-13.9)
INK_END_X = 760.0                 # round 2: the drawn fold stroke ends here (open medial third)
INK_TAPER = 30.0                  # arc length of the brush-lift taper at the medial end
X_PEAK = 712.4                    # (set by Curves: where the new arch has zero slope)


def _sst(a, b, v):
    t = np.clip((np.asarray(v, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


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
        self._build_arch()

    def _build_arch(self):
        """Round 2 hem top: v14's hem left of X_KEEP; from there one arch with smooth
        curvature: constant curvature from v14's value and slope at X_KEEP up to the apex
        (level HEM_PEAK_Y, zero slope), then a gentler constant curvature to the centre
        (level HEM_PEAK_Y + CENTRE_DIP at x 800). No elbow: the 31 deg turn is spread over
        ~44 px (radius ~70 px) instead of B's Hermite, which turned in ~15 px."""
        from scipy.optimize import brentq
        global X_PEAK
        t = self.v14['top']
        xv = self.xv
        XK = X_KEEP
        y0 = float(np.interp(XK, xv, t))
        s0 = float((np.interp(XK + 2, xv, t) - np.interp(XK - 2, xv, t)) / 4)
        k = s0 * s0 / (2 * (y0 - HEM_PEAK_Y))
        xp = XK - s0 / k
        dx = 0.02
        xs = np.arange(XK, 800.0 + 1e-9, dx)
        yc = HEM_PEAK_Y + CENTRE_DIP

        def integ(cM):
            c = k + (cM - k) * _sst(xp + HEM_TR[0], xp + HEM_TR[1], xs)
            s = s0 + np.concatenate([[0], np.cumsum((c[1:] + c[:-1]) / 2 * dx)])
            y = y0 + np.concatenate([[0], np.cumsum((s[1:] + s[:-1]) / 2 * dx)])
            return y, s
        cM = brentq(lambda m: integ(m)[0][-1] - yc, -0.05, 0.05)
        y, s = integ(cM)
        self.arch = dict(xs=xs, y=y, s=s, k=k, cM=cM, xp=xp, y0=y0, s0=s0)
        X_PEAK = xp
        # band thickness (perpendicular): v14's at the join, easing to BAND_H by the apex
        b = self.v14['bot']
        h14 = float((np.interp(XK, xv, b) - y0) * np.cos(np.arctan(s0)))
        hp = h14 + (BAND_H - h14) * _sst(XK, xp, xs)
        self.arch['bot'] = y + hp / np.cos(np.arctan(s))

    def _mix(self, x, v14key, tgt=None):
        x = np.asarray(x, float)
        xm = np.where(x > 800, 1600 - x, x)          # mirror for the right half
        xm = np.maximum(xm, 648.0)                   # v14 curves are unreliable at the seam
        v = np.interp(xm, self.xv, self.v14[v14key])
        A = self.arch
        new = np.interp(xm, A['xs'], A['y'] if v14key == 'top' else A['bot'])
        out = np.where(xm <= X_KEEP, v, new)
        # small V at the centre (v14 has a notch where the two arches meet)
        return out + CENTRE_V * np.clip(1 - (800 - xm) / 10.0, 0, 1) ** 2

    def hem_slope(self, x):
        xm = np.asarray(x, float)
        xm = np.where(xm > 800, 1600 - xm, xm)
        return np.interp(xm, self.arch['xs'], self.arch['s'])

    def hem_top(self, x):
        return self._mix(x, 'top')

    def hem_bot(self, x):
        return self._mix(x, 'bot')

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
        """Round 2 lower-contour ink, left breast: array of (x, y, width) samples, lateral ->
        medial. The full path (widths 0 past the drawn end) is the breast's lower outline
        used for the regions; only samples with width > 0 are inked.
        Lateral: v14's kept line (x = 655.64 + 0.107 (y - 580.5)) from y 583, its slope eased
        to 0 by LAT_YM (one inflection, as v14's own line already bends there), then ONE
        convex superellipse quarter to the lowest point (717, 651): no outward bulge, no S.
        Medial: the target lower contour to its end (782.5, 615.8); the stroke is drawn only
        to INK_END_X and thins to nothing over the last INK_TAPER px (an open J like the OG
        underside strokes). Width: 3.0 at v14's line (v14's own), 2.5 down the lateral side, 1.9 at the
        lowest point, then the brush-lift taper."""
        tp = np.array(TARGET['left']['lower_contour_ink']['points'], float)
        v14x = lambda yy: 655.64 + 0.107 * (np.asarray(yy, float) - 580.5)
        # 1. ease: slope 0.107 -> 0 over LAT_Y0..LAT_YM
        ye = np.arange(LAT_Y0, LAT_YM, 0.05)
        sl = 0.107 * (1 - _sst(LAT_Y0, LAT_YM, ye))
        xe = float(v14x(LAT_Y0)) + np.concatenate([[0], np.cumsum((sl[1:] + sl[:-1]) / 2 * 0.05)])
        xm = float(xe[-1] + sl[-1] * 0.05)
        # 2. convex superellipse quarter from (xm, LAT_YM) to (717, 651)
        a, b = 717.0 - xm, 651.0 - LAT_YM
        th = np.linspace(0, np.pi / 2, 1200)
        # parametric superellipse: x = xm + a (1 - cos^(2/n)), y = LAT_YM + b sin^(2/n)
        n = LAT_N
        xq = xm + a * (1 - np.cos(th) ** (2 / n))
        yq = LAT_YM + b * np.sin(th) ** (2 / n)
        # 3. medial: target from its lowest flat point on, smoothed (PCHIP in arc length)
        k0 = int(np.nonzero(tp[:, 0] >= 717.0)[0][0])
        tpp = np.vstack([[717.0, 651.0], tp[k0:]])
        seg = np.hypot(np.diff(tpp[:, 0]), np.diff(tpp[:, 1]))
        s_ = np.concatenate([[0], np.cumsum(seg)])
        ss = np.arange(0, s_[-1] + 1e-9, 0.2)
        pxm = PchipInterpolator(s_, tpp[:, 0])(ss)[1:]
        pym = PchipInterpolator(s_, tpp[:, 1])(ss)[1:]
        px = np.concatenate([xe, xq, pxm])
        py = np.concatenate([ye, yq, pym])
        # resample uniformly by arc length (0.2 px)
        sa = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))])
        keep = np.concatenate([[True], np.diff(sa) > 1e-6])
        px, py, sa = px[keep], py[keep], sa[keep]
        su = np.arange(0, sa[-1], 0.2)
        px, py = np.interp(su, sa, px), np.interp(su, sa, py)
        sa = su
        # widths by arc length
        i_low = int(np.argmin(np.abs(px - 717.0) + 50 * (py < 640)))
        s_low = float(sa[i_low])
        i_end = int(np.nonzero((px >= INK_END_X) & (np.arange(len(px)) > i_low))[0][0])
        s_end = float(sa[i_end])
        s_lat = float(sa[int(np.argmin(np.abs(py - 615.0) + 50 * (px > 700)))])
        w = np.interp(sa, [0.0, 14.0, s_lat, s_low], [3.0, 2.95, 2.5, 1.9])
        # brush lift: from 1.9 at (s_end - INK_TAPER) to 0 at s_end, convex (round) taper
        u = np.clip((sa - (s_end - INK_TAPER)) / INK_TAPER, 0, 1)
        w = np.where(sa > s_end - INK_TAPER, w * np.sqrt(np.clip(1 - u ** 1.6, 0, 1)), w)
        w[sa >= s_end] = 0.0
        return np.stack([px, py, w], 1)


if __name__ == '__main__':
    C = Curves()
    for x in range(640, 801, 10):
        print(x, 'v14 top %.1f bot %.1f tan %.1f' % (np.interp(x, C.xv, C.v14['top']), np.interp(x, C.xv, C.v14['bot']),
                                                   np.interp(x, C.xv, C.v14['tan'])),
              '| new top %.1f bot %.1f tan %.1f' % (C.hem_top(x), C.hem_bot(x), C.tan(x)))
    p = C.ink_path()
    print('ink', p[::25].round(1).tolist())
