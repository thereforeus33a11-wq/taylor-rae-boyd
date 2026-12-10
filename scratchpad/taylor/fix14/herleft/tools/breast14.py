"""bare breast profile (review: boxy, nub on the upper slope). New contour: apex at the nipple, inside the shirt
silhouette by about the fabric, rounded lower pole joining the old contour at y 622. Painted on the TAN layer;
the areola cap and nipple colour are painted after the pale map (paint_areola)."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
BGC=np.array([201,201,201],np.float32); RIM=np.array([200,192,198],np.float32)
CY=[542,546,550,554,558,562,566,570,574,578,582,586,590,594,598,602,606,610,614,618,622,626,630,634,638,642,646]
CX=[705,698.5,693,687.3,681.5,675.8,671.2,667.6,665.0,663.0,661.4,660.3,659.6,659.1,658.9,658.9,659.0,659.5,660.4,661.7,663.4,665.5,667.8,670.3,672.9,675.6,678.5]
NIP_Y=600.0
def xc(y):
    x=np.interp(y,CY,CX)
    # pchip-like smoothing of the interpolated contour
    return x
_ys=np.arange(530,656,0.25,dtype=np.float32)
_xs=np.interp(_ys,CY,CX)
k=np.exp(-0.5*(np.arange(-12,13)/5.0)**2); k/=k.sum()
_xs=np.convolve(np.pad(_xs,12,mode='edge'),k,mode='valid')
def nip(y):
    t=np.clip(1-((y-NIP_Y)/3.9)**2,0,1)
    return -2.1*t**1.1
def xcn(y):
    return np.interp(y,_ys,_xs)+nip(y)
def reshape(K, limit=None, y0=544, y1=641):
    L=lum(K); out=K.copy()
    # region to repaint: from left of everything to well inside both old and new contours
    reg=np.zeros((H,W),bool); bgr=np.zeros((H,W),bool)
    for y in range(y0,y1):
        xn=xcn(y)
        xr=int(xn+14) if (y<552 or y>596) else max(int(xn+14),702)
        if y>=632: xr=int(xn+8)
        reg[y,640:xr]=True
        bgr[y,640:int(np.floor(xn-1.6))]=True
    sk=skinness(K)
    valid=(sk>0.55)&~reg&(xx>=640)&(xx<760)&(yy>=530)&(yy<640)
    f=harmonic_fill(K,reg&~bgr,valid,iters=700)
    out[reg]=f[reg]
    out[bgr]=BGC
    # lower-pole core shadow and a thin rim band inside the contour
    d=np.zeros((H,W),np.float32)+99
    for y in range(y0-4,y1+4):
        d[y]=xx[y]-xcn(y)
    inside=(d>0)&(yy>=y0)&(yy<y1)
    rim=np.clip((3.9-d)/1.6,0,1)*inside*(1-0.95*np.clip(1-((yy-NIP_Y)/12.5)**2,0,1))
    lo=np.clip((yy-596)/10.0,0,1)*np.clip((628-yy)/8.0,0,1)
    core=np.exp(-0.5*((d-9.0)/4.0)**2)*lo*inside
    out=out*(1-0.06*core[...,None])
    out=blend(out,RIM,rim*0.85*((yy>=y0)&(yy<y1)))
    # outline
    ys=np.arange(y0-2,y1+2.01,0.5,dtype=np.float32)
    pts=np.stack([xcn(ys),ys],1)
    wd=3.3-0.7*np.clip(1-((ys-NIP_Y)/4.5)**2,0,1)
    ln=stroke(pts,wd)
    ln[:y0-3]=0; ln[y1+3:]=0
    out=out*(1-ln[...,None])+INK*ln[...,None]
    w=np.zeros((H,W),np.float32); w[y0-3:y1+3,630:760]=1
    for k_ in range(3): w[y0-3+k_]*=k_/3.0; w[y1+2-k_]*=k_/3.0
    # the bottom end: fade the new line into the underbust corner (the crease is drawn separately)
    w*=np.where(yy>y1-3,np.clip((xx-0)*0+1,0,1),1)
    if limit is not None: w*=limit
    return blend(K,out,w)
def paint_areola(P):
    """after the pale map: soft pink areola cap at the apex and a slightly darker small raised nipple"""
    out=P.copy()
    d=np.zeros((H,W),np.float32)+99
    for y in range(580,624): d[y]=xx[y]-xcn(y)
    # areola: lens along the apex contour, y 589..611, up to ~5 px deep
    t=np.clip(1-((yy-NIP_Y)/11.5)**2,0,1)
    depth=6.5*t**0.6
    a=np.clip((depth-np.maximum(d,0))/1.2,0,1)*(d>-0.5)*t**0.35
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),0.7)*(d>-0.5)
    sk=np.clip((lum(P)-110)/40.0,0,1)
    MUL=np.array([0.90,0.70,0.68],np.float32)     # front view areola / skin ratio (0.91,0.74,0.73)
    out=out*(1-(a*sk)[...,None])+(out*MUL)*(a*sk)[...,None]
    # nipple: the bump itself, a touch darker and pinker, with a tiny highlight
    n=np.clip(1-((yy-NIP_Y)/4.2)**2,0,1)*np.clip((3.4-np.maximum(d,0))/1.2,0,1)*(d>-0.5)
    n=cv2.GaussianBlur(n.astype(np.float32),(0,0),0.5)*(d>-0.5)
    MUL2=np.array([0.88,0.72,0.70],np.float32)
    out=out*(1-(n*sk*0.85)[...,None])+(out*MUL2)*(n*sk*0.85)[...,None]
    return out
