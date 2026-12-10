import json, sys, numpy as np
from PIL import Image
from scipy.interpolate import splprep, splev
from scipy.ndimage import map_coordinates
from skimage.color import rgb2lab
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
D=T+'fix16/defs/herleft/'
kind=sys.argv[1] if len(sys.argv)>1 else 'bare'
b=np.array(Image.open(T+f'fix14/herleft/{kind}_v14.png').convert('RGB')).astype(float)/255
c=np.array(Image.open(D+f'{kind}_v16defs.png').convert('RGB')).astype(float)/255
Lb=rgb2lab(b)[...,0]; Lc=rgb2lab(c)[...,0]
items=json.load(open(D+f'{kind}_strokes.json'))['items']
def samp(img,x,y):
    return map_coordinates(img,[y,x],order=1)
def fwhm(p,dx):
    # p: depth profile (positive = darker)
    i=p.argmax(); h=p[i]/2
    if p[i]<=0: return 0
    l=i
    while l>0 and p[l]>h: l-=1
    r=i
    while r<len(p)-1 and p[r]>h: r+=1
    # linear interp
    def ip(a,b_):
        return a+(h-p[a])/(p[b_]-p[a]+1e-9)*(b_-a)
    left=ip(l,l+1) if l<i else l
    right=ip(r,r-1) if r>i else r
    return abs(right-left)*dx
for it in items:
    if it['type']!='line': continue
    pts=np.array(it['points'])
    tck,u=splprep([pts[:,0],pts[:,1]],s=0,k=min(3,len(pts)-1))
    uu=np.linspace(0,1,41)
    x,y=splev(uu,tck); dx_,dy_=splev(uu,tck,der=1)
    n=np.stack([-np.array(dy_),np.array(dx_)],1); n/=np.linalg.norm(n,axis=1,keepdims=True)
    off=np.arange(-6,6.01,0.25)
    print('==',it['name'], 'len~%.1f'%np.sum(np.hypot(np.diff(x),np.diff(y))))
    rows=[]
    for k in range(len(uu)):
        X=x[k]+n[k,0]*off; Y=y[k]+n[k,1]*off
        pb=samp(Lb,X,Y); pc=samp(Lc,X,Y)
        dep=pb-pc  # added depth by layer
        # local skin: max of base L in the window edges
        skin=np.median(np.r_[pc[:6],pc[-6:]])
        tot=skin-pc
        core=pc.min()
        rgb=[samp(c[...,j]*255,np.array([x[k]+n[k,0]*off[tot.argmax()]]),np.array([y[k]+n[k,1]*off[tot.argmax()]]))[0] for j in range(3)]
        rows.append((k,x[k],y[k],dep.max(),tot.max(),fwhm(tot,0.25),rgb))
    for r in rows[::4]:
        print('  u%2d (%.0f,%.0f) addedL %.1f  depthL %.1f fwhm %.2f core (%d,%d,%d)'%(r[0],r[1],r[2],r[3],r[4],r[5],*r[6]))
    d=np.array([r[4] for r in rows]); f=np.array([r[5] for r in rows])
    print('  peak depth %.1f, median depth(mid 60%%) %.1f, fwhm at peak-depth samples median %.2f'%(d.max(), np.median(d[8:33]), np.median(f[8:33])))
