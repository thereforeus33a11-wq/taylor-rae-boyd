"""Fix round 2: deliver the front definition layers and build sheet_front.png.

1. archive the r1 deliverables to front/archive_r1/ (once)
2. copy work/r2/strokes/{bare,clothed}_strokes.json to front/
3. render + gate (work/render.sh -> front/out/)
4. copy to the delivery names, re-gate the delivered files (required checks; --core-check run kept as
   info in {kind}_defs_gate_corecheck.json), plus a clothing check (no layer alpha on denim, shirt or
   on the denim pixels named in the r1 review)
5. sheet_front.png: v14 vs v16defs crops of every changed region at 2x (bare and clothed)

Deliverables (fix16/defs/front/):
  {bare,clothed}_defs_layer.png   RGBA definition layer (alpha_composite onto v14 = composite)
  {bare,clothed}_defs_mask.png    change mask (white = layer alpha > 0)
  {bare,clothed}_v16defs.png      composite (v14 + layer)
  {bare,clothed}_strokes.json     vector source (written by build_strokes.py)
  sheet_front.png
"""
import json, os, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.abspath(os.path.join(HERE, '..'))
T = os.path.abspath(os.path.join(FRONT, '..', '..', '..'))
OUT = os.path.join(FRONT, 'out')
TOOLS = os.path.join(T, 'fix16', 'defs', 'tools')
ARCH = os.path.join(FRONT, 'archive_r1')

names = []
for k in ('bare', 'clothed'):
    names += [f'{k}_defs_layer.png', f'{k}_defs_mask.png', f'{k}_v16defs.png', f'{k}_strokes.json',
              f'{k}_defs_gate.json']
names += ['sheet_front.png']
if not os.path.isdir(ARCH):
    os.makedirs(ARCH)
    for n in names:
        if os.path.exists(os.path.join(FRONT, n)):
            shutil.copyfile(os.path.join(FRONT, n), os.path.join(ARCH, n))
    for n in sorted(os.listdir(FRONT)):
        if n.endswith('.png') and '_gate_sheet_' in n:
            shutil.copyfile(os.path.join(FRONT, n), os.path.join(ARCH, n))
    print('archived r1 deliverables to', ARCH)

for k in ('bare', 'clothed'):
    shutil.copyfile(os.path.join(HERE, 'r2', 'strokes', f'{k}_strokes.json'), os.path.join(FRONT, f'{k}_strokes.json'))
subprocess.run(['bash', os.path.join(HERE, 'render.sh'), FRONT, OUT], check=False, capture_output=True)

# drop r1 gate sheets from the delivery folder (r1 copies are in archive_r1/); new ones are written below
for n in sorted(os.listdir(FRONT)):
    if '_defs_gate_sheet_' in n and n.endswith('.png'):
        os.remove(os.path.join(FRONT, n))

summary = {}
for k in ('bare', 'clothed'):
    p = os.path.join(OUT, f'front_{k}_defs')
    shutil.copyfile(p + '_layer.png', os.path.join(FRONT, f'{k}_defs_layer.png'))
    shutil.copyfile(p + '_change.png', os.path.join(FRONT, f'{k}_defs_mask.png'))
    shutil.copyfile(p + '_composite.png', os.path.join(FRONT, f'{k}_v16defs.png'))
    base = os.path.join(T, 'fix14', 'front', f'{k}_v14.png')
    common = ['python3', os.path.join(TOOLS, 'gate.py'), '--base', base,
              '--composite', os.path.join(FRONT, f'{k}_v16defs.png'),
              '--layer', os.path.join(FRONT, f'{k}_defs_layer.png'),
              '--ink', p + '_ink.png', '--change', os.path.join(FRONT, f'{k}_defs_mask.png'),
              '--view', 'front', '--kind', k,
              '--protect', os.path.join(FRONT, 'masks', 'protect_strand_L.png'),
              '--allow-ink', os.path.join(FRONT, 'masks', f'allow_{k}.png')]
    r = subprocess.run(common + ['--out', os.path.join(FRONT, f'{k}_defs_gate')], capture_output=True, text=True)
    open(os.path.join(FRONT, f'{k}_defs_gate.txt'), 'w').write(r.stdout)
    r2 = subprocess.run(common + ['--core-check', '--out', os.path.join(OUT, f'{k}_defs_gate_corecheck')],
                        capture_output=True, text=True)
    shutil.copyfile(os.path.join(OUT, f'{k}_defs_gate_corecheck.json'), os.path.join(FRONT, f'{k}_defs_gate_corecheck.json'))
    res = [l for l in r.stdout.splitlines() if 'RESULT' in l]
    print(k, 'gate (required checks):', res, '| with --core-check:', [l for l in r2.stdout.splitlines() if 'RESULT' in l])
    # clothing check (r1 review: brown V ink on the denim)
    lay = np.array(Image.open(os.path.join(FRONT, f'{k}_defs_layer.png')))
    A = lay[..., 3] > 0
    b = np.array(Image.open(base).convert('RGB')).astype(int)
    R, G, B = b[..., 0], b[..., 1], b[..., 2]
    L = 0.299 * R + 0.587 * G + 0.114 * B
    den_box = np.zeros(A.shape, bool)
    den_box[1010:1031, 890:916] = True
    den_box[1018:1031, 690:711] = True
    x1 = int((A & den_box & (B > R + 5)).sum())
    allow = np.array(Image.open(os.path.join(FRONT, 'masks', f'allow_{k}.png')).convert('L')) > 127
    denim = (B > R + 15) & (L > 60) & (L < 170)
    white = (np.minimum(np.minimum(R, G), B) > 215) & ((np.maximum(np.maximum(R, G), B) - np.minimum(np.minimum(R, G), B)) < 20)
    red = (R > 150) & (G < 90) & (B < 90)
    x2 = {n: int((A & m & ~allow).sum()) for n, m in (('denim', denim), ('white', white), ('red', red))}
    summary[k] = dict(gate=res, denim_boxes_alpha_px=x1, clothing_alpha_px=x2)
    print(k, 'clothing check: layer alpha on B>R+5 in the two waist boxes =', x1, '| on clothing colours =', x2)
