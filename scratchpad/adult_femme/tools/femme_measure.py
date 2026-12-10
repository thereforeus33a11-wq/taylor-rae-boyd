"""Adult-femme study: face and body measurements on the base (soft-chest clothed views) or on an option's
canon-size face (the face edits are made before the single head-scale step, so face numbers are read there and
multiplied by the head scale s for the sheet).

Usage: python3 femme_measure.py [front_png hisleft_png out_json]
Default: measures the base and writes ../measure/base_femme.json. Read-only on its inputs."""
import sys, json, numpy as np, cv2
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_femme/tools')
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, facecues as FC, blush, measure_cd as M, jaw

SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
BASE = {'front': SCR + '/chest_swell/final/clothed_front.png', 'hisleft': SCR + '/chest_swell/final/clothed_hisleft.png'}
OUT = SCR + '/adult_femme/measure/base_femme.json'

BLUSH_ZONES = {'front': {'nose': (818, 378, 868, 445), 'cheek_his_right': (735, 392, 818, 452),
                         'cheek_his_left': (868, 385, 948, 447)},
               'hisleft': {'nose': (655, 330, 700, 415), 'cheek': (700, 345, 815, 470)}}
THROAT_FRONT = (805, 541, 885, 583)          # skin between the choker and the base of the throat
BODY_FLUSH = {'front': {'shoulders': [(612, 560, 730, 652), (945, 560, 1070, 652)],
                        'elbows': [(460, 810, 612, 988), (1065, 820, 1216, 982)]},
              'hisleft': {'shoulders': [(825, 545, 972, 667)], 'elbows': [(853, 842, 970, 1000)]}}


def eye_stats(a, cfg):
    f = a.astype(int); L = C.lum(a)
    x0, y0, x1, y1 = cfg['box']; sub = f[y0:y1, x0:x1]; Ls = L[y0:y1, x0:x1]
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    sclera = (Ls > 150) & (np.abs(R - B) < 30) & (R - G < 35)
    iris = (B > G + 8) & (R > G) & (Ls < 170) & (Ls > 25)
    lab, n = ndi.label(ndi.binary_closing(sclera | iris, iterations=1))
    sz = ndi.sum(np.ones_like(Ls), lab, range(1, n + 1)); eye = ndi.binary_fill_holes(lab == np.argmax(sz) + 1)
    ys, xs = np.where(eye); hcol = eye.sum(0)
    irm = iris & eye; iy, ix = np.where(irm)
    # catchlights: near-white blobs inside the visible iris/pupil (below the liner only, since eye is below it)
    core = ndi.binary_erosion(ndi.binary_fill_holes(irm | ((Ls < 45) & eye)), iterations=1)
    cl = (Ls > 200) & (np.abs(R - B) < 30) & ndi.binary_dilation(core, iterations=1) & eye
    cll, cn = ndi.label(cl)
    w = int(xs.max() - xs.min() + 1); h = int(hcol.max())
    scl = sclera & eye & ~irm
    spec = scl & (Ls > 232)
    return dict(open_w=w, open_h=h, aspect=round(h / w, 3), open_px=int(eye.sum()),
                iris_vis_w=int(ix.max() - ix.min() + 1), iris_vis_h=int(iy.max() - iy.min() + 1),
                iris_fill_of_open_h=round((iy.max() - iy.min() + 1) / h, 2),
                iris_diam_drawn=round(2 * cfg['r'][0], 1) if 'r' in cfg else None,
                catchlights=int(cn), catchlight_px=int(cl.sum()),
                sclera_mean_L=round(float(Ls[scl].mean()), 1), sclera_specular_px=int(spec.sum()))


def blush_zones(a, view):
    f = a.astype(np.float32)
    apply, sense, excl = blush.masks(a, view)
    base = np.array(blush.P.sample(a, blush.CFG[view]['base_pts'], r=2))
    red = np.clip((f[..., 0] - f[..., 1]) - (base[0] - base[1]), 0, None)
    s = (sense > 0).astype(np.float32)
    red = cv2.GaussianBlur(red * s, (0, 0), 3) / np.maximum(cv2.GaussianBlur(s, (0, 0), 3), 1e-3)
    vals = {}
    for k, (x0, y0, x1, y1) in BLUSH_ZONES[view].items():
        m = np.zeros(red.shape, bool); m[y0:y1, x0:x1] = True; m &= sense > 0
        vals[k] = (float(red[m].sum()), float(red[m].mean()))
    tot = sum(v[0] for v in vals.values())
    return {k: dict(share=round(v[0] / tot, 3), mean_excess=round(v[1], 1)) for k, v in vals.items()} | {'sum': round(tot)}


