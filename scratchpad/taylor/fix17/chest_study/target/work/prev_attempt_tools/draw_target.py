"""Draw the fix17 chest target over our art. Shared by make_overlays.py and make_sheet.py."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import target_geom as G

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
SRC = {
    'front_clothed': T + '/fix14/front/clothed_v14.png',
    'front_bare': T + '/fix14/front/bare_v14.png',
    'herleft_clothed': T + '/fix14/herleft/clothed_v14.png',
    'herleft_bare': T + '/fix14/herleft/bare_v14.png',
}
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

HEM = (40, 220, 40)
BREAST = (255, 30, 200)
TAN = (0, 160, 255)
K5 = (255, 130, 0)
OPT = (120, 120, 120)
HALO = (0, 0, 0)


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


class Painter:
    def __init__(self, img, box, s):
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.x0, self.y0 = box[0], box[1]
        self.s = s

    def P(self, pts):
        return [((x - self.x0) * self.s, (y - self.y0) * self.s) for (x, y) in pts]

    def line(self, pts, col, w=2, dash=None, halo=True, smooth=True):
        if smooth and len(pts) > 2:
            pts = [tuple(p) for p in G.catmull(pts, 8)]
        q = self.P(pts)
        segs = [q]
        if dash:
            segs = dash_poly(q, dash[0] * self.s / 2, dash[1] * self.s / 2)
        if halo:
            for sg in segs:
                if len(sg) > 1:
                    self.d.line(sg, fill=HALO, width=w + 2, joint='curve')
        for sg in segs:
            if len(sg) > 1:
                self.d.line(sg, fill=col, width=w, joint='curve')

    def ellipse(self, c, wh, col, w=2):
        x, y = self.P([c])[0]
        rw, rh = wh[0] * self.s / 2, wh[1] * self.s / 2
        self.d.ellipse([x - rw - 1, y - rh - 1, x + rw + 1, y + rh + 1], outline=HALO, width=w + 2)
        self.d.ellipse([x - rw, y - rh, x + rw, y + rh], outline=col, width=w)

    def dot(self, c, r, col, ring=HALO):
        x, y = self.P([c])[0]
        self.d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=ring)
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def cross(self, c, r, col):
        x, y = self.P([c])[0]
        for (a, b) in (((x - r, y), (x + r, y)), ((x, y - r), (x, y + r))):
            self.d.line([a, b], fill=HALO, width=4)
            self.d.line([a, b], fill=col, width=2)

    def text(self, xy, txt, sz=14, col=(255, 255, 255), bg=(0, 0, 0), bold=False, anchor='la'):
        x, y = self.P([xy])[0]
        f = font(sz, bold)
        bb = self.d.textbbox((x, y), txt, font=f, anchor=anchor)
        self.d.rectangle([bb[0] - 3, bb[1] - 2, bb[2] + 3, bb[3] + 2], fill=bg)
        self.d.text((x, y), txt, font=f, fill=col, anchor=anchor)


def dash_poly(q, on, off):
    q = np.asarray(q, float)
    segs, cur, acc, state = [], [tuple(q[0])], 0.0, True
    for i in range(1, len(q)):
        a, b = q[i - 1], q[i]
        L = float(np.hypot(*(b - a)))
        t = 0.0
        while L - t > 1e-6:
            lim = on if state else off
            step = min(lim - acc, L - t)
            t += step
            acc += step
            p = tuple(a + (b - a) * (t / L))
            if state:
                cur.append(p)
            if acc >= lim - 1e-6:
                if state:
                    segs.append(cur)
                    cur = []
                else:
                    cur = [p]
                state = not state
                acc = 0.0
    if state and len(cur) > 1:
        segs.append(cur)
    return segs


def front_target(pp, bare, w=2, labels=False, sz=13):
    s = pp.s
    # hem (clothed only: real edges; bare: shown thin dashed as "where the hem sits")
    if not bare:
        pp.line(G.HEM_TOP_FULL, HEM, w)
        pp.line(G.HEM_BOT_FULL, HEM, w)
    else:
        pp.line(G.HEM_BOT_FULL, HEM, max(1, w - 1), dash=(4, 4))
    # under-curves, with the ink break marked (gap in the line)
    for under, brk in ((G.UNDER_R, G.INK_BREAK_R), (G.UNDER_L, G.INK_BREAK_L)):
        dense = G.catmull(under, 8)
        a = [tuple(p) for p in dense if p[0] <= brk[0] or p[0] >= brk[1]]
        # split into two runs at the break
        left = [tuple(p) for p in dense if p[0] <= brk[0]]
        right = [tuple(p) for p in dense if p[0] >= brk[1]]
        mid = [tuple(p) for p in dense if brk[0] <= p[0] <= brk[1]]
        for run in (left, right):
            if len(run) > 1:
                pp.line(run, BREAST, w + 1, smooth=False)
        if len(mid) > 1:
            pp.line(mid, BREAST, max(1, w - 1), dash=(2, 3), smooth=False)
    # contours above the hem: hidden (dashed) in clothed, drawn in bare
    for cont in (G.MEDIAL_CONTOUR_R, G.MEDIAL_CONTOUR_L):
        pp.line(cont, BREAST, max(1, w - 1), dash=(3, 3))
    for cont in (G.LATERAL_CONTOUR_R, G.LATERAL_CONTOUR_L):
        if bare:
            pp.line(cont[:6], BREAST, w)
            pp.line(cont[5:], BREAST, max(1, w - 1), dash=(3, 3))
        else:
            pp.line(cont, BREAST, max(1, w - 1), dash=(3, 3))
    # lowest points
    pp.cross((715.7, 644), 4 * s / 1.5 + 2, BREAST)
    pp.cross((2 * G.MID - 715.7, 644), 4 * s / 1.5 + 2, BREAST)
    # breast top tick (soft)
    for cx in (714, 886):
        pp.line([(cx - 14, G.BREAST_TOP_Y), (cx + 14, G.BREAST_TOP_Y)], BREAST, 1, dash=(2, 2), smooth=False)
    # K5
    if not bare:
        for side in ('her_right', 'her_left'):
            pp.ellipse(G.K5_CLOTHED[side]['nipple'], G.K5_CLOTHED['nipple_bump_wh'], K5, max(1, w - 1))
            for b in G.K5_CLOTHED[side]['balls']:
                pp.ellipse(b, G.K5_CLOTHED['ball_bump_wh'], K5, max(1, w - 1))
    else:
        for b in G.K5_BARE['balls']:
            pp.ellipse(b, (4, 4), K5, 1)
        pp.line(G.tan_line_front(), TAN, w, dash=(5, 3))
    for n in (G.NIP_R, G.NIP_L):
        pp.dot(n, max(2, 2 * s / 1.5), (255, 255, 255))
    if labels:
        pp.text((626, 596), 'hem: one straight taut band', sz, HEM)
        pp.text((744, 655), 'each breast closes into the hem', sz, BREAST, anchor='ma')
        pp.text((800, 662), 'gap 56 px', sz, BREAST, anchor='ma')


def herleft_target(pp, bare, w=2, labels=False, sz=13, option=True):
    s = pp.s
    pp.line(G.HL_LOWER_POLE, BREAST, w + 1)
    pp.line(G.HL_RIBS, BREAST, w)
    pp.line(G.HL_CREASE, BREAST, max(1, w - 1))
    pp.line(G.HL_UPPER_POLE_KEEP, BREAST, max(1, w - 1), dash=(3, 3))
    pp.cross(G.HL_FOLD, 4 * s / 1.5 + 2, BREAST)
    if not bare:
        pp.line(G.HL_HEM_TOP, HEM, w)
        pp.line(G.HL_HEM_BOT, HEM, w)
        pp.line([G.HL_HEM_TOP[0], G.HL_HEM_BOT[0]], HEM, w, smooth=False)
        k = G.HL_K5
        pp.ellipse((k['clothed_knob']['apex_x'] + 4, 576), (8, 21), K5, max(1, w - 1))
        pp.ellipse(k['clothed_near_ball_bump']['centre'], (12, 10), K5, max(1, w - 1))
    else:
        pp.line(G.HL_HEM_BOT, HEM, max(1, w - 1), dash=(4, 4))
        pp.line(G.HL_TAN_LINE, TAN, w, dash=(5, 3))
        pp.ellipse(G.HL_K5['bare_near_ball']['centre'], (4, 4), K5, 1)
    if option:
        pp.line(G.HL_P2_UPPER + G.HL_P2_LOWER[1:], OPT, max(1, w - 1), dash=(4, 3), halo=False)
        pp.line(G.HL_P2_RIBS, OPT, max(1, w - 1), dash=(4, 3), halo=False)
    pp.dot(G.NIP_HL, max(2, 2 * s / 1.5), (255, 255, 255))
    if labels:
        pp.text((700, 668), 'round lower half tucks back to the fold', sz, BREAST)
        pp.text((745, 600), 'hem nearly level, pulled under the tip', sz, HEM)


def crop_scaled(view, box, s):
    im = Image.open(SRC[view]).convert('RGB').crop(box)
    if s != 1:
        im = im.resize((int(round(im.width * s)), int(round(im.height * s))), Image.LANCZOS)
    return im
