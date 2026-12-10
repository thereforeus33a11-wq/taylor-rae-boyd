"""r1grid.py OUT.png a.png b.png ... : stack images vertically (white gap)."""
import sys
from PIL import Image
ims = [Image.open(p).convert("RGB") for p in sys.argv[2:]]
W = max(i.width for i in ims); H = sum(i.height for i in ims) + 6 * (len(ims) - 1)
o = Image.new("RGB", (W, H), "white"); y = 0
for i in ims:
    o.paste(i, (0, y)); y += i.height + 6
o.save(sys.argv[1]); print(o.size)
