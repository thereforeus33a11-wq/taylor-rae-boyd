import sys
from PIL import Image, ImageDraw
# pair.py out x0 y0 x1 y1 scale step img1 img2 ...
out=sys.argv[1]; x0,y0,x1,y1,sc,st=map(int,sys.argv[2:8]); srcs=sys.argv[8:]
tiles=[]
for s in srcs:
    im=Image.open(s).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new("RGB",(im.width+40,im.height+20),"white"); P.paste(im,(40,20)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=40+(x-x0)*sc; d.line([(X,20),(X,P.height)],fill=(0,160,255) if x%50 else (255,0,255),width=1); d.text((X+1,2),str(x),fill="black")
    for y in range((y0//st+1)*st,y1,st):
        Y=20+(y-y0)*sc; d.line([(40,Y),(P.width,Y)],fill=(0,160,255) if y%50 else (255,0,255),width=1); d.text((2,Y-5),str(y),fill="black")
    tiles.append(P)
W=sum(t.width for t in tiles)+10*(len(tiles)-1); H=max(t.height for t in tiles)
O=Image.new("RGB",(W,H),(255,255,255)); x=0
for t in tiles: O.paste(t,(x,0)); x+=t.width+10
O.save(out)
