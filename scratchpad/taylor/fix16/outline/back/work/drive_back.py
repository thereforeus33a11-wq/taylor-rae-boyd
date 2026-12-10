#!/usr/bin/env python3
"""Front-view outline driver: runs a staged list of reink / clean / bg operations on the v14 front bare and clothed
images, chaining results in memory, sharing curve geometry between bare and clothed where skin shows in both.

  python3 drive.py OPS.py [--from STAGE] [--to STAGE] [--views]

OPS.py defines STAGES = [(stage_name, [op, ...]), ...]; an op is a dict:
  {"n": name, "t": "reink"|"clean"|"bg"|"paint", "k": "both"|"bare"|"clothed", "a": [cli args...], "share": True}
State after each stage: work/state/<stage>_{bare,clothed}.png + _chg.png; specs in work/state/<stage>_specs.json.
"""
import argparse
import importlib.util
import json
import os
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
TOOLS = SCR + "/fix16/outline/tools"
WORK = SCR + "/fix16/outline/back/work"
STATE = os.environ.get("BACK_STATE", WORK + "/state")
sys.path.insert(0, TOOLS)
sys.path.insert(0, WORK)
import reink_back as reink  # noqa: E402
import clean as cleanmod  # noqa: E402
from common import (background_model, bg_fill, chroma, ink_masks, load_mask, load_rgb, luma, parse_points,  # noqa: E402
                    poly_mask, save_mask, save_rgb)

BASE = {k: SCR + f"/fix14/back/{k}_v14.png" for k in ("bare", "clothed")}
PROTECT = {k: TOOLS + f"/masks/protect_back_{k}.png" for k in ("bare", "clothed")}
GEOM = ("curve", "nin", "w", "b", "a", "band_col", "ink_col", "valid", "ramp", "ends", "corners", "xfade", "sharpen")


class Ctx:
    def __init__(self):
        self.base = {k: load_rgb(BASE[k]) for k in BASE}
        self.img = {k: v.copy() for k, v in self.base.items()}
        self.bgm, self.noise = {}, {}
        for k in BASE:
            bgm, _, noise = background_model(self.base[k])
            self.bgm[k], self.noise[k] = bgm, noise
        self.protect = {k: load_mask(PROTECT[k], self.base[k].shape) for k in BASE}
        self.extra_protect = {k: np.zeros(self.base[k].shape[:2], bool) for k in BASE}
        self.chg = {k: np.zeros(self.base[k].shape[:2], bool) for k in BASE}
        self.specs = {k: [] for k in BASE}
        self.log = []
        self.zones = {k: {} for k in BASE}
        self.last_ok = {}

    def prot(self, k, op=None):
        m = self.protect[k] | self.extra_protect[k]
        if op and op.get("pzone"):
            m = m.copy()
            for nm in op["pzone"]:
                if nm in self.zones[k]:
                    m |= self.zones[k][nm]
        if op and op.get("pmask_f"):
            m = m | op["pmask_f"](self, k)
        if op and op.get("pbox"):
            m = m.copy()
            for (x0, y0, x1, y1) in op["pbox"]:
                m[int(y0):int(y1), int(x0):int(x1)] = True
        return m


def parse_reink(args):
    return reink.build_parser().parse_args(["--base", "-", "--out", "-"] + list(args))


