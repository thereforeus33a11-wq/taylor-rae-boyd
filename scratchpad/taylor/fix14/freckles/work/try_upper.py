"""Try smaller falloff values for the back her-left buttock (upper sprinkle above the 3-8 target)."""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import freckles14 as F  # noqa: E402
from make_demos import FIX13  # noqa: E402

cin = F.load_rgb(os.path.join(FIX13, "back", "clothed_v13.png"))
bin_ = F.load_rgb(os.path.join(FIX13, "back", "bare_v13.png"))
for fo in [float(x) for x in sys.argv[1:]]:
    view = F.load_view("back")
    view["areas"]["butt_herleft"]["params"]["falloff"] = fo
    res = F.apply_view(view, cin, bin_, erase=True, maps_dir=None)
    acc = F.acceptance(view, res, cin, bin_)
    s = res["stats"]["butt_herleft"]
    v = s["visible_1x"]
    print("falloff %.0f: acc %d/%d  dots %d  cres clothed %.1f (max %.1f)  bare upper %.1f (max %.1f)  bare support %.1f  on tan %d"
          % (fo, sum(c["ok"] for c in acc), len(acc), s["count"], v["clothed"]["crescent"]["mean_per50"],
             v["clothed"]["crescent"]["win_max"], v["bare"]["upper"]["mean_per50"], v["bare"]["upper"]["win_max"],
             v["bare"]["support"]["mean_per50"], s["drawn_bare_on_tan"]))
    for c in acc:
        if not c["ok"]:
            print("   FAIL", c)
