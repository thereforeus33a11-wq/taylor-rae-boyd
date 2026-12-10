import sys, json
from PIL import Image, ImageOps, ImageDraw
import numpy as np
# usage: sheet.py out scale "x0,y0,x1,y1;..." img1 img2 ...   (M: prefix mirrors)
out=sys.argv[1]; s=int(sys.argv[2]); boxes=[tuple(map(int,b.split(','))) for b in sys.argv[3].split(';')]
ims=[]
for p in sys.argv[4:]:
    mir=p.startswith('M:'); p=p[2:] if mir else p
    im=Image.open(p).convert('RGB'); ims.append(ImageOps.mirror(im) if mir else im)
rows=[]
for (x0,y0,x1,y1) in boxes:
    tiles=[im.crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST) for im in ims]
    w=(x1-x0)*s; h=(y1-y0)*s
    r=Image.new('RGB',(len(tiles)*(w+4),h+14),(255,0,255))
    for i,t in enumerate(tiles): r.paste(t,(i*(w+4),14))
    ImageDraw.Draw(r).text((2,1),f'{x0},{y0},{x1},{y1}',fill=(0,0,0))
    rows.append(r)
W=max(r.size[0] for r in rows); Ht=sum(r.size[1]+4 for r in rows)
m=Image.new('RGB',(W,Ht),(255,0,255)); y=0
for r in rows: m.paste(r,(0,y)); y+=r.size[1]+4
m.save(out); print(m.size)
