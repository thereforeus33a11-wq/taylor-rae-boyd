"""crop.py: side-by-side zoomed crops. usage: crop.py OUT SCALE x0 y0 x1 y1 img1 [img2 ...] (grid every 5 px if --grid)"""
import sys
from PIL import Image, ImageDraw
args = sys.argv[1:]
grid = '--grid' in args
args = [a for a in args if a != '--grid']
out, S = args[0], int(args[1]); x0, y0, x1, y1 = map(int, args[2:6]); ims = args[6:]
w, h = (x1 - x0) * S, (y1 - y0) * S
sheet = Image.new('RGB', (len(ims) * (w + 6), h + 16), 'white')
d = ImageDraw.Draw(sheet)
for i, p in enumerate(ims):
    im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST)
    if grid:
        dd = ImageDraw.Draw(im)
        for gx in range((x0 // 5 + 1) * 5, x1, 5):
            dd.line([((gx - x0) * S, 0), ((gx - x0) * S, h)], fill=(0, 200, 255) if gx % 10 else (0, 90, 255))
        for gy in range((y0 // 5 + 1) * 5, y1, 5):
            dd.line([(0, (gy - y0) * S), (w, (gy - y0) * S)], fill=(0, 200, 255) if gy % 10 else (0, 90, 255))
    sheet.paste(im, (i * (w + 6), 16))
    d.text((i * (w + 6) + 2, 2), p.split('/')[-1][:40] + f' ({x0},{y0})', fill=(0, 0, 0))
sheet.save(out)
