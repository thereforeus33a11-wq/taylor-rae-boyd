import sys
from PIL import Image, ImageDraw
# tile.py src out x0 y0 x1 y1 scale  -> ticks in margins only, no grid over pixels
src,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=int(sys.argv[7])
im=Image.open(src).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
M=34
P=Image.new("RGB",(im.width+M,im.height+M),"white"); P.paste(im,(M,M)); d=ImageDraw.Draw(P)
for x in range((x0//10+1)*10,x1,10):
    X=M+(x-x0)*sc; L=12 if x%50==0 else 5
    d.line([(X,M-L),(X,M)],fill=(255,0,0) if x%50==0 else (0,0,255))
    if x%50==0: d.text((X+2,2),str(x),fill="black")
for y in range((y0//10+1)*10,y1,10):
    Y=M+(y-y0)*sc; L=12 if y%50==0 else 5
    d.line([(M-L,Y),(M,Y)],fill=(255,0,0) if y%50==0 else (0,0,255))
    if y%50==0: d.text((1,Y+2),str(y),fill="black")
P.save(out)
