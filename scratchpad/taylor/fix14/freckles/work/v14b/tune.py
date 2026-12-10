"""Dev harness: run the v14b pipeline on cached clean images with make_views' current areas.
usage: python3 tune.py view [tag]"""
import sys, os, time, pickle, importlib, json
import numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
import make_views as MV
W14 = FR + "/work/v14b"
U = "/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/"

def load(v):
    cc = np.load(f"{W14}/clean_{v}_clothed.npy"); cb = np.load(f"{W14}/clean_{v}_bare.npy")
    view = MV.VIEWS[v]
    view = json.loads(json.dumps(view))
    mp = f"{W14}/masks_{v}.pkl"
    if os.path.exists(mp):
        masks = pickle.load(open(mp, "rb"))
    else:
        masks = F.view_masks(cc, cb, view, F.no_dot_polys(view))
        pickle.dump(masks, open(mp, "wb"))
    return view, cc, cb, masks

def run(v, quiet=False):
    t = time.time()
    view, cc, cb, masks = load(v)
    res = F.apply_view(view, cc, cb, erase=False, masks=masks)
    acc = F.acceptance(view, res)
    if not quiet:
        print(f"== {v} {time.time()-t:.1f}s  acceptance {sum(c['ok'] for c in acc)}/{len(acc)}")
        for c in acc:
            if not c["ok"]:
                print("   FAIL", c["area"], c["check"], c["value"], c["limit"])
    return view, cc, cb, masks, res, acc

def show(v, res, acc):
    for name, s in res["stats"].items():
        vis = s.get("visible_1x", {})
        line = [name, "dots %d drawn b/c %d/%d" % (s["count"], s["drawn_bare"], s["drawn_clothed"])]
        for img in ("clothed", "bare"):
            for rn, r in vis.get(img, {}).items():
                line.append("%s.%s %.1f(c%.0f)" % (img[0], rn, r["mean_per50"], r["contrast_median"] or 0))
        for k in ("map_step_hem", "map_step_tan", "map_cv_along_tan_pale30", "clothed_hem_band_ratio", "inhom_nn_index",
                  "drawn_bare_on_tan", "drawn_bare_tan_reach_px"):
            if s.get(k) is not None:
                line.append("%s=%.2f" % (k.replace("map_", "").replace("drawn_bare_", ""), s[k]))
        for ln in ("hem", "tan_step"):
            sf = s.get("lines", {}).get(ln, {}).get("stencil_field")
            if sf is not None:
                line.append("stn_%s=%.2f" % (ln, sf))
        line.append("tidy=%s" % s.get("tidy"))
        print("  " + " | ".join(line))

if __name__ == "__main__":
    v = sys.argv[1]
    view, cc, cb, masks, res, acc = run(v)
    show(v, res, acc)
    tag = sys.argv[2] if len(sys.argv) > 2 else "t"
    pickle.dump(dict(clothed=res["clothed"], bare=res["bare"], dots=res["dots"], dens=res["dens"]), open(f"{W14}/run_{v}_{tag}.pkl", "wb"))
