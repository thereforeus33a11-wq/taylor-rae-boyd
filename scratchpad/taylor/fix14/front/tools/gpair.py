import sys
from PIL import Image, ImageDraw
# gpair.py out x0 y0 x1 y1 scale step img1 img2 ... (side by side with a labelled grid every `step` px)
out = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6]); sc = float(sys.argv[6]); step = int(sys.argv[7]); srcs = sys.argv[8:]
ims = []
for s in srcs:
    im = Image.open(s).convert('RGB').crop((x0, y0, x1, y1)).resize((int((x1 - x0) * sc), int((y1 - y0) * sc)), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for gx in range((x0 // step + 1) * step, x1, step):
        X = int((gx - x0) * sc); d.line([(X, 0), (X, im.height)], fill=(0, 160, 255), width=1); d.text((X + 2, 2), str(gx), fill=(0, 90, 200))
    for gy in range((y0 // step + 1) * step, y1, step):
        Y = int((gy - y0) * sc); d.line([(0, Y), (im.width, Y)], fill=(0, 160, 255), width=1); d.text((2, Y + 2), str(gy), fill=(0, 90, 200))
    ims.append(im)
W = sum(i.width for i in ims) + 10 * (len(ims) - 1); H = ims[0].height + 16
P = Image.new('RGB', (W, H), 'white'); dd = ImageDraw.Draw(P); x = 0
for s, i in zip(srcs, ims):
    P.paste(i, (x, 16)); dd.text((x + 2, 2), s.split('/')[-1] + f' [{x0},{y0},{x1},{y1}]', fill='black'); x += i.width + 10
P.save(out)
