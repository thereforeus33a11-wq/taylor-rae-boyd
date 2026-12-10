import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
vname, label, cp, bp = sys.argv[1:5]
view = F.load_view(vname)
c = F.load_rgb(cp)[..., :3]; b = F.load_rgb(bp)[..., :3]
m = F.view_masks15(c, b, view)
H, W = b.shape[:2]
z = m["zone"]
head = F.polys_mask((H, W), view.get("nodot", {}).get("head", []))
vis = m["vis_bare"] & ~head
lines = m["ink"] | m["tan_step"] | ~m["skin_b"] | m["hair"] | m["nodot"]
far = F.edt(lines) >= 5
out = dict(view=vname, label=label)
for nm, mk in (("denim", vis & (z == F.Z_DENIM) & far), ("tan", vis & (z == F.Z_TAN) & far), ("tee", vis & (z == F.Z_TEE) & far)):
    d = F.detect_dots(b, mk, min_contrast=8, max_d=6) if mk.sum() > 200 else []
    d = [x for x in d if x["d"] <= 4.5]
    n10 = sum(1 for x in d if x["contrast"] >= 10)
    out[nm] = [len(d), n10, round(n10 / max(mk.sum(), 1) * 2500, 2), int(mk.sum())]
print(json.dumps(out))
