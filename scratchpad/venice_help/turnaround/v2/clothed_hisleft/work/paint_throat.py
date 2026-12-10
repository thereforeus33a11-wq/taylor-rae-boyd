"""Hand-repaint the small throat patch between the new jaw and the source choker/strand:
one clean throat contour with a subtle Adam's apple bump. No image model.
Coordinates in the 680 head-crop space (full res = +500, +40).
usage: python3 paint_throat.py IN_FULL.png OUT_FULL.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/clothed_hisleft.png'
inp, outp = sys.argv[1], sys.argv[2]
OX, OY = 500, 40
full = Image.open(inp).convert('RGB')
crop = np.asarray(full.crop((OX, OY, OX + 680, OY + 680)), np.float32)
src = np.asarray(Image.open(SRC).convert('RGB').crop((OX, OY, OX + 680, OY + 680)), np.float32)

# work window (680 coords)
X0, Y0, X1, Y1 = 264, 444, 314, 484
SS = 8
w, h = (X1 - X0) * SS, (Y1 - Y0) * SS
def P(pts): return [((x - X0) * SS, (y - Y0) * SS) for x, y in pts]

ctrl = [(270.0, 453.2), (272.5, 452.3), (275.5, 452.9), (278.6, 454.9), (281.2, 457.7), (283.3, 460.6),
        (284.9, 463.3), (285.7, 465.8), (286.1, 468.0), (287.2, 470.0), (289.5, 471.9), (293.0, 473.8),
        (296.5, 475.6), (299.2, 476.9)]
def catmull(pts, n=6):
    pts = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = [np.array(q, float) for q in pts[i - 1:i + 3]]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(pts[-2]); return out
contour = catmull(ctrl)
skin_poly = contour + [(305.6, 477.4), (305.6, 451.0), (272, 451.0)]
region = [(272, 451.0), (305.6, 451.0), (305.6, 477.4), (299.4, 477.4), (272, 477.4)]

def mask(poly, blur=0.0):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon(P(poly), fill=255)
    m = m.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
    if blur: m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m, np.float32)[..., None] / 255.0

win = crop[Y0:Y1, X0:X1].copy()
gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
skin_poly = contour + [(299.5, 477.6), (307.0, 477.6), (307.0, 466.0), (306.0, 451.0), (272, 451.0)]
bg_poly = contour + [(299.5, 477.6), (272.5, 477.6)]
def bmask(poly):
    m = Image.new('L', (X1 - X0, Y1 - Y0), 0); ImageDraw.Draw(m).polygon([(x - X0, y - Y0) for x, y in poly], fill=255)
    return np.asarray(m) > 0
D = bmask(skin_poly)            # pixels to rebuild as skin
B = bmask(bg_poly) & ~D         # background side of the new contour
luma = win.mean(2)
K = ~D & ~B & (luma > 95)       # known skin around the patch (excludes choker, lines, background)
# background side: plain background tone with faint grain
bg_mean = crop[462:476, 258:268].reshape(-1, 3).mean(0)
rng = np.random.default_rng(7)
win[B] = bg_mean + rng.normal(0, 1.2, (B.sum(), 1))
# skin side: harmonic fill from the surrounding skin only (no flux across the contour or the choker)
u = win.copy(); u[D] = win[K].mean(0)
W = (D | K).astype(np.float32)
for _ in range(1500):
    acc = np.zeros_like(u); cnt = np.zeros(u.shape[:2], np.float32)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        acc += np.roll(np.roll(u * W[..., None], dy, 0), dx, 1)
        cnt += np.roll(np.roll(W, dy, 0), dx, 1)
    nu = acc / np.maximum(cnt, 1e-6)[..., None]
    u[D] = nu[D]
win[D] = u[D]
# Adam's apple: soft light on the bump, soft shade under it (skin side only)
Df = D[..., None].astype(np.float32)
hl = np.exp(-(((gx - 289.4) / 2.0) ** 2 + ((gy - 466.4) / 2.7) ** 2))[..., None]
sh = np.exp(-(((gx - 292.2) / 2.8) ** 2 + ((gy - 470.8) / 1.3) ** 2))[..., None]
win = win * (1 + 0.15 * hl * Df) * (1 - 0.12 * sh * Df)
# soften the patch border by 0.6 px against the untouched pixels
reg = Image.fromarray(((D | B) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
m_reg = np.asarray(reg, np.float32)[..., None] / 255.0
win = win * m_reg + crop[Y0:Y1, X0:X1] * (1 - m_reg)

# contour line on top (dark maroon, like the jaw line), thinner toward the choker
line = Image.new('L', (w, h), 0); d = ImageDraw.Draw(line)
pts = P(contour)
for i in range(len(pts) - 1):
    wd = int(round(SS * (2.8 if pts[i][1] < (470 - Y0) * SS else 2.2)))
    d.line([pts[i], pts[i + 1]], fill=255, width=wd)
    d.ellipse([pts[i][0] - wd / 2, pts[i][1] - wd / 2, pts[i][0] + wd / 2, pts[i][1] + wd / 2], fill=255)
lm = np.asarray(line.resize((X1 - X0, Y1 - Y0), Image.LANCZOS), np.float32)[..., None] / 255.0
lc = np.array([0x33, 0x08, 0x08], np.float32)
win = lc * lm + win * (1 - lm)

out = crop.copy(); out[Y0:Y1, X0:X1] = win
res = full.copy(); res.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (OX, OY))
res.save(outp)
print('ok', outp, 'bg', bg_mean.round(), 'skin px', int(D.sum()), 'known', int(K.sum()))
