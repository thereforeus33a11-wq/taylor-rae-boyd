import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/herleft'
OUT=D+'/review_r1_anatomy'
def load(p): return np.array(Image.open(p).convert('RGB'))
base={'bare':load(T+'/fix14/herleft/bare_v14.png'),'clothed':load(T+'/fix14/herleft/clothed_v14.png')}
comp={'bare':load(D+'/bare_v16defs.png'),'clothed':load(D+'/clothed_v16defs.png')}
def crop(a,box,s,resample=Image.NEAREST):
    x0,y0,x1,y1=box
    im=Image.fromarray(a[y0:y1,x0:x1])
    return im.resize(((x1-x0)*s,(y1-y0)*s),resample)
def enh(b,c):
    d=(b.astype(int)-c.astype(int)).mean(2)  # positive = darker
    d=np.clip(d*8,0,255).astype(np.uint8)
    return np.stack([255-d]*3,2)
def font(sz=14):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',sz)
    except: return ImageFont.load_default()
def sheet(tiles,labels,title,path,cols=None,pad=6):
    cols=cols or len(tiles)
    w=max(t.width for t in tiles); h=max(t.height for t in tiles)
    rows=(len(tiles)+cols-1)//cols
    S=Image.new('RGB',(cols*(w+pad)+pad, rows*(h+pad+18)+pad+24),(30,30,30))
    dr=ImageDraw.Draw(S); f=font(14)
    dr.text((pad,4),title,fill=(255,255,255),font=f)
    for i,(t,l) in enumerate(zip(tiles,labels)):
        r,c=divmod(i,cols)
        x=pad+c*(w+pad); y=24+r*(h+pad+18)
        dr.text((x,y),l,fill=(255,230,120),font=f)
        S.paste(t,(x,y+18))
    S.save(path); print(path,S.size)
