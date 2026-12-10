import numpy as np, sys, json
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'; R=H+'/review_r1_quality'
def load(k):
    b=np.asarray(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB'))
    c=np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB'))
    lay=np.asarray(Image.open(f'{H}/{k}_defs_layer.png').convert('RGBA'))
    ink=np.asarray(Image.open(f'{H}/out/{k}_defs_ink.png').convert('RGBA'))
    return b,c,lay,ink
def luma(a): a=a.astype(float); return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def up(a,s): return np.repeat(np.repeat(a,s,0),s,1)
def panel(arr,s,x0,y0,tick=10):
    im=Image.fromarray(up(arr,s).astype(np.uint8)).convert('RGB'); d=ImageDraw.Draw(im)
    h,w=arr.shape[:2]
    for x in range(((x0+tick-1)//tick)*tick, x0+w, tick):
        d.line([( (x-x0)*s,0),((x-x0)*s,5)],fill=(0,255,255)); d.line([((x-x0)*s,h*s-6),((x-x0)*s,h*s)],fill=(0,255,255))
    for y in range(((y0+tick-1)//tick)*tick, y0+h, tick):
        d.line([(0,(y-y0)*s),(5,(y-y0)*s)],fill=(0,255,255)); d.line([(w*s-6,(y-y0)*s),(w*s,(y-y0)*s)],fill=(0,255,255))
    return im
def sheet(k,box,s,name,extra=True):
    b,c,lay,ink=load(k); x0,y0,x1,y1=box
    B=b[y0:y1,x0:x1]; C=c[y0:y1,x0:x1]
    D=luma(B)-luma(C); Dm=np.clip(255-D*4,0,255); Dm=np.stack([Dm]*3,-1)
    A=lay[y0:y1,x0:x1,3].astype(float); Am=np.stack([255-A]*3,-1)
    panels=[panel(B,s,x0,y0),panel(C,s,x0,y0)]
    labels=['v14','v16defs']
    if extra:
        panels+= [panel(Dm,s,x0,y0)]; labels+=['luma drop x4 (dark=more)']
    W=sum(p.width for p in panels)+6*(len(panels)-1); Hh=panels[0].height+16
    out=Image.new('RGB',(W,Hh),(30,30,30)); d=ImageDraw.Draw(out); x=0
    for p,l in zip(panels,labels):
        out.paste(p,(x,16)); d.text((x+2,2),f'{k} {l} box {box} {s}x ticks/10px',fill=(255,255,0)); x+=p.width+6
    out.save(f'{R}/{name}.png'); return f'{R}/{name}.png'
if __name__=='__main__':
    k=sys.argv[1]; box=tuple(int(v) for v in sys.argv[2].split(',')); s=int(sys.argv[3]); name=sys.argv[4]
    ex = (len(sys.argv)<6 or sys.argv[5]!='noextra')
    print(sheet(k,box,s,name,ex))
