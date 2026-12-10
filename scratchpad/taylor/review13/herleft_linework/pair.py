import sys
from PIL import Image, ImageDraw
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herleft/'
A=Image.open(F+'clothed_v13.png').convert('RGB'); B=Image.open(F+'bare_v13.png').convert('RGB')
def tile(im,x0,y0,x1,y1,sc,st):
    t=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(t.width+34,t.height+14),'white'); P.paste(t,(34,14)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=34+(x-x0)*sc; d.line([(X,10),(X,14)],fill='black'); d.line([(X,14),(X,P.height)],fill=(0,170,255),width=1) if x%50==0 else None; d.text((X+1,0),str(x),fill='black')
    for y in range((y0//st+1)*st,y1,st):
        Y=14+(y-y0)*sc; d.line([(30,Y),(34,Y)],fill='black'); d.line([(34,Y),(P.width,Y)],fill=(0,170,255),width=1) if y%50==0 else None; d.text((0,Y-5),str(y),fill='black')
    return P
x0,y0,x1,y1,sc,st=map(int,sys.argv[2:8])
a=tile(A,x0,y0,x1,y1,sc,st); b=tile(B,x0,y0,x1,y1,sc,st)
P=Image.new('RGB',(a.width+b.width+10,a.height),'red'); P.paste(a,(0,0)); P.paste(b,(a.width+10,0)); P.save(sys.argv[1])
