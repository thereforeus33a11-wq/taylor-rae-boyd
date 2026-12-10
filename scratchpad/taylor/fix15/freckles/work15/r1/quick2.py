"""apply + stats + acceptance on a given pair: quick2.py view clothed bare [W_crop]; prints failures and zone ratios"""
import sys, json, numpy as np, time, os
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
F.V15["hand_factor"] = float(os.environ.get("HF", "1.4"))
vname, cp, bp = sys.argv[1:4]
if len(sys.argv) > 4:
    F.V15["W_crop"] = float(sys.argv[4])
view = F.load_view(vname)
c = F.load_rgb(cp)[..., :3]; b = F.load_rgb(bp)[..., :3]
t0 = time.time()
res = F.apply_view15(view, c, b, force_input=bool(os.environ.get("FORCE")))
st = F.stats15(view, res, detect=True)
acc = F.acceptance15(view, res, st)
bad = [a for a in acc if not a["ok"]]
print(vname, os.path.basename(cp), "%.0fs" % (time.time() - t0), "checks %d failed %d" % (len(acc), len(bad)), "balance", res["tidy"].get("balance"))
for a in bad: print("  FAIL", str(a)[:400])
z = [a for a in acc if a["name"] == "zone_drawn_vs_map"]
if z:
    v = sorted(z[0]["value"], key=lambda t: abs(np.log(max(t[1], 1e-6))), reverse=True)[:6]
    print("  zone worst", v)
