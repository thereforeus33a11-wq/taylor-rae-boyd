import sys
import numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
t,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=int(sys.argv[7]); st=int(sys.argv[8]) if len(sys.argv)>8 else 10
def panel(p):
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(im.width+36,im.height+16),'white'); P.paste(im,(36,16)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=36+(x-x0)*sc; d.line([(X,10),(X,16)],fill=(255,0,255)); d.text((X+1,0),str(x),fill='black')
        d.point([(X,yy) for yy in range(16,P.height,4)],fill=(0,160,255))
    for y in range((y0//st+1)*st,y1,st):
        Y=16+(y-y0)*sc; d.text((1,Y-5),str(y),fill='black')
        d.point([(xx,Y) for xx in range(36,P.width,4)],fill=(0,160,255))
    return P
a=panel(f'{S}/fix14/front/{t}_v14.png'); b=panel(f'{S}/fix16/chest/A/{t}_v16chest.png')
W=Image.new('RGB',(a.width*2+10,a.height),'gray'); W.paste(a,(0,0)); W.paste(b,(a.width+10,0)); W.save(out)
