"""Step 3: cut the feature layers from v14 bare (over the feature-free base B0)
and transform them to square-on positions.
- R eye: iris and sclera moved 3 px toward the inner corner inside the eye
  opening (whole pixels, exact copy) so the iris is centred and she looks at
  the viewer; then de-rolled +4.99 deg (4x Lanczos) and placed with its iris at
  the target; the L eye is its mirror about x = 800.
- R brow: de-rolled +3 deg, placed; the L brow is its mirror.
- nose: whole-pixel move (+10, -1), exact copy.
- mouth: de-rolled +6.7 deg, centred on x = 800.
Layers are saved as premultiplied RGBA float arrays (work/L_*.npz), full frame.
"""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from annot import POLY

B = load(V14B)
B0 = load(os.path.join(WORK, 'B0_bare.png'))
H, W = B.shape[:2]

T_EYE = dict(iris_src=(852.5, 266.1), iris_shift=-3, deg=4.99, iris_dst=(849.3, 270.6))
T_BROW = dict(deg=3.0, src_c=(851.0, 230.5), dst_c=(854.0, 234.8))
T_NOSE = (10, -1)
T_MOUTH = dict(deg=6.70, src_c=(813.0, 355.65), dst_c=(800.0, 356.4))


def layer_from(poly, t0=4.0, T=45.0):
    m = poly_mask((H, W), poly) > 0
    a, col = matte(B, B0, t0, T)
    a = a * m
    return a, col


def warp_layer(a, col, M, box):
    """box = source crop (x0,y0,x1,y1); output full-frame premultiplied rgba."""
    x0, y0, x1, y1 = box
    # destination box: transform the source box corners, pad
    pts = np.array([[x0, y0, 1], [x1, y0, 1], [x0, y1, 1], [x1, y1, 1]], float)
    d = (M @ pts.T).T
    X0, Y0 = int(np.floor(d[:, 0].min())) - 6, int(np.floor(d[:, 1].min())) - 6
    X1, Y1 = int(np.ceil(d[:, 0].max())) + 6, int(np.ceil(d[:, 1].max())) + 6
    pa = a[y0:y1, x0:x1]
    pc = col[y0:y1, x0:x1]
    rgba = np.concatenate([pc * pa[..., None], pa[..., None]], -1)
    T1 = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]])
    T2 = np.array([[1, 0, -X0], [0, 1, -Y0], [0, 0, 1]])
    Mp = (T2 @ np.vstack([M, [0, 0, 1]]) @ T1)[:2]
    w = affine_patch(rgba, Mp, (Y1 - Y0, X1 - X0))
    out = np.zeros((H, W, 4))
    out[Y0:Y1, X0:X1] = w
    return out


def finish(rgba, amount=0.8):
    """un-premultiply, edge-limited sharpen the colour where the layer is
    opaque, re-premultiply. Alpha gets the same edge-limited sharpening so
    the layer edge stays as crisp as the source."""
    a = np.clip(rgba[..., 3], 0, 1)
    col = np.where(a[..., None] > 1e-4, rgba[..., :3] / np.maximum(a[..., None], 1e-4), 0)
    col = np.clip(col, 0, 255)
    # sharpen the composite over a neutral grey, then recover colour: we
    # sharpen premultiplied colour and alpha together (consistent edges)
    pm = np.concatenate([col * a[..., None], a[..., None] * 255.0], -1)
    sp = els(pm, sigma=0.8, amount=amount)
    a2 = np.clip(sp[..., 3] / 255.0, 0, 1)
    c2 = np.where(a2[..., None] > 1e-4, sp[..., :3] / np.maximum(a2[..., None], 1e-4), 0)
    c2 = np.clip(c2, 0, 255)
    return np.concatenate([c2 * a2[..., None], a2[..., None]], -1)


def mirror_layer(rgba):
    return mirror_x(rgba)


