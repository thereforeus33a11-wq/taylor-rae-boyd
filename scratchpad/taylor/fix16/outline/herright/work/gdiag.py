"""Gate diagnostics: every failing window (smoothness / fringe / halo / band jitter) and gap boxes."""
import sys, json, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
import gate
from common import load_rgb, background_model, boxes_from_mask
from scipy import ndimage as ndi
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
k = sys.argv[1]; stage = sys.argv[2] if len(sys.argv) > 2 else "clean"
base = load_rgb(f"{SCR}/fix14/herright/{k}_v14.png")
res = load_rgb(stage if stage.endswith(".png") else f"{SCR}/fix16/outline/herright/work/state/{stage}_{k}.png")
ROI = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
th = dict(gate.DEFAULT_THRESH)
S = json.load(open(TOOLS + "/style.json"))
th.update({a: b for a, b in S.get("thresholds", {}).items() if isinstance(b, (int, float))})
diff = (np.rint(base) != np.rint(res)).any(-1)
region = ndi.binary_dilation(diff, iterations=4)
near = ndi.binary_dilation(diff, iterations=12)
bgm_r, bgmask_r, _ = background_model(res)
gaps = gate.gap_pixels(res, bgmask_r) & near
ys, xs = np.nonzero(gaps)
print("GAPS", list(zip(xs.tolist(), ys.tolist())))
out = []
for box in boxes_from_mask(diff, grow=30, merge=8):
    if ROI and (box[2] < ROI[0] or box[0] > ROI[2] or box[3] < ROI[1] or box[1] > ROI[3]):
        continue
    for w in gate.region_windows(res, bgm_r, box, region):
        bad = [m for m in ("pos", "curv", "wj") if np.isfinite(w[m]) and w[m] > th[m]]
        if w["wjump"] > th["wjump"]: bad.append("wjump")
        if np.isfinite(w.get("fringe", np.nan)) and w["fringe"] > th["fringe"]: bad.append("fringe")
        if np.isfinite(w.get("halo", np.nan)) and w["halo"] > 0.02: bad.append("halo")
        if np.isfinite(w.get("bj", np.nan)) and w["bj"] > th["bj"]: bad.append("bj")
        if bad:
            out.append((round(w["cx"]), round(w["cy"]), bad, {m: round(float(w[m]), 3) for m in ("pos", "curv", "wj", "wjump", "fringe", "halo", "bj") if m in w}))
out.sort(key=lambda t: (t[1], t[0]))
for o in out: print(o)
print("N failing", len(out))
