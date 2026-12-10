import sys
from PIL import Image, ImageDraw
H='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/'
F={'c':H+'clothed_v14.png','b':H+'bare_v14.png','pc':H+'w/pre_c.png','pb':H+'w/pre_b.png'}
# usage: sheet.py out x0 y0 x1 y1 scale step keys...
out=sys.argv[1]; x0,y0,x1,y1,sc,st=map(int,sys.argv[2:8]); keys=sys.argv[8:]
panels=[]
for k in keys:
    src=F.get(k,k)
    im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(im.width+34,im.height+16),'white'); P.paste(im,(34,16)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=34+(x-x0)*sc; d.line([(X,16),(X,22)],fill=(255,0,255)); d.line([(X,P.height-6),(X,P.height)],fill=(255,0,255)); d.text((X+1,3),str(x),fill='black')
    for y in range((y0//st+1)*st,y1,st):
        Y=16+(y-y0)*sc; d.line([(34,Y),(40,Y)],fill=(255,0,255)); d.line([(P.width-6,Y),(P.width,Y)],fill=(255,0,255)); d.text((1,Y-5),str(y),fill='black')
    d.text((40,3),k,fill='red')
    panels.append(P)
W=sum(p.width for p in panels)+6*(len(panels)-1); Hh=max(p.height for p in panels)
S=Image.new('RGB',(W,Hh),(255,255,255)); x=0
for p in panels: S.paste(p,(x,0)); x+=p.width+6
S.save(out)
