import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herleft'
OUT=H+'/review_r0_hunt/tiles'
os.makedirs(OUT,exist_ok=True)
TW,TH=240,260
Z=2
def load(k):
    a=np.array(Image.open(S+f'/fix14/herleft/{k}_v14.png').convert('RGB'))
    b=np.array(Image.open(H+f'/{k}_v16outline.png').convert('RGB'))
    m=np.array(Image.open(H+f'/{k}_outline_change_mask.png'))>0
    return a,b,m
def hp(b):
    f=b.astype(float)
    bl=ndi.gaussian_filter(f,(3,3,0))
    d=(f-bl)*4+128
    return np.clip(d,0,255).astype(np.uint8)
def tiles_for(k):
    a,b,m=load(k)
    nw=(np.abs(b.astype(int)-np.array([203,202,203])).sum(2)>25)
    edge=m ^ ndi.binary_erosion(m)
    hb=hp(b)
    hb[edge]=[255,0,255]
    out=[]
    for y0 in range(440,2420,TH-20):
        sl=nw[y0:y0+TH]
        xs=np.nonzero(sl.any(0))[0]
        if len(xs)==0: continue
        x0,x1=xs.min()-6,xs.max()+6
        n=int(np.ceil((x1-x0-20)/(TW-20)))
        if n<1:n=1
        starts=[x0+i*(TW-20) for i in range(n)]
        if n>1: starts[-1]=x1-TW
        for xs0 in starts:
            box=(xs0,y0,xs0+TW,y0+TH)
            panels=[Image.fromarray(arr[y0:y0+TH,xs0:xs0+TW]).resize((TW*Z,TH*Z),Image.NEAREST) for arr in (a,b,hb)]
            c=Image.new('RGB',(TW*Z*3+8,TH*Z+18),'white')
            for i,p in enumerate(panels): c.paste(p,(i*(TW*Z+4),18))
            d=ImageDraw.Draw(c)
            d.text((4,3),f'{k} x{xs0}-{xs0+TW} y{y0}-{y0+TH} | v14 | v16 | v16 highpass x4 + change-mask edge (magenta). 2x, tick every 20px',fill='black')
            # ticks
            for i in range(3):
                for t in range(0,TW,20):
                    xx=i*(TW*Z+4)+t*Z
                    d.line([(xx,18),(xx,24)],fill='red')
                for t in range(0,TH,20):
                    d.line([(i*(TW*Z+4),18+t*Z),(i*(TW*Z+4)+6,18+t*Z)],fill='red')
            fn=f'{OUT}/{k}_y{y0:04d}_x{xs0:04d}.png'
            c.save(fn); out.append(fn)
    return out
for k in ['bare','clothed']:
    fs=tiles_for(k)
    print(k,len(fs))
    for f in fs: print(os.path.basename(f))
