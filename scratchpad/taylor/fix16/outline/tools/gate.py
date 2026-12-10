#!/usr/bin/env python3
"""gate.py: quality gate for an outline fix, base vs result.

  python3 gate.py --base BASE.png --result RESULT.png --out DIR [--name NAME]
                  [--change CHANGE.png] [--protect MASK.png ...] [--view front --kind bare] [--style style.json]

Checks (all must pass):
  identical_outside_change  no pixel differs outside the change mask (needs --change; else the diff IS the mask)
  protected_untouched       no pixel differs inside any protected mask (--protect and/or --view/--kind defaults)
  continuity                no gap along the silhouette in or next to the changed regions (figure pixels next to
                            the background with no ink within 2 px)
  smoothness                per 40 px window of every re-inked silhouette edge: positional jitter, curvature jitter,
                            width jitter and width jumps at or below the thresholds calibrated on the OG's clean lines
  crispness                 outer-edge 10-90 % rise <= OG crisp lines + 0.15 px; no grey fringe / halo outside the line
  band                      the rim band is never outside the line (halo) and its inner edge is smooth (band jitter)
Writes DIR/NAME_gate.json, DIR/NAME_gate.txt and DIR/NAME_sheet3x_*.png (3x before / after / diff of every changed region).
Exit code 0 on PASS, 1 on FAIL.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (TOOLS, background_model, boxes_from_mask, crop_up, labelled_row, load_json, load_mask, load_rgb, luma,
                    save_json, stack_rows, to_u8)
from metrics import chain_metrics, window_stats
from silhouette import edge_chains

DEFAULT_THRESH = dict(pos=0.094, curv=0.0205, wj=0.168, bj=0.35, wjump=1.0, rise=1.91, fringe=8.0)


def default_protect(view, kind):
    from masks import protect_mask_path
    p = protect_mask_path(view, kind)
    return [p] if p else []


def gap_pixels(img, bgmask):
    """Figure pixels 4-adjacent to clean background with no ink (luma < 100) within 2 px."""
    fig = ~bgmask
    nb = ndi.binary_dilation(bgmask, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & fig
    L = luma(img)
    darkmin = ndi.minimum_filter(L, size=5)
    return nb & (darkmin > 100)


def mark_exclusion(P, marks):
    """Samples within a mark's radius of its point (a real corner, notch or extremity tip that the limb-calibrated
    window metrics cannot judge; see --marks)."""
    ex = np.zeros(len(P), bool)
    for mk in marks or []:
        x, y = mk["pt"]
        ex |= np.hypot(P[:, 0] - x, P[:, 1] - y) <= float(mk.get("r", 14))
    return ex


def masked_window_stats(m, ex, min_keep=0.5):
    """window_stats with the excluded samples left out of pos / curv / wj / wjump. A window with fewer than
    min_keep of its samples left is returned with exempt=True and not judged."""
    import copy
    wins = window_stats(m)
    if not ex.any():
        return wins
    m2 = copy.copy(m)
    out = []
    for w in wins:
        sl = slice(w["a"], w["z"])
        keep = ~ex[sl]
        w = dict(w)
        if keep.mean() < min_keep or keep.sum() < 12:
            w["exempt"] = True
            out.append(w)
            continue
        if keep.all():
            out.append(w)
            continue
        w["pos"] = float(np.std(m["pos_res"][sl][keep]))
        w["curv"] = float(np.std(m["curv_res"][sl][keep]))
        ww = m["w"][sl]
        junc = m.get("junc")
        jn = junc[sl] if junc is not None else np.zeros(len(ww), bool)
        ok = np.isfinite(ww) & ~jn & keep
        if ok.sum() > 4:
            ok &= ww < 1.6 * np.nanmedian(ww[ok])
        wv = np.isfinite(m["w"]) & ~(junc if junc is not None else np.zeros(len(m["w"]), bool))
        idx = np.arange(len(m["w"]))
        wfill = np.interp(idx, idx[wv], m["w"][wv]) if wv.sum() >= 2 else np.zeros(len(m["w"]))
        from common import gsmooth1d as _gs
        wsm = _gs(wfill, 4.0)
        wres = (ww - wsm[sl])[ok]
        w["wj"] = float(np.std(wres)) if len(wres) > 4 else np.nan
        # width jumps only between consecutive kept samples (3 px apart), never across an excluded stretch
        kidx = np.nonzero(ok)[0][::3]
        jumps = [abs(ww[b] - ww[a]) for a, b in zip(kidx[:-1], kidx[1:]) if b - a <= 4]
        w["wjump"] = float(max(jumps)) if jumps else 0.0
        w["n_excluded"] = int((~keep).sum())
        out.append(w)
    return out


def region_windows(img, bgm, box, region, min_inside=0.8, marks=None):
    chains = edge_chains(img, {"bg_model": bgm}, roi=box)
    wins = []
    for c in chains:
        m = chain_metrics(img, bgm, c["pts"], c["out"], c["closed"])
        if m is None:
            continue
        P = m["P"]
        xi = np.clip(np.rint(P[:, 0]).astype(int), 0, img.shape[1] - 1)
        yi = np.clip(np.rint(P[:, 1]).astype(int), 0, img.shape[0] - 1)
        inside = region[yi, xi]
        ws = masked_window_stats(m, mark_exclusion(P, marks)) if marks else window_stats(m)
        for w in ws:
            if inside[w["a"]:w["z"]].mean() >= min_inside:
                wins.append(w)
    return wins


def agg(wins, key, fn=np.nanmax):
    v = np.array([w[key] for w in wins], float)
    v = v[np.isfinite(v)]
    return float(fn(v)) if len(v) else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True)
    ap.add_argument("--result", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="gate")
    ap.add_argument("--change")
    ap.add_argument("--protect", action="append")
    ap.add_argument("--view")
    ap.add_argument("--kind")
    ap.add_argument("--style", default=os.path.join(TOOLS, "style.json"))
    ap.add_argument("--no-sheet", action="store_true")
    ap.add_argument("--marks", help="optional JSON list of marks {pt:[x,y], r, kind, why}: real corners, notches and "
                    "extremity tips (toe tips, fingertips, garment junctions). Edge samples within r px of a mark are "
                    "left out of the smoothness windows (the 21 px local fits cannot judge them); a window with under "
                    "half its samples left is listed as exempt instead of judged. Without --marks nothing changes.")
    a = ap.parse_args()
    base = load_rgb(a.base)
    res = load_rgb(a.result)
    if base.shape != res.shape:
        print("FAIL: size differs")
        sys.exit(1)
    os.makedirs(a.out, exist_ok=True)
    th = dict(DEFAULT_THRESH)
    if os.path.exists(a.style):
        S = load_json(a.style)
        if "thresholds" in S:
            th.update({k: v for k, v in S["thresholds"].items() if isinstance(v, (int, float))})
    diff = (np.rint(base) != np.rint(res)).any(-1)
    report = dict(base=os.path.abspath(a.base), result=os.path.abspath(a.result), thresholds=th, checks={})
    C = report["checks"]
    # 1. outside the change mask
    if a.change:
        change = load_mask(a.change, base.shape)
        n_out = int((diff & ~change).sum())
        C["identical_outside_change"] = dict(ok=n_out == 0, n_diff_outside=n_out, n_changed=int(diff.sum()), n_mask=int(change.sum()))
    else:
        change = diff
        C["identical_outside_change"] = dict(ok=True, n_changed=int(diff.sum()), note="no --change given; the diff is the change mask")
    # 2. protected
    plist = list(a.protect or [])
    if a.view and a.kind:
        plist += default_protect(a.view, a.kind)
    n_prot = 0
    for p in plist:
        m = load_mask(p, base.shape)
        n_prot += int((diff & m).sum())
    C["protected_untouched"] = dict(ok=n_prot == 0, n_diff_in_protected=n_prot, masks=plist)
    if not diff.any():
        C["note"] = "no pixel changed"
    region = ndi.binary_dilation(diff, iterations=4)
    near = ndi.binary_dilation(diff, iterations=12)
    # 3. continuity
    bgm_r, bgmask_r, _ = background_model(res)
    bgm_b, bgmask_b, _ = background_model(base)
    gaps_r = gap_pixels(res, bgmask_r) & near
    gaps_b = gap_pixels(base, bgmask_b) & near
    C["continuity"] = dict(ok=int(gaps_r.sum()) == 0, gap_px_result=int(gaps_r.sum()), gap_px_base_same_region=int(gaps_b.sum()),
                           gap_boxes=[list(b) for b in boxes_from_mask(gaps_r, grow=6)][:20])
    # 4-6. smoothness / crispness / band on the re-inked silhouette edges
    marks = load_json(a.marks) if a.marks else None
    if isinstance(marks, dict):
        marks = marks.get("marks", [])
    wins_r, wins_b = [], []
    for box in boxes_from_mask(diff, grow=30, merge=8):
        wins_r += region_windows(res, bgm_r, box, region, marks=marks)
        wins_b += region_windows(base, bgm_b, box, region, marks=marks)
    exempt_r = [dict(cx=round(w["cx"], 1), cy=round(w["cy"], 1)) for w in wins_r if w.get("exempt")]
    wins_r = [w for w in wins_r if not w.get("exempt")]
    wins_b = [w for w in wins_b if not w.get("exempt")]
    if marks:
        report["marks"] = dict(file=os.path.abspath(a.marks), n_marks=len(marks), marks=marks,
                               n_windows_exempt=len(exempt_r), exempt_windows=exempt_r,
                               n_windows_partly_masked=int(sum(1 for w in wins_r if w.get("n_excluded"))))
    def stats(w):
        return dict(n_windows=len(w), pos_max=agg(w, "pos"), curv_max=agg(w, "curv"), wj_max=agg(w, "wj"),
                    wjump_max=agg(w, "wjump"), bj_max=agg(w, "bj"), rise_med=agg(w, "rise", np.nanmedian),
                    rise_max=agg(w, "rise"), fringe_p90_max=agg(w, "fringe"), halo_max=agg(w, "halo"),
                    pos_med=agg(w, "pos", np.nanmedian), curv_med=agg(w, "curv", np.nanmedian), wj_med=agg(w, "wj", np.nanmedian))
    sr, sb = stats(wins_r), stats(wins_b)
    def le(v, t):
        return v is None or v <= t
    fails = []
    for w in wins_r:
        bad = [k for k in ("pos", "curv", "wj") if np.isfinite(w[k]) and w[k] > th[k]]
        if w["wjump"] > th["wjump"]:
            bad.append("wjump")
        if bad:
            fails.append(dict(cx=round(w["cx"], 1), cy=round(w["cy"], 1), bad=bad, pos=round(w["pos"], 3), curv=round(w["curv"], 4),
                              wj=round(w["wj"], 3) if np.isfinite(w["wj"]) else None, wjump=round(w["wjump"], 2)))
    C["smoothness"] = dict(ok=len(fails) == 0, result=sr, base_same_region=sb, failing_windows=fails[:30],
                           note="windows fully (>=80 %) inside the changed region")
    crisp_ok = le(sr["rise_med"], th["rise"]) and le(sr["fringe_p90_max"], th["fringe"])
    C["crispness"] = dict(ok=crisp_ok, rise_med=sr["rise_med"], rise_max=sr["rise_max"], rise_thresh=th["rise"],
                          fringe_p90_max=sr["fringe_p90_max"], fringe_thresh=th["fringe"], base_rise_med=sb["rise_med"])
    # band: halo pixels (band-like outside the line) near the change, and band inner-edge jitter
    halo_max = sr["halo_max"]
    C["band"] = dict(ok=le(halo_max, 0.02) and le(sr["bj_max"], th["bj"]), halo_frac_max=halo_max, band_jitter_max=sr["bj_max"],
                     band_jitter_thresh=th["bj"], base_halo_frac_max=sb["halo_max"], base_band_jitter_max=sb["bj_max"])
    # sharpness (informational): Laplacian variance in the changed region
    if diff.any():
        import cv2
        lb = cv2.Laplacian(luma(base).astype(np.float32), cv2.CV_32F)
        lr = cv2.Laplacian(luma(res).astype(np.float32), cv2.CV_32F)
        report["laplacian_var_changed_region"] = dict(base=float(lb[region].var()), result=float(lr[region].var()))
    ok = all(v.get("ok", True) for v in C.values() if isinstance(v, dict))
    report["verdict"] = "PASS" if ok else "FAIL"
    # crop sheet
    sheets = []
    if not a.no_sheet and diff.any():
        rows = []
        for i, box in enumerate(boxes_from_mask(diff, grow=10, merge=8)):
            x0, y0, x1, y1 = box
            if (x1 - x0) * (y1 - y0) > 420 * 420:  # very large region: split vertically
                pass
            dimg = np.zeros_like(base)
            dd = np.abs(res - base).max(-1)
            dimg[..., 0] = np.clip(dd * 4, 0, 255)
            dimg[..., 1] = np.clip(dd * 4, 0, 255) * 0.3
            dimg[..., 2] = np.clip(dd * 4, 0, 255)
            dimg = dimg * 0.8 + base * 0.2
            rows.append(labelled_row([crop_up(base, box, 3), crop_up(res, box, 3), crop_up(dimg, box, 3)],
                                     [f"#{i} base {box}", "result", "|diff| x4"]))
        # pack rows into sheets of <= 3000 px height
        cur, h, k = [], 0, 0
        for r in rows + [None]:
            if r is None or (h + r.height > 3000 and cur):
                if cur:
                    p = os.path.join(a.out, f"{a.name}_sheet3x_{k}.png")
                    stack_rows(cur).save(p)
                    sheets.append(p)
                    k += 1
                cur, h = [], 0
            if r is not None:
                cur.append(r)
                h += r.height
    report["sheets"] = sheets
    save_json(os.path.join(a.out, f"{a.name}_gate.json"), report)
    lines = [f"GATE {report['verdict']}  base={a.base}  result={a.result}"]
    for k, v in C.items():
        if isinstance(v, dict):
            vv = {kk: vv_ for kk, vv_ in v.items() if kk not in ("failing_windows", "gap_boxes", "result", "base_same_region", "masks")}
            lines.append(f"  [{'ok ' if v.get('ok', True) else 'BAD'}] {k}: {vv}")
    if marks:
        lines.append(f"  marks: {len(marks)} from {a.marks}; windows exempt {len(exempt_r)}, partly masked "
                     f"{report['marks']['n_windows_partly_masked']}")
    lines.append(f"  smoothness result: {sr}")
    lines.append(f"  smoothness base (same region): {sb}")
    if fails:
        lines.append(f"  failing windows: {fails[:10]}")
    if sheets:
        lines.append("  sheets: " + ", ".join(sheets))
    txt = "\n".join(lines)
    open(os.path.join(a.out, f"{a.name}_gate.txt"), "w").write(txt + "\n")
    print(txt)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
