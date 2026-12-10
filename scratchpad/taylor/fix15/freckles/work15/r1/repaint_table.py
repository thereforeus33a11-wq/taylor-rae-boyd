"""README repaint table from demo/repaint/*_repaint_check.json"""
import json, glob, os
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
order = {"front": 0, "back": 1, "herleft": 2, "herright": 3}
rows = []
for f in glob.glob(FR + "/demo/repaint/*_repaint_check.json"):
    d = json.load(open(f))
    rows.append(d)
def key(d):
    t = d["tag"]
    return (t.startswith("review"), order[d["view"]], t)
rows.sort(key=key)
print("| view | repaint | TEE / TAN / DENIM truth | border shift tee / denim (px) | map tee / tan | levels tee / denim / tan | acceptance | result |")
print("|---|---|---|---|---|---|---|---|")
def fr(x):
    return "–" if x is None or x[0] is None else "%.3f" % x[0]
for d in rows:
    t = d["tag"]
    if t.startswith("review"):
        rp = "review %s (independent Lab, ramp W 40)" % t.split("_", 1)[1]
    else:
        m = d["method"]; e = d["med_e"]
        rp = "%s, MED e %.2f%s" % (m, e, ", R/W 40 (G3 a)" if "_R40" in t else "")
    bs = d.get("boundary_shift_px") or {}
    if "tee_vs_ramp_midpoint" in bs:
        sh = "%.2f (vs ramp midpoint) / –" % bs["tee_vs_ramp_midpoint"]
    else:
        sh = "%s / %s" % (("%.2f" % bs["tee"]) if bs.get("tee") is not None else "–", ("%.2f" % bs["denim"]) if bs.get("denim") is not None else "–")
    mp = d.get("map_truth", {})
    mt = "%s / %s" % (("%.3f" % mp["tee"]["ratio"]) if "tee" in mp else "–", ("%.3f" % mp["tan"]["ratio"]) if "tan" in mp else "–")
    lv = d["levels_repainted"]
    lvs = "%.2f / %.2f / %.2f" % (lv.get("tee") or 0, lv.get("denim") or 0, lv.get("tan") or 0)
    acc = "%d/%d" % (d["acceptance_n"] - len(d["acceptance_failed"]), d["acceptance_n"])
    bad = [k for k, v in d["criteria"].items() if not v]
    res = "ok" if d["ok"] else "FAIL " + ", ".join(bad)
    print("| %s | %s | %s / %s / %s | %s | %s | %s | %s | %s |" % (d["view"], rp, fr(d["truth_tee_in_TEE"]), fr(d["truth_tan_in_TAN"]), fr(d["truth_denim_in_DENIM"]), sh, mt, lvs, acc, res))
print()
print("n =", len(rows), "ok =", sum(1 for d in rows if d["ok"]))
for d in rows:
    if not d["ok"]:
        print("FAIL", d["view"], d["tag"], [k for k, v in d["criteria"].items() if not v], [(a["name"], str(a.get("note") or a["value"])[:100]) for a in d["acceptance_failed"]])
