"""Census helpers for the back view (read-only on all inputs; writes only into this folder)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cv2

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
U = S + '/drive_pkg/upload/02/'
OUT = S + '/taylor/fix16/defs/back/census/'
OGD = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'

CLOTHED = [('v07', U + 'v07/back_v7.png'), ('v08', U + 'v08/back_v8.png'), ('v10', U + 'v10/back_v10.png'),
           ('v11', U + 'v11/back_v11.png'), ('v12c', U + 'v12/back_v12.png'), ('v13c', U + 'v13/back_clothed_v13.png'),
           ('v14ac', U + 'v14a/back_clothed_v14a.png'), ('v14c', S + '/taylor/fix14/back/clothed_v14.png')]
BARE = [('v12b', U + 'v12/bare_back_bare.png'), ('v13b', U + 'v13/back_bare_v13.png'),
        ('v14ab', U + 'v14a/back_bare_v14a.png'), ('v14b', S + '/taylor/fix14/back/bare_v14.png')]
_cache = {}


def load(path):
    if path not in _cache:
        _cache[path] = np.array(Image.open(path).convert('RGB'))
    return _cache[path]


def darkness(rgb, k=9):
    """black-hat: how much darker than the local closing (thin dark lines light up)."""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    c = cv2.morphologyEx(g, cv2.MORPH_CLOSE, ker)
    return np.clip(c - g, 0, 255)


def dmap_img(rgb, gain=3.0):
    d = darkness(rgb)
    v = 255 - np.clip(d * gain, 0, 255)
    return np.stack([v] * 3, -1).astype(np.uint8)


def label(im, text, col=(255, 0, 0)):
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    except Exception:
        f = None
    d.rectangle((0, 0, 8 + 11 * len(text), 24), fill=(255, 255, 255))
    d.text((4, 2), text, fill=col, font=f)
    return im


def sheet(items, box, scale=1.0, cols=None, mode='rgb', gain=3.0, name='x.png', grid=None):
    """items: list of (name, path). box: x0,y0,x1,y1 in v14 coords. grid: draw ticks every N px (v14 coords)."""
    x0, y0, x1, y1 = box
    tiles = []
    for n, p in items:
        a = load(p)[y0:y1, x0:x1]
        if mode == 'dmap':
            a = dmap_img(load(p), gain)[y0:y1, x0:x1]
        im = Image.fromarray(a)
        if scale != 1.0:
            im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        if grid:
            d = ImageDraw.Draw(im)
            for gx in range((x0 // grid + 1) * grid, x1, grid):
                X = (gx - x0) * scale
                d.line((X, 0, X, 8), fill=(0, 120, 255), width=1)
                d.line((X, im.height - 8, X, im.height), fill=(0, 120, 255), width=1)
            for gy in range((y0 // grid + 1) * grid, y1, grid):
                Y = (gy - y0) * scale
                d.line((0, Y, 8, Y), fill=(0, 120, 255), width=1)
                d.line((im.width - 8, Y, im.width, Y), fill=(0, 120, 255), width=1)
        tiles.append(label(im, n))
    cols = cols or len(tiles)
    w, h = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (cols * (w + 4), rows * (h + 4)), (255, 255, 255))
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    sh.save(OUT + name)
    return OUT + name


def enh_img(rgb, sigma=40, gain=4.0):
    """local-contrast view: luma minus a heavy blur, amplified, around mid grey (form shading becomes visible)."""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    b = cv2.GaussianBlur(g, (0, 0), sigma)
    v = np.clip(128 + (g - b) * gain, 0, 255)
    return np.stack([v] * 3, -1).astype(np.uint8)


def sheet2(items, box, scale=1.0, cols=None, mode='rgb', name='x.png', grid=None, **kw):
    x0, y0, x1, y1 = box
    tiles = []
    for n, p in items:
        full = load(p)
        if mode == 'enh':
            a = enh_img(full, **kw)[y0:y1, x0:x1]
        elif mode == 'dmap':
            a = dmap_img(full, kw.get('gain', 3.0))[y0:y1, x0:x1]
        else:
            a = full[y0:y1, x0:x1]
        im = Image.fromarray(a)
        if scale != 1.0:
            im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        if grid:
            d = ImageDraw.Draw(im)
            for gx in range((x0 // grid + 1) * grid, x1, grid):
                X = (gx - x0) * scale
                d.line((X, 0, X, 8), fill=(0, 120, 255), width=1)
                d.line((X, im.height - 8, X, im.height), fill=(0, 120, 255), width=1)
            for gy in range((y0 // grid + 1) * grid, y1, grid):
                Y = (gy - y0) * scale
                d.line((0, Y, 8, Y), fill=(0, 120, 255), width=1)
                d.line((im.width - 8, Y, im.width, Y), fill=(0, 120, 255), width=1)
        tiles.append(label(im, n))
    cols = cols or len(tiles)
    w, h = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (cols * (w + 4), rows * (h + 4)), (255, 255, 255))
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    sh.save(OUT + name)
    return OUT + name
