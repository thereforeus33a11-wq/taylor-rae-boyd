import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
lum=lambda a:a@np.array([0.299,0.587,0.114])
hrn=A(R+'bulge_match/final/clothed_hisright.png',True); hro=A(R+'fly_closed/final/clothed_hisright.png',True); hl=A(R+'fly_closed/final/clothed_hisleft.png')
ch=np.load('ch_hisright.npy')[:,::-1]
Ln=ndi.median_filter(lum(hrn),size=(1,3)); Lo=ndi.median_filter(lum(hro),size=(1,3))
E=json.load(open('arm_edges.json'))
res=[]
for x in range(868,946):
    c=np.nonzero(ch[815:880,x])[0]
    if not len(c): continue
    ys=815+c[0]; yq=max(ys,830)
    if not (E['hrn']['front'][str(yq)]+5 < x < E['hrn']['back'][str(yq)]-5): continue
    for k,(a0,a1,b0,b1) in enumerate([(ys-3,ys,ys+4,ys+7),(ys-2,ys,ys+2,ys+4)]):
        pass
    res.append((Ln[ys+4:ys+7,x].mean()-Ln[ys-3:ys,x].mean(), Lo[ys+4:ys+7,x].mean()-Lo[ys-3:ys,x].mean()))
r=np.array(res)
print('tight (3 rows above feather top vs 3 rows below feather end): new mean|step| %.2f, 5-col mean |step| %.2f ; old natural %.2f'%(np.abs(r[:,0]).mean(), np.abs(np.convolve(r[:,0],np.ones(5)/5,'valid')).mean(), np.abs(r[:,1]).mean()))
# edge continuity 812-912 using outline walk (reuse va3 method quickly)
def edges(a,y,xc):
    l=ndi.gaussian_filter1d(lum(a[y]),0.6)
    def walk(step):
        x=xc
        while 600<x<1100 and l[x]>=110: x+=step
        seg=range(x,x+6*step,step); xm=min(seg,key=lambda q:l[q]); inside=l[x-4*step]; t=0.5*(inside+l[xm]); q=x-4*step
        while q!=xm:
            if (l[q]-t)*(l[q+step]-t)<=0 and l[q]!=l[q+step]: return q+step*(l[q]-t)/(l[q]-l[q+step])
            q+=step
        return float(x)
    return walk(-1),walk(1)
for nm,a in (('new',hrn),('old',hro)):
    xc=905; F=[];B=[]
    for y in range(805,915):
        f,b=edges(a,y,int(xc)); F.append(f); B.append(b); xc=(f+b)/2
    F=np.array(F);B=np.array(B)
    sf=np.abs(np.diff(F)); sb=np.abs(np.diff(B))
    print(nm,'rows 805-914 front max step %.2f at %d, back max step %.2f at %d'%(sf.max(),806+sf.argmax(),sb.max(),806+sb.argmax()))
    print('  back edge rows 812-840:',[round(v,1) for v in B[7:36]])
