#!/usr/bin/env python3
"""detect.py: flag candidate outline / surface defects on any image (census and reviewers).

  python3 detect.py IMAGE --out DIR [--name NAME] [--view front --kind bare] [--skip-protected] [--top 40]
                   [--style style.json] [--no-blotch] [--roi X0 Y0 X1 Y1]

Types (boxes in image pixels):
  jaggy      stair-stepped edge: positional jitter of the outer edge above the OG-calibrated threshold
  wobble     bumps / notches / kinks: curvature jitter, or a 0.8-8 px deviation of the edge from a 31 px local cubic
  gap        figure pixels next to the background with no ink within 2 px (cut / missing outline)
  widthjump  abrupt change of the line width (> threshold over 3 px), or a blob (width > 2x the local median)
  double     a second dark line 2-9 px inside the outline along more than 30 % of a 40 px window
  halo       band-coloured / grey pixels OUTSIDE the black line (>= 1 px beyond its AA edge)
  bandjag    rim band with a jagged inner edge (band-width jitter above threshold)
  streak     a second thin light / dark line running along inside the rim band (doubled band edge) on > 30 % of a window
  blotch     greyish / bluish / purplish colour departures on the skin (smudges, bleeds), not freckles or lines
  speck      small isolated marks in the background
Writes NAME_defects.json, NAME_overlay.png (whole image, coloured boxes) and NAME_crops3x_*.png (top boxes).
"""
import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (TOOLS, _font, background_model, boxes_from_mask, crop_up, gsmooth1d, ink_masks, is_bandlike, labelled_row,
                    load_json, load_mask, load_rgb, luma, save_json, stack_rows, to_u8)
from metrics import chain_metrics, window_stats
from silhouette import analyse, edge_chains

# wobble: max deviation (px) of the sigma-3 edge from a 31 px local cubic; the OG's clean limb lines reach 0.75 at most
WOBBLE_DEV = 0.8
# streak: a band pixel this far (max RGB channel) from the band's median colour; v14's doubled band edges read 15-19,
# a clean re-inked band 2-6
STREAK_DEV = 12.0
COLORS = dict(jaggy=(255, 140, 0), wobble=(230, 0, 0), gap=(0, 200, 255), widthjump=(160, 0, 220), double=(0, 160, 0),
              halo=(0, 90, 255), bandjag=(255, 0, 170), streak=(0, 200, 140), blotch=(120, 70, 0), speck=(90, 90, 90))
DEFAULT_TH = dict(pos=0.094, curv=0.0205, wj=0.168, bj=0.35, wjump=1.0)


def add(found, typ, box, score, **kw):
    x0, y0, x1, y1 = [float(v) for v in box]
    found.append(dict(type=typ, bbox=[round(x0), round(y0), round(x1), round(y1)], score=float(score),
                      cx=round((x0 + x1) / 2, 1), cy=round((y0 + y1) / 2, 1), **kw))


def doubled_frac(img, P, nin, w):
    """Fraction of samples with a second dark run 2-9 px inside the measured line."""
    T = np.arange(0.0, 14.01, 0.5)
    X = P[:, 0:1] + nin[:, 0:1] * T[None]
    Y = P[:, 1:2] + nin[:, 1:2] * T[None]
    from common import bilinear
    L = bilinear(img, X, Y) @ np.array([0.2126, 0.7152, 0.0722])
    out = np.zeros(len(P), bool)
    for k in range(len(P)):
        wk = w[k] if np.isfinite(w[k]) else 3.0
        a = int(np.searchsorted(T, wk + 1.5))
        b = int(np.searchsorted(T, wk + 9.0))
        seg = L[k, a:b]
        if len(seg) < 3:
            continue
        light = seg > 140
        dark = seg < 90
        if light.any() and dark.any() and np.argmax(dark) > np.argmax(light):
            out[k] = True
    return out


