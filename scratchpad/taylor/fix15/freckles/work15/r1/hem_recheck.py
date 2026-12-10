"""Re-run acceptance (final code) on the draws that failed the clothed_hem_band under the r1 Poisson test."""
import sys, json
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
for so in offs:
    res = F.apply_view15(view, c, b, masks=masks, seed_offset=so)
    st = F.stats15(view, res, detect=False)
    acc = F.acceptance15(view, res, st)
    bad = [a["name"] for a in acc if not a["ok"] and a["name"] not in DET]
    hb = [a for a in acc if a["name"] == "clothed_hem_band"]
    pr = {a["name"]: (a["ok"], a["value"]) for a in acc if a["name"].startswith("drawn_profile")}
    print(v, so, "failed", bad, "hem", [(a["value"], a["limit"], a["ok"]) for a in hb], flush=True)
    for k, x in pr.items():
        if not x[0]: print("  ", k, x)
