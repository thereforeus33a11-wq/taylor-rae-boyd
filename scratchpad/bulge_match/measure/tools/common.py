"""Shared helpers for the bulge_match measurements (read-only on all inputs)."""
import hashlib
import numpy as np
from PIL import Image

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
DISP = S + 'fly_closed/final/'
OG = S + 'venice_help/turnaround/final/'
OUT = S + 'bulge_match/measure/'
W, H = 1664, 2496
LUMA = np.array([0.299, 0.587, 0.114])


def md5(path):
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


def load(path, mirror=False):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float64)
    if mirror:
        a = a[:, ::-1].copy()
    return a


def luma(a):
    return a @ LUMA


def bg_luma(L):
    """Per-row background luma, from the outer 150 px columns on both sides."""
    return np.median(np.concatenate([L[:, :150], L[:, -150:]], 1), 1)


def figure_mask(a):
    L = luma(a)
    chroma = a.max(2) - a.min(2)
    bg = bg_luma(L)
    return (np.abs(L - bg[:, None]) > 16) | (chroma > 30), L, bg


def first_run(b, start, stop, step, run=4):
    """First index from start toward stop (exclusive) where b is True for `run` consecutive px."""
    rng = range(start, stop, step)
    cnt = 0
    for i in rng:
        if b[i]:
            cnt += 1
            if cnt >= run:
                return i - step * (run - 1)
        else:
            cnt = 0
    return None


def front_edge(a, y0, y1, x_start=450, x_stop=1250):
    """Subpixel x of the image-left (front, for a figure facing image-left) silhouette edge per row.
    Threshold crossing at the midpoint between the row's background luma and the luma just inside."""
    mask, L, bg = figure_mask(a)
    out = {}
    for y in range(y0, y1 + 1):
        x = first_run(mask[y], x_start, x_stop, 1)
        if x is None:
            out[y] = None
            continue
        inside = float(np.median(L[y, x + 3:x + 10]))
        t = 0.5 * (bg[y] + inside)
        xs = None
        lo = max(x - 4, 0)
        for xx in range(lo, x + 6):
            v0, v1 = L[y, xx], L[y, xx + 1]
            if (v0 - t) * (v1 - t) <= 0 and v0 != v1:
                xs = xx + (t - v0) / (v1 - v0)
                break
        out[y] = float(xs if xs is not None else x)
    return out


def back_edge(a, y0, y1, x_start=1300, x_stop=500):
    mask, L, bg = figure_mask(a)
    out = {}
    for y in range(y0, y1 + 1):
        x = first_run(mask[y], x_start, x_stop, -1)
        if x is None:
            out[y] = None
            continue
        inside = float(np.median(L[y, x - 9:x - 2]))
        t = 0.5 * (bg[y] + inside)
        xs = None
        for xx in range(min(x + 4, W - 2), x - 6, -1):
            v0, v1 = L[y, xx], L[y, xx - 1]
            if (v0 - t) * (v1 - t) <= 0 and v0 != v1:
                xs = xx - (t - v0) / (v1 - v0)
                break
        out[y] = float(xs if xs is not None else x)
    return out


def smooth1d(v, s):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(np.asarray(v, float), s, mode='nearest')
