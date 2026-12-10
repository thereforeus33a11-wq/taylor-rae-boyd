import numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
B=T+'/fix16/defs/back'
R=B+'/review_r2_anatomy/'
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def L(p): return Image.open(p).convert('RGB')
v14b=L(T+'/fix14/back/bare_v14.png'); v14c=L(T+'/fix14/back/clothed_v14.png')
nb=L(B+'/bare_v16defs.png'); nc=L(B+'/clothed_v16defs.png')
def font(s=14):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
    except: return ImageFont.load_default()
def crop(im, box, z, resample=Image.NEAREST):
    c=im.crop(box); return c.resize((int(c.width*z),int(c.height*z)), resample)
def enh(im, lo=None, hi=None):
    a=np.asarray(im).astype(float)
    if lo is None:
        lo=np.percentile(a,2); hi=np.percentile(a,98)
    a=np.clip((a-lo)/(hi-lo)*255,0,255)
    return Image.fromarray(a.astype(np.uint8))
def lum(im):
    a=np.asarray(im).astype(float); return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def diffimg(a,b,gain=6):
    d=lum(a)-lum(b)  # negative = darker in b
    d=np.clip(128+d*gain,0,255).astype(np.uint8)
    return Image.fromarray(d).convert('RGB')
def sheet(panels, labels, out, cols=None, pad=6):
    cols=cols or len(panels)
    rows=(len(panels)+cols-1)//cols
    w=max(p.width for p in panels); h=max(p.height for p in panels)
    S=Image.new('RGB',(cols*(w+pad)+pad, rows*(h+pad+20)+pad),(30,30,30))
    d=ImageDraw.Draw(S); f=font(14)
    for i,(p,l) in enumerate(zip(panels,labels)):
        r,c=divmod(i,cols); x=pad+c*(w+pad); y=pad+r*(h+pad+20)
        d.text((x,y),l,fill=(255,230,80),font=f); S.paste(p,(x,y+18))
    S.save(out); return out
