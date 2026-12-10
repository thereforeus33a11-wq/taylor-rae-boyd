#!/usr/bin/env python3
"""measure_style.py: measure the line style on the 8 v14 bases and the OG (af7a4a11) -> style.json.

  python3 measure_style.py [--out tools/style.json] [--only front_bare,og]

Per image: ink core colour, line width (median, lit vs shadow side, image-left vs image-right, by contour
curvature), outer edge 10-90 % rise, rim band colour / width / side (inside vs outside = halo), fringe,
taper profile at free stroke ends, and the jitter distributions (pos / curvature / width / band) that
gate.py and detect.py use as thresholds (calibrated on the OG's clean silhouette lines).
"""
import argparse
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (OG, TOOLS, KINDS, VIEWS, background_model, base_path, ink_masks, load_rgb, luma, save_json, LUMA)
from metrics import chain_metrics, sky_background, summarize, window_stats
from silhouette import edge_chains, skeleton_branches


def taper_profile(img, max_len=16):
    """Stroke width vs distance from free stroke ends (internal strokes), as integrated ink coverage across the
    stroke (so 1-2 px tips are measured to a fraction of a pixel, unlike a distance transform)."""
    from common import bilinear
    core, ink, _ = ink_masks(img)
    brs = skeleton_branches(ink, min_len=20)
    H, W = ink.shape
    L_ink = float(np.median(luma(img[core]))) if core.any() else 15.0
    T = np.arange(-6.0, 6.01, 0.25)
    prof = []
    for b in brs:
        b = np.asarray(b, float)
        for end in (b[:max_len + 3], b[::-1][:max_len + 3]):
            if len(end) < max_len + 3:
                continue
            x, y = end[0, 0], end[0, 1]
            t = end[0] - end[3]
            t = t / max(np.hypot(*t), 1e-6)
            beyond = [luma(img[min(H - 1, max(0, int(round(y + t[1] * d)))), min(W - 1, max(0, int(round(x + t[0] * d))))][None])[0]
                      for d in (2, 3, 4)]
            if min(beyond) < 110:  # not a free end (runs on into other ink)
                continue
            row = []
            for i in range(max_len):
                tg = end[min(i + 2, len(end) - 1)] - end[max(i - 2, 0)]
                tg = tg / max(np.hypot(*tg), 1e-6)
                n = np.array([-tg[1], tg[0]])
                q = end[i][None] + n[None] * T[:, None]
                l = bilinear(img, q[:, 0], q[:, 1]) @ LUMA
                lbg = float(np.median(np.concatenate([l[:5], l[-5:]])))
                if lbg - L_ink < 40:
                    row = None
                    break
                row.append(float(np.clip((lbg - l) / (lbg - L_ink), 0, 1).sum() * 0.25))
            if row:
                prof.append(row)
    if not prof:
        return None
    P = np.array(prof)
    return dict(n=len(P), note="width (px, ink coverage) at 0..15 px from the free tip", mean=np.round(P.mean(0), 2).tolist(),
                p50=np.round(np.median(P, 0), 2).tolist())


# clean OG silhouette lines used to calibrate the jitter thresholds (legs and forearms; no hair, hands, feet)
OG_CLEAN_BOXES = [(520, 1150, 1100, 2330), (380, 520, 640, 1000), (1000, 520, 1300, 1000)]


def in_boxes(x, y, boxes):
    return any(b[0] <= x < b[2] and b[1] <= y < b[3] for b in boxes)


