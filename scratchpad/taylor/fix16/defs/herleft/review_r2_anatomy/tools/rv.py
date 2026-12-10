import numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
IM={
 'b14':T+'/fix14/herleft/bare_v14.png',
 'c14':T+'/fix14/herleft/clothed_v14.png',
 'b16':H+'/bare_v16defs.png',
 'c16':H+'/clothed_v16defs.png',
}
_cache={}
def load(k):
    if k not in _cache:
        p=IM.get(k,k)
        _cache[k]=Image.open(p).convert('RGB')
    return _cache[k]
def crop(k,box,s,resample=Image.NEAREST):
    im=load(k).crop(box)
    return im.resize((int((box[2]-box[0])*s),int((box[3]-box[1])*s)),resample)
def enh(im,gain=3.0):
    a=np.asarray(im).astype(float)
    m=a.mean(axis=(0,1),keepdims=True)
    return Image.fromarray(np.clip((a-m)*gain+m,0,255).astype(np.uint8))
def diffimg(k1,k2,box,s,gain=4):
    a=np.asarray(load(k1).crop(box)).astype(float); b=np.asarray(load(k2).crop(box)).astype(float)
    d=np.abs(a-b).sum(2)*gain
    d=np.clip(255-d,0,255).astype(np.uint8)
    im=Image.fromarray(d).convert('RGB')
    return im.resize((int((box[2]-box[0])*s),int((box[3]-box[1])*s)),Image.NEAREST)
def font(sz=16):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',sz)
    except: return ImageFont.load_default()
def grid(tiles,labels,cols,out,title=None,pad=6,bg=(30,30,30)):
    w=max(t.size[0] for t in tiles); h=max(t.size[1] for t in tiles)
    rows=(len(tiles)+cols-1)//cols
    th=24 if title else 0
    W=cols*(w+pad)+pad; Hh=th+rows*(h+pad+20)+pad
    S=Image.new('RGB',(W,Hh),bg); d=ImageDraw.Draw(S); f=font(15)
    if title: d.text((pad,4),title,fill=(255,230,120),font=f)
    for i,(t,l) in enumerate(zip(tiles,labels)):
        r,c=divmod(i,cols); x=pad+c*(w+pad); y=th+pad+r*(h+pad+20)
        d.text((x,y),l,fill=(230,230,230),font=f); S.paste(t,(x,y+20))
    S.save(out); print(out,S.size)
def ticks(im,box,s,step=10,col=(0,255,255)):
    im=im.copy(); d=ImageDraw.Draw(im); f=font(10)
    x0,y0,x1,y1=box
    for x in range((x0//step+1)*step,x1,step):
        X=(x-x0)*s; d.line([(X,0),(X,4)],fill=col)
        if x%(step*5)==0: d.text((X+1,4),str(x),fill=col,font=f)
    for y in range((y0//step+1)*step,y1,step):
        Y=(y-y0)*s; d.line([(0,Y),(4,Y)],fill=col)
        if y%(step*5)==0: d.text((5,Y-5),str(y),fill=col,font=f)
    return im
