# t04f (bare): smooth the right-shoulder top kink and the right-flank jog by re-rendering the outline segment.
# Inside content (rim band + skin) is shifted to follow the new line; outside is background.
import sys; sys.path.insert(0,sys.path[0])
from geo import *
from strokes import render, catmull
from scipy.interpolate import UnivariateSpline, CubicHermiteSpline
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t04e.png'); C=L(D+'/stages2/C_t04e.png')
BGc=np.array([203,202,202.]); INK=(20,11,14)
o=B.copy()
def shift_lines(img, coords, shifts, axis, lo, hi):
    """resample each scanline: new[p] = old[p - shift] for p in [lo(t), hi(t))"""
    out=img.copy()
    for t,s in zip(coords,shifts):
        a,b=int(lo(t)),int(hi(t))
        if axis=='col':
            src=img[:,t]; ps=np.arange(a,b)-s
            for k in range(3): out[a:b,t,k]=np.interp(ps,np.arange(img.shape[0]),src[:,k])
        else:
            src=img[t]; ps=np.arange(a,b)-s
            for k in range(3): out[t,a:b,k]=np.interp(ps,np.arange(img.shape[1]),src[:,k])
    return out
# ---------- shoulder (columns) ----------
xs=np.arange(1000,1051)
tc=trace_cols(B,xs,446,half=5,thr=120); yc=tc[:,1]-0.5; h=tc[:,2]
ok=~np.isnan(yc)&(h<6)
# new centre: Hermite between anchors with matched slopes, through a smoothed middle
xa,xb=1006,1046
ia,ib=xa-1000,xb-1000
sa=(yc[ia+2]-yc[ia-2])/4; sb=(yc[ib+2]-yc[ib-2])/4
spl=UnivariateSpline(xs[ok],yc[ok],k=3,s=ok.sum()*0.6)
ys=yc.copy()
mid=(xs>=xa)&(xs<=xb)
ys[mid]=spl(xs[mid])
# blend ends
for k,x in enumerate(xs):
    if x<xa or x>xb: continue
    t=min((x-xa)/6,(xb-x)/6,1.0); t=t*t*(3-2*t); ys[k]=t*spl(x)+(1-t)*yc[k]
slope=np.gradient(ys)
wperp=3.0
hv=wperp*np.sqrt(1+slope**2)
yb_old=yc+np.where(ok,h,3)/2; yb_new=ys+hv/2
sh=np.where(mid,yb_new-yb_old,0)
F=shift_lines(o,list(xs),list(sh),'col',lambda t: 440,lambda t: 486)
path=np.stack([xs[mid]+0.5,ys[mid]+0.5],1)
path=catmull([tuple(p) for p in path[::3]],6)
msk=np.zeros((H,W),bool); msk[436:490,xa:xb+1]=True
o2,_=render(o,path,lambda u: np.full(np.shape(u),wperp),fill_neg=np.broadcast_to(BGc,(H,W,3)),fill_pos=F,ink=INK,mask=msk)
# keep only columns of the middle segment, with the inside shifted
o=np.where(msk[...,None],o2,o)
print('shoulder max shift %.2f'%np.abs(sh).max())
# ---------- right flank (rows) ----------
ys2=np.arange(950,1000)
tr=trace_rows(B,ys2,1007,half=4,thr=120); xc=tr[:,0]-0.5; hw=tr[:,2]
ya,yb=956,992
ia,ib=ya-950,yb-950
sa=(xc[ia+2]-xc[ia-2])/4; sb=(xc[ib+2]-xc[ib-2])/4
her=CubicHermiteSpline([ya,yb],[xc[ia],xc[ib]],[sa,sb])
xn=xc.copy(); m2=(ys2>=ya)&(ys2<=yb); xn[m2]=her(ys2[m2])
xl_old=xc-hw/2; hn=np.where(m2,np.median(hw[m2]),hw); xl_new=xn-hn/2
sh2=np.where(m2,xl_new-xl_old,0)
F2=shift_lines(o,list(ys2),list(sh2),'row',lambda t: 990,lambda t: 1040)
path2=np.stack([xn[m2]+0.5,ys2[m2]+0.5],1)
path2=catmull([tuple(p) for p in path2[::3]],6)
msk2=np.zeros((H,W),bool); msk2[ya:yb+1,985:1045]=True
# path travels down: right-hand (+) side = image-left = inside
o3,_=render(o,path2,lambda u: np.full(np.shape(u),2.15),fill_neg=np.broadcast_to(BGc,(H,W,3)),fill_pos=F2,ink=INK,mask=msk2)
o=np.where(msk2[...,None],o3,o)
print('flank max shift %.2f'%np.abs(sh2).max(), 'width',np.median(hw[m2]))
S(o,D+'/stages2/B_t04f.png'); S(C,D+'/stages2/C_t04f.png')
