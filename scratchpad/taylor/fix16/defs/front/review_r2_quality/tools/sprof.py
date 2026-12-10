"""sprof.py KIND STROKE_NAME [step] [halfwidth]: perpendicular profiles along a stroke from KIND_strokes.json.
Prints: arc pos, xy, layer alpha cov width, composite contrast/FWHM/offset of darkest/minima count, base contrast/FWHM, composite core RGB."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
F=T+'/fix16/defs/front'
k=sys.argv[1]; name=sys.argv[2]; step=float(sys.argv[3]) if len(sys.argv)>3 else 2; hw=float(sys.argv[4]) if len(sys.argv)>4 else 5
d=json.load(open(f'{F}/{k}_strokes.json')); items=d['items'] if isinstance(d,dict) else d
it=[i for i in items if i.get('name')==name][0]
pts=np.array(it['points'],float)
lay=np.array(Image.open(f'{F}/{k}_defs_layer.png')).astype(float); A=lay[...,3]/255
c=np.array(Image.open(f'{F}/{k}_v16defs.png').convert('RGB')).astype(float)
b=np.array(Image.open(f'{T}/fix14/front/{k}_v14.png').convert('RGB')).astype(float)
Lc=c@[0.299,0.587,0.114]; Lb=b@[0.299,0.587,0.114]
seg=np.diff(pts,axis=0); sl=np.hypot(*seg.T); keep=sl>1e-6; seg=seg[keep]; P0=pts[:-1][keep]; sl=sl[keep]; cum=np.r_[0,np.cumsum(sl)]
def samp(img,x,y,o=1): return ndi.map_coordinates(img,[y,x],order=o)
off=np.arange(-hw,hw+0.001,0.25)
def fwhm(dk):
    m=dk.max(); 
    if m<6: return 0,m,0,0
    j=int(np.argmax(dk)); h=m/2
    l=j
    while l>0 and dk[l]>h: l-=1
    r=j
    while r<len(dk)-1 and dk[r]>h: r+=1
    mins=sum(1 for q in range(2,len(dk)-2) if dk[q]>=dk[q-1] and dk[q]>=dk[q+1] and dk[q]>max(10,0.35*m) and (dk[q]>dk[q-2]+1.5 and dk[q]>dk[q+2]+1.5))
    return (r-l)*0.25,m,off[j],mins
for si in np.arange(0,cum[-1]+0.01,step):
    i=min(np.searchsorted(cum,si,side='right')-1,len(seg)-1); t=(si-cum[i])/sl[i]
    p=P0[i]+t*seg[i]; dd=seg[i]/sl[i]; n=np.array([-dd[1],dd[0]])
    xs=p[0]+off*n[0]; ys=p[1]+off*n[1]
    a=samp(A,xs,ys); lc=samp(Lc,xs,ys); lb=samp(Lb,xs,ys)
    cov=a.sum()*0.25
    bg=max(np.median(lc[:4]),np.median(lc[-4:])); fc,mc,oc,nc=fwhm(bg-lc)
    bgb=max(np.median(lb[:4]),np.median(lb[-4:])); fb,mb,ob,nb=fwhm(bgb-lb)
    j=np.argmin(lc); core=[int(samp(c[...,q],[xs[j]],[ys[j]],0)[0]) for q in range(3)]
    print('%5.1f (%6.1f,%6.1f) amax %.2f cov %.2f | v16 con %5.1f fw %4.2f off %+5.2f mins %d core %s | v14 con %5.1f fw %4.2f off %+5.2f mins %d'%(si,p[0],p[1],a.max(),cov,mc,fc,oc,nc,core,mb,fb,ob,nb))
