# s6a: far-leg sliver (DECISIONS E). Along the thigh, knee and upper/mid shin the far leg is hidden behind the
# near leg: the near leg's front line becomes the silhouette (bg beyond it). The far leg emerges from behind the
# near shin at y~1990 and diverges smoothly to its ankle/foot (the existing far ankle and foot are kept).
# Same geometry in both images.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
Y_A,Y_E,Y_J=1199,1990,2172     # start, emergence, join with the old far line
def lines(I):
    L=lum(I); rows=[]
    for y in range(Y_A,Y_J+12):
        x=1100
        while abs(L[y,x]-201)<4 and x>700: x-=1
        runs=[]; inrun=False
        for k in range(80):
            xp=x-k; d=L[y,xp]<90
            if d and not inrun: st=xp; inrun=True
            if not d and inrun: runs.append((xp+1,st)); inrun=False
            if len(runs)==2: break
        rows.append((y,x,runs))
    return L,rows
def wcen(L,y,a,b):
    xs=np.arange(a-1,b+2); w=np.clip((150-L[y,xs])/150,0,1)
    return float((xs*w).sum()/max(w.sum(),1e-3)), float(w.sum())
C=load('w/s5f_C.png').astype(np.float32); B=load('w/s5f_B.png').astype(np.float32)
L,rows=lines(C)
ys=[];xn=[];wn=[];xo=[];wo=[]
for (y,x,runs) in rows:
    if len(runs)>=2 and y>=1446:
        inner=runs[1]; outer=runs[0]
        c,w=wcen(L,y,*inner); co,wo_=wcen(L,y,*outer)
    else:
        a,b=runs[0]
        # sub-pixel outer (bg-side) edge of the line at L=110, centre 1.75 px inward (the bg side is clean,
        # the inner side merges with the flap/groin lines near the top)
        xs_=np.arange(b-1,b+4); l_=L[y,xs_]
        k=np.nonzero(l_>=110)[0]; k=k[0] if len(k) else 4
        e=xs_[k-1]+(110-l_[k-1])/max(l_[k]-l_[k-1],1e-3) if k>0 else xs_[0]
        c=e-1.75; w=3.5; co=np.nan; wo_=np.nan
    ys.append(y); xn.append(c); wn.append(w); xo.append(co); wo.append(wo_)
ys=np.array(ys); xn=np.array(xn);
# the far line merges into the near line's outer edge above y 1446: ramp out that offset from 1400 to 1446
jj=[list(ys).index(y) for y in range(1448,1472)]
pf=np.polyfit(ys[jj],xn[jj],1)
_d=xn[list(ys).index(1444)]-np.polyval(pf,1444)
print('merge offset',_d)
for j,y in enumerate(ys):
    if 1400<=y<1446: xn[j]-=_d*(y-1400)/46.0
wn=np.array(wn); xo=np.array(xo); wo=np.array(wo)
xa=_g1d(xn,3.0); xb_=_g1d(xn,9.0); tw=np.clip((ys-1430)/30.0,0,1); xns=tw*xa+(1-tw)*xb_;  wns=np.clip(_g1d(np.clip(wn,2.6,4.2),10.0),3.0,3.8)
ok=~np.isnan(xo)
xo=np.interp(ys,ys[ok],xo[ok]); wo=np.interp(ys,ys[ok],np.clip(wo[ok],1.8,3.2))
xos=_g1d(xo,3.0); wos=np.clip(_g1d(wo,8.0),2.2,3.0)
# new far-line offset from the near line
dold=xos-xns
dk=np.array([[Y_E,0.0],[2020,4.0],[2060,9.5],[2100,15.0],[2140,20.5],[Y_J,dold[ys==Y_J][0]]])
dnew=np.interp(ys,dk[:,0],dk[:,1]); dnew[ys<Y_E]=0
xf=xns+dnew
def rimcols(I):
    r=[]
    for i,y in enumerate(ys):
        c=xns[i]; w=wns[i]
        xs_=np.arange(int(round(c-w/2-5.5)),int(round(c-w/2-3)))
        r.append(np.median(I[y,xs_],axis=0))
    r=np.array(r,np.float32)
    return np.stack([_g1d(r[:,k],3.0) for k in range(3)],1)
def render(I):
    global rims
    rims=rimcols(I)
    O=I.copy(); BG=np.array(BGC,np.float32)
    for i,y in enumerate(ys):
        if y>Y_J: break
        c=xns[i]; w=wns[i]; f=xf[i]; wf=wos[i] if dnew[i]>0 else 0.0
        # far-line width ramps in from the emergence point
        if dnew[i]>0: wf=wos[i]*np.clip(dnew[i]/4.0,0.35,1.0)
        rimc=rims[i]
        wtop=np.clip((y-Y_A)/5.0,0,1)
        a_old=c+w/2+0.5; b_old=xos[i]-wos[i]/2-0.5
        a_new=a_old; b_new=f-wf/2-0.5
        x0=int(np.floor(c-w/2-2.5)); x1=int(np.ceil(max(xos[i],c)+wos[i]+8))
        row=I[y].copy()
        for x in range(x0,x1+1):
            if dnew[i]>0 and x+0.5>a_new and x-0.5<b_new and b_new>a_new:
                u=(x-a_new)/max(b_new-a_new,1e-3); xs_=a_old+np.clip(u,0,1)*(b_old-a_old)
                xi=int(np.floor(xs_)); t=xs_-xi
                base=(1-t)*row[xi]+t*row[xi+1]
                # partial coverage at the strip's far edge
                cov_s=np.clip(b_new+0.5-x,0,1)
                base=cov_s*base+(1-cov_s)*BG
            else:
                base=BG.copy()
            cf=np.clip(wf/2+0.5-abs(x-f),0,1) if wf>0 else 0.0
            col=cf*INK+(1-cf)*base
            cn=np.clip(w/2+0.5-abs(x-c),0,1)
            col=cn*INK+(1-cn)*col
            if x<c:
                # inner half: clean rim band up to the stroke (removes wobble of the old inner edge)
                cn=np.clip(w/2+0.5-abs(x-c),0,1)
                col=cn*INK+(1-cn)*rimc
            O[y,x]=wtop*col+(1-wtop)*I[y,x]
    return O
C2=render(C); B2=render(B)
save(np.clip(C2,0,255).astype(np.uint8),'w/s6a_C.png'); save(np.clip(B2,0,255).astype(np.uint8),'w/s6a_B.png')
np.save('w/s6a_geom.npy',np.stack([ys,xns,wns,xf,dnew],1))
