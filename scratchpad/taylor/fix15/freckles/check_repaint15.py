#!/usr/bin/env python3
"""Independent tan-repaint test for freckles15: does the tool still find the zones, the levels and the
field after the artists repaint the tan the v15 way (RULES_V15 sections 2.3 and 3)?

The repaint does NOT use anything the tool derives from the tan (no zones, no levels, no tan-level
thresholds). It is built from the garment geometry of the clothed image and the rulebook's edge table:
  - garments: pixels where the clothed image differs from the bare one, by colour: the tee (white,
    grey and blue-grey cloth plus its red trim, above the view's y_tee_split), the shorts (blue, below
    it). Gloves (red, below the split), the visor (the view's head polygon) and the feet (below
    y_feet_split) are left alone (hands stay TAN, RULES_V15 3.2 "Hands"; straps and soles are not part
    of this test). Garment ink next to a garment counts as garment.
  - signed distance d from the clothed garment's edge into the skin of the SAME body part (the view's
    part polygons split by the art's own ink, freckles15.part_labels), positive on the exposed side;
  - RULES_V15 3.2 edges: shorts crisp, w = 18; sleeves soft w = 12, R = 25; neckline (exposed torso skin
    above the view's y_chest) soft, front w = -13, R = 25 (the 50 % line 13 px under the collar), other
    views w = -7, R = 14; crop hem soft w = 9 (w = 4 between the breasts, front x 770-830), R per G3:
    80 (default b) or 40 (--crop-r 40, option a);
  - base-tone map e_target = min(0.4 + 0.6 a_tee, a_den) (2.3 step 4; MED e = --med-e, default 0.4);
  - colour, two methods:
      retone : tokens15.retone15, the rulebook's own repaint (log-RGB fit, shading and texture kept);
      lab    : an additive CIE Lab shift with a different colour model: the pixel's own pale fraction
               from a plain G/R test, shifted by Lab(target base colour) - Lab(current base colour);
    the clothed image gets the same per-pixel change wherever it shows the same skin.
Truth (from the painted e_target, not from the tool):
  TEE   skin under the tee, a_tee <= 0.05 and >= 8 px from the exposed skin  -> tool zone TEE  >= 0.98
  TAN   exposed skin, a_tee and a_den >= 0.95 and >= 6 px from a garment     -> tool zone TAN  >= 0.98
  DENIM a_den <= 0.05, >= 3 px from the painted 50 % line                    -> tool zone DENIM >= 0.98
  boundary: tool TEE vs painted e_target < 0.7 (the 50 % point between MED and TAN) and tool DENIM vs
            painted e_target < 0.5, as (pixels that differ) / (boundary length) <= 2.0 px each (a crisp
            edge may be 1.5-3 px wide, RULES_V15 3.1), within 60 px of a garment edge;
  map: the noise-free map over the deep TEE truth stays at the under-tee level (repainted / clean run of
       the same view within 0.90-1.10); over TAN truth that lies beyond every ramp in BOTH runs (tee and
       denim ramp >= 0.99) and outside the butt patch (share < 0.05 in both) within 0.95-1.05. Within a
       ramp the map follows the line, and the repaint moves the lines (the v14 sleeve bands ride 13-40 px
       up the arm, the v14 crescent is replaced by the 18 px band), so there the clean run is no
       reference; the ramps and the patch are checked by acceptance15 on the repainted run;
  acceptance15 passes on the repainted pair.
Usage:
  python3 check_repaint15.py --view front --clothed C.png --bare B.png --out DIR [--method retone|lab]
                             [--med-e 0.4] [--crop-r 80] [--hand-factor X] [--w-crop W] [--tag NAME]
  python3 check_repaint15.py --view front --clothed C.png --bare B.png --out DIR \\
                             --repainted C2.png B2.png     (test a pair someone else repainted: margin
                             truth only, TEE >= 30 px under the tee, TAN >= 45 px from any garment)
Writes <view>_<tag>_repaint_check.json, <view>_<tag>_repaint_sheet.png (0.5x: clean bare | repainted
bare | tool zones on the repainted pair | painted truth) and the repainted pair. Exit 0 when every
criterion holds.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "rules"))
import freckles15 as F  # noqa: E402
import tokens15 as T  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

EDGES = dict(den=(18.0, None), sleeve=(12.0, 25.0), crop=(9.0, 80.0), crop_mid=(4.0, 80.0),
             neck_front=(-13.0, 25.0), neck=(-7.0, 14.0))
LIM = dict(tee=0.98, tan=0.98, denim=0.98, shift_tee=2.0, shift_den=2.0, map_tee=(0.90, 1.10),
           map_tan=(0.95, 1.05))


def own_skin(img):
    """Plain skin test (not the tool's): warm, light, R > G > B."""
    a = img[..., :3].astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    lm = 0.299 * R + 0.587 * G + 0.114 * B
    s = (R > G) & (G > B) & (R - B > 25) & (lm > 80) & (G / (R + 1e-3) < 0.90)
    return cv2.morphologyEx(s.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)


def garments(clothed, bare, view):
    """(tee, shorts, excluded) garment masks of the clothed image, by colour and the view's landmarks."""
    H, W = bare.shape[:2]
    LM = view["landmarks"]
    ys, yf = LM.get("y_tee_split", 820), LM.get("y_feet_split", 10 ** 6)
    yy = np.mgrid[0:H, 0:W][0]
    diff = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) > 6
    c = clothed[..., :3].astype(np.float32)
    R, G, B = c[..., 0], c[..., 1], c[..., 2]
    lm = 0.299 * R + 0.587 * G + 0.114 * B
    sat = c.max(-1) - c.min(-1)
    blue = B > R + 6
    red = (R > G + 60) & (R > B + 50)
    neutral = (sat < 45) & (lm > 110)
    dark = lm < 110
    head = F.polys_mask((H, W), view.get("nodot", {}).get("head", []))
    feet = yy >= yf
    tee = diff & (yy < ys) & (blue | red | neutral) & ~head
    den = diff & (yy >= ys) & blue & ~feet
    glove = diff & (yy >= ys) & red & ~feet
    for m in (tee, den):
        near = cv2.dilate(m.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
        m |= diff & dark & near & ~head & ~feet & ~glove
    out = []
    for m in (tee, den):
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        keep = st[:, 4] >= 300
        keep[0] = False
        out.append(keep[lab])
    excl = head | feet | cv2.dilate(glove.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    return out[0], out[1], excl


def signed_dist(cover, skin, labels):
    """Per body part: + distance from an exposed skin pixel to the garment, - distance from a covered
    skin pixel to the part's exposed skin; also the index of the exposed pixel a covered one is nearest."""
    H, W = cover.shape
    sd = np.full((H, W), 1e4, np.float32)
    near_y = np.zeros((H, W), np.int32)
    near_x = np.zeros((H, W), np.int32)
    expo = skin & ~cover
    for k in np.unique(labels[skin]):
        if k == 0:
            continue
        pk = labels == k
        ck, ek = cover & pk, expo & pk
        if not ck.any() or not ek.any():
            continue
        dout = ndi.distance_transform_edt(~ck)
        din, (iy, ix) = ndi.distance_transform_edt(~ek, return_indices=True)
        sel = ek
        sd[sel] = dout[sel]
        sel = ck & skin
        sd[sel] = -din[sel]
        near_y[pk], near_x[pk] = iy[pk], ix[pk]
    return sd, near_y, near_x


def paint_targets(view, clothed, bare, med_e):
    H, W = bare.shape[:2]
    tee, den, excl = garments(clothed, bare, view)
    skin_b = own_skin(bare)
    nd, ndn = view.get("nodot", {}), view.get("nodot_nontan", {})
    own_colour = F.polys_mask((H, W), sum((list(nd.get(k, [])) for k in ("head", "areola", "navel")), []) +
                              list(ndn.get("bandaid", [])) + list(ndn.get("tuft", [])))
    skin = skin_b & ~own_colour & ~excl
    fake = dict(fg=~F.background_mask(bare), hair=F.hair_mask(bare, 1), ink=F.line_mask(bare),
                img_bare=bare[..., :3])
    labels = F.part_labels(view, fake, (H, W))
    parts = view["parts"]
    kind = {i + 1: p["kind"] for i, p in enumerate(parts)}
    lev = {i + 1: p.get("levels", {}) for i, p in enumerate(parts)}
    sd_t, ny, nx = signed_dist(tee & skin_b, skin, labels)
    sd_d, _, _ = signed_dist(den & skin_b, skin, labels)
    # edge type of every tee edge, from the exposed pixel it belongs to
    yy, xx = np.mgrid[0:H, 0:W]
    ey = np.where(sd_t >= 0, yy, ny)
    ex = np.where(sd_t >= 0, xx, nx)
    lab_e = labels[ey, ex]
    w_t = np.full((H, W), EDGES["crop"][0], np.float32)
    R_t = np.full((H, W), EDGES["crop"][1], np.float32)
    for k, kd in kind.items():
        m = lab_e == k
        if kd == "arm":
            w_t[m], R_t[m] = EDGES["sleeve"]
        elif kd == "torso":
            yc = lev[k].get("y_chest", 540)
            neck = m & (ey < yc)
            nk = "neck_front" if view["name"] == "front" else "neck"
            w_t[neck], R_t[neck] = EDGES[nk]
            if view["name"] == "front":
                mid = m & (ey >= yc) & (ex >= 770) & (ex <= 830)
                w_t[mid], R_t[mid] = EDGES["crop_mid"]
    a_tee = T.s_ramp(sd_t, w_t, R_t).astype(np.float32)
    a_den = T.crisp(sd_d, EDGES["den"][0]).astype(np.float32)
    a_tee = np.where(np.abs(sd_t) < 1e3, a_tee, 1.0)
    a_den = np.where(np.abs(sd_d) < 1e3, a_den, 1.0)
    et = np.minimum(med_e + (1.0 - med_e) * a_tee, a_den).astype(np.float32)
    # far (>= 60 px) from every garment the art is tan and stays tan, so a pixel there that reads PALE by the
    # plain G/R test is not untanned skin but shaded blonde hair or an own-colour detail; the repaint would
    # tan it (r1: herleft's hair over the back, 14k px, turned into tan skin). Left out of the repaint.
    a = bare[..., :3].astype(np.float32)
    P0 = np.array(T.CUR[view["name"]]["pale"], np.float32)
    T0 = np.array(T.CUR[view["name"]]["tan"], np.float32)
    c_gr = (P0[1] / P0[0] - a[..., 1] / (a[..., 0] + 1e-3)) / (P0[1] / P0[0] - T0[1] / T0[0])
    pale_far = skin & (sd_t >= 60) & (sd_d >= 60) & (c_gr < 0.5)
    skin = skin & ~pale_far
    et = np.where(skin, et, 1.0)
    return dict(tee=tee, den=den, excl=excl, skin=skin, skin_b=skin_b, labels=labels, sd_tee=sd_t, sd_den=sd_d,
                a_tee=a_tee, a_den=a_den, e_target=et, w_tee=w_t, pale_far_px=int(pale_far.sum()))


def lab_of(rgb):
    x = np.asarray(rgb, np.float32).reshape(-1, 1, 3) / 255.0
    return cv2.cvtColor(x, cv2.COLOR_RGB2LAB).reshape(-1, 3)


def repaint_lab(img, mask, view, et):
    """Additive Lab shift: Lab(new) = Lab(pixel) + Lab(C_new(e_target)) - Lab(C_cur(c)), with c the pixel's own
    tan fraction from a plain G/R test (current pale -> 0, current tan -> 1), C_cur(c) = P^(1-c) T^c of the
    view's current lit anchors and C_new(e) = PALE_R^(1-e) T^e (the view's own tan stays as it is)."""
    P = np.array(T.CUR[view["name"]]["pale"], np.float32)
    Tn = np.array(T.CUR[view["name"]]["tan"], np.float32)
    a = img[..., :3].astype(np.float32)
    gr = a[..., 1] / (a[..., 0] + 1e-3)
    gp, gt = P[1] / P[0], Tn[1] / Tn[0]
    c = np.clip((gp - gr) / (gp - gt), 0, 1)
    cb = cv2.GaussianBlur(np.where(mask, c, 0).astype(np.float32), (0, 0), 1.5) / \
        np.maximum(cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.5), 1e-3)
    m = mask & ~((et >= 0.999) & (cb >= 0.97))
    cur = np.exp((1 - cb[m])[:, None] * np.log(P)[None] + cb[m][:, None] * np.log(Tn)[None])
    new = np.exp((1 - et[m])[:, None] * np.log(T.PALE_R_LIT)[None] + et[m][:, None] * np.log(Tn)[None])
    d = lab_of(new) - lab_of(cur)
    L = cv2.cvtColor((a[m] / 255.0).reshape(-1, 1, 3), cv2.COLOR_RGB2LAB).reshape(-1, 3) + d
    rgb = cv2.cvtColor(L.reshape(-1, 1, 3).astype(np.float32), cv2.COLOR_LAB2RGB).reshape(-1, 3) * 255.0
    out = a.copy()
    out[m] = np.clip(rgb, 0, 255)
    return out


def repaint(view, clothed, bare, pt, method):
    skin, et = pt["skin"], pt["e_target"]
    if method == "retone":
        b2 = T.retone15(bare, skin, view["name"], et)
    else:
        b2 = repaint_lab(bare, skin, view, et)
    b2 = np.clip(np.round(b2), 0, 255).astype(np.uint8)
    same = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) <= 2
    ch = np.any(b2 != bare[..., :3], -1)
    c2 = clothed[..., :3].copy()
    sel = same & ch
    ratio = (b2.astype(np.float32) + 0.5) / (bare[..., :3].astype(np.float32) + 0.5)
    c2[sel] = np.clip(np.round(clothed[sel][:, :3].astype(np.float32) * ratio[sel]), 0, 255).astype(np.uint8)
    return c2, b2, dict(px_changed_bare=int(ch.sum()), px_changed_clothed=int(np.any(c2 != clothed[..., :3], -1).sum()))


