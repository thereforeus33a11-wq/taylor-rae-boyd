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
                              residual_after_erase=len(F.detect_dots(clean, m, 8, 6)))
    out_stats = dict(view=vname, summary=res["summary"], acceptance=acc,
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
    print("%s: %.1fs, acceptance %d/%d ok" % (vname, time.time() - t0, sum(c["ok"] for c in acc), len(acc)))
    for c in acc:
        if not c["ok"]:
            print("   FAIL", c)
    return out_stats


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    views = argv or ["back", "front", "herleft", "herright"]
    for v in views:
        run(v)


if __name__ == "__main__":
    main(sys.argv[1:])
