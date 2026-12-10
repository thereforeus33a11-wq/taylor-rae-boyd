"""Repaint Taylor's shorts tan lines as one even pale cel band hugging every edge of the shorts.

python tanband.py src dst cfg.json [overlay.png]

cfg = {"roi": [[x,y],...],            skin inside this polygon may be repainted (keeps arms/hands out)
       "garment": [[x,y],...],        polygon that holds the shorts (denim + cuffs); rim light outside it is ignored
       "T": 18,                       band thickness in px, measured from the outside of the shorts' ink outline
       "T_regions": [{"poly":[[x,y],...], "T":14}, ...]   optional local thickness overrides
       "hair_box": [x0,y0,x1,y1],     pubic tuft area: cream hair pixels there are kept as they are
       "soft": 1.0,                   antialiased band edge width
       "reach": 70}                   how far to look away from the shorts for tan to refill old pale areas

Reference (user's originals, e.g. the sitting page 58a6821a and the crotch close-up 34f934ad): the untanned
skin is a crisp pale band of the same width along the waistband and along both leg openings (inner
thighs from the crotch, under the cuffs, round to the outer hips). Pale tone follows the local tan's
cel shading: tan lit (228,162,138) -> (243,204,172); tan shade (188,116,90) -> (210,168,136).
"""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw

src, dst, cfgp = sys.argv[1:4]
ovp = sys.argv[4] if len(sys.argv) > 4 else None
cfg = json.load(open(cfgp))
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = a.shape[:2]
R, G, B = a[..., 0], a[..., 1], a[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
gr = G / np.maximum(R, 1)
br = B / np.maximum(R, 1)


def poly_mask(pts):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=1)
    return np.asarray(m).astype(bool)


roi = poly_mask(cfg['roi'])
gpoly = poly_mask(cfg['garment'])
ink = Y < 70
skin = (R - B > 30) & (R > 110) & (Y > 70) & (gr < 0.88)
denim = (B > R + 12) & (B >= G) & (Y > 55)
garment = denim & gpoly
garment = cv2.morphologyEx(garment.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
near = cv2.dilate(garment.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))).astype(bool)
gfull = garment | (ink & near)
gfull = cv2.dilate(gfull.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~(skin & ~(ink & near))
gfull |= garment
cl = cfg.get('close', 0)
if cl:   # round off notches (cuff tips) so the band follows the leg opening, not every fold
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (cl, cl))
    gfull = cv2.morphologyEx(gfull.astype(np.uint8), cv2.MORPH_CLOSE, k).astype(bool) | gfull
D = cv2.distanceTransform((~gfull).astype(np.uint8), cv2.DIST_L2, 5)
D = cv2.GaussianBlur(D, (0, 0), cfg.get('dblur', 1.5))

