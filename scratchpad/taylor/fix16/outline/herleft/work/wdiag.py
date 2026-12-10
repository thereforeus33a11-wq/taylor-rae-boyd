"""wdiag.py KIND IMG x0 y0 x1 y1: every gate window (counted or not) whose centre lies in the box, with inside fraction."""
import sys, json, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
import gate
from common import load_rgb, background_model, boxes_from_mask
from metrics import chain_metrics, window_stats
from silhouette import edge_chains
from scipy import ndimage as ndi
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
k = sys.argv[1]; res = load_rgb(sys.argv[2]); X0, Y0, X1, Y1 = map(float, sys.argv[3:7])
base = load_rgb(f"{SCR}/fix14/herleft/{k}_v14.png")
diff = (np.rint(base) != np.rint(res)).any(-1)
region = ndi.binary_dilation(diff, iterations=4)
bgm, _, _ = background_model(res)
for box in boxes_from_mask(diff, grow=30, merge=8):
    if box[2] < X0 or box[0] > X1 or box[3] < Y0 or box[1] > Y1:
        continue
    for c in edge_chains(res, {"bg_model": bgm}, roi=box):
        m = chain_metrics(res, bgm, c["pts"], c["out"], c["closed"])
        if m is None: continue
        P = m["P"]
        xi = np.clip(np.rint(P[:, 0]).astype(int), 0, res.shape[1] - 1); yi = np.clip(np.rint(P[:, 1]).astype(int), 0, res.shape[0] - 1)
        ins = region[yi, xi]
        for w in window_stats(m):
            if X0 <= w["cx"] <= X1 and Y0 <= w["cy"] <= Y1:
                f = ins[w["a"]:w["z"]].mean()
                print(f"box {box} win {w['a']}-{w['z']} c=({w['cx']:.0f},{w['cy']:.0f}) P[a]=({P[w['a'],0]:.0f},{P[w['a'],1]:.0f}) P[z-1]=({P[w['z']-1,0]:.0f},{P[w['z']-1,1]:.0f}) in={f:.2f} {'COUNT' if f>=0.8 else '-'} pos={w['pos']:.3f} curv={w['curv']:.3f} wj={w['wj']:.3f} bj={w['bj']:.3f} halo={w['halo']:.2f} fr={w['fringe']:.1f}")
