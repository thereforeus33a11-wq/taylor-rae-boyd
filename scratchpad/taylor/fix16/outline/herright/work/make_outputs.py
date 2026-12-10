"""make_outputs.py: curves.json (fitted vector strokes + the paint/copy ops) and sheet_herright.png (v14 | v16outline at
2x for the 12 most-changed regions) from the final pipeline state."""
import json, sys, inspect
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herright/work")
from common import boxes_from_mask
import ops_hr
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
HR = SCR + "/fix16/outline/herright"
W = HR + "/work"

def opdoc(op):
    f = op.get("f") or op.get("mask_f")
    d = inspect.getdoc(f) if f is not None else None
    return " ".join(d.split()) if d else None

for k in ("bare", "clothed"):
    specs = json.load(open(f"{W}/state/clean_{k}_specs.json"))
    strokes = []
    for s in specs:
        sp = s["spec"]
        strokes.append(dict(op=s["op"], args=s["args"], mode=sp.get("mode"), closed=sp.get("closed"), ends=sp.get("ends"),
                            corners=[c for c in sp.get("ctrl", []) if c[4] == 1],
                            ctrl_columns=["x", "y", "line_width", "band_width", "is_corner", "in_selection"],
                            ctrl=sp.get("ctrl")))
    others = []
    for stage, ops in ops_hr.STAGES:
        for op in ops:
            if op["t"] == "reink" or op["k"] not in ("both", k):
                continue
            e = dict(stage=stage, op=op["n"], type=op["t"])
            if op["t"] == "vec":
                e.update(poly=op.get("poly"), width=op.get("w"), smooth=op.get("smooth"))
            elif op["t"] in ("clean", "copy"):
                e.update(box=op.get("box"))
                if op["t"] == "copy":
                    e["src"] = op.get("src")
            d = opdoc(op)
            if d:
                e["doc"] = d
            others.append(e)
    out = dict(view="herright", kind=k, base=f"{SCR}/fix14/herright/{k}_v14.png", result=f"{HR}/{k}_v16outline.png",
               band_color=[176, 185, 197], band_width_lit_px=3.0, band_width_shadow_px=4.5,
               protected=[f"{SCR}/fix16/outline/tools/masks/protect_herright_{k}.png", "piercings", "tuft"],
               note="Fitted vector strokes (reink.py edge-mode fits of the v14 outline, rendered supersampled); ctrl every "
                    "4 px along each fitted curve. Paint ops are fitted strokes / local anti-alias nudges / bare-to-clothed "
                    "syncs described in 'doc'. No generative redraw.",
               strokes=strokes, other_ops=others)
    json.dump(out, open(f"{HR}/{k}_curves.json", "w"), indent=1)
    print(k, "strokes", len(strokes), "other ops", len(others))

# ---- sheet: the 12 worst regions of v14 (gate windows on the v14 outline inside the repaired region, ranked by their
# worst metric relative to its threshold), v14 | v16outline at 2x
import gate
from common import load_rgb, background_model
from scipy import ndimage as ndi
TH = dict(gate.DEFAULT_THRESH)
TH.update({a: v for a, v in json.load(open(SCR + "/fix16/outline/tools/style.json")).get("thresholds", {}).items() if isinstance(v, (int, float))})
cand = []
for k in ("bare", "clothed"):
    b = load_rgb(f"{SCR}/fix14/herright/{k}_v14.png"); r = load_rgb(f"{HR}/{k}_v16outline.png")
    diff = (np.rint(b) != np.rint(r)).any(-1)
    region = ndi.binary_dilation(diff, iterations=4)
    bgm, _, _ = background_model(b)
    for box in boxes_from_mask(diff, grow=30, merge=8):
        for w in gate.region_windows(b, bgm, box, region):
            sc = 0.0
            for m, t in (("pos", TH["pos"]), ("curv", TH["curv"]), ("wj", TH["wj"]), ("bj", 0.35), ("fringe", 8.0), ("halo", 0.02)):
                v = w.get(m, np.nan)
                if np.isfinite(v):
                    sc = max(sc, min(v / t, 10.0))
            sc += 0.01 * w.get("wjump", 0)
            cand.append((sc, k, (int(w["cx"]), int(w["cy"]))))
cand.sort(key=lambda t: -t[0])
pick = []
for sc, k, (cx, cy) in cand:
    if any(k == k2 and abs(cx - x2) < 90 and abs(cy - y2) < 90 for _, k2, (x2, y2) in pick):
        continue
    pick.append((sc, k, (cx, cy)))
    if len(pick) == 12:
        break
S = 2
cells = []
for s, k, (cx, cy) in pick:
    x0, y0 = max(0, cx - 60), max(0, cy - 60)
    x1, y1 = x0 + 120, y0 + 120
    b = Image.open(f"{SCR}/fix14/herright/{k}_v14.png").convert("RGB").crop((x0, y0, x1, y1)).resize((120 * S, 120 * S), Image.NEAREST)
    r = Image.open(f"{HR}/{k}_v16outline.png").convert("RGB").crop((x0, y0, x1, y1)).resize((120 * S, 120 * S), Image.NEAREST)
    c = Image.new("RGB", (2 * 120 * S + 6, 120 * S + 18), (255, 255, 255))
    c.paste(b, (0, 18)); c.paste(r, (120 * S + 6, 18))
    d = ImageDraw.Draw(c)
    d.text((2, 3), f"{k} v14  ({x0},{y0})-({x1},{y1})  v14 score {s:.1f}", fill=(0, 0, 0))
    d.text((120 * S + 8, 3), f"{k} v16outline", fill=(0, 0, 0))
    cells.append(c)
cols = 2
cw, ch = cells[0].size
sheet = Image.new("RGB", (cols * cw + (cols - 1) * 10, ((len(cells) + cols - 1) // cols) * (ch + 10) + 30), (255, 255, 255))
d = ImageDraw.Draw(sheet)
d.text((4, 8), "herright outline repair: v14 (left) vs v16outline (right) at 2x; the 12 worst v14 outline regions (gate metric / threshold)", fill=(0, 0, 0))
for i, c in enumerate(cells):
    sheet.paste(c, ((i % cols) * (cw + 10), 30 + (i // cols) * (ch + 10)))
sheet.save(f"{HR}/sheet_herright.png")
print("sheet", sheet.size, [(k, b) for _, k, b in pick])
