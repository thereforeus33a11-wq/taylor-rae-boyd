import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
R=H+'/review_r2_anatomy'
def load(k):
    b=Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB')
    v=Image.open(f'{H}/{k}_v16defs.png').convert('RGB')
    return b,v
def font(s=16):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
    except: return ImageFont.load_default()
def crop(im, box, z, resample=Image.NEAREST):
    c=im.crop(box); return c.resize((int(c.width*z), int(c.height*z)), resample)
def enh(im, box, z, gain=3.0):
    a=np.asarray(im.crop(box)).astype(float)
    m=a.mean((0,1),keepdims=True)
    e=np.clip((a-m)*gain+m,0,255).astype(np.uint8)
    c=Image.fromarray(e); return c.resize((int(c.width*z),int(c.height*z)), Image.NEAREST)
def diffimg(b,v,box,z,gain=6):
    a=np.asarray(v.crop(box)).astype(int)-np.asarray(b.crop(box)).astype(int)
    d=np.clip(128+gain*a.mean(2),0,255).astype(np.uint8)
    c=Image.fromarray(d).convert('RGB'); return c.resize((int(c.width*z),int(c.height*z)), Image.NEAREST)
def grid(c, box, z, step=10, col=(0,255,255)):
    c=c.copy(); d=ImageDraw.Draw(c); f=font(10)
    x0,y0,x1,y1=box
    for x in range((x0//step+1)*step, x1, step):
        X=(x-x0)*z; d.line([(X,0),(X,4)],fill=col)
        if x%(step*5)==0: d.line([(X,0),(X,c.height)],fill=col+(0,) if False else col, width=1); d.text((X+2,2),str(x),fill=col,font=f)
    for y in range((y0//step+1)*step, y1, step):
        Y=(y-y0)*z; d.line([(0,Y),(4,Y)],fill=col)
        if y%(step*5)==0: d.line([(0,Y),(c.width,Y)],fill=col,width=1); d.text((2,Y+2),str(y),fill=col,font=f)
    return c
def row(ims, labels, pad=6, bg=(30,30,30)):
    W=sum(i.width for i in ims)+pad*(len(ims)+1); Hh=max(i.height for i in ims)+pad*2+20
    s=Image.new('RGB',(W,Hh),bg); d=ImageDraw.Draw(s); x=pad; f=font(14)
    for i,l in zip(ims,labels):
        s.paste(i,(x,pad+20)); d.text((x,pad),l,fill=(255,255,0),font=f); x+=i.width+pad
    return s
def stack(rows, pad=4, bg=(30,30,30)):
    W=max(r.width for r in rows); Hh=sum(r.height for r in rows)+pad*(len(rows)-1)
    s=Image.new('RGB',(W,Hh),bg); y=0
    for r in rows: s.paste(r,(0,y)); y+=r.height+pad
    return s
