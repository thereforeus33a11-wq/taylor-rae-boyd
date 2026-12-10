#!/usr/bin/env python3
"""crops4x.py: nearest-neighbour 4x before | after crop (for checking crispness by eye), or exact image compare.

  python3 crops4x.py --base B.png --result R.png --out OUT.png --box X0 Y0 X1 Y1 [--scale 4]
  python3 crops4x.py --compare A.png B.png      # prints the number of differing pixels; exit 1 if any
"""
import argparse
import sys

import numpy as np
from PIL import Image, ImageDraw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--result")
    ap.add_argument("--out")
    ap.add_argument("--box", nargs=4, type=int)
    ap.add_argument("--scale", type=int, default=4)
    ap.add_argument("--compare", nargs=2)
    a = ap.parse_args()
    if a.compare:
        x = np.asarray(Image.open(a.compare[0]).convert("RGB")).astype(int)
        y = np.asarray(Image.open(a.compare[1]).convert("RGB")).astype(int)
        n = int((np.abs(x - y).max(-1) > 0).sum())
        print(f"compare: {n} pixels differ")
        sys.exit(1 if n else 0)
    b = Image.open(a.base).convert("RGB")
    r = Image.open(a.result).convert("RGB")
    x0, y0, x1, y1 = a.box
    s = a.scale
    size = ((x1 - x0) * s, (y1 - y0) * s)
    B = b.crop((x0, y0, x1, y1)).resize(size, Image.NEAREST)
    R = r.crop((x0, y0, x1, y1)).resize(size, Image.NEAREST)
    gap, lab = 8, 18
    im = Image.new("RGB", (size[0] * 2 + gap, size[1] + lab), "white")
    im.paste(B, (0, lab))
    im.paste(R, (size[0] + gap, lab))
    d = ImageDraw.Draw(im)
    d.text((4, 3), f"v14 {a.box}", fill=(0, 0, 0))
    d.text((size[0] + gap + 4, 3), "re-inked", fill=(0, 0, 0))
    im.save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
