import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
hrn=A(R+'bulge_match/final/clothed_hisright.png',True); hro=A(R+'fly_closed/final/clothed_hisright.png',True); hl=A(R+'fly_closed/final/clothed_hisleft.png')
S=np.zeros_like(hl); S[:,2:]=hl[:,:-2]
L=lambda a:a@np.array([0.299,0.587,0.114])
ch=np.load('ch_hisright.npy')[:,::-1]
core=ch&(np.abs(hrn-S).max(2)<=1)
core[:900]=0  # below the junction warp
core=ndi.binary_closing(core,iterations=3); core=ndi.binary_fill_holes(core)
lab,n=ndi.label(core); sz=ndi.sum(core,lab,range(1,n+1)); core=lab==(1+np.argmax(sz))
print('arm core px',core.sum())
ys,xs=np.nonzero(core); print('core box x %d-%d rows %d-%d'%(xs.min(),xs.max(),ys.min(),ys.max()))
def halo(img,cm,label):
    l=L(img)
    d=ndi.distance_transform_edt(~cm)
    ring=(d>=2)&(d<=5); sur=(d>=7)&(d<=14)
    ring[:900]=0; sur[:900]=0
    # local surround median via masked mean filter (11x11)
    num=ndi.uniform_filter(np.where(sur,l,0),15); den=ndi.uniform_filter(sur.astype(float),15)
    loc=np.where(den>0.05,num/np.maximum(den,1e-6),np.nan)
    diff=l[ring]-loc[ring]
    ok=~np.isnan(diff); diff=diff[ok]
    print(label,'ring px',ok.sum(),'mean(ring - surround) %.2f mean|.| %.2f ; px >10 lighter: %d ; >15 lighter: %d'%(diff.mean(),np.abs(diff).mean(),(diff>10).sum(),(diff>15).sum()))
    return ring,loc,l
ring,loc,l=halo(hrn,core,'his-right new')
# baseline: hl around its own arm (core shifted -2)
cl=np.zeros_like(core); cl[:,:-2]=core[:,2:]
halo(hl,cl,'his-left (reference)')
# where are the lighter px on his-right new
d=l-loc; m=ring&(d>10)
ys,xs=np.nonzero(m)
if len(ys):
    H,_,_=np.histogram2d(ys,xs,bins=[np.arange(900,1500,40),np.arange(780,1000,40)])
    print('lighter>10 px by (row bin x col bin):'); print(np.arange(900,1500,40)[:-1]); print(H.astype(int))
    # how many of these are changed (rebuilt) vs untouched original px
    print('of which changed px:',(m&ch).sum(),' untouched:',(m&~ch).sum())
np.save('arm_core.npy',core)
