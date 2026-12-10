"""sheet.py: v14 vs v16outline at 2x for the 12 worst v14 regions (ranked by the gate's own window metrics)."""
import sys, json, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
import gate
from common import load_rgb, background_model, boxes_from_mask
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
OUT = SCR + "/fix16/outline/front"
th = dict(gate.DEFAULT_THRESH)
S = json.load(open(TOOLS + "/style.json"))
th.update({a: b for a, b in S.get("thresholds", {}).items() if isinstance(b, (int, float))})
TH = dict(pos=th["pos"], curv=th["curv"], wj=th["wj"], wjump=th["wjump"], bj=th["bj"], fringe=th["fringe"])
cands = []
imgs = {}
for k in ("bare", "clothed"):
    base = load_rgb(f"{SCR}/fix14/front/{k}_v14.png"); res = load_rgb(f"{OUT}/{k}_v16outline.png")
    imgs[k] = (base, res)
    diff = (np.rint(base) != np.rint(res)).any(-1)
    region = ndi.binary_dilation(diff, iterations=4)
    bgm_b, _, _ = background_model(base)
    bgm_r, _, _ = background_model(res)
    for box in boxes_from_mask(diff, grow=30, merge=8):
        wb = gate.region_windows(base, bgm_b, box, region)
        wr = gate.region_windows(res, bgm_r, box, region)
        for w in wb:
            sc = {m: float(w[m]) / t for m, t in TH.items() if np.isfinite(w.get(m, np.nan))}
            if w.get("halo", 0) and w["halo"] > 0.02:
                sc["halo"] = min(w["halo"] / 0.25, 2.0)  # halo is a fraction: weigh it like ~2x a metric at its limit
            if not sc:
                continue
            m = max(sc, key=sc.get)
            # nearest result window for the after value
            after = None
            if wr:
                j = int(np.argmin([(r["cx"] - w["cx"]) ** 2 + (r["cy"] - w["cy"]) ** 2 for r in wr]))
                r = wr[j]
                after = float(r[m]) if m != "halo" else float(r["halo"])
            cands.append((sc[m], w["cx"], w["cy"], k, m, float(w[m]) if m != "halo" else float(w["halo"]), after))
cands.sort(key=lambda t: -t[0])
sel = []
from collections import Counter
per = Counter()
for c in cands:
    if per[c[4]] >= 4:
        continue
    if all((c[1] - s[1]) ** 2 + (c[2] - s[2]) ** 2 > 110 ** 2 for s in sel):
        sel.append(c); per[c[4]] += 1
    if len(sel) == 12:
        break
sel.sort(key=lambda t: (t[2], t[1]))
R = 55; SC = 2; T = 2 * R * SC
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except Exception:
    font = ImageFont.load_default()
def tile(a, cx, cy):
    H, W = a.shape[:2]
    x0 = int(min(max(cx - R, 0), W - 2 * R)); y0 = int(min(max(cy - R, 0), H - 2 * R))
    t = Image.fromarray(np.clip(np.rint(a[y0:y0 + 2 * R, x0:x0 + 2 * R]), 0, 255).astype(np.uint8)).resize((T, T), Image.NEAREST)
    return t, x0, y0
cols = 2; gap = 6; lab = 34
cell_w = 4 * T + 3 * gap; cell_h = T + lab
Wd = cols * cell_w + (cols + 1) * 18; Hd = 50 + ((len(sel) + cols - 1) // cols) * (cell_h + 18)
sheet = Image.new("RGB", (Wd, Hd), (250, 250, 250))
d = ImageDraw.Draw(sheet)
d.text((18, 14), "Front outline repair: v14 (left of each pair) vs v16outline (right), 2x, the 12 worst v14 regions by gate window metric", fill=(20, 20, 20), font=font)
info = []
for i, (score, cx, cy, k, m, before, after) in enumerate(sel):
    r, c = divmod(i, cols)
    X = 18 + c * (cell_w + 18); Y = 50 + r * (cell_h + 18)
    x = X
    for kk in ("bare", "clothed"):
        for vi, nm in ((0, "v14"), (1, "v16")):
            t, x0, y0 = tile(imgs[kk][vi], cx, cy)
            sheet.paste(t, (x, Y + lab)); x += T + gap
    aft = "n/a" if after is None else f"{after:.3f}"
    d.text((X, Y + 2), f"{i+1}. ({x0},{y0})-({x0+2*R},{y0+2*R})  worst in {k}: {m} {before:.3f} -> {aft} (limit {TH.get(m, 0.02):g})", fill=(20, 20, 20), font=font)
    d.text((X, Y + 18), "bare v14 | bare v16 | clothed v14 | clothed v16", fill=(90, 90, 90), font=font)
    info.append(dict(n=i + 1, box=[x0, y0, x0 + 2 * R, y0 + 2 * R], kind=k, metric=m, v14=round(before, 4), v16=None if after is None else round(after, 4)))
sheet.save(OUT + "/sheet_front.png")
print(json.dumps(info))
