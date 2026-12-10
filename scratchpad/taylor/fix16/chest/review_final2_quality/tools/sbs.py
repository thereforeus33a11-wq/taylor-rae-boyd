import sys
from PIL import Image, ImageDraw
# sbs.py type out x0 y0 x1 y1 scale [step] [vertical]
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
t,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=int(sys.argv[7]); st=int(sys.argv[8]) if len(sys.argv)>8 else 0
vert=len(sys.argv)>9
srcs=[T+'fix14/front/%s_v14.png'%t, T+'fix16/chest/%s_v16chest.png'%t]
ims=[]
for s in srcs:
    im=Image.open(s).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    d=ImageDraw.Draw(im)
    if st:
        for x in range((x0//st+1)*st,x1,st):
            X=(x-x0)*sc; 
            for Y in range(0,im.height,6): d.point((X,Y),fill=(0,160,255))
        for y in range((y0//st+1)*st,y1,st):
            Y=(y-y0)*sc
            for X in range(0,im.width,6): d.point((X,Y),fill=(0,160,255))
    ims.append(im)
W,H=ims[0].size
if vert:
    P=Image.new('RGB',(W+40,2*H+50),'white'); 
    for i,im in enumerate(ims): P.paste(im,(40,20+i*(H+30)))
else:
    P=Image.new('RGB',(2*W+70,H+30),'white')
    for i,im in enumerate(ims): P.paste(im,(40+i*(W+30),20))
d=ImageDraw.Draw(P)
d.text((40,4),'v14 %s  x%d-%d y%d-%d  x%d'%(t,x0,x1,y0,y1,sc),fill='black')
if vert: d.text((40,H+30),'NEW',fill='red')
else: d.text((40+W+30,4),'NEW',fill='red')
if st:
    for y in range((y0//st+1)*st,y1,st):
        Y=20+(y-y0)*sc; d.text((2,Y-5),str(y),fill='black')
    for x in range((x0//st+1)*st,x1,st):
        X=40+(x-x0)*sc; d.text((X+1,P.height-10),str(x),fill='black')
P.save(out)
