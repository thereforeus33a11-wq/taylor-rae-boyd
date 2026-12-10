"""Zoom sheets of both jaw corners (now + six variants) at 1x, 2x and 4x -> zz_chk/corner_{R,L}_all_v2.png.
Optional: --pre DIR adds a before/after sheet of the right corner (pre-fix build in DIR) -> zz_chk/corner_R_prefix_vs_fix.png"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
P = json.load(open(D + 'work/params.json'))
cx, py = P['pivot']; M = P['top_margin']; dL = P['neck']['dL']; dR = P['neck']['dR']
ntL, ntR = P['neck']['top_L'], P['neck']['top_R']
V = [('now', 1.0), ('h08', 1.08), ('h16', 1.16), ('h21', 1.211), ('h32', 1.32), ('h44', 1.44), ('hog', 1.534)]
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
T = 240  # tile size

def centre(side, s):
    # scaled jaw corner (outer edge of the neck line's top) about the pivot
    if side == 'R':
        return cx + (dR + 4) * s, py + M - (py - (ntR - 4)) * s
    return cx - (dL + 2) * s, py + M - (py - ntL) * s

def tile(path, c, z):
    w = T // z
    x0 = int(round(c[0] - w / 2)); y0 = int(round(c[1] - w / 2))
    return Image.open(path).convert('RGB').crop((x0, y0, x0 + w, y0 + w)).resize((T, T), Image.NEAREST)

def sheet(side, out, cols):
    zs = [1, 2, 4]; gap = 8; lab = 26
    W = len(cols) * T + (len(cols) + 1) * gap + 40; H = len(zs) * (T + gap) + lab + gap
    S = Image.new('RGB', (W, H), (40, 0, 40)); d = ImageDraw.Draw(S)
    for j, (label, path, s) in enumerate(cols):
        x = 40 + gap + j * (T + gap)
        d.text((x + 4, 4), label, fill=(255, 255, 120), font=font)
        for i, z in enumerate(zs):
            S.paste(tile(path, centre(side, s), z), (x, lab + i * (T + gap)))
    for i, z in enumerate(zs):
        d.text((6, lab + i * (T + gap) + T // 2 - 8), '%dx' % z, fill=(255, 255, 120), font=font)
    S.save(out); print(out, S.size)

os.makedirs(D + 'zz_chk', exist_ok=True)
for side in ('R', 'L'):
    sheet(side, D + 'zz_chk/corner_%s_all_v2.png' % side, [(n, D + n + '.png', s) for n, s in V])
if '--pre' in sys.argv:
    pre = sys.argv[sys.argv.index('--pre') + 1].rstrip('/') + '/'
    cols = []
    for n, s in V[1:]:
        cols += [(n + ' before', pre + n + '.png', s), (n + ' after', D + n + '.png', s)]
    sheet('R', D + 'zz_chk/corner_R_prefix_vs_fix.png', cols)
