"""python sheet.py out.png tile cols box(x0,y0,x1,y1 in 800-crop coords or 'full') files...
Each file is resized to 800x800 (crop space), cropped to box, scaled to tile width. Labelled with index + name."""
import sys
from PIL import Image, ImageDraw
out, tile, cols, box = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
files = sys.argv[5:]
box = (0, 0, 800, 800) if box == "full" else tuple(map(int, box.split(",")))
bw, bh = box[2] - box[0], box[3] - box[1]
th = int(tile * bh / bw)
rows = (len(files) + cols - 1) // cols
P = Image.new("RGB", (cols * tile, rows * (th + 18)), "white")
d = ImageDraw.Draw(P)
for i, f in enumerate(files):
    im = Image.open(f).convert("RGB")
    if im.size != (800, 800):
        im = im.resize((800, 800), Image.LANCZOS)
    im = im.crop(box).resize((tile, th), Image.LANCZOS)
    x, y = (i % cols) * tile, (i // cols) * (th + 18)
    P.paste(im, (x, y + 18))
    d.text((x + 3, y + 3), f"{i}: {f.split('/')[-1][:60]}", fill="black")
P.save(out)