def streak_frac(img, P, nin, M):
    """Per sample: True when the rim band holds a light (or dark) streak, i.e. a second thin line along the band
    (the doubled / ragged band edge P2 forbids): band pixels deviating from the band's own colour by > STREAK_DEV."""
    from common import bilinear
    K = len(P)
    out = np.zeros(K, bool)
    t_in, b, cb = M["t_in"], M["b"], M["band_rgb"]
    for k in range(K):
        if not (np.isfinite(t_in[k]) and b[k] >= 3.0 and np.isfinite(cb[k, 0])):
            continue
        if cb[k, 2] < cb[k, 0] - 4:  # only the blue-grey rim band, not warm skin highlights read as a band
            continue
        T = np.arange(t_in[k] + 0.75, t_in[k] + b[k] - 0.75, 0.5)
        if len(T) < 3:
            continue
        C = bilinear(img, P[k, 0] + nin[k, 0] * T, P[k, 1] + nin[k, 1] * T)
        dev = np.abs(C - cb[k]).max(-1)
        out[k] = bool((dev > STREAK_DEV).sum() >= 2)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--out", required=True)
    ap.add_argument("--name")
    ap.add_argument("--view")
    ap.add_argument("--kind")
    ap.add_argument("--skip-protected", action="store_true")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--style", default=os.path.join(TOOLS, "style.json"))
    ap.add_argument("--no-blotch", action="store_true")
    ap.add_argument("--roi", nargs=4, type=float, help="only look inside this box")
    a = ap.parse_args()
    img = load_rgb(a.image)
    H, W, _ = img.shape
    name = a.name or os.path.splitext(os.path.basename(a.image))[0]
    os.makedirs(a.out, exist_ok=True)
    th = dict(DEFAULT_TH)
    if os.path.exists(a.style):
        S = load_json(a.style)
        th.update({k: v for k, v in S.get("thresholds", {}).items() if isinstance(v, (int, float))})
    protect = np.zeros((H, W), bool)
    if a.view and a.kind:
        from masks import protect_mask_path
        p = protect_mask_path(a.view, a.kind)
        if p:
            protect = load_mask(p, img.shape)
    A = analyse(img)
    bgm = A["bg_model"]
    roi = tuple(int(v) for v in a.roi) if a.roi else None
    found = []
    # ---------------- edge-based types
    chains = edge_chains(img, A, roi=roi)
    for c in chains:
        seglen = float(np.hypot(*np.diff(c["pts"], axis=0).T).sum())
        if seglen < 30:
            continue
        m = chain_metrics(img, bgm, c["pts"], c["out"], c["closed"])
        if m is None:
            continue
        P = m["P"]
        # mid-frequency wobble: deviation of the lightly smoothed edge (sigma 3) from a shape-preserving local cubic
        # over 31 px (Savitzky-Golay), so tight but smooth turns (heels, knuckles) are not flagged; bumps and notches
        # narrower than ~25 px are. Chain ends (16 px) are skipped (fit edge effects).
        G3 = gsmooth1d(P, 3.0, c["closed"])
        if len(P) > 31:
            from scipy.signal import savgol_filter
            Gc = savgol_filter(P, 31, 3, axis=0, mode="wrap" if c["closed"] else "interp")
        else:
            Gc = gsmooth1d(P, 12.0, c["closed"])
        dev = np.hypot(*(G3 - Gc).T)
        if not c["closed"]:
            dev[:16] = 0
            dev[-16:] = 0
        w = m["w"]
        wmed = gsmooth1d(np.where(np.isfinite(w), w, np.nanmedian(w)), 25.0)
        dbl = doubled_frac(img, P, m["nin"], w)
        stk = streak_frac(img, P, m["nin"], m["M"])
        for win in window_stats(m):
            sl = slice(win["a"], win["z"])
            box = (P[sl, 0].min() - 4, P[sl, 1].min() - 4, P[sl, 0].max() + 4, P[sl, 1].max() + 4)
            if win["pos"] > th["pos"] * 1.15:
                add(found, "jaggy", box, win["pos"] / th["pos"], pos=round(win["pos"], 3))
            dmax = float(dev[sl].max())
            if win["curv"] > th["curv"] * 1.3 or (WOBBLE_DEV < dmax < 8.0):
                add(found, "wobble", box, max(win["curv"] / th["curv"], dmax / WOBBLE_DEV), curv=round(win["curv"], 4), dev=round(dmax, 2))
            ww = w[sl]
            blob = np.isfinite(ww) & (ww > 2.0 * wmed[sl]) & (ww > 4.5)
            if win["wjump"] > th["wjump"] * 1.2 or blob.mean() > 0.1:
                add(found, "widthjump", box, max(win["wjump"] / th["wjump"], blob.mean() * 10), wjump=round(win["wjump"], 2))
            if win["halo"] > 0.25:
                add(found, "halo", box, win["halo"] * 4, halo_frac=round(win["halo"], 2))
            if win["band_frac"] > 0.3 and win["bj"] > th["bj"] * 1.2:
                add(found, "bandjag", box, win["bj"] / th["bj"], bj=round(win["bj"], 3))
            if dbl[sl].mean() > 0.3:
                add(found, "double", box, dbl[sl].mean() * 3, frac=round(float(dbl[sl].mean()), 2))
            if stk[sl].mean() > 0.3:
                add(found, "streak", box, stk[sl].mean() * 3, frac=round(float(stk[sl].mean()), 2))
    # ---------------- gaps
    fig = ~A["bg"]
    nb = ndi.binary_dilation(A["bg"], structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & fig
    darkmin = ndi.minimum_filter(luma(img), size=5)
    gaps = nb & (darkmin > 100)
    if roi:
        rm = np.zeros((H, W), bool)
        rm[roi[1]:roi[3], roi[0]:roi[2]] = True
        gaps &= rm
    for box in boxes_from_mask(gaps, grow=6, merge=3, min_px=2):
        n = int(gaps[box[1]:box[3], box[0]:box[2]].sum())
        add(found, "gap", box, n, px=n)
    # ---------------- background specks
    sp = A["specks"]
    for box in boxes_from_mask(sp, grow=5, merge=2):
        add(found, "speck", box, 1.0)
    # ---------------- skin blotches
    if not a.no_blotch:
        f = 2
        small = cv2.resize(to_u8(img), (W // f, H // f), interpolation=cv2.INTER_AREA)
        lab = cv2.cvtColor(small, cv2.COLOR_RGB2LAB).astype(np.float32) - np.array([0, 128, 128], np.float32)
        skin = cv2.resize(A["skin"].astype(np.uint8), (W // f, H // f), interpolation=cv2.INTER_NEAREST) > 0
        feat = cv2.resize((A["ink"] | A["band"]).astype(np.uint8), (W // f, H // f), interpolation=cv2.INTER_NEAREST) > 0
        feat = ndi.binary_dilation(feat, iterations=2)
        use = skin & ~feat
        # robust local reference by normalised median-ish smoothing on clean skin only
        ref = np.zeros_like(lab)
        for ch in range(3):
            v = np.where(use, lab[..., ch], 0)
            num = ndi.gaussian_filter(v, 8)
            den = ndi.gaussian_filter(use.astype(np.float32), 8)
            ref[..., ch] = num / np.maximum(den, 1e-4)
        Cp = np.hypot(lab[..., 1], lab[..., 2])
        Cr = np.hypot(ref[..., 1], ref[..., 2])
        score = np.maximum(Cr - Cp, ref[..., 2] - lab[..., 2])
        dL = lab[..., 0] - ref[..., 0]
        bl = use & (score > 4.0) & (dL > -12) & (dL < 8)
        bl = ndi.binary_opening(bl, iterations=1)
        lab_c, n = ndi.label(bl)
        for i, sl in enumerate(ndi.find_objects(lab_c), start=1):
            comp = lab_c[sl] == i
            area = int(comp.sum()) * f * f
            if area < 40 or area > 20000:
                continue
            box = (sl[1].start * f - 4, sl[0].start * f - 4, sl[1].stop * f + 4, sl[0].stop * f + 4)
            if roi and not (roi[0] <= box[0] and box[2] <= roi[2] and roi[1] <= box[1] and box[3] <= roi[3]):
                continue
            add(found, "blotch", box, float(score[sl][comp].mean()), area=area)
    # ---------------- ROI: keep only boxes centred inside it
    if roi:
        found = [d for d in found if roi[0] <= 0.5 * (d["bbox"][0] + d["bbox"][2]) < roi[2]
                 and roi[1] <= 0.5 * (d["bbox"][1] + d["bbox"][3]) < roi[3]]
    # ---------------- protected regions
    for d in found:
        x0, y0, x1, y1 = [int(v) for v in d["bbox"]]
        x0, y0 = max(0, x0), max(0, y0)
        sub = protect[y0:max(y0 + 1, y1), x0:max(x0 + 1, x1)]
        d["in_protected"] = bool(sub.mean() > 0.5) if sub.size else False
    if a.skip_protected:
        found = [d for d in found if not d["in_protected"]]
    # merge overlapping boxes of the same type
    merged = []
    for typ in COLORS:
        items = sorted([d for d in found if d["type"] == typ], key=lambda d: -d["score"])
        m = np.zeros((H, W), np.int32)
        keep = []
        for d in items:
            x0, y0, x1, y1 = [int(v) for v in d["bbox"]]
            x0, y0 = max(0, x0), max(0, y0)
            if m[y0:y1, x0:x1].mean() > 0.6 if m[y0:y1, x0:x1].size else False:
                continue
            m[y0:y1, x0:x1] = 1
            keep.append(d)
        merged += keep
    found = sorted(merged, key=lambda d: (d["type"], -d["score"]))
    counts = {t: sum(1 for d in found if d["type"] == t) for t in COLORS}
    save_json(os.path.join(a.out, f"{name}_defects.json"), dict(image=os.path.abspath(a.image), thresholds=th, counts=counts, defects=found))
    # overlay
    sc = 0.5
    ov = Image.fromarray(to_u8(img)).resize((int(W * sc), int(H * sc)), Image.LANCZOS)
    d = ImageDraw.Draw(ov)
    for it in found:
        x0, y0, x1, y1 = [v * sc for v in it["bbox"]]
        d.rectangle([x0, y0, x1, y1], outline=COLORS[it["type"]], width=2)
    f = _font(14)
    y = 6
    for t, col in COLORS.items():
        d.rectangle([6, y, 20, y + 12], fill=col)
        d.text((24, y - 2), f"{t} ({counts[t]})", fill=(0, 0, 0), font=f)
        y += 18
    ov.save(os.path.join(a.out, f"{name}_overlay.png"))
    # crops of the top boxes (by score, across types)
    top = sorted([x for x in found if not x["in_protected"]], key=lambda d: -d["score"])[:a.top]
    rows = []
    for i in range(0, len(top), 4):
        tiles, labels = [], []
        for it in top[i:i + 4]:
            x0, y0, x1, y1 = it["bbox"]
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            half = max(24, min(60, max(x1 - x0, y1 - y0) / 2 + 8))
            box = (int(max(0, cx - half)), int(max(0, cy - half)), int(min(W, cx + half)), int(min(H, cy + half)))
            tiles.append(crop_up(img, box, 3))
            labels.append(f"{it['type']} {it['score']:.1f} @{int(cx)},{int(cy)}")
        rows.append(labelled_row(tiles, labels))
    sheets = []
    for k in range(0, len(rows), 6):
        p = os.path.join(a.out, f"{name}_crops3x_{k // 6}.png")
        stack_rows(rows[k:k + 6]).save(p)
        sheets.append(p)
    print(f"[{name}] {counts}  -> {a.out}")


if __name__ == "__main__":
    main()
