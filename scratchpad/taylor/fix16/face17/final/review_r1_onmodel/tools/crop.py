"""crop.py img x0 y0 x1 y1 scale out [grid]  -- nearest-neighbour zoom with optional 10px grid ticks"""
import sys
from PIL import Image, ImageDraw
p,x0,y0,x1,y1,s,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
grid = len(sys.argv)>8
im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST if s>=3 else Image.LANCZOS)
if grid:
    pad=28
    c=Image.new('RGB',(im.width+pad,im.height+pad),'white'); c.paste(im,(pad,pad)); d=ImageDraw.Draw(c)
    for x in range((x0//10+1)*10,x1,10):
        X=pad+(x-x0)*s; d.line([(X,pad-6 if x%50 else 0),(X,pad)],fill='black')
        if x%50==0: d.text((X+2,0),str(x),fill='red')
    for y in range((y0//10+1)*10,y1,10):
        Y=pad+(y-y0)*s; d.line([(pad-6 if y%50 else 0,Y),(pad,Y)],fill='black')
        if y%50==0: d.text((0,Y+2),str(y),fill='red')
    im=c
im.save(out); print(out, im.size)
