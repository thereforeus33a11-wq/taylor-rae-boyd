#!/usr/bin/env python3
"""Simulated v15 tan repaint: does freckles15 still find the lines, zones and field after the artists
repaint the tan (DECISIONS L / RULES_J J0: MED under the tee, PALE_R under the denim)?

For one view it
  1. reads the clean pair and the zones the tool finds there;
  2. repaints a COPY of both images the way the v15 artists will (colour only, nothing moved):
     - skin under the T-shirt (zone TEE)  -> MED (tan level e = 0.4, RULES_J J0 #EFB9A1 / #C68D74):
       each pixel is pushed along its own shading to e = 0.4 (so shading and line art survive), with
       a soft 6 px edge;
     - untanned skin under the denim (zone DENIM) -> PALE_R (#F8C5B5 / #D49C8A: G x 0.970, B x 1.0,
       R x 1.0 of PALE #F8CBB5), soft 3 px edge;
     the clothed image gets the same change wherever it shows that skin;
  3. runs the full tool on the repainted pair and compares: zone agreement (mean boundary shift and IoU
     of TAN / TEE / DENIM), the tan-level thresholds it picked, the density maps (correlation, ratio) and
     the acceptance checks; writes <view>_repaint_check.json and <view>_repaint_sheet.png (0.5x: clean
     bare | repainted bare | v15 on clean | v15 on repainted).
Usage:
  python3 check_repaint15.py --view back --clothed C.png --bare B.png --out DIR
Exit status 0 when the repainted run passes every acceptance check, every zone boundary moves <= 1 px on
average, and the map agrees (correlation >= 0.97, total within 5 %).
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import freckles15 as F  # noqa: E402

MED_E = 0.4
PALE = np.array([0xF8, 0xCB, 0xB5], np.float32)
PALE_R = np.array([0xF8, 0xC5, 0xB5], np.float32)


def repaint(clothed, bare, masks):
    """Return (clothed2, bare2, info): the simulated v15 repaint of a clean pair."""
    A = F.TAN_ANCHORS
    z = masks["zone"]
    E = masks["e_raw"]
    t = masks["shade"]
    lp, ls = np.log(np.array(A["pale_lit"], np.float32)), np.log(np.array(A["pale_sh"], np.float32))
    tl, ts = np.log(np.array(A["tan_lit"], np.float32)), np.log(np.array(A["tan_sh"], np.float32))
    # per-pixel log(T/P) at the pixel's own shading
    tt = np.clip(t, -0.5, 1.6)[..., None]
    logratio = (tl - lp) + tt * ((ts - tl) - (ls - lp))
    skin = masks["skin_b"]
    tee = ((z == F.Z_TEE) & skin).astype(np.float32)
    w_tee = cv2.GaussianBlur(tee, (0, 0), 6.0) * skin
    shift = np.clip(MED_E - E, -0.2, 0.8)[..., None] * w_tee[..., None]
    den = ((z == F.Z_DENIM) & skin).astype(np.float32)
    w_den = cv2.GaussianBlur(den, (0, 0), 3.0) * skin
    g = (PALE_R / PALE)                                   # (1, 0.970, 1)
    mult_den = 1.0 + (g[None, None, :] - 1.0) * w_den[..., None]
    lm = shift * logratio + np.log(mult_den)
    b2 = np.clip(np.round(bare.astype(np.float32) * np.exp(lm)), 0, 255).astype(np.uint8)
    # the clothed image: the same change where it shows the same skin
    same = masks["same"]
    c2 = clothed.copy()
    sel = same & ((w_tee > 0) | (w_den > 0))
    c2[sel] = np.clip(np.round(clothed[sel].astype(np.float32) * np.exp(lm[sel])), 0, 255).astype(np.uint8)
    info = dict(px_tee=int(tee.sum()), px_denim=int(den.sum()), px_changed_bare=int(np.any(b2 != bare, -1).sum()),
                px_changed_clothed=int(np.any(c2 != clothed, -1).sum()))
    return c2, b2, info


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--view", required=True)
    ap.add_argument("--clothed", required=True)
    ap.add_argument("--bare", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    view = F.load_view(a.view)
    c = F.load_rgb(a.clothed)[..., :3]
    b = F.load_rgb(a.bare)[..., :3]
    m0 = F.view_masks15(c, b, view)
    c2, b2, rinfo = repaint(c, b, m0)
    F.save_rgb(c2, os.path.join(a.out, view["name"] + "_clothed_repainted.png"))
    F.save_rgb(b2, os.path.join(a.out, view["name"] + "_bare_repainted.png"))
    r0 = F.apply_view15(view, c, b, masks=m0)
    r1 = F.apply_view15(view, c2, b2)
    m1 = r1["masks"]
    st1 = F.stats15(view, r1, detect=True)
    acc1 = F.acceptance15(view, r1, st1)
    out = dict(view=view["name"], repaint=rinfo,
               levels_before={F.ZONE_NAMES[k]: v for k, v in m0["levels"].items()},
               levels_after={F.ZONE_NAMES[k]: v for k, v in m1["levels"].items()},
               thresholds_before={F.ZONE_NAMES[k]: v for k, v in m0["thr"].items()},
               thresholds_after={F.ZONE_NAMES[k]: v for k, v in m1["thr"].items()})
    iou, shift = {}, {}
    for zz in (F.Z_TAN, F.Z_TEE, F.Z_DENIM):
        A_, B_ = m0["zone"] == zz, m1["zone"] == zz
        u = (A_ | B_).sum()
        iou[F.ZONE_NAMES[zz]] = round(float((A_ & B_).sum() / u), 4) if u else None
        # mean boundary shift = changed pixels / boundary length (IoU alone punishes thin zones)
        per = (A_ & ~cv2.erode(A_.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)).sum()
        shift[F.ZONE_NAMES[zz]] = round(float((A_ ^ B_).sum() / per), 3) if per else None
    out["zone_iou"] = iou
    out["zone_boundary_shift_px"] = shift
    d0, d1 = r0["dd"]["dens_smooth"], r1["dd"]["dens_smooth"]
    sel = (d0 > 0.5) | (d1 > 0.5)
    out["map_corr"] = round(float(np.corrcoef(d0[sel], d1[sel])[0, 1]), 4)
    out["map_total_ratio"] = round(float(d1.sum() / max(d0.sum(), 1e-6)), 4)
    s0 = (m0["tan_step"]).sum()
    out["tan_step_px"] = [int(s0), int(m1["tan_step"].sum())]
    st0 = F.stats15(view, r0, detect=False)
    out["zone_map_ratio_after_over_before"] = {
        k: round(st1["zones"][k]["map_mean"] / st0["zones"][k]["map_mean"], 3)
        for k in st0["zones"] if k in st1["zones"] and st0["zones"][k]["map_mean"] > 1}
    out["acceptance_after"] = acc1
    bad = [x for x in acc1 if not x["ok"]]
    ok_zone = all(v is None or v <= 1.0 for v in shift.values())
    ok_map = out["map_corr"] >= 0.97 and 0.95 <= out["map_total_ratio"] <= 1.05
    out["ok"] = bool(not bad and ok_zone and ok_map)
    with open(os.path.join(a.out, view["name"] + "_repaint_check.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    sheet = []
    for img in (b, b2, r0["bare"], r1["bare"]):
        sheet.append(cv2.resize(img, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
        sheet.append(np.full((sheet[-1].shape[0], 8, 3), 255, np.uint8))
    F.save_rgb(np.concatenate(sheet[:-1], 1), os.path.join(a.out, view["name"] + "_repaint_sheet.png"))
    print("%s repaint: boundary shift px %s, zone IoU %s, map corr %.3f, total ratio %.3f, thresholds %s -> %s, acceptance %d/%d %s" % (
        view["name"], shift, iou, out["map_corr"], out["map_total_ratio"], out["thresholds_before"],
        out["thresholds_after"], len(acc1) - len(bad), len(acc1), "OK" if out["ok"] else "FAIL"))
    for x in bad:
        print("  FAIL", x)
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
