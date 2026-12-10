"""Uniform-density render experiments on the back her-left pale crescent vs comic dbcb_L pale (at 0.621)."""
import sys, pickle, json, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); sys.path.insert(0, FR + "/work/v14b")
import freckles14 as F
from tune import load
from texture import comic

def tex(img, m):
    L = F.lum(img)
    bg = cv2.medianBlur(np.clip(np.round(L), 0, 255).astype(np.uint8), 11).astype(np.float32)
    d = np.clip(1 - L / np.maximum(bg, 1), -0.2, 1)[m]
    return dict(mean=d.mean(), g04=(d > .04).mean(), g08=(d > .08).mean(), g15=(d > .15).mean(), g25=(d > .25).mean())

def detstats(img, m, clean=None):
    det = F.detect_dots(img, m, 8, 6)
    if clean is not None:
        d0 = F.detect_dots(clean, m, 8, 6)
        if d0:
            p0 = np.array([[d["x"], d["y"]] for d in d0])
            det = [d for d in det if np.min(np.hypot(p0[:, 0] - d["x"], p0[:, 1] - d["y"])) > 2]
    con = np.array([d["contrast"] for d in det]); dd = np.array([d["d"] for d in det])
    return dict(vis=len(det) / m.sum() * 2500, c25=np.percentile(con, 25), c50=np.median(con), c75=np.percentile(con, 75),
                d50=np.median(dd))

def fmt(tag, ds, tx):
    return (f"{tag:34s} vis {ds['vis']:5.1f} con {ds['c25']:4.1f}/{ds['c50']:4.1f}/{ds['c75']:4.1f} d {ds['d50']:.2f} | "
            f"tex mean {tx['mean']:.4f} >.04 {tx['g04']:.3f} >.08 {tx['g08']:.3f} >.15 {tx['g15']:.3f} >.25 {tx['g25']:.3f}")

small, ps, ts = comic()
COMIC = (detstats(small, ps), tex(small, ps))
COMIC_T = (detstats(small, ts), tex(small, ts))

def setup():
    view, cc, cb, masks = load("back")
    a = view["areas"]["butt_herleft"]
    sup = F.area_masks(a, cb.shape[:2])[0]
    pale = sup & masks["vis_bare"] & (masks["tan"] < 0.3)
    # a rectangle of the pale area under the shorts (mid cheek), well inside the skin
    box = np.zeros_like(pale); box[1000:1090, 640:800] = True
    reg = cv2.erode((pale & box).astype(np.uint8), F.disk(4)).astype(bool)
    tanr = sup & masks["vis_bare"] & (masks["tan"] > 0.7)
    boxt = np.zeros_like(pale); boxt[1150:1230, 590:700] = True
    regt = cv2.erode((tanr & boxt).astype(np.uint8), F.disk(4)).astype(bool)
    return cb, masks, reg, regt

def trial(cb, masks, reg, N, seed=1, cal=None, **kw):
    old = {k: F.CAL[k] for k in (cal or {})}
    F.CAL.update(cal or {})
    dens = np.where(cv2.dilate(reg.astype(np.uint8), F.disk(8)).astype(bool), float(N), 0).astype(np.float32)
    D = F.sample_dots(dens, seed, kind="butt", **kw)
    out, a = F.render(cb, D, masks["vis_bare"], masks["tan"])
    F.CAL.update(old)
    return out, D

if __name__ == "__main__":
    print(fmt("COMIC dbcb_L pale @0.621", *COMIC))
    print(fmt("COMIC dbcb_L tan  @0.621", *COMIC_T))
    cb, masks, reg, regt = setup()
    print("render region px", reg.sum(), regt.sum())
    trials = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [dict(N=40), dict(N=60), dict(N=80)]
    for t in trials:
        N = t.pop("N"); cal = t.pop("cal", None); tag = t.pop("tag", "")
        for r, nm in ((reg, "pale"), (regt, "tan")):
            out, D = trial(cb, masks, r, N, cal=cal, **t)
            print(fmt(f"N{N} {tag} {nm}", detstats(out, r, cb), tex(out, r)))