if __name__ == '__main__':
    layers = {}
    # ------------------------------------------------------------ eye
    aE, cE = layer_from(POLY['src_eyeR'])
    # eye opening (sclera + iris incl. its dark ring), from colour
    x0, y0, x1, y1 = 812, 240, 906, 288
    sub = B[y0:y1, x0:x1]
    R_, G_, B_ = sub[..., 0], sub[..., 1], sub[..., 2]
    Yy = luma(sub)
    mx = sub.max(-1); mn = sub.min(-1); sat = (mx - mn) / np.maximum(mx, 1)
    white = (Yy > 140) & (sat < 0.25)
    iris = (G_ > R_ + 10) & (B_ > R_ + 5)
    grey = (B_ >= G_ - 8) & (Yy > 85) & (sat < 0.3)
    op = (white | iris | grey) & ((poly_mask((H, W), POLY['src_eyeR']) > 0)[y0:y1, x0:x1])
    lab, n = ndi.label(op)
    sizes = ndi.sum(op, lab, range(1, n + 1))
    op = lab == (1 + int(np.argmax(sizes)))
    op = ndi.binary_fill_holes(ndi.binary_closing(op, iterations=1))
    opening = np.zeros((H, W), bool)
    opening[y0:y1, x0:x1] = op
    save_mask(opening, os.path.join(WORK, 'eyeR_opening.png'))
    # move the opening content (iris + sclera) by iris_shift px in x, whole
    # pixels; where the source would fall outside the opening, use the
    # nearest opening pixel on the same row (sclera continues).
    s = T_EYE['iris_shift']
    cE2 = cE.copy()
    ys, xs = np.nonzero(opening)
    for y, x in zip(ys, xs):
        sx = x - s                      # dest x takes source x - s (s<0: from the right)
        if not opening[y, sx]:
            row = np.nonzero(opening[y])[0]
            sx = row[np.argmin(np.abs(row - sx))]
        cE2[y, x] = cE[y, sx]
    # the opening is fully opaque
    aE2 = aE.copy(); aE2[opening] = 1.0
    ix, iy = T_EYE['iris_src']
    ix += s
    dx_, dy_ = T_EYE['iris_dst']
    M = rot_about(ix, iy, T_EYE['deg'], dx_ - ix, dy_ - iy)
    eyeR = finish(warp_layer(aE2, cE2, M, (806, 234, 910, 292)))
    eyeL = mirror_layer(eyeR)
    layers['eyeR'] = eyeR; layers['eyeL'] = eyeL
    # ------------------------------------------------------------ brow
    aBr, cBr = layer_from(POLY['src_browR'])
    # brows are black ink: keep only pixels that are darker than the base by a
    # clear margin (plus their 1 px anti-aliased fringe), so hair lines that
    # pass under the brow tail are not carried along
    dk = ((luma(B0) - luma(B)) > 30) & (poly_mask((H, W), POLY['src_browR']) > 0)
    dk = ndi.binary_dilation(dk, iterations=1)
    lab_, n_ = ndi.label(dk)
    sz = ndi.sum(dk, lab_, range(1, n_ + 1))
    dk = lab_ == (1 + int(np.argmax(sz)))
    aBr = aBr * dk
    # close the small gaps where hair lines crossed under the brow in v14
    # (along the brow, 1x5 horizontal closing); gap pixels take the brow's own
    # ink colour (median of its opaque pixels)
    bm = poly_mask((H, W), POLY['src_browR']) > 0
    closed = ndi.grey_closing(aBr, size=(1, 5)) * bm
    ink_c = np.median(cBr[(aBr > 0.95) & bm], axis=0)
    add = closed > aBr + 1e-3
    cBr = cBr.copy()
    cBr[add] = (cBr[add] * aBr[add, None] + ink_c * (closed[add] - aBr[add])[:, None]) / closed[add, None]
    aBr = np.maximum(aBr, closed)
    sx_, sy_ = T_BROW['src_c']; dx_, dy_ = T_BROW['dst_c']
    M = rot_about(sx_, sy_, T_BROW['deg'], dx_ - sx_, dy_ - sy_)
    browR = finish(warp_layer(aBr, cBr, M, (804, 214, 898, 244)))
    layers['browR'] = browR; layers['browL'] = mirror_layer(browR)
    # ------------------------------------------------------------ nose (exact copy)
    aN, cN = layer_from(POLY['src_nose'])
    tx, ty = T_NOSE
    nose = np.zeros((H, W, 4))
    nose[ty + 0:, tx:] = np.concatenate([cN * aN[..., None], aN[..., None]], -1)[:H - ty, :W - tx] if ty >= 0 else 0
    if ty < 0:
        src = np.concatenate([cN * aN[..., None], aN[..., None]], -1)
        nose[:H + ty, tx:] = src[-ty:, :W - tx]
    layers['nose'] = nose
    # ------------------------------------------------------------ mouth
    aM, cM = layer_from(POLY['src_mouth'])
    sx_, sy_ = T_MOUTH['src_c']; dx_, dy_ = T_MOUTH['dst_c']
    M = rot_about(sx_, sy_, T_MOUTH['deg'], dx_ - sx_, dy_ - sy_)
    layers['mouth'] = finish(warp_layer(aM, cM, M, (782, 346, 842, 366)))
    for k, v in layers.items():
        np.save(os.path.join(WORK, 'L_%s.npy' % k), v.astype(np.float32))
    # quick look: features over B0
    out = B0.copy()
    for k in ('nose', 'mouth', 'eyeR', 'eyeL', 'browR', 'browL'):
        L = layers[k]
        a = np.clip(L[..., 3], 0, 1)
        out = out * (1 - a[..., None]) + L[..., :3]
    save(out, os.path.join(WORK, 'look_features.png'))
    print('ok')
