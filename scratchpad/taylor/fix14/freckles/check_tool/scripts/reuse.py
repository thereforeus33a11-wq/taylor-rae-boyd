import sys, json, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
CT = FR + "/check_tool"
v = sys.argv[1]
view = F.load_view(v)
z = np.load(f"{CT}/dump_{v}.npz")
# 1) JSON round trip of the dot field
j = json.load(open(f"{CT}/run1/{v}_dots.json"))
dots = {k: F.dots_from_json(x) for k, x in j.items()}
c0, b0 = F.load_rgb(f"{CT}/in/{v}/clothed_v13.png"), F.load_rgb(f"{CT}/in/{v}/bare_v13.png")
res = F.apply_view(view, c0, b0, erase=True, maps_dir=FR + "/maps", dots=dots)
d1 = np.abs(res["bare"].astype(int) - z["ob"].astype(int)).max(-1); d2 = np.abs(res["clothed"].astype(int) - z["oc"].astype(int)).max(-1)
print("json round-trip: bare px differing", int((d1>0).sum()), "max", int(d1.max()), "; clothed", int((d2>0).sum()), "max", int(d2.max()))
# 2) re-run on an already freckled image (erase=True): does the erase remove the tool's own dots?
cc, cb, rc, rb = F.erase_view(view, z["oc"], z["ob"])
alpha = z["ab"]
for nm, out, clean0, al in (("bare", cb, z["cb"], z["ab"]), ("clothed", cc, z["cc"], z["ac"])):
    res_d = np.abs(out.astype(int) - clean0.astype(int)).max(-1)    # vs the original clean (pre-dot) image
    dotpx = al > 0.3
    print(f"re-erase {nm}: dot px (alpha>0.3) {int(dotpx.sum())}; after erase still >=6 levels off clean: {int((dotpx & (res_d>=6)).sum())} ({(dotpx & (res_d>=6)).sum()/max(dotpx.sum(),1):.0%}); >=15: {int((dotpx & (res_d>=15)).sum())}")
F.save_rgb(cb, f"{CT}/{v}_reerase_bare.png")
