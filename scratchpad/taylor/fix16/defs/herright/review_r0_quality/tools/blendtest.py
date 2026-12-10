import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from skimage.color import rgb2lab
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
sys.path.insert(0,T+'/fix16/defs/tools'); import deflib as dl
INK={'bare':np.array([18,5,3.]),'clothed':np.array([20,4,2.])}
def lum(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def test(name,img,pts,ink,curve='spline',half=6):
    C,s=dl.curve_points(dict(points=pts,curve=curve),spacing=1.0); C=np.asarray(C,float)
    d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; N=np.stack([-d[:,1],d[:,0]],1)
    f=img.astype(float); L=lum(f); t=np.arange(-half,half+0.01,0.5)
    out=[]
    for p,n in zip(C,N):
        xs=p[0]+t*n[0]; ys=p[1]+t*n[1]
        v=map_coordinates(L,[ys,xs],order=1); mid=np.abs(t)<=3
        i=np.argmin(np.where(mid,v,1e9))
        cx,cy=int(round(xs[i])),int(round(ys[i]))
        # take darkest pixel in 3x3 around
        win=L[cy-1:cy+2,cx-1:cx+2]; j=np.unravel_index(win.argmin(),win.shape); cy+=j[0]-1; cx+=j[1]-1
        core=f[cy,cx]
        bg=np.median(np.stack([f[int(round(ys[k])),int(round(xs[k]))] for k in list(range(4))+list(range(len(t)-4,len(t)))]),0)
        dep=lum(bg)-lum(core)
        if dep<15: continue
        a=(lum(bg)-lum(core))/(lum(bg)-lum(ink))
        pred=a*ink+(1-a)*bg
        lc=rgb2lab(core[None,None]/255)[0,0]; lp=rgb2lab(pred[None,None]/255)[0,0]
        out.append((dep,np.hypot(lc[1],lc[2])-np.hypot(lp[1],lp[2]),np.linalg.norm(lc-lp)))
    o=np.array(out)
    if len(o)==0: print(name,'no samples'); return
    k=o[:,0]>=np.percentile(o[:,0],50)
    print(f'{name:26s} n={k.sum():3d} depth~{np.median(o[k,0]):5.1f}  chroma(core) - chroma(pure ink blend) = {np.median(o[k,1]):+5.1f}  dE76 to pure blend {np.median(o[k,2]):4.1f}')
import sys as _s
for kind in _s.argv[1:] or ['bare']:
    b=np.array(Image.open(f'{T}/fix14/herright/{kind}_v14.png').convert('RGB'))
    c=np.array(Image.open(f'{H}/{kind}_v16defs.png').convert('RGB'))
    ink=INK[kind]
    print('== v14 lines (are they a pure dark-ink blend?)')
    test('v14 serratus',b,[[868,691],[886,712],[905,734]],ink,'polyline')
    test('v14 oblique',b,[[934,872],[940,920],[948,980],[956,1040],[957,1060]],ink)
    test('v14 elbow',b,[[734,785],[736,800],[738,817]],ink)
    test('v14 underbust',b,[[885,620],[920,635],[950,643],[978,647]],ink)
    test('v14 groin crease',b,[[957,1020],[962,1070],[968,1120],[975,1150]],ink)
    test('v14 malleolus',b,[[744,2262],[752,2283],[759,2296]],ink,'polyline')
    print('== new lines')
    js=json.load(open(f'{H}/{kind}_strokes.json'))
    for it in js['items']:
        if it['type']=='line': test(it['name'],c,it['points'],ink,it.get('curve','spline'))
