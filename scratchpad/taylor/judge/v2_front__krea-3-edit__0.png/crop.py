import sys
from PIL import Image
src, out, x1,y1,x2,y2, s = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]), float(sys.argv[7])
im = Image.open(src).convert('RGB')
c = im.crop((x1,y1,x2,y2))
c = c.resize((int(c.width*s), int(c.height*s)), Image.LANCZOS)
c.save(out)
print(c.size)