def build(ctx, k, a, op=None):
    img = ctx.img[k]
    sel, pick, hint = reink.selection_mask(img.shape, a)
    mode = a.mode or hint or "edge"
    reink.OUTER_ANY["dir"] = [float(v) for v in op["outdir"].split(",")] if (op and op.get("outdir")) else None
    if op and op.get("band_meas"):
        # r1: the band follows the measured width of the original light rim (smoothed), not one constant width
        sig, lo, hi = op["band_meas"][:3]
        lmin = op["band_meas"][3] if len(op["band_meas"]) > 3 else 185.0
        base_k = ctx.base[k]

        def _band_fn(Z, sig=sig, lo=lo, hi=hi, base_k=base_k, lmin=lmin):
            from common import gsmooth1d
            meas = measure_light_band(base_k, np.asarray(Z, float), lmin=lmin)
            return gsmooth1d(np.clip(ndi.median_filter(meas, size=9, mode="nearest"), lo, hi), float(sig))
        a.band_fn = _band_fn
    else:
        a.band_fn = None
    if op and op.get("band_meas_col"):
        sigc, lminc = op["band_meas_col"]
        base_kc = ctx.base[k]

        def _bcol_fn(Z, sigc=sigc, lminc=lminc, base_kc=base_kc):
            from common import gsmooth1d
            c = measure_light_band_col(base_kc, np.asarray(Z, float), lmin=lminc)
            ok = np.isfinite(c[:, 0])
            med = np.nanmedian(c[ok], 0) if ok.any() else np.array([176.0, 184.0, 197.0])
            c = np.where(ok[:, None], c, med[None])
            c = ndi.median_filter(c, size=(9, 1), mode="nearest")
            return gsmooth1d(c, float(sigc))
        a.bandcol_fn = _bcol_fn
    else:
        a.bandcol_fn = None
    try:
        spec = reink.build_spec(img, ctx.bgm[k], ctx.noise[k], a, sel, pick, mode)
    finally:
        reink.OUTER_ANY["dir"] = None
    if op is not None:
        spec["keep_band"] = op.get("keep_band", False)
        spec["keep_min"] = op.get("keep_min", 0)
        spec["nokeep"] = op.get("nokeep", [])
        spec["nofeature"] = op.get("nofeature", False)
        if op.get("noslope"):
            spec["orig"] = dict(spec["orig"])
            spec["orig"]["slopeB"] = np.zeros_like(np.asarray(spec["orig"]["slopeB"], float))
        if op.get("target"):
            spec = apply_target(spec, op["target"], op.get("target_smooth", 2.0))
        if op.get("band_side"):
            cx, bl, br = op["band_side"]
            Z = np.asarray(spec["curve"], float)
            bt = float(spec["stats"].get("band_target", 0) or 0)
            if bt > 0:
                from common import gsmooth1d
                f = gsmooth1d(np.where(Z[:, 0] < cx, bl, br).astype(float), 10.0) / bt
                spec["b"] = np.asarray(spec["b"], float) * f
        if op.get("band_col_side"):
            cx, cl, cr = op["band_col_side"]
            Z = np.asarray(spec["curve"], float)
            from common import gsmooth1d
            t = gsmooth1d((Z[:, 0] >= cx).astype(float), 6.0)[:, None]
            spec["band_col"] = np.asarray(cl, float)[None] * (1 - t) + np.asarray(cr, float)[None] * t
        if op.get("band_taper_y"):
            # r1: the band narrows to nothing along the line between y_full and y_zero (a width taper, not a fade)
            yf, yz = op["band_taper_y"]
            Z = np.asarray(spec["curve"], float)
            t = np.clip((yz - Z[:, 1]) / float(yz - yf), 0, 1)
            t = t * t * (3 - 2 * t)
            spec["b"] = np.asarray(spec["b"], float) * t
        if op.get("wscale_side"):
            cx, kl, kr = op["wscale_side"]
            Z = np.asarray(spec["curve"], float)
            from common import gsmooth1d
            f = gsmooth1d(np.where(Z[:, 0] < cx, kl, kr).astype(float), 10.0)
            r = np.asarray(spec["ramp"], float)
            spec["w"] = np.asarray(spec["w"], float) * (1 + (f - 1) * r)
    return spec


def measure_light_band(img, Z, maxd=25.0, lmin=185.0):
    """Width of the light (bluish-white) rim run just inside the line, per curve sample (the side that is not bg)."""
    from scipy.ndimage import map_coordinates
    v = img.astype(float)
    t = np.gradient(Z, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1)[:, None], 1e-9)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    ds = np.arange(0, maxd, 0.5)
    out = np.zeros(len(Z))
    for i in range(len(Z)):
        best = 0.0
        for sg in (1, -1):
            pts = Z[i][None] + sg * ds[:, None] * nrm[i][None]
            rgb = np.stack([map_coordinates(v[..., c], [pts[:, 1], pts[:, 0]], order=1) for c in range(3)], 1)
            l = rgb @ np.array([0.299, 0.587, 0.114])
            light = (rgb[:, 2] >= rgb[:, 0] - 8) & (l > lmin)
            isbg = np.abs(rgb - 202).max(1) < 5
            if isbg[6:12].mean() > 0.5:
                continue
            kk = 0
            while kk < len(ds) - 1 and not light[kk]:
                kk += 1
            k0 = kk
            while kk < len(ds) - 1 and light[kk]:
                kk += 1
            best = ds[kk] - ds[k0]
        out[i] = best
    return out


def measure_light_band_col(img, Z, maxd=25.0, lmin=185.0):
    """Per-sample mean colour of the light run just inside the line (nan where there is none)."""
    from scipy.ndimage import map_coordinates
    v = img.astype(float)
    t = np.gradient(Z, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1)[:, None], 1e-9)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    ds = np.arange(0, maxd, 0.5)
    out = np.full((len(Z), 3), np.nan)
    for i in range(len(Z)):
        for sg in (1, -1):
            pts = Z[i][None] + sg * ds[:, None] * nrm[i][None]
            rgb = np.stack([map_coordinates(v[..., c], [pts[:, 1], pts[:, 0]], order=1) for c in range(3)], 1)
            l = rgb @ np.array([0.299, 0.587, 0.114])
            light = (rgb[:, 2] >= rgb[:, 0] - 8) & (l > lmin)
            isbg = np.abs(rgb - 202).max(1) < 5
            if isbg[6:12].mean() > 0.5:
                continue
            kk = 0
            while kk < len(ds) - 1 and not light[kk]:
                kk += 1
            k0 = kk
            while kk < len(ds) - 1 and light[kk]:
                kk += 1
            # skip the AA half-pixel at both ends of the run
            if kk - k0 >= 4:
                out[i] = np.median(rgb[k0 + 1:kk - 1], 0)
    return out


