"""Paint the pale tan band directly under each folded cuff, keeping shading, lines and freckles."""
import sys, numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert("RGB")).astype(np.float32)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
lum = im.mean(2)
skin = (R > 150) & (R > B + 45) & (G > 90)
dark = im.max(2) < 90
target = np.array([233, 201, 176.])

out = im.copy()
for xa, xb, outer_left in [(585, 840, True), (862, 1120, False)]:
    xs, ys = [], []
    for x in range(xa, xb):
        for y in range(1300, 1450):
            if skin[y, x] and dark[max(0, y - 9):y, x].any() and not skin[y - 14:y - 1, x].any():
                xs.append(x); ys.append(y); break
    xs, ys = np.array(xs), np.array(ys)
    coef = np.polyfit(xs, ys, 2)
    keep = np.abs(np.polyval(coef, xs) - ys) < 4
    coef = np.polyfit(xs[keep], ys[keep], 2)
    print("leg", xa, xb, "cols", len(xs), "kept", keep.sum(), "y range", ys[keep].min(), ys[keep].max())
    lo, hi = xs[keep].min(), xs[keep].max()
    # midtone of the thigh just below where the band will sit
    yc = int(np.polyval(coef, (lo + hi) / 2))
    reg = (slice(yc + 40, yc + 90), slice(lo + 20, hi - 20))
    mid = np.median(im[reg][skin[reg]], 0); midl = mid.mean()
    print("  mid", mid.round(), "offset", (target - mid).round())
    for x in range(lo - 4, hi + 5):
        t = (x - lo) / max(1, hi - lo)          # 0 at image-left edge of this leg
        t_outer = 1 - t if outer_left else t     # 1 at the outer thigh
        h = 8 + 22 * t_outer                    # band height: 30 px outer -> 8 px inner
        y0f = float(np.polyval(coef, x)); y0 = int(round(y0f))
        for y in range(y0 - 3, int(y0 + h) + 3):
            if not skin[y, x]:
                continue
            edge = np.clip((y0f + h) - y + 0.5, 0, 1)   # ~1 px soft lower edge
            d = midl - lum[y, x]                         # darker than midtone -> freckle or line
            w = np.clip(1 - d / 45, 0.25, 1)
            out[y, x] = im[y, x] + (target - mid) * edge * w

Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((560, 1290, 1140, 1520)).resize((1160, 460), Image.LANCZOS).save(dst.replace(".png", "_cuffs.png"))
