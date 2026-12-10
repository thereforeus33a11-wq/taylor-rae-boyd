"""Shared helpers for the 3D-proxy study (route B). Reads the source views; writes only to its work dir."""
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage
import os, sys, json

# TAYLOR_REFS: his reference views (turnaround/final/, turnaround/v2/final/); TAYLOR_PROXY_WORK: where the outputs go
T = os.path.join(os.environ.get('TAYLOR_REFS') or sys.exit('set TAYLOR_REFS to the folder with his reference views (him/, turnaround/)'), 'turnaround') + '/'
OUT = (os.environ.get('TAYLOR_PROXY_WORK') or sys.exit('set TAYLOR_PROXY_WORK to the proxy output folder')).rstrip('/') + '/'
WORK = OUT + 'work/'
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT + 'overlays/', exist_ok=True)
FS = {
    'front': T + 'final/clothed_front.png',
    'hisleft': T + 'final/clothed_hisleft.png',
    'hisright': T + 'final/clothed_hisright.png',
    'back': T + 'final/clothed_back.png',
    'front_v2': T + 'v2/final/clothed_front_v2.png',
    'hisleft_v2': T + 'v2/final/clothed_hisleft_v2.png',
    'hisright_v2': T + 'v2/final/clothed_hisright_v2.png',
}
# Re-run on new canon art (e.g. the flat-chest views) without editing code:
#   PROXY_VIEWS=/path/views.json bash run_all.sh   (json: {"front": "...png", "hisleft": ..., "hisright": ..., "back": ...})
# Outputs then go to <TAYLOR_PROXY_WORK>/rerun_<hash>/, beside the default run's outputs. The DRAWN table in
# anchors.py describes the current images only; for new art the error columns are stale until it is re-measured.
if os.environ.get('PROXY_VIEWS'):
    import hashlib
    FS.update(json.load(open(os.environ['PROXY_VIEWS'])))
    _h = hashlib.md5(json.dumps(FS, sort_keys=True).encode()).hexdigest()[:8]
    OUT = OUT + f'rerun_{_h}/'; WORK = OUT + 'work/'
    os.makedirs(WORK, exist_ok=True); os.makedirs(OUT + 'overlays/', exist_ok=True)
W, H = 1664, 2496
_c = {}


def img(k):
    if k not in _c:
        _c[k] = Image.open(FS[k]).convert('RGB')
    return _c[k]


def arr(k):
    return np.asarray(img(k)).astype(np.int16)


def raw_mask(a, thr):
    Hh, Ww, _ = a.shape
    side = np.concatenate([a[:, 25:140], a[:, Ww - 140:Ww - 25]], axis=1)
    bg = np.median(side, axis=1)
    k = 41
    pad = np.pad(bg, ((k // 2, k // 2), (0, 0)), mode='edge')
    bgs = np.stack([np.convolve(pad[:, c], np.ones(k) / k, mode='valid') for c in range(3)], axis=1)
    d = np.abs(a - bgs[:, None, :]).max(axis=2)
    return d, d > thr


def figure_mask(k, thr=22):
    a = arr(k)
    d, m = raw_mask(a, thr)
    m[:, :15] = False; m[:, -25:] = False; m[:5] = False; m[-25:] = False
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    big = np.argmax(sizes) + 1
    fig = lab == big
    for i, s in enumerate(sizes, 1):
        if s > 2000 and i != big:
            fig |= lab == i
    fig = ndimage.binary_fill_holes(fig)
    fig = ndimage.binary_closing(fig, iterations=2)
    fig = ndimage.binary_fill_holes(fig)
    return fig


def masks(cache=None):
    cache = cache or WORK + 'masks.npz'
    if os.path.exists(cache):
        z = np.load(cache)
        return {k: np.unpackbits(z[k], axis=1)[:, :W].astype(bool) for k in z.files}
    out = {}
    for k in FS:
        out[k] = figure_mask(k)
    np.savez_compressed(cache, **{k: np.packbits(v, axis=1) for k, v in out.items()})
    return out


def intervals(row):
    """Runs of True in a 1D bool array -> list of (start, end_inclusive)."""
    r = np.concatenate([[0], row.astype(np.int8), [0]])
    d = np.diff(r)
    s = np.where(d == 1)[0]
    e = np.where(d == -1)[0] - 1
    return list(zip(s.tolist(), e.tolist()))


def save_json(obj, path):
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1)
