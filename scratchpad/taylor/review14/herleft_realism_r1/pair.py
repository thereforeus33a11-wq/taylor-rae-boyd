import sys
from PIL import Image, ImageDraw
# pair.py out x0 y0 x1 y1 scale step [files...]
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]); st=int(sys.argv[7]); files=sys.argv[8:]
ims=[]
for f in files:
    im=Image.open(f).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.LANCZOS if sc<1 else Image.NEAREST)
    P=Image.new("RGB",(im.width+36,im.height+16),"white"); P.paste(im,(36,16)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=36+(x-x0)*sc; d.line([(X,16),(X,24)],fill=(255,0,255)); d.line([(X,P.height-6),(X,P.height)],fill=(255,0,255)); d.text((X+1,2),str(x),fill="black")
    for y in range((y0//st+1)*st,y1,st):
        Y=16+(y-y0)*sc; d.line([(30,Y),(42,Y)],fill=(255,0,255)); d.text((0,Y-5),str(y),fill="black")
    ims.append(P)
W=sum(i.width for i in ims)+10*(len(ims)-1); H=max(i.height for i in ims)
C=Image.new("RGB",(W,H),"white"); x=0
for i in ims: C.paste(i,(x,0)); x+=i.width+10
C.save(out)
