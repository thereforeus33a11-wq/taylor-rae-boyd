import sys, time, numpy as np
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
FIX13 = FR + "/../../fix13"
for v in sys.argv[1:]:
    t = time.time()
    view = F.load_view(v)
    c = F.load_rgb(f"{FIX13}/{v}/clothed_v13.png"); b = F.load_rgb(f"{FIX13}/{v}/bare_v13.png")
    cc, cb, rc, rb = F.erase_view(view, c, b)
    np.save(f"{FR}/work/v14b/clean_{v}_clothed.npy", cc); np.save(f"{FR}/work/v14b/clean_{v}_bare.npy", cb)
    print(v, "erase", round(time.time() - t, 1), "removed", int(rc.sum()), int(rb.sum()), flush=True)
