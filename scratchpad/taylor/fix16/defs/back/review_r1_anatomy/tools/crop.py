import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/back'
R=D+'/review_r1_anatomy'
U='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/drive_pkg/upload/02'
P={'b14':T+'/fix14/back/bare_v14.png','c14':T+'/fix14/back/clothed_v14.png',
   'b16':D+'/bare_v16defs.png','c16':D+'/clothed_v16defs.png',
   'v07':U+'/v07/back_v7.png','v08':U+'/v08/back_v8.png','v10':U+'/v10/back_v10.png','v11':U+'/v11/back_v11.png',
   'b12':U+'/v12/bare_back_bare.png','b13':U+'/v13/back_bare_v13.png','b14a':U+'/v14a/back_bare_v14a.png'}
_c={}
def img(k):
    if k not in _c: _c[k]=Image.open(P.get(k,k)).convert('RGB')
    return _c[k]
def enh(im, lo=None, hi=None):
    a=np.asarray(im).astype(float)
    l=a.mean(2)
    lo=np.percentile(l,2) if lo is None else lo; hi=np.percentile(l,98) if hi is None else hi
    a=(a-lo)/(hi-lo+1e-6)*255
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def crop(k,box,s,e=False,lo=None,hi=None):
    im=img(k).crop(box)
    if e: im=enh(im,lo,hi)
    return im.resize((int((box[2]-box[0])*s),int((box[3]-box[1])*s)),Image.LANCZOS if s<1 else Image.NEAREST)
def sheet(panels, out, cols=None, label=True):
    cols=cols or len(panels)
    w=max(p[1].size[0] for p in panels); h=max(p[1].size[1] for p in panels)
    rows=(len(panels)+cols-1)//cols
    S=Image.new('RGB',(cols*(w+6),rows*(h+22)),(255,255,255)); d=ImageDraw.Draw(S)
    for i,(t,p) in enumerate(panels):
        x=(i%cols)*(w+6); y=(i//cols)*(h+22)
        S.paste(p,(x,y+20)); d.text((x+3,y+3),t,fill=(200,0,0))
    S.save(out); print(out, S.size)
def diff_img(a,b,box,s,gain=6):
    A=np.asarray(img(a).crop(box)).astype(float).mean(2); B=np.asarray(img(b).crop(box)).astype(float).mean(2)
    d=np.clip(128+(B-A)*gain,0,255).astype(np.uint8)
    im=Image.fromarray(d).convert('RGB')
    return im.resize((int((box[2]-box[0])*s),int((box[3]-box[1])*s)),Image.NEAREST)
