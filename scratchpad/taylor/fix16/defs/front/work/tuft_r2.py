"""tuft_r2.py - OPTIONAL lead-decision proposal (DECISIONS E / O2), NOT part of the definition layer.

Five sparse, fine, wavy cream wisps continuing v14's pubic tuft down to 4-5 px above the cleft top
(cleft top y 1137.5): x 795-805, y 1092-1133.5. Spec E colours: cores #E4D0AA (228,208,170), edges
#C4A886 (196,168,134). They thin out by getting FEWER (ends at 1111, 1115, 1122, 1126, 1133), not by
fading: each wisp keeps full contrast to a short pointed tip. Growing down and in. guard=false (hair
is lighter than skin), so gate D does not apply to this layer; it is rendered on top of the round-2
definition composite and goes ABOVE the definition layer in the merge.

Writes fix16/defs/front/tuft_proposal/r2/: bare_tuft_r2_strokes.json, bare_tuft_r2_{layer,composite,...}.png,
c_tuft_r2_6x.png (v14 | defs | defs + tuft), lift report.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.abspath(os.path.join(HERE, '..'))
T = os.path.abspath(os.path.join(FRONT, '..', '..', '..'))
TOOLS = os.path.join(T, 'fix16', 'defs', 'tools')
OUT = os.path.join(FRONT, 'tuft_proposal', 'r2')
os.makedirs(OUT, exist_ok=True)
DEFS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FRONT, 'bare_v16defs.png')

CORE = [228, 208, 170]
EDGE = [196, 168, 134]
W = [
    [[800.2, 1092.0], [799.6, 1099.0], [800.4, 1106.0], [800.3, 1113.0], [799.7, 1120.0], [800.15, 1127.0], [800.0, 1133.5]],
    [[797.6, 1094.0], [797.1, 1101.0], [797.6, 1108.0], [798.5, 1115.0], [798.6, 1121.0], [799.0, 1126.0]],
    [[803.0, 1093.0], [803.5, 1100.0], [802.9, 1107.0], [802.1, 1113.0], [802.15, 1118.0], [801.9, 1122.0]],
    [[795.6, 1097.0], [796.1, 1103.0], [796.3, 1109.0], [797.1, 1115.0]],
    [[805.0, 1097.0], [804.4, 1102.5], [804.3, 1107.5], [803.8, 1111.0]],
]
items = []
for i, P in enumerate(W, 1):
    n = 12
    wc = [0.35, 0.85] + [1.15] * (n - 5) + [1.0, 0.6, 0.12]
    we = [0.5, 1.3] + [1.8] * (n - 5) + [1.4, 0.8, 0.15]
    items.append(dict(type='line', name=f'tuft_w{i}_edge', curve='spline', points=P, widths=we,
                      color=EDGE, opacity=0.36, blend='ink', guard=True, clip='skin'))
    items.append(dict(type='line', name=f'tuft_w{i}', curve='spline', points=P, widths=wc,
                      color=CORE, opacity=1.0, blend='ink', guard=False, clip='skin'))
js = os.path.join(OUT, 'bare_tuft_r2_strokes.json')
json.dump(dict(view='front_bare', note=__doc__, items=items), open(js, 'w'), indent=1)
pre = os.path.join(OUT, 'bare_tuft_r2')
subprocess.run(['python3', os.path.join(TOOLS, 'defline.py'), '--base', DEFS, '--strokes', js, '--out', pre,
                '--view', 'front', '--kind', 'bare', '--quiet'], check=True)
# lift report: per row, max lift and min (edge) change against the defs composite
a = np.array(Image.open(DEFS).convert('RGB')).astype(float)
b = np.array(Image.open(pre + '_composite.png').convert('RGB')).astype(float)
La = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
Lb = 0.299 * b[..., 0] + 0.587 * b[..., 1] + 0.114 * b[..., 2]
d = Lb - La
rep = []
for y in range(1092, 1138, 2):
    r = d[y, 790:811]
    xs = [790 + int(k) for k in np.nonzero(r > 5)[0]]
    rep.append(f'y {y}: max lift {r.max():5.1f}  min {r.min():5.1f}  lifted cols (>5) {xs}')
v14 = np.array(Image.open(os.path.join(T, 'fix14', 'front', 'bare_v14.png')).convert('RGB')).astype(float)
Lv = 0.299 * v14[..., 0] + 0.587 * v14[..., 1] + 0.114 * v14[..., 2]
bg = np.median(Lv[1085:1105, 775:785])
rep.append('v14 lowest tuft strands lift (y 1090-1104, x 795-806, vs skin %.0f): max %s' %
           (bg, [round(float(Lv[y, 795:807].max() - bg), 1) for y in range(1090, 1105, 2)]))
open(os.path.join(OUT, 'lift_report.txt'), 'w').write('\n'.join(rep) + '\n')
print('\n'.join(rep))
# sheet
S = 6
box = (775, 1075, 826, 1150)
ims = [('v14', os.path.join(T, 'fix14', 'front', 'bare_v14.png')), ('defs r2', DEFS), ('defs r2 + tuft r2', pre + '_composite.png')]
w, h = (box[2] - box[0]) * S, (box[3] - box[1]) * S
sh = Image.new('RGB', (3 * (w + 6), h + 16), 'white')
dr = ImageDraw.Draw(sh)
for i, (lab, p) in enumerate(ims):
    sh.paste(Image.open(p).convert('RGB').crop(box).resize((w, h), Image.NEAREST), (i * (w + 6), 16))
    dr.text((i * (w + 6) + 2, 2), f'{lab} {box} {S}x', fill=(0, 0, 0))
sh.save(os.path.join(OUT, 'c_tuft_r2_6x.png'))
S = 2
box = (720, 1040, 880, 1190)
w, h = (box[2] - box[0]) * S, (box[3] - box[1]) * S
sh = Image.new('RGB', (3 * (w + 6), h + 16), 'white')
dr = ImageDraw.Draw(sh)
for i, (lab, p) in enumerate(ims):
    sh.paste(Image.open(p).convert('RGB').crop(box).resize((w, h), Image.LANCZOS if S < 2 else Image.NEAREST), (i * (w + 6), 16))
    dr.text((i * (w + 6) + 2, 2), f'{lab} {box} {S}x', fill=(0, 0, 0))
sh.save(os.path.join(OUT, 'c_tuft_r2_2x.png'))
print('written', OUT)
