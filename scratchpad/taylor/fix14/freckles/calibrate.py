#!/usr/bin/env python3
"""Measure the comic freckles and convert them to turnaround scale (writes work/cal_measure.json).

Scale factors (turnaround px per close-up px) come from body landmarks, see calibration.md.
Every measurement uses freckles14.detect_dots, the same detector the stats use on renders.
"""
import json
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import freckles14 as F  # noqa: E402

U = "/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/"
FIX13 = os.path.join(HERE, "..", "..", "fix13")

# ---- landmarks -> scale -------------------------------------------------------------------------
# dbcb6747 (rear, both cheeks): cheek width outline->midline. Measured on dark-outline row scans.
#   close-up: left outline x~172 (y 350-450), right outline x~997 (y 350-400), midline x~600 (thigh gap)
#   back v13: left outline x~571-574 (y 1140-1160), right outline x~1081-1085, cleft x~833
#   -> hip width 825 vs 512 px  -> s = 0.621 ; per cheek (412 vs 256) -> 0.621
# 3401617f (side-back, one cheek, same p1 page at the same page scale 1.548 page px / close-up px):
#   thigh width just below the buttock 462-477 px (y 750-800) measured horizontally on a leg tilted
#   ~20 deg -> ~440 px true width; herleft v13 thigh depth below the fold 280 px -> s ~0.61-0.64
# eb06e4b5 (rear from below, p3): hip width outline to outline ~520 px vs 512 -> s ~0.98 (lower detail)
SCALES = {"dbcb6747": 0.621, "3401617f": 0.63, "eb06e4b5": 0.98, "p1": 0.621 / 1.548}

AREAS = {
    # name: (file, scale key, pale polygon, tan polygon, exclude polygons)
    "dbcb_L": ("dbcb6747-image.png", "dbcb6747",
               [(238, 130), (262, 118), (300, 114), (340, 117), (400, 124), (440, 136), (480, 149), (500, 159),
                (520, 171), (540, 190), (558, 230), (578, 287), (588, 340), (590, 372), (578, 368), (562, 330),
                (548, 300), (525, 275), (500, 255), (475, 237), (450, 218), (400, 196), (350, 188), (300, 183),
                (250, 178), (238, 180)],
               [(238, 182), (250, 180), (300, 185), (350, 190), (400, 198), (450, 220), (475, 239), (500, 257),
                (525, 277), (548, 302), (562, 332), (576, 370), (560, 375), (530, 335), (500, 300), (460, 275),
                (420, 258), (370, 248), (300, 240), (240, 236)],
               [[(392, 178), (420, 165), (445, 168), (460, 190), (455, 215), (430, 212), (400, 200)]]),
    "dbcb_R": ("dbcb6747-image.png", "dbcb6747",
               [(745, 356), (780, 328), (820, 296), (860, 264), (880, 240), (900, 224), (924, 208), (944, 200),
                (956, 214), (950, 240), (930, 262), (905, 276), (880, 290), (855, 305), (835, 322), (800, 345),
                (770, 365), (745, 372)],
               [(955, 214), (972, 254), (984, 302), (975, 320), (950, 300), (920, 300), (890, 318), (860, 340),
                (840, 345), (835, 322), (855, 305), (880, 290), (905, 276), (930, 262), (950, 240)],
               [[(915, 212), (935, 205), (942, 230), (935, 262), (918, 262)]]),
    "3401": ("3401617f-image.png", "3401617f",
             None,   # pale = top band by colour (below)
             [(410, 260), (470, 250), (540, 255), (600, 280), (650, 340), (665, 420), (655, 520), (635, 600),
              (600, 640), (520, 640), (450, 600), (400, 520), (390, 400), (395, 300)],
             [[(480, 460), (520, 450), (545, 520), (520, 600), (480, 610)]]),   # the big sheen highlight
}


def page_poly(poly, s=1.548, ox=-3, oy=1595):
    return [(s * x + ox, s * y + oy) for (x, y) in poly]