def apply_target(spec, T, smooth=2.0):
    """Move the smoothed curve onto a target polyline (nearest-point projection), inside the cut-end ramps."""
    from scipy.spatial import cKDTree
    from common import gsmooth1d, parse_points
    import paint_back as pbk
    if isinstance(T, str):
        T = parse_points(T)
    Td, _ = pbk.dense_curve(np.asarray(T, float), 0.1)
    Z = np.asarray(spec["curve"], float)
    nin = np.asarray(spec["nin"], float)
    ramp = np.asarray(spec["ramp"], float)
    dd, kk = cKDTree(Td).query(Z)
    endk = (kk == 0) | (kk == len(Td) - 1)
    D = (Td[kk] - Z) * np.where(endk & (dd > 1.0), 0.0, 1.0)[:, None]
    D = gsmooth1d(D, smooth, spec["closed"])
    Z2 = Z + D * ramp[:, None]
    t_, nl = reink.normals_of(Z2, spec["closed"], spec.get("corners", []))
    s_ = np.sign((nl * nin).sum(1))
    s_ = np.sign(gsmooth1d(s_.astype(float), 5.0) + 1e-6)
    spec = dict(spec)
    spec["curve"] = Z2
    spec["nin"] = nl * s_[:, None]
    spec["stats"] = dict(spec["stats"], max_shift=float(np.max(np.hypot(*(Z2 - np.asarray(spec["orig"]["Q"])).T))))
    return spec


def slim(spec, name, args):
    keep = {k: spec[k] for k in ("mode", "closed", "ends", "i0", "i1", "corners", "ctrl", "ctrl_index", "stats") if k in spec}
    keep["curve"] = np.round(np.asarray(spec["curve"], float), 3)
    keep["w"] = np.round(np.asarray(spec["w"], float), 3)
    keep["b"] = np.round(np.asarray(spec["b"], float), 3)
    keep["valid"] = np.asarray(spec["valid"], bool)
    keep["ink_col"] = np.asarray(spec["ink_col"], float)
    keep["band_col_med"] = spec.get("stats", {}).get("band_col_med")
    return dict(op=name, args=list(args), spec=keep)


def do_reink(ctx, op):
    a = parse_reink(op["a"])
    kinds = ["bare", "clothed"] if op["k"] == "both" else [op["k"]]
    share = op.get("share", True) and len(kinds) == 2
    res = {}
    spec0 = None
    for k in kinds:
        img = ctx.img[k]
        if share and spec0 is not None:
            # identical neighbourhood -> copy the pixels exactly
            x0, y0, x1, y1 = res["bare"][2]
            x0, y0 = max(0, x0 - 8), max(0, y0 - 8)
            x1, y1 = min(img.shape[1], x1 + 8), min(img.shape[0], y1 + 8)
            if np.array_equal(ctx.img["bare"][y0:y1, x0:x1], img[y0:y1, x0:x1]) and \
                    np.array_equal(ctx.prot("bare", op)[y0:y1, x0:x1], ctx.prot(k, op)[y0:y1, x0:x1]):
                out = img.copy()
                chb = res["bare"][1]
                out[chb] = res["bare"][0][chb]
                res[k] = (out, chb.copy(), res["bare"][2], spec0, "copied")
                continue
            try:
                sc = build(ctx, k, a, op)
                Qb = np.asarray(spec0["orig"]["Q"])[spec0["i0"]:spec0["i1"] + 1]
                Qc = np.asarray(sc["orig"]["Q"])
                from scipy.spatial import cKDTree
                dd, _ = cKDTree(Qc).query(Qb)
                if np.median(dd) > 1.5:
                    raise RuntimeError(f"clothed chain differs (median {np.median(dd):.2f} px)")
                for g in GEOM + ("keep_band", "keep_min", "nokeep", "nofeature"):
                    sc[g] = spec0[g]
                how = "geom-shared"
            except (SystemExit, Exception) as e:  # noqa: BLE001
                print(f"   [{op['n']}] clothed: own spec failed ({e}); using the bare spec")
                sc = spec0
                how = "bare-spec"
            out, ch, roi = reink.render(img, ctx.bgm[k], ctx.noise[k], sc, ctx.prot(k, op), ss=a.ss)
            res[k] = (out, ch, roi, sc, how)
            continue
        try:
            spec = build(ctx, k, a, op)
        except SystemExit as e:
            print(f"   [{op['n']}] {k}: FAILED {e}")
            return
        out, ch, roi = reink.render(img, ctx.bgm[k], ctx.noise[k], spec, ctx.prot(k, op), ss=a.ss)
        res[k] = (out, ch, roi, spec, "own")
        if spec0 is None:
            spec0 = spec
    for k, (out, ch, roi, spec, how) in list(res.items()):
        if op.get("resid"):
            if k == "clothed" and how == "copied" and "bare" in res:
                pass
            out2, ch2 = residue_clean(ctx, k, out, spec, depth=float(op["resid"]), dark=op.get("resid_dark", False))
            pr = ctx.prot(k, op)  # r1b: the cleaners respect the protection too
            out2 = np.where(pr[..., None], out, out2); ch2 = ch2 & ~pr
            out, ch = out2, ch | ch2
            res[k] = (out, ch, roi, spec, how)
        if op.get("sliver"):
            out2, ch2 = sliver_clean(ctx, k, out, spec, depth=float(op["sliver"]))
            pr = ctx.prot(k, op)
            out2 = np.where(pr[..., None], out, out2); ch2 = ch2 & ~pr
            out, ch = out2, ch | ch2
            res[k] = (out, ch, roi, spec, how)
        ctx.img[k] = out
        ctx.chg[k] |= ch
        if spec["mode"] == "edge":
            ctx.zones[k][op["n"]] = line_zone(out.shape, spec)
        ctx.specs[k].append(slim(spec, op["n"], op["a"]))
        st = spec.get("stats", {})
        print(f"   [{op['n']}] {k}: {how} ends={spec['ends']} roi={roi} changed={int(ch.sum())} "
              f"w {st.get('w_raw_med', 0):.2f}->{st.get('w_new_med', 0):.2f} band={st.get('band_target', 0):.2f} "
              f"shift={st.get('max_shift', 0):.2f}")
        ctx.log.append(dict(op=op["n"], kind=k, how=how, roi=list(map(int, roi)), changed=int(ch.sum()), stats=st))


