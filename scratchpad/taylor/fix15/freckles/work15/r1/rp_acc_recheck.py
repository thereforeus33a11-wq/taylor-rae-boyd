"""Re-run acceptance15 (final limits) on every repainted pair of demo/repaint/ (the repaint test's own pairs and
the reviewer's), exactly as check_repaint15 does for its acceptance criterion. usage: rp_acc_recheck.py [tag-substring]"""
import sys, json, glob, os
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
sub = sys.argv[1] if len(sys.argv) > 1 else ""
for p in sorted(glob.glob(FR + "/demo/repaint/*_repaint_check.json")):
    d = json.load(open(p))
    v, tag = d["view"], d["tag"]
    if sub not in "%s_%s" % (v, tag):
        continue
    F.V15["hand_factor"] = d["params"]["hand_factor"]; F.V15["W_crop"] = d["params"]["W_crop"]
    c2, b2 = d["repainted"] if d.get("repainted") else (FR + "/demo/repaint/%s_%s_clothed.png" % (v, tag),
                                                          FR + "/demo/repaint/%s_%s_bare.png" % (v, tag))
    view = F.load_view(v)
    r1 = F.apply_view15(view, F.load_rgb(c2)[..., :3], F.load_rgb(b2)[..., :3])
    acc = F.acceptance15(view, r1, F.stats15(view, r1, detect=True))
    bad = [a["name"] for a in acc if not a["ok"]]
    hb = [a["value"] for a in acc if a["name"] == "clothed_hem_band"]
    print("%s %s: %d/%d, failed %s (first run: %s), hem %s" % (v, tag, len(acc) - len(bad), len(acc), bad,
          d["acceptance_failed"], hb), flush=True)
