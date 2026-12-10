import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize
from common import *
def measure(k,box,thr=40,minlen=12,show=True,label=''):
    a=np.asarray(load(k)).astype(float)
    x0,y0,x1,y1=box
    pad=12
    sub=a[y0-pad:y1+pad,x0-pad:x1+pad]
    L=sub@np.array([0.299,0.587,0.114])
    bg=ndimage.grey_closing(L,size=(13,13))
    bg=ndimage.uniform_filter(bg,5)
    D=bg-L
    m=D>thr
    m[:pad,:]=0;m[-pad:,:]=0;m[:,:pad]=0;m[:,-pad:]=0
    sk=skeletonize(m)
    lab,n=ndimage.label(sk,structure=np.ones((3,3)))
    res=[]
    for i in range(1,n+1):
        yy,xx=np.nonzero(lab==i)
        if len(yy)<minlen: continue
        P=np.stack([xx,yy],1).astype(float)
        c=P.mean(0); u,s,vt=np.linalg.svd(P-c); ax=vt[0]
        t=(P-c)@ax; o=np.argsort(t); P=P[o]; t=t[o]
        W=[];C=[];RGB=[]
        for j in range(len(P)):
            nb=P[max(0,j-4):j+5]; cc=nb.mean(0)
            if len(nb)>=3:
                _,_,v=np.linalg.svd(nb-cc); d=v[0]
            else: d=ax
            nrm=np.array([-d[1],d[0]])
            s_=np.arange(-6,6.01,0.25)
            xs=P[j,0]+s_*nrm[0]; ys=P[j,1]+s_*nrm[1]
            prof=ndimage.map_coordinates(D,[ys,xs],order=1)
            ip=np.argmax(prof); pk=prof[ip]
            if pk<=0: continue
            h=pk/2
            l=ip
            while l>0 and prof[l]>h: l-=1
            r=ip
            while r<len(prof)-1 and prof[r]>h: r+=1
            # linear interp
            def interp(i0,i1):
                p0,p1=prof[i0],prof[i1]
                return s_[i0]+(h-p0)/(p1-p0+1e-9)*(s_[i1]-s_[i0])
            wl=interp(l,l+1) if l<ip else s_[l]; wr=interp(r-1,r) if r>ip else s_[r]
            W.append(wr-wl); C.append(pk)
            rgb=[ndimage.map_coordinates(sub[...,q],[[ys[ip]],[xs[ip]]],order=1)[0] for q in range(3)]
            RGB.append(rgb)
        W=np.array(W);C=np.array(C);RGB=np.array(RGB)
        if len(W)<minlen: continue
        nW=len(W)
        seg=lambda a_,b_: W[int(a_*nW):max(int(a_*nW)+1,int(b_*nW))]
        dk=np.argsort(C)[-max(3,nW//5):]
        r=dict(comp=i,n=nW,x=(x0-pad+int(P[:,0].min()),x0-pad+int(P[:,0].max())),y=(y0-pad+int(P[:,1].min()),y0-pad+int(P[:,1].max())),
               ends=((x0-pad+int(P[0,0]),y0-pad+int(P[0,1])),(x0-pad+int(P[-1,0]),y0-pad+int(P[-1,1]))),
               fwhm_peak=round(float(np.percentile(W,90)),2),fwhm_mid=round(float(np.median(seg(0.3,0.7))),2),
               fwhm_end_a=round(float(np.median(seg(0,0.12))),2),fwhm_end_b=round(float(np.median(seg(0.88,1.0))),2),
               contrast_peak=int(np.percentile(C,90)),core_rgb=tuple(int(v) for v in np.median(RGB[dk],0)))
        res.append(r)
        if show: print(label,k,r)
    return res
