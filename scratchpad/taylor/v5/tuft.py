"""Replace the pubic tuft with fine wavy strands (front view).
python v5/tuft.py src dst ywfile xc W H [seed] [rmbox x0,y0,x1,y1]"""
import sys, numpy as np, cv2, math, random
from PIL import Image, ImageDraw
src, dst, ywf = sys.argv[1], sys.argv[2], sys.argv[3]
xc, W, H = float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
seed = int(sys.argv[7]) if len(sys.argv) > 7 else 3
rb = list(map(int, sys.argv[8].split(','))) if len(sys.argv) > 8 else None
rnd = random.Random(seed)
im = np.asarray(Image.open(src).convert('RGB')).copy()
f = im.astype(np.float32); lum = (f * [0.3, 0.59, 0.11]).sum(-1)
X, YW = np.load(ywf)
yw = lambda x: float(np.interp(x, X, YW))
# 1. remove old tuft inside rmbox: pixels above the waistband that are not plain tan skin
if rb:
    x0, y0, x1, y1 = rb
    m = np.zeros(lum.shape, np.uint8)
    for x in range(x0, x1):
        for y in range(y0, min(y1, int(yw(x)) - 1)):
            r, g, b = f[y, x]
            tan = (r - b > 60) and (g / max(r, 1) < 0.745) and lum[y, x] > 120
            if not tan: m[y, x] = 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    # keep the waistband ink line out of the mask
    for x in range(x0, x1):
        m[int(yw(x)) - 1:, x] = 0
    # smooth fill from surrounding tan skin (normalized convolution), no ink/strand colours
    keep = (m == 0)
    for x in range(x0 - 30, x1 + 30):
        keep[int(yw(x)) - 1:, x] = False          # do not sample the waistband/denim
    ff = f.copy(); w = keep.astype(np.float32)
    acc = cv2.GaussianBlur(ff * w[..., None], (0, 0), 7); ww = cv2.GaussianBlur(w, (0, 0), 7)
    fill = acc / np.maximum(ww[..., None], 1e-4)
    mm = (m > 0)
    im[mm] = np.clip(fill[mm], 0, 255).astype(np.uint8)
    Image.fromarray(m).save(dst + '.rmmask.png')
# 2. draw strands at 4x
S = 4
bx0, by0 = int(xc - W), int(min(yw(xc - W / 2), yw(xc + W / 2), yw(xc)) - H - 20)
bw, bh = int(2 * W), int(H + 60)
layer = Image.new('RGBA', (bw * S, bh * S), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
EDGE = (186, 156, 118, 255); CORE = (228, 208, 170, 255); DARK = (176, 146, 112, 255)
def stroke(pts, w0, col, wscale=1.0):
    pts = np.array(pts); n = len(pts)
    tang = np.gradient(pts, axis=0); tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9
    nor = np.stack([-tang[:, 1], tang[:, 0]], 1)
    t = np.linspace(0, 1, n); w = (w0 * (1 - t) ** 0.85 + 0.25) * wscale
    L = pts + nor * w[:, None] / 2; R = pts - nor * w[:, None] / 2
    poly = [tuple(p * S) for p in np.vstack([L, R[::-1]])]
    d.polygon(poly, fill=col)
N = 24
strands = []
for i in range(N):
    u = (i + 0.5) / N + rnd.uniform(-0.012, 0.012)
    c = 2 * u - 1
    xr = xc + c * W * 0.42
    yr = yw(xr) + 2.5
    ang = math.radians(c * 62 + rnd.uniform(-7, 7))
    L = H * (1 - 0.6 * abs(c) ** 1.25) * rnd.uniform(0.72, 1.05)
    k = rnd.choice([1, 1.5, 2, 2.5, 3]); A = rnd.uniform(1.6, 3.4); ph = rnd.uniform(0, 2 * math.pi)
    dirv = np.array([math.sin(ang), -math.cos(ang)]); nv = np.array([-dirv[1], dirv[0]])
    ts = np.linspace(0, 1, 40)
    curl = rnd.uniform(-0.25, 0.25) * L  # slight overall bend
    pts = [(xr - bx0, yr - by0) + dirv * L * t + nv * (A * math.sin(math.pi * k * t + ph) * t ** 0.8 + curl * t * t) for t in ts]
    w0 = rnd.uniform(3.0, 4.0) * (1 - 0.25 * abs(c))
    strands.append((pts, w0, rnd.random() < 0.3, dirv, nv, L))
# draw darker/edge pass first then cores, back to front (outer first)
order = sorted(range(N), key=lambda i: -abs(i - N / 2))
for i in order:
    pts, w0, fork, dirv, nv, L = strands[i]
    stroke(pts, w0 + 1.1, EDGE)
    stroke(pts, w0 * 0.55, CORE)
    if fork:
        j = rnd.randint(16, 26); p0 = np.array(pts[j]); a = rnd.choice([-1, 1]) * rnd.uniform(0.3, 0.55)
        dv = dirv * math.cos(a) + nv * math.sin(a)
        bp = [p0 + dv * L * 0.32 * t + nv * 1.2 * math.sin(math.pi * t) for t in np.linspace(0, 1, 16)]
        stroke(bp, w0 * 0.55 + 0.6, EDGE); stroke(bp, w0 * 0.3, CORE)
lay = layer.resize((bw, bh), Image.LANCZOS)
la = np.asarray(lay).astype(np.float32)
a = la[..., 3:] / 255.0
# clip below the waistband ink: only keep strand pixels above yw(x) - 0.5
for xx in range(bw):
    cut = int(round(yw(bx0 + xx) - by0))
    a[max(cut, 0):, xx] = 0
reg = im[by0:by0 + bh, bx0:bx0 + bw].astype(np.float32)
reg = reg * (1 - a) + la[..., :3] * a
im[by0:by0 + bh, bx0:bx0 + bw] = np.clip(reg, 0, 255).astype(np.uint8)
Image.fromarray(im).save(dst)
