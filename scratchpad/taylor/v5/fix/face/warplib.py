import numpy as np, cv2
def make_f(ya, yn, yo, n=4000, shape=None):
    """monotone map new y in [ya,yn] -> old y in [ya,yo], f'(ya)=1, f'(yn)=end slope ~1.5;
       compression concentrated in the middle"""
    ys = np.linspace(ya, yn, n)
    t = (ys - ya) / (yn - ya)
    bump = np.sin(np.pi * np.clip(t, 0, 1)) ** 2          # 0 at both ends
    endramp = t ** 3                                      # lets the end slope rise a little
    total = yo - ya; length = yn - ya
    # f' = 1 + A*bump + B*endramp ; choose B so f'(end)=1+B=1.5 -> B=0.5
    B = 0.5
    base = length + B * np.trapezoid(endramp, ys)
    A = (total - base) / np.trapezoid(bump, ys)
    fp = 1 + A * bump + B * endramp
    f = ya + np.concatenate([[0], np.cumsum((fp[1:] + fp[:-1]) / 2 * np.diff(ys))])
    return lambda y: np.interp(y, ys, f), A
def warp_rows(img, x0, x1, ya, yn, f, ss=4):
    """return new pixels for rows ya..yn (inclusive), cols x0..x1-1, sampled from img via old=f(new), area-averaged"""
    H = yn - ya + 1
    sub = (np.arange(H * ss) + 0.5) / ss - 0.5 + ya     # sub-row centres in new coords
    oy = f(sub).astype(np.float32)
    xs = np.arange(x0, x1, dtype=np.float32)
    mapx = np.repeat(xs[None, :], len(sub), 0)
    mapy = np.repeat(oy[:, None], len(xs), 1)
    out = cv2.remap(img.astype(np.float32), mapx, mapy, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    out = out.reshape(H, ss, x1 - x0, 3).mean(1)
    return np.clip(out, 0, 255)

def warp_rows_shift(img, x0, x1, ya, yn, f, dxf, ss=4):
    H = yn - ya + 1
    sub = (np.arange(H * ss) + 0.5) / ss - 0.5 + ya
    oy = f(sub).astype(np.float32)
    dx = np.array([dxf(s) for s in sub], np.float32)
    xs = np.arange(x0, x1, dtype=np.float32)
    mapx = xs[None, :] + dx[:, None]
    mapy = np.repeat(oy[:, None], len(xs), 1)
    out = cv2.remap(img.astype(np.float32), mapx, mapy, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    out = out.reshape(H, ss, x1 - x0, 3).mean(1)
    return np.clip(out, 0, 255)
