import sys
from PIL import Image, ImageDraw
# sbs.py out x0 y0 x1 y1 scale step img1 img2 ... (labels from filenames)
out=sys.argv[1]; x0,y0,x1,y1,sc,st=map(int,sys.argv[2:8]); srcs=sys.argv[8:]
tiles=[]
for s in srcs:
    im=Image.open(s).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new("RGB",(im.width+36,im.height+30),"white"); P.paste(im,(36,30)); d=ImageDraw.Draw(P)
    d.text((40,2),s.split('/')[-1],fill="red")
    for x in range((x0//st+1)*st,x1,st):
        X=36+(x-x0)*sc; d.line([(X,26),(X,30)],fill="black"); d.text((X+1,14),str(x),fill="black")
    for y in range((y0//st+1)*st,y1,st):
        Y=30+(y-y0)*sc; d.line([(30,Y),(36,Y)],fill="black"); d.text((2,Y-5),str(y),fill="black")
    tiles.append(P)
import os
if os.environ.get('VERT'):
    W=max(t.width for t in tiles); H=sum(t.height for t in tiles)+10*(len(tiles)-1)
    O=Image.new("RGB",(W,H),"white"); y=0
    for t in tiles: O.paste(t,(0,y)); y+=t.height+10
else:
    W=sum(t.width for t in tiles)+10*(len(tiles)-1); H=max(t.height for t in tiles)
    O=Image.new("RGB",(W,H),"white"); x=0
    for t in tiles: O.paste(t,(x,0)); x+=t.width+10
O.save(out)
