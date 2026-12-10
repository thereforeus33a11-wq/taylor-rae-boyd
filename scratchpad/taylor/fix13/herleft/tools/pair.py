# python pair.py out x0 y0 x1 y1 scale step img1 [img2 ...]  -> side by side zoom tiles with grid
import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]); st=int(sys.argv[7]); srcs=sys.argv[8:]
tiles=[]
for s in srcs:
    im=Image.open(s).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST if sc>=3 else Image.LANCZOS)
    P=Image.new("RGB",(im.width+34,im.height+14),"white"); P.paste(im,(34,14)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=34+(x-x0)*sc; d.line([(X,14),(X,20)],fill=(255,0,255),width=1); d.line([(X,P.height-6),(X,P.height)],fill=(255,0,255)); d.text((X+1,2),str(x),fill="black")
        for Y in range(14,P.height,6): P.putpixel((X,Y),(0,160,255) if x%50 else (255,0,255))
    for y in range((y0//st+1)*st,y1,st):
        Y=14+(y-y0)*sc; d.text((1,Y-5),str(y),fill="black")
        for X in range(34,P.width,6): P.putpixel((X,Y),(0,160,255) if y%50 else (255,0,255))
    tiles.append(P)
W=sum(t.width for t in tiles)+6*(len(tiles)-1); H=max(t.height for t in tiles)
C=Image.new("RGB",(W,H),(255,255,255)); x=0
for t in tiles: C.paste(t,(x,0)); x+=t.width+6
C.save(out)
