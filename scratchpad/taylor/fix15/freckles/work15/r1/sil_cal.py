import sys, numpy as np, cv2
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
T = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/"
def sil(p, s=8):
    b = F.load_rgb(p)[..., :3]
    fg = ~F.background_mask(b)
    h, w = fg.shape
    return cv2.resize(fg.astype(np.float32), (w // s, h // s), interpolation=cv2.INTER_AREA) > 0.5
def iou(a, b): return (a & b).sum() / (a | b).sum()
DM = FR + "/demo/in/"
refs = {v: sil(DM + v + "_bare.png") for v in ("back", "herleft", "herright")}
tests = {
 "inputs/herleft (00:28)": T + "fix15/inputs/herleft/bare_v14clean.png",
 "inputs/herright": T + "fix15/inputs/herright/bare_v14clean.png",
 "inputs/back": T + "fix15/inputs/back/bare_v14clean.png",
 "fix14 herleft v14": T + "fix14/herleft/bare_v14.png",
 "fix13 herleft": T + "fix13/herleft/bare_v13.png",
 "v12 herleft": "/home/user/kyoko-agent/taylor/bare_v12/herleft_bare.png",
 "v12 back": "/home/user/kyoko-agent/taylor/bare_v12/back_bare.png",
 "clothed herleft": DM + "herleft_clothed.png",
}
import os
for k, p in tests.items():
    if not os.path.exists(p): print(k, "missing"); continue
    s = sil(p)
    if s.shape != refs["back"].shape: print(k, "shape", s.shape); continue
    print("%-24s" % k, {v: round(float(iou(s, r)), 3) for v, r in refs.items()})
for v in refs: print(v, {u: round(float(iou(refs[v], r)), 3) for u, r in refs.items()})
