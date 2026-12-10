# z.py kind x0 y0 w h scale name  -> 3 panels: v14 | v16 | v16 with change-mask edge + diff
import sys
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
OUT=SCR+'/fix16/outline/front/review_r0_hunt/tiles/'
kind=sys.argv[1]; x0,y0,w,h,sc=map(int,sys.argv[2:7]); nm=sys.argv[7]
a=np.array(Image.open(f'{SCR}/fix14/front/{kind}_v14.png').convert('RGB'))
b=np.array(Image.open(f'{SCR}/fix16/outline/front/{kind}_v16outline.png').convert('RGB'))
ca=a[y0:y0+h,x0:x0+w]; cb=b[y0:y0+h,x0:x0+w]
d=np.abs(ca.astype(int)-cb.astype(int)).max(2)
# panel3: v16 with changed pixels tinted magenta where diff>0, intensity by diff
p3=cb.astype(float).copy()
t=np.clip(d/40,0,1)[...,None]*(d>0)[...,None]
p3=p3*(1-0.6*t)+np.array([255,0,255])*0.6*t
p3=p3.astype(np.uint8)
def up(x): return Image.fromarray(x).resize((w*sc,h*sc),Image.NEAREST)
pad=6; lab=16
S=Image.new('RGB',(w*sc*3+2*pad,h*sc+lab),'white')
for i,p in enumerate([ca,cb,p3]): S.paste(up(p),(i*(w*sc+pad),lab))
D=ImageDraw.Draw(S)
D.text((3,1),f'{kind} v14 x{x0}-{x0+w} y{y0}-{y0+h} ticks 10px',fill='black'); D.text((w*sc+pad+3,1),'v16',fill='black'); D.text((2*(w*sc+pad)+3,1),'v16 + diff (magenta)',fill='black')
for i in range(3):
    off=i*(w*sc+pad)
    for X in range((x0//10+1)*10,x0+w,10):
        xx=off+(X-x0)*sc; L=8 if X%50==0 else 4
        D.line([(xx,lab),(xx,lab+L)],fill=(0,150,0))
        if X%50==0: D.text((xx+2,lab+h*sc-12),str(X),fill=(0,110,0))
    for Y in range((y0//10+1)*10,y0+h,10):
        yy=lab+(Y-y0)*sc; L=8 if Y%50==0 else 4
        D.line([(off,yy),(off+L,yy)],fill=(0,150,0))
        if Y%50==0: D.text((off+10,yy-6),str(Y),fill=(0,110,0))
S.save(OUT+nm); print(OUT+nm, S.size)
