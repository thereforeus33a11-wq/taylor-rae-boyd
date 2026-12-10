#!/usr/bin/env python3
"""selftest.py - end-to-end test of defline.py + gate.py on a COPY of front bare_v14.

Usage:  python selftest.py

Runs (all in selftest/, nothing else is touched):
  1 positive   dummy strokes (spline, bezier, polyline, a brown crease line, a
               shade polygon, one stroke reaching into the chest box) -> defline
               -> gate: expect PASS
  2 blurred    the same ink coverage blurred (sigma 0.7 px) -> gate: expect FAIL (F1/F2)
  3 leak       one pixel changed outside the change mask -> gate: expect FAIL (A, C)
  4 protect    a stroke drawn into the head/neck mask with auto-protect off in
               defline -> gate (auto-protect on): expect FAIL (B)
  5 colour     a red stroke -> gate: expect FAIL (G)
and writes selftest/zoom4x_new_vs_v14.png: the new dummy thigh stroke next to
v14's own thigh line, both 4x nearest neighbour, plus base|composite 4x.
"""
import json
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import deflib as dl  # noqa: E402

ST = os.path.join(HERE, 'selftest')
BASE = os.path.join(ST, 'front_bare_v14_copy.png')
PY = sys.executable


def run(args):
    r = subprocess.run([PY] + args, cwd=HERE, capture_output=True, text=True)
    out = '\n'.join(l for l in (r.stdout + r.stderr).splitlines()
                    if 'Warning' not in l and 'off = np.where' not in l)
    return r.returncode, out


def write_json(path, obj):
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1)


