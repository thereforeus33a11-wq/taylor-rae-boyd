import numpy as np
from scipy import ndimage as ndi


def disc(shape, cx, cy, r):
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r


def piercing(ctx, k):
    img = ctx.base[k]
    sh = img.shape
    yy, xx = np.mgrid[0:sh[0], 0:sh[1]]
    ball = disc(sh, 663.0, 878.0, 4.4) & (xx <= 665)
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    gem = (R - G > 45) & (R > 90) & disc(sh, 666.5, 898.5, 5.0)
    gem = ndi.binary_dilation(gem, iterations=1) & disc(sh, 666.5, 898.5, 5.0) & ((R - G > 20) | (R > 150))
    return ball | gem


def tuft(ctx, k):
    img = ctx.base[k]
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    m = (R > 205) & (G > 180) & (B > 120) & (R - B > 25) & (R - B < 95) & (G - B > 12)
    box = np.zeros(m.shape, bool)
    box[1015:1168, 660:706] = True
    m &= box
    # wisps are lighter than the local skin by a margin
    L = img @ np.array([0.2126, 0.7152, 0.0722])
    Lm = ndi.median_filter(L, size=9)
    m &= (L > Lm + 4)
    m = ndi.binary_dilation(m, iterations=1) & box
    # leave the rim-band zone next to the outline free (the band runs over the wisp tips; the wisps stay beyond it)
    import sys
    sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
    from common import background_model
    _, bg, _ = background_model(img)
    dist = ndi.distance_transform_edt(~bg)
    return m & (dist > 9.5)
