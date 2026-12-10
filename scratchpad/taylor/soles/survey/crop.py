import sys
from PIL import Image, ImageDraw
# usage: crop.py src x0 y0 x1 y1 scale out [grid]
src,x0,y0,x1,y1,sc,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
grid=int(sys.argv[8]) if len(sys.argv)>8 else 0
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize(((x1-x0)*sc,(y1-y0)*sc),Image.LANCZOS if sc<1 else Image.NEAREST)
if grid:
    d=ImageDraw.Draw(im)
    for gx in range((x0//grid+1)*grid,x1,grid):
        X=(gx-x0)*sc; d.line([(X,0),(X,im.height)],fill=(0,255,255) if gx%(grid*5) else (255,0,255),width=1)
        d.text((X+2,2),str(gx),fill=(0,0,255))
    for gy in range((y0//grid+1)*grid,y1,grid):
        Y=(gy-y0)*sc; d.line([(0,Y),(im.width,Y)],fill=(0,255,255) if gy%(grid*5) else (255,0,255),width=1)
        d.text((2,Y+2),str(gy),fill=(0,0,255))
im.save(out)
