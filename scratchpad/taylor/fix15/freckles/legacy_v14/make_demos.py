#!/usr/bin/env python3
"""Demo for every view: erase the v13 body freckles (the face is untouched), apply the shared field to
clothed + bare, and write into demo/:

  <view>_clothed.png, <view>_bare.png       full images (v13 + freckles14)
  <view>_dots.json                          the dot field per area (same field in both images)
  <view>_stats.json                         stats, visible-at-1x numbers, acceptance checks, erase counts
  <view>_density.png                        density map overlay (dots / 50x50 px; iso-lines every 5 / 2)
  <view>_<crop>_{1,2,3}x.png                crops: comic close-up at turnaround scale | v14 clothed |
                                            v14 bare | v13 clothed | v13 bare (shoulders also show the
                                            canon face freckles of the front view at the same scale)
  <view>_butts_{0.4,1}x.png                 whole buttocks (back, profiles): v14 clothed | v14 bare |
                                            v13 clothed | v13 bare, at 0.4x (sheet size) and 1x
  <view>_layer.npz                          the freckle layer (for `freckles14.py unrender`)
  cross_view.json                           profile crescents against the back view's cheeks (+-10%)

Usage: python3 make_demos.py [view ...]     (default: back front herleft herright)
"""
import json
import os
import sys
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import freckles14 as F  # noqa: E402

FIX13 = os.path.normpath(os.path.join(HERE, "..", "..", "fix13"))
UPL = "/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/"
OUT = os.path.join(HERE, "demo")
MAPS = os.path.join(HERE, "maps")
SCALES = {"dbcb6747": 0.621, "3401617f": 0.63}

# crop boxes (x0, y0, x1, y1) in the view image, and the matching comic box at turnaround scale
CROPS = {
    "back": [
        ("butt_herleft", (560, 1010, 830, 1250), ("dbcb6747", (140, 50, 410, 290), False)),
        ("butt_herright", (835, 1010, 1105, 1250), ("dbcb6747", (390, 60, 660, 300), False)),
        ("shoulder_herleft", (555, 430, 725, 710), ("dbcb6747", (150, 40, 320, 320), False)),
        ("shoulder_herright", (950, 430, 1120, 710), ("dbcb6747", (150, 40, 320, 320), False)),
    ],
    "front": [
        ("shoulder_herright", (625, 440, 760, 700), ("dbcb6747", (150, 40, 285, 300), False)),
        ("shoulder_herleft", (975, 440, 1110, 700), ("dbcb6747", (150, 40, 285, 300), False)),
    ],
    "herleft": [
        ("butt", (905, 980, 1065, 1260), ("3401617f", (255, 110, 415, 390), False)),
        ("shoulder", (825, 430, 975, 700), ("dbcb6747", (150, 40, 300, 310), False)),
    ],
    "herright": [
        ("butt", (598, 980, 758, 1260), ("3401617f", (255, 110, 415, 390), True)),
        ("shoulder", (688, 430, 838, 700), ("dbcb6747", (150, 40, 300, 310), False)),
    ],
}
FACE_CENTRE = (820, 305)     # front view, between the two cheek freckle clusters
BUTT_BOX = {"back": (520, 900, 1145, 1300), "herleft": (840, 940, 1090, 1290), "herright": (573, 940, 823, 1290)}
CROSS_TOL = 0.10             # profile crescent (clothed, visible / 50x50) within +-10% of the back cheeks


def grain_ratio(before, clean, removed):
    """High-pass grain (luma std, sigma 1.2) on the repainted pixels vs the untouched skin 3-8 px around
    them: ~1.0 = the erased spots keep the skin's grain (no smooth patches)."""
    if removed.sum() < 50:
        return None
    def hp(img):
        y = img[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
        return y - cv2.GaussianBlur(y, (0, 0), 1.2)
    rem = removed.astype(np.uint8)
    ring = (cv2.dilate(rem, np.ones((17, 17), np.uint8)) > 0) & ~(cv2.dilate(rem, np.ones((7, 7), np.uint8)) > 0)
    # skin only: drop strong edges (ink, garment) from the ring
    g = cv2.Laplacian(cv2.GaussianBlur(clean[..., :3].mean(-1).astype(np.float32), (0, 0), 1.0), cv2.CV_32F)
    ring &= np.abs(g) < 3.0
    h = hp(clean)
    inner = removed & (np.abs(g) < 3.0)
    if ring.sum() < 50 or inner.sum() < 50:
        return None
    return float(h[inner].std() / max(h[ring].std(), 1e-6))


def comic_at_turnaround(key):
    img = F.load_rgb(os.path.join(UPL, key + "-image.png"))
    s = SCALES[key]
    return cv2.resize(img, (round(img.shape[1] * s), round(img.shape[0] * s)), interpolation=cv2.INTER_AREA)


def label_strip(width, text, h=20):
    strip = np.full((h, width, 3), 255, np.uint8)
    scale = 0.42 if width >= 110 else 0.34
    cv2.putText(strip, text, (3, h - 6), cv2.FONT_HERSHEY_SIMPLEX, scale, (30, 30, 30), 1, cv2.LINE_AA)
    return strip


def panel_row(tiles, k):
    cols = []
    for name, t in tiles:
        u = cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST) if k != 1 else t
        cols.append(np.concatenate([label_strip(u.shape[1], name), u], 0))
        cols.append(np.full((cols[-1].shape[0], 6, 3), 255, np.uint8))
    return np.concatenate(cols[:-1], 1)


