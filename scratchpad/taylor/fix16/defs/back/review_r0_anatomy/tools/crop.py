import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
OUT=T+'/fix16/defs/back/review_r0_anatomy/'
def load(p): return Image.open(p).convert('RGB')
IM={
 'b14':T+'/fix14/back/bare_v14.png','b16':T+'/fix16/defs/back/bare_v16defs.png',
 'c14':T+'/fix14/back/clothed_v14.png','c16':T+'/fix16/defs/back/clothed_v16defs.png',
 'v12b':T+'/../drive_pkg/upload/02/v12/bare_back_bare.png',
 'v07':T+'/../drive_pkg/upload/02/v07/back_v7.png',
 'v10':T+'/../drive_pkg/upload/02/v10/back_v10.png',
 'v11':T+'/../drive_pkg/upload/02/v11/back_v11.png',
 'v12c':T+'/../drive_pkg/upload/02/v12/back_v12.png',
 'v13b':T+'/../drive_pkg/upload/02/v13/back_bare_v13.png',
 'v14ab':T+'/../drive_pkg/upload/02/v14a/back_bare_v14a.png',
}
_cache={}
def get(k):
    if k not in _cache: _cache[k]=load(IM[k])
    return _cache[k]
def enh(im, lo=None, hi=None):
    a=np.asarray(im).astype(float)
    l=a.mean(2)
    lo=np.percentile(l,2) if lo is None else lo; hi=np.percentile(l,98) if hi is None else hi
    a=(a-lo)/(hi-lo+1e-6)*255
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def diff(a,b,gain=4):
    A=np.asarray(a).astype(int); B=np.asarray(b).astype(int)
    d=np.abs(A-B).max(2)*gain
    return Image.fromarray(np.clip(255-d,0,255).astype(np.uint8)).convert('RGB')
def sheet(name, box, keys, scale=3, enhance=False, resample=Image.NEAREST, addiff=None, cols=None):
    x0,y0,x1,y1=box
    tiles=[]
    for k in keys:
        if isinstance(k,tuple) and k[0]=='diff':
            im=diff(get(k[1]).crop(box),get(k[2]).crop(box)); lab='diff %s-%s x4'%(k[1],k[2])
        elif isinstance(k,tuple) and k[0]=='enh':
            im=enh(get(k[1]).crop(box)); lab=k[1]+' enh'
        else:
            im=get(k).crop(box); lab=k
            if enhance: im=enh(im); lab+=' enh'
        im=im.resize(((x1-x0)*scale,(y1-y0)*scale),resample)
        tiles.append((lab,im))
    w,h=tiles[0][1].size
    n=len(tiles); cols=cols or n; rows=(n+cols-1)//cols
    S=Image.new('RGB',(cols*(w+6),rows*(h+20)),(30,30,30))
    d=ImageDraw.Draw(S)
    for i,(lab,im) in enumerate(tiles):
        cx=(i%cols)*(w+6); cy=(i//cols)*(h+20)
        S.paste(im,(cx,cy+18)); d.text((cx+3,cy+3),'%s %s %dx'%(lab,box,scale),fill=(255,255,0))
    S.save(OUT+name+'.png'); print(OUT+name+'.png',S.size)
