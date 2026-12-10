import sys
from PIL import Image, ImageOps, ImageDraw
import numpy as np
# usage: cmp4.py out x0 y0 x1 y1 scale [imgs...]  (herright images are mirrored automatically if path contains herright and not 'nomir')
out=sys.argv[1]; x0,y0,x1,y1,s=map(int,sys.argv[2:7]); paths=sys.argv[7:]
ims=[]
for p in paths:
    mir=False
    if p.startswith('M:'): mir=True; p=p[2:]
    im=Image.open(p).convert('RGB')
    if mir: im=ImageOps.mirror(im)
    ims.append(im.crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST))
w=(x1-x0)*s; h=(y1-y0)*s
m=Image.new('RGB',(w*len(ims)+4*(len(ims)-1),h),(255,0,255))
for i,im in enumerate(ims): m.paste(im,(i*(w+4),0))
m.save(out)
