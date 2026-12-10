import sys, numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/back'; R=D+'/review_r0_quality'
def load(k):
    b=np.array(Image.open(f'{T}/fix14/back/{k}_v14.png').convert('RGB'))
    c=np.array(Image.open(f'{D}/{k}_v16defs.png').convert('RGB'))
    return b,c
def enh(a,lo,hi):
    a=a.astype(float); return np.clip((a-lo)/(hi-lo)*255,0,255).astype(np.uint8)
def panel(arr,s): 
    return Image.fromarray(arr).resize((arr.shape[1]*s,arr.shape[0]*s),Image.NEAREST)
def sheet(k,box,s,name,grid=True,enhance=True):
    b,c=load(k); x0,y0,x1,y1=box
    cb=b[y0:y1,x0:x1]; cc=c[y0:y1,x0:x1]
    panels=[('v14',cb),('v16defs',cc)]
    if enhance:
        lo=np.percentile(cc,1); hi=np.percentile(cb,99.5)
        panels+= [('v14 enh',enh(cb,lo,hi)),('v16 enh',enh(cc,lo,hi))]
    d=np.abs(cb.astype(int)-cc.astype(int)).max(2)
    dv=np.clip(d*255/max(1,d.max()),0,255).astype(np.uint8)
    panels.append((f'|diff| max {d.max()}',np.stack([dv]*3,2)))
    ims=[panel(p,s) for _,p in panels]
    cols = 3 if ims[0].width*5>1900 else 5
    pw,ph=ims[0].width,ims[0].height
    rows=(len(ims)+cols-1)//cols
    W=cols*pw+8*(cols-1); H=rows*(ph+18)
    out=Image.new('RGB',(W,H),(30,30,30)); dr=ImageDraw.Draw(out)
    for i,((t,_),im) in enumerate(zip(panels,ims)):
        x=(i%cols)*(pw+8); y=(i//cols)*(ph+18)
        out.paste(im,(x,y+18)); dr.text((x+3,y+3),f'{t}',fill=(255,230,80))
        for gx in range((x0//50+1)*50,x1,50):
            dr.line([(x+(gx-x0)*s,y+18),(x+(gx-x0)*s,y+24)],fill=(255,0,0))
        for gy in range((y0//50+1)*50,y1,50):
            dr.line([(x,y+18+(gy-y0)*s),(x+6,y+18+(gy-y0)*s)],fill=(255,0,0))
    dr.text((W-330,H-14),f'{k} x{x0}-{x1} y{y0}-{y1} {s}x (red ticks every 50px)',fill=(120,255,255))
    out.save(f'{R}/{name}.png'); print(name,out.size)
if __name__=='__main__':
    k=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); s=int(sys.argv[3]); name=sys.argv[4]
    enhance = len(sys.argv)<6 or sys.argv[5]!='noenh'
    sheet(k,box,s,name,enhance=enhance)
