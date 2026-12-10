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
WORK = SCR + "/fix16/outline/herright/work"
R1 = SCR + "/fix16/outline/herright/r1"
STATE = R1 + "/state"
sys.path.insert(0, TOOLS)
sys.path.insert(0, WORK)
sys.path.insert(0, SCR + "/fix16/outline/herright/r1")
import reink_hr as reink  # noqa: E402
import clean as cleanmod  # noqa: E402
import safefill  # noqa: E402
safefill.install()
from common import (background_model, bg_fill, chroma, ink_masks, load_mask, load_rgb, luma, parse_points,  # noqa: E402
                    poly_mask, save_mask, save_rgb)

BASE = {k: SCR + f"/fix14/herright/{k}_v14.png" for k in ("bare", "clothed")}
PROTECT = {k: TOOLS + f"/masks/protect_herright_{k}.png" for k in ("bare", "clothed")}
GEOM = ("band_ramp", "curve", "nin", "w", "b", "a", "band_col", "ink_col", "valid", "ramp", "ends", "corners", "xfade", "sharpen")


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

    def prot(self, k, op=None):
        m = self.protect[k] | self.extra_protect[k]
        if op and op.get("pzone"):
            m = m.copy()
            for nm in op["pzone"]:
                if nm in self.zones[k]:
                    m |= self.zones[k][nm]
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
    try:
        spec = reink.build_spec(img, ctx.bgm[k], ctx.noise[k], a, sel, pick, mode)
    finally:
        reink.OUTER_ANY["dir"] = None
    if op is not None:
        spec["keep_band"] = op.get("keep_band", False)
        spec["keep_min"] = op.get("keep_min", 0)
        spec["nokeep"] = op.get("nokeep", [])
        spec["keepA"] = op.get("keepA", True)
        spec["keepA_min"] = op.get("keepA_min", 30)
        spec["band_ramp"] = op.get("band_ramp", 1.0)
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
        if op.get("band_f"):
            spec["b"] = np.asarray(op["band_f"](spec), float)
        if op.get("flat_band_col"):
            bc = np.asarray(spec["band_col"], float)
            spec["band_col"] = np.broadcast_to(np.asarray(op["flat_band_col"], float), bc.shape).copy()
        if op.get("band_fade"):
            # her-right: the band fades out by colour (toward the skin) near (cx, cy), keeping its width, so the
            # line's measured width does not jump where a thinning band stops being read as band
            cx, cy, r0, r1, skin = op["band_fade"]
            Z = np.asarray(spec["curve"], float)
            t = np.clip((np.hypot(Z[:, 0] - cx, Z[:, 1] - cy) - r0) / (r1 - r0), 0, 1)
            t = t * t * (3 - 2 * t)
            bc = np.asarray(spec["band_col"], float)
            spec["band_col"] = t[:, None] * bc + (1 - t[:, None]) * np.asarray(skin, float)[None]
        if op.get("width_f"):
            spec["w"] = np.asarray(op["width_f"](spec), float)
    return spec


def apply_target(spec, T, smooth=2.0):
    """Move the smoothed curve onto a target polyline (nearest-point projection), inside the cut-end ramps."""
    from scipy.spatial import cKDTree
    from common import gsmooth1d, parse_points
    import paint_hr as pbk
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
                for g in GEOM + ("keep_band", "keep_min", "nokeep", "keepA", "keepA_min"):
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
        if op.get("keep_in") is not None and spec["mode"] == "edge":
            out, ch = keep_interior(ctx.img[k], out, spec, float(op["keep_in"]))
            res[k] = (out, ch, roi, spec, how)
        if spec["mode"] == "edge" and op.get("scrub", True):
            out2, ch2 = edge_scrub(ctx, k, ctx.img[k], out, spec)
            out, ch = out2, ch | ch2
            res[k] = (out, ch, roi, spec, how)
        if op.get("resid"):
            if k == "clothed" and how == "copied" and "bare" in res:
                pass
            out2, ch2 = residue_clean(ctx, k, out, spec, depth=float(op["resid"]), dark=op.get("resid_dark", False))
            out, ch = out2, ch | ch2
            res[k] = (out, ch, roi, spec, how)
        ctx.img[k] = out
        ctx.chg[k] |= ch
        if spec["mode"] == "edge":
            ctx.zones[k][op["n"]] = line_zone(out.shape, spec)
        ctx.specs[k].append(slim(spec, op["n"], op["a"]))
        if os.environ.get("DBG") and how in ("own",) and spec["mode"] in ("edge", "center"):
            try:
                os.makedirs(R1 + "/dbg", exist_ok=True)
                reink.debug_overlay(ctx.base[k] if False else out, spec, roi, f"{R1}/dbg/{op['n']}_{k}_dbg.png", scale=2)
            except Exception as e:  # noqa: BLE001
                print("dbg fail", e)
        st = spec.get("stats", {})
        print(f"   [{op['n']}] {k}: {how} ends={spec['ends']} roi={roi} changed={int(ch.sum())} "
              f"w {st.get('w_raw_med', 0):.2f}->{st.get('w_new_med', 0):.2f} band={st.get('band_target', 0):.2f} "
              f"shift={st.get('max_shift', 0):.2f}")
        ctx.log.append(dict(op=op["n"], kind=k, how=how, roi=list(map(int, roi)), changed=int(ch.sum()), stats=st))


