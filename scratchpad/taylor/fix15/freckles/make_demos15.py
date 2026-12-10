#!/usr/bin/env python3
"""v15 demo on the latest v14 clean images of all four views. Writes into demo/:

  in/<view>_{clothed,bare}.png + in/manifest.json   the input snapshot (copied from fix14, with sha256)
  <view>_clothed_v15demo.png, <view>_bare_v15demo.png   full images, one layer in both
  <view>_dots.json, <view>_layer.npz, <view>_map.npy     the field, the layer (for `unrender`), the map
  <view>_stats.json                                      stats, per-zone densities, acceptance checks
  <view>_density.png                                     map overlay (dots / 50x50; contours every 10)
  crops/<view>_<crop>_{1x,3x}.png                        comic (same scale) | v15 clothed | v15 bare | clean bare
  densities.json                                         per-zone map / drawn densities, all views
  crossview.json                                         cross-view checks
  acceptance_summary.json                                every check, every view

  crops/<view>_hand_<part>_{1x,3x}.png                   each visible hand: v15 bare | clean bare

Usage: python3 make_demos15.py [--refresh] [--hand-factor X] [--w-crop W] [view ...]
  (default: front back herleft herright, hand factor 1.4 and W_crop 80: the RULES_V15 rev 2 run, G4 (c)
  and G3 (b))
  --refresh   re-copy the inputs from fix14 (otherwise the snapshot in demo/in is reused)
"""
import hashlib
import json
import os
import shutil
import sys
import time

import cv2
import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import freckles15 as F  # noqa: E402

FIX14 = os.path.normpath(os.path.join(HERE, "..", "..", "fix14"))
UPL = "/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/"
OUT = os.path.join(HERE, "demo")
IN = os.path.join(OUT, "in")
CROPS_DIR = os.path.join(OUT, "crops")
VIEWS = ["front", "back", "herleft", "herright"]

# the latest v14 clean images (no body freckles) of each view, read-only
INPUTS = {
    "front": ("front/repose2/freck/clothed_clean.png", "front/repose2/freck/bare_clean.png"),
    # the clean pair of the v14 back final (clothed_v14 / bare_v14 = stages2 C_t07 / B_t07 minus their v14b
    # freckles; RULES_V15 1.1). r1: the first v15 demo used the older back/work pair (22:17, v14a)
    "back": ("back/stages2/C_t06g.png", "back/stages2/B_t06g.png"),
    "herleft": ("herleft/clothed_clean_v14.png", "herleft/bare_clean_v14.png"),
    "herright": ("herright/clothed_clean_v14.png", "herright/bare_clean_v14.png"),
}

# comic image -> turnaround scale
COMIC = {
    "dbcb6747": dict(file="dbcb6747-image.png", scale=0.621,
                     how="rear close-up: hip width 825 px vs 512 px on the back view (calibration.md)"),
    "3401617f": dict(file="3401617f-image.png", scale=0.63,
                     how="side-back close-up: thigh depth below the buttock (calibration.md)"),
    "9a2d88df": dict(file="9a2d88df-image.jpg", scale=0.80,
                     how="page p1 standing figure: navel gem to shorts button 253 px vs 202 px on the front view "
                         "(approximate: the comic torso is drawn longer)"),
    "6df88b20": dict(file="6df88b20-image.png", scale=1.31,
                     how="bike panel: navel gem to shorts button 154 px vs 202 px on the front view (approximate)"),
}

