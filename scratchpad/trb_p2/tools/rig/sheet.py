"""python3 sheet.py out.png cols cell box(x0,y0,x1,y1 in 1280 coords) img1 [img2 ...]  -> labelled review grid"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, cols, cell = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); box = tuple(int(v) for v in sys.argv[4].split(','))
paths = sys.argv[5:]; rows = (len(paths) + cols - 1) // cols
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', max(14, cell // 18))
except Exception: font = ImageFont.load_default()
sh = Image.new('RGB', (cols * cell, rows * (cell + cell // 12)), (40, 40, 40)); d = ImageDraw.Draw(sh)
for i, p in enumerate(paths):
    im = Image.open(p).convert('RGB')
    if im.size[0] != 1280: im = im.resize((1280, 1280), Image.LANCZOS)
    t = im.crop(box); t = t.resize((cell, round(cell * t.size[1] / t.size[0])), Image.LANCZOS)
    x, y = (i % cols) * cell, (i // cols) * (cell + cell // 12)
    sh.paste(t, (x, y + cell // 12)); d.text((x + 6, y + 2), os.path.basename(p)[:-4], fill=(255, 255, 120), font=font)
sh.save(out); print(out, sh.size)
