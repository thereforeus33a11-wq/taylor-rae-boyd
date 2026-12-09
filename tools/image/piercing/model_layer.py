# model_layer.py: bring a model re-render of a canon crop back onto the canon grid and cut each piece out of it.
# Steps per crop group: (1) the model saw the canon crop upscaled x4 (prep_crop) and redrew only the jewellery;
# (2) its output is registered to that input (affine ECC on blurred grey, cached in warp_<tag>_<g>.json);
# (3) per piece, a soft mask (colour segmentation on skin, change-vs-canon on the grey background) inside a hand ROI;
# (4) a robust per-channel gain/offset fitted on a ring just outside the mask matches the model's colours to the canon.
import json, os, cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
S = 8

def load_cfg(path):
    return json.load(open(path))

def align(inp4, out4):
    def gray(a): return cv2.GaussianBlur(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 2.0)
    warp = np.eye(2, 3, dtype=np.float32)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
    cc, warp = cv2.findTransformECC(gray(inp4), gray(out4), warp, cv2.MOTION_AFFINE, crit, None, 5)
    return warp, cc

def model_at(src, cfg, g, tag, scale):
    """the model output registered to the canon crop, at `scale` x canon (area-downsampled from 8x)"""
    x0, y0, x1, y1 = cfg['groups'][g]; w, h = x1 - x0, y1 - y0; UP = cfg['up']
    raw = Image.open(f'{src}/{tag}_{g}.png').convert('RGB')
    cache = f'{src}/warp_{tag}_{g}.json'
    if os.path.exists(cache):
        warp = np.array(json.load(open(cache)), np.float32)
    else:
        inp = np.asarray(Image.open(f'{src}/in_{g}.png').convert('RGB')).astype(np.float32)
        out = np.asarray(raw.resize(inp.shape[1::-1], Image.LANCZOS)).astype(np.float32)
        warp, cc = align(inp, out); json.dump(warp.tolist(), open(cache, 'w'))
    big = np.asarray(raw.resize((w * S, h * S), Image.LANCZOS)).astype(np.float32)
    wS = warp.copy(); wS[:, 2] *= S / UP
    big = cv2.warpAffine(big, wS, (w * S, h * S), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return big if scale == S else cv2.resize(big, (w * scale, h * scale), interpolation=cv2.INTER_AREA)

def draw_shape(dr, sh, ox, oy, sc, fill):
    k = sh[0]
    if k == 'ellipse':
        cx, cy, rx, ry = sh[1:5]; dr.ellipse(((cx - rx - ox) * sc, (cy - ry - oy) * sc, (cx + rx - ox) * sc, (cy + ry - oy) * sc), fill=fill)
    elif k == 'box':
        a, b, c, d = sh[1:5]; dr.rectangle(((a - ox) * sc, (b - oy) * sc, (c - ox) * sc, (d - oy) * sc), fill=fill)
    elif k == 'poly':
        dr.polygon([((x - ox) * sc, (y - oy) * sc) for x, y in sh[1]], fill=fill)

def colour_fit(c, mo, m, it=6):
    ring = ndi.binary_dilation(m > 0.02, iterations=it) & ~ndi.binary_dilation(m > 0.02, iterations=max(1, it // 6))
    ring &= np.abs(c - mo).max(-1) < 30
    if ring.sum() < 30: return mo
    out = mo.copy()
    for ch in range(3):
        A = np.stack([mo[..., ch][ring], np.ones(ring.sum())], 1); b = c[..., ch][ring]
        (ga, of), *_ = np.linalg.lstsq(A, b, rcond=None)
        out[..., ch] = mo[..., ch] * float(np.clip(ga, 0.85, 1.15)) + float(np.clip(of, -25, 25))
    return out

def piece_mask(p, cfg, canon, mod8, scale_out):
    g = p['g']; x0, y0, x1, y1 = cfg['groups'][g]; w, h = x1 - x0, y1 - y0
    roi = Image.new('L', (w * S, h * S), 0); dr = ImageDraw.Draw(roi)
    for sh in p['roi']: draw_shape(dr, sh, x0, y0, S, 255)
    for sh in p.get('excl', []): draw_shape(dr, sh, x0, y0, S, 0)
    roi = np.asarray(roi) > 127
    c8 = cv2.resize(canon[y0:y1, x0:x1], (w * S, h * S), interpolation=cv2.INTER_CUBIC)
    if p.get('seg'):
        def jew(a):
            sat = a.max(-1) - a.min(-1); L = a @ np.array([.299, .587, .114], np.float32)
            return (sat < p['seg']['sat']) | (L < p['seg']['L'])
        J = (jew(c8) | jew(mod8)) & roi
        J = ndi.binary_fill_holes(ndi.binary_opening(J, iterations=2))
        d = int(round(p['seg']['dil'] * S))
        J = ndi.binary_dilation(J, structure=np.ones((3, 3)), iterations=d) if d > 0 else J
        m = (J & roi).astype(np.float32)
    elif p.get('diff'):
        mo = colour_fit(c8, mod8, roi.astype(np.float32), it=6 * S)
        D = cv2.GaussianBlur(np.abs(mo - c8).max(-1), (0, 0), 0.35 * S)
        J = (D > p['diff']) & roi
        J = ndi.binary_closing(ndi.binary_opening(J, iterations=S // 2), iterations=S)
        J = ndi.binary_fill_holes(J)
        lab, n = ndi.label(J)
        if n > 1:
            sz = ndi.sum(J, lab, range(1, n + 1)); J = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v >= 0.12 * sz.max()])
        J = ndi.binary_dilation(J, structure=np.ones((3, 3)), iterations=int(round(p.get('dil', 0.75) * S)))
        m = (J & roi).astype(np.float32)
    else:
        m = roi.astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), p.get('feather', 0.5) * S)
    if p.get('excl'):
        ex = Image.new('L', (w * S, h * S), 0); de = ImageDraw.Draw(ex)
        for sh in p['excl']: draw_shape(de, sh, x0, y0, S, 255)
        m *= 1 - np.asarray(ex, np.float32) / 255
    if scale_out != S: m = cv2.resize(m, (w * scale_out, h * scale_out), interpolation=cv2.INTER_AREA)
    return np.clip(m, 0, 1)