def lips_front(a):
    """Mouth line (dark), upper-lip top edge and lower-lip bottom edge, by column, in (805..880, 438..480)."""
    L = C.lum(a).astype(float); f = a.astype(int)
    x0, y0, x1, y1 = 812, 440, 870, 478
    R, G = f[y0:y1, x0:x1, 0], f[y0:y1, x0:x1, 1]
    rg = cv2.GaussianBlur((R - G).astype(np.float32), (0, 0), 0.8)
    Ls = L[y0:y1, x0:x1]
    line = {}
    for x in range(x1 - x0):
        col = Ls[8:26, x]; k = int(np.argmin(col))
        if col[k] < 150:
            line[x + x0] = k + 8 + y0
    xs = sorted(line); corners = (xs[0], xs[-1])
    # lip top/bottom: rows where the lip redness exceeds the skin redness by 14 at the centre columns
    skin_rg = float(np.median(rg[:4]))
    def edges(x):
        c = rg[:, x - x0]; on = np.where(c > skin_rg + 14)[0]
        return (int(on.min() + y0), int(on.max() + y0)) if len(on) else (None, None)
    top = {x: edges(x)[0] for x in range(828, 858)}
    bot = {x: edges(x)[1] for x in range(828, 858)}
    yl = line.get(842, None)
    tops = np.array([top[x] for x in range(828, 858) if top[x] is not None], float)
    return dict(mouth_w=int(corners[1] - corners[0] + 1), corners=[[corners[0], line[corners[0]]], [corners[1], line[corners[1]]]],
                line_y_centre=yl, corner_drop_px=round(((line[corners[0]] + line[corners[1]]) / 2.0) - (yl or 0), 1),
                upper_lip_h_centre=(yl - top[842]) if (yl and top[842]) else None,
                lower_lip_h_centre=(bot[842] - yl) if (yl and bot[842]) else None,
                upper_top_min_y=int(tops.min()), cupid_dip_px=round(float(top[842] - tops.min()), 1) if top[842] else None)


def profile_trace(a, rows=(395, 505)):
    """First pixel from the left per row that is neither background nor the grey septum ring."""
    f = a.astype(int); bg = np.median(f[300:560, 560:600].reshape(-1, 3), 0)
    d = np.sqrt(((f - bg) ** 2).sum(-1))
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    ok = (d > 40) & ~((np.abs(R - B) < 16) & (np.abs(R - G) < 18))
    out = {}
    for y in range(*rows):
        xs = np.where(ok[y, 600:900])[0]
        if len(xs):
            out[y] = float(xs[0] + 600)
    return out


def profile_stats(a):
    """Nose tip (min x, y 395-420), lips front (min x, y 438-452), mentolabial fold (max x, y 452-466),
    chin front at y 494. The E-line runs from the nose tip to the chin front."""
    p = profile_trace(a)
    def arg(y0, y1, fn):
        ys = [y for y in range(y0, y1) if y in p]; v = [p[y] for y in ys]; k = int(fn(v)); return ys[k], v[k]
    ny, nx = arg(395, 420, np.argmin); ly, lx = arg(438, 452, np.argmin); my, mx = arg(452, 466, np.argmax)
    cy = 494; cx = p[cy]
    e_at = nx + (cx - nx) * (ly - ny) / (cy - ny)
    # chin bulge: how far the chin outline (y 466-500) stands forward of the straight line fold -> (x at 500)
    ys = [y for y in range(466, 500) if y in p]
    line = [mx + (p[500] - mx) * (y - my) / (500 - my) for y in ys]
    bulge = max(l - p[y] for l, y in zip(line, ys))
    return dict(nose_tip=[nx, ny], lips_front=[lx, ly], mentolabial=[mx, my], chin_front_y494=cx,
                lips_ahead_of_E_line_px=round(e_at - lx, 1), chin_behind_lips_px=round(cx - lx, 1),
                chin_bulge_px=round(float(bulge), 1), lower_face_profile_px=int(505 - ny))


def underjaw(a):
    f = a.astype(int); bg = np.median(f[300:560, 560:600].reshape(-1, 3), 0)
    d = np.sqrt(((f - bg) ** 2).sum(-1))
    pts = []
    for x in range(716, 792, 2):
        col = d[440:560, x]; ys = np.where(col > 40)[0]
        gap = np.where(np.diff(ys) > 1)[0]
        yb = ys[gap[0]] if len(gap) else ys[-1]
        pts.append((x, 440 + int(yb)))
    P = np.array(pts, float); k = np.polyfit(P[:, 0], P[:, 1], 1)
    return dict(slope_deg=round(float(np.degrees(np.arctan(-k[0]))), 1), chin_low=[int(P[np.argmax(P[:, 1]), 0]), int(P[:, 1].max())],
                corner=[int(P[-1, 0]), int(P[-1, 1])])