# (name, view box x0 y0 x1 y1, (comic key, comic box at turnaround scale, mirror))
CROPS = {
    "back": [
        ("butt_thighs_herleft", (560, 1010, 830, 1450), ("dbcb6747", (140, 50, 410, 490), False)),
        ("butt_thighs_herright", (835, 1010, 1105, 1450), ("dbcb6747", (390, 60, 660, 500), False)),
        ("arm_herleft", (420, 700, 600, 1000), None),
        ("shin_herleft", (590, 1780, 750, 2080), None),
    ],
    "front": [
        ("arm_herright", (430, 700, 630, 940), ("9a2d88df", (1170, 440, 1370, 680), False)),
        ("thigh_front_herright", (585, 1180, 785, 1480), ("6df88b20", (820, 1180, 1020, 1480), False)),
        ("shin_herright", (600, 1780, 760, 2080), ("6df88b20", (770, 1640, 930, 1940), False)),
    ],
    "herleft": [
        ("butt_thighs", (900, 980, 1070, 1400), ("3401617f", (255, 110, 425, 530), False)),
        ("thigh_front", (690, 1180, 890, 1480), ("6df88b20", (820, 1180, 1020, 1480), False)),
    ],
    "herright": [
        ("butt_thighs", (594, 980, 764, 1400), ("3401617f", (255, 110, 425, 530), True)),
    ],
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def snapshot(refresh=False):
    os.makedirs(IN, exist_ok=True)
    man_p = os.path.join(IN, "manifest.json")
    if os.path.exists(man_p) and not refresh:
        with open(man_p) as f:
            return json.load(f)
    man = {}
    for v, (c, b) in INPUTS.items():
        for kind, rel in (("clothed", c), ("bare", b)):
            src = os.path.join(FIX14, rel)
            dst = os.path.join(IN, "%s_%s.png" % (v, kind))
            shutil.copyfile(src, dst)
            man["%s_%s" % (v, kind)] = dict(source=src, sha256=sha256(dst),
                                            source_mtime=time.strftime("%Y-%m-%d %H:%M:%S",
                                                                       time.localtime(os.path.getmtime(src))))
    with open(man_p, "w") as f:
        json.dump(man, f, indent=1)
    return man


_comic_cache = {}


def comic_scaled(key):
    if key not in _comic_cache:
        c = COMIC[key]
        img = F.load_rgb(os.path.join(UPL, c["file"]))[..., :3]
        s = c["scale"]
        interp = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
        _comic_cache[key] = cv2.resize(img, (round(img.shape[1] * s), round(img.shape[0] * s)), interpolation=interp)
    return _comic_cache[key]


def label_strip(width, text, h=20):
    strip = np.full((h, width, 3), 255, np.uint8)
    scale = 0.42 if width >= 140 else 0.34
    cv2.putText(strip, text, (3, h - 6), cv2.FONT_HERSHEY_SIMPLEX, scale, (30, 30, 30), 1, cv2.LINE_AA)
    return strip


def panel_row(tiles, k):
    cols = []
    for name, t in tiles:
        u = cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST) if k != 1 else t
        cols.append(np.concatenate([label_strip(u.shape[1], name), u], 0))
        cols.append(np.full((cols[-1].shape[0], 6, 3), 255, np.uint8))
    return np.concatenate(cols[:-1], 1)


