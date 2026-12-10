import numpy as np
from PIL import Image, ImageDraw
BASE='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/Q13.png'
USER='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/U_rs.png'
def load(p=BASE):
    return np.array(Image.open(p).convert('RGB'))
def grid(arr, x0,y0,x1,y1, s, out=None, step=5, lab=10):
    im=Image.fromarray(arr[y0:y1,x0:x1]).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for x in range(((x0+step-1)//step)*step, x1, step):
        X=(x-x0)*s
        c=(255,0,255) if x%lab==0 else (0,200,255)
        d.line([(X,0),(X,4 if x%lab else 10)],fill=c)
        d.line([(X,im.height-1),(X,im.height-(5 if x%lab else 11))],fill=c)
        if x%lab==0 and s>=3: d.line([(X,0),(X,im.height)],fill=(255,0,255,), width=1) if False else None
        if x%(lab*2)==0: d.text((X+1,11),str(x),fill=(255,0,255))
    for y in range(((y0+step-1)//step)*step, y1, step):
        Y=(y-y0)*s
        c=(255,0,255) if y%lab==0 else (0,200,255)
        d.line([(0,Y),(4 if y%lab else 10,Y)],fill=c)
        d.line([(im.width-1,Y),(im.width-(5 if y%lab else 11),Y)],fill=c)
        if y%(lab*2)==0: d.text((11,Y+1),str(y),fill=(255,0,255))
    if out: im.save(out)
    return im
def gridlines(arr,x0,y0,x1,y1,s,out=None,step=10):
    im=Image.fromarray(arr[y0:y1,x0:x1]).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for x in range(((x0+step-1)//step)*step, x1, step):
        X=(x-x0)*s; d.line([(X,0),(X,im.height)],fill=(255,0,255) if x%50==0 else (0,170,255))
        d.text((X+1,1),str(x),fill=(255,0,255))
    for y in range(((y0+step-1)//step)*step, y1, step):
        Y=(y-y0)*s; d.line([(0,Y),(im.width,Y)],fill=(255,0,255) if y%50==0 else (0,170,255))
        d.text((1,Y+1),str(y),fill=(255,0,255))
    if out: im.save(out)
    return im
def hexc(c): return '#%02X%02X%02X'%tuple(int(v) for v in c[:3])
def h2r(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],float)
def side(a,b,x0,y0,x1,y1,s,out,fn=gridlines):
    A=fn(a,x0,y0,x1,y1,s); B=fn(b,x0,y0,x1,y1,s)
    im=Image.new('RGB',(A.width*2+6,A.height),(255,255,255)); im.paste(A,(0,0)); im.paste(B,(A.width+6,0)); im.save(out); return im

def lum(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def poly_alpha(polys, box, ss=4):
    """coverage (0..1) of polygons (image coords) within box=(x0,y0,x1,y1), 4x supersampled, LANCZOS down"""
    x0,y0,x1,y1=box
    W,H=(x1-x0)*ss,(y1-y0)*ss
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for p in polys:
        d.polygon([((x-x0)*ss,(y-y0)*ss) for x,y in p],fill=255)
    m=m.resize((x1-x0,y1-y0),Image.LANCZOS)
    return np.clip(np.array(m,float)/255,0,1)
def save(arr,path): Image.fromarray(np.clip(np.round(arr),0,255).astype(np.uint8)).save(path)
def nbr_ref(arr, w, y, x, r=2, thr=0.95):
    ys=slice(max(0,y-r),y+r+1); xs=slice(max(0,x-r),x+r+1)
    ww=w[ys,xs]; pp=arr[ys,xs]
    sel=pp[ww>=thr]
    if len(sel)==0: return None
    return np.median(sel,axis=0)