def throat_profile(a, rows=(512, 562)):
    """Front edge of the throat below the choker in profile, and its bump against a smooth quadratic."""
    f = a.astype(int); bg = np.median(f[300:560, 560:600].reshape(-1, 3), 0)
    d = np.sqrt(((f - bg) ** 2).sum(-1))
    ys, xs = [], []
    for y in range(*rows):
        r = np.where(d[y, 700:900] > 40)[0]
        if len(r):
            ys.append(y); xs.append(r[0] + 700)
    ys = np.array(ys, float); xs = np.array(xs, float)
    k = np.polyfit(ys, xs, 2); res = np.polyval(k, ys) - xs      # >0: outline sticks out forward
    return dict(max_forward_bump_px=round(float(res.max()), 2), x_range=[int(xs.min()), int(xs.max())])


def throat_front(a):
    x0, y0, x1, y1 = THROAT_FRONT
    L = C.lum(a)[y0:y1, x0:x1].astype(float)
    gy = np.abs(np.diff(cv2.GaussianBlur(L, (0, 0), 1.0), axis=0))
    return dict(mean_L=round(L.mean(), 1), edge_px_gt4=int((gy > 4).sum()), grad_mean=round(gy.mean(), 2))


def measure_front(a):
    o = jaw.outline_front(a)
    ys = np.array(sorted(o)); xl = np.array([o[y][0] for y in ys], float); xr = np.array([o[y][1] for y in ys], float)
    tip = 503
    ml = (ys >= tip - 36) & (ys <= tip - 8); mr = (ys >= tip - 18) & (ys <= tip - 6)
    sl = np.polyfit(ys[ml], xl[ml], 1)[0]; sr = np.polyfit(ys[mr], xr[mr], 1)[0]
    al = np.degrees(np.arctan2(1, abs(sl))); ar = np.degrees(np.arctan2(1, abs(sr)))
    wid = {str(tip - k): int(o[tip - k][1] - o[tip - k][0]) for k in (10, 25, 40, 50) if tip - k in o}
    sm = ndi.gaussian_filter1d(xl, 2)
    jawd = dict(outline_rows=[int(ys[0]), int(ys[-1])], chin_tip_outline_y=tip, widths=wid,
                taper_ratio_w10_over_w40=round(wid[str(tip - 10)] / wid[str(tip - 40)], 3),
                side_angle_from_horizontal_deg=[round(al, 1), round(ar, 1)], chin_v_angle_deg=round(180 - al - ar, 1),
                outline_max_abs_d2_left=round(float(np.abs(np.diff(sm, 2)).max()), 2),
                outline_his_right=o, )
    fig = M.figmask(a)
    flush = {k: round(float(np.mean([M.redness(a, b, fig) for b in v])), 2) for k, v in BODY_FLUSH['front'].items()}
    neck = {}
    for y in (545, 560):
        r = np.where(C.skinmask_wide(a)[y, 760:940])[0]; neck[str(y)] = int(r.max() - r.min() + 1)
    return dict(geometry=M.measure(a, 'front', 'canon'), jaw=jawd,
                eyes={c['name']: eye_stats(a, c) for c in FC.EYES['front']},
                blush=blush_zones(a, 'front'), lips=lips_front(a), throat=throat_front(a),
                neck_skin_w=neck, body_flush=flush)


def measure_hisleft(a):
    fig = M.figmask(a)
    flush = {k: round(float(np.mean([M.redness(a, b, fig) for b in v])), 2) for k, v in BODY_FLUSH['hisleft'].items()}
    cfg = dict(FC.EYES['hisleft'][0])
    return dict(geometry=M.measure(a, 'hisleft', 'canon'), profile=profile_stats(a), underjaw=underjaw(a),
                throat=throat_profile(a), eye=eye_stats(a, cfg), blush=blush_zones(a, 'hisleft'), body_flush=flush)


if __name__ == '__main__':
    if len(sys.argv) == 4:
        fp, hp, out = sys.argv[1:]
    else:
        fp, hp, out = BASE['front'], BASE['hisleft'], OUT
    res = {'front': measure_front(C.load(fp)), 'hisleft': measure_hisleft(C.load(hp))}
    res['front']['jaw'].pop('outline_his_right')
    import os
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else int(o))
    print(json.dumps(res, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else int(o)))