def residue_clean(ctx, k, img, spec, depth=7.0, dark=False, roi_pad=4):
    """After a re-ink: band-coloured / grey leftovers just inside the new band (old wider band, streaks, specks)
    are refilled from the neighbouring skin (membrane fill from skin pixels only + grain)."""
    from scipy.spatial import cKDTree
    from common import is_bandlike
    Z = np.asarray(spec["curve"], float)
    nin = np.asarray(spec["nin"], float)
    w = np.asarray(spec["w"], float)
    b = np.asarray(spec["b"], float)
    a_ = np.asarray(spec["a"], float)
    v = np.asarray(spec["valid"], bool)
    if not v.any():
        return img, np.zeros(img.shape[:2], bool)
    reach = float((w + b).max() + depth + 10)
    H, W_ = img.shape[:2]
    x0 = int(max(0, Z[v, 0].min() - reach)); x1 = int(min(W_, Z[v, 0].max() + reach + 1))
    y0 = int(max(0, Z[v, 1].min() - reach)); y1 = int(min(H, Z[v, 1].max() + reach + 1))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    P = np.column_stack([xx.ravel(), yy.ravel()]).astype(float)
    tr = cKDTree(Z)
    dist, kk = tr.query(P)
    rel = P - Z[kk]
    d = (rel * nin[kk]).sum(1) - a_[kk]
    t = np.column_stack([nin[:, 1], -nin[:, 0]])
    lat = np.abs((rel * t[kk]).sum(1))
    inner = w[kk] + b[kk]
    zone = v[kk] & (lat < 0.9) & (d >= inner + 0.6) & (d < inner + depth)
    deep = v[kk] & (lat < 0.9) & (d >= inner + depth) & (d < inner + depth + 7)
    sub = img[y0:y1, x0:x1].astype(np.float64)
    rgb = sub.reshape(-1, 3)
    L = rgb @ np.array([0.2126, 0.7152, 0.0722])
    C = rgb.max(1) - rgb.min(1)
    # per-curve-sample deep skin chroma reference
    Cref = np.full(len(Z), np.nan)
    if deep.any():
        sums = np.bincount(kk[deep], weights=C[deep], minlength=len(Z))
        cnt = np.bincount(kk[deep], minlength=len(Z))
        Cref = np.where(cnt > 0, sums / np.maximum(cnt, 1), np.nan)
        good = np.isfinite(Cref)
        if good.any():
            idx = np.arange(len(Z))
            Cref = np.interp(idx, idx[good], Cref[good])
    bl = is_bandlike(rgb.astype(np.float32))
    res = zone & (L > 70) & (bl | (C < 0.55 * Cref[kk]))
    # light specks: clearly lighter than the local skin (median of non-ink, non-band pixels around)
    Lsub = L.reshape(y1 - y0, x1 - x0)
    blr = bl.reshape(Lsub.shape)
    Lfill = np.where((Lsub < 90) | blr, np.nan, Lsub)
    from scipy.ndimage import generic_filter
    zr = zone.reshape(Lsub.shape)
    if zr.any():
        zz = ndi.binary_dilation(zr, iterations=4)
        Lmed = np.full(Lsub.shape, np.nan)
        ys_, xs_ = np.nonzero(zz)
        pad = 4
        Lp = np.pad(Lfill, pad, constant_values=np.nan)
        for yv, xv in zip(ys_, xs_):
            if zr[yv, xv]:
                Lmed[yv, xv] = np.nanmedian(Lp[yv:yv + 2 * pad + 1, xv:xv + 2 * pad + 1])
        light = zr & np.isfinite(Lmed) & (Lsub > Lmed + 14)
        if light.any():
            lab_, n_ = ndi.label(light, structure=np.ones((3, 3)))
            sz = ndi.sum(light, lab_, np.arange(1, n_ + 1))
            okl = np.zeros(n_ + 1, bool)
            okl[1:] = sz <= 10
            res = res | okl[lab_].ravel()
    if dark:
        res |= zone & (L <= 130) & (L > 25)
    res = res.reshape(y1 - y0, x1 - x0)
    res = ndi.binary_dilation(res, iterations=1) & zone.reshape(res.shape) | res
    prot = ctx.prot(k)[y0:y1, x0:x1]
    res &= ~prot
    if not res.any():
        return img, np.zeros(img.shape[:2], bool)
    Lr = L.reshape(res.shape)
    known = ~res & ~bl.reshape(res.shape) & (Lr > 70) & ~prot
    res = safe_hole(res, known)
    if not res.any():
        return img, np.zeros(img.shape[:2], bool)
    filled = cleanmod.membrane_fill(sub, res, known)
    clean_ = ~ndi.binary_dilation(res, iterations=2) & known
    grain = cleanmod.grain_transfer(sub, res, clean_)
    out = img.copy()
    o = out[y0:y1, x0:x1]
    o[res] = np.clip(filled + grain, 0, 255)[res]
    out[y0:y1, x0:x1] = np.rint(o)
    ch = np.zeros(img.shape[:2], bool)
    ch[y0:y1, x0:x1] = (out[y0:y1, x0:x1] != img[y0:y1, x0:x1]).any(-1)
    return out, ch


