import numpy as np, json
from PIL import Image, ImageDraw, ImageFont
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
P=json.load(open(B+'tall5/work/build_params.json'))
C=Image.open(B+'tall5/work/cand_C_raw.png').convert('RGB')
clean=Image.new('RGB',C.size); clean.paste(C)
clean.save(B+'tall5/cand_C.png',optimize=True)
T=Image.open(B+'test/T0.png').convert('RGB')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',72)
skull=P['skull']; h=P['head']; DX=P['DX']
soleT=2436.5; soleC=2844.0
def ticks(d,x,top,head,n,scale=1.0,y0=0):
    for i in range(n+1):
        y=y0+(top+i*head)*scale
        d.line([(x,y),(x+40*scale,y)],fill=(90,200,255),width=max(2,int(3*scale)))
    d.line([(x+20*scale,y0+top*scale),(x+20*scale,y0+(top+n*head)*scale)],fill=(90,200,255),width=max(1,int(2*scale)))
# same head (same pixel scale)
LB=110
W=T.width+C.width+40; H=max(T.height,C.height)+LB
im=Image.new('RGB',(W,H),(12,12,12)); im.paste(T,(0,LB)); im.paste(C,(T.width+40,LB))
d=ImageDraw.Draw(im)
d.text((20,15),'T0',font=F,fill=(255,255,255)); d.text((T.width+60,15),'8 heads',font=F,fill=(255,255,255))
ticks(d,1520,skull,h,6,1,LB); d.line([(1520,LB+soleT),(1560,LB+soleT)],fill=(255,170,60),width=3); ticks(d,T.width+40+1820,skull,h,8,1,LB)
im.save(B+'tall5/compare_same_head.jpg',quality=90)
# same height
target=1600.0
sT=target/(soleT-skull); sC=target/(soleC-skull)
t2=T.resize((round(T.width*sT),round(T.height*sT)),Image.LANCZOS)
c2=C.resize((round(C.width*sC),round(C.height*sC)),Image.LANCZOS)
F2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',56)
LB=90; top=60
yT=LB+top-skull*sT; yC=LB+top-skull*sC
W=t2.width+c2.width+40; H=int(max(yT+t2.height,yC+c2.height))+10
im=Image.new('RGB',(W,H),(12,12,12)); im.paste(t2,(0,int(round(yT)))); im.paste(c2,(t2.width+40,int(round(yC))))
d=ImageDraw.Draw(im)
d.rectangle([0,0,W,LB],fill=(12,12,12))
d.text((20,15),'T0',font=F2,fill=(255,255,255)); d.text((t2.width+60,15),'8 heads',font=F2,fill=(255,255,255))
ticks(d,1540*sT,skull,h,6,sT,yT); d.line([(1540*sT,yT+soleT*sT),(1580*sT,yT+soleT*sT)],fill=(255,170,60),width=3); ticks(d,t2.width+40+1830*sC,skull,h,8,sC,yC)
im.save(B+'tall5/compare_same_height.jpg',quality=92)
print(im.size)
