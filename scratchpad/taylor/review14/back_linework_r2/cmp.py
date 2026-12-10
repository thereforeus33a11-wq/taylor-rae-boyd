import sys
from PIL import Image, ImageDraw
# cmp.py kind x0 y0 x1 y1 scale out [step]  -> v14a | v14 side by side with grid
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]); out=sys.argv[7]; st=int(sys.argv[8]) if len(sys.argv)>8 else 10
files=sys.argv[9].split(',') if len(sys.argv)>9 else [f'{k}_v14a.png',f'{k}_v14.png']
ims=[]
for f in files:
    im=Image.open(B+f if not f.startswith('/') else f).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(im.width+40,im.height+20),'white'); P.paste(im,(40,20)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=40+(x-x0)*sc; d.line([(X,20),(X,23)],fill=(255,0,255),width=1); d.text((X+1,2),str(x) if x%(st*2)==0 else '',fill='black')
    for y in range((y0//st+1)*st,y1,st):
        Y=20+(y-y0)*sc; d.line([(36,Y),(40,Y)],fill=(255,0,255),width=1); d.text((2,Y-5),str(y) if y%(st*2)==0 else '',fill='black')
    d.text((44,4),f,fill='red')
    ims.append(P)
W=sum(i.width for i in ims)+10*(len(ims)-1); H=max(i.height for i in ims)
C=Image.new('RGB',(W,H),'white'); x=0
for i in ims: C.paste(i,(x,0)); x+=i.width+10
C.save(out)
