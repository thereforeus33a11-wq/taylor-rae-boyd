"""Proof for the flat-chest rig plate. python3 -I proof.py <scratchpad>  -> chest_flat/rig/proof/"""
import sys, json, hashlib
import numpy as np
from PIL import Image, ImageDraw
S = sys.argv[1]; N = f'{S}/chest_flat/rig'; P = f'{N}/proof'; O = f'{S}/rig_him'
L = lambda p: np.asarray(Image.open(p).convert('RGB'))
sha = lambda a: hashlib.sha1(np.ascontiguousarray(a).tobytes()).hexdigest()
pairs = {'body.png': (f'{O}/body/body.png', f'{N}/body/body.png'),
         'body_flat.png': (f'{O}/repair/body_flat.png', f'{N}/repair/body_flat.png'),
         'body.jpg (decoded)': (f'{O}/rig/body.jpg', f'{N}/rig/body.jpg')}
CROPS = {  # x0, y0, x1, y1 in body pixels
    'head+face+hair+ears (rows 0-599)': (0, 0, 1664, 600),
    'face box (regions.face)': (700, 315, 1010, 506),
    'brow barbell (his left brow)': (900, 315, 940, 360),
    'septum ring': (815, 420, 870, 460),
    'vampire bites + lips': (790, 455, 895, 505),
    'ear hoops his right (image-left)': (700, 360, 760, 460),
    'ear hoops his left (image-right)': (920, 340, 1000, 460),
    'choker': (780, 500, 925, 562),
    'arm his right (image-left, below y 616)': (200, 616, 655, 1300),
    'arm his left (image-right, below y 616)': (1024, 616, 1470, 1300),
    'navel skull + midriff (y 848-1010)': (600, 848, 1100, 1010),
    'jeans/hips/legs/boots (y 848 down)': (0, 848, 1664, 2496),
    'background top-left': (0, 0, 520, 2496),
    'background right': (1100, 0, 1664, 2496),
}
rep = {'files': {}, 'crops': {}}
for k, (a, b) in pairs.items():
    A, B = L(a), L(b)
    d = np.abs(A.astype(int) - B.astype(int)).max(2); m = d > 0; ys, xs = np.nonzero(m)
    rep['files'][k] = dict(size_old=list(Image.open(a).size), size_new=list(Image.open(b).size), mode_new=Image.open(b).mode,
                           changed_px=int(m.sum()), box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                           max_level=int(d.max()))
    Image.fromarray((m * 255).astype(np.uint8)).save(f'{P}/diffmask_{k.split()[0].replace(".", "_")}.png')
    for c, (x0, y0, x1, y1) in CROPS.items():
        rep['crops'].setdefault(c, {})[k] = sha(A[y0:y1, x0:x1]) == sha(B[y0:y1, x0:x1])
# rig body vs the reviewed flat front: chest pixels
C = L(f'{S}/venice_help/turnaround/final/clothed_front.png'); F = L(f'{S}/chest_flat/final/clothed_front.png')
ch = (C != F).any(2)
nb = L(f'{N}/body/body.png'); rep['rig_body_png_equals_flat_front_on_chest_change'] = bool((nb[ch] == F[ch]).all())
fig = np.asarray(Image.open(f'{N}/body/masks/figure.png')) > 127
inner = ch & fig
nf = L(f'{N}/repair/body_flat.png'); rep['body_flat_equals_flat_front_on_chest_figure_px'] = f'{int((nf[inner] == F[inner]).all(1).sum())}/{int(inner.sum())}'
nj = L(f'{N}/rig/body.jpg').astype(int); of = L(f'{O}/repair/body_flat.png').astype(int); oj = L(f'{O}/rig/body.jpg').astype(int)
box = (slice(618, 834), slice(660, 1014))
rep['jpeg_noise_chest_box_mean_abs'] = dict(new_jpg_vs_new_flat=round(float(np.abs(nj[box] - nf[box].astype(int)).mean()), 3),
                                            old_jpg_vs_old_flat=round(float(np.abs(oj[box] - of[box]).mean()), 3))
json.dump(rep, open(f'{P}/proof.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
# before/after crops
def panel(imgs, titles, box, scale, path):
    x0, y0, x1, y1 = box; w, h = int((x1 - x0) * scale), int((y1 - y0) * scale)
    Sh = Image.new('RGB', (len(imgs) * (w + 8), h + 22), (28, 28, 30)); d = ImageDraw.Draw(Sh)
    for i, (im, t) in enumerate(zip(imgs, titles)):
        Sh.paste(Image.fromarray(im[y0:y1, x0:x1]).resize((w, h), Image.LANCZOS), (i * (w + 8), 22)); d.text((i * (w + 8) + 6, 5), t, fill=(240, 240, 240))
    Sh.save(path)
oj8, nj8 = L(f'{O}/rig/body.jpg'), L(f'{N}/rig/body.jpg')
panel([oj8, nj8, F], ['before: rig_him/rig/body.jpg', 'after: chest_flat/rig/rig/body.jpg', 'reviewed front (chest_flat/final)'],
      (600, 540, 1080, 880), 1.0, f'{P}/chest_before_after_1x.png')
panel([oj8, nj8], ['before (body.jpg)', 'after (body.jpg)'], (0, 0, 1664, 2496), 0.3, f'{P}/full_before_after.png')
dm = np.asarray(Image.open(f'{P}/diffmask_body_jpg.png')); ov = nj8.copy(); ov[dm > 0] = (ov[dm > 0] * 0.4 + np.array([255, 0, 255]) * 0.6).astype(np.uint8)
im = Image.fromarray(ov); d = ImageDraw.Draw(im); b = rep['files']['body.jpg (decoded)']['box']; d.rectangle(b, outline=(0, 255, 255), width=3)
im.resize((832, 1248), Image.LANCZOS).save(f'{P}/diff_overlay_body_jpg.png')
print('ok')
