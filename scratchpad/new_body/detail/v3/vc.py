#!/usr/bin/env python3
"""view crop: vc.py img x0 y0 x1 y1 scale out [grid]"""
import sys
from PIL import Image, ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); x0,y0,x1,y1,s=map(int,sys.argv[2:7]); out=sys.argv[7]
g=int(sys.argv[8]) if len(sys.argv)>8 else 0
c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST if s>=4 else Image.LANCZOS)
if g:
    d=ImageDraw.Draw(c)
    for x in range((x0//g+1)*g,x1,g):
        d.line([((x-x0)*s,0),((x-x0)*s,c.height)],fill=(0,200,255),width=1); d.text(((x-x0)*s+2,2),str(x),fill=(0,255,255))
    for y in range((y0//g+1)*g,y1,g):
        d.line([(0,(y-y0)*s),(c.width,(y-y0)*s)],fill=(0,200,255),width=1); d.text((2,(y-y0)*s+2),str(y),fill=(0,255,255))
c.save(out)
