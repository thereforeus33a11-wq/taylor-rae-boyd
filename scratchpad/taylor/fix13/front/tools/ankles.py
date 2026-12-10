import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
from paint import erase, line_mask, stroke

def outline_centres(g, y0, y1, x0, x1, side, thr=80):
    cs = {}
    for y in range(y0, y1):
        idx = np.nonzero(g[y, x0:x1] < thr)[0] + x0
        if len(idx) == 0: continue
        sp = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
        sp = [s for s in sp if len(s) >= 2]
        if not sp: continue
        s = sp[0] if side == 'first' else sp[-1]
        cs[y] = s.mean()
    return cs

def warp_to_target(img, y0, y1, x0, x1, side, ctrl, falloff=22, thr=80):
    """move the outline found in [x0,x1) (first/last dark run per row) to the target x(y) given by control points (y,x)."""
    g = img.mean(2)
    cs = outline_centres(g, y0, y1, x0, x1, side, thr)
    ys = np.arange(y0, y1)
    cur = np.interp(ys, sorted(cs), [cs[k] for k in sorted(cs)])
    kk = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2); kk /= kk.sum()
    cur = np.convolve(np.pad(cur, 9, mode='edge'), kk, 'valid')
    cy, cx = zip(*ctrl)
    from numpy.polynomial import polynomial as P
    # monotone-ish smooth interpolation: Catmull-Rom through control points
    tgt = np.interp(ys, cy, cx)
    k = np.exp(-0.5 * (np.arange(-12, 13) / 5.0) ** 2); k /= k.sum()
    tgt = np.convolve(np.pad(tgt, 12, mode='edge'), k, 'valid')
    d = tgt - cur
    r = 10; w = np.ones(len(ys)); w[:r] = np.linspace(0, 1, r); w[-r:] = np.linspace(1, 0, r)
    d *= w
    H, W = img.shape[:2]
    X = np.arange(W)[None, :].astype(np.float32).repeat(len(ys), 0)
    wx = np.clip(1 - np.abs(X - tgt[:, None]) / falloff, 0, 1)
    wx = wx * wx * (3 - 2 * wx)
    mapx = X - d[:, None] * wx
    mapy = np.repeat(ys[:, None].astype(np.float32), W, 1)
    out = img.copy()
    out[y0:y1] = cv2.remap(img, mapx.astype(np.float32), mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return out, cur, tgt

def fix_ankles(C):
    C = C.copy()
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    skin = (G / np.maximum(R, 1) > 0.5) & (G / np.maximum(R, 1) < 0.8) & (R > 185) & (R - B > 60)
    # strokes and the dark wedge to remove first
    m = np.zeros(skin.shape, bool); m[2240:2288, 620:648] = True; m &= ~skin
    m &= ~((B > R * 0.8))          # keep rim band
    m2 = line_mask(C, (620, 2240, 648, 2288), drop=8)
    C = erase(C, m | m2, grow=1, valid=skin, feather=1.0)
    m = line_mask(C, (974, 2238, 989, 2284), drop=6)
    m3 = np.zeros(skin.shape, bool); m3[2238:2286, 974:989] = True; m3 &= ~skin
    C = erase(C, m | m3, grow=2, valid=skin, feather=1.0)
    # her right foot (image-left): outer side (image-left) lateral malleolus lower
    C, _, _ = warp_to_target(C, 2170, 2318, 590, 640, 'first',
        [(2170, 617.5), (2200, 617), (2225, 614), (2248, 609), (2262, 606.5), (2276, 608.5), (2292, 611), (2306, 609), (2318, 607)])
    # her right foot inner side (image-right): medial malleolus higher, smooth
    C, _, _ = warp_to_target(C, 2170, 2318, 680, 720, 'last',
        [(2170, 691.5), (2200, 694), (2222, 699), (2236, 701), (2252, 699), (2268, 696), (2282, 697), (2300, 701.5), (2318, 704)])
    # her left foot (image-right): inner side (image-left) medial higher, smooth
    C, _, _ = warp_to_target(C, 2165, 2318, 895, 935, 'first',
        [(2165, 917.5), (2190, 913.5), (2208, 909), (2220, 908.5), (2236, 911.5), (2252, 912.5), (2270, 910.5), (2290, 906), (2318, 899)])
    # her left foot outer side (image-right): lateral malleolus lower
    C, _, _ = warp_to_target(C, 2165, 2318, 975, 1015, 'last',
        [(2165, 992), (2195, 994), (2222, 996.5), (2245, 999.5), (2260, 1001), (2274, 1000.5), (2290, 1003), (2318, 1002.5)])
    C = reink(C, 2160, 2318, 590, 640, 'first')
    C = reink(C, 2160, 2318, 680, 720, 'last')
    C = reink(C, 2155, 2318, 895, 935, 'first')
    C = reink(C, 2155, 2318, 975, 1015, 'last')
    yy_, cs_, ws_ = reink.last
    gg = C.mean(2)
    m = np.zeros(gg.shape, bool)
    for i, y in enumerate(yy_):
        if not (2236 <= y <= 2290): continue
        xl = int(np.floor(cs_[i] - ws_[i] / 2)) - 1
        ref = np.median(gg[y, xl - 22:xl - 8])
        m[y, 970:xl + 1] = gg[y, 970:xl + 1] < ref - 9
    C = erase(C, m, grow=1, valid=skin, feather=0.8)
    C = rim_repaint(C, 2150, 2316, 590, 640, 'first', 8, 6)
    lt = np.zeros(C.shape[:2], bool); lt[2240:2295, 624:652] = C[2240:2295, 624:652].mean(2) > 195
    C = erase(C, lt, grow=1, valid=skin & ~lt, feather=0.8)
    C = rim_repaint(C, 2120, 2316, 890, 935, 'first', 4, 3)
    return C


def reink(C, y0, y1, x0, x1, side, thr=80, sig=2.5, ramp=8):
    """repaint an outline (first/last dark run per row in [x0,x1)) as a smooth antialiased ink line of its median width."""
    g = C.mean(2)
    ys, cs, ws = [], [], []
    for y in range(y0, y1):
        idx = np.nonzero(g[y, x0:x1] < thr)[0] + x0
        if len(idx) == 0: continue
        sp = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1); sp = [q for q in sp if len(q) >= 2]
        if not sp: continue
        q = sp[0] if side == 'first' else sp[-1]
        ys.append(y); cs.append(q.mean()); ws.append(len(q))
    yy = np.arange(y0, y1); c = np.interp(yy, ys, cs); w = np.interp(yy, ys, ws)
    k = np.exp(-0.5 * (np.arange(-8, 9) / sig) ** 2); k /= k.sum()
    cs_ = np.convolve(np.pad(c, 8, mode='edge'), k, 'valid')
    k2 = np.exp(-0.5 * (np.arange(-12, 13) / 6) ** 2); k2 /= k2.sum()
    ws_ = np.convolve(np.pad(w, 12, mode='edge'), k2, 'valid') + 0.3
    ink = np.array((14, 10, 10), np.float32)
    out = C.copy()
    for i, y in enumerate(yy):
        t = min(1.0, min(i, len(yy) - 1 - i) / ramp)
        for x in range(int(cs_[i] - ws_[i]) - 2, int(cs_[i] + ws_[i]) + 3):
            sub = x + (np.arange(8) + 0.5) / 8
            a = (np.abs(sub - cs_[i] - 0.5) <= ws_[i] / 2).mean() * t
            if a > 0: out[y, x] = np.maximum(0, out[y, x] * (1 - a) + ink * a) if a > (1 - 1e-6) or out[y, x].mean() > ink.mean() else out[y, x]
    reink.last = (yy, cs_, ws_)
    return out