def sliver_clean(ctx, k, img, spec, depth=6.0, tol=7.0):
    """r1: the strip just inside a re-inked band (depth 0.6..`depth` px past the band's inner edge) must be plain skin.
    Old-band leftovers there (pale slivers, a soft old gradient, dark AA crumbs) are refilled from the deeper skin.
    Structures that continue deeper than the strip (tan lines, definition strokes crossing the band) are kept, and
    darker blobs that are not elongated along the line (freckles) are kept."""
    from scipy.spatial import cKDTree
    Z = np.asarray(spec["curve"], float)
    nin = np.asarray(spec["nin"], float)
    w = np.asarray(spec["w"], float); b = np.asarray(spec["b"], float); a_ = np.asarray(spec["a"], float)
    v = np.asarray(spec["valid"], bool)
    if not v.any():
        return img, np.zeros(img.shape[:2], bool)
    H, W_ = img.shape[:2]
    reach = float((w + b).max() + depth + 14)
    x0 = int(max(0, Z[v, 0].min() - reach)); x1 = int(min(W_, Z[v, 0].max() + reach + 1))
    y0 = int(max(0, Z[v, 1].min() - reach)); y1 = int(min(H, Z[v, 1].max() + reach + 1))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    P = np.column_stack([xx.ravel(), yy.ravel()]).astype(float)
    dist, kk = cKDTree(Z).query(P)
    rel = P - Z[kk]
    d = (rel * nin[kk]).sum(1) - a_[kk]
    t = np.column_stack([nin[:, 1], -nin[:, 0]])
    lat = np.abs((rel * t[kk]).sum(1))
    inner = w[kk] + b[kk]
    ok = v[kk] & (lat < 0.9) & (b[kk] > 1.0)
    zone = ok & (d >= inner + 0.6) & (d < inner + depth)
    ext = ok & (d >= inner + 0.6) & (d < inner + depth + 6)
    refz = ok & (d >= inner + depth) & (d < inner + depth + 5)
    sub = img[y0:y1, x0:x1].astype(np.float64)
    rgb = sub.reshape(-1, 3)
    L = rgb @ np.array([0.2126, 0.7152, 0.0722])
    K = len(Z)
    ref = np.full((K, 3), np.nan)
    if not refz.any():
        return img, np.zeros(img.shape[:2], bool)
    # per-sample reference = median of the reference strip, pooled over +-4 samples (L > 70: no ink)
    good = refz & (L > 70)
    order = np.argsort(kk[good])
    ks = kk[good][order]; cs = rgb[good][order]
    starts = np.searchsorted(ks, np.arange(K) - 4); ends = np.searchsorted(ks, np.arange(K) + 5)
    for i in range(K):
        if ends[i] - starts[i] >= 3:
            ref[i] = np.median(cs[starts[i]:ends[i]], 0)
    gi = np.isfinite(ref[:, 0])
    if not gi.any():
        return img, np.zeros(img.shape[:2], bool)
    idx = np.arange(K)
    for c in range(3):
        ref[:, c] = np.interp(idx, idx[gi], ref[gi, c])
    dev = np.abs(rgb - ref[kk]).max(1)
    Lr = ref[kk] @ np.array([0.2126, 0.7152, 0.0722])
    cand_ext = ext & (dev > tol) & (L > 40)
    shp = (y1 - y0, x1 - x0)
    ce = cand_ext.reshape(shp)
    lab, n = ndi.label(ce, structure=np.ones((3, 3)))
    if n == 0:
        return img, np.zeros(img.shape[:2], bool)
    labf = lab.ravel()
    deep = cand_ext & (d >= inner + depth)
    deep_l = np.zeros(n + 1, bool); deep_l[np.unique(labf[deep])] = True
    lighter = np.zeros(n + 1); cnt = np.bincount(labf, minlength=n + 1).astype(float)
    lighter = np.bincount(labf, weights=(L > Lr).astype(float), minlength=n + 1) / np.maximum(cnt, 1)
    rm = np.zeros(n + 1, bool)
    for j in range(1, n + 1):
        if deep_l[j]:
            continue
        m = labf == j
        if lighter[j] >= 0.5:
            rm[j] = True
            continue
        along = len(np.unique(kk[m])); dep = d[m].max() - d[m].min()
        if along >= 8 and dep <= 3.5:
            rm[j] = True
    hole = (rm[labf] & zone).reshape(shp)
    prot = ctx.prot(k)[y0:y1, x0:x1]
    hole &= ~prot
    if not hole.any():
        return img, np.zeros(img.shape[:2], bool)
    hole = ndi.binary_dilation(hole, iterations=1) & zone.reshape(shp) & ~prot
    known = (ext.reshape(shp) | refz.reshape(shp)) & ~hole & ~ce & (L.reshape(shp) > 70)
    hole = safe_hole(hole, known)
    if not hole.any():
        return img, np.zeros(img.shape[:2], bool)
    filled = cleanmod.membrane_fill(sub, hole, known)
    clean_ = ~ndi.binary_dilation(hole, iterations=2) & known
    try:
        grain = cleanmod.grain_transfer(sub, hole, clean_)
    except Exception:  # noqa: BLE001
        grain = 0
    out = img.copy()
    o = out[y0:y1, x0:x1]
    o[hole] = np.clip(filled + grain, 0, 255)[hole]
    out[y0:y1, x0:x1] = np.rint(o)
    ch = np.zeros(img.shape[:2], bool)
    ch[y0:y1, x0:x1] = (out[y0:y1, x0:x1] != img[y0:y1, x0:x1]).any(-1)
    print(f"      sliver_clean {k}: {int(hole.sum())} px")
    return out, ch


