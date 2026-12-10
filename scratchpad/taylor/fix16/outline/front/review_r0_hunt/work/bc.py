# bc.py x0 y0 w h sc name : bare v16 | clothed v16 | |diff| map
import sys
from PIL import Image, ImageDraw
import numpy as np
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
OUT=SCR+'/fix16/outline/front/review_r0_hunt/tiles/'
x0,y0,w,h,sc=map(int,sys.argv[1:6]); nm=sys.argv[6]
L=lambda p: np.array(Image.open(p).convert('RGB'))
b=L(f'{SCR}/fix16/outline/front/bare_v16outline.png')[y0:y0+h,x0:x0+w]
c=L(f'{SCR}/fix16/outline/front/clothed_v16outline.png')[y0:y0+h,x0:x0+w]
b4=L(f'{SCR}/fix14/front/bare_v14.png')[y0:y0+h,x0:x0+w]; c4=L(f'{SCR}/fix14/front/clothed_v14.png')[y0:y0+h,x0:x0+w]
d=np.abs(b.astype(int)-c.astype(int)).max(2); d4=np.abs(b4.astype(int)-c4.astype(int)).max(2)
dm=np.zeros((h,w,3),np.uint8); dm[...,0]=np.clip(d*3,0,255); dm[...,1]=np.clip(d4*3,0,255)
def up(x): return Image.fromarray(x).resize((w*sc,h*sc),Image.NEAREST)
pad=6; lab=16
S=Image.new('RGB',(w*sc*3+2*pad,h*sc+lab),'white')
for i,p in enumerate([b,c,dm]): S.paste(up(p),(i*(w*sc+pad),lab))
D=ImageDraw.Draw(S)
D.text((3,1),f'bare v16 x{x0}-{x0+w} y{y0}-{y0+h}',fill='black'); D.text((w*sc+pad+3,1),'clothed v16',fill='black'); D.text((2*(w*sc+pad)+3,1),'red=b16-c16 diff, green=b14-c14 diff',fill='black')
for i in range(3):
    off=i*(w*sc+pad)
    for X in range((x0//10+1)*10,x0+w,10):
        xx=off+(X-x0)*sc; Ln=8 if X%50==0 else 4
        D.line([(xx,lab),(xx,lab+Ln)],fill=(0,150,0))
        if X%50==0: D.text((xx+2,lab+h*sc-12),str(X),fill=(0,110,0))
    for Y in range((y0//10+1)*10,y0+h,10):
        yy=lab+(Y-y0)*sc; Ln=8 if Y%50==0 else 4
        D.line([(off,yy),(off+Ln,yy)],fill=(0,150,0))
        if Y%50==0: D.text((off+10,yy-6),str(Y),fill=(0,110,0))
S.save(OUT+nm); print(OUT+nm,S.size)