def shift_px(tool, truth, region):
    t, r = tool & region, truth & region
    per = (r & ~cv2.erode(r.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)).sum()
    return round(float((t ^ r).sum() / per), 3) if per else None


def frac(zone, z, m):
    return (round(float((zone[m] == z).mean()), 4), int(m.sum())) if m.any() else (None, 0)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--view", required=True)
    ap.add_argument("--clothed", required=True)
    ap.add_argument("--bare", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--method", choices=("retone", "lab"), default="retone")
    ap.add_argument("--med-e", type=float, default=T.E_MED)
    ap.add_argument("--crop-r", type=float, default=EDGES["crop"][1], help="crop-hem tan ramp R (G3: 80 or 40)")
    ap.add_argument("--hand-factor", type=float, default=None, help="as for freckles15 apply (G4)")
    ap.add_argument("--w-crop", type=float, default=None, help="as for freckles15 apply (G3)")
    ap.add_argument("--repainted", nargs=2, metavar=("CLOTHED2", "BARE2"))
    ap.add_argument("--ramp-map", nargs=2, metavar=("DIN.npy", "W"),
                    help="with --repainted: the repainter's own distance-from-tan-line map (px, < 0 = not in its "
                         "tee region) and ramp width W. The TEE truth then also leaves out the repainter's own ramp "
                         "(0 <= d < W), and the TEE/TAN boundary is tested against its midpoint (d = W/2)")
    ap.add_argument("--tag")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    view = F.load_view(a.view)
    c = F.load_rgb(a.clothed)[..., :3]
    b = F.load_rgb(a.bare)[..., :3]
    tag = a.tag or ("ext" if a.repainted else "%s_e%02d%s" % (a.method, round(a.med_e * 100),
                                                               "" if a.crop_r == 80 else "_R%d" % a.crop_r))
    pre = os.path.join(a.out, "%s_%s" % (view["name"], tag))
    if a.hand_factor is not None:
        F.V15["hand_factor"] = a.hand_factor
    if a.w_crop is not None:
        F.V15["W_crop"] = a.w_crop
    EDGES["crop"] = (EDGES["crop"][0], a.crop_r)
    EDGES["crop_mid"] = (EDGES["crop_mid"][0], a.crop_r)
    pt = paint_targets(view, c, b, a.med_e)
    out = dict(view=view["name"], tag=tag, params=F.run_params(), method=None if a.repainted else a.method,
               med_e=None if a.repainted else a.med_e, edges=EDGES, limits=LIM)
    if a.repainted:
        c2 = F.load_rgb(a.repainted[0])[..., :3]
        b2 = F.load_rgb(a.repainted[1])[..., :3]
        out["repainted"] = list(a.repainted)
    else:
        c2, b2, info = repaint(view, c, b, pt, a.method)
        info["pale_far_px_left_alone"] = pt["pale_far_px"]
        out["repaint"] = info
        F.save_rgb(c2, pre + "_clothed.png")
        F.save_rgb(b2, pre + "_bare.png")
    r0 = F.apply_view15(view, c, b)
    r1 = F.apply_view15(view, c2, b2)
    m1 = r1["masks"]
    z1 = m1["zone"]
    st1 = F.stats15(view, r1, detect=True)
    acc1 = F.acceptance15(view, r1, st1)
    out["levels_clean"] = {F.ZONE_NAMES[k]: v for k, v in r0["masks"]["levels"].items()}
    out["levels_repainted"] = {F.ZONE_NAMES[k]: v for k, v in m1["levels"].items()}
    out["thresholds_repainted"] = {F.ZONE_NAMES[k]: v for k, v in m1["thr"].items()}
    skin, sdt, sdd, et = pt["skin"], pt["sd_tee"], pt["sd_den"], pt["e_target"]
    body = skin & m1["body_b"]
    near_edge = (np.abs(sdt) < 60) | (np.abs(sdd) < 60)
    ok = {}
    if a.repainted:
        t_tee = body & (sdt <= -30)
        t_tan = body & (sdt >= 45) & (sdd >= 45)
        t_den = body & (sdd <= -6)
        if a.ramp_map:
            # the repainter's own tan lines need not be the garment edges (the review's independent repaint
            # ramps tan 40 px in from every tan pixel its own G/R test finds, the areolae and armpit shading
            # included): its ramp is not TEE truth, and the tool's boundary should sit at the ramp's midpoint
            din = np.load(a.ramp_map[0]).astype(np.float32)
            Wr = float(a.ramp_map[1])
            in_ramp = (din >= 0) & (din < Wr)
            out["ramp_map"] = dict(path=a.ramp_map[0], W=Wr, truth_tee_px_removed=int((t_tee & in_ramp).sum()))
            t_tee &= ~in_ramp
            reg = body & in_ramp & (z1 != F.Z_OTHER)
            s_e = shift_px(z1 == F.Z_TEE, din >= 0.5 * Wr, reg)
            out["boundary_shift_px"] = dict(tee_vs_ramp_midpoint=s_e)
            ok["shift_tee"] = s_e is None or s_e <= max(LIM["shift_tee"], 0.1 * Wr)
    else:
        t_tee = body & (pt["a_tee"] <= 0.05) & (sdt <= -8) & (pt["a_den"] >= 0.95)
        t_tan = body & (pt["a_tee"] >= 0.95) & (pt["a_den"] >= 0.95) & (sdt >= 6) & (sdd >= 6)
        t_den = body & (pt["a_den"] <= 0.05) & (np.abs(sdd - EDGES["den"][0]) >= 3)
    f_tee, f_tan, f_den = frac(z1, F.Z_TEE, t_tee), frac(z1, F.Z_TAN, t_tan), frac(z1, F.Z_DENIM, t_den)
    out["truth_tee_in_TEE"], out["truth_tan_in_TAN"], out["truth_denim_in_DENIM"] = f_tee, f_tan, f_den
    ok["tee"] = f_tee[0] is None or f_tee[0] >= LIM["tee"]
    ok["tan"] = f_tan[0] is not None and f_tan[0] >= LIM["tan"]
    ok["denim"] = f_den[0] is None or f_den[0] >= LIM["denim"]
    if not a.repainted:
        reg = body & near_edge
        s_t = shift_px(z1 == F.Z_TEE, et < 0.5 * (a.med_e + 1.0), reg & (np.abs(sdt) < 60))
        s_d = shift_px(z1 == F.Z_DENIM, et < 0.5, reg & (np.abs(sdd) < 60))
        out["boundary_shift_px"] = dict(tee=s_t, denim=s_d)
        ok["shift_tee"] = s_t is None or s_t <= LIM["shift_tee"]
        ok["shift_den"] = s_d is None or s_d <= LIM["shift_den"]
    d0, d1 = r0["dd"]["dens_smooth"], r1["dd"]["dens_smooth"]
    no_patch = (r0["dd"]["patch_share"] < 0.05) & (r1["dd"]["patch_share"] < 0.05)
    beyond = np.ones(no_patch.shape, bool)
    for r_ in (r0, r1):
        beyond &= (r_["dd"]["g_tee"] >= 0.99) & (r_["dd"]["g_den"] >= 0.99)
    t_tan_far = t_tan & beyond & no_patch
    mp = {}
    for nm, m, lim in (("tee", t_tee, LIM["map_tee"]), ("tan", t_tan_far, LIM["map_tan"])):
        if m.sum() >= 200:
            v0, v1 = float(d0[m].mean()), float(d1[m].mean())
            rr = v1 / max(v0, 1e-6)
            mp[nm] = dict(clean=round(v0, 2), repainted=round(v1, 2), ratio=round(rr, 3))
            ok["map_" + nm] = lim[0] <= rr <= lim[1]
    out["map_truth"] = mp
    bad = [x for x in acc1 if not x["ok"]]
    ok["acceptance"] = not bad
    out["acceptance_failed"] = bad
    out["acceptance_n"] = len(acc1)
    out["criteria"] = ok
    out["ok"] = bool(all(ok.values()))
    with open(pre + "_repaint_check.json", "w") as f:
        json.dump(out, f, indent=1, default=float)
    # sheet
    zc = np.full(b.shape, 255, np.uint8)
    cols = {F.Z_TAN: (226, 160, 135), F.Z_TEE: (120, 160, 230), F.Z_DENIM: (40, 60, 160), F.Z_OTHER: (150, 150, 150)}
    for z, col in cols.items():
        zc[z1 == z] = col
    tr = np.full(b.shape, 255, np.uint8)
    tr[t_tan] = cols[F.Z_TAN]
    tr[t_tee] = cols[F.Z_TEE]
    tr[t_den] = cols[F.Z_DENIM]
    if not a.repainted:
        tr[skin & ~(t_tan | t_tee | t_den)] = (230, 230, 120)
    sheet = []
    for img in (b, b2, zc, tr):
        sheet.append(cv2.resize(img, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
        sheet.append(np.full((sheet[-1].shape[0], 8, 3), 255, np.uint8))
    F.save_rgb(np.concatenate(sheet[:-1], 1), pre + "_repaint_sheet.png")
    print("%s %s: TEE %s TAN %s DENIM %s shift %s map %s levels %s acceptance %d/%d -> %s" % (
        view["name"], tag, f_tee, f_tan, f_den, out.get("boundary_shift_px"),
        {k: v["ratio"] for k, v in mp.items()},
        {k: (None if v is None else round(v, 3)) for k, v in out["levels_repainted"].items()},
        len(acc1) - len(bad), len(acc1), "OK" if out["ok"] else "FAIL %s" % [k for k, v in ok.items() if not v]))
    for x in bad:
        print("  FAIL", x["name"], str(x["value"])[:160])
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
