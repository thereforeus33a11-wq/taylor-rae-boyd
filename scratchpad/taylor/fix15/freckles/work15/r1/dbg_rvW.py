import sys, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
RV = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_tool"
for v, sub in (("front", "rp"), ("front", "rp2"), ("front", "rp3"), ("back", "rp"), ("herleft", "rp")):
    b = F.load_rgb(RV + "/in/%s_bare_clean.png" % v)[..., :3].astype(float)
    b2 = F.load_rgb(RV + "/%s/%s_bare_rp.png" % (sub, v))[..., :3].astype(float)
    din = np.load(RV + "/%s/%s_rp_din.npy" % (sub, v))
    tee = np.load(RV + "/%s/%s_rp_tee.npy" % (sub, v))
    # Lab shift magnitude vs d_in: the repaint's own tan->MED ramp
    import cv2
    L1 = cv2.cvtColor((b / 255).astype(np.float32), cv2.COLOR_RGB2LAB); L2 = cv2.cvtColor((b2 / 255).astype(np.float32), cv2.COLOR_RGB2LAB)
    dl = (L2 - L1)[..., 1]   # a* shift
    row = []
    for d0 in range(0, 100, 5):
        m = tee & (din >= d0) & (din < d0 + 5)
        row.append("%d:%.1f" % (d0, np.median(dl[m])) if m.sum() > 50 else "%d:-" % d0)
    print(v, sub, " ".join(row))
