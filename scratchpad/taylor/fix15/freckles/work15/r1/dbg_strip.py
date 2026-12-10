import sys, numpy as np
sys.dont_write_bytecode = True
FR = sys.argv[1]; sys.path.insert(0, FR)
import freckles15 as F
vname = sys.argv[2]; pts = [tuple(map(int, p.split(','))) for p in sys.argv[3:]]
IN = FR + "/demo/in/"
view = F.load_view(vname)
c = F.load_rgb(IN + vname + "_clothed.png")[..., :3]; b = F.load_rgb(IN + vname + "_bare.png")[..., :3]
m = F.view_masks15(c, b, view)
for (x, y) in pts:
    print((x, y), "bare", b[y, x], "clothed", c[y, x], "zone", m["zone"][y, x], "e %.2f" % m["e"][y, x],
          "skin_b", m["skin_b"][y, x], "hair", m["hair"][y, x], "nodot", m["nodot"][y, x], "ink", m["ink"][y, x],
          "occ", m["occ"][y, x], "garment", m["garment"][y, x], "body", m["body_b"][y, x], "vis", m["vis_bare"][y, x], "sil %.1f" % m["sil_dist"][y, x])
print("levels", m["levels"], "thr", m["thr"])