def density_overlay(img, dens_total, box, vmax):
    x0, y0, x1, y1 = box
    sub = img[y0:y1, x0:x1].astype(np.float32)
    d = dens_total[y0:y1, x0:x1]
    col = cv2.applyColorMap(np.clip(d / vmax * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1]
    ov = np.where((d > 0.2)[..., None], sub * 0.45 + col.astype(np.float32) * 0.55, sub)
    levels = range(5, 80, 5) if vmax > 20 else range(2, 30, 2)
    for lev in levels:
        cnts, _ = cv2.findContours((d >= lev).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(ov, cnts, -1, (255, 255, 255) if lev % 10 == 0 else (40, 40, 40), 1)
    return np.clip(ov, 0, 255).astype(np.uint8)


def run(vname):
    t0 = time.time()
    view = F.load_view(vname)
    cin = F.load_rgb(os.path.join(FIX13, vname, "clothed_v13.png"))
    bin_ = F.load_rgb(os.path.join(FIX13, vname, "bare_v13.png"))
    res = F.apply_view(view, cin, bin_, erase=True, maps_dir=MAPS)
    acc = F.acceptance(view, res, cin, bin_)
    shape = bin_.shape[:2]
    F.save_rgb(res["clothed"], os.path.join(OUT, vname + "_clothed.png"))
    F.save_rgb(res["bare"], os.path.join(OUT, vname + "_bare.png"))
    with open(os.path.join(OUT, vname + "_dots.json"), "w") as f:
        json.dump({k: F.dots_to_json(v) for k, v in res["dots"].items()}, f)
    F.save_layer(os.path.join(OUT, vname + "_layer.npz"), res["layer"])

    # erase bookkeeping: old v13 dots detected inside the supports before / after the erase
    erase_info = {}
    for nm, before, clean, vis in (("clothed", cin, res["clean_clothed"], res["masks"]["vis_clothed"]),
                                   ("bare", bin_, res["clean_bare"], res["masks"]["vis_bare"])):
        sup = np.zeros(shape, bool)
        for a in view["areas"].values():
            sup |= F.area_masks(a, shape)[0]
        m = sup & vis
        erase_info[nm] = dict(removed_px=int(res["removed_" + nm].sum()),
                              v13_dots_detected=len(F.detect_dots(before, m, 8, 6)),
                              residual_after_erase=len(F.detect_dots(clean, m, 8, 6)),
                              grain_ratio=grain_ratio(before, clean, res["removed_" + nm]))
    regs = F.view_regions(view, shape, res["masks"])
    cres_map = {n: float(res["dens"][n][regs[n + ":crescent"] & res["masks"]["vis_clothed"]].mean())
                for n in view["areas"] if (n + ":crescent") in regs and regs[n + ":crescent"].any()}
    out_stats = dict(view=vname, summary=res["summary"], acceptance=acc, crescent_map_mean=cres_map,
                     acceptance_failed=[c for c in acc if not c["ok"]], erase=erase_info, stats=res["stats"],
                     cal=F.CAL)
    with open(os.path.join(OUT, vname + "_stats.json"), "w") as f:
        json.dump(out_stats, f, indent=1, default=float)

    # density overlay of the whole freckled region
    tot = np.zeros(shape, np.float32)
    for d in res["dens"].values():
        tot += d
    ys, xs = np.nonzero(tot > 0.2)
    box = (max(0, xs.min() - 20), max(0, ys.min() - 20), min(shape[1], xs.max() + 20), min(shape[0], ys.max() + 20))
    vmax = 50.0 if tot.max() > 25 else 15.0
    ov = density_overlay(res["bare"], tot, box, vmax)
    F.save_rgb(ov, os.path.join(OUT, vname + "_density.png"))

    # crops next to the comic close-up at the same scale
    comics = {}
    face = F.load_rgb(os.path.join(FIX13, "front", "clothed_v13.png"))
    for cname, (x0, y0, x1, y1), (ckey, (cx0, cy0, cx1, cy1), mirror) in CROPS[vname]:
        if ckey not in comics:
            comics[ckey] = comic_at_turnaround(ckey)
        ref = comics[ckey][cy0:cy1, cx0:cx1]
        if mirror:
            ref = ref[:, ::-1]
        assert ref.shape[:2] == (y1 - y0, x1 - x0), (cname, ref.shape)
        tiles = [("comic %s%s" % (ckey[:4], " (mirr.)" if mirror else ""), ref)]
        if cname.startswith("shoulder"):
            w, h = x1 - x0, y1 - y0
            fx, fy = FACE_CENTRE[0] - w // 2, FACE_CENTRE[1] - h // 2
            tiles.append(("face canon", face[fy:fy + h, fx:fx + w]))
        tiles += [("v14 clothed", res["clothed"][y0:y1, x0:x1]), ("v14 bare", res["bare"][y0:y1, x0:x1]),
                  ("v13 clothed", cin[y0:y1, x0:x1, :3]), ("v13 bare", bin_[y0:y1, x0:x1, :3])]
        for k in (1, 2, 3):
            F.save_rgb(panel_row(tiles, k), os.path.join(OUT, "%s_%s_%dx.png" % (vname, cname, k)))
    if vname in BUTT_BOX:
        x0, y0, x1, y1 = BUTT_BOX[vname]
        tiles = [("v14 clothed", res["clothed"][y0:y1, x0:x1]), ("v14 bare", res["bare"][y0:y1, x0:x1]),
                 ("v13 clothed", cin[y0:y1, x0:x1, :3]), ("v13 bare", bin_[y0:y1, x0:x1, :3])]
        for k, tag in ((0.4, "0.4"), (1.0, "1")):
            cols = []
            for name, t in tiles:
                u = cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else t
                cols.append(np.concatenate([label_strip(u.shape[1], name), u], 0))
                cols.append(np.full((cols[-1].shape[0], 6, 3), 255, np.uint8))
            F.save_rgb(np.concatenate(cols[:-1], 1), os.path.join(OUT, "%s_butts_%sx.png" % (vname, tag)))
    print("%s: %.1fs, acceptance %d/%d ok" % (vname, time.time() - t0, sum(c["ok"] for c in acc), len(acc)))
    for c in acc:
        if not c["ok"]:
            print("   FAIL", c)
    return out_stats


def cross_view():
    """Profile crescents against the mean of the back view's two cheeks: the density map (the field
    itself) within +-10%, and the visible dots / 50x50 in the clothed image within +-10% allowing 2
    Poisson sigma (a profile's crescent is only ~1-2 windows, ~30-40 dots)."""
    def cres(v, area):
        p = os.path.join(OUT, v + "_stats.json")
        if not os.path.exists(p):
            return None
        with open(p) as f:
            j = json.load(f)
        c = j["stats"][area]["visible_1x"]["clothed"]["crescent"]
        return c["mean_per50"], c["detected"], c["area_px"], j.get("crescent_map_mean", {}).get(area)
    back = [cres("back", "butt_herleft"), cres("back", "butt_herright")]
    if None in back:
        return None
    ref = float(np.mean([b[0] for b in back]))
    ref_map = float(np.mean([b[3] for b in back]))
    out = dict(back_cheeks=[b[0] for b in back], back_mean=ref, back_map_mean=ref_map, tolerance=CROSS_TOL,
               profiles={})
    for v in ("herleft", "herright"):
        c = cres(v, "butt")
        if c is not None:
            mean, n, area_px, mp = c
            exp = ref * area_px / F.WIN_AREA
            lo, hi = (1 - CROSS_TOL) * exp, (1 + CROSS_TOL) * exp
            ok_vis = (lo - 2 * np.sqrt(lo)) <= n <= (hi + 2 * np.sqrt(hi))
            ok_map = abs(mp / ref_map - 1) <= CROSS_TOL
            out["profiles"][v] = dict(crescent=mean, detected=n, expected_at_back_density=exp,
                                      ratio_to_back=mean / ref, map_mean=mp, map_ratio_to_back=mp / ref_map,
                                      ok_visible=bool(ok_vis), ok_map=bool(ok_map), ok=bool(ok_vis and ok_map))
    with open(os.path.join(OUT, "cross_view.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("cross-view crescents: back %.1f/%.1f (map %.1f); %s" % (back[0][0], back[1][0], ref_map, ", ".join(
        "%s %.1f (x%.2f, map x%.2f%s)" % (v, d["crescent"], d["ratio_to_back"], d["map_ratio_to_back"],
                                          "" if d["ok"] else " FAIL") for v, d in out["profiles"].items())))
    return out


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    views = argv or ["back", "front", "herleft", "herright"]
    for v in views:
        run(v)
    cross_view()


if __name__ == "__main__":
    main(sys.argv[1:])
