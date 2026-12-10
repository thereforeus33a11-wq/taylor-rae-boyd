import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
# sbs.py kind out x0 y0 x1 y1 scale step
kind,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=int(sys.argv[7]); st=int(sys.argv[8])
srcs=[S+'/fix14/front/%s_v14.png'%kind, S+'/fix16/front/B/%s_v16face.png'%kind]
if len(sys.argv)>9: srcs=sys.argv[9:]
panels=[]
for s in srcs:
    im=Image.open(s).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new("RGB",(im.width+40,im.height+20),"white"); P.paste(im,(40,20)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=40+(x-x0)*sc; d.line([(X,20),(X,P.height)],fill=(0,160,255) if x%50 else (255,0,255),width=1); d.text((X+1,2),str(x),fill="black")
    for y in range((y0//st+1)*st,y1,st):
        Y=20+(y-y0)*sc; d.line([(40,Y),(P.width,Y)],fill=(0,160,255) if y%50 else (255,0,255),width=1); d.text((2,Y-5),str(y),fill="black")
    panels.append(P)
W=sum(p.width for p in panels)+10*(len(panels)-1); H=max(p.height for p in panels)
O=Image.new("RGB",(W,H),"white"); x=0
for p in panels: O.paste(p,(x,0)); x+=p.width+10
O.save(out)