def rim_repaint(C, y0, y1, x0, x1, side, w0, w1, thr=80, clear=12, hw=2.4, cols=None, ramp=0, pick=None):
    from paint import nc_fill
    C0 = C.copy(); C = C.copy(); g = C.mean(2); H, W = g.shape
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    skin = (G / np.maximum(R, 1) > 0.5) & (G / np.maximum(R, 1) < 0.8) & (R > 170) & (R - B > 55)
    ys, cs = [], []
    sgn0 = 1 if side == 'first' else -1
    for y in range(y0, y1):
        idx = np.nonzero(g[y, x0:x1] < thr)[0] + x0
        if len(idx) == 0: continue
        sp = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1); sp = [q for q in sp if len(q) >= 2]
        if not sp: continue
        pk = pick or side
        q = sp[0] if pk == 'first' else sp[-1]
        ys.append(y); cs.append(q.mean() + sgn0 * (len(q) / 2.0))
    yy = np.arange(y0, y1); c = np.interp(yy, ys, cs)
    k = np.exp(-0.5 * (np.arange(-8, 9) / 2.5) ** 2); k /= k.sum()
    c = np.convolve(np.pad(c, 8, mode='edge'), k, 'valid')
    sgn = 1 if side == 'first' else -1
    e = c                                  # inner edge of the ink line (float)
    wv = w0 + (w1 - w0) * (yy - y0) / max(1, y1 - y0 - 1)
    clr = np.zeros((H, W), bool)
    for i, y in enumerate(yy):
        lo, hi = (int(np.ceil(e[i])), int(e[i] + wv[i] + clear)) if sgn > 0 else (int(e[i] - wv[i] - clear), int(np.floor(e[i])))
        clr[y, lo:hi + 1] = True
    filled = nc_fill(C, clr, valid=skin & ~clr)
    C[clr] = filled[clr]
    light0, mid, light1 = [np.array(c_, np.float32) for c_ in (cols or ((206, 234, 244), (175, 184, 197), (199, 220, 231)))]
    ss = 8
    for i, y in enumerate(yy):
        xs = np.arange(int(e[i] - sgn * 2) if sgn > 0 else int(e[i] - wv[i] - 3), int(e[i] + wv[i] + 3) if sgn > 0 else int(e[i] + 3))
        for x in xs:
            sub = (x + (np.arange(ss) + 0.5) / ss)
            d = (sub - e[i]) * sgn                # distance into the body from the ink edge
            inb = (d >= 0) & (d < wv[i])
            if not inb.any(): continue
            cols = np.where((d < 1.0)[:, None], light0, np.where((d > wv[i] - 1.3)[:, None], light1, mid))
            a = inb.mean(); col = (cols[inb]).mean(0)
            C[y, x] = C[y, x] * (1 - a) + col * a
    if ramp:
        for i, y in enumerate(yy):
            t = min(1.0, min(i, len(yy) - 1 - i) / ramp)
            C[y] = C0[y] * (1 - t) + C[y] * t
    return C

if __name__ == '__main__':
    C = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
    C = fix_ankles(C)
    Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)).save(sys.argv[2])