def measure_image(name, img, sky=False, min_len=60, clean_boxes=None):
    if sky:
        bgm, bgmask = sky_background(img)
        A = dict(bg_model=bgm, bg_tol=22.0, bg_chroma=255.0)
        tol, chm = 22.0, 255.0
    else:
        bgm, bgmask, noise = background_model(img)
        A = dict(bg_model=bgm)
        tol, chm = 4.5, 8.0
    chains = edge_chains(img, A)
    allw = []
    cleanw = []
    rows = dict(w=[], b=[], halo=[], rise=[], fillL=[], x=[], curv=[], band_rgb=[], core=[])
    for c in chains:
        seglen = float(np.hypot(*np.diff(c["pts"], axis=0).T).sum())
        if seglen < min_len:
            continue
        m = chain_metrics(img, bgm, c["pts"], c["out"], c["closed"], bg_tol=tol, bg_chroma=chm)
        if m is None:
            continue
        ws = window_stats(m)
        allw += ws
        if clean_boxes:
            cleanw.extend([w_ for w_ in ws if in_boxes(w_["cx"], w_["cy"], clean_boxes)])
        M = m["M"]
        rows["w"].append(m["w"])
        rows["b"].append(m["b"])
        rows["halo"].append(m["halo"])
        rows["rise"].append(m["rise"])
        qi = m["P"] + m["nin"] * (M["tci"][:, None] + 1.5)
        from common import bilinear
        rows["fillL"].append(bilinear(img, qi[:, 0], qi[:, 1]) @ LUMA)
        rows["x"].append(m["P"][:, 0])
        rows["curv"].append(m["curv"] * np.sign(1))
        rows["band_rgb"].append(M["band_rgb"])
        # ink core colour: sample at the middle of the measured line
        tm = 0.5 * (M["t_out"] + np.where(np.isfinite(M["t_in"]), M["t_in"], 2.0))
        q = m["P"] + m["nin"] * tm[:, None]
        xs = np.clip(np.rint(q[:, 0]).astype(int), 0, img.shape[1] - 1)
        ys = np.clip(np.rint(q[:, 1]).astype(int), 0, img.shape[0] - 1)
        rows["core"].append(img[ys, xs])
    if not rows["w"]:
        return dict(name=name, error="no chains")
    w = np.concatenate(rows["w"])
    b = np.concatenate(rows["b"])
    halo = np.concatenate(rows["halo"])
    rise = np.concatenate(rows["rise"])
    fillL = np.concatenate(rows["fillL"])
    xx = np.concatenate(rows["x"])
    core = np.concatenate(rows["core"])
    brgb = np.concatenate(rows["band_rgb"])
    ok = np.isfinite(w) & (w > 0.6) & (w < 14)
    # lit vs shadow side: interior luma next to the line (terciles)
    lo, hi = np.percentile(fillL[ok], [33, 67])
    cx = np.median(xx)
    corel = core @ LUMA
    dark_core = core[corel <= np.percentile(corel, 30)]
    bok = np.isfinite(brgb[:, 0])
    res = dict(
        name=name,
        n_samples=int(ok.sum()),
        ink_core_rgb=np.round(np.median(dark_core, 0), 1).tolist(),
        width=dict(p10=float(np.percentile(w[ok], 10)), p50=float(np.median(w[ok])), p90=float(np.percentile(w[ok], 90)),
                   lit_side=float(np.median(w[ok & (fillL >= hi)])), shadow_side=float(np.median(w[ok & (fillL <= lo)])),
                   image_left=float(np.median(w[ok & (xx < cx)])), image_right=float(np.median(w[ok & (xx >= cx)]))),
        rise_10_90=dict(p25=float(np.nanpercentile(rise, 25)), p50=float(np.nanmedian(rise)), p75=float(np.nanpercentile(rise, 75))),
        band=dict(inside_frac=float(np.mean(b >= 1.0)), outside_halo_frac=float(np.mean(halo >= 1.0)),
                  inside_frac_image_left=float(np.mean(b[xx < cx] >= 1.0)), inside_frac_image_right=float(np.mean(b[xx >= cx] >= 1.0)),
                  inside_frac_lit_side=float(np.mean(b[ok & (fillL >= hi)] >= 1.0)),
                  inside_frac_shadow_side=float(np.mean(b[ok & (fillL <= lo)] >= 1.0)),
                  width_inside_p50=float(np.median(b[b >= 1.0])) if (b >= 1).any() else 0.0,
                  width_inside_p10=float(np.percentile(b[b >= 1.0], 10)) if (b >= 1).any() else 0.0,
                  width_inside_p90=float(np.percentile(b[b >= 1.0], 90)) if (b >= 1).any() else 0.0,
                  halo_width_p50=float(np.median(halo[halo >= 1.0])) if (halo >= 1).any() else 0.0,
                  rgb=np.round(np.median(brgb[bok], 0), 1).tolist() if bok.any() else None),
        jitter=summarize(allw),
        taper=taper_profile(img),
    )
    if clean_boxes:
        res["jitter_clean"] = summarize(cleanw)
        res["clean_boxes"] = clean_boxes
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(TOOLS, "style.json"))
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    only = set(t for t in a.only.split(",") if t)
    out = {}
    jobs = [("og_af7a", OG["af7a"], True)] + [(f"{v}_{k}", base_path(v, k), False) for v in VIEWS for k in KINDS]
    for name, path, sky in jobs:
        if only and name not in only:
            continue
        img = load_rgb(path)
        r = measure_image(name, img, sky=sky, clean_boxes=OG_CLEAN_BOXES if name == "og_af7a" else None)
        out[name] = r
        j = r.get("jitter", {})
        print(f"{name:16s} w50={r['width']['p50']:.2f} lit={r['width']['lit_side']:.2f} shadow={r['width']['shadow_side']:.2f} "
              f"L={r['width']['image_left']:.2f} R={r['width']['image_right']:.2f} rise50={r['rise_10_90']['p50']:.2f} "
              f"band_in={r['band']['inside_frac']:.2f} w={r['band']['width_inside_p50']:.1f} halo={r['band']['outside_halo_frac']:.2f} "
              f"pos90={j.get('pos', {}).get('p90', float('nan')):.3f} curv90={j.get('curv', {}).get('p90', float('nan')):.4f} "
              f"wj90={j.get('wj', {}).get('p90', float('nan')):.3f}", flush=True)
    # thresholds from the OG (clean lines) for gate.py / detect.py
    og = out.get("og_af7a")
    if og and "jitter_clean" in og:
        J = og["jitter_clean"]
        out["thresholds"] = dict(
            source="og_af7a clean limb lines (OG_CLEAN_BOXES): jitter p75 x 1.25 (pos, curv, width, band); rise (crisp = p25) + 0.15 px",
            pos=1.25 * J["pos"]["p75"], curv=1.25 * J["curv"]["p75"], wj=1.25 * J["wj"]["p75"],
            bj=max(0.35, 1.25 * J.get("bj", {}).get("p75", 0.3)),
            wjump=max(1.0, 1.25 * J["wjump"]["p75"]),
            rise=J["rise"]["p25"] + 0.15, rise_og_p25_crisp=J["rise"]["p25"], rise_og_p50=J["rise"]["p50"], fringe=8.0)
    if os.path.exists(a.out) and only:
        old = __import__("json").load(open(a.out))
        old.update(out)
        out = old
    save_json(a.out, out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