def keep_interior(before, out, spec, depth):
    """her-right: put back the pre-op pixels deeper than (new ink width + depth) inside the line, so a re-ink without
    a band only replaces the line itself (cloth shading next to the edge is kept)."""
    from scipy.spatial import cKDTree
    Z = np.asarray(spec["curve"], float); nin = np.asarray(spec["nin"], float)
    w = np.asarray(spec["w"], float); a_ = np.asarray(spec["a"], float); v = np.asarray(spec["valid"], bool)
    ch = (np.rint(before) != np.rint(out)).any(-1)
    ys, xs = np.nonzero(ch)
    if len(ys) == 0:
        return out, ch
    P = np.column_stack([xs, ys]).astype(float)
    _, kk = cKDTree(Z).query(P)
    rel = P - Z[kk]
    d = (rel * nin[kk]).sum(1) - a_[kk]
    Lb = before[ys, xs] @ np.array([0.2126, 0.7152, 0.0722])
    back = (d > w[kk] + depth) & ((Lb > 110) | (depth >= 1.2))
    o = out.copy()
    o[ys[back], xs[back]] = before[ys[back], xs[back]]
    return o, (np.rint(before) != np.rint(o)).any(-1)


def edge_scrub(ctx, k, before, out, spec, tol=16.0):
    """her-right: old band-edge / anti-aliasing pixels the render left untouched just inside the new band (they show
    as pale dots against the new blue-grey band) are replaced by the expected band-to-skin ramp colour."""
    from scipy.spatial import cKDTree
    from common import is_bandlike, gsmooth1d
    Z = np.asarray(spec["curve"], float); nin = np.asarray(spec["nin"], float)
    w = np.asarray(spec["w"], float); b = np.asarray(spec["b"], float); a_ = np.asarray(spec["a"], float)
    v = np.asarray(spec["valid"], bool)
    bc = np.asarray(spec["band_col"], float) if "band_col" in spec else None
    if bc is None or not v.any() or b.max() < 0.3:
        return out, np.zeros(out.shape[:2], bool)
    if bc.ndim == 1:
        bc = np.broadcast_to(bc, (len(Z), 3))
    BR = float(spec.get("band_ramp", 0) or 0)
    reach = float((w + b).max() + BR + 12)
    H, W_ = out.shape[:2]
    x0 = int(max(0, Z[v, 0].min() - reach)); x1 = int(min(W_, Z[v, 0].max() + reach + 1))
    y0 = int(max(0, Z[v, 1].min() - reach)); y1 = int(min(H, Z[v, 1].max() + reach + 1))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    P = np.column_stack([xx.ravel(), yy.ravel()]).astype(float)
    _, kk = cKDTree(Z).query(P)
    rel = P - Z[kk]
    d = (rel * nin[kk]).sum(1) - a_[kk]
    t = np.column_stack([nin[:, 1], -nin[:, 0]])
    lat = np.abs((rel * t[kk]).sum(1))
    inner = w[kk] + b[kk]
    ok = v[kk] & (lat < 0.9) & (b[kk] > 0.3)
    sub = out[y0:y1, x0:x1].reshape(-1, 3).astype(np.float64)
    L = sub @ np.array([0.2126, 0.7152, 0.0722])
    C = sub.max(1) - sub.min(1)
    deep = ok & (d >= inner + BR + 2.5) & (d < inner + BR + 7.0) & (L > 70) & ~is_bandlike(sub.astype(np.float32))
    if deep.sum() < 10:
        return out, np.zeros(out.shape[:2], bool)
    skin = np.full((len(Z), 3), np.nan)
    for c in range(3):
        sm = np.bincount(kk[deep], weights=sub[deep, c], minlength=len(Z))
        cn = np.bincount(kk[deep], minlength=len(Z))
        skin[:, c] = np.where(cn > 0, sm / np.maximum(cn, 1), np.nan)
    good = np.isfinite(skin[:, 0])
    idx = np.arange(len(Z))
    for c in range(3):
        skin[:, c] = np.interp(idx, idx[good], skin[good, c])
    skin = gsmooth1d(skin, 3.0, spec["closed"])
    zone = ok & (d >= inner - 1.0) & (d < inner + BR + 1.5)
    same = (np.abs(np.rint(before[y0:y1, x0:x1]) - np.rint(out[y0:y1, x0:x1])).max(-1) < 14).ravel()
    tt = np.clip(1.0 - (d - inner) / max(BR, 1.0), 0, 1)
    E = tt[:, None] * bc[kk] + (1 - tt[:, None]) * skin[kk]
    dev = np.abs(sub - E).max(1)
    Ls = skin[kk] @ np.array([0.2126, 0.7152, 0.0722])
    Cs = skin[kk].max(1) - skin[kk].min(1)
    freckle = (L < Ls - 15) & (C > 0.8 * Cs)
    light = ok & (d >= inner - 1.0) & (d < inner + BR + 3.0) & (L > Ls + 12) & (C < 0.75 * Cs)
    fix = ((zone & same & (dev > tol)) | light) & ~freckle
    prot = ctx.prot(k)[y0:y1, x0:x1].ravel()
    fix &= ~prot
    ch = np.zeros(out.shape[:2], bool)
    if not fix.any():
        return out, ch
    o = out.copy()
    r = o[y0:y1, x0:x1].reshape(-1, 3)
    r[fix] = np.rint(E[fix])
    o[y0:y1, x0:x1] = r.reshape(y1 - y0, x1 - x0, 3)
    ch[y0:y1, x0:x1] = fix.reshape(y1 - y0, x1 - x0)
    return o, ch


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
    rampw = np.where(b[kk] > 0.3, float(spec.get("band_ramp", 0) or 0), 0.0)
    inner = w[kk] + b[kk] + rampw
    zone = v[kk] & (lat < 0.9) & (d >= w[kk] + b[kk] + 0.3) & (d < inner + depth)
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
        # herleft patch: the old band's darker / lighter inner-edge rim left as dots or a thin line
        drel = zr & np.isfinite(Lmed) & (Lsub < Lmed - 6) & (Lsub > 60)
        if drel.any():
            res = res | drel.ravel()
        light = zr & np.isfinite(Lmed) & (Lsub > Lmed + 14)
        if light.any():
            lab_, n_ = ndi.label(light, structure=np.ones((3, 3)))
            sz = ndi.sum(light, lab_, np.arange(1, n_ + 1))
            okl = np.zeros(n_ + 1, bool)
            okl[1:] = sz <= 10
            res = res | okl[lab_].ravel()
        ring = (v[kk] & (lat < 0.9) & (d >= w[kk] + b[kk] + 0.3) & (d < inner + 3.0)).reshape(Lsub.shape)
        lring = ring & np.isfinite(Lmed) & (Lsub > Lmed + 10)
        if lring.any():
            res = res | lring.ravel()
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


