import sys
from PIL import Image, ImageDraw
import numpy as np
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
A=Image.open(S+'/fix14/herright/clothed_v14a.png').convert('RGB'); B=Image.open(S+'/fix14/herright/bare_v14a.png').convert('RGB')
a=np.asarray(A).astype(int); b=np.asarray(B).astype(int)
bg=np.array([202,202,203])
m=(np.abs(a-bg).sum(2)>25)|(np.abs(b-bg).sum(2)>25)
T=200; ST=180; sc=3
tiles=[]
for y0 in range(10,2410,ST):
    y1=min(y0+T,2420)
    cols=np.where(m[y0:y1].any(0))[0]
    if len(cols)==0: continue
    xa,xb=cols.min()-6,cols.max()+6
    x0=xa
    while True:
        x1=min(x0+T,xb) if xb-x0>T else xb
        if x1-x0<T: x0=max(xa,x1-T) if xb-xa>=T else x0
        tiles.append((x0,y0,x1,y1))
        if x1>=xb: break
        x0+=ST
def lab(im,x0,y0,x1,y1):
    im=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(im.width+30,im.height+14),'white'); P.paste(im,(30,14)); d=ImageDraw.Draw(P)
    for x in range((x0//20+1)*20,x1,20):
        X=30+(x-x0)*sc; d.line([(X,10),(X,14)],fill='red'); d.text((X+1,0),str(x),fill='black')
        for y in range(14,P.height,6): d.point((X,y),fill=(0,170,255))
    for y in range((y0//20+1)*20,y1,20):
        Y=14+(y-y0)*sc; d.text((0,Y-5),str(y),fill='black')
        for x in range(30,P.width,6): d.point((x,Y),fill=(0,170,255))
    return P
for i,(x0,y0,x1,y1) in enumerate(tiles):
    p=lab(A,x0,y0,x1,y1); q=lab(B,x0,y0,x1,y1)
    C=Image.new('RGB',(p.width*2+10,p.height),(255,0,255)); C.paste(p,(0,0)); C.paste(q,(p.width+10,0))
    C.save('t/%02d_%d_%d.png'%(i,x0,y0))
print(len(tiles)); print(tiles)
