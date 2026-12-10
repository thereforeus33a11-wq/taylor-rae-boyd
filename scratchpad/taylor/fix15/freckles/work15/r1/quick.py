import sys, json, numpy as np, time
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
import os
F.V15["hand_factor"] = float(os.environ.get("HF", "1.4"))
vname = sys.argv[1]; so = int(sys.argv[2]) if len(sys.argv) > 2 else 0
IN = FR + "/demo/in/"
view = F.load_view(vname)
c = F.load_rgb(IN + vname + "_clothed.png")[..., :3]; b = F.load_rgb(IN + vname + "_bare.png")[..., :3]
t0 = time.time()
res = F.apply_view15(view, c, b, seed_offset=so)
t1 = time.time()
st = F.stats15(view, res, detect=True)
acc = F.acceptance15(view, res, st)
print(vname, "apply %.0fs total %.0fs" % (t1 - t0, time.time() - t0), "tidy", res["tidy"])
bad = [a for a in acc if not a["ok"]]
print("checks %d failed %d" % (len(acc), len(bad)))
for a in bad: print("  FAIL", a)
for k, e in sorted(st["zones"].items()):
    exp = e["map_mean"] * e["area_px"] / 2500
    if exp >= 15:
        print("  %-26s map %5.1f drawn %5.1f ratio %.2f exp %.0f share %.2f" % (k, e["map_mean"], e["drawn_per50"], e["drawn_per50"] / max(e["map_mean"], 1e-6), exp, e["patch_share"]))
for k, e in st["regions"].items():
    print("  REG %-18s map %.1f drawn %.1f vis %s" % (k, e["map_mean"], e["drawn_per50"], {kk: v.get("mean_per50") for kk, v in e.items() if kk.startswith("visible")}))
F.save_rgb(res["bare"], "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/r1/q_%s_bare.png" % vname)
F.save_rgb(res["clothed"], "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/r1/q_%s_clothed.png" % vname)
np.save("/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/r1/q_%s_map.npy" % vname, res["dens"])
with open("/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/r1/q_%s_dots.json" % vname, "w") as f:
    json.dump(F.dots_to_json(res["dots"]), f)
with open("/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/r1/q_%s_acc.json" % vname, "w") as f:
    json.dump(acc, f, indent=0, default=str)
st["acceptance"] = acc
with open("/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/r1/q_%s_stats.json" % vname, "w") as f:
    json.dump(st, f, indent=0, default=float)
