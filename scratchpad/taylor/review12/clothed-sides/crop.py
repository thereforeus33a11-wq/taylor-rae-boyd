import sys
from PIL import Image
src, x0,y0,x1,y1, scale, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
im = Image.open(src).crop((x0,y0,x1,y1))
im = im.resize((int((x1-x0)*scale), int((y1-y0)*scale)), Image.LANCZOS)
im.save(out)
print(out, im.size)
