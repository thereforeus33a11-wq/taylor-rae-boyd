"""light sparse freckle dusting on the tops of the shoulders (front view).
One deterministic dot field in canvas coordinates; rendered into an image only where that image shows skin,
full strength on pale (covered) skin and about half strength on tan skin. The same field goes into the clothed
image, where the shirt hides it.
usage: freckles.py bare_in clothed_in bare_out clothed_out [dots.json]
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image

DOT = np.array((118, 80, 64), np.float32)   # warm dark grey-brown


def zones(B):
    H, W = B.shape[:2]
    Y, X = np.mgrid[:H, :W]
    L = B.mean(2)
    ink = L < 90
    zl = (X >= 655) & (X <= 738) & (Y >= 440) & (Y <= 530)
    zr = (X >= 972) & (X <= 1078) & (Y >= 440) & (Y <= 530)
    out = []
    for z in (zl, zr):
        k = (ink & z).astype(np.uint8)
        d = cv2.distanceTransform((1 - k).astype(np.uint8), cv2.DIST_L2, 5)
        out.append((z, d))
    return out


def skin_masks(B):
    R, G, Bc = B[..., 0], B[..., 1], B[..., 2]
    gr = G / np.maximum(R, 1)
    skin = (R > 150) & (R - Bc > 28) & (gr < 0.92) & (gr > 0.5)
    pale = skin & (gr > 0.78) & (R > 215)
    return skin, pale


def make_dots(B, seed=8813):
    rng = np.random.default_rng(seed)
    skin, pale = skin_masks(B)
    L = B.mean(2)
    # stay clear of lines and the rim band
    nearline = cv2.dilate((L < 150).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    H, W = B.shape[:2]
    # low-frequency clumping field
    noise = cv2.GaussianBlur(rng.random((H // 8 + 1, W // 8 + 1)).astype(np.float32), (0, 0), 1.6)
    noise = (noise - noise.min()) / (noise.max() - noise.min() + 1e-6)
    noise = cv2.resize(noise, (W, H), interpolation=cv2.INTER_CUBIC)
    dots = []
    Lb = (L > 100).astype(np.uint8)
    for (z, d), seed_pt in zip(zones(B), [(720, 495), (1010, 490)]):
        # body side of the outline only (flood from inside the shoulder, stopped by the ink line)
        n, lab = cv2.connectedComponents(Lb, connectivity=4)
        body = lab == lab[seed_pt[1], seed_pt[0]]
        cand = z & pale & body & ~nearline & (d >= 6) & (d <= 32)
        ys, xs = np.nonzero(cand)
        w = np.interp(d[ys, xs], [6, 9, 18, 32], [0.4, 1.0, 1.0, 0.0]) * (0.25 + 0.75 * noise[ys, xs])
        w = w / w.sum()
        order = rng.choice(len(ys), size=int(min((w > 0).sum(), 4000)), replace=False, p=w)
        placed = []
        target = int(rng.integers(13, 17))
        for i in order:
            y, x = ys[i], xs[i]
            if any((x - px) ** 2 + (y - py) ** 2 < 7.5 ** 2 for px, py in placed):
                continue
            placed.append((x, y))
            if len(placed) >= target:
                break
        for x, y in placed:
            dots.append(dict(x=float(x + rng.uniform(-0.5, 0.5)), y=float(y + rng.uniform(-0.5, 0.5)),
                             r=float(rng.uniform(0.5, 1.15)), asp=float(rng.uniform(0.72, 1.0)), ang=float(rng.uniform(0, np.pi)),
                             a=float(rng.uniform(0.45, 0.8)), dc=[float(v) for v in rng.normal(0, 6, 3)]))
    return dots


def render(B, dots):
    out = B.copy()
    skin, pale = skin_masks(B)
    ss = 6
    for d in dots:
        x0, y0 = int(np.floor(d['x'] - 3)), int(np.floor(d['y'] - 3))
        xs = x0 + (np.arange(7 * ss) + 0.5) / ss; ys = y0 + (np.arange(7 * ss) + 0.5) / ss
        Xs, Ys = np.meshgrid(xs, ys)
        u = Xs - d['x']; v = Ys - d['y']
        c, s = np.cos(d['ang']), np.sin(d['ang'])
        uu = (u * c + v * s) / d['r']; vv = (-u * s + v * c) / (d['r'] * d['asp'])
        cov = np.clip(1.6 - 1.6 * np.sqrt(uu ** 2 + vv ** 2) + 0.5, 0, 1)
        a = cov.reshape(7, ss, 7, ss).mean((1, 3)) * d['a']
        sub_s = skin[y0:y0 + 7, x0:x0 + 7]; sub_p = pale[y0:y0 + 7, x0:x0 + 7]
        k = np.where(sub_p, 1.0, np.where(sub_s, 0.5, 0.0))
        a = (a * k)[..., None]
        col = DOT + np.array(d['dc'], np.float32)
        out[y0:y0 + 7, x0:x0 + 7] = out[y0:y0 + 7, x0:x0 + 7] * (1 - a) + col * a
    return out


if __name__ == '__main__':
    B = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
    C = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32)
    dots = make_dots(B)
    print(len(dots), 'dots')
    Image.fromarray(np.clip(render(B, dots), 0, 255).astype(np.uint8)).save(sys.argv[3])
    Image.fromarray(np.clip(render(C, dots), 0, 255).astype(np.uint8)).save(sys.argv[4])
    if len(sys.argv) > 5:
        json.dump(dots, open(sys.argv[5], 'w'), indent=0)
