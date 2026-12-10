# Fit a 3D torus (cx,cy,R,r,rx,ry,rz) to a canon hoop mask. Skin/line pixels are don't-care (the ring may pass behind).
import sys, json; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import minimize
import render as RD
from render import Torus, rot, raymarch
from canon_masks import canon_mask, BOX
from common import luma
im=np.asarray(Image.open('../../him/him_front_Apose.png').convert('RGB'))
def target(key, seed):
    m=canon_mask(im,key); lab,n=ndi.label(m)
    x0,y0=BOX[key][:2]; l=lab[int(seed[1])-y0,int(seed[0])-x0]
    return lab==l
def render_mask(p, box, s=3):
    cx,cy,R,r,rx,ry,rz=p
    x0,y0,x1,y1=box
    xs=x0+(np.arange((x1-x0)*s)+0.5)/s; ys=y0+(np.arange((y1-y0)*s)+0.5)/s; X,Y=np.meshgrid(xs,ys)
    hit,P,N,idx=raymarch([Torus((cx,cy,0),R,r,rot(rx,ry,rz))],X,Y,zmax=30,iters=70,eps=2e-3)
    return hit.reshape(y1-y0,s,x1-x0,s).mean((1,3))
def fit(key, p0, seed, steps=600):
    box=BOX[key]; x0,y0,x1,y1=box; sub=im[y0:y1,x0:x1].astype(float)
    T=target(key,seed).astype(float)
    rb=sub[...,0]-sub[...,2]; care=~((rb>15)&(T<0.5))           # skin/line art not in target = don't care
    def cost(p):
        if p[2]<2 or p[3]<1.2 or p[3]>p[2]: return 1.0
        M=render_mask(p,box)
        inter=(np.minimum(M,T)*care).sum(); uni=(np.maximum(M,T)*care).sum()
        hidden=(M*(~care)).sum()
        return -(inter/max(uni,1e-6))+0.004*hidden
    best=None
    for sgn in [p0]:
        x0_=np.array(sgn,float); st=np.array([1.0,1.0,1.0,0.4,14,14,14]); simp=np.vstack([x0_]+[x0_+np.eye(7)[i]*st[i]*(1 if (i%2==0) else -1) for i in range(7)])
        res=minimize(cost,x0_,method='Nelder-Mead',options=dict(maxiter=steps,xatol=0.02,fatol=1e-4,initial_simplex=simp))
        if best is None or res.fun<best.fun: best=res
    return best.x, -best.fun
if __name__=='__main__':
    key=sys.argv[1]; seed=tuple(map(float,sys.argv[2:4])); p0=list(map(float,sys.argv[4:11]))
    res=[]
    starts=[p0]+[list(np.array(p0)+np.array([0,0,0,0,a,b,c])) for a,b,c in [(25,0,0),(-25,0,0),(0,0,25),(0,0,-25),(20,20,10),(-20,-20,-10)]]
    for q in starts:
        x,iou=fit(key,q,seed); x,iou=fit(key,list(x),seed); res.append((iou,x)); print(key,'IoU %.3f'%iou,np.round(x,2).tolist(),flush=True)
    iou,x=max(res,key=lambda t:t[0])
    json.dump(dict(key=key,iou=iou,p=list(map(float,x))),open('work/fit_%s.json'%key,'w'))
