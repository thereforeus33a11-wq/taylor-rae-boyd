import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
sys.path.insert(0,T+'/fix16/defs/tools'); import deflib as dl
def lum(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def prof(img, pts, curve='spline', half=6, search=3):
    C,s=dl.curve_points(dict(points=pts,curve=curve),spacing=1.0)
    C=np.asarray(C,float); L=lum(img.astype(float))
    d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; N=np.stack([-d[:,1],d[:,0]],1)
    res=[]
    t=np.arange(-half,half+0.01,0.25)
    for p,n in zip(C,N):
        xs=p[0]+t*n[0]; ys=p[1]+t*n[1]
        v=map_coordinates(L,[ys,xs],order=1)
        mid=np.abs(t)<=search
        i=np.argmin(np.where(mid,v,1e9)); core=v[i]
        bg=np.median(np.r_[v[:6],v[-6:]])
        # FWHM-ish: width where v < bg-(bg-core)/2
        dep=bg-core
        half_m=v<bg-dep/2
        # contiguous around i
        j0=i;j1=i
        while j0>0 and half_m[j0-1]: j0-=1
        while j1<len(v)-1 and half_m[j1+1]: j1+=1
        fw=(j1-j0+1)*0.25 if dep>3 else 0
        # pixel core rgb at nearest pixel
        cx,cy=int(round(xs[i])),int(round(ys[i]))
        res.append((dep,fw,core,img[cy,cx].tolist()))
    return res
def summ(name,img,pts,curve='spline'):
    r=prof(img,pts,curve)
    dep=np.array([a[0] for a in r]); fw=np.array([a[1] for a in r]); core=np.array([a[2] for a in r])
    k=np.argsort(dep)[-max(3,len(dep)//10):]
    rgb=np.array([r[i][3] for i in k]).mean(0).astype(int).tolist()
    print(f'{name:28s} n={len(r):3d} depth p50={np.median(dep):5.1f} p90={np.percentile(dep,90):5.1f} max={dep.max():5.1f} | fwhm p50={np.median(fw[dep>8]) if (dep>8).any() else 0:.2f} | core luma min={core.min():5.1f} | darkest10% rgb={rgb}')
if __name__=='__main__':
    for k in ['bare','clothed']:
        b=np.array(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB'))
        c=np.array(Image.open(f'{H}/{k}_v16defs.png').convert('RGB'))
        print('=====',k,'v14 reference lines')
        summ('v14 serratus',b,[[868,691],[886,712],[905,734]],'polyline')
        summ('v14 oblique',b,[[934,872],[940,920],[948,980],[956,1040],[957,1060]])
        summ('v14 elbow',b,[[734,785],[736,800],[738,817]])
        summ('v14 knee wedge (soft)',b,[[757,1622],[756,1645],[754,1670],[752,1693]])
        summ('v14 gfold (weak)',b,[[700,1297],[711,1295.5],[722,1294]],'polyline')
        print('----- new lines on v16defs')
        js=json.load(open(f'{H}/{k}_strokes.json'))
        for it in js['items']:
            if it['type']!='line': continue
            summ(it['name'],c,it['points'],it.get('curve','spline'))
