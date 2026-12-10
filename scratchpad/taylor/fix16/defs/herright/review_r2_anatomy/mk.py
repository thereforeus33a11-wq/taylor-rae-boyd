import sys, numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
OUT=H+'/review_r2_anatomy'
def ld(p): return Image.open(p).convert('RGB')
IM={
 'v14b':ld(T+'/fix14/herright/bare_v14.png'),
 'v14c':ld(T+'/fix14/herright/clothed_v14.png'),
 'v16b':ld(H+'/bare_v16defs.png'),
 'v16c':ld(H+'/clothed_v16defs.png'),
}
def crop(name,box,s,resample=Image.NEAREST):
    im=IM[name] if isinstance(name,str) else name
    c=im.crop(box)
    return c.resize((int(c.width*s),int(c.height*s)),resample)
def diffimg(a,b,box,gain=8):
    A=np.asarray(IM[a].crop(box)).astype(int);B=np.asarray(IM[b].crop(box)).astype(int)
    d=np.clip(np.abs(A-B).sum(2)*gain,0,255).astype(np.uint8)
    return Image.fromarray(d).convert('RGB')
def sheet(tiles,labels,out,pad=6,bg=(20,20,20)):
    W=sum(t.width for t in tiles)+pad*(len(tiles)+1); Hh=max(t.height for t in tiles)+pad*2+16
    S=Image.new('RGB',(W,Hh),bg); d=ImageDraw.Draw(S); x=pad
    for t,l in zip(tiles,labels):
        S.paste(t,(x,pad+16)); d.text((x,pad),l,fill=(255,230,80)); x+=t.width+pad
    S.save(out); print(out,S.size)