json.dump(summary, open(os.path.join(FRONT, 'clothing_check.json'), 'w'), indent=1)

# sheet
m = np.zeros((2528, 1696), bool)
for k in ('bare', 'clothed'):
    m |= np.array(Image.open(os.path.join(FRONT, f'{k}_defs_mask.png')).convert('L')) > 0
lab, n = ndi.label(ndi.binary_dilation(m, iterations=14))
boxes = []
for sl in ndi.find_objects(lab):
    boxes.append([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop])
merged = True
while merged:
    merged = False
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a_, b_ = boxes[i], boxes[j]
            if a_[0] <= b_[2] + 10 and b_[0] <= a_[2] + 10 and a_[1] <= b_[3] + 10 and b_[1] <= a_[3] + 10:
                boxes[i] = [min(a_[0], b_[0]), min(a_[1], b_[1]), max(a_[2], b_[2]), max(a_[3], b_[3])]
                boxes.pop(j)
                merged = True
                break
        if merged:
            break
boxes.sort(key=lambda b: (b[1], b[0]))
ims = {}
for k in ('bare', 'clothed'):
    ims[k, 'v14'] = Image.open(os.path.join(T, 'fix14', 'front', f'{k}_v14.png')).convert('RGB')
    ims[k, 'v16'] = Image.open(os.path.join(FRONT, f'{k}_v16defs.png')).convert('RGB')
S = 2
cols = [('bare', 'v14'), ('bare', 'v16'), ('clothed', 'v14'), ('clothed', 'v16')]
rows = []
for b in boxes:
    w, h = (b[2] - b[0]) * S, (b[3] - b[1]) * S
    row = Image.new('RGB', (max(4 * (w + 8), 420), h + 34), 'white')
    d = ImageDraw.Draw(row)
    d.text((3, 2), f'box x{b[0]}-{b[2]} y{b[1]}-{b[3]}', fill=(0, 0, 160))
    for i, c in enumerate(cols):
        row.paste(ims[c].crop(tuple(b)).resize((w, h), Image.NEAREST), (i * (w + 8), 34))
        d.text((i * (w + 8) + 3, 18), f'{c[0]} {"v14" if c[1] == "v14" else "v16defs r2"}', fill=(180, 0, 0))
    rows.append(row)
W = max(r.width for r in rows)
H = sum(r.height + 10 for r in rows) + 30
sheet = Image.new('RGB', (W, H), (235, 235, 235))
d = ImageDraw.Draw(sheet)
d.text((6, 8), 'front definition layer (fix16/defs, fix round 2): v14 vs v16defs, every changed region, 2x nearest',
       fill=(0, 0, 0))
y = 30
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height + 10
sheet.save(os.path.join(FRONT, 'sheet_front.png'))
print('boxes', boxes)
print('sheet', os.path.join(FRONT, 'sheet_front.png'), sheet.size)
