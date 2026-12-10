import sys, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles")
import freckles15 as F
from PIL import Image
def run(v, c, b, tag):
    view = F.load_view(v)
    cc = np.asarray(Image.open(c).convert("RGB")); cb = np.asarray(Image.open(b).convert("RGB"))
    masks = F.view_masks15(cc, cb, view)
    H, W = cb.shape[:2]
    z = masks["zone"]
    head = F.polys_mask((H, W), view.get("nodot", {}).get("head", []))
    vis = masks["vis_bare"] & ~head
    lines = masks["ink"] | masks["tan_step"] | ~masks["skin_b"] | masks["hair"] | masks["nodot"]
    far = F.edt(lines) >= 5
    out = [tag]
    for nm, zz in (("denim", F.Z_DENIM), ("tee", F.Z_TEE), ("tan", F.Z_TAN)):
        mk = vis & (z == zz) & far
        d = F.detect_dots(cb, mk, min_contrast=8, max_d=6) if mk.sum() > 200 else []
        dd = [x for x in d if x["d"] <= 4.5 and x["contrast"] >= 10]
        P = np.array([[x["x"], x["y"]] for x in dd]) if dd else np.zeros((0, 2))
        cl = 0
        for p in P:
            cl = max(cl, int((np.hypot(*(P - p).T) <= 40).sum()))
        c15 = sum(1 for x in dd if x["contrast"] >= 15)
        out.append("%s n %d per50 %.2f cl40 %d n_c15 %d" % (nm, len(dd), len(dd) / max(mk.sum(), 1) * 2500, cl, c15))
    print(" | ".join(out), flush=True)
F14 = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14"
args = sys.argv[1:]
for i in range(0, len(args), 4):
    run(*args[i:i + 4])
