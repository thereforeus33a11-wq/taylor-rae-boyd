import sys
from PIL import Image
# usage: crop.py view x0 y0 x1 y1 scale out
v, x0,y0,x1,y1, s, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
im = Image.open(f"/home/user/kyoko-agent/taylor/v3/{v}.png").convert("RGB")
c = im.crop((x0,y0,x1,y1))
c = c.resize((int(c.width*s), int(c.height*s)), Image.LANCZOS)
c.save(out)
