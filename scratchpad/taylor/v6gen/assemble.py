"""python assemble.py out.png front herleft herright back  -> one turnaround sheet, figures scaled to equal hair-top-to-sole height and sole-aligned."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
out, paths = sys.argv[1], sys.argv[2:6]
labels = ['Front', 'Her left side', 'Her right side', 'Back']
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 44)
def measure(im):
    x = np.asarray(im).astype(int); bg = np.median(x[5:40, 5:40].reshape(-1, 3), 0)
    m = np.abs(x - bg).sum(2) > 45; rows = m.sum(1)
    top = int(np.where(rows > 150)[0][0]); sole = int(np.where(rows > 0)[0][-1])
    ys, xs = np.where(m); return top, sole, xs.min(), xs.max(), bg
H = 2300  # target hair-top-to-sole height in the sheet
pad_top, pad_bot, gap = 260, 70, 40
tiles = []
for p in paths:
    im = Image.open(p).convert('RGB'); top, sole, xl, xr, bg = measure(im)
    import cv2
    a = np.asarray(im).astype(np.float32); dist = np.abs(a - bg).sum(2)
    w = (dist < 30).astype(np.float32)
    small = (a.shape[1] // 8, a.shape[0] // 8)
    num = cv2.resize(cv2.GaussianBlur(cv2.resize(a * w[..., None], small, interpolation=cv2.INTER_AREA), (0, 0), 6), (a.shape[1], a.shape[0]))
    den = cv2.resize(cv2.GaussianBlur(cv2.resize(w, small, interpolation=cv2.INTER_AREA), (0, 0), 6), (a.shape[1], a.shape[0]))[..., None]
    bgmap = num / np.maximum(den, 1e-4)
    d2 = np.abs(a - bgmap).sum(2)
    alpha = np.clip((d2 - 9) / 18, 0, 1)[..., None]
    a = a * alpha + 202 * (1 - alpha)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    s = H / (sole - top)
    im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    top2, sole2, xl2, xr2 = top * s, sole * s, xl * s, xr * s
    cx = (xl2 + xr2) / 2; w = max(1100, int(xr2 - xl2) + 160)
    left = int(cx - w / 2)
    canvas = Image.new('RGB', (w, int(pad_top + H + pad_bot)), (202, 202, 202))
    canvas.paste(im2, (-left, int(pad_top - top2)))
    tiles.append(canvas)
Wt = sum(t.width for t in tiles) + gap * (len(tiles) + 1)
sheet = Image.new('RGB', (Wt, tiles[0].height + 120), (202, 202, 202)); d = ImageDraw.Draw(sheet); x = gap
for t, lab in zip(tiles, labels):
    sheet.paste(t, (x, 0)); tw = d.textlength(lab, font=f); d.text((x + (t.width - tw) / 2, tiles[0].height + 30), lab, fill=(40, 40, 40), font=f); x += t.width + gap
sheet.save(out); print(sheet.size)