def line_zone(shape, spec, extra=0.5, outside=2.0):
    """Pixels covered by the new line + band of a spec (d in [-outside, w+b+extra])."""
    from scipy.spatial import cKDTree
    Z = np.asarray(spec["curve"], float); nin = np.asarray(spec["nin"], float)
    w = np.asarray(spec["w"], float); b = np.asarray(spec["b"], float); a_ = np.asarray(spec["a"], float)
    v = np.asarray(spec["valid"], bool)
    m = np.zeros(shape[:2], bool)
    if not v.any():
        return m
    reach = float((w + b).max() + 6)
    H, W_ = shape[:2]
    x0 = int(max(0, Z[v, 0].min() - reach)); x1 = int(min(W_, Z[v, 0].max() + reach + 1))
    y0 = int(max(0, Z[v, 1].min() - reach)); y1 = int(min(H, Z[v, 1].max() + reach + 1))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    P = np.column_stack([xx.ravel(), yy.ravel()]).astype(float)
    dist, kk = cKDTree(Z).query(P)
    rel = P - Z[kk]
    d = (rel * nin[kk]).sum(1) - a_[kk]
    t = np.column_stack([nin[:, 1], -nin[:, 0]])
    lat = np.abs((rel * t[kk]).sum(1))
    z = v[kk] & (lat < 1.0) & (d >= -outside) & (d <= w[kk] + b[kk] + extra)
    m[y0:y1, x0:x1] = z.reshape(y1 - y0, x1 - x0)
    return m