hair = np.zeros((H, W), bool)
if cfg.get('hair_box'):
    x0, y0, x1, y1 = cfg['hair_box']
    hb = np.zeros((H, W), bool); hb[y0:y1, x0:x1] = True
    core = hb & (gr > 0.88) & (R > 190)
    hair = cv2.dilate(core.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & hb & ~(denim | ink)

T = np.full((H, W), float(cfg.get('T', 18)), np.float32)
for r in cfg.get('T_regions', []):
    T[poly_mask(r['poly'])] = r['T']
soft = cfg.get('soft', 1.0)
work = roi & skin & ~hair
cov = np.clip((T - D) / soft + 0.5, 0, 1)
# leg openings: the tan line follows a smooth line along the opening (cuff flaps fold over it), not every fold
for ln in cfg.get('lines', []):
    reg = poly_mask(ln['region'])
    pts = [tuple(p) for p in ln['pts']]
    lm = Image.new('L', (W, H), 0)
    ImageDraw.Draw(lm).line(pts, fill=1, width=1)
    Dl = cv2.distanceTransform((np.asarray(lm) == 0).astype(np.uint8), cv2.DIST_L2, 5)
    below = poly_mask(pts + [(pts[-1][0], H), (pts[0][0], H)])
    cl_ = np.where(below, np.clip((ln.get('T', T.max()) - Dl) / soft + 0.5, 0, 1), 1.0)
    cov[reg] = cl_[reg]
cov *= work

# 1) tan image: every pale pixel in the roi (old bands, wedges) gets the tan found by walking away from the shorts
pale = work & (gr > 0.765) & (R > 190)
pale = cv2.dilate(pale.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & work
pg = cfg.get('pale_grow', 0)              # also refill light AA pixels next to old pale areas (front: rim edge)
if pg:
    pale |= cv2.dilate(pale.astype(np.uint8), np.ones((pg, pg), np.uint8)).astype(bool) & work & (gr > 0.69) & (R > 200)
Ds = cv2.GaussianBlur(D, (0, 0), 3)
gx = cv2.Sobel(Ds, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Ds, cv2.CV_32F, 0, 1, ksize=3)
n = np.maximum(np.hypot(gx, gy), 1e-4); gx /= n; gy /= n
for wr in cfg.get('walk_regions', []):     # fixed walking direction (e.g. straight up above the waistband)
    m = poly_mask(wr['poly']); d = np.array(wr['dir'], float); d /= np.hypot(*d)
    gx[m], gy[m] = d[0], d[1]
src_ok = skin & ~pale & ~hair & ~ink & (gr <= 0.765)
tanimg = a.copy()
ys, xs = np.nonzero(pale)
reach = cfg.get('reach', 70)
miss = 0
_, lab = cv2.distanceTransformWithLabels((~(src_ok & roi)).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
sy, sx = np.nonzero(src_ok & roi)                 # row-major order = label order (1-based)
for yv, xv in zip(ys, xs):
    dx, dy = gx[yv, xv], gy[yv, xv]
    got = None
    for k in range(1, reach):
        qx, qy = int(round(xv + dx * k)), int(round(yv + dy * k))
        if not (0 <= qx < W and 0 <= qy < H):
            break
        if src_ok[qy, qx]:
            got = a[qy, qx]; break
    if got is None:                             # fall back to the nearest tan pixel
        miss += 1; l = lab[yv, xv] - 1
        got = a[sy[l], sx[l]]
    tanimg[yv, xv] = got
# light clean-up of the propagated strokes, only on refilled pixels
med = cv2.medianBlur(np.clip(tanimg, 0, 255).astype(np.uint8), 5).astype(np.float32)
tanimg[pale] = med[pale]
if cfg.get('refill') == 'inpaint':          # smooth refill of old pale areas outside the new band
    hole = (pale & (cov <= 0.02)).astype(np.uint8)
    ip = cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8)[..., ::-1], cv2.dilate(hole, np.ones((3, 3), np.uint8)) & pale.astype(np.uint8) | hole, 6, cv2.INPAINT_TELEA)[..., ::-1].astype(np.float32)
    tanimg[hole.astype(bool)] = ip[hole.astype(bool)]

# 2) pale band colour from the tan's own cel value (keeps the shading steps)
PLIT, PDARK = np.array([243, 204, 172], np.float32), np.array([210, 168, 136], np.float32)
YL, YS = 0.3 * 228 + 0.59 * 162 + 0.11 * 138, 0.3 * 188 + 0.59 * 116 + 0.11 * 90
tb = tanimg
if cfg.get('band_sigma'):                 # smooth local tan for the band (no per-column streaks from the walk)
    sg = cfg['band_sigma']; base = (src_ok & roi).astype(np.float32)
    wgt = cv2.GaussianBlur(base, (0, 0), sg)
    tb = np.stack([cv2.GaussianBlur(a[..., c] * base, (0, 0), sg) for c in range(3)], -1) / np.maximum(wgt[..., None], 1e-3)
    tb = np.where(wgt[..., None] > 0.02, tb, tanimg)
Yt = 0.3 * tb[..., 0] + 0.59 * tb[..., 1] + 0.11 * tb[..., 2]
s = np.clip((Yt - YS) / (YL - YS), -2.5, 1.3)[..., None]
band = np.clip(PDARK + (PLIT - PDARK) * s, 0, 255)

out = a.copy()
c = cov[..., None]
re = (pale | (cov > 0)) & work
out[re] = (tanimg * (1 - c) + band * c)[re]
print('band px', int((cov > 0.5).sum()), 'refilled', int(re.sum()), 'missed', miss)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
if ovp:
    o = a.copy()
    o[gfull] = 0.5 * o[gfull] + 0.5 * np.array([0, 0, 255])
    o[cov > 0.5] = 0.4 * o[cov > 0.5] + 0.6 * np.array([0, 255, 0])
    o[hair] = [255, 0, 255]
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(ovp)
