"""Small neck-base and background fixes.
common(a): both images (same pixels in both)
  1. the break in the hair-bottom ink at the image-left neck corner (x 667-679, y 441-446) is closed with an anti-aliased
     brush segment (8x supersampled) from the end of the line over the collar to the start of the line on the skin;
  2. the blue-grey rim pixels that curled out below the hair-bottom ink line onto the shoulder skin (x 724-756 and
     846-884) are replaced by the skin colour just below them; the rim along the neck side of the neck lines above the
     junction stays; the faint grey tail of the image-left neck side line below the junction (x 746-755, y 446-453) too;
  3. the faint ghost of v14's old image-right hair outline in the background (x 994-1012, y 382-406, 1-2 levels) is
     replaced by the background texture 22 px to its right.
bare(b): bare image only
  4. the neck tan patch's hard vertical edges at x ~665 and ~935 (y 444-458) are turned into a soft, slightly curved
     edge (6 px feather, edge curving outward as it goes down, following the shoulder) and the small dark tabs
     (x 659-666 / 935-938, y 452-457) go back to shoulder skin;
  5. the maroon collar-trim colour that leaked onto the image-right hair-bottom line (x 926-940, y 440-447) is re-mixed as
     ink over skin by its darkness."""
import numpy as np, cv2
from scipy import ndimage as ndi

LUM = np.array([0.299, 0.587, 0.114])

def seg_alpha(shape, p0, p1, width, box, ss=8):
    x0, y0, x1, y1 = box
    h, w = (y1 - y0) * ss, (x1 - x0) * ss
    yy, xx = np.mgrid[0:h, 0:w]
    px = (xx + 0.5) / ss + x0 - 0.5; py = (yy + 0.5) / ss + y0 - 0.5
    ax, ay = p0; bx, by = p1
    vx, vy = bx - ax, by - ay
    t = np.clip(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy), 0, 1)
    # taper the width slightly toward the ends like a brush stroke
    wt = width * (0.75 + 0.25 * np.sin(np.pi * t))
    d = np.hypot(px - (ax + t * vx), py - (ay + t * vy))
    m = (d <= wt / 2).astype(np.float32)
    al = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    A = np.zeros(shape, np.float32); A[y0:y1, x0:x1] = al
    return A

def common(a):
    a = a.astype(np.float32); out = a.copy()
    H, W = a.shape[:2]
    L = a @ LUM
    # 1. ink gap
    ink = np.array([16., 14., 14.])
    A = seg_alpha((H, W), (666.0, 442.0), (680.5, 445.8), 2.8, (660, 436, 686, 452))
    out = out * (1 - A[..., None]) + ink * A[..., None]
    # 2. rim curl below the hair-bottom line + tail
    bluish = (a[..., 2] >= a[..., 0] - 15) & (L > 105)
    n2 = 0
    for xr, corner in (((724, 757), (748, 757)), ((843, 885), (843, 852))):
        for x in range(*xr):
            col = L[434:452, x]
            dk = np.where(col < 80)[0]
            if len(dk) == 0: continue
            yink = 434 + dk.max()
            ys = [y for y in range(yink + 1, 456) if bluish[y, x]]
            if corner[0] <= x < corner[1]:
                ys += [y for y in range(443, 456) if bluish[y, x] and y not in ys]
            if not ys: continue
            yb = max(ys)
            below = a[yb + 2:yb + 7, x]
            sk = below[(below[:, 0] - below[:, 2] > 50)]
            if len(sk) == 0: continue
            s = np.median(sk, 0)
            for y in ys:
                out[y, x] = s; n2 += 1
    for x in range(746, 756):
        below = a[455:460, x]; s = np.median(below, 0)
        for y in range(446, 454):
            if L[y, x] < (s @ LUM) - 10 and L[y, x] > 60 and out[y, x] @ LUM < (s @ LUM) - 10:
                # leave the hair-bottom ink itself (darkest) alone
                if L[y, x] > 85:
                    out[y, x] = s; n2 += 1
    # 3. ghost
    gb = np.zeros((H, W), bool); gb[382:407, 994:1013] = True
    bgish = gb & (np.abs(a - 201).max(2) < 8)
    ys, xs = np.where(bgish)
    out[ys, xs] = a[ys, xs + 22]
    return np.clip(out, 0, 255), dict(rim_px=n2, ghost_px=int(bgish.sum()))

def bare(b):
    b = b.astype(np.float32); out = b.copy()
    L = b @ LUM
    res = {'tan_px': 0}
    for side in ('L', 'R'):
        if side == 'L':
            xe0, sgn, dsl, psl, xr = 665.5, -1, slice(669, 677), slice(646, 656), range(655, 676)
        else:
            xe0, sgn, dsl, psl, xr = 934.5, +1, slice(924, 932), slice(944, 954), range(925, 946)
        for y in range(443, 460):
            D = np.median(b[y, dsl], 0); P = np.median(b[y, psl], 0)
            if D @ LUM > P @ LUM - 15:
                continue
            t = (y - 443) / 16.0
            xe = xe0 + sgn * 3.0 * t * t                # the edge curves outward (down the shoulder) as it goes down
            for x in xr:
                lp = L[y, x]
                if lp < 75: continue                    # ink lines stay
                if abs(lp - D @ LUM) > 22 and abs(lp - P @ LUM) > 22: continue
                u = np.clip(0.5 + sgn * (xe - x) / 6.0, 0, 1)   # 1 on the band side, 0 on the shoulder side
                wd = u * u * (3 - 2 * u)
                out[y, x] = D * wd + P * (1 - wd)
                res['tan_px'] += 1
    # 5. maroon leak
    box = np.zeros(L.shape, bool); box[440:448, 924:941] = True
    R, G, B = b[..., 0], b[..., 1], b[..., 2]
    mar = box & (R > G + 35) & (R < 150) & (G < 60)
    ink = np.array([16., 14., 14.])
    ys, xs = np.where(mar)
    for y, x in zip(ys, xs):
        sk = np.median(b[y + 4:y + 8, x], 0)
        a_ = np.clip((sk @ LUM - L[y, x]) / max(sk @ LUM - 16, 1), 0, 1)
        out[y, x] = ink * a_ + sk * (1 - a_)
    res['maroon_px'] = int(mar.sum())
    return np.clip(out, 0, 255), res
