import sys
from PIL import Image, ImageDraw
# python grid.py src out x0 y0 x1 y1 scale [step]
src,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=int(sys.argv[7]); st=int(sys.argv[8]) if len(sys.argv)>8 else 10
im=Image.open(src).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
P=Image.new("RGB",(im.width+40,im.height+20),"white"); P.paste(im,(40,20)); d=ImageDraw.Draw(P)
for x in range((x0//st+1)*st,x1,st):
    X=40+(x-x0)*sc; d.line([(X,20),(X,P.height)],fill=(0,160,255) if x%50 else (255,0,255),width=1); d.text((X+1,2),str(x),fill="black")
for y in range((y0//st+1)*st,y1,st):
    Y=20+(y-y0)*sc; d.line([(40,Y),(P.width,Y)],fill=(0,160,255) if y%50 else (255,0,255),width=1); d.text((2,Y-5),str(y),fill="black")
P.save(out)
