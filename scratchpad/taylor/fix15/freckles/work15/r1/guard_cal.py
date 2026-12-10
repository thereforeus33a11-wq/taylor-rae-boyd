import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
T = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/"
vname, label, cp, bp = sys.argv[1:5]
view = F.load_view(vname)
c = F.load_rgb(cp)[..., :3]; b = F.load_rgb(bp)[..., :3]
m = F.view_masks15(c, b, view)
H, W = b.shape[:2]
z = m["zone"]
head = F.polys_mask((H, W), view.get("nodot", {}).get("head", []))
fg = m["fg"]
# view guard: IoU of the union of part polygons with the bare silhouette (minus head)
pu = np.zeros((H, W), bool)
for p in view["parts"]:
    pu |= F.poly_mask((H, W), p["poly"])
body = m["skin_b"] & ~head
iou = (pu & fg & ~head).sum() / max(((pu | fg) & ~head).sum(), 1)
cov = (body & pu).sum() / max(body.sum(), 1)
out = dict(view=vname, label=label, iou=round(float(iou), 3), skin_in_parts=round(float(cov), 3))
def det(mask):
    if mask.sum() < 200: return 0, 0.0
    d = F.detect_dots(b, mask, min_contrast=8, max_d=6)
    return len(d), len(d) / mask.sum() * 2500
vis = m["vis_bare"] & ~head
for nm, mk in (("denim", vis & (z == F.Z_DENIM)), ("tan", vis & (z == F.Z_TAN)), ("tee", vis & (z == F.Z_TEE))):
    n, dn = det(mk)
    out[nm] = [n, round(dn, 2), int(mk.sum())]
for k, r in view.get("spot_regions", {}).items():
    pm = F.poly_mask((H, W), r["poly"]) & vis & (z == F.Z_DENIM)
    out["denim_" + k] = det(pm)[0]
print(json.dumps(out))
