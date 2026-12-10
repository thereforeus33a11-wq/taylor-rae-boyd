import sys
from PIL import Image, ImageDraw
# pair.py out x0 y0 x1 y1 scale step [img1 img2 ...]
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]); st=int(sys.argv[7])
imgs=sys.argv[8:] or [S+'fix14/back/clothed_v14a.png',S+'fix14/back/bare_v14a.png']
def g(src):
    im=Image.open(src).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new("RGB",(im.width+34,im.height+14),"white"); P.paste(im,(34,14)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=34+(x-x0)*sc; d.line([(X,14),(X,18)],fill=(255,0,255),width=1); d.line([(X,P.height-4),(X,P.height)],fill=(255,0,255)); d.text((X+1,1),str(x),fill="black")
    for y in range((y0//st+1)*st,y1,st):
        Y=14+(y-y0)*sc; d.line([(34,Y),(40,Y)],fill=(255,0,255),width=1); d.line([(P.width-6,Y),(P.width,Y)],fill=(255,0,255)); d.text((1,Y-5),str(y),fill="black")
    return P
ps=[g(s) for s in imgs]
W=Image.new("RGB",(sum(p.width for p in ps)+6*(len(ps)-1),ps[0].height),(255,255,255))
x=0
for p in ps: W.paste(p,(x,0)); x+=p.width+6
W.save(out)