def area_masks(name):
    f, sk, pale_poly, tan_poly, excl = AREAS[name]
    img = F.load_rgb(U + f)
    H, W = img.shape[:2]
    skin = F.skin_mask(img)
    L = F.lum(img)
    hi = cv2.morphologyEx(L, cv2.MORPH_CLOSE, F.disk(7)) > 225
    ex = np.zeros((H, W), bool)
    for e in excl:
        ex |= F.poly_mask((H, W), e)
    tanm = F.poly_mask((H, W), tan_poly) & skin & ~hi & ~ex
    if pale_poly is None:
        a = img.astype(np.float32)
        cl = np.dstack([cv2.morphologyEx(a[..., c], cv2.MORPH_CLOSE, F.disk(7)) for c in range(3)])
        gr = cl[..., 1] / np.maximum(cl[..., 0], 1)
        yy = np.mgrid[0:H, 0:W][0]
        palem = tanm & (gr >= 0.745) & (yy < 330)
        tanm = tanm & ~palem & ~((gr >= 0.745))
    else:
        palem = F.poly_mask((H, W), pale_poly) & skin & ~hi & ~ex
        tanm &= ~palem
    return img, palem, tanm, SCALES[sk]


def summarize(dots, scale, mask_pale, mask_tan, label):
    """dots: detected at the image's own resolution; scale: turnaround px per image px."""
    out = {}
    H, W = mask_pale.shape
    for which, m in (("pale", mask_pale), ("tan", mask_tan)):
        sel = [d for d in dots if m[min(H - 1, int(d["y"])), min(W - 1, int(d["x"]))]]
        if not sel:
            out[which] = None
            continue
        dd = np.array([d["d"] for d in sel]) * scale
        con = np.array([d["contrast"] for d in sel])
        core = np.array([d["core"] for d in sel])
        bg = np.array([d["bg"] for d in sel])
        mult = core / np.maximum(bg, 1)
        xy = np.array([[d["x"], d["y"]] for d in sel])
        area = float(m.sum())
        cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        per = float(sum(cv2.arcLength(c, True) for c in cnts))
        nn, j = F._nn(xy)
        dn = np.array([d["d"] for d in sel])
        touch = float((nn <= dn / 2 + dn[j] / 2 + 0.6 / scale).mean()) if len(sel) > 1 else None
        win = int(round(50 / scale))
        wd = F.window_density(xy, m, win=win, step=max(2, win // 10), min_cover=0.6)
        # darkness order: the 20% darkest cores, the median and the faintest 20%
        L = core @ np.array([0.299, 0.587, 0.114])
        o = np.argsort(L)
        k = max(1, len(o) // 5)
        out[which] = dict(
            n=len(sel), area_tpx=area * scale * scale,
            mean_per50=len(sel) / area * (win * win),
            win_max=wd["max"], win_p90=wd["p90"], win_median=wd["median"], win_at=wd["at"],
            d_median=float(np.median(dd)), d_p10=float(np.percentile(dd, 10)), d_p90=float(np.percentile(dd, 90)),
            d_max=float(dd.max()),
            contrast_median=float(np.median(con)), contrast_p90=float(np.percentile(con, 90)),
            core_dark=core[o[:k]].mean(0).round(1).tolist(), core_median=np.median(core, 0).round(1).tolist(),
            core_faint=core[o[-k:]].mean(0).round(1).tolist(), bg_median=np.median(bg, 0).round(1).tolist(),
            mult_dark=mult[o[:k]].mean(0).round(3).tolist(), mult_median=np.median(mult, 0).round(3).tolist(),
            mult_faint=mult[o[-k:]].mean(0).round(3).tolist(),
            clark_evans=F.clark_evans(xy, area, per), touching_share=touch,
            nn_median_tpx=float(np.median(nn)) * scale,
        )
    return out


def main():
    res = {"scales": SCALES, "areas": {}}
    for name in AREAS:
        img, pale, tan, s = area_masks(name)
        # native resolution: dots up to ~14 px across
        dots = F.detect_dots(img, pale | tan, min_contrast=12, max_d=12, pre_blur=1.0)
        native = summarize(dots, s, pale, tan, name)
        # downscaled to turnaround scale, detected the way renders are checked
        Ws, Hs = int(round(img.shape[1] * s)), int(round(img.shape[0] * s))
        small = cv2.resize(img, (Ws, Hs), interpolation=cv2.INTER_AREA)
        ps = cv2.resize(pale.astype(np.uint8), (Ws, Hs), interpolation=cv2.INTER_NEAREST).astype(bool)
        ts = cv2.resize(tan.astype(np.uint8), (Ws, Hs), interpolation=cv2.INTER_NEAREST).astype(bool)
        ps = cv2.erode(ps.astype(np.uint8), F.disk(1)).astype(bool)
        ts = cv2.erode(ts.astype(np.uint8), F.disk(1)).astype(bool)
        dots_s = F.detect_dots(small, ps | ts, min_contrast=8, max_d=6)
        down = summarize(dots_s, 1.0, ps, ts, name)
        res["areas"][name] = dict(native=native, at_turnaround=down)
        print("==", name, "scale", s)
        for lab, r in (("native", native), ("down", down)):
            for which in ("pale", "tan"):
                v = r[which]
                if v is None:
                    continue
                print("  %-6s %-4s n=%4d per50 mean %.1f max %.1f p90 %.1f | d med %.2f p90 %.2f max %.2f | con %.0f | CE %.2f touch %.2f | core med %s dark %s faint %s bg %s" % (
                    lab, which, v["n"], v["mean_per50"], v["win_max"], v["win_p90"], v["d_median"], v["d_p90"], v["d_max"],
                    v["contrast_median"], v["clark_evans"], v["touching_share"] or 0, v["core_median"], v["core_dark"], v["core_faint"], v["bg_median"]))
    # page p1 (higher resolution source of dbcb6747): left crescent
    P = F.load_rgb(U + "9a2d88df-image.jpg")
    f, sk, pp, tp, ex = AREAS["dbcb_L"]
    H, W = P.shape[:2]
    skin = F.skin_mask(P)
    exm = F.poly_mask((H, W), page_poly(ex[0]))
    pale = F.poly_mask((H, W), page_poly(pp)) & skin & ~exm
    tan = F.poly_mask((H, W), page_poly(tp)) & skin & ~exm & ~pale
    s = SCALES["p1"]
    dots = F.detect_dots(P, pale | tan, min_contrast=14, max_d=18, pre_blur=1.5)
    native = summarize(dots, s, pale, tan, "p1_L")
    Ws, Hs = int(round(W * s)), int(round(H * s))
    small = cv2.resize(P, (Ws, Hs), interpolation=cv2.INTER_AREA)
    ps = cv2.erode(cv2.resize(pale.astype(np.uint8), (Ws, Hs), interpolation=cv2.INTER_NEAREST), F.disk(1)).astype(bool)
    ts = cv2.erode(cv2.resize(tan.astype(np.uint8), (Ws, Hs), interpolation=cv2.INTER_NEAREST), F.disk(1)).astype(bool)
    down = summarize(F.detect_dots(small, ps | ts, min_contrast=8, max_d=6), 1.0, ps, ts, "p1_L")
    res["areas"]["p1_L"] = dict(native=native, at_turnaround=down)
    print("== p1_L (page)")
    for lab, r in (("native", native), ("down", down)):
        for which in ("pale", "tan"):
            v = r[which]
            if v is None:
                continue
            print("  %-6s %-4s n=%4d per50 mean %.1f max %.1f p90 %.1f | d med %.2f p90 %.2f max %.2f | con %.0f | CE %.2f touch %.2f | core med %s dark %s faint %s bg %s" % (
                lab, which, v["n"], v["mean_per50"], v["win_max"], v["win_p90"], v["d_median"], v["d_p90"], v["d_max"],
                v["contrast_median"], v["clark_evans"], v["touching_share"] or 0, v["core_median"], v["core_dark"], v["core_faint"], v["bg_median"]))

    # face freckles of front clothed v13 (colour reference)
    fr = F.load_rgb(os.path.join(FIX13, "front", "clothed_v13.png"))
    H, W = fr.shape[:2]
    cheeks = F.poly_mask((H, W), [(735, 285), (800, 285), (800, 330), (735, 330)]) | \
        F.poly_mask((H, W), [(830, 280), (905, 280), (905, 330), (830, 330)])
    fd = F.detect_dots(fr, cheeks & F.skin_mask(fr), min_contrast=10, max_d=5)
    core = np.array([d["core"] for d in fd])
    bg = np.array([d["bg"] for d in fd])
    L = core @ np.array([0.299, 0.587, 0.114])
    o = np.argsort(L)
    k = max(1, len(o) // 5)
    res["face"] = dict(n=len(fd), d_median=float(np.median([d["d"] for d in fd])),
                       d_p90=float(np.percentile([d["d"] for d in fd], 90)),
                       core_dark=core[o[:k]].mean(0).round(1).tolist(), core_median=np.median(core, 0).round(1).tolist(),
                       core_faint=core[o[-k:]].mean(0).round(1).tolist(), bg_median=np.median(bg, 0).round(1).tolist(),
                       mult_median=np.median(core / bg, 0).round(3).tolist())
    print("== face", json.dumps(res["face"]))
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    with open(os.path.join(HERE, "work", "cal_measure.json"), "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
