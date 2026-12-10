"""profile_phi calibration: drawn-profile band counts over several draws (seed offsets) of one view."""
import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
F.V15["hand_factor"] = 1.4
v = sys.argv[1]; offs = [int(x) for x in sys.argv[2:]]
view = F.load_view(v)
c = F.load_rgb(FR + "/demo/in/%s_clothed.png" % v)[..., :3]; b = F.load_rgb(FR + "/demo/in/%s_bare.png" % v)[..., :3]
masks = F.view_masks15(c, b, view)
out = {}
for so in offs:
    res = F.apply_view15(view, c, b, masks=masks, seed_offset=so)
    st = F.stats15(view, res, detect=False)
    acc = F.acceptance15(view, res, st)
    out[so] = {a["name"]: a["value"] for a in acc if a["name"].startswith("drawn_profile") or a["name"] in ("clothed_hem_band", "zone_drawn_vs_map")}
    print(v, so, {k: x for k, x in out[so].items() if k.startswith("drawn")}, flush=True)
json.dump(out, open(FR + "/work15/r1/phi/phi_%s_%s.json" % (v, "_".join(map(str, offs))), "w"), default=str)
