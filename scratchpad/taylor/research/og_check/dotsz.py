import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from fk3 import analyse
def dotstats(f,box,region_mask=None,tone=None,win=12,**kw):
    A=analyse(f,box,**kw); x0,y0,x1,y1=box
    my,mx=A['mins']; my=my-y0; mx=mx-x0
    ok=A['valid'][my,mx]
    if region_mask is not None: ok&=region_mask[my,mx]
    my,mx=my[ok],mx[ok]
    r=A['ratio']; img=A['img']; bgc=A['bgc']
    out=[]
    for y,x in zip(my,mx):
        rmin=r[y,x]; half=1-(1-rmin)/2
        ya,yb=max(0,y-win),min(r.shape[0],y+win+1); xa,xb=max(0,x-win),min(r.shape[1],x+win+1)
        sub=r[ya:yb,xa:xb]<half
        lab,_=ndi.label(sub); l=lab[y-ya,x-xa]
        if l==0: continue
        m=lab==l; a=m.sum()
        if m[0,:].any() or m[-1,:].any() or m[:,0].any() or m[:,-1].any(): continue
        ys,xs=np.where(m); h=np.ptp(ys)+1; w=np.ptp(xs)+1
        # darkest pixel colour in the dot (raw), bg colour
        Yraw=img[ya:yb,xa:xb]
        lum=(0.2126*Yraw[...,0]+0.7152*Yraw[...,1]+0.0722*Yraw[...,2])
        lm=np.where(m,lum,1e9); k=np.unravel_index(np.argmin(lm),lm.shape)
        core=Yraw[k]; bg=np.array([c[y,x] for c in bgc])
        t=None if tone is None else tone[y,x]
        out.append(dict(x=x+x0,y=y+y0,rmin=rmin,area=a,d=2*np.sqrt(a/np.pi),asp=max(h,w)/min(h,w),core=core,bg=bg,tone=t))
    return out,A
def summarize(name,dots,area_px=None):
    if not dots: print(name,'none'); return
    d=np.array([o['d'] for o in dots]); asp=np.array([o['asp'] for o in dots]); rm=np.array([o['rmin'] for o in dots])
    pts=np.array([[o['x'],o['y']] for o in dots],float)
    nn=cKDTree(pts).query(pts,k=2)[0][:,1] if len(pts)>2 else np.array([np.nan])
    s='%s n=%d diam med %.1f p10 %.1f p90 %.1f max %.1f | CV %.2f | bbox asp med %.2f p90 %.2f | contrast(1-rmin) med %.2f | NN med %.1f px = %.1f diam'%(
        name,len(d),np.median(d),np.percentile(d,10),np.percentile(d,90),d.max(),d.std()/d.mean(),np.median(asp),np.percentile(asp,90),np.median(1-rm),np.median(nn),np.median(nn)/np.median(d))
    if area_px:
        lam=len(pts)/area_px; R=np.mean(nn)/(0.5/np.sqrt(lam)); s+=' | Clark-Evans R %.2f'%R
    print(s)
