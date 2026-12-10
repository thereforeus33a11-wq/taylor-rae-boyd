"""Pixel proof for the closed-fly + soft-chest rig staging. python3 -I proof.py <scratchpad> -> fly_closed/rig/proof/"""
import sys, json, hashlib
import numpy as np
from PIL import Image
S = sys.argv[1]; N = f'{S}/fly_closed/rig'; P = f'{N}/proof'; O = f'{S}/rig_him'; LIVE = '/home/user/kyoko-agent/taylor/live'
L = lambda p, m='RGB': np.asarray(Image.open(p).convert(m))
sha = lambda a: hashlib.sha1(np.ascontiguousarray(a).tobytes()).hexdigest()
def bbox(m):
    ys, xs = np.nonzero(m); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if m.any() else None
pairs = {'body.png': (f'{O}/body/body.png', f'{N}/body/body.png'),
         'body_flat.png': (f'{O}/repair/body_flat.png', f'{N}/repair/body_flat.png'),
         'body.jpg (decoded)': (f'{O}/rig/body.jpg', f'{N}/rig/body.jpg'),
         'live body.jpg vs new (decoded)': (f'{LIVE}/rig/body.jpg', f'{N}/rig/body.jpg'),
         'icon-512.png': (f'{O}/icons/icon-512.png', f'{N}/icons/icon-512.png'),
         'icon-192.png': (f'{O}/icons/icon-192.png', f'{N}/icons/icon-192.png')}
for m in ['figure', 'skin', 'chest', 'column', 'column_rgb']:
    pairs[f'masks/{m}.png'] = (f'{O}/body/masks/{m}.png', f'{N}/body/masks/{m}.png')
CHEST = (656, 598, 1023, 847); FLY = (640, 1000, 1023, 1263)   # x0,y0,x1,y1 inclusive
CROPS = {'head+face+hair+ears (rows 0-597)': (0, 0, 1664, 598),
         'arms/gloves left of x 640': (0, 598, 640, 1400), 'arms/gloves right of x 1024': (1024, 598, 1664, 1400),
         'midriff + navel skull (y 848-999)': (600, 848, 1100, 1000),
         'legs/boots (y 1264 down)': (0, 1264, 1664, 2496)}
rep = {'files': {}, 'crops_identical': {}}
for k, (a, b) in pairs.items():
    A, B = L(a), L(b)
    if A.shape != B.shape:
        rep['files'][k] = dict(shape_old=A.shape, shape_new=B.shape); continue
    d = np.abs(A.astype(int) - B.astype(int)).max(2); m = d > 0
    r = dict(size=list(Image.open(b).size), mode=Image.open(b).mode, changed_px=int(m.sum()), box=bbox(m), max_level=int(d.max()))
    if k.startswith(('body', 'live', 'masks')):
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        inb = lambda q: (xx >= q[0]) & (xx <= q[2]) & (yy >= q[1]) & (yy <= q[3])
        r['changed_in_chest_box'] = int((m & inb(CHEST)).sum()); r['changed_in_fly_box'] = int((m & inb(FLY)).sum())
        r['changed_outside_both'] = int((m & ~inb(CHEST) & ~inb(FLY)).sum())
        r['box_chest_part'] = bbox(m & (yy < 900)); r['box_fly_part'] = bbox(m & (yy >= 900))
        for c, (x0, y0, x1, y1) in CROPS.items():
            rep['crops_identical'].setdefault(c, {})[k] = sha(A[y0:y1, x0:x1]) == sha(B[y0:y1, x0:x1])
    rep['files'][k] = r
    if k in ('body.png', 'body.jpg (decoded)', 'body_flat.png'):
        Image.fromarray((m * 255).astype(np.uint8)).save(f'{P}/diffmask_{k.split()[0].replace(".", "_")}.png')
FC = L(f'{S}/fly_closed/final/clothed_front.png'); nb = L(f'{N}/body/body.png')
rep['rig_body_png_equals_closed_fly_front'] = bool((nb == FC).all())
fig = L(f'{N}/body/masks/figure.png', 'L') > 127
nf = L(f'{N}/repair/body_flat.png').astype(int); nj = L(f'{N}/rig/body.jpg').astype(int)
of = L(f'{O}/repair/body_flat.png').astype(int); oj = L(f'{O}/rig/body.jpg').astype(int)
for nm, (x0, y0, x1, y1) in (('chest', (660, 618, 1014, 834)), ('fly', (657, 1010, 1007, 1251))):
    box = (slice(y0, y1), slice(x0, x1))
    rep[f'jpeg_noise_{nm}_box_mean_abs'] = dict(new=round(float(np.abs(nj[box] - nf[box]).mean()), 3), old=round(float(np.abs(oj[box] - of[box]).mean()), 3))
im = Image.open(f'{N}/rig/body.jpg')
rep['body_jpg_format'] = dict(format=im.format, size=list(im.size), mode=im.mode, progressive=bool(im.info.get('progressive', 0)),
                             subsampling_444=bool(getattr(im, 'layers', 3) == 3 and all(s == (1, 1) for s in [c[1:3] for c in im.layer])) if hasattr(im, 'layer') else None)
json.dump(rep, open(f'{P}/proof.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