def do_vec(ctx, op):
    """Re-vectorise the ink strokes inside a polygon (vecline.revector)."""
    import vecline
    kinds = ["bare", "clothed"] if op["k"] == "both" else [op["k"]]
    for k in kinds:
        img = ctx.img[k]
        region = region_of(img.shape, op) & ~ctx.prot(k, op)
        if "excl" in op:
            for ep in op["excl"]:
                region &= ~poly_mask(img.shape, parse_points(ep))
        out, ch = vecline.revector(img, region, target_w=op.get("w", 2.7), smooth=op.get("smooth", 2.0),
                                   wsmooth=op.get("wsmooth", 3.0), protect=ctx.prot(k, op), ink_level=op.get("ink_level", 100),
                                   min_spur=op.get("min_spur", 5), tip_frac=op.get("tip_frac", 0.55),
                                   tip_len=op.get("tip_len", 6.0), wmin=op.get("wmin", 1.2),
                                   ink_col=op.get("ink_col"))
        ctx.img[k] = out
        ctx.chg[k] |= ch
        print(f"   [{op['n']}] {k}: vec changed={int(ch.sum())}")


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



def do_restore(ctx, op):
    """Put base pixels back inside op['mask_f'](ctx, k) and protect them from later ops (other jobs' features)."""
    kinds = ["bare", "clothed"] if op["k"] == "both" else [op["k"]]
    for k in kinds:
        m = op["mask_f"](ctx, k) & ~ctx.protect[k]
        n = int(((ctx.img[k] != ctx.base[k]).any(-1) & m).sum())
        ctx.img[k][m] = ctx.base[k][m]
        if op.get("lock", True):
            ctx.extra_protect[k] |= m
        print(f"   [{op['n']}] {k}: restored {n} px (mask {int(m.sum())})")

