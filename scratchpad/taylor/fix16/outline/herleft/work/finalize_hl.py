"""finalize_hl.py: silhouette masks + curves.json for the herleft v16outline images."""
import sys, json, ast, re, numpy as np
from PIL import Image
from scipy import ndimage as ndi
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
from common import load_rgb, background_model
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
HL = SCR + "/fix16/outline/herleft"
sil = {}
for k in ("bare", "clothed"):
    img = load_rgb(f"{HL}/{k}_v16outline.png")
    _, bg, _ = background_model(img)
    lab, n = ndi.label(bg)
    # background = the components touching the border; enclosed bg-coloured pockets (gaps between limbs) stay background too
    m = ~bg
    m = ndi.binary_opening(m, iterations=0) if False else m
    sil[k] = m
    Image.fromarray((m * 255).astype(np.uint8)).save(f"{HL}/{k}_silhouette_mask.png")
    print(k, "silhouette px", int(m.sum()))
# bare/clothed silhouette agreement where skin shows in both (v14 within 6 levels, 4 px from any clothing)
bb = load_rgb(f"{SCR}/fix14/herleft/bare_v14.png").astype(int); bc = load_rgb(f"{SCR}/fix14/herleft/clothed_v14.png").astype(int)
both = ndi.binary_erosion(np.abs(bb - bc).max(-1) <= 6, iterations=4)
edge = ndi.binary_dilation(sil["bare"] ^ ndi.binary_erosion(sil["bare"]), iterations=3)
x = (sil["bare"] ^ sil["clothed"]) & both & edge
print("silhouette XOR px on shared-skin edges:", int(x.sum()))
ys, xs = np.nonzero(x)
if len(ys):
    print("  at", sorted(set(zip((xs // 10 * 10).tolist(), (ys // 10 * 10).tolist())))[:30])
# curves
src = open("fix_hl.py").read(); T = ast.parse(src)
ops = open("ops_hl.py").read()
active = {}
for line in ops.splitlines():
    s = line.strip()
    if s.startswith("#"):
        continue
    for mm in re.finditer(r'P\("([A-Za-z0-9]+)",\s*"([a-z]+)",\s*F\.([a-z_]+)', s):
        active.setdefault(mm.group(3), []).append((mm.group(1), mm.group(2)))
strokes = {}
for fn in T.body:
    if not isinstance(fn, ast.FunctionDef) or fn.name not in active:
        continue
    pts = None; widths = None
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            try:
                v = ast.literal_eval(n.value)
            except Exception:
                continue
            if n.targets[0].id == "pts": pts = v
            if n.targets[0].id == "widths": widths = v
        if isinstance(n, ast.Call):
            f = n.func; name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            if name in ("restroke", "stroke") and len(n.args) >= 3:
                try:
                    widths = ast.literal_eval(n.args[2])
                except Exception:
                    pass
    if pts is not None:
        strokes[fn.name] = dict(pts=[list(p) for p in pts], widths=list(widths) if widths is not None else None, ops=active[fn.name])
for k in ("bare", "clothed"):
    specs = json.load(open(f"state/clean_{k}_specs.json"))
    hs = []
    for name, d in strokes.items():
        for op, kk in d["ops"]:
            if kk in (k, "both"):
                hs.append(dict(op=op, function=name, pts=d["pts"], widths=d["widths"]))
    out = dict(view="herleft", kind=k, image=f"{HL}/{k}_v16outline.png", base=f"{SCR}/fix14/herleft/{k}_v14.png",
               format=dict(reink_curves="one entry per re-ink op: op name, reink.py args, fitted spec; spec.ctrl rows are "
                                        "[x, y, line_width, band_width, is_corner, in_selection] every 4 px plus ends/corners; "
                                        "spec.corners are sample indices of marked real corners",
                           hand_strokes="hand-fitted tapered strokes (fix_hl.py), centreline pts [x, y] and per-point widths in px, "
                                        "rendered 8x supersampled",
                           band_color=[176, 185, 197], ink="sampled from the local v14 line per op"),
               reink_curves=specs, hand_strokes=hs)
    json.dump(out, open(f"{HL}/{k}_curves.json", "w"), indent=1)
    print(k, "curves:", len(specs), "reink ops,", len(hs), "hand strokes")
