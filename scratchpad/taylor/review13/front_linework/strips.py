import sys
from PIL import Image, ImageDraw
# strips.py src out sc x0 x1 y0 y1 [x0 x1 y0 y1 ...]  -> side-by-side strips with y ticks
src,out=sys.argv[1],sys.argv[2]; sc=int(sys.argv[3]); v=list(map(int,sys.argv[4:]))
im=Image.open(src).convert("RGB")
specs=[v[i:i+4] for i in range(0,len(v),4)]
tiles=[]
for x0,x1,y0,y1 in specs:
    t=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    M=30
    P=Image.new("RGB",(t.width+M,t.height+M),"white"); P.paste(t,(M,M)); d=ImageDraw.Draw(P)
    for y in range((y0//10+1)*10,y1,10):
        Y=M+(y-y0)*sc; L=10 if y%50==0 else 4
        d.line([(M-L,Y),(M,Y)],fill=(255,0,0) if y%50==0 else (0,0,255))
        if y%50==0: d.text((0,Y+1),str(y),fill="black")
    for x in range((x0//10+1)*10,x1,10):
        X=M+(x-x0)*sc; L=10 if x%50==0 else 4
        d.line([(X,M-L),(X,M)],fill=(255,0,0) if x%50==0 else (0,0,255))
        if x%50==0: d.text((X+1,0),str(x),fill="black")
    tiles.append(P)
W=sum(t.width for t in tiles)+10*(len(tiles)-1); H=max(t.height for t in tiles)
O=Image.new("RGB",(W,H),(255,255,255)); x=0
for t in tiles: O.paste(t,(x,0)); x+=t.width+10
O.save(out)
