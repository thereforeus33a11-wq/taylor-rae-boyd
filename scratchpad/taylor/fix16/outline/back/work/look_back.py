#!/usr/bin/env python3
"""look.py STAGE OUT.png box [box ...] [--s 3] [--kinds bare,clothed]: v14 vs stage crops, rows per box."""
import sys, argparse
import numpy as np
from PIL import Image, ImageDraw
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
import os; ST = os.environ.get("BACK_STATE", SCR + "/fix16/outline/back/work/state")
ap = argparse.ArgumentParser()
ap.add_argument("stage"); ap.add_argument("out"); ap.add_argument("boxes", nargs="+")
ap.add_argument("--s", type=float, default=3); ap.add_argument("--kinds", default="bare,clothed")
ap.add_argument("--stage2", default=None)
a = ap.parse_args()
kinds = a.kinds.split(",")
ims = {}
for k in kinds:
    ims[(k, "v14")] = Image.open(f"{SCR}/fix14/back/{k}_v14.png").convert("RGB")
    ims[(k, "new")] = Image.open(a.stage if a.stage.endswith('.png') else f"{ST}/{a.stage}_{k}.png").convert("RGB") if len(kinds)==1 or not a.stage.endswith('.png') else None
rows = []
for b in a.boxes:
    x0, y0, x1, y1 = [int(v) for v in b.split(",")]
    tiles = []
    for k in kinds:
        for v in ("v14", "new"):
            t = ims[(k, v)].crop((x0, y0, x1, y1)).resize((int((x1 - x0) * a.s), int((y1 - y0) * a.s)), Image.NEAREST)
            d = ImageDraw.Draw(t); d.text((4, 2), f"{k} {v} {x0},{y0}", fill=(255, 0, 0))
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
