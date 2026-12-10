#!/usr/bin/env python3
"""lk.py OUT.png --s 4 --img label=path ... box [box ...]  -> rows per box, columns per image (nearest upscale)."""
import sys, argparse
from PIL import Image, ImageDraw
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
F = SCR + "/fix16/outline/front"
PRE = {"b14": SCR + "/fix14/front/bare_v14.png", "c14": SCR + "/fix14/front/clothed_v14.png",
       "b16": F + "/bare_v16outline.png", "c16": F + "/clothed_v16outline.png",
       "b17": F + "/r1/out/bare.png", "c17": F + "/r1/out/clothed.png"}
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("boxes", nargs="+")
ap.add_argument("--s", type=float, default=4)
ap.add_argument("--img", action="append", default=[])
ap.add_argument("--grid", type=int, default=0)
a = ap.parse_args()
imgs = []
for spec in (a.img or ["b14", "b16"]):
    if "=" in spec:
        lab, p = spec.split("=", 1)
    else:
        lab, p = spec, PRE[spec]
    imgs.append((lab, Image.open(p).convert("RGB")))
rows = []
for b in a.boxes:
    x0, y0, x1, y1 = [int(v) for v in b.split(",")]
    tiles = []
    for lab, im in imgs:
        t = im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * a.s), int((y1 - y0) * a.s)), Image.NEAREST)
        d = ImageDraw.Draw(t)
        if a.grid:
            for gx in range((x0 // a.grid + 1) * a.grid, x1, a.grid):
                X = int((gx - x0) * a.s); d.line([(X, 0), (X, 6)], fill=(255, 0, 255))
                d.text((X + 1, 6), str(gx), fill=(255, 0, 255))
            for gy in range((y0 // a.grid + 1) * a.grid, y1, a.grid):
                Y = int((gy - y0) * a.s); d.line([(0, Y), (6, Y)], fill=(255, 0, 255))
                d.text((7, Y - 5), str(gy), fill=(255, 0, 255))
        d.text((4, 2), f"{lab} {x0},{y0}", fill=(255, 0, 0))
        tiles.append(t)
    w = sum(t.width for t in tiles) + 6 * len(tiles); h = max(t.height for t in tiles)
    row = Image.new("RGB", (w, h), (255, 255, 255)); x = 0
    for t in tiles:
        row.paste(t, (x, 0)); x += t.width + 6
    rows.append(row)
W = max(r.width for r in rows); H = sum(r.height for r in rows) + 6 * len(rows)
out = Image.new("RGB", (W, H), (255, 255, 255)); y = 0
for r in rows:
    out.paste(r, (0, y)); y += r.height + 6
out.save(a.out); print(out.size)
