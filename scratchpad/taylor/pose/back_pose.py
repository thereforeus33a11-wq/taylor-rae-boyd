"""Back view: rotate each arm outward about its shoulder (A-pose to match the front).
python back_pose.py src.png cfg.json out.png [dbg_prefix]
cfg arms: [{"box":[x0,y0,x1,y1], "seed":[x,y], "inner":[[x,y],...] guess of the arm's inner contour (torso side),
            "inner_side": +1 if the torso is at larger x than the line, else -1,
            "cut":[[x,y],[x,y]] sleeve-band bottom line, "P":[x,y] pivot, "phi": degrees (+ = lower end moves left), "L":150}]
"""
import sys, json
import numpy as np, cv2
from PIL import Image
src, cfgp, outp = sys.argv[1:4]
dbg = sys.argv[4] if len(sys.argv) > 4 else None
cfg = json.load(open(cfgp))
S = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = S.shape[:2]
bgc = np.median(S[5:40, 5:40].reshape(-1, 3), 0)
Y = 0.3 * S[..., 0] + 0.59 * S[..., 1] + 0.11 * S[..., 2]
INK = np.array([22, 12, 14], np.float32)
isbg = np.abs(S - bgc).sum(2) < 14
out = S.copy()
qy, qx = np.mgrid[0:H, 0:W].astype(np.float32)
layers = []
fronts = []
for A in cfg['arms']:
    x0, y0, x1, y1 = A['box']
    box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
    if 'region' in A:
        from PIL import ImageDraw
        rm = Image.new('L', (W, H), 0); ImageDraw.Draw(rm).polygon([tuple(p) for p in A['region']], fill=1)
        box &= np.asarray(rm) > 0
    # refine the inner contour(s): darkest pixel within +-8 px of the guess, per row; each segment on its own
    side = A['inner_side']
    sep = np.zeros((H, W), bool)             # torso side of the line (excluded from the arm)
    linek = np.zeros((H, W), bool)           # the contour ink kept in the body
    cols = np.arange(W)
    armside = np.zeros((H, W), bool)
    yskin = np.zeros(H, np.float32)
    for seg in (A['inner_segs'] if 'inner_segs' in A else [A['inner']]):
        inner = np.array(seg, float)
        rows = np.arange(int(inner[0, 1]), int(inner[-1, 1]) + 1)
        gx = np.interp(rows, inner[:, 1], inner[:, 0])
        lx = []
        for r, g0 in zip(rows, gx):
            xs = np.arange(int(g0) - 8, int(g0) + 9)
            lx.append(xs[np.argmin(Y[r, xs])])
        lx = np.array(lx, float)
        lx = np.convolve(np.pad(lx, 3, mode='edge'), np.ones(7) / 7, 'valid')
        for r, xl in zip(rows, lx):
            sep[r] = cols > xl + 2 if side > 0 else cols < xl - 2
            linek[r] = np.abs(cols - xl) <= 2.5
            armside[r] = cols < xl if side > 0 else cols > xl
            dd = (xl - cols) if side > 0 else (cols - xl)
            ring_px = Y[r][(dd >= 4) & (dd <= 9)]
            yskin[r] = np.median(ring_px) if ring_px.size else 130
    linek &= (Y < 120)
    # region below the sleeve cut
    (cx0, cy0), (cx1, cy1) = A['cut']
    yc = cy0 + (qx - cx0) * (cy1 - cy0) / (cx1 - cx0)
    belowcut = qy > yc
    cand = box & ~isbg & ~sep & belowcut
    k, lab, st, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 4)
    arm = lab == lab[A['seed'][1], A['seed'][0]]
    ff = arm.astype(np.uint8).copy(); m2 = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 1)
    arm |= (ff == 0) & box
    # arm parts hidden under hair: filled with the nearest clean arm colour, carried with the arm
    under = np.zeros((H, W), bool)
    from PIL import ImageDraw
    for poly in A.get('under', []):
        um = Image.new('L', (W, H), 0); ImageDraw.Draw(um).polygon([tuple(p) for p in poly], fill=1)
        under |= np.asarray(um) > 0
    fill_rgb = None
    if under.any():
        srcm = cv2.erode((arm & ~under).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (Y > 120)
        _, lab2 = cv2.distanceTransformWithLabels((~srcm).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        sy, sx = np.nonzero(srcm)
        fill_rgb = S[sy[lab2 - 1], sx[lab2 - 1]]
        fill_rgb = cv2.medianBlur(np.clip(fill_rgb, 0, 255).astype(np.uint8), 5).astype(np.float32)
        arm = arm | under
    front_polys = A.get('front', [])
    if front_polys:
        fm = Image.new('L', (W * 4, H * 4), 0); d_ = ImageDraw.Draw(fm)
        for poly in front_polys:
            d_.polygon([(x * 4 + 1.5, y * 4 + 1.5) for x, y in poly], fill=255)
        fa = np.asarray(fm, np.float32).reshape(H, 4, W, 4).mean((1, 3)) / 255
        fronts.append(fa)
    # alpha: core 1; 3 px ring outside the core unmixed against the background
    ring = (cv2.dilate(arm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0) & ~arm & belowcut & box & ~sep
    v = bgc - INK; u = bgc - S
    ra = np.clip((u * v).sum(2) / (v * v).sum(), 0, 1); ra[ra < 0.06] = 0
    alpha = np.where(arm, 1.0, np.where(ring, ra, 0)).astype(np.float32)
    rgb = np.where(arm[..., None], S, INK)
    if fill_rgb is not None:
        rgb = np.where(under[..., None], fill_rgb, rgb)
    # body: remove the arm (keep the inner contour line as the torso's edge)
    rem = (arm | ring) & ~linek
    out[rem] = bgc
    # keep line AA: re-draw line pixels' darkness against background
    lk = cv2.dilate(linek.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    lk &= rem | linek
    la = np.clip((205 - Y) / (205 - 25), 0, 1)
    # arm-side AA of the kept line: its ink share is measured against the arm skin, not the background
    las = np.clip((yskin[:, None] - Y) / np.maximum(yskin[:, None] - 25, 1), 0, 1)
    la = np.where(armside & ~linek, las, la)
    lk &= ~(linek & ~rem)
    out[lk] = (bgc * (1 - la[..., None]) + INK * la[..., None])[lk]
    # transform
    P = np.array(A['P'], float); phi = np.radians(A['phi'])
    c, s = np.cos(-phi), np.sin(-phi)               # inverse rotation
    wx, wy = qx - P[0], qy - P[1]
    rx = P[0] + c * wx - s * wy; ry = P[1] + s * wx + c * wy
    ycut = cy0 + (qx - cx0) * (cy1 - cy0) / (cx1 - cx0)
    t = np.clip((qy - ycut) / A.get('L', 150), 0, 1); t = t * t * (3 - 2 * t)
    mx = ((1 - t) * qx + t * rx).astype(np.float32); my = ((1 - t) * qy + t * ry).astype(np.float32)
    prem = rgb * alpha[..., None]
    Aw = cv2.remap(prem, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    aw = np.clip(cv2.remap(alpha, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0), 0, 1)
    layers.append((np.clip(Aw, 0, 255), aw))
    if dbg:
        ov = S.copy(); ov[arm] = ov[arm] * 0.6 + np.array([0, 255, 0]) * 0.4; ov[linek] = [255, 0, 255]
        Image.fromarray(ov[y0:y1, x0:x1].astype(np.uint8)).save(f"{dbg}_{A['name']}_mask.png")
    print(A['name'], 'arm px', int(arm.sum()))
for Aw, aw in layers:
    out = out * (1 - aw[..., None]) + Aw
Rr, Gg, Bb = S[..., 0], S[..., 1], S[..., 2]
skinish = (Rr - Bb > 45) & (Gg / np.maximum(Rr, 1) < 0.74)
for fa in fronts:
    beneath_bg = np.abs(out - bgc).sum(2) < 24
    ywed = 0.3 * 176 + 0.59 * 110 + 0.11 * 86
    ai = np.clip((ywed - Y) / (ywed - 25), 0, 1)
    sw = skinish & beneath_bg & (fa > 0)
    col = np.where(sw[..., None], INK, S)
    a_ = np.where(sw, fa * ai, fa)
    out = out * (1 - a_[..., None]) + col * a_[..., None]
# hand-placed ink strokes (joins where a kept outline meets a split), drawn at 4x
from PIL import ImageDraw as _D
for st_ in cfg.get('strokes', []):
    m = Image.new('L', (W * 4, H * 4), 0)
    _D.Draw(m).line([(x * 4 + 1.5, y * 4 + 1.5) for x, y in st_['pts']], fill=255, width=int(round(st_['w'] * 4)), joint='curve')
    sa = np.asarray(m, np.float32).reshape(H, 4, W, 4).mean((1, 3)) / 255
    out = out * (1 - sa[..., None]) + INK * sa[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(outp)
