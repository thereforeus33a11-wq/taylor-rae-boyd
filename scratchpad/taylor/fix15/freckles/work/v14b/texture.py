"""Texture statistics: comic (dbcb her-left at 0.621) vs a render, pale crescent and tan below."""
import sys, pickle, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
import calibrate as C

def dstats(img, m, tag):
    L = F.lum(img)
    bg = cv2.medianBlur(np.clip(np.round(L), 0, 255).astype(np.uint8), 11).astype(np.float32)
    d = np.clip(1 - L / np.maximum(bg, 1), -0.2, 1)[m]
    p = np.percentile(d, [50, 80, 90, 95, 98, 99])
    print(f"{tag:34s} n_px={m.sum():6d} mean={d.mean():.4f} p50/80/90/95/98/99=" + "/".join("%.3f" % v for v in p)
          + "  >.04 %.3f >.08 %.3f >.15 %.3f >.25 %.3f" % tuple((d > t).mean() for t in (0.04, 0.08, 0.15, 0.25)))
    return d

def comic():
    img, pale, tan, s = C.area_masks("dbcb_L")
    Ws, Hs = int(round(img.shape[1] * s)), int(round(img.shape[0] * s))
    small = cv2.resize(img, (Ws, Hs), interpolation=cv2.INTER_AREA)
    ps = cv2.erode(cv2.resize(pale.astype(np.uint8), (Ws, Hs), interpolation=cv2.INTER_NEAREST), F.disk(2)).astype(bool)
    ts = cv2.erode(cv2.resize(tan.astype(np.uint8), (Ws, Hs), interpolation=cv2.INTER_NEAREST), F.disk(2)).astype(bool)
    return small, ps, ts

def render_masks(img_c, R, area="butt_herleft"):
    sh = img_c.shape[:2]
    a = R['view']['areas'][area]
    sup = F.poly_mask(sh, a['support']) & R['vis_clothed']
    sup = cv2.erode(sup.astype(np.uint8), F.disk(2)).astype(bool)
    pale = sup & (R['tan'] < 0.3)
    dp = F.edt(pale)
    tan = sup & (R['tan'] > 0.7) & (dp < 35)
    return pale, tan

if __name__ == "__main__":
    small, ps, ts = comic()
    dstats(small, ps, "comic dbcb_L pale @0.621")
    dstats(small, ts, "comic dbcb_L tan  @0.621")
    for p in sys.argv[1:]:
        R = pickle.load(open(FR + "/check_look/run/back.pkl", "rb"))
        img = F.load_rgb(p)
        for area in ("butt_herleft", "butt_herright"):
            pm, tm = render_masks(img, R, area)
            dstats(img, pm, p.split('/')[-1][:16] + " " + area[5:] + " pale")
            dstats(img, tm, p.split('/')[-1][:16] + " " + area[5:] + " tan")
        cl = R['clean_clothed']
        pm, tm = render_masks(img, R)
        dstats(cl, pm, "clean (no dots) pale")
