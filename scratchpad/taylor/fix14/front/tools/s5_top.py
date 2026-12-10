import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'

def pink_blocks(C):
    """recolour the pink highlight blocks at the band ends to the band's maroon, keeping their anti-aliasing."""
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    out = C.copy()
    M = np.array((132, 26, 50), np.float32)
    for (x0, y0, x1, y1) in [(647, 561, 664, 588), (680, 612, 698, 636)]:
        box = np.zeros(R.shape, bool); box[y0:y1, x0:x1] = True
        m = box & (R - G > 30) & (B > G - 5) & (R > 90) & ~((G < 45) & (R < 150))
        l = C.mean(2)
        lref = np.percentile(l[m], 90) if m.any() else 170
        t = np.clip(l / lref, 0, 1.05)[..., None]
        out[m] = (M * t)[m]
        bl = cv2.GaussianBlur(out, (0, 0), 0.9)
        mm = m & ~dil(l < 60, 0)
        out[mm] = bl[mm]
    return out

def sleeve_right(C):
    pts = [(1000, 622.2), (1010, 616.2), (1018, 611.4), (1025, 607.2), (1034, 600.6), (1043, 594.4), (1052, 588.6), (1061, 583.4), (1070, 578.8), (1078, 575.2)]
    pts = [(x + 0.5, y + 0.5) for x, y in pts]
    g = L(C)
    notink = ~dil(g < 100, 1)
    out, SD = reedge(C, pts, (995, 560, 1085, 640), r=3.5, soft=0.75, src_w=5, protect=dil(g < 100, 1), ramp_t=0.04)
    return out



FOLD_L = [(697.5, 651.2), (710, 652.2), (724, 651.2), (738, 648.0), (752, 643.0), (765, 636.6), (777, 630.8), (786, 627.4), (792.5, 625.8)]

def underfold_left(C):
    """her right breast (image-left): turn the straight under-breast stroke into a bowl-shaped fold
    (column-wise vertical warp of the tones, then one crisp tapered stroke)."""
    H, W = C.shape[:2]
    g = L(C)
    xs = np.arange(W)
    old = lambda x: 651.0 - (x - 700) * 0.37
    cx = [p[0] for p in FOLD_L]; cy = [p[1] for p in FOLD_L]
    newy = interp_ctrl(xs.astype(float), [(x, y) for x, y in zip(cx, cy)]) if False else None
    Cv = catmull([(x, y) for x, y in FOLD_L], 40)
    newy = np.interp(xs, Cv[:, 0], Cv[:, 1])
    d = newy - old(xs)
    d[xs > 760] *= np.clip((800 - xs[xs > 760]) / 40.0, 0, 1)
    d[(xs < 698) | (xs > 800)] = 0
    # 1) erase the old stroke
    def near(pts, r):
        return stroke_cov((H, W), [(x + 0.5, y + 0.5) for x, y in pts], lambda t: np.full_like(t, 2 * r)) > 0.01
    oldpts = [(696, old(696)), (730, old(730)), (763, old(763))]
    m = near(oldpts, 3.0) & (g < 150)
    m[:, :700] = False
    C = erase(C, m, grow=1, valid=near(oldpts, 9) & ~dil(m, 1) & (g > 100), feather=0.6)
    # 2) column-wise warp
    out = C.copy()
    ytop = np.full(W, 623.0); ybot = 670.0
    mapy = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
    mapx = np.tile(np.arange(W, dtype=np.float32)[None, :], (H, 1))
    for x in range(698, 801):
        if abs(d[x]) < 0.05: continue
        yn = newy[x] if x <= 792 else old(x) + d[x]
        yo = yn - d[x]
        for y in range(int(ytop[x]), int(ybot)):
            if y <= yn:
                src = ytop[x] + (y - ytop[x]) * (yo - ytop[x]) / max(yn - ytop[x], 1e-3)
            else:
                src = yo + (y - yn) * (ybot - yo) / max(ybot - yn, 1e-3)
            mapy[y, x] = src
    warped = cv2.remap(C, mapx, mapy, cv2.INTER_LINEAR)
    region = np.zeros((H, W), np.float32); region[618:672, 698:801] = 1
    out = C * (1 - region[..., None]) + warped * region[..., None]
    # soften the hard-edged highlight block above the fold (keep the strip edge and the fold crisp)
    gg = L(out)
    yy = np.arange(H)[:, None]
    strip_b = np.full(W, 624.0)
    for x in range(699, 796):
        col = gg[608:640, x]
        cand = [608 + i for i in range(1, len(col)) if col[i - 1] > 192 and col[i] < 190]
        if cand: strip_b[x] = cand[0]
    sb = smooth1d(strip_b[699:796], 3)
    strip_b[699:796] = sb
    reg = (yy > strip_b[None, :] + 1.5) & (yy < newy[None, :] - 2.5)
    reg[:, :700] = False; reg[:, 795:] = False
    out = masked_blur(out, reg, 2.6, feather=0)
    # 3) the new fold stroke
    cov = stroke_cov((H, W), [(x + 0.5, y + 0.5) for x, y in FOLD_L], taper(2.1, 0.12, 0.45, 0.45))
    out = paint(out, cov, (58, 22, 12))
    return out


if __name__ == '__main__':
    C = load(F + '/work/c_s4.png')
    C = pink_blocks(C)
    C = sleeve_right(C)
    C = underfold_left(C)
    save(C, F + '/work/c_s5.png')
