"""Drawing helpers for the fix17 chest target (overlays and the evidence sheet)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import geom17 as G

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
SRC = {
    'front_clothed': T + '/fix14/front/clothed_v14.png',
    'front_bare': T + '/fix14/front/bare_v14.png',
    'herleft_clothed': T + '/fix14/herleft/clothed_v14.png',
    'herleft_bare': T + '/fix14/herleft/bare_v14.png',
}
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

HEM = (20, 200, 40)
BREAST = (235, 0, 190)
TAN = (0, 140, 255)
K5 = (255, 120, 0)
OPT = (90, 90, 90)
OPT2 = (0, 120, 110)
LOGO = (200, 170, 0)
HALO = (255, 255, 255)
DARK = (0, 0, 0)


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, int(sz))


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


class Painter:
    """Draws view-pixel geometry onto a crop (box) scaled by s."""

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
        segs = [q] if not dash else dash_poly(q, dash[0] * self.s / 1.25, dash[1] * self.s / 1.25)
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

    def dot(self, c, r, col):
        x, y = self.P([c])[0]
        self.d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=DARK)
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def cross(self, c, r, col, w=2):
        x, y = self.P([c])[0]
        for (a, b) in (((x - r, y), (x + r, y)), ((x, y - r), (x, y + r))):
            self.d.line([a, b], fill=HALO, width=w + 2)
            self.d.line([a, b], fill=col, width=w)

    def rect(self, box, col, w=1, dash=(4, 3)):
        x0, y0, x1, y1 = box
        self.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], col, w, dash=dash, smooth=False)

    def label(self, xy, txt, sz=13, col=(255, 255, 255), bg=(0, 0, 0), anchor='la', bold=False):
        x, y = self.P([xy])[0]
        f = font(sz, bold)
        bb = self.d.textbbox((x, y), txt, font=f, anchor=anchor)
        self.d.rectangle([bb[0] - 3, bb[1] - 2, bb[2] + 3, bb[3] + 2], fill=bg)
        self.d.text((x, y), txt, font=f, fill=col, anchor=anchor)


def _ink_runs(dense, lost):
    a = [tuple(p) for p in dense if p[0] <= lost[0]]
    b = [tuple(p) for p in dense if p[0] >= lost[1]]
    m = [tuple(p) for p in dense if lost[0] <= p[0] <= lost[1]]
    return a, m, b


def front_target(pp, bare, w=2, labels=False, sz=13, logo=True, q3alt=False):
    # hem
    if not bare:
        pp.line(G.HEM_TOP_PTS, HEM, w)
        pp.line(G.HEM_BOT_PTS, HEM, w)
    else:
        pp.line(G.HEM_BOT_PTS, HEM, max(1, w - 1), dash=(5, 4))
    # tan 50 % line (soft by default; a visible edge only under option C / C+)
    pp.line(G.tan_line_front(), TAN, max(1, w - 1), dash=(6, 4), smooth=False)
    for vis, lost, lat_out, med_out in ((G.UNDER_VIS_R, G.INK_LOST_R, G.LAT_OUTLINE_R, G.MED_OUTLINE_R),
                                        (G.UNDER_VIS_L, G.INK_LOST_L, G.LAT_OUTLINE_L, G.MED_OUTLINE_L)):
        dense = np.asarray(vis)
        a, m, b = _ink_runs(dense, lost)
        for run in (a, b):
            if len(run) > 1:
                pp.line(run, BREAST, w + 1, smooth=False)
        if len(m) > 1:
            pp.line(m, BREAST, max(1, w - 1), dash=(2, 3), smooth=False)
        if bare:
            ink = [p for p in lat_out if p[1] >= G.LAT_OUTLINE_INK_TO_Y]
            soft = [p for p in lat_out if p[1] <= G.LAT_OUTLINE_INK_TO_Y + 4]
            pp.line(ink, BREAST, w)
            pp.line(soft, BREAST, max(1, w - 1), dash=(3, 3))
            ink = [p for p in med_out if p[1] >= G.MED_OUTLINE_INK_TO_Y]
            soft = [p for p in med_out if p[1] <= G.MED_OUTLINE_INK_TO_Y + 4]
            pp.line(ink, BREAST, w)
            pp.line(soft, BREAST, max(1, w - 1), dash=(3, 3))
        else:
            pp.line(lat_out, BREAST, max(1, w - 1), dash=(3, 3))
            pp.line(med_out, BREAST, max(1, w - 1), dash=(3, 3))
    for cx in (G.NIP_R[0] + 5, G.NIP_L[0] - 5):
        pp.line([(cx - 16, G.BREAST_TOP_Y), (cx + 16, G.BREAST_TOP_Y)], BREAST, 1, dash=(2, 2), smooth=False)
    pp.cross(G.LOW, 5, BREAST)
    pp.cross(G.LOW_L, 5, BREAST)
    if not bare:
        for side in ('her_right', 'her_left'):
            pp.ellipse(G.K5_CLOTHED[side]['nipple'], G.K5_CLOTHED['nipple_bump_wh'], K5, max(1, w - 1))
            balls = G.K5_Q3_ALT[side]['balls'] if q3alt else G.K5_CLOTHED[side]['balls']
            for bl in balls:
                pp.ellipse(bl, G.K5_CLOTHED['ball_bump_wh'], K5, max(1, w - 1))
        if logo:
            pp.rect(G.LOGO_BOX, LOGO, 1)
    else:
        for bl in G.K5_BARE['balls']:
            pp.ellipse(bl, (5, 5), K5, 1)
    for n in (G.NIP_R, G.NIP_L):
        pp.dot(n, max(1.5, 1.6 * pp.s), (255, 255, 255))
    if labels:
        f = sz
        if not bare:
            pp.label((560, 588), 'hem: straight across, top 14.5 px under the nipples', f, HEM, anchor='la')
            pp.label((800, 668), 'each breast closes up into the hem; skin gap 56 px', f, BREAST, anchor='ma')
            pp.label((930, 540), 'logo moves up (decided)', f, LOGO, anchor='la')
            pp.label((560, 640), 'tan 50 % line (soft fade by default)', f, TAN, anchor='la')
        else:
            pp.label((560, 598), 'where the shirt hem ends', f, HEM, anchor='la')
            pp.label((560, 640), 'tan 50 % line (soft fade by default)', f, TAN, anchor='la')
            pp.label((800, 668), 'round U, closed on the inner side', f, BREAST, anchor='ma')
            pp.label((560, 560), 'outer breast outline (ink fades out above)', f, BREAST, anchor='la')


def _hl_default_outline():
    """P3 bare front contour from the breast top (s 38) to below the fold."""
    up = G.HL_UPPER
    nip = [(G.V14_BARE_EDGE[y], float(y)) for y in range(int(G.HY - 7), int(G.HY + 8))]
    lo = [p for p in G.HL_LOWER]
    return up, nip, lo


def herleft_target(pp, bare, w=2, labels=False, sz=13, option=True):
    up, nip, lo = _hl_default_outline()
    if bare:
        pp.line(up, BREAST, w)
        pp.line(lo, BREAST, w + 1)
    else:
        pp.line(G.HL_SHIRT_UPPER, BREAST, w)
        k = G.HL_K5['clothed_knob']
        pp.ellipse((k['tip_x'] + 5, k['centre_y']), (10, k['height']), K5, max(1, w - 1))
        b = G.HL_K5['clothed_near_ball_bump']
        pp.ellipse(b['centre'], (b['w'], b['h']), K5, max(1, w - 1))
        pp.line(G.HL_SHIRT_BELOW_KNOB, BREAST, w, smooth=False)
        pp.line([p for p in lo if p[1] >= G.HL_HEM_BOT_Y0], BREAST, w + 1)
        pp.line(G.HL_HEM_TOP, HEM, w)
        pp.line(G.HL_HEM_BOT, HEM, w)
        pp.line(G.HL_HEM_FRONT_EDGE, HEM, w, smooth=False)
    pp.cross(G.HL_FOLD, 5, BREAST)
    pp.line(G.HL_CREASE, BREAST, max(1, w - 1))
    ribs = [p for p in G.HL_RIBS_P3 if p[1] <= 800]
    pp.line(ribs, BREAST, max(1, w - 1))
    pp.line(G.HL_TAN_LINE, TAN, max(1, w - 1), dash=(6, 4))
    if bare:
        pp.line(G.HL_HEM_BOT, HEM, max(1, w - 1), dash=(5, 4))
        bb = G.HL_K5['bare_near_ball']
        pp.ellipse(bb['centre'], (5, 5), K5, 1)
    pp.line([(G.APEX_X + 30, G.HY + G.TOP_DY), (G.APEX_X + 60, G.HY + G.TOP_DY)], BREAST, 1, dash=(2, 2),
            smooth=False)
    if option:
        # P1 (grey dashed): v14 lower pole and torso kept, fold on the v14 line
        p1 = [(G._smooth_v14(y), float(y)) for y in range(int(G.HY + 8), 801, 4)]
        pp.line(p1, OPT, max(1, w - 1), dash=(4, 3), halo=False)
        pp.line(G.HL_CREASE_P1, OPT, max(1, w - 1), dash=(4, 3), halo=False)
        # P2 (grey dotted): the default bust shape 12 px forward on the v14 torso
        sh = G.HL_P2_SHIFT
        b2 = [(x - sh, y) for (x, y) in up] + [(x - sh, y) for (x, y) in nip] + [(x - sh, y) for (x, y) in lo]
        pp.line(b2, OPT2, max(1, w - 1), dash=(1.5, 2.5), halo=False)
    pp.dot(G.NIP_HL, max(1.5, 1.6 * pp.s), (255, 255, 255))
    if labels:
        f = sz
        pp.label((700, 690), 'lower half rounds back to the fold', f, BREAST, anchor='la')
        pp.label((745, 632), 'hem tucked under the tip', f, HEM, anchor='la')
        pp.label((690, 515), 'top near the nipple a little fuller', f, BREAST, anchor='la')
        pp.label((690, 760), 'default P3: stomach line 14 px further back', f, BREAST, anchor='la')
        if option:
            pp.label((598, 812), 'grey dashed = P1 (stomach left as now)', f, OPT, bg=(255, 255, 255), anchor='la')
            pp.label((598, 830), 'teal dotted = P2 (bust 12 px forward)', f, OPT2, bg=(255, 255, 255), anchor='la')


def crop_scaled(view, box, s, fade=0.0):
    im = Image.open(SRC[view]).convert('RGB').crop(box)
    if s != 1:
        im = im.resize((int(round(im.width * s)), int(round(im.height * s))), Image.LANCZOS)
    if fade > 0:
        im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), fade)
    return im
