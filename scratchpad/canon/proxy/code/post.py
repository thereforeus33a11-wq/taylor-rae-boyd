"""W2 part 2, step 4 (Pod B venv): silhouettes, small previews and numbers from the Blender renders.
Big renders stay on the pod (/root/art/proxy/renders); only previews (1/4 size) and JSON go back."""
import json, os, sys
import numpy as np, cv2

R = '/root/art/proxy'
W, H, CX = 1936, 2903, 950.5
A = json.load(open(f'{R}/in/anchors.json'))
TGT = cv2.imread(f'{R}/in/target_mask.png', 0) > 127
FITSIL = cv2.imread(f'{R}/fit/sil_front_check.png', 0) > 127
rep = json.load(open(f'{R}/fit/fit_report.json'))
PREV = f'{R}/previews'; os.makedirs(PREV, exist_ok=True)
VIEWS = ['front', 'side_r', 'side_l', 'back', 'tq_l', 'tq_r']
KEYROWS = dict(crown=159.3, eye=343.5, chin=495, neck_base=536, armpit=740, pec=810, waist_1000=1000, navel=1076,
               swoosh=1150, hip_1300=1300, seat_1420=1420, crotch=1497, thigh_1650=1650, knee=1975, calf_2250=2250,
               ankle=2739, sole=2811)


