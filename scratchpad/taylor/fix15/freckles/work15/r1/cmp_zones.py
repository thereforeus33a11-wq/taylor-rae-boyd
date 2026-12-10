import sys, numpy as np, importlib.util
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
NEW = load("fnew", FR + "/freckles15.py")
OLD = load("fold", FR + "/work15/r1_before/freckles15.py")
vname, cp, bp = sys.argv[1:4]
view = NEW.load_view(FR + "/maps/" + vname + ".json")
c = NEW.load_rgb(cp)[..., :3]; b = NEW.load_rgb(bp)[..., :3]
for nm, M in (("old", OLD), ("new", NEW)):
    m = M.view_masks15(c, b, view)
    z = m["zone"]
    print(nm, "levels", {M.ZONE_NAMES[k]: (round(v, 3) if v is not None else None) for k, v in m["levels"].items()},
          "thr", {M.ZONE_NAMES[k]: round(v, 3) for k, v in m["thr"].items()},
          "px", {M.ZONE_NAMES[k]: int((z == k).sum()) for k in (1, 2, 3, 4)}, m.get("levels_how", ""))
    np.save("/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/r1/zone_%s_%s.npy" % (nm, sys.argv[4] if len(sys.argv) > 4 else vname), z)
