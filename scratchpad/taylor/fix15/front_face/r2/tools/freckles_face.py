"""Face freckle balance (shared by clothed and bare).
The image-right cheek's freckle pattern (a multiplicative darkening map: pixel / local skin) is mirrored about x = 800 onto the
image-left cheek's visible skin, jittered (+-2 px) and thinned (keep 80%) so it is not a copy, and merged with the dots
already there (min of the two maps, so nothing is darkened twice). The nose-bridge dots (x 801-816) are mirrored to the
left half of the bridge (shifted 15 px left, 2 px down, so they land on skin beside the lock) at 90% strength (only dots at y 292-316, never the nostril), so the light sprinkle is centred. Returns the edited image and the stats."""
import numpy as np, cv2
from scipy import ndimage as ndi

CX = 800
def skin_mask(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return (R > 150) & (R - G > 45) & (G > 70) & (G < 190) & (B < 170) & (R - B > 60)

def freckle_map(a, region):
    """ratio map (<1 at freckles) inside region; background = median of skin in a 9x9 window (skin pixels only)."""
    L = a.mean(2)
    sk = skin_mask(a) & region
    bg = np.zeros_like(a)
    for ch in range(3):
        v = np.where(sk, a[..., ch], np.nan)
        # nan-median via percentile filter on padded skin: approximate with a large median over skin-only by inpainting non-skin
        filled = a[..., ch].copy()
        filled[~sk] = 0
        num = cv2.blur(np.where(sk, a[..., ch], 0).astype(np.float32), (9, 9))
        den = cv2.blur(sk.astype(np.float32), (9, 9))
        mean = num / np.maximum(den, 1e-3)
        bg[..., ch] = mean
    # refine bg as an upper-ish estimate: median over the window of skin pixels brighter than mean - 6
    ratio = np.ones_like(a)
    ratio[sk] = np.clip(a[sk] / np.maximum(bg[sk], 1), 0, 1)
    # freckle = clearly darker than the local mean (luminance ratio < 0.94)
    lr = ratio.mean(2)
    fm = (lr < 0.94) & sk
    fm = ndi.binary_opening(fm, np.ones((1, 1)))
    r = np.ones_like(a); r[fm] = ratio[fm]
    # soft edge: 1 px dilation with half strength
    ring = ndi.binary_dilation(fm, np.ones((3, 3))) & ~fm & sk
    r[ring] = 1 - (1 - ratio[ring]).clip(0, 1) * 0.5
    return r, fm, bg

def count_dots(fm, box):
    x0, y0, x1, y1 = box
    lab, n = ndi.label(fm[y0:y1, x0:x1])
    return n

def apply(a, seed=7):
    a = a.astype(np.float32)
    H, W = a.shape[:2]
    rng = np.random.default_rng(seed)
    region = np.zeros((H, W), bool); region[284:340, 700:900] = True
    r, fm, bg = freckle_map(a, region)
    sk = skin_mask(a)
    # source: right cheek dots x 812-890 ; nose dots x 801-816 handled separately
    lab, n = ndi.label(fm)
    out = a.copy()
    added = 0
    newr = np.ones_like(a)
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        cx = xs.mean()
        if cx < 801 or cx > 892: continue
        nose = cx < 817
        if nose and not (292 <= ys.mean() <= 316): continue
        if not nose and rng.random() > 0.8: continue
        dx = 0 if nose else int(rng.integers(-2, 3)); dy = int(rng.integers(-1, 2)) if not nose else int(rng.integers(-1, 2))
        strength = 0.9 if nose else 1.0
        # include the soft ring
        yy0, yy1, xx0, xx1 = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
        patch = r[yy0:yy1, xx0:xx1]
        for yy in range(yy0, yy1):
            for xx in range(xx0, xx1):
                rv = r[yy, xx]
                if rv.min() >= 1: continue
                tx, ty = (xx - 15, yy + 2) if nose else (2 * CX - xx + dx, yy + dy)
                if not (0 <= tx < W and 0 <= ty < H): continue
                if not sk[ty, tx]: continue
                if tx >= CX: continue
                v = 1 - (1 - rv) * strength
                newr[ty, tx] = np.minimum(newr[ty, tx], v)
        added += 1
    # merge with existing: target = bg * min(existing ratio, new ratio)
    m = newr.min(2) < 1
    existing = np.where(r < 1, r, 1)
    comb = np.minimum(existing, newr)
    out[m] = np.clip(bg[m] * comb[m], 0, 255)
    # keep pixels that were already darker than the result
    out[m] = np.minimum(out[m], np.maximum(a[m], out[m]) ) if False else out[m]
    out[m & (a.mean(2) < out.mean(2))] = a[m & (a.mean(2) < out.mean(2))]
    r2, fm2, _ = freckle_map(out, region)
    return out, dict(added=added, fm_before=fm, fm_after=fm2)
