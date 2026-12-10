"""Rough painted PREVIEWS of the fix17 rev-2 chest target on our v14 art, only to judge how it reads at 1x.

Not production art: no G1 shift, no v15 retone outside the chest, simple shading models. Geometry comes from geom17.
Front clothed / bare; herleft clothed / bare with the side options P3 (default), P1 and P2.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import geom17 as G

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/'
INK = np.array((45.0, 6.0, 0.0))            # under-curve ink (R 12798f63)
HEM_TOP_INK = np.array((80.0, 0.0, 34.0))
HEM_RED = np.array((198.0, 40.0, 34.0))
HEM_BOT_INK = np.array((53.0, 6.0, 3.0))
BUMP_INK = (20, 11, 14)                      # RULES #140B0E
BUMP_SH = (169, 186, 203)                    # RULES #A9BACB
CRESCENT = np.array((163.0, 166.0, 181.0))   # 6df88b20 / 58a6821a shirt crescent
STRIP_CPLUS = np.array((246.0, 201.0, 180.0))  # originals' strip (243-252,191-214,162-187), clothed only


def load(p):
    return np.array(Image.open(T + p).convert('RGB')).astype(float)


def cover(y, y0, y1):
    """coverage of pixel row [y, y+1) by the interval [y0, y1]"""
    return float(np.clip(min(y + 1, y1) - max(y, y0), 0, 1))


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ supersampled ink strokes
class Ink:
    def __init__(self, w, h, box, ss=4):
        self.box, self.ss = box, ss
        self.layer = Image.new('RGBA', ((box[2] - box[0]) * ss, (box[3] - box[1]) * ss), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.layer)

    def P(self, x, y):
        return ((x - self.box[0]) * self.ss, (y - self.box[1]) * self.ss)

    def stroke(self, pts, widths, col, alpha=255):
        pts = np.asarray(pts, float)
        widths = np.asarray(widths, float)
        for i in range(len(pts) - 1):
            w = 0.5 * (widths[i] + widths[i + 1])
            if w <= 0.05:
                continue
            a, b = self.P(*pts[i]), self.P(*pts[i + 1])
            ww = max(1, int(round(w * self.ss)))
            self.d.line([a, b], fill=tuple(int(c) for c in col) + (alpha,), width=ww)
            r = w * self.ss / 2
            self.d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=tuple(int(c) for c in col) + (alpha,))

    def ellipse(self, c, wh, fill=None, outline=None, width=1, alpha=255):
        x, y = self.P(*c)
        rw, rh = wh[0] * self.ss / 2, wh[1] * self.ss / 2
        kw = {}
        if fill is not None:
            kw['fill'] = tuple(int(v) for v in fill) + (alpha,)
        if outline is not None:
            kw['outline'] = tuple(int(v) for v in outline) + (alpha,)
            kw['width'] = max(1, int(round(width * self.ss)))
        self.d.ellipse([x - rw, y - rh, x + rw, y + rh], **kw)

    def arc(self, c, wh, a0, a1, col, width, alpha=255):
        x, y = self.P(*c)
        rw, rh = wh[0] * self.ss / 2, wh[1] * self.ss / 2
        self.d.arc([x - rw, y - rh, x + rw, y + rh], a0, a1, fill=tuple(int(v) for v in col) + (alpha,),
                   width=max(1, int(round(width * self.ss))))

    def composite(self, arr, blur=0.0):
        lay = self.layer
        if blur:
            lay = lay.filter(ImageFilter.GaussianBlur(blur * self.ss))
        small = lay.resize((self.box[2] - self.box[0], self.box[3] - self.box[1]), Image.LANCZOS)
        s = np.array(small).astype(float)
        al = s[..., 3:4] / 255.0
        x0, y0, x1, y1 = self.box
        arr[y0:y1, x0:x1] = arr[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al


def taper_widths(n, lo=1.0, hi=2.8, end=1.2):
    u = np.linspace(0, 1, n)
    w = np.where(u < 0.25, lo + (hi - lo) * smooth01(u / 0.25),
                 np.where(u > 0.8, end + (hi - end) * smooth01((1 - u) / 0.2), hi))
    return w


def under_ink(ink, vis, lost, lateral_first=True, scale=1.0):
    pts = np.asarray(vis, float)
    if not lateral_first:
        pts = pts[::-1]
    w = taper_widths(len(pts)) * scale
    xs = pts[:, 0]
    w = np.where((xs > lost[0]) & (xs < lost[1]), 0.0, w)
    # soften into the gap
    for i in range(len(xs)):
        dd = min(abs(xs[i] - lost[0]), abs(xs[i] - lost[1]))
        if w[i] > 0 and dd < 5:
            w[i] *= 0.35 + 0.65 * dd / 5
    ink.stroke(pts, w, INK)


def bumps(ink, items, shadow_alpha=150):
    """items: list of (centre, (w, h)). Comic style: white top, lavender lower half, thin U ink arc, soft shadow."""
    for (c, wh) in items:
        ink.ellipse((c[0], c[1] + wh[1] * 0.42), (wh[0] * 0.95, wh[1] * 0.55), fill=BUMP_SH, alpha=shadow_alpha)
    for (c, wh) in items:
        ink.ellipse(c, wh, fill=(250, 250, 252), alpha=235)
        ink.ellipse((c[0], c[1] + wh[1] * 0.18), (wh[0] * 0.86, wh[1] * 0.62), fill=(214, 216, 228), alpha=150)
        ink.ellipse((c[0] - wh[0] * 0.12, c[1] - wh[1] * 0.18), (wh[0] * 0.45, wh[1] * 0.32), fill=(255, 255, 255),
                    alpha=230)
        ink.arc(c, wh, 25, 155, BUMP_INK, 1.4, alpha=230)
        ink.arc(c, wh, 10, 25, BUMP_INK, 0.8, alpha=150)
        ink.arc(c, wh, 155, 170, BUMP_INK, 0.8, alpha=150)


def tone_e(e, C=None, Tn=None, lit=True):
    if C is None:
        return G.tone(e, lit)
    return C ** (1 - e) * Tn ** e


# ================================================================== FRONT
FBOX = (560, 470, 1040, 720)


def _restore_outline(a, src, x_ranges, y0, y1):
    """re-stamp only the torso outline ink: per row, the dark run (<= 6 px wide) nearest the given x."""
    for (xa, xb, xc) in x_ranges:
        for y in range(y0, y1):
            lum = src[y, xa:xb].mean(1)
            dark = np.nonzero(lum < 110)[0]
            if not len(dark):
                continue
            runs, cur = [], [dark[0]]
            for v in dark[1:]:
                if v == cur[-1] + 1:
                    cur.append(v)
                else:
                    runs.append(cur)
                    cur = [v]
            runs.append(cur)
            runs = [r for r in runs if len(r) <= 6]
            if not runs:
                continue
            best = min(runs, key=lambda r: abs(xa + (r[0] + r[-1]) / 2 - xc))
            if abs(xa + (best[0] + best[-1]) / 2 - xc) > 6:
                continue
            for v in range(max(0, best[0] - 1), min(xb - xa, best[-1] + 2)):
                a[y, xa + v] = src[y, xa + v]


def front(kind='clothed', tan='soft', crescent=False, balls='level', logo=True):
    """kind clothed|bare; tan soft|crisp|crispplus (crispplus = clothed-only lighter strip)."""
    if kind == 'bare':
        return front_bare_mock('soft' if tan == 'soft' else 'crisp')
    src = load('front/%s_v14.png' % kind)
    a = src.copy()
    hb_nip = G.hem_bot_y(G.NIP_R[0])
    rib_ref_y = 668
    bare = kind == 'bare'
    if bare:
        C = np.median(src[548:560, 690:730].reshape(-1, 3), axis=0)     # v14 covered tone (preview only)
        Tn = np.median(src[664:672, 690:730].reshape(-1, 3), axis=0)
    else:
        C, Tn = G.MED, G.TAN

    def e_of(d, x):
        w = G.strip_w(x)
        if tan == 'soft':
            return float(G.e_soft(d, w))
        return float(G.e_crisp(d, w))

    def tanfrac(e):
        return (e - 0.4) / 0.6

    def col_of(e, lit=True):
        if bare:   # preview: covered = v14 covered tone, a = tan fraction
            return tone_e(tanfrac(e), C, Tn)
        return G.tone(e, lit)

    xs_all = range(636, 965)
    y_paint_top = 538 if bare else 584
    y_paint_end = 660
    # ---- logo (clothed): move to the G7 box
    if not bare and logo:
        L = src[536:592, 836:956].copy()
        m = (L[:, :, 0] - L[:, :, 1]) > 25
        m2 = (L[:, :, 0] - L[:, :, 1]) > 8
        mm = np.array(Image.fromarray((m2 * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
        a[536:592, 836:956][mm] = (240, 237, 237)
        bx = G.LOGO_BOX
        w, h = bx[2] - bx[0], bx[3] - bx[1]
        Li = Image.fromarray(L.astype(np.uint8)).resize((w, h), Image.LANCZOS)
        Mi = Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
        reg = a[bx[1]:bx[3], bx[0]:bx[2]]
        al = np.array(Mi)[:, :, None] / 255.
        a[bx[1]:bx[3], bx[0]:bx[2]] = reg * (1 - al) + np.array(Li) * al

    # breast mound shading model for the bare preview (ellipsoid + light from upper left front)
    Lv = np.array((-0.3, -0.55, 0.78))
    Lv = Lv / np.linalg.norm(Lv)

    def mound_S(x, y, side):
        cx = 712.0 if side == 'R' else 888.0
        cy, rx, ry = 594.0, 62.0, 52.0
        nx, ny = (x - cx) / rx, (y - cy) / ry
        r2 = min(nx * nx + ny * ny, 0.98)
        nz = np.sqrt(1 - r2)
        k = max(0.0, nx * Lv[0] + ny * Lv[1] + nz * Lv[2])
        return 0.84 + 0.19 * k

    lat_r = np.asarray(G.LAT_OUTLINE_R)
    med_r = np.asarray(G.MED_OUTLINE_R)

    def in_mound(x, y):
        """inside the bare breast outline (her right, folded)"""
        xr = x if x <= G.MID else 2 * G.MID - x
        if y < G.BREAST_TOP_Y + 4 or y > G.under_y_r(min(max(xr, G.LAT_END_R[0]), G.MED_END_R[0])):
            return False
        xl = float(np.interp(y, lat_r[::-1, 1], lat_r[::-1, 0])) if y >= lat_r[-1, 1] else 700.0
        xm = float(np.interp(y, med_r[::-1, 1], med_r[::-1, 0])) if y >= med_r[-1, 1] else 735.0
        return xl <= xr <= xm

    for x in xs_all:
        xr = x if x <= G.MID else 2 * G.MID - x
        side = 'R' if x <= G.MID else 'L'
        t, b = G.hem_top_y(x), G.hem_bot_y(x)
        rib = src[rib_ref_y, x]
        in_breast_cols = G.LAT_END_R[0] - 0.5 <= xr <= G.MED_END_R[0] + 0.5
        uy = G.under_y_r(xr) if in_breast_cols else None
        # shirt fill above the new hem (clothed): rows 584..t from row 584's shirt
        if not bare:
            shirt = a[583, x].copy()
            if 642 <= x <= 958:
                for y in range(584, int(np.ceil(t))):
                    a[y, x] = shirt
        for y in range(y_paint_top if bare else int(np.floor(b)), y_paint_end):
            d = y + 0.5 - b
            if not bare and d < -0.5:
                continue
            e = e_of(d, x)
            in_lune = in_breast_cols and (y + 0.5 < uy)
            if bare and in_mound(x, y + 0.5):
                S = mound_S(x + 0.5, y + 0.5, side)
                c = col_of(e) * S
            elif in_lune and d >= -0.5:
                c = col_of(e)
            elif uy is not None and y + 0.5 < uy:
                # bare: covered skin outside the mound but above the crease (sides, sternum)
                c = col_of(e) * 0.97
            else:
                # ribs / sternum below the crease: v14 rib pixel retoned to the new ramp
                base_t = Tn if bare else G.TAN
                c = rib / base_t * col_of(e) if d > 0 else col_of(e) * 0.96
            # core shadow above the crease (5-8 px), as a step toward the shade tone
            if in_breast_cols and y + 0.5 < uy and d > -40:
                k = 0.0
                dist = uy - (y + 0.5)
                if dist < 8:
                    k = 0.5 * smooth01((8 - dist) / 5.5)
                if k > 0:
                    sh = col_of(e, lit=False) if not bare else tone_e(tanfrac(e), C * 0.82, Tn * 0.79)
                    c = c * (1 - k) + sh * (c / np.maximum(col_of(e), 1)) * k
                # lit oval (half strength under the soft default)
                cxo, cyo = G.LIT_OVAL_R['centre']
                cxo = cxo if side == 'R' else 2 * G.MID - cxo
                sx, sy = G.LIT_OVAL_R['size'][0] / 2.3, G.LIT_OVAL_R['size'][1] / 2.3
                g = np.exp(-0.5 * (((x + 0.5 - cxo) / sx) ** 2 + ((y + 0.5 - cyo) / sy) ** 2))
                amp = 0.5 if tan == 'soft' else 1.0
                c = c * (1 + amp * g * np.array((0.03, 0.11, 0.14)))
            # option C+: lighter strip in the clothed image only (crisp edge)
            if tan == 'crispplus' and not bare and 0 <= d < G.strip_w(x) - 0.5:
                c = STRIP_CPLUS * (c / np.maximum(col_of(e), 1))
            # light line under the crease (optional, faint)
            if uy is not None and 1.0 <= (y + 0.5 - uy) <= 3.0:
                c = c * np.array((1.02, 1.05, 1.07))
            a[y, x] = c
        # hem band (clothed), anti-aliased per column
        if not bare:
            for y in range(int(np.floor(t)) - 1, int(np.ceil(b)) + 1):
                ct = cover(y, t, t + 1.75)
                cr = cover(y, t + 1.75, b - 2.0)
                cb = cover(y, b - 2.0, b)
                tot = ct + cr + cb
                if tot <= 0:
                    continue
                a[y, x] = a[y, x] * (1 - tot) + HEM_TOP_INK * ct + HEM_RED * cr + HEM_BOT_INK * cb
    # blend the painted zone into v14 below
    for y in range(y_paint_end, y_paint_end + 6):
        k = (y - y_paint_end + 1) / 7.0
        a[y, 636:965] = a[y, 636:965] * 0 + src[y, 636:965] * 1.0 if False else a[y, 636:965]
    if bare:   # blend the top seam into the v14 upper chest
        for y in range(y_paint_top, y_paint_top + 12):
            k = (y - y_paint_top) / 12.0
            a[y, 643:958] = src[y, 643:958] * (1 - k) + a[y, 643:958] * k
        # keep v14 outside x 643-957 (torso side outline) and restore areolae
        for (nx, ny) in (G.NIP_R, G.NIP_L):
            for yy in range(int(ny) - 13, int(ny) + 14):
                for xx in range(int(nx) - 13, int(nx) + 14):
                    r = np.hypot(xx - nx, yy - ny)
                    if r < 12:
                        k = 1.0 if r < 9 else (12 - r) / 3.0
                        a[yy, xx] = src[yy, xx] * k + a[yy, xx] * (1 - k)
    # option F: faint shirt crescents that follow the bare outline under the shirt (clothed)
    if crescent and not bare:
        for side_pts, sgn in ((G.MED_OUTLINE_R, +1), (G.LAT_OUTLINE_R, -1)):
            P = np.asarray(side_pts)
            for mirror in (False, True):
                for y in range(552, 606):
                    if y < P[:, 1].min() or y > P[:, 1].max():
                        continue
                    xo = float(np.interp(y, P[::-1, 1], P[::-1, 0]))
                    top = 552.0
                    wid = 11.0 * smooth01((y - top) / 30.0)
                    for k in range(0, int(wid) + 2):
                        xx = xo + sgn * (k + 0.5)
                        if mirror:
                            xx = 2 * G.MID - xx
                        xi = int(xx)
                        if y >= G.hem_top_y(xi) - 0.5:
                            continue
                        f = (1 - k / max(wid, 1)) if wid > 0 else 0
                        f = max(0.0, f) * 0.38 * smooth01((y - top) / 16.0)
                        a[y, xi] = a[y, xi] * (1 - f) + CRESCENT * f
    # ink
    ink = Ink(1696, 2528, FBOX)
    for vis, lost in ((G.UNDER_VIS_R, G.INK_LOST_R), (G.UNDER_VIS_L, G.INK_LOST_L)):
        under_ink(ink, vis, lost, scale=1.0)
    if bare:
        for P, ytop in ((G.LAT_OUTLINE_R, G.LAT_OUTLINE_INK_TO_Y), (G.MED_OUTLINE_R, G.MED_OUTLINE_INK_TO_Y)):
            for pts in (P, G.mirror_front(P)):
                pts = [p for p in pts if p[1] >= ytop - 6]
                n = len(pts)
                ys = np.array([p[1] for p in pts])
                w = np.clip((ys - (ytop - 6)) / 12.0, 0, 1) * 2.2
                w[0] = 1.2
                ink.stroke(pts, w, INK)
        # K5 bare: 4 px silver balls at +-11 with a short bar
        for (bx_, by_) in G.K5_BARE['balls']:
            nx = G.NIP_R[0] if bx_ < G.MID else G.NIP_L[0]
            ink.stroke([(nx + np.sign(bx_ - nx) * 3.5, by_), (bx_, by_)], [1.5, 1.5], (163, 161, 168))
            ink.stroke([(nx + np.sign(bx_ - nx) * 3.5, by_ + 0.9), (bx_, by_ + 0.9)], [0.6, 0.6], BUMP_INK, alpha=150)
            ink.ellipse((bx_, by_), (4.2, 4.2), fill=(120, 118, 126))
            ink.ellipse((bx_ - 0.4, by_ - 0.4), (3.2, 3.2), fill=(200, 199, 206))
            ink.ellipse((bx_ - 0.7, by_ - 0.7), (1.3, 1.3), fill=(250, 250, 252))
    ink.composite(a)
    if not bare:
        # redraw the hem bottom ink over the lune's top edge
        for x in xs_all:
            b = G.hem_bot_y(x)
            for y in range(int(np.floor(b)) - 2, int(np.ceil(b)) + 1):
                cb = cover(y, b - 2.0, b)
                if cb > 0:
                    a[y, x] = a[y, x] * (1 - cb) + HEM_BOT_INK * cb
        ink2 = Ink(1696, 2528, FBOX)
        items = []
        for side in ('her_right', 'her_left'):
            k5 = G.K5_CLOTHED[side]
            items.append((k5['nipple'], G.K5_CLOTHED['nipple_bump_wh']))
            bl = k5['balls'] if balls == 'level' else G.K5_Q3_ALT[side]['balls']
            items += [(q, G.K5_CLOTHED['ball_bump_wh']) for q in bl]
        bumps(ink2, items)
        ink2.composite(a)
    _restore_outline(a, src, [(626, 650, 637), (950, 974, 963)], 570, 668)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ================================================================== HERLEFT
SBOX = (590, 470, 900, 1080)


def side_contours(option='P3'):
    """new bare and clothed front contour x per row (dict y -> x), v14 frame."""
    bare, cl = {}, {}
    sh2 = G.HL_P2_SHIFT if option == 'P2' else 0.0
    for y in range(480, 1080):
        s = G.HY - y        # >0 above the nipple
        xb = G._smooth_v14(y) if 482 <= y <= 1077 else G.V14_BARE_EDGE[y]
        if 8 <= s <= 38:
            xb = xb - float(np.interp(s, G.UP_S, G.UP_GAIN))
        if option != 'P1' and -64 <= s <= -8:
            xb = G.hl_lower_x(y, option)
        if option == 'P3' and y > G.HY + G.NF:
            xb = G._smooth_v14(y) + G.p3_shift(y)
            if y < 645:
                xb = G.HL_FOLD[0] + (G._smooth_v14(645) + G.p3_shift(645) - G.HL_FOLD[0]) * (y - 640) / 5.0
        if option == 'P2':
            if -64 <= s <= 60:
                tap = 1.0 if s <= 38 else 0.5 * (1 + np.cos(np.pi * (s - 38) / 22.0))
                xb = xb - sh2 * tap
            elif y > G.HY + G.NF and y < 660:
                v = G._smooth_v14(y)
                f = (y - 640) / 20.0
                xb = (G.HL_FOLD[0] - sh2) * (1 - f) + v * f
        bare[y] = xb
        # clothed
        xc = xb
        if -38 <= s <= 60 and s > 10.5:
            xc = xb - 1.0
        if -10.5 <= s <= 10.5:            # K5 knob: tip 4 px outside the bare apex
            tip = 659.0 - sh2
            edge_top = bare.get(int(G.HY - 10.5), xb) - 1.0 if y > G.HY - 10.5 else xb - 1.0
            u = s / 10.5
            base = (G.V14_BARE_EDGE[int(G.HY - 11)] - float(np.interp(11, G.UP_S, G.UP_GAIN)) - 1.0 - sh2) if s > 0 \
                else (661.5 - sh2)
            xc = tip + (base - tip) * (u * u)
        if 10.5 < -s <= G.HEM_TOP_DY:     # below the knob, to the hem front corner
            f = (-s - 10.5) / (G.HEM_TOP_DY - 10.5)
            xc = (661.5 - sh2) * (1 - f) + (G.HL_HEM_FRONT_TOP[0] - sh2) * f
        if G.HEM_TOP_DY < -s <= G.HEM_TOP_DY + G.BAND:
            f = (-s - G.HEM_TOP_DY) / G.BAND
            xc = (G.HL_HEM_FRONT_TOP[0] * (1 - f) + G.HL_HEM_FRONT_BOT[0] * f) - sh2
        cl[y] = xc
    return bare, cl


def warp_rows(src, old_edge, new_edge, y0, y1, depth=48.0):
    out = src.copy()
    xs = np.arange(560, 900, dtype=float)
    for y in range(y0, y1):
        xo, xn = old_edge.get(y), new_edge.get(y)
        if xo is None or xn is None:
            continue
        D = xn - xo
        if abs(D) < 0.05:
            continue
        u = xs - xn
        w = np.where(u <= 0, 1.0, np.clip(1 - u / depth, 0, 1))
        w = w * w * (3 - 2 * w)
        srcx = xs - D * w
        row = src[y]
        for ch in range(3):
            out[y, 560:900, ch] = np.interp(srcx, np.arange(row.shape[0]), row[:, ch])
    return out


def side(kind='clothed', option='P3', balls='level', tan='soft'):
    hb = load('herleft/bare_v14.png')
    hc = load('herleft/clothed_v14.png')
    nb, nc = side_contours(option)
    oldb = {y: G._smooth_v14(y) if 482 <= y <= 1077 else G.V14_BARE_EDGE[y] for y in range(480, 1080)}
    wb = warp_rows(hb, oldb, nb, 500, 1075)
    sh2 = G.HL_P2_SHIFT if option == 'P2' else 0.0
    # covered and tan tones in the v14 herleft (preview), and the new lune paint
    Cv = np.median(hb[580:600, 700:740].reshape(-1, 3), axis=0)
    Tv = np.median(hb[660:675, 700:740].reshape(-1, 3), axis=0)
    fold_x = (G.HL_FOLD[0] if option != 'P1' else G.HL_FOLD_P1[0]) - sh2
    crease = G.HL_CREASE if option != 'P1' else G.HL_CREASE_P1
    crease = [(x - sh2 * (1 - (x - crease[0][0]) / max(1, crease[-1][0] - crease[0][0])) if option == 'P2' else x, y)
              for (x, y) in crease]
    cr = np.asarray(crease)

    def crease_y(x):
        return float(np.interp(x, cr[:, 0], cr[:, 1]))

    def hem_top(x):
        return G.hl_hem_top_y(x + sh2 * max(0.0, 1 - (x - 660) / 140.0))

    def hem_bot(x):
        return G.hl_hem_bot_y(x + sh2 * max(0.0, 1 - (x - 660) / 140.0))

    a = wb.copy()

    def arm_edge(y):
        lum = hb[y, 780:900].mean(1)
        idx = np.nonzero(lum < 90)[0]
        return 780 + int(idx[0]) if len(idx) else 840

    for y in range(int(G.HL_HEM_BOT_Y0) - 14, 684):
        xa = arm_edge(y) - 1
        for x in range(int(fold_x) - 32, xa):
            if y not in nb or x < nb[y] + 2.5:
                continue
            hbx = hem_bot(x)
            if y < hbx - 14:
                continue
            d = y + 0.5 - hbx
            e = float(G.e_soft(d)) if tan == 'soft' else float(G.e_crisp(d))
            af = (e - 0.4) / 0.6
            base = Cv ** (1 - af) * Tv ** af
            cy = crease_y(x) if x >= cr[0, 0] else G.HY + G.NF + 0.5
            if x > cr[-1, 0]:
                cy = -1e9
            if y + 0.5 < cy:          # breast lune (lower pole), seen from the side
                dist = cy - (y + 0.5)
                S = 1.0 - 0.13 * smooth01((9 - dist) / 7.0)
                dx_in = x - nb.get(y, x)
                S *= 1.0 - 0.06 * smooth01((6 - dx_in) / 6.0)
                S *= 1.0 + 0.04 * np.exp(-0.5 * (((x - (fold_x + 12)) / 22.0) ** 2 + ((y - (hbx + 12)) / 7.0) ** 2))
                c = base * S
                if y < hbx - 4:       # blend into the v14 covered skin above
                    k = (y - (hbx - 14)) / 10.0
                    c = wb[y, x] * (1 - k) + c * k
                a[y, x] = c
            else:                     # ribs below the crease: clean rib texture from below, soft shadow under the fold
                cy_eff = cy if cy > 0 else hbx
                ysrc = 674.0 + float(np.clip(y + 0.5 - cy_eff, 0, 60)) * 0.35
                y0i = int(ysrc)
                f = ysrc - y0i
                r = wb[y0i, x] * (1 - f) + wb[y0i + 1, x] * f
                c = r / Tv * base
                dd = y + 0.5 - cy_eff
                if x <= cr[-1, 0] + 2:
                    c = c * (1 - 0.14 * smooth01((8 - dd) / 6.0))
                if y >= 674:
                    k = (y - 673) / 10.0
                    c = c * (1 - k) + wb[y, x] * k
                if y < hbx - 4:
                    k = (y - (hbx - 14)) / 10.0
                    c = wb[y, x] * (1 - k) + c * k
                a[y, x] = c
    # crease ink and the lower contour ink refresh
    ink = Ink(1664, 2496, SBOX)
    pts = [(fold_x, G.HY + G.NF)] + [p for p in crease[1:]]
    w = np.linspace(2.6, 1.0, len(pts))
    ink.stroke(pts, w, INK)
    if kind == 'bare':
        bb = G.HL_K5['bare_near_ball']
        c = (bb['centre'][0] - sh2, bb['centre'][1])
        ink.ellipse(c, (4.2, 4.2), fill=(120, 118, 126))
        ink.ellipse((c[0] - 0.4, c[1] - 0.4), (3.2, 3.2), fill=(200, 199, 206))
        ink.ellipse((c[0] - 0.7, c[1] - 0.7), (1.3, 1.3), fill=(250, 250, 252))
        ink.composite(a)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    ink.composite(a)
    # ---------------- clothed: shirt above the new hem top from the warped v14 clothed; hem band; bare below
    oldc = {y: G.V14_CLOTHED_EDGE[y] for y in range(480, 1080)}
    # remove the v14 print, then put it back scaled 0.90 and moved back 6 px (rev 2: clears knob, bump and hem)
    hc2 = hc.copy()
    P = hc[540:596, 670:760].copy()
    m = (P[:, :, 0] - P[:, :, 1]) > 40
    m[52:, :] = False
    mm = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    hc2[540:596, 670:760][mm] = np.median(hc[560:580, 760:790].reshape(-1, 3), axis=0)
    wc = warp_rows(hc2, oldc, nc, 500, 1075)
    out = wc.copy()
    for y in range(int(G.HL_HEM_TOP_Y0) - 2, 1060):
        xa = arm_edge(y) - 1
        for x in range(600, xa):
            t = hem_top(x)
            k = cover(y, t, 1e9)
            out[y, x] = a[y, x] * k + out[y, x] * (1 - k)
    # hem band, anti-aliased; front edge slanted
    for x in range(int(G.HL_HEM_FRONT_TOP[0] - sh2) - 2, 840):
        t, b = hem_top(x), hem_bot(x)
        for y in range(int(np.floor(t)) - 1, int(np.ceil(b)) + 1):
            if y not in nc or x >= arm_edge(y) - 1:
                continue
            xf = nc[y]
            if x + 0.5 < xf - 0.5:
                continue
            ct, crr, cb = cover(y, t, t + 1.75), cover(y, t + 1.75, b - 2.0), cover(y, b - 2.0, b)
            tot = ct + crr + cb
            if tot <= 0:
                continue
            edge = np.clip((x + 0.5) - (xf - 0.5), 0, 1)
            colr = (HEM_TOP_INK * ct + HEM_RED * crr + HEM_BOT_INK * cb) / tot
            if x + 0.5 - xf < 2.2:
                colr = HEM_BOT_INK * 0.85 + colr * 0.15
            out[y, x] = out[y, x] * (1 - tot * edge) + colr * tot * edge
    # shirt contour ink along the new clothed edge above the hem (knob included), and the K5 near-ball bump
    ink2 = Ink(1664, 2496, SBOX)
    pts = [(nc[y], float(y)) for y in range(int(G.HY - 40), int(G.HL_HEM_TOP_Y0) + 1)]
    ink2.stroke(pts, [2.6] * len(pts), (20, 11, 14))
    items = [(((G.HL_K5['clothed_near_ball_bump']['centre'][0] - sh2),
               G.HL_K5['clothed_near_ball_bump' if balls == 'level' else 'clothed_near_ball_bump_Q3_alt']['centre'][1]),
              (12, 10))]
    bumps(ink2, items)
    # knob shading: a soft lavender under-crescent
    ink2.arc((663 - sh2, 577.5), (10, 19), 300, 60, BUMP_SH, 2.0, alpha=140)
    ink2.composite(out)
    # print back, x0.90, +6 px
    Pi = Image.fromarray(P.astype(np.uint8))
    Mi = Image.fromarray((m * 255).astype(np.uint8))
    w2, h2 = int(round(P.shape[1] * 0.9)), int(round(P.shape[0] * 0.9))
    Pi, Mi = Pi.resize((w2, h2), Image.LANCZOS), Mi.resize((w2, h2), Image.LANCZOS)
    ox, oy = 670 + 6 - int(sh2), 540 + 1
    reg = out[oy:oy + h2, ox:ox + w2]
    al = np.array(Mi)[:, :, None] / 255.
    out[oy:oy + h2, ox:ox + w2] = reg * (1 - al) + np.array(Pi) * al
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/target/work/'
    front('clothed').crop(FBOX).save(o + 'mock_fc.png')
    front('bare').crop(FBOX).save(o + 'mock_fb.png')
    side('clothed', 'P3').crop(SBOX).save(o + 'mock_sc_p3.png')
    side('bare', 'P3').crop(SBOX).save(o + 'mock_sb_p3.png')


def _poly_mask(polys, shape, box, blur):
    x0, y0, x1, y1 = box
    im = Image.new('L', ((x1 - x0) * 4, (y1 - y0) * 4), 0)
    d = ImageDraw.Draw(im)
    for P in polys:
        d.polygon([((x - x0) * 4, (y - y0) * 4) for (x, y) in P], fill=255)
    im = im.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.array(im).astype(float) / 255.0


def mound_polygon_r():
    lat = [tuple(p) for p in G.LAT_OUTLINE_R]                       # lateral end -> up
    med = [tuple(p) for p in G.MED_OUTLINE_R][::-1]                 # top -> medial end
    top = [(lat[-1][0] + (med[0][0] - lat[-1][0]) * t,
            lat[-1][1] + (med[0][1] - lat[-1][1]) * t - 7.0 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 12)]
    under = [tuple(p) for p in G.UNDER_VIS_R][::-1]                 # medial end -> lateral end
    return lat + top[1:-1] + med + under


def front_bare_mock(tan='soft'):
    src = load('front/bare_v14.png')
    a = src.copy()
    box = (636, 530, 966, 672)
    x0, y0, x1, y1 = box
    C = np.median(src[548:560, 690:730].reshape(-1, 3), axis=0)
    PR = mound_polygon_r()
    m = _poly_mask([PR, G.mirror_front(PR)], None, box, 2.5)
    Lv = np.array((-0.3, -0.5, 0.81))
    Lv = Lv / np.linalg.norm(Lv)
    for y in range(y0, y1):
        for x in range(x0, x1):
            xr = x if x <= G.MID else 2 * G.MID - x
            side = 'R' if x <= G.MID else 'L'
            Tc = src[668, x]
            b = G.hem_bot_y(x)
            d = y + 0.5 - b
            e = float(G.e_soft(d, G.strip_w(x))) if tan == 'soft' else float(G.e_crisp(d, G.strip_w(x)))
            af = (e - 0.4) / 0.6
            base = C ** (1 - af) * Tc ** af
            in_cols = G.LAT_END_R[0] - 0.5 <= xr <= G.MED_END_R[0] + 0.5
            uy = G.under_y_r(xr) if in_cols else None
            below = (uy is not None and y + 0.5 >= uy) or (uy is None and d > 30)
            if below:
                c = src[668, x] / np.maximum(Tc, 1) * base
            else:
                cx = 712.0 if side == 'R' else 888.0
                nx, ny = (x + 0.5 - cx) / 62.0, (y + 0.5 - 592.0) / 54.0
                r2 = min(nx * nx + ny * ny, 0.97)
                k = max(0.0, nx * Lv[0] * (1 if side == 'R' else 1) + ny * Lv[1] + np.sqrt(1 - r2) * Lv[2])
                Sm = 0.83 + 0.2 * k
                Sf = 0.985 - 0.05 * np.exp(-0.5 * ((x + 0.5 - G.MID) / 5.0) ** 2) * (1.0 if y < 600 else 0.6)
                mm = m[y - y0, x - x0]
                c = base * ((1 - mm) * Sf + mm * Sm)
                if uy is not None:
                    dist = uy - (y + 0.5)
                    if dist < 8:
                        kk = 0.5 * smooth01((8 - dist) / 5.5)
                        c = c * (1 - kk) + c * np.array((0.80, 0.72, 0.68)) * kk
                    cxo, cyo = G.LIT_OVAL_R['centre']
                    cxo = cxo if side == 'R' else 2 * G.MID - cxo
                    g = np.exp(-0.5 * (((x + 0.5 - cxo) / 16.0) ** 2 + ((y + 0.5 - cyo) / 6.0) ** 2))
                    amp = 0.5 if tan == 'soft' else 1.0
                    c = c * (1 + amp * g * np.array((0.03, 0.11, 0.14)))
            if uy is not None and 1.0 <= (y + 0.5 - uy) <= 3.0:
                c = c * np.array((1.02, 1.05, 1.07))
            a[y, x] = c
    # blends into v14: sides and top
    for x in range(x0, x0 + 8):
        k = (x - x0) / 8.0
        a[y0:y1, x] = src[y0:y1, x] * (1 - k) + a[y0:y1, x] * k
        xm = 2 * int(G.MID) - x
        a[y0:y1, xm] = src[y0:y1, xm] * (1 - k) + a[y0:y1, xm] * k
    for y in range(y0, y0 + 14):
        k = (y - y0) / 14.0
        a[y, x0:x1] = src[y, x0:x1] * (1 - k) + a[y, x0:x1] * k
    for y in range(y1 - 6, y1):
        k = (y1 - y) / 6.0
        a[y, x0:x1] = src[y, x0:x1] * (1 - k) + a[y, x0:x1] * k
    for (nx, ny) in (G.NIP_R, G.NIP_L):
        for yy in range(int(ny) - 13, int(ny) + 14):
            for xx in range(int(nx) - 13, int(nx) + 14):
                r = np.hypot(xx + 0.5 - nx, yy + 0.5 - ny)
                if r < 12:
                    k = 1.0 if r < 8.5 else (12 - r) / 3.5
                    a[yy, xx] = src[yy, xx] * k + a[yy, xx] * (1 - k)
    ink = Ink(1696, 2528, FBOX)
    for vis, lost in ((G.UNDER_VIS_R, G.INK_LOST_R), (G.UNDER_VIS_L, G.INK_LOST_L)):
        under_ink(ink, vis, lost)
    for P, ytop in ((G.LAT_OUTLINE_R, G.LAT_OUTLINE_INK_TO_Y), (G.MED_OUTLINE_R, G.MED_OUTLINE_INK_TO_Y)):
        for pts in (P, G.mirror_front(P)):
            pts = [p for p in pts if p[1] >= ytop - 8]
            ys = np.array([p[1] for p in pts])
            w = np.clip((ys - (ytop - 8)) / 14.0, 0, 1) * 2.2
            w[0] = 1.2
            ink.stroke(pts, w, INK)
    for (bx_, by_) in G.K5_BARE['balls']:
        nx = G.NIP_R[0] if bx_ < G.MID else G.NIP_L[0]
        ink.stroke([(nx + np.sign(bx_ - nx) * 3.5, by_), (bx_, by_)], [1.5, 1.5], (163, 161, 168))
        ink.stroke([(nx + np.sign(bx_ - nx) * 3.5, by_ + 0.9), (bx_, by_ + 0.9)], [0.6, 0.6], BUMP_INK, alpha=150)
        ink.ellipse((bx_, by_), (4.2, 4.2), fill=(120, 118, 126))
        ink.ellipse((bx_ - 0.4, by_ - 0.4), (3.2, 3.2), fill=(200, 199, 206))
        ink.ellipse((bx_ - 0.7, by_ - 0.7), (1.3, 1.3), fill=(250, 250, 252))
    ink.composite(a)
    _restore_outline(a, src, [(626, 650, 637), (950, 974, 963)], 530, 672)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
