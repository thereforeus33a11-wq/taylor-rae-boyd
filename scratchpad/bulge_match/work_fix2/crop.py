"""crop.py OUT x0 y0 x1 y1 scale lo hi tick IMG[:m] [IMG[:m] ...]   (':m' = mirror first; box in that frame)"""
import sys
import numpy as np
from PIL import Image, ImageDraw
out=sys.argv[1]; x0,y0,x1,y1,s=map(int,sys.argv[2:7]); lo,hi=float(sys.argv[7]),float(sys.argv[8]); tick=int(sys.argv[9])
tiles=[]
for p in sys.argv[10:]:
    m=p.endswith(':m'); p=p[:-2] if m else p
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    if m: a=a[:,::-1]
    t=np.clip((a[y0:y1,x0:x1]-lo)/(hi-lo)*255,0,255).astype(np.uint8)
    im=Image.fromarray(t).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
    d=ImageDraw.Draw(im)
    if tick:
        for y in range((y0//tick+1)*tick,y1,tick):
            yy=(y-y0)*s; d.line([(0,yy),(6,yy)],fill=(0,170,255),width=1); d.text((8,yy-6),str(y),fill=(0,170,255))
        for x in range((x0//tick+1)*tick,x1,tick):
            xx=(x-x0)*s; d.line([(xx,0),(xx,6)],fill=(255,170,0),width=1); d.text((xx+2,8),str(x),fill=(255,170,0))
    tiles.append(im)
W=sum(t.size[0] for t in tiles)+8*(len(tiles)-1); H=tiles[0].size[1]
o=Image.new('RGB',(W,H),(255,255,255)); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.size[0]+8
o.save(out); print(out,o.size)
