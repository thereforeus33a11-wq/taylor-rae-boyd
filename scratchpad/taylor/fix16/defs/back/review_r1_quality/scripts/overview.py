import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=T+'/fix16/defs/back/review_r1_quality'
b=np.array(Image.open(f'{T}/fix14/back/bare_v14.png').convert('RGB')).astype(float)
c=Image.open(f'{T}/fix16/defs/back/bare_v16defs.png').convert('RGB')
ca=np.array(c).astype(float)
diff=np.any(b!=ca,-1)
G=b[...,1]/np.maximum(b[...,0],1); BG=b[...,2]/np.maximum(b[...,1],1)
L=0.299*b[...,0]+0.587*b[...,1]+0.114*b[...,2]
hair=diff&(G>0.78)&(BG<0.9)&(L>110); hair[925:]=False
x0,y0,x1,y1=740,820,960,1000; s=4
im=c.crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
d=ImageDraw.Draw(im)
ys,xs=np.nonzero(hair[y0:y1,x0:x1])
for y,x in zip(ys,xs): d.rectangle([x*s,y*s,x*s+s-1,y*s+s-1],outline=(0,255,0))
def box(bx,col,lab):
    X0,Y0,X1,Y1=bx; d.rectangle([(X0-x0)*s,(Y0-y0)*s,(X1-x0)*s,(Y1-y0)*s],outline=col,width=2); d.text(((X0-x0)*s+2,(Y0-y0)*s-12),lab,fill=col)
box((825,882,835,892),(0,255,0),'D1 hair px')
box((815,892,823,899),(0,255,0),'D1')
box((927,835,935,844),(0,255,0),'D1')
box((760,916,776,932),(255,0,255),'D2 accent L')
box((884,918,898,933),(255,0,255),'D2/D3 accent R')
box((886,927,891,932),(255,255,0),'D3')
box((770,926,786,960),(0,200,255),'D5 hook L')
box((872,926,888,960),(0,200,255),'D5 hook R')
im.save(f'{R}/00_defect_overview_lowback_4x.png'); print(im.size, 'hair px', hair.sum())
