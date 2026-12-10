#!/usr/bin/env python3
"""Census tiles with base-pixel rulers.
python3 tile.py IMAGE OUTDIR PREFIX [--scale 2] [--box x0 y0 x1 y1 name]...
Without --box: auto grid of ~260x340 tiles along the figure (below y 440).
"""
import argparse, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BG = np.array([202, 202, 203])


def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def ruled(img, x0, y0, x1, y1, s, title=""):
    crop = img.crop((x0, y0, x1, y1)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
    M = 34
    W, H = crop.size
    out = Image.new("RGB", (W + M, H + M + 18), "white")
    out.paste(crop, (M, M + 18))
    d = ImageDraw.Draw(out)
    f = font(11)
    d.text((2, 2), title, fill=(0, 0, 0), font=font(13))
    for x in range((x0 // 10) * 10, x1 + 1, 10):
        if x < x0:
            continue
        px = M + (x - x0) * s
        L = 10 if x % 50 == 0 else 4
        d.line([(px, M + 18 - L), (px, M + 18)], fill=(0, 0, 0))
        if x % 50 == 0:
            d.text((px + 1, 18), str(x), fill=(200, 0, 0), font=f)
    for y in range((y0 // 10) * 10, y1 + 1, 10):
        if y < y0:
            continue
        py = M + 18 + (y - y0) * s
        L = 10 if y % 50 == 0 else 4
        d.line([(M - L, py), (M, py)], fill=(0, 0, 0))
        if y % 50 == 0:
            d.text((0, py + 1), str(y), fill=(200, 0, 0), font=f)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("outdir")
    ap.add_argument("prefix")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--box", nargs=5, action="append")
    a = ap.parse_args()
    img = Image.open(a.image).convert("RGB")
    A = np.array(img).astype(int)
    os.makedirs(a.outdir, exist_ok=True)
    if a.box:
        for b in a.box:
            x0, y0, x1, y1 = map(int, b[:4])
            r = ruled(img, x0, y0, x1, y1, a.scale, f"{a.prefix} {b[4]} x{x0}-{x1} y{y0}-{y1} @{a.scale}x")
            r.save(os.path.join(a.outdir, f"{a.prefix}_{b[4]}.png"))
        return
    m = np.abs(A - BG).max(2) > 10
    n = 0
    for y0 in [440, 720, 1000, 1280, 1560, 1840, 2100]:
        y1 = y0 + 340
        xs = np.where(m[y0:y1].any(0))[0]
        if not len(xs):
            continue
        lo, hi = xs.min() - 12, xs.max() + 12
        w = hi - lo
        k = 1 if w <= 268 else math.ceil((w - 260) / 200) + 1
        if k == 1:
            starts = [int((lo + hi) / 2 - 130)]
        else:
            starts = [int(lo + i * (w - 260) / (k - 1)) for i in range(k)]
        for c, x0 in enumerate(starts):
            x1 = x0 + 260
            r = ruled(img, x0, y0, x1, y1, a.scale, f"{a.prefix} r{y0} c{c} x{x0}-{x1} y{y0}-{y1} @{a.scale}x")
            r.save(os.path.join(a.outdir, f"{a.prefix}_y{y0}_c{c}_x{x0}.png"))
            n += 1
    print("tiles", n)


if __name__ == "__main__":
    main()