def do_auto(ctx, op):
    """Re-ink every silhouette edge chain (and optionally every internal stroke) inside a region box."""
    from silhouette import edge_chains
    k = op["k"]
    x0, y0, x1, y1 = op["box"]
    img = ctx.img[k]
    chains = edge_chains(img, {"bg_model": ctx.bgm[k]}, roi=(x0, y0, x1, y1))
    n = 0
    for i, c in enumerate(chains if "edge" in op else []):
        P = np.asarray(c["pts"], float)
        if len(P) < op.get("min_edge", 15):
            continue
        inside = (P[:, 0] >= x0) & (P[:, 0] < x1) & (P[:, 1] >= y0) & (P[:, 1] < y1)
        if inside.mean() < 0.5:
            continue
        P = P[inside]
        m = len(P) // 2
        pk = P[m] + np.asarray(c["out"], float)[inside][m] * 0.6
        bx = [max(x0, P[:, 0].min() - 1), max(y0, P[:, 1].min() - 1), min(x1, P[:, 0].max() + 2), min(y1, P[:, 1].max() + 2)]
        sub = {"n": f"{op['n']}_e{i}", "k": k, "share": False, "resid": op.get("resid", 0),
               "a": ["--box"] + [f"{v:.1f}" for v in bx] + ["--pick", f"{pk[0]:.2f},{pk[1]:.2f}"] + list(op.get("edge", []))}
        for kk in ("pzone", "keepA", "keepA_min", "nokeep", "keep_min"):
            if kk in op:
                sub[kk] = op[kk]
        do_reink(ctx, sub)
        n += 1
    if op.get("center") is not None:
        path = f"{WORK}/sil_{k}/contours.json"
        J = json.load(open(path))
        items = J.get("items", J.get("contours"))
        for it in items:
            if it["type"] != "internal_stroke" or it["length"] < op.get("min_center", 10):
                continue
            bb = it["bbox"]
            if not (bb[0] >= x0 and bb[2] <= x1 and bb[1] >= y0 and bb[3] <= y1):
                continue
            if it["id"] in op.get("skip", []):
                continue
            sub = {"n": f"{op['n']}_{it['id']}", "k": k, "share": False,
                   "a": ["--contours", path, "--contour-id", it["id"], "--mode", "center"] + list(op["center"])}
            if "pzone_all" in op:
                sub["pzone"] = list(ctx.zones[k].keys())
            do_reink(ctx, sub)
            n += 1
    print(f"   [{op['n']}] {k}: auto re-inked {n} chains")


