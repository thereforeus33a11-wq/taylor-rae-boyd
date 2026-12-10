"""ruler.py out.png scale x0 y0 x1 y1 img1 [img2 ...]
Crops the same box from each image, scales (lanczos), places side by side with a y ruler
(tick every 10 px, label every 20 px) and an x ruler on top. Optional env HL='y1,y2' draws cyan lines."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
a = sys.argv
out = a[1]; s = float(a[2]); x0, y0, x1, y1 = map(int, a[3:7]); ims = a[7:]
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
except Exception:
    font = ImageFont.load_default()
w = int((x1 - x0) * s); h = int((y1 - y0) * s)
L = 50; T = 20
W = L + len(ims) * (w + 6); H = T + h
canvas = Image.new('RGB', (W, H), (255, 255, 255))
d = ImageDraw.Draw(canvas)
hl = [float(v) for v in os.environ.get('HL', '').split(',') if v]
for i, p in enumerate(ims):
    im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1))
    im = im.resize((w, h), Image.LANCZOS if s < 4 else Image.NEAREST)
    ox = L + i * (w + 6)
    canvas.paste(im, (ox, T))
    for yy in hl:
        py = T + (yy - y0 + 0.5) * s
        d.line([(ox, py), (ox + w, py)], fill=(0, 255, 255), width=1)
    # x ruler
    for xx in range((x0 // 10) * 10, x1, 10):
        if xx < x0: continue
        px = ox + (xx - x0 + 0.5) * s
        d.line([(px, T - (8 if xx % 50 == 0 else 4)), (px, T)], fill=(0, 0, 0))
        if xx % 50 == 0 and (x1-x0)*s/ max(1,(x1-x0)/50) > 40:
            d.text((px + 2, 0), str(xx), fill=(0, 0, 0), font=font)
for yy in range((y0 // 10) * 10, y1, 10):
    if yy < y0: continue
    py = T + (yy - y0 + 0.5) * s
    d.line([(L - (10 if yy % 20 == 0 else 5), py), (L, py)], fill=(0, 0, 0))
    if yy % 20 == 0:
        d.text((2, py - 7), str(yy), fill=(200, 0, 0), font=font)
canvas.save(out)
print(out, canvas.size)
