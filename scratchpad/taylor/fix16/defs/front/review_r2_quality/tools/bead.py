"""bead.py KIND IMG(v14|v16) x,y x,y ... : contrast along a polyline (refined centre via darkest within +-2 px,
perpendicular bilinear 0.25 step). Reports contrast series stats: mean, CV of detrended contrast (beading index),
max |second difference|."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
k,which=sys.argv[1],sys.argv[2]; pts=np.array([[float(v) for v in s.split(',')] for s in sys.argv[3:]])
p=f'{T}/fix14/front/{k}_v14.png' if which=='v14' else f'{T}/fix16/defs/front/{k}_v16defs.png'
L=np.array(Image.open(p).convert('RGB')).astype(float)@[0.299,0.587,0.114]
seg=np.diff(pts,axis=0); sl=np.hypot(*seg.T); cum=np.r_[0,np.cumsum(sl)]
off=np.arange(-4,4.001,0.25); con=[]
for si in np.arange(0,cum[-1],0.5):
    i=min(np.searchsorted(cum,si,side='right')-1,len(seg)-1); t=(si-cum[i])/sl[i]
    q=pts[i]+t*seg[i]; d=seg[i]/sl[i]; n=np.array([-d[1],d[0]])
    pr=ndi.map_coordinates(L,[q[1]+off*n[1],q[0]+off*n[0]],order=1)
    bg=max(np.median(pr[:4]),np.median(pr[-4:])); con.append(bg-pr[8:25].min())
con=np.array(con); sm=ndi.uniform_filter1d(con,9,mode='nearest')
r=(con-sm)/np.maximum(sm,1)
mid=slice(len(con)//6, len(con)-len(con)//6)
print(f'{which} n{len(con)} mean {con[mid].mean():.1f}  bead index (std of detrended/smooth, middle 2/3) {r[mid].std()*100:.1f}%  max dip {r[mid].min()*100:.1f}%')
