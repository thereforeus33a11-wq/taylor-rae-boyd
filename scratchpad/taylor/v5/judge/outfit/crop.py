import sys
from PIL import Image, ImageDraw, ImageFont
src, x0,y0,x1,y1, scale, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
grid = int(sys.argv[8]) if len(sys.argv)>8 else 0
im = Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im = im.resize((int((x1-x0)*scale), int((y1-y0)*scale)), Image.LANCZOS)
if grid:
    d = ImageDraw.Draw(im)
    for gx in range((x0//grid+1)*grid, x1, grid):
        X = (gx-x0)*scale
        d.line([(X,0),(X,im.height)], fill=(0,255,0), width=1)
        d.text((X+2,2), str(gx), fill=(0,120,0))
    for gy in range((y0//grid+1)*grid, y1, grid):
        Y = (gy-y0)*scale
        d.line([(0,Y),(im.width,Y)], fill=(0,255,0), width=1)
        d.text((2,Y+2), str(gy), fill=(0,120,0))
im.save(out)
