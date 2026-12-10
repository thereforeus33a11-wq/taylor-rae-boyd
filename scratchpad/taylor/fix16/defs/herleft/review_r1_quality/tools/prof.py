import numpy as np, json, sys
from PIL import Image
from scipy.interpolate import splprep, splev
from scipy.ndimage import map_coordinates
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
def L(a): return a[...,:3].astype(float)@[0.299,0.587,0.114]
def curve(pts,step=0.5):
    p=np.asarray(pts,float)
    if len(p)<4:
        k=len(p)-1
    else: k=3
    tck,u=splprep([p[:,0],p[:,1]],s=0,k=k)
    uu=np.linspace(0,1,2000); x,y=splev(uu,tck)
    d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    s=np.arange(0,d[-1],step)
    xs=np.interp(s,d,x); ys=np.interp(s,d,y)
    dx=np.gradient(xs); dy=np.gradient(ys); n=np.hypot(dx,dy); return xs,ys,-dy/n,dx/n,s
def profile(img,xs,ys,nx,ny,half=6,st=0.25):
    o=np.arange(-half,half+st/2,st)
    X=xs[:,None]+o[None]*nx[:,None]; Y=ys[:,None]+o[None]*ny[:,None]
    return o,map_coordinates(img,[Y,X],order=1,mode='nearest')
def analyse(img,base,pts,half=6,label=''):
    xs,ys,nx,ny,s=curve(pts)
    o,P=profile(img,xs,ys,nx,ny,half)
    o,PB=profile(base,xs,ys,nx,ny,half)
    rows=[]
    for i in range(len(xs)):
        p=P[i]; c=len(o)//2
        w=(np.abs(o)<=2.5)
        j=np.argmin(np.where(w,p,1e9))
        skin=np.median(np.r_[p[np.abs(o)>=4.5]])
        dep=skin-p[j]
        # fwhm
        if dep>3:
            half_l=skin-dep/2
            # walk
            a=j
            while a>0 and p[a]<half_l: a-=1
            b=j
            while b<len(p)-1 and p[b]<half_l: b+=1
            fw=(b-a)*0.25
            # 10-90 edge width each side
            def ew(dirn):
                k=j; lv10=skin-0.1*dep; lv90=skin-0.9*dep
                k90=None;k10=None
                while 0<k<len(p)-1:
                    if k90 is None and p[k]>=lv90: k90=k
                    if p[k]>=lv10: k10=k; break
                    k+=dirn
                if k90 is None or k10 is None: return np.nan
                return abs(k10-k90)*0.25
            e=np.nanmean([ew(-1),ew(1)])
        else: fw=np.nan; e=np.nan
        rows.append((s[i],xs[i],ys[i],o[j],dep,fw,e))
    return np.array(rows)
if __name__=='__main__':
    k=sys.argv[1]
    comp=L(np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB')))
    base=L(np.asarray(Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB')))
    d=json.load(open(f'{H}/{k}_strokes.json'))
    for it in d['items']:
        if it['type']!='line': continue
        r=analyse(comp,base,it['points'])
        rb=analyse(base,base,it['points'])
        dep=r[:,4]; 
        # beading: count local extrema in depth smoothed slightly over 1px
        dd=np.convolve(dep,np.ones(3)/3,'same')
        ext=np.sum((np.diff(np.sign(np.diff(dd)))!=0))
        valid=dep>3
        print(f"{it['name']:24s} len {r[-1,0]:5.1f} depth max {dep.max():5.1f} (base {rb[:,4].max():5.1f}) median-valid {np.median(dep[valid]) if valid.any() else 0:5.1f} fwhm med {np.nanmedian(r[valid,5]) if valid.any() else 0:4.2f} max {np.nanmax(r[valid,5]) if valid.any() else 0:4.2f} edge10-90 med {np.nanmedian(r[valid,6]) if valid.any() else 0:4.2f} off med {np.median(r[valid,3]) if valid.any() else 0:+.2f} extrema {ext}")
        # print coarse depth trace every 3px
        idx=np.arange(0,len(r),6)
        print('   depth:', ' '.join(f'{v:.0f}' for v in dep[idx]))
        print('   base :', ' '.join(f'{v:.0f}' for v in rb[idx,4]))
        print('   fwhm :', ' '.join('-' if np.isnan(v) else f'{v:.1f}' for v in r[idx,5]))
