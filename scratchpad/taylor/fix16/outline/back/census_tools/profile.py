import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.ndimage import map_coordinates, gaussian_filter1d
from skimage import measure

B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census/'
BG=np.array([203,202,202])

def load(v):
    return np.asarray(Image.open(B+v+'_v14.png').convert('RGB')).astype(float)

def figmask(a):
    d=np.abs(a-BG).sum(2)
    m=d>18
    m=ndi.binary_fill_holes(m)
    lab,n=ndi.label(m)
    sizes=ndi.sum(m,lab,range(1,n+1))
    k=np.argmax(sizes)+1
    specks=[(i+1,int(s)) for i,s in enumerate(sizes) if i+1!=k]
    return lab==k, lab, specks

def analyse(v):
    a=load(v)
    m,lab,specks=figmask(a)
    luma=a@[0.299,0.587,0.114]
    cs=measure.find_contours(m.astype(float),0.5)
    c=max(cs,key=len)
    # resample contour at 1px arc length
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
    s=np.arange(0,d[-1],1.0)
    cy=np.interp(s,d,c[:,0]); cx=np.interp(s,d,c[:,1])
    sy=gaussian_filter1d(cy,6,mode='wrap'); sx=gaussian_filter1d(cx,6,mode='wrap')
    ty=np.gradient(sy); tx=np.gradient(sx); nrm=np.hypot(ty,tx)+1e-9
    ty/=nrm; tx/=nrm
    # normal pointing outward: test
    ny,nx=tx,-ty
    # check orientation: sample inside
    test=m[np.clip((sy+3*ny).astype(int),0,m.shape[0]-1),np.clip((sx+3*nx).astype(int),0,m.shape[1]-1)].mean()
    if test>0.5: ny,nx=-ny,-nx
    ts=np.arange(-20,6.01,0.25)
    Y=sy[:,None]+ts[None,:]*ny[:,None]; X=sx[:,None]+ts[None,:]*nx[:,None]
    L=map_coordinates(luma,[Y,X],order=1,mode='nearest')
    R=map_coordinates(a[...,0],[Y,X],order=1); G=map_coordinates(a[...,1],[Y,X],order=1); Bc=map_coordinates(a[...,2],[Y,X],order=1)
    dark=L<100
    band=(Bc>R+8)&(L>130)&(Bc>170)
    res=[]
    for i in range(len(s)):
        dk=dark[i]; bd=band[i]
        idx=np.nonzero(dk)[0]
        if len(idx)==0:
            dw=0; dcen=np.nan; dout=np.nan; din=np.nan
        else:
            # take the dark run closest to outer contour (t~0)
            runs=np.split(idx,np.nonzero(np.diff(idx)>1)[0]+1)
            best=min(runs,key=lambda r: abs(ts[r].mean()))
            dw=len(best)*0.25; dcen=ts[best].mean(); dout=ts[best].max(); din=ts[best].min()
        bidx=np.nonzero(bd)[0]
        if len(bidx):
            bruns=np.split(bidx,np.nonzero(np.diff(bidx)>2)[0]+1)
            # band inside dark: run with max t < din
            ins=[r for r in bruns if not np.isnan(din) and ts[r].max()<=din+0.5]
            outs=[r for r in bruns if not np.isnan(dout) and ts[r].min()>=dout-0.5]
            bw_in=sum(len(r) for r in ins)*0.25
            bw_out=sum(len(r) for r in outs)*0.25
            b_inner=ts[min(ins,key=lambda r: ts[r].min())].min() if ins else np.nan
        else:
            bw_in=bw_out=0; b_inner=np.nan
        res.append((float(cx[i]),float(cy[i]),float(sx[i]),float(sy[i]),dw,dcen,bw_in,bw_out,b_inner))
    res=np.array(res)
    # wobble: deviation of raw contour from smoothed (sigma 6) along normal
    dev=(cy-sy)*ny+(cx-sx)*nx
    return a,m,specks,res,dev,ny,nx

if __name__=='__main__':
    for v in ['bare','clothed']:
        a,m,specks,res,dev,ny,nx=analyse(v)
        np.save(O+'../census_tools/prof_%s.npy'%v,np.c_[res,dev,ny,nx])
        print(v,'contour len',len(res),'specks',specks[:20], len(specks))
