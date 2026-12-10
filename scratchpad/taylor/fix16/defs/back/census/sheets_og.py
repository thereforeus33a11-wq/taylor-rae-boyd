import numpy as np
from PIL import Image
import cen
P = dict(cen.CLOTHED + cen.BARE)
OG = cen.OGD

def crop(p, box, s):
    im = Image.fromarray(cen.load(p)[box[1]:box[3], box[0]:box[2]])
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)

def ogcrop(f, box, h):
    im = Image.open(OG + f).convert('RGB').crop(box)
    s = h / im.height
    return im.resize((int(im.width * s), h), Image.LANCZOS)

def row(tiles, name):
    H = max(t.height for _, t in tiles)
    W = sum(t.width + 6 for _, t in tiles)
    sh = Image.new('RGB', (W, H), (255, 255, 255))
    x = 0
    for n, t in tiles:
        sh.paste(cen.label(t, n), (x, 0)); x += t.width + 6
    sh.save(cen.OUT + name)

# 1 lower back
b = (700, 860, 960, 1010); s = 1.5; h = int((b[3] - b[1]) * s)
tiles = [('OG f0e82 lumbar (x150-1000,y640-1160)', ogcrop('f0e82b9e-image.png', (150, 640, 1000, 1160), h))]
v10 = Image.open(cen.U + 'v10/back_lowerback_fix.png').convert('RGB').crop((750, 480, 1470, 740))
tiles.append(('v10 lowerback fix (user saw)', v10.resize((int(v10.width * h / v10.height), h), Image.LANCZOS)))
for k in ['v07', 'v12c', 'v12b', 'v13b', 'v14c', 'v14b']:
    tiles.append((k, crop(P[k], b, s)))
row(tiles[:4], 'sheet_lowerback_A.png'); row(tiles[4:], 'sheet_lowerback_B.png')
# 2 buttocks
b = (590, 940, 1090, 1290); s = 0.9; h = int((b[3] - b[1]) * s)
tiles = [('OG 05b4 mid panel (x160-1000,y1080-1880)', ogcrop('05b4bed0-image.png', (160, 1080, 1000, 1880), h))]
for k in ['v07', 'v12b', 'v13b', 'v14ab', 'v14b', 'v14c']:
    tiles.append((k, crop(P[k], b, s)))
row(tiles[:4], 'sheet_buttocks_A.png'); row(tiles[4:], 'sheet_buttocks_B.png')
# 3 folds
b = (640, 1180, 1030, 1275); s = 2.0; h = int((b[3] - b[1]) * s)
tiles = [('OG 05b4 folds (x300-1000,y1280-1560)', ogcrop('05b4bed0-image.png', (300, 1280, 1000, 1560), h))]
for k in ['v07', 'v12c', 'v14c', 'v12b', 'v14b']:
    tiles.append((k, crop(P[k], b, s)))
row(tiles[:2], 'sheet_folds_A.png'); row(tiles[2:4], 'sheet_folds_B.png'); row(tiles[4:], 'sheet_folds_C.png')
