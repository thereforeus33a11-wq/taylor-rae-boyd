import sys, numpy as np
from PIL import Image, ImageDraw
# crops.py out x0 y0 x1 y1 scale img1 [img2 ...]  (label = basename) ; prefix "M:" mirrors horizontally
out=sys.argv[1]; x0,y0,x1,y1,sc=map(int,sys.argv[2:7]); srcs=sys.argv[7:]
tiles=[]
for s in srcs:
    mir=s.startswith('M:'); p=s[2:] if mir else s
    im=Image.open(p).convert('RGB')
    if mir: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    T=Image.new('RGB',(c.width,c.height+16),'white'); T.paste(c,(0,16)); ImageDraw.Draw(T).text((2,2),('M:' if mir else '')+p.split('/')[-2]+'/'+p.split('/')[-1],fill='black')
    tiles.append(T)
W=sum(t.width for t in tiles)+6*(len(tiles)-1); H=max(t.height for t in tiles)
P=Image.new('RGB',(W,H),(255,0,255)); x=0
for t in tiles: P.paste(t,(x,0)); x+=t.width+6
P.save(out)
