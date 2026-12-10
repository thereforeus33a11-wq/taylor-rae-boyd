"""Numbers for the README demo tables, from demo/*_stats.json and demo/crossview.json."""
import json, re
V = ("front", "back", "herleft", "herright")
st = {v: json.load(open("demo/%s_stats.json" % v)) for v in V}
print("tidy/balance:", {v: st[v]["tidy"].get("balance") for v in V})
print("== patch regions (map / drawn / visible bare)")
for r in ("patch_core", "thigh_back_upper", "thigh_back_mid", "thigh_back_low"):
    row = []
    for v in ("back", "herleft", "herright"):
        e = st[v]["regions"].get(r)
        row.append("%.1f / %.1f / %.1f" % (e["map_mean"], e["drawn_per50"], e["visible_1x_bare"]["mean_per50"]) if e else "-")
    print(r, " | ".join(row))
print("== zones (map / drawn), exp >= 15")
keys = sorted(set(k for v in V for k in st[v]["zones"]))
for k in keys:
    row = []
    for v in V:
        e = st[v]["zones"].get(k)
        if e and e["expected"] >= 15:
            row.append("%5.1f / %5.1f" % (e["map_mean"], e["drawn_per50"]))
        else:
            row.append("      -      ")
    if any(r.strip() != "-" for r in row):
        print("%-24s %s" % (k, " | ".join(row)))
cv = json.load(open("demo/crossview.json"))
vals = {}
for c in cv:
    nm = c["name"]
    pre = nm.split("_")[0]
    vals.setdefault(pre, []).append((nm, c["value"]))
for pre, lst in vals.items():
    nums = [x for _, x in lst if isinstance(x, (int, float))]
    if nums:
        print(pre, "n", len(nums), "range %.3f-%.3f" % (min(nums), max(nums)))
for c in cv:
    if c["name"].startswith("herright") or c["name"].startswith("patch_") or c["name"] == "same_settings":
        print(" ", c["name"], str(c["value"])[:300])
for v in V:
    acc = {a["name"]: a for a in st[v]["acceptance"]}
    z = acc.get("zone_drawn_vs_map")
    if z:
        r = [x[1] for x in z["value"]]
        print(v, "zone_drawn_vs_map %.3f-%.3f" % (min(r), max(r)))
    for nm in ("patch_inhom_nn", "dot_d_median", "scatter_over_patch", "patch_core_map", "tee_level_xL", "clothed_hem_band", "input_clean", "view_match"):
        if nm in acc: print("   ", nm, str(acc[nm]["value"])[:200])
