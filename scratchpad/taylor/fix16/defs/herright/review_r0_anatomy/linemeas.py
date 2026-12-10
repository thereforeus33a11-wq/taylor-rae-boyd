import json, numpy as np
from PIL import Image
from scipy.ndimage import median_filter, map_coordinates
import sys
img=sys.argv[1]; kind=sys.argv[2]
a=np.array(Image.open(img).convert('RGB')).astype(float)
L=a@[0.299,0.587,0.114]
bg=median_filter(L,size=15)
def poly(pts,n=200):
    pts=np.array(pts,float); seg=np.sqrt(((pts[1:]-pts[:-1])**2).sum(1)); t=np.concatenate([[0],np.cumsum(seg)])
    s=np.linspace(0,t[-1],n); x=np.interp(s,t,pts[:,0]); y=np.interp(s,t,pts[:,1]); return x,y,t[-1]
def meas(name,pts):
    x,y,ln=poly(pts)
    # tangent normals
    dx=np.gradient(x); dy=np.gradient(y); nn=np.hypot(dx,dy); nx=-dy/nn; ny=dx/nn
    offs=np.linspace(-4,4,33)
    prof=[]
    for o in offs:
        prof.append(map_coordinates(L,[y+ny*o,x+nx*o],order=1))
    prof=np.array(prof)  # 33 x n
    bgv=map_coordinates(bg,[y,x],order=1)
    mn=prof.min(0); depth=np.clip(bgv-mn,0,None)
    cov=(np.clip(bgv[None,:]-prof,0,None)/np.maximum(bgv[None,:]-20,1)).sum(0)*(offs[1]-offs[0])
    i=np.argmax(depth)
    print('%-26s len %4.0f  core luma min %5.1f  depth max %5.1f med(mid60%%) %5.1f  cov px max %.2f med %.2f  peak at %.2f'%(name,ln,mn.min(),depth.max(),np.median(depth[40:160]),cov.max(),np.median(cov[40:160]),i/199))
d=json.load(open(sys.argv[3])); items=d['items'] if isinstance(d,dict) else d
for it in items:
    if it['type']=='line': meas(it['name'],it['points'])
ex={'v14 serratus':[(868,691),(886,712),(905,734)],'v14 oblique':[(934,872),(940,920),(948,980),(956,1040),(957,1058)],'v14 elbow':[(734,785),(736,800),(738,817)],'v14 groin crease':[(957,1020),(962,1070),(968,1120),(975,1150),(982,1168)],'v14 underbust':[(880,618),(930,636),(981,647)]}
for k,v in ex.items(): meas(k,v)
