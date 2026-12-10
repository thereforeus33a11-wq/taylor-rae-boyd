import sys, os, numpy as np
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
CT = os.path.join(FR, "check_tool")
v = sys.argv[1]
view = F.load_view(v)
c = F.load_rgb(f"{CT}/in/{v}/clothed_v13.png"); b = F.load_rgb(f"{CT}/in/{v}/bare_v13.png")
cc, cb, rem_c, rem_b = F.erase_view(view, c, b)
masks = F.view_masks(cc, cb, view, view.get("exclude_visible"))
dts = {}; offs = {}; off = 0
for name, a in view["areas"].items():
    dens = np.load(f"{FR}/maps/{v}_{name}.npy")
    dts[name] = F.sample_dots(dens, int(a["seed"]))
    offs[name] = (off, off + len(dts[name])); off += len(dts[name])
allD = np.concatenate([dts[n] for n in view["areas"]], 0)
res = F.apply_pair(cc, cb, allD, masks=masks)
np.savez_compressed(f"{CT}/dump_{v}.npz", cc=cc, cb=cb, rem_c=rem_c, rem_b=rem_b, oc=res["clothed"], ob=res["bare"],
    kc=res["kept_clothed"], kb=res["kept_bare"], ac=res["alpha_clothed"], ab=res["alpha_bare"], D=allD,
    vis_c=masks["vis_clothed"], vis_b=masks["vis_bare"], tan=masks["tan"], lines_b=masks["lines_bare"], lines_c=masks["lines_clothed"],
    names=np.array(list(offs.keys())), offs=np.array(list(offs.values())))
oc_ref = F.load_rgb(f"{CT}/run1/{v}_clothed.png"); ob_ref = F.load_rgb(f"{CT}/run1/{v}_bare.png")
print(v, "matches CLI:", (oc_ref == res["clothed"]).all(), (ob_ref == res["bare"]).all())
