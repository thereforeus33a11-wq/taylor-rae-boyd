import sys, numpy as np
from PIL import Image, ImageDraw
# markcrop.py out x0 y0 x1 y1 scale maskidx before after   (marks mask pixels with a red frame in the 'after' tile)
out=sys.argv[1]; x0,y0,x1,y1,sc,mi=map(int,sys.argv[2:8]); a,b=sys.argv[8:10]
F=np.load(sys.argv[10])[mi]
tiles=[]
for p,mark in [(a,False),(b,False),(a,True)]:
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    if mark:
        d=ImageDraw.Draw(im)
        for y,x in zip(*np.nonzero(F[y0:y1,x0:x1])): d.rectangle([x*sc,y*sc,x*sc+sc-1,y*sc+sc-1],outline=(255,0,0))
    tiles.append(im)
W=sum(t.width for t in tiles)+6*2; P=Image.new('RGB',(W,tiles[0].height),(255,0,255)); x=0
for t in tiles: P.paste(t,(x,0)); x+=t.width+6
P.save(out)
