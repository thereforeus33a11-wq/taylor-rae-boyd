import sys, numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'; R=H+'/review_r0_quality'
def load(k):
    b=np.array(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB'))
    c=np.array(Image.open(f'{H}/{k}_v16defs.png').convert('RGB'))
    return b,c
def panel(a,box,s):
    x0,y0,x1,y1=box
    return Image.fromarray(a[y0:y1,x0:x1]).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
def diffimg(b,c,box,s,gain=6):
    x0,y0,x1,y1=box
    d=(b[y0:y1,x0:x1].astype(int)-c[y0:y1,x0:x1].astype(int)).clip(0,None).max(2)
    im=(255-np.clip(d*gain,0,255)).astype(np.uint8)
    return Image.fromarray(im).convert('RGB').resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
def sheet(name,k,box,s=4,grid=True):
    b,c=load(k)
    ps=[panel(b,box,s),panel(c,box,s),diffimg(b,c,box,s)]
    W=sum(p.width for p in ps)+20; Hh=ps[0].height+22
    out=Image.new('RGB',(W,Hh),'white'); d=ImageDraw.Draw(out); x=0
    for lab,p in zip(['v14','v16defs','darkening x6'],ps):
        out.paste(p,(x,22));
        if grid:
            dd=ImageDraw.Draw(out)
            x0,y0,x1,y1=box
            for gx in range((x0//10+1)*10,x1,10):
                X=x+(gx-x0)*s; dd.line([(X,22),(X,26)],fill=(0,160,255))
            for gy in range((y0//10+1)*10,y1,10):
                Y=22+(gy-y0)*s; dd.line([(x,Y),(x+4,Y)],fill=(0,160,255))
        d.text((x+3,4),f'{lab} {k} {box} x{s}',fill='black'); x+=p.width+10
    out.save(f'{R}/{name}_{k}.png')
if __name__=='__main__':
    import json
    boxes=json.loads(sys.argv[1])
    for name,(k,box,s) in boxes.items():
        for kk in (['bare','clothed'] if k=='both' else [k]):
            sheet(name,kk,box,s)
