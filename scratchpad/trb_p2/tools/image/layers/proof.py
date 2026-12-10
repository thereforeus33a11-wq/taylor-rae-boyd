"""Recomposite the saved 8-bit RGBA layers (bottom to top, normal alpha) and compare with the source.
Writes proof/recomposite.png, proof/diff_x16.png, proof/PROOF.json, proof/proof_sheet.jpg."""
import numpy as np, json, os
from PIL import Image, ImageDraw

import os, sys
A = os.environ.get('TAYLOR_LAYERS_WORK') or sys.exit('set TAYLOR_LAYERS_WORK to the layers work folder (src/clothed_front_v2.png, work/, layers/)')
man = json.load(open(A + '/layers/manifest.json'))
src = np.asarray(Image.open(A + '/src/clothed_front_v2.png').convert('RGB')).astype(np.float64)
H, W, _ = src.shape
comp = np.zeros((H, W, 3))
for l in man['layers']:
    a = np.asarray(Image.open(A + '/' + l['file'])).astype(np.float64)
    al = a[..., 3:4] / 255.0
    comp = comp * (1 - al) + a[..., :3] * al
out = np.clip(np.round(comp), 0, 255).astype(np.uint8)
os.makedirs(A + '/proof', exist_ok=True)
Image.fromarray(out).save(A + '/proof/recomposite.png')
d = np.abs(out.astype(int) - src.astype(int))
dm = d.max(2)
lab = np.load(A + '/work/labels.npy')
stats = dict(
    pixels=int(H * W),
    identical_px=int((dm == 0).sum()),
    identical_pct=round(100 * (dm == 0).mean(), 4),
    max_abs_diff=int(dm.max()),
    mean_abs_diff=round(float(d.mean()), 5),
    px_diff_gt1=int((dm > 1).sum()),
    px_diff_gt2=int((dm > 2).sum()),
    px_diff_gt5=int((dm > 5).sum()),
    px_diff_gt10=int((dm > 10).sum()),
    psnr_db=round(float(10 * np.log10(255 ** 2 / max(((out.astype(float) - src) ** 2).mean(), 1e-12))), 2),
)
ys, xs = np.nonzero(dm > 5)
stats['where_gt5'] = 'none' if len(ys) == 0 else f'x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}'
json.dump(stats, open(A + '/proof/PROOF.json', 'w'), indent=1)
print(json.dumps(stats, indent=1))
dv = np.clip(dm * 16, 0, 255).astype(np.uint8)
Image.fromarray(dv).save(A + '/proof/diff_x16.png')
# sheet: source | recomposite | diff x16, at 1/4 scale, plus a 1:1 head crop row
s = 4
def sm(a):
    return Image.fromarray(a).resize((W // s, H // s), Image.LANCZOS)
row = [sm(src.astype(np.uint8)), sm(out), Image.fromarray(dv).resize((W // s, H // s), Image.BOX)]
sheet = Image.new('RGB', (3 * (W // s) + 40, H // s + 330), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
labels = ['source (v2 clothed front copy)', 'recomposite of 22 layers', 'abs diff x16 (black = identical)']
for i, r in enumerate(row):
    sheet.paste(r, (10 + i * (W // s + 10), 24))
    dr.text((10 + i * (W // s + 10), 6), labels[i], fill=(0, 0, 0))
box = (760, 300, 1000, 600)
crops = [Image.fromarray(src.astype(np.uint8)).crop(box), Image.fromarray(out).crop(box), Image.fromarray(dv).crop(box)]
y0 = H // s + 30
for i, c in enumerate(crops):
    sheet.paste(c, (10 + i * (W // s + 10), y0))
dr.text((10, H // s + 12), f"1:1 crop x{box[0]}-{box[2]} y{box[1]}-{box[3]}.  identical {stats['identical_pct']}% of px, max diff {stats['max_abs_diff']}, mean {stats['mean_abs_diff']}, PSNR {stats['psnr_db']} dB.", fill=(0, 0, 0))
sheet.save(A + '/proof/proof_sheet.jpg', quality=90)
