"""Quick check of the hem-band test: baseline and M4 (remove every freckle within 12 px of the clothed hems)."""
import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
F.V15["hand_factor"] = 1.4
from scipy import ndimage as ndi
v = sys.argv[1]
view = F.load_view(v)
c = F.load_rgb(FR + "/demo/in/%s_clothed.png" % v)[..., :3]; b = F.load_rgb(FR + "/demo/in/%s_bare.png" % v)[..., :3]
masks = F.view_masks15(c, b, view)
D0 = F.as_dots(F.dots_from_json(json.load(open(FR + "/demo/%s_dots.json" % v))))
H, W = masks["zone"].shape
fr = D0[:, 9] == F.KIND_FRECKLE
xi = np.clip(D0[:, 0].astype(int), 0, W - 1); yi = np.clip(D0[:, 1].astype(int), 0, H - 1)
docc = ndi.distance_transform_edt(~masks["occ_clothed"])
for name, D in (("baseline", D0), ("M4", D0[~(fr & (docc[yi, xi] < 12))])):
    res = F.apply_view15(view, c, b, dots=D, masks=masks)
    acc = F.acceptance15(view, res, F.stats15(view, res, detect=False))
    hb = [a for a in acc if a["name"] == "clothed_hem_band"][0]
    print(v, name, hb["ok"], hb["value"], hb["limit"].split(": ")[-1], flush=True)