def oplook(ctx, before, name):
    """before | after crop (3x, nearest) of each op's changed area, for review"""
    os.makedirs(R1 + "/look/ops", exist_ok=True)
    for k in BASE:
        ch = (np.rint(before[k]) != np.rint(ctx.img[k])).any(-1)
        if not ch.any():
            continue
        ys, xs = np.nonzero(ch)
        x0, x1 = max(0, xs.min() - 12), min(ch.shape[1], xs.max() + 13)
        y0, y1 = max(0, ys.min() - 12), min(ch.shape[0], ys.max() + 13)
        s = 3 if max(x1 - x0, y1 - y0) < 260 else (2 if max(x1 - x0, y1 - y0) < 420 else 1)
        a = Image.fromarray(np.clip(np.rint(before[k][y0:y1, x0:x1]), 0, 255).astype(np.uint8)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
        b = Image.fromarray(np.clip(np.rint(ctx.img[k][y0:y1, x0:x1]), 0, 255).astype(np.uint8)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
        o = Image.new("RGB", (a.width * 2 + 6, a.height), (255, 255, 255))
        o.paste(a, (0, 0)); o.paste(b, (a.width + 6, 0))
        o.save(f"{R1}/look/ops/{name}_{k}_{x0}_{y0}.png")


def save_state(ctx, stage):
    os.makedirs(STATE, exist_ok=True)
    for k in BASE:
        save_rgb(f"{STATE}/{stage}_{k}.png", ctx.img[k])
        save_mask(f"{STATE}/{stage}_{k}_chg.png", ctx.chg[k])
        save_mask(f"{STATE}/{stage}_{k}_xprot.png", ctx.extra_protect[k])
        zn = sorted(ctx.zones[k])
        np.savez_compressed(f"{STATE}/{stage}_{k}_zones.npz", names=np.array(zn),
                            **{f"z{i}": np.packbits(ctx.zones[k][n]) for i, n in enumerate(zn)})
        with open(f"{STATE}/{stage}_{k}_specs.json", "w") as f:
            json.dump(ctx.specs[k], f, default=lambda o: o.tolist() if isinstance(o, np.ndarray) else
                      (int(o) if isinstance(o, np.integer) else (float(o) if isinstance(o, np.floating) else
                                                                  (bool(o) if isinstance(o, np.bool_) else str(o)))))


def load_state(ctx, stage):
    for k in BASE:
        ctx.img[k] = load_rgb(f"{STATE}/{stage}_{k}.png")
        ctx.chg[k] = load_mask(f"{STATE}/{stage}_{k}_chg.png")
        if os.path.exists(f"{STATE}/{stage}_{k}_xprot.png"):
            ctx.extra_protect[k] = load_mask(f"{STATE}/{stage}_{k}_xprot.png")
        if os.path.exists(f"{STATE}/{stage}_{k}_zones.npz"):
            z = np.load(f"{STATE}/{stage}_{k}_zones.npz")
            H, W = ctx.img[k].shape[:2]
            ctx.zones[k] = {str(n): np.unpackbits(z[f"z{i}"])[:H * W].reshape(H, W).astype(bool)
                            for i, n in enumerate(z["names"])}
        with open(f"{STATE}/{stage}_{k}_specs.json") as f:
            ctx.specs[k] = json.load(f)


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
            _before = {kk: ctx.img[kk].copy() for kk in BASE} if os.environ.get("OPLOOK") else None
            if t == "reink":
                do_reink(ctx, op)
            elif t == "clean":
                do_clean(ctx, op)
            elif t == "restore":
                do_restore(ctx, op)
            elif t == "fringe":
                do_fringe(ctx, op)
            elif t == "paint":
                do_paint(ctx, op)
            elif t == "copy":
                do_copy(ctx, op)
            elif t == "vec":
                do_vec(ctx, op)
            elif t == "auto":
                do_auto(ctx, op)
            elif t == "protect":
                for k in (["bare", "clothed"] if op["k"] == "both" else [op["k"]]):
                    if "mask_f" in op:
                        ctx.extra_protect[k] |= op["mask_f"](ctx, k)
                    else:
                        ctx.extra_protect[k] |= region_of(ctx.img[k].shape, op)
            elif t == "unprotect":
                for k in (["bare", "clothed"] if op["k"] == "both" else [op["k"]]):
                    ctx.extra_protect[k] &= ~op["mask_f"](ctx, k)
            if _before is not None:
                oplook(ctx, _before, op["n"])
        save_state(ctx, name)
        print(f"== stage {name} done in {time.time() - t0:.0f}s; changed bare={int(ctx.chg['bare'].sum())} "
              f"clothed={int(ctx.chg['clothed'].sum())}")


if __name__ == "__main__":
    main()
