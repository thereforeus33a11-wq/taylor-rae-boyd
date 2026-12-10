"""compare.py BASE COMPOSITE OUT x0 y0 x1 y1 scale [REF ...] : side by side base | composite (| refs) crops, nearest."""
import sys
from PIL import Image, ImageDraw
a = sys.argv
base, comp, out = a[1], a[2], a[3]
x0, y0, x1, y1 = map(int, a[4:8]); s = int(a[8])
refs = a[9:]
ims = [Image.open(p).convert('RGB') for p in [base, comp] + refs]
w, h = (x1 - x0) * s, (y1 - y0) * s
sheet = Image.new('RGB', (len(ims) * (w + 6), h + 16), 'white')
d = ImageDraw.Draw(sheet)
names = ['v14', 'v16defs'] + [r.split('/')[-1][:24] for r in refs]
for i, im in enumerate(ims):
    c = im.crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST)
    sheet.paste(c, (i * (w + 6), 16))
    d.text((i * (w + 6) + 2, 2), names[i], fill=(200, 0, 0))
sheet.save(out)