def density_overlay(img, dens, vmax=100.0):
    H, W = dens.shape
    ys, xs = np.nonzero(dens > 0.2)
    x0, y0 = max(0, xs.min() - 20), max(0, ys.min() - 20)
    x1, y1 = min(W, xs.max() + 20), min(H, ys.max() + 20)
    sub = img[y0:y1, x0:x1].astype(np.float32)
    d = dens[y0:y1, x0:x1]
    col = cv2.applyColorMap(np.clip(d / vmax * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1]
    ov = np.where((d > 0.2)[..., None], sub * 0.45 + col.astype(np.float32) * 0.55, sub)
    for lev in range(10, 100, 10):
        cnts, _ = cv2.findContours((d >= lev).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(ov, cnts, -1, (255, 255, 255) if lev % 20 == 0 else (40, 40, 40), 1)
    return np.clip(ov, 0, 255).astype(np.uint8)


def run(vname):
    t0 = time.time()
    view = F.load_view(vname)
    cin = F.load_rgb(os.path.join(IN, vname + "_clothed.png"))[..., :3]
    bin_ = F.load_rgb(os.path.join(IN, vname + "_bare.png"))[..., :3]
    res = F.apply_view15(view, cin, bin_)
    st = F.stats15(view, res, detect=True)
    acc = F.acceptance15(view, res, st)
    st["acceptance"] = acc
    st["acceptance_failed"] = [c for c in acc if not c["ok"]]
    F.save_rgb(res["clothed"], os.path.join(OUT, vname + "_clothed_v15demo.png"))
    F.save_rgb(res["bare"], os.path.join(OUT, vname + "_bare_v15demo.png"))
    with open(os.path.join(OUT, vname + "_dots.json"), "w") as f:
        json.dump(F.dots_to_json(res["dots"]), f)
    F.save_layer(os.path.join(OUT, vname + "_layer.npz"), res["layer"], res["masks"], res)
    np.save(os.path.join(OUT, vname + "_map.npy"), res["dens"].astype(np.float32))
    with open(os.path.join(OUT, vname + "_stats.json"), "w") as f:
        json.dump(st, f, indent=1, default=float)
    F.save_rgb(density_overlay(res["bare"], res["dens"]), os.path.join(OUT, vname + "_density.png"))
    os.makedirs(CROPS_DIR, exist_ok=True)
    for cname, (x0, y0, x1, y1), comic in CROPS.get(vname, []):
        tiles = []
        if comic is not None:
            ckey, (cx0, cy0, cx1, cy1), mirror = comic
            ref = comic_scaled(ckey)[cy0:cy1, cx0:cx1]
            if mirror:
                ref = ref[:, ::-1]
            assert ref.shape[:2] == (y1 - y0, x1 - x0), (cname, ref.shape)
            tiles.append(("comic %s x%.2f%s" % (ckey[:4], COMIC[ckey]["scale"], " mirr" if mirror else ""), ref))
        tiles += [("v15 clothed", res["clothed"][y0:y1, x0:x1]), ("v15 bare", res["bare"][y0:y1, x0:x1]),
                  ("v14 clean bare", bin_[y0:y1, x0:x1])]
        for k in (1, 3):
            F.save_rgb(panel_row(tiles, k), os.path.join(CROPS_DIR, "%s_%s_%dx.png" % (vname, cname, k)))
    print("%s: %.0fs, acceptance %d/%d ok" % (vname, time.time() - t0, sum(c["ok"] for c in acc), len(acc)),
          flush=True)
    for c in acc:
        if not c["ok"]:
            print("   FAIL", c)
    # the hands (G4): wrist to fingertips of each arm part
    lab = res["dd"]["parts"]["label"]
    yy = np.arange(lab.shape[0])[:, None]
    for i, p in enumerate(view["parts"]):
        if p["kind"] != "arm":
            continue
        m = (lab == i + 1) & (yy >= p["levels"]["y_wrist"] - 40)
        if m.sum() < 500:
            continue
        ys, xs = np.nonzero(m)
        x0, x1, y0, y1 = max(xs.min() - 8, 0), xs.max() + 9, max(ys.min() - 8, 0), ys.max() + 9
        tiles = [("v15 bare hf %.1f" % res["params"]["hand_factor"], res["bare"][y0:y1, x0:x1]),
                 ("clean bare", bin_[y0:y1, x0:x1])]
        for k in (1, 3):
            F.save_rgb(panel_row(tiles, k), os.path.join(CROPS_DIR, "%s_hand_%s_%dx.png" % (vname, p["name"], k)))
    return st


def densities(all_st):
    out = {}
    for v, st in all_st.items():
        z = {k: dict(map_mean=e["map_mean"], map_smooth_mean=e["map_smooth_mean"], drawn_per50=e["drawn_per50"],
                     xview_map_mean=e["xview_map_mean"], patch_share=e["patch_share"], area_px=e["area_px"])
             for k, e in st["zones"].items()}
        r = {}
        for k, e in st["regions"].items():
            r[k] = dict(map_mean=e["map_mean"], drawn_per50=e["drawn_per50"])
            for img in ("bare", "clothed"):
                vv = e.get("visible_1x_" + img)
                if vv:
                    r[k]["visible_1x_" + img] = vv["mean_per50"]
        out[v] = dict(zones=z, regions=r, levels=st["levels"], thresholds=st["thresholds"],
                      n_dots=st["n_dots"], drawn_bare=st["drawn_bare"], drawn_clothed=st["drawn_clothed"])
    return out


def main(argv):
    refresh = "--refresh" in argv
    argv = list(argv)
    for flag, key, default in (("--hand-factor", "hand_factor", 1.4), ("--w-crop", "W_crop", None)):
        if flag in argv:
            j = argv.index(flag)
            F.V15[key] = float(argv[j + 1])
            del argv[j:j + 2]
        elif default is not None:
            F.V15[key] = default
    views = [a for a in argv if not a.startswith("--")] or VIEWS
    os.makedirs(OUT, exist_ok=True)
    man = snapshot(refresh)
    all_st = {}
    for v in views:
        all_st[v] = run(v)
    # the other views' stats from an earlier run, for the cross-view checks
    for v in VIEWS:
        if v not in all_st and os.path.exists(os.path.join(OUT, v + "_stats.json")):
            with open(os.path.join(OUT, v + "_stats.json")) as f:
                all_st[v] = json.load(f)
    maps = {v: np.load(os.path.join(OUT, v + "_map.npy")) for v in ("herleft", "herright")
            if os.path.exists(os.path.join(OUT, v + "_map.npy"))}
    cv = F.crossview(all_st, maps)
    with open(os.path.join(OUT, "crossview.json"), "w") as f:
        json.dump(cv, f, indent=1)
    with open(os.path.join(OUT, "densities.json"), "w") as f:
        json.dump(densities(all_st), f, indent=1, default=float)
    summ = dict(inputs=man, comic_scales=COMIC, params=F.run_params(),
                views={v: dict(checks=len(s["acceptance"]), failed=[c["name"] for c in s["acceptance"] if not c["ok"]])
                       for v, s in all_st.items()},
                crossview=dict(checks=len(cv), failed=[c["name"] for c in cv if not c["ok"]]))
    with open(os.path.join(OUT, "acceptance_summary.json"), "w") as f:
        json.dump(summ, f, indent=1)
    nbad = sum(len(s["failed"]) for s in summ["views"].values()) + len(summ["crossview"]["failed"])
    print("crossview: %d checks, %d failed" % (len(cv), len(summ["crossview"]["failed"])))
    print("ALL CHECKS PASS" if nbad == 0 else "%d checks FAILED" % nbad)
    return 0 if nbad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
