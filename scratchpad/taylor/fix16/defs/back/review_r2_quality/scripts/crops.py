import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
B=T+'/fix16/defs/back'; R=B+'/review_r2_quality'
def load(k):
    base=np.array(Image.open(f'{T}/fix14/back/{k}_v14.png').convert('RGB'))
    new=np.array(Image.open(f'{B}/{k}_v16defs.png').convert('RGB'))
    return base,new
def enh(a, lo, hi):
    a=a.astype(float); return np.clip((a-lo)/(hi-lo)*255,0,255).astype(np.uint8)
def dmap(base,new,gain=8):
    L=lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    d=L(base.astype(float))-L(new.astype(float))
    v=np.clip(255-d*gain,0,255).astype(np.uint8)
    return np.stack([v,v,v],2)
def crop(k, box, scale, name, mode='nb', enhance=None, gain=8, cols=('v14','new','diff')):
    base,new=load(k)
    x0,y0,x1,y1=box
    panels=[]
    for c in cols:
        if c=='v14': a=base[y0:y1,x0:x1]
        elif c=='new': a=new[y0:y1,x0:x1]
        elif c=='diff': a=dmap(base[y0:y1,x0:x1],new[y0:y1,x0:x1],gain)
        elif c=='v14e': a=enh(base[y0:y1,x0:x1],*enhance)
        elif c=='newe': a=enh(new[y0:y1,x0:x1],*enhance)
        im=Image.fromarray(a).resize(((x1-x0)*scale,(y1-y0)*scale), Image.NEAREST if mode=='nb' else Image.LANCZOS)
        panels.append((c,im))
    w=sum(p.width for _,p in panels)+8*(len(panels)-1); h=panels[0][1].height+18
    out=Image.new('RGB',(w,h),(255,0,255))
    d=ImageDraw.Draw(out); x=0
    for c,p in panels:
        out.paste(p,(x,18)); d.text((x+3,3),f'{k} {c} {box} x{scale}',fill=(255,255,255)); x+=p.width+8
    out.save(f'{R}/{name}.png'); print(f'{R}/{name}.png', out.size)
if __name__=='__main__':
    spec=json.loads(sys.argv[1])
    for s in spec: crop(**s)
