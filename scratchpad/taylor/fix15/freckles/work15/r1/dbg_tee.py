import sys, numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles")
import freckles15 as F
from PIL import Image
v = sys.argv[1]; c = sys.argv[2]; b = sys.argv[3]
view = F.load_view(v)
cc = np.asarray(Image.open(c).convert("RGB")); cb = np.asarray(Image.open(b).convert("RGB"))
masks = F.view_masks15(cc, cb, view)
G = F.input_guards(view, masks, cc, cb)
print(G["input"]["counts"], G["view"].get("ious"))
H, W = cb.shape[:2]
z = masks["zone"]
head = F.polys_mask((H, W), view.get("nodot", {}).get("head", []))
vis = masks["vis_bare"] & ~head
lines = masks["ink"] | masks["tan_step"] | ~masks["skin_b"] | masks["hair"] | masks["nodot"]
far = F.edt(lines) >= 5
mk = vis & (z == F.Z_TEE) & far
d = F.detect_dots(cb, mk, min_contrast=8, max_d=6)
dd = [x for x in d if x["d"] <= 4.5 and x["contrast"] >= 10]
print("tee area", int(mk.sum()))
for x in dd:
    print({k: (round(float(v), 1) if not isinstance(v, (list, tuple, np.ndarray)) else v) for k, v in x.items() if k in ("x","y","d","contrast")})
