#!/usr/bin/env python3
"""r1crops.py OUTDIR name=x0,y0,x1,y1[@s] ... [--state DIR/STAGE] [--kinds bare,clothed] [--s 4]
v14 | current for each kind side by side, nearest upscale."""
import sys, argparse, os
import numpy as np
from PIL import Image, ImageDraw
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("boxes", nargs="+")
ap.add_argument("--cur", default=None, help="prefix: PREFIX_{k}.png")
ap.add_argument("--kinds", default="bare,clothed"); ap.add_argument("--s", type=float, default=4)
ap.add_argument("--nov14", action="store_true")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
kinds = a.kinds.split(",")
cur = a.cur or (os.environ.get("BACK_STATE", SCR + "/fix16/outline/back/work/state_r1") + "/clean")
ims = {}
for k in kinds:
    ims[(k, "v14")] = Image.open(f"{SCR}/fix14/back/{k}_v14.png").convert("RGB")
    ims[(k, "new")] = Image.open(f"{cur}_{k}.png").convert("RGB")
for spec in a.boxes:
    name, b = spec.split("=")
    s = a.s
    if "@" in b:
        b, s = b.split("@"); s = float(s)
    x0, y0, x1, y1 = [int(v) for v in b.split(",")]
    tiles = []
    for k in kinds:
        for v in (("new",) if a.nov14 else ("v14", "new")):
            t = ims[(k, v)].crop((x0, y0, x1, y1)).resize((int((x1 - x0) * s), int((y1 - y0) * s)), Image.NEAREST)
            d = ImageDraw.Draw(t); d.text((3, 2), f"{k[0]} {v} {x0},{y0}", fill=(255, 0, 0))
            tiles.append(t)
    w = sum(t.width for t in tiles) + 4 * len(tiles); h = max(t.height for t in tiles)
    row = Image.new("RGB", (w, h), (255, 255, 255)); x = 0
    for t in tiles:
        row.paste(t, (x, 0)); x += t.width + 4
    row.save(f"{a.out}/{name}.png")
print("ok")
