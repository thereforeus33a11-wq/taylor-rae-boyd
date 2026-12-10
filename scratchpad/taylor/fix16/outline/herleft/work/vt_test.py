"""quick local test of waist-gap tip variants: python3 vt_test.py VARIANT"""
import sys, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
from PIL import Image
from common import load_rgb, background_model, luma
from metrics import chain_metrics, window_stats
from silhouette import edge_chains
import paint_hl as pb
TH = dict(pos=0.0782, curv=0.02097, wj=0.1192, bj=0.35, wjump=1.0, fringe=8, halo=0.02)
cur = load_rgb("state/clean_bare.png").copy()
pre = load_rgb("state/hair_bare.png")
cur[855:890, 845:870] = pre[855:890, 845:870]
bgm, _, _ = background_model(cur)
ink = np.array([20., 8., 5.])

def variant(img, v):
    out = img.astype(float).copy()
    if v == "none":
        return out
    zone = pb.pmask(img.shape, "857.6,869.5;861.6,869.5;861.6,881;859.6,881;857.6,876")
    ys, xs = np.nonzero(zone)
    c = out[ys, xs]
    bg = bgm[ys, xs]
    L = luma(c)
    if v.startswith("grad"):
        # target deviation from bg grows with y: d(y)
        y0, s0, s1 = [float(t) for t in v.split(":")[1:]]
        a = np.clip(s0 + s1 * (ys - y0), 0, 0.6)
        a[ys < y0] = 0
    new = c * (1 - a[:, None]) + ink * a[:, None]
    m = (L > 140) & (a > 0) & (luma(new) < L)
    out[ys[m], xs[m]] = new[m]
    return out

v = sys.argv[1]
img = np.clip(np.round(variant(cur, v)), 0, 255)
if len(sys.argv) > 2:
    Image.fromarray(img.astype(np.uint8)).save(sys.argv[2])
img = img.astype(cur.dtype) if cur.dtype != np.uint8 else img.astype(np.uint8)
img = load_rgb(sys.argv[2]) if len(sys.argv) > 2 else img
chains = edge_chains(img, {"bg_model": bgm}, roi=(800, 800, 910, 940))
for c in chains:
    P = c["pts"]
    near = np.hypot(P[:, 0] - 858, P[:, 1] - 868) < 25
    if not near.any():
        continue
    m = chain_metrics(img, bgm, P, c["out"], c["closed"])
    if m is None:
        continue
    ends = (P[0].round(1), P[-1].round(1))
    bad = []
    for st in (20, 5):
        for w in window_stats(m, step=st):
            if np.hypot(w["cx"] - 858, w["cy"] - 862) > 40:
                continue
            f = [k for k in TH if np.isfinite(w[k]) and w[k] > TH[k]]
            if f:
                bad.append((st, round(w["cx"]), round(w["cy"]), f, {k: round(w[k], 3) for k in f}))
    print("chain", len(P), ends, "bad:", len(bad))
    for b in bad[:8]:
        print("   ", b)