def region_of(img_shape, op):
    H, W = img_shape[:2]
    if "box" in op:
        x0, y0, x1, y1 = [int(round(v)) for v in op["box"]]
        m = np.zeros((H, W), bool)
        m[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = True
        return m
    if "poly" in op:
        return poly_mask(img_shape, parse_points(op["poly"]))
    raise ValueError("region needs box or poly")


def do_clean(ctx, op):
    kinds = ["bare", "clothed"] if op["k"] == "both" else [op["k"]]
    for k in kinds:
        img = ctx.img[k]
        region = region_of(img.shape, op)
        prot = ctx.prot(k)
        keep = np.zeros(region.shape, bool)
        for kp in op.get("keep", []):
            keep |= poly_mask(img.shape, parse_points(kp))
        mode = op.get("mode", "auto")
        if "defect_poly" in op:
            defects = np.zeros(region.shape, bool)
            for dp in op["defect_poly"]:
                defects |= poly_mask(img.shape, parse_points(dp))
            defects &= region
            info = {}
            wsoft = None
        elif mode == "bg":
            dev = np.abs(img - ctx.bgm[k]).max(-1)
            thr = op.get("bg_tol", 3.0)
            L = luma(img)
            Lb = luma(ctx.bgm[k])
            core, ink, _ = ink_masks(img)
            nonbg = region & (dev > thr) & (L > Lb + op.get("min_light", -999)) & (chroma(img) < op.get("max_chroma", 14))
            nonbg &= ~ndi.binary_dilation(L < 150, iterations=op.get("ink_clear", 1))
            defects = nonbg
            info = dict(n=int(defects.sum()))
            wsoft = None
        else:
            defects, wsoft, fitlab, info = cleanmod.detect_defects(img, region, op.get("thresh", 3.5), op.get("min_area", 3),
                                                                op.get("max_area", 6000), keep | prot)
        if op.get("dilate", 1) and mode != "bg":
            defects = ndi.binary_dilation(defects, iterations=op.get("dilate", 1)) & region
        defects &= ~prot & ~keep
        if mode == "bg":
            out = img.copy()
            ys, xs = np.nonzero(defects)
            out[ys, xs] = bg_fill(ctx.bgm[k], ctx.noise[k], ys, xs, seed=7)
        else:
            fix = op.get("fix", "fill")
            if fix == "chroma" and wsoft is not None:
                wsoft[prot | keep] = 0
                out = cleanmod.chroma_correct(img, wsoft, fitlab, region)
            else:
                out = cleanmod.fill_skin(img, defects, region, split=op.get("split", "auto"), protect_any=prot | keep)
        out = np.clip(np.rint(out), 0, 255).astype(np.float32)
        out[~region] = img[~region]
        out[prot] = img[prot]
        ch = (out != np.rint(img)).any(-1)
        ctx.img[k] = out
        ctx.chg[k] |= ch
        print(f"   [{op['n']}] {k}: clean mode={mode} defects={int(defects.sum())} changed={int(ch.sum())} {info}")
        ctx.log.append(dict(op=op["n"], kind=k, changed=int(ch.sum())))


def do_fringe(ctx, op):
    """Light fringe outside the black line: background-side pixels lighter than the background model, within
    `reach` px of ink and connected to clean background without crossing ink -> background fill."""
    kinds = ["bare", "clothed"] if op["k"] == "both" else [op["k"]]
    for k in kinds:
        img = ctx.img[k]
        region = region_of(img.shape, op) if ("box" in op or "poly" in op) else np.ones(img.shape[:2], bool)
        bgm = ctx.bgm[k]
        L = luma(img)
        Lb = luma(bgm)
        dev = np.abs(img - bgm).max(-1)
        C = chroma(img)
        cleanbg = (dev < op.get("clean_tol", 2.5)) & (C < 8)
        inkm = L < op.get("ink_level", 150)
        near_ink = ndi.binary_dilation(inkm, iterations=op.get("reach", 3))
        cand = region & ~inkm & near_ink & (C < op.get("max_chroma", 12)) & (dev > op.get("tol", 2.0))
        cand &= (L > Lb + op.get("min_light", 1.5)) | op.get("dark_too", False)
        # connected to clean background through non-ink pixels
        walk = (cleanbg | cand) & ~inkm
        lab, n = ndi.label(walk, structure=np.ones((3, 3)))
        okl = np.zeros(n + 1, bool)
        okl[np.unique(lab[cleanbg & region])] = True
        okl[0] = False
        defects = cand & okl[lab] & ~ctx.prot(k)
        out = img.copy()
        ys, xs = np.nonzero(defects)
        out[ys, xs] = bg_fill(bgm, ctx.noise[k], ys, xs, seed=11)
        out = np.clip(np.rint(out), 0, 255).astype(np.float32)
        ch = (out != np.rint(img)).any(-1)
        ctx.img[k] = out
        ctx.chg[k] |= ch
        print(f"   [{op['n']}] {k}: fringe changed={int(ch.sum())}")


def do_paint(ctx, op):
    """Custom python op: op['f'](ctx, k) returns a new image (float) for kind k."""
    kinds = ["bare", "clothed"] if op["k"] == "both" else [op["k"]]
    for k in kinds:
        img = ctx.img[k]
        out = op["f"](ctx, k)
        out = np.clip(np.rint(out), 0, 255).astype(np.float32)
        out[ctx.prot(k)] = img[ctx.prot(k)]
        ch = (out != np.rint(img)).any(-1)
        ctx.img[k] = out
        ctx.chg[k] |= ch
        print(f"   [{op['n']}] {k}: paint changed={int(ch.sum())}")


def do_copy(ctx, op):
    """Copy pixels of kind op['src'] into kind op['k'] inside a region (exact silhouette match)."""
    src, dst = op["src"], op["k"]
    region = region_of(ctx.img[dst].shape, op)
    if "mask_f" in op:
        region &= op["mask_f"](ctx)
    region &= ~ctx.prot(dst)
    out = ctx.img[dst].copy()
    out[region] = ctx.img[src][region]
    ch = (out != ctx.img[dst]).any(-1)
    ctx.img[dst] = out
    ctx.chg[dst] |= ch
    print(f"   [{op['n']}] {dst}: copy from {src} changed={int(ch.sum())}")


def safe_hole(hole, known):
    """Hole components that touch no known pixel cannot be membrane-filled (singular system -> NaN): drop them."""
    lab, n = ndi.label(hole, structure=np.ones((3, 3)))
    if n == 0:
        return hole
    touch = ndi.binary_dilation(known, structure=np.ones((3, 3))) & hole
    ok = np.zeros(n + 1, bool)
    ok[np.unique(lab[touch])] = True
    ok[0] = False
    return ok[lab]


def nan_guard(ctx, name):
    """r1: an op must never leave NaN / inf pixels (a whole-image blur used to spread them into a black block):
    such pixels get the last finite value (the v14 base pixel if none)."""
    for k in ctx.img:
        bad = ~np.isfinite(ctx.img[k]).all(-1)
        if bad.any():
            prev = ctx.last_ok.get(k, ctx.base[k])
            ctx.img[k][bad] = prev[bad]
            print(f"   [{name}] {k}: NaN guard replaced {int(bad.sum())} px")
        ctx.last_ok[k] = ctx.img[k].copy()


def save_state(ctx, stage):
    os.makedirs(STATE, exist_ok=True)
    for k in BASE:
        save_rgb(f"{STATE}/{stage}_{k}.png", ctx.img[k])
        save_mask(f"{STATE}/{stage}_{k}_chg.png", ctx.chg[k])
        with open(f"{STATE}/{stage}_{k}_specs.json", "w") as f:
            json.dump(ctx.specs[k], f, default=lambda o: o.tolist() if isinstance(o, np.ndarray) else
                      (int(o) if isinstance(o, np.integer) else (float(o) if isinstance(o, np.floating) else
                                                                  (bool(o) if isinstance(o, np.bool_) else str(o)))))


def load_state(ctx, stage):
    for k in BASE:
        ctx.img[k] = load_rgb(f"{STATE}/{stage}_{k}.png")
        ctx.chg[k] = load_mask(f"{STATE}/{stage}_{k}_chg.png")
        with open(f"{STATE}/{stage}_{k}_specs.json") as f:
            ctx.specs[k] = json.load(f)
        ctx.last_ok[k] = ctx.img[k].copy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ops")
    ap.add_argument("--from", dest="frm")
    ap.add_argument("--to")
    ap.add_argument("--only")
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location("ops", a.ops)
    ops = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ops)
    ctx = Ctx()
    names = [s[0] for s in ops.STAGES]
    start = 0
    if a.frm:
        start = names.index(a.frm)
        if start > 0:
            load_state(ctx, names[start - 1])
    stop = names.index(a.to) + 1 if a.to else len(names)
    for si in range(start, stop):
        name, oplist = ops.STAGES[si]
        t0 = time.time()
        print(f"== stage {name}")
        for op in oplist:
            if a.only and op["n"] not in a.only.split(","):
                continue
            t = op.get("t", "reink")
            if t == "reink":
                do_reink(ctx, op)
            elif t == "clean":
                do_clean(ctx, op)
            elif t == "fringe":
                do_fringe(ctx, op)
            elif t == "paint":
                do_paint(ctx, op)
            elif t == "copy":
                do_copy(ctx, op)
            elif t == "protect":
                for k in (["bare", "clothed"] if op["k"] == "both" else [op["k"]]):
                    ctx.extra_protect[k] |= region_of(ctx.img[k].shape, op)
            nan_guard(ctx, op["n"])
        save_state(ctx, name)
        print(f"== stage {name} done in {time.time() - t0:.0f}s; changed bare={int(ctx.chg['bare'].sum())} "
              f"clothed={int(ctx.chg['clothed'].sum())}")


if __name__ == "__main__":
    main()