def main():
    os.makedirs(ST, exist_ok=True)
    shutil.copyfile(dl.base_path('front', 'bare'), BASE)
    pos = dict(view='front_bare', items=[
        dict(type='line', name='dummy_thigh_curve', curve='spline',
             points=[[640, 1300], [652, 1360], [668, 1420], [690, 1470]], width=[0.15, 2.0, 0.15]),
        dict(type='line', name='dummy_shin_bezier', curve='bezier',
             points=[[928, 1880], [938, 1930], [941, 1990], [935, 2050]],
             width=dict(start=0.2, peak=1.6, end=0.1, taper_in=12, taper_out=30)),
        dict(type='line', name='dummy_crease_brown', curve='polyline',
             points=[[760, 1100], [770, 1125], [778, 1150]], color=[123, 85, 67], width=[0.15, 1.8, 0.15]),
        dict(type='shade', name='dummy_shade_thigh', polygon=[[930, 1300], [990, 1290], [1000, 1420], [945, 1440]],
             strength=0.4, feather=14),
        dict(type='line', name='dummy_into_chest_box', curve='polyline', points=[[700, 640], [705, 700]],
             width=[0.2, 2.0, 0.2]),
    ])
    write_json(os.path.join(ST, 'dummy_strokes.json'), pos)
    results = []

    # 1 positive
    rc, o = run(['defline.py', '--base', BASE, '--strokes', 'selftest/dummy_strokes.json', '--out', 'selftest/out/dummy'])
    print(o)
    rc, o = run(['gate.py', '--base', BASE, '--prefix', 'selftest/out/dummy'])
    print(o)
    results.append(('1 positive', 'PASS', 'PASS' if rc == 0 else 'FAIL'))

    # 2 blurred copy of the same ink coverage
    base = dl.load_rgb(BASE)
    ink = np.array(Image.open(os.path.join(ST, 'out', 'dummy_ink.png')))
    a = ink[..., 3].astype(np.float32) / 255
    ab = cv2.GaussianBlur(a, (0, 0), 0.7)
    col = np.array([24, 6, 4], float)
    lay = np.zeros(base.shape[:2] + (4,), np.uint8)
    A8 = np.rint(ab * 255).astype(np.uint8)
    on = A8 > 0
    lay[..., :3][on] = np.minimum(base[on], col).astype(np.uint8)
    lay[..., 3] = A8
    for m in dl.protect_masks(base.shape, 'front').values():
        lay[m] = 0
    comp = dl.composite_layer(base, lay)
    os.makedirs(os.path.join(ST, 'neg'), exist_ok=True)
    Image.fromarray(lay, 'RGBA').save(os.path.join(ST, 'neg', 'blur_layer.png'))
    inkb = np.zeros_like(lay)
    inkb[..., :3][on] = col.astype(np.uint8)
    inkb[..., 3] = lay[..., 3]
    Image.fromarray(inkb, 'RGBA').save(os.path.join(ST, 'neg', 'blur_ink.png'))
    Image.fromarray(comp).save(os.path.join(ST, 'neg', 'blur_composite.png'))
    dl.save_mask(os.path.join(ST, 'neg', 'blur_change.png'), lay[..., 3] > 0)
    rc, o = run(['gate.py', '--base', BASE, '--prefix', 'selftest/neg/blur', '--view', 'front', '--kind', 'bare'])
    print(o)
    results.append(('2 blurred sigma 0.7', 'FAIL (F1/F2)', ('PASS' if rc == 0 else 'FAIL') + ' ' +
                    ','.join(l.split()[1] for l in o.splitlines() if '[FAIL]' in l)))

    # 3 leak outside the change mask
    c = dl.load_rgb(os.path.join(ST, 'out', 'dummy_composite.png'))
    c[50, 50] = (0, 0, 0)
    Image.fromarray(c).save(os.path.join(ST, 'neg', 'leak_composite.png'))
    shutil.copyfile(os.path.join(ST, 'out', 'dummy_layer.png'), os.path.join(ST, 'neg', 'leak_layer.png'))
    shutil.copyfile(os.path.join(ST, 'out', 'dummy_ink.png'), os.path.join(ST, 'neg', 'leak_ink.png'))
    shutil.copyfile(os.path.join(ST, 'out', 'dummy_change.png'), os.path.join(ST, 'neg', 'leak_change.png'))
    rc, o = run(['gate.py', '--base', BASE, '--prefix', 'selftest/neg/leak', '--view', 'front', '--kind', 'bare'])
    print(o)
    results.append(('3 leak outside mask', 'FAIL (A,C)', ('PASS' if rc == 0 else 'FAIL') + ' ' +
                    ','.join(l.split()[1] for l in o.splitlines() if '[FAIL]' in l)))

    # 4 protect violation (defline told not to protect)
    neck = dict(view='front_bare', items=[dict(type='line', name='into_neck', curve='polyline',
                                               points=[[790, 440], [800, 520]], width=[0.2, 2.0, 0.2])])
    write_json(os.path.join(ST, 'neg', 'neck_strokes.json'), neck)
    run(['defline.py', '--base', BASE, '--strokes', 'selftest/neg/neck_strokes.json', '--out', 'selftest/neg/neck',
         '--no-auto-protect', '--quiet'])
    rc, o = run(['gate.py', '--base', BASE, '--prefix', 'selftest/neg/neck'])
    print(o)
    results.append(('4 into head/neck mask', 'FAIL (B)', ('PASS' if rc == 0 else 'FAIL') + ' ' +
                    ','.join(l.split()[1] for l in o.splitlines() if '[FAIL]' in l)))

    # 5 wrong colour
    red = dict(view='front_bare', items=[dict(pos['items'][0], name='red_line', color=[200, 40, 40])])
    write_json(os.path.join(ST, 'neg', 'red_strokes.json'), red)
    run(['defline.py', '--base', BASE, '--strokes', 'selftest/neg/red_strokes.json', '--out', 'selftest/neg/red', '--quiet'])
    rc, o = run(['gate.py', '--base', BASE, '--prefix', 'selftest/neg/red'])
    print(o)
    results.append(('5 red ink', 'FAIL (G)', ('PASS' if rc == 0 else 'FAIL') + ' ' +
                    ','.join(l.split()[1] for l in o.splitlines() if '[FAIL]' in l)))

    # zoom sheet: new stroke vs v14's own thigh line, 4x nearest
    comp = dl.load_rgb(os.path.join(ST, 'out', 'dummy_composite.png'))
    S = 4
    crops = [('v14 own thigh line (x700-760, y1270-1400)', base, (700, 1270, 760, 1400)),
             ('NEW dummy stroke, same scale (x625-685, y1295-1425)', comp, (625, 1295, 685, 1425)),
             ('base, same place', base, (625, 1295, 685, 1425)),
             ('v14 own knee line (x690-750, y1620-1750)', base, (690, 1620, 750, 1750)),
             ('NEW brown crease (x740-800, y1085-1215)', comp, (740, 1085, 800, 1215)),
             ('v14 own hip V crease (x650-710, y925-1055)', base, (650, 925, 710, 1055))]
    tiles = []
    for lab, img, (x0, y0, x1, y1) in crops:
        t = Image.fromarray(img[y0:y1, x0:x1]).resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST)
        f = Image.new('RGB', (t.width, t.height + 16), (30, 30, 30))
        f.paste(t, (0, 16))
        ImageDraw.Draw(f).text((3, 2), lab[:44], fill=(255, 255, 0))
        tiles.append(f)
    Wd = sum(t.width for t in tiles) + 6 * (len(tiles) - 1)
    sheet = Image.new('RGB', (Wd, max(t.height for t in tiles)), (20, 20, 20))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + 6
    sp = os.path.join(ST, 'zoom4x_new_vs_v14.png')
    sheet.save(sp)
    print('\nSELFTEST SUMMARY')
    ok_all = True
    for name, exp, got in results:
        good = got.startswith(exp.split()[0])
        ok_all &= good
        print(f'  {name:26s} expected {exp:14s} got {got:22s} {"ok" if good else "UNEXPECTED"}')
    print('zoom sheet:', sp)
    print('SELFTEST', 'OK' if ok_all else 'PROBLEM')
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    main()
