import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=T+'/fix16/defs/back/review_r1_quality'
def load(kind):
    b=np.array(Image.open(f'{T}/fix14/back/{kind}_v14.png').convert('RGB'))
    c=np.array(Image.open(f'{T}/fix16/defs/back/{kind}_v16defs.png').convert('RGB'))
    return b,c
def luma(a): a=a.astype(float); return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def heat(b,c,vmax=30):
    d=np.clip(luma(b)-luma(c),0,vmax)/vmax
    rgb=np.zeros(b.shape,np.uint8)
    rgb[...,0]=(255*np.clip(d*2,0,1)).astype(np.uint8)
    rgb[...,1]=(255*np.clip(d*2-1,0,1)).astype(np.uint8)
    rgb[...,2]=(255*np.clip(1-d*3,0,1)*(d>0)).astype(np.uint8)
    same=np.all(b==c,-1); rgb[same]=(np.stack([luma(b)]*3,-1)[same]*0.25).astype(np.uint8)
    return rgb
def enh(a,lo,hi):
    a=a.astype(float); return np.clip((a-lo)/(hi-lo)*255,0,255).astype(np.uint8)
def sheet(kind,box,s,name,mode='bch',vmax=30,elo=None,ehi=None):
    b,c=load(kind); x0,y0,x1,y1=box
    cb=b[y0:y1,x0:x1]; cc=c[y0:y1,x0:x1]
    panels=[]
    for m in mode:
        if m=='b': p=cb
        elif m=='c': p=cc
        elif m=='h': p=heat(cb,cc,vmax)
        elif m=='e': p=enh(cb,elo,ehi)
        elif m=='f': p=enh(cc,elo,ehi)
        panels.append(Image.fromarray(p).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST))
    W=sum(p.width for p in panels)+10*(len(panels)-1); H=panels[0].height+18
    out=Image.new('RGB',(W,H),(40,40,40)); d=ImageDraw.Draw(out)
    x=0
    for p in panels:
        out.paste(p,(x,18))
        # ticks every 10 px
        for gx in range((x0//10+1)*10,x1,10):
            X=x+(gx-x0)*s; d.line([(X,18),(X,22)],fill=(0,255,255) if gx%50 else (255,0,255))
        for gy in range((y0//10+1)*10,y1,10):
            Y=18+(gy-y0)*s; d.line([(x,Y),(x+4,Y)],fill=(0,255,255) if gy%50 else (255,0,255))
        x+=p.width+10
    d.text((2,2),f'{kind} {name} box x{x0}-{x1} y{y0}-{y1} {s}x  panels={mode} (ticks 10px, magenta=50)',fill=(255,255,255))
    out.save(f'{R}/{name}.png'); print(f'{R}/{name}.png', out.size)
if __name__=='__main__':
    import json
    for spec in json.loads(sys.argv[1]):
        sheet(**spec)
