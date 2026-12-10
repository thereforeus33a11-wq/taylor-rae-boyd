import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/head_sweep/'
O = D + 'zz_fid3/'
P = json.load(open(D + 'work/params.json'))
cx, py = P['pivot']; M = P['top_margin']; dL = P['neck']['dL']; dR = P['neck']['dR']
ntL, ntR = P['neck']['top_L'], P['neck']['top_R']
V = [('now', 1.0), ('h08', 1.08), ('h16', 1.16), ('h21', 1.211), ('h32', 1.32), ('h44', 1.44), ('hog', 1.534)]
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
IM = {n: Image.open(D + n + '.png').convert('RGB') for n, _ in V}
PRE = {n: Image.open(D + 'work/pre_notchfix/' + n + '.png').convert('RGB') for n, _ in V}

def cR(s): return cx + (dR + 4) * s, py + M - (py - (ntR - 4)) * s
def cL(s): return cx - (dL + 2) * s, py + M - (py - ntL) * s

def crop(im, c, w, h, z):
    x0 = int(round(c[0] - w / 2)); y0 = int(round(c[1] - h / 2))
    return im.crop((x0, y0, x0 + w, y0 + h)).resize((w * z, h * z), Image.NEAREST)

def sheet(cols, zs, w, h, out, centre):
    gap = 6; lab = 20
    colw = [w * max(zs)] * len(cols)
    W = sum(colw) + gap * (len(cols) + 1) + 30
    H = lab + sum(h * z + gap for z in zs)
    S = Image.new('RGB', (W, H), (60, 0, 60)); d = ImageDraw.Draw(S)
    x = 30 + gap
    for (label, im, s) in cols:
        d.text((x + 2, 3), label, fill=(255, 255, 120), font=font)
        y = lab
        for z in zs:
            S.paste(crop(im, centre(s), w, h, z), (x, y)); y += h * z + gap
        x += w * max(zs) + gap
    y = lab
    for z in zs:
        d.text((3, y + 4), '%dx' % z, fill=(255, 255, 120), font=font); y += h * z + gap
    S.save(O + out); print(out, S.size)

A = [('now', IM['now'], 1.0)] + [(n, IM[n], s) for n, s in V[1:4]]
B = [('now', IM['now'], 1.0)] + [(n, IM[n], s) for n, s in V[4:]]
for side, cf in (('R', cR), ('L', cL)):
    sheet(A, [1, 2, 3, 4], 72, 72, 'corner%s_A.png' % side, cf)
    sheet(B, [1, 2, 3, 4], 72, 72, 'corner%s_B.png' % side, cf)
# neck / choker / lock overview: 1x all, then 2x/3x/4x per variant
box = (770, 570, 1100, 790)  # x0,y0,x1,y1
w, h = box[2] - box[0], box[3] - box[1]
S = Image.new('RGB', (4 * (w + 6) + 6, 2 * (h + 26) + 6), (60, 0, 60)); d = ImageDraw.Draw(S)
for i, (n, s) in enumerate(V):
    x = 6 + (i % 4) * (w + 6); y = 20 + (i // 4) * (h + 26)
    d.text((x, y - 17), n, fill=(255, 255, 120), font=font)
    S.paste(IM[n].crop(box), (x, y))
S.save(O + 'neck_1x_all.png'); print('neck_1x_all', S.size)
for n, s in V:
    im = IM[n].crop(box)
    im.resize((w * 2, h * 2), Image.NEAREST).save(O + 'neck_2x_%s.png' % n)
    # 3x and 4x split into left half / right half for legibility
    for z in (3, 4):
        for k, (a, b) in enumerate(((0, w // 2 + 20), (w // 2 - 20, w))):
            im.crop((a, 0, b, h)).resize(((b - a) * z, h * z), Image.NEAREST).save(O + 'neck_%dx_%s_%s.png' % (z, n, 'LR'[k]))
# before / after right corner (2x, 4x)
cols = []
for n, s in V[4:]:
    cols += [(n + ' pre', PRE[n], s), (n + ' fix', IM[n], s)]
sheet(cols, [2, 4], 64, 64, 'cornerR_prefix_vs_fix_h32up.png', cR)
cols = []
for n, s in V[1:4]:
    cols += [(n + ' pre', PRE[n], s), (n + ' fix', IM[n], s)]
sheet(cols, [2, 4], 64, 64, 'cornerR_prefix_vs_fix_h08_h21.png', cR)
