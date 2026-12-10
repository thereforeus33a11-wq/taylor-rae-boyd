# Head silhouette (figure above a cut line) via background flood fill; moments and row centres.
import sys, json, math, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src=sys.argv[1]; ycut=int(sys.argv[2]); outp=sys.argv[3]
a=np.array(Image.open(src).convert('RGB')).astype(int); L=a.mean(2); sat=a.max(2)-a.min(2)
bgc=np.median(a[20:60,20:200].reshape(-1,3),0)
d=np.abs(a-bgc).max(2)
bgish=d<int(sys.argv[4]) if len(sys.argv)>4 else d<9
lab,n=ndi.label(bgish); bl=np.unique(np.r_[lab[0],lab[:,0],lab[:,-1]]); bl=bl[bl>0]; bg=np.isin(lab,bl)
fig=~bg; fig=ndi.binary_opening(fig,iterations=1); fig[ycut:]=False
lab,n=ndi.label(fig); sz=np.bincount(lab.ravel()); sz[0]=0; fig=lab==sz.argmax()
ys,xs=np.nonzero(fig)
cx,cy=xs.mean(),ys.mean(); cov=np.cov(np.c_[xs,ys].T); w,v=np.linalg.eigh(cov); maj=v[:,1]
ang=math.degrees(math.atan2(maj[0],maj[1]))  # angle of major axis from vertical; + = lower end to image-right
if ang>90: ang-=180
if ang<-90: ang+=180
rows={}
for y in range(ys.min(),ycut,10):
    xx=np.nonzero(fig[y])[0]
    if len(xx): rows[int(y)]=(int(xx.min()),int(xx.max()),float((xx.min()+xx.max())/2))
Image.fromarray((fig*255).astype(np.uint8)).crop((500,0,1200,ycut+10)).save(outp+'_sil.png')
res=dict(ycut=ycut,centroid=(float(cx),float(cy)),major_axis_deg_from_vertical=ang,eig=w.tolist(),top=(int(xs[ys==ys.min()].mean()),int(ys.min())),rows=rows,bg=bgc.tolist())
json.dump(res,open(outp+'_sil.json','w'),indent=1); print(json.dumps({k:v for k,v in res.items() if k!='rows'}))
for y,r in rows.items(): print(y,r)
