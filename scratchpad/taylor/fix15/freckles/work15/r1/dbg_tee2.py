import sys, numpy as np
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
    for nm, zz in (("denim", F.Z_DENIM), ("tee", F.Z_TEE), ("tan", F.Z_TAN)):
        mk = vis & (z == zz) & far
        d = F.detect_dots(cb, mk, min_contrast=8, max_d=6)
        dd = [x for x in d if x["d"] <= 4.5 and x["contrast"] >= 10]
        rs = [np.array(x["core"], float) / np.maximum(np.array(x["bg"], float), 1) for x in dd]
        if not rs: print(tag, nm, 0); continue
        rs = np.array(rs)
        # blue drop relative to red drop: freckles (melanin) drop B more than R
        q = (1 - rs[:, 2]) / np.maximum(1 - rs[:, 0], 0.01)
        print(tag, nm, len(dd), "ratios R,G,B median", np.round(np.median(rs, 0), 3), "B/R drop ratio q p10/med/p90", np.round(np.percentile(q, [10, 50, 90]), 2))
        if len(dd) <= 16:
            for x, r, qq in zip(dd, rs, q): print("   ", int(x["x"]), int(x["y"]), round(x["contrast"], 1), np.round(r, 3), round(qq, 2))
F14 = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14"
run("herright", "demo/repaint/herright_retone_e40_clothed.png", "demo/repaint/herright_retone_e40_bare.png", "hr_retone")
run("front", F14 + "/front/repose2/freck/clothed_fr.png", F14 + "/front/repose2/freck/bare_fr.png", "front_v14b")
run("herleft", F14 + "/herleft/clothed_v14.png", F14 + "/herleft/bare_v14.png", "herleft_v14")
