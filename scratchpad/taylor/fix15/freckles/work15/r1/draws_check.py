"""False-alarm check: N draws (seed offsets) of one view on the demo inputs, final code; records every
failing check (detector checks excluded: detect=False) and the drawn-profile / zone values."""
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
DET = {"patch_core_visible_bare", "patch_core_visible_clothed", "dot_d_median"}
out = {}
for so in offs:
    res = F.apply_view15(view, c, b, masks=masks, seed_offset=so)
    st = F.stats15(view, res, detect=False)
    acc = F.acceptance15(view, res, st)
    bad = [a["name"] for a in acc if not a["ok"] and a["name"] not in DET]
    z = [a for a in acc if a["name"] == "zone_drawn_vs_map"]
    zr = [r for _, r in z[0]["value"]] if z else []
    hb = [a for a in acc if a["name"] == "clothed_hem_band"]
    out[so] = dict(failed=bad, n=len(acc), zone_min=min(zr) if zr else None, zone_max=max(zr) if zr else None,
                   hem=hb[0]["value"] if hb else None, hem_limit=hb[0]["limit"] if hb else None,
                   profiles={a["name"]: a["value"] for a in acc if a["name"].startswith("drawn_profile")})
    print(v, so, "failed", bad, "zone %.3f-%.3f" % (min(zr), max(zr)), "hem", out[so]["hem"], flush=True)
    json.dump(out, open(FR + "/work15/r1/phi/draws_%s.json" % v, "w"), default=str)   # after every draw
