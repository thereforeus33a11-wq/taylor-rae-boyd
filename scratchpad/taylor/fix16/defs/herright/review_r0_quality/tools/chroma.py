import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
sys.path.insert(0,T+'/fix16/defs/tools'); import deflib as dl
from skimage.color import rgb2lab
def lum(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def run(name,img,pts,curve='spline',half=6):
    C,s=dl.curve_points(dict(points=pts,curve=curve),spacing=1.0); C=np.asarray(C,float)
    d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; N=np.stack([-d[:,1],d[:,0]],1)
    f=img.astype(float); L=lum(f); t=np.arange(-half,half+0.01,0.25)
    cores=[];bgs=[];deps=[]
    for p,n in zip(C,N):
        xs=p[0]+t*n[0]; ys=p[1]+t*n[1]
        v=map_coordinates(L,[ys,xs],order=1); mid=np.abs(t)<=3
        i=np.argmin(np.where(mid,v,1e9))
        rgb=[map_coordinates(f[...,c],[[ys[i]],[xs[i]]],order=1)[0] for c in range(3)]
        bgr=[np.median(np.r_[map_coordinates(f[...,c],[ys[:6],xs[:6]],order=1),map_coordinates(f[...,c],[ys[-6:],xs[-6:]],order=1)]) for c in range(3)]
        cores.append(rgb); bgs.append(bgr); deps.append(np.median(np.r_[v[:6],v[-6:]])-v[i])
    cores=np.array(cores);bgs=np.array(bgs);deps=np.array(deps)
    k=np.argsort(deps)[-max(3,len(deps)//4):]
    core=cores[k].mean(0); bg=bgs[k].mean(0)
    lc=rgb2lab(core[None,None]/255)[0,0]; lb=rgb2lab(bg[None,None]/255)[0,0]
    dv=bg-core
    print(f'{name:26s} core={core.astype(int)} bg={bg.astype(int)} | core L*={lc[0]:.0f} C*={np.hypot(lc[1],lc[2]):.1f} bg C*={np.hypot(lb[1],lb[2]):.1f} | drop R:G:B = 1:{dv[1]/dv[0]:.2f}:{dv[2]/dv[0]:.2f}')
for k in ['bare']:
    b=np.array(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB'))
    c=np.array(Image.open(f'{H}/{k}_v16defs.png').convert('RGB'))
    run('v14 serratus',b,[[868,691],[886,712],[905,734]],'polyline')
    run('v14 oblique',b,[[934,872],[940,920],[948,980],[956,1040],[957,1060]])
    run('v14 elbow',b,[[734,785],[736,800],[738,817]])
    run('v14 malleolus lower',b,[[745,2265],[752,2283],[760,2297]],'polyline')
    js=json.load(open(f'{H}/{k}_strokes.json'))
    for it in js['items']:
        if it['type']=='line': run(it['name'],c,it['points'],it.get('curve','spline'))