def load(pose, view):
    n = cv2.imread(f'{R}/renders/{pose}/{view}_normal.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535.0
    d = cv2.imread(f'{R}/renders/{pose}/{view}_depth.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535.0
    a = n[..., 3]
    rgb = n[..., 2::-1]                     # BGR(A) -> RGB
    dep = d[..., 2] if d.ndim == 3 else d
    return rgb, dep, a


def edges(sil, y):
    c = np.flatnonzero(sil[int(round(y))])
    return (int(c[0]), int(c[-1])) if len(c) else None


out = {}
for pose in ('front', 'hiphand'):
    info = json.load(open(f'{R}/renders/{pose}/render_info.json'))
    info['depth_encoding'] = info['depth_encoding'].replace('premultiplied by coverage at edges (divide by alpha)', 'straight alpha (edge pixels hold the surface value)')
    info['normal_encoding'] = info['normal_encoding'].replace('premultiplied at edges', 'straight alpha')
    json.dump(info, open(f'{R}/renders/{pose}/render_info.json', 'w'), indent=1)
    out[pose] = dict(render=info, views={})
    sils = {}
    sheet_cols = []
    for view in VIEWS:
        rgb, dep, a = load(pose, view)
        sil = a >= 0.5
        sils[view] = sil
        cv2.imwrite(f'{R}/renders/{pose}/{view}_sil.png', (sil * 255).astype(np.uint8))
        # un-premultiply for previews
        # the PNGs carry straight (not premultiplied) alpha: edge pixels hold the surface value (checked: edge depth
        # mean 0.550 vs 0.556 just inside)
        nrm = np.where(a[..., None] > 0.02, rgb, 0)
        dv = np.where(a > 0.02, dep, 0)
        ys = np.flatnonzero(sil.any(1)); xs = np.flatnonzero(sil.any(0))
        # 8-bit depth preview normalised over this view's body (near = white)
        if sil.any():
            lo, hi = np.percentile(dv[sil], 0.5), np.percentile(dv[sil], 99.5)
        else:
            lo, hi = 0, 1
        d8 = np.where(sil, 40 + 215 * np.clip((dv - lo) / max(hi - lo, 1e-6), 0, 1), 0).astype(np.uint8)
        n8 = (np.clip(nrm, 0, 1) * 255).astype(np.uint8)[..., ::-1]
        q = (W // 4, H // 4)
        cv2.imwrite(f'{PREV}/{pose}_{view}_normal_q.jpg', cv2.resize(n8, q, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
        cv2.imwrite(f'{PREV}/{pose}_{view}_depth_q.jpg', cv2.resize(d8, q, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
        cv2.imwrite(f'{PREV}/{pose}_{view}_sil_q.png', cv2.resize((sil * 255).astype(np.uint8), q, interpolation=cv2.INTER_AREA))
        s6 = (W // 6, H // 6)
        col = np.concatenate([cv2.cvtColor(cv2.resize((sil * 255).astype(np.uint8), s6, interpolation=cv2.INTER_AREA), cv2.COLOR_GRAY2BGR),
                              cv2.resize(n8, s6, interpolation=cv2.INTER_AREA),
                              cv2.cvtColor(cv2.resize(d8, s6, interpolation=cv2.INTER_AREA), cv2.COLOR_GRAY2BGR)], 0)
        cv2.putText(col, f'{pose} {view}', (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1, cv2.LINE_AA)
        sheet_cols.append(col)
        # depth in px for the anchor table: d (m) = D_FAR - v (D_FAR - D_NEAR); toward the camera = larger v
        dm = info['depth_far_m'] - dv * (info['depth_far_m'] - info['depth_near_m'])
        rows = {}
        for k, y in KEYROWS.items():
            e = edges(sil, y)
            rows[k] = dict(y=y, left=e[0] if e else None, right=e[1] if e else None, width=(e[1] - e[0] + 1) if e else None)
        v = dict(top_row=int(ys[0]) if len(ys) else None, bottom_row=int(ys[-1]) if len(ys) else None,
                 left=int(xs[0]) if len(xs) else None, right=int(xs[-1]) if len(xs) else None,
                 area=int(sil.sum()), rows=rows,
                 nearest_m=float(dm[sil].min()) if sil.any() else None, farthest_m=float(dm[sil].max()) if sil.any() else None,
                 body_depth_range_px=round(float((dm[sil].max() - dm[sil].min()) * info['px_per_m']), 1) if sil.any() else None)
        out[pose]['views'][view] = v
    sheet = np.concatenate(sheet_cols, 1)
    cv2.imwrite(f'{PREV}/{pose}_sheet.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
    fv = out[pose]['views']
    # P5: every view on the front's rows (top and bottom rows within 1 px of the front's)
    p5 = {vw: dict(top=fv[vw]['top_row'] - fv['front']['top_row'], bottom=fv[vw]['bottom_row'] - fv['front']['bottom_row']) for vw in VIEWS}
    out[pose]['P5_rows_vs_front'] = p5
    out[pose]['P5_pass'] = all(abs(d['top']) <= 1 and abs(d['bottom']) <= 1 for d in p5.values())
    # P6: back = mirrored front, per row
    fr = sils['front']; bk = sils['back'][:, ::-1]
    # mirror about x = 950.5: pixel i -> 1901 - i; flipping the 1936-wide frame maps i -> 1935 - i, so shift by 34
    bk = np.roll(bk, -(1935 - 1901), axis=1)
    dl = []; dr = []; dw = []
    for y in range(int(fv['front']['top_row']), int(fv['front']['bottom_row']) + 1):
        a_ = np.flatnonzero(fr[y]); b_ = np.flatnonzero(bk[y])
        if len(a_) and len(b_):
            dl.append(abs(int(a_[0]) - int(b_[0]))); dr.append(abs(int(a_[-1]) - int(b_[-1])))
            dw.append(abs(len(a_) - len(b_)))
    dl, dr, dw = map(np.array, (dl, dr, dw))
    out[pose]['P6_back_vs_mirrored_front'] = dict(edge_max=int(max(dl.max(), dr.max())), edge_p99=float(np.percentile(np.r_[dl, dr], 99)),
                                                 width_max=int(dw.max()), width_p99=float(np.percentile(dw, 99)),
                                                 silhouette_iou=float((fr & bk).sum() / max((fr | bk).sum(), 1)))
    # side mirror check: side_l mirrored vs side_r (asymmetric arm rest angles, so recorded, not gated here)
    sl = np.roll(sils['side_l'][:, ::-1], -(1935 - 1901), axis=1)
    out[pose]['side_mirror_iou'] = float((sl & sils['side_r']).sum() / max((sl | sils['side_r']).sum(), 1))
    if pose == 'front':
        f = sils['front']
        out[pose]['render_vs_fit_raster'] = dict(iou=float((f & FITSIL).sum() / max((f | FITSIL).sum(), 1)),
                                                 render_only_px=int((f & ~FITSIL).sum()), raster_only_px=int((FITSIL & ~f).sum()))
        # the bars again, on the Blender render itself
        hands_excl = cv2.imread(f'{R}/in/gate_mask.png', 0) > 127
        dist_out = cv2.distanceTransform((~TGT).astype(np.uint8), cv2.DIST_L2, 5)
        o = f & ~TGT
        # hands beyond the wrist line are excluded from P1, as in the fit check: take them from the fit raster's hand
        # region (pixels farther than the wrist along each forearm)
        piv = A['pivots']; yy, xx = np.mgrid[0:H, 0:W]
        hand = np.zeros((H, W), bool)
        for s in ('R', 'L'):
            e = np.array([piv[f'forearm_{s}']['x'], piv[f'forearm_{s}']['y']]); w = np.array([piv[f'hand_{s}']['x'], piv[f'hand_{s}']['y']])
            dvec = (w - e) / np.linalg.norm(w - e)
            proj = (xx - w[0]) * dvec[0] + (yy - w[1]) * dvec[1]
            side = (xx < w[0] + 125) if s == 'R' else (xx > w[0] - 125)
            hand |= (proj > 0) & side
        oo = o & ~hand
        g = hands_excl
        out[pose]['bars_on_render'] = dict(
            P1_outside_share=float(oo.sum() / max((f & ~hand).sum(), 1)),
            P1_max_out_px=float(dist_out[oo].max()) if oo.any() else 0.0,
            P2_iou_gate=float((f & g).sum() / max(((f & g) | (TGT & g)).sum(), 1)))
        # side-view depth profile at key rows (anchor-table depths: x_side = 950.5 + depth_px, toward his front)
        prof = {}
        for k, y in KEYROWS.items():
            e = edges(sils['side_r'], y)
            prof[k] = dict(front_px=round(e[1] - CX, 1), back_px=round(e[0] - CX, 1), thickness=e[1] - e[0] + 1) if e else None
        out[pose]['side_r_profile'] = prof
json.dump(out, open(f'{PREV}/views_numbers.json', 'w'), indent=1)
print(json.dumps({p: {k: v for k, v in out[p].items() if k not in ('views', 'render', 'side_r_profile')} for p in out}, indent=1))
