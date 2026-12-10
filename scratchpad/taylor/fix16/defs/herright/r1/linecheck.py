"""Per-line check on the composite: perpendicular profiles every 1 px of the middle 60 % of each new line.
Reports depth (local skin luma - core luma, background = 13 px closing), core luma, core RGB, FWHM, peak-row cv
(beading), and the same for v14's own serratus / oblique / elbow on the base."""
import sys, json, numpy as np, cv2
from scipy import ndimage as ndi
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
from skimage.color import rgb2lab
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'; H=T+'/fix16/defs/herright'
def lum(a): return a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114
def check(name, img, pts, curve='spline', lo=0.2, hi=0.8, ink=np.array([18,5,3.])):
    a=img.astype(np.float32); L=lum(a)
    bg=cv2.morphologyEx(L,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); D=bg-L
    C,s=dl.curve_points(dict(points=pts,curve=curve),spacing=1.0); C=np.asarray(C,float); n=len(C)
    C=C[int(n*lo):int(n*hi)]
    Tg=np.gradient(C,axis=0); Tg/=np.linalg.norm(Tg,axis=1)[:,None]+1e-9; N=np.c_[-Tg[:,1],Tg[:,0]]
    ts=np.arange(-4,4.01,0.1); pk=[];fw=[];cores=[];bgs=[];Ls=[]
    for q,nn in zip(C,N):
        X=q[0]+ts*nn[0]; Y=q[1]+ts*nn[1]; p=ndi.map_coordinates(D,[Y,X],order=1)
        k=int(np.argmax(p)); v=p[k]
        if v<5: continue
        i=k
        while i<len(p)-1 and p[i]>v/2: i+=1
        j=k
        while j>0 and p[j]>v/2: j-=1
        fw.append((i-j)*0.1); pk.append(v)
        cx,cy=X[k],Y[k]; cores.append([ndi.map_coordinates(a[...,c],[[cy],[cx]],order=1)[0] for c in range(3)])
        bgs.append(ndi.map_coordinates(bg,[[cy],[cx]],order=1)[0])
        # integer-pixel peak darkness per row (beading)
    pk=np.array(pk); cores=np.array(cores)
    # beading: darkest pixel per scan row of the line's bbox
    xs=C[:,0]; ys=C[:,1]; rows=np.arange(int(ys.min())+1,int(ys.max()))
    rowpk=[]
    if np.ptp(ys)>np.ptp(xs):
        for y in rows:
            x=int(round(np.interp(y,ys if ys[-1]>ys[0] else ys[::-1],xs if ys[-1]>ys[0] else xs[::-1])))
            rowpk.append(D[y,x-3:x+4].max())
    else:
        cols=np.arange(int(xs.min())+1,int(xs.max()))
        o=np.argsort(xs)
        for x in cols:
            y=int(round(np.interp(x,xs[o],ys[o]))); rowpk.append(D[y-3:y+4,x].max())
    rowpk=np.array(rowpk); cv=rowpk.std()/max(rowpk.mean(),1e-6)
    core=np.median(cores,0); skin=np.median(bgs)
    lc=rgb2lab(core[None,None]/255)[0,0]
    # pure dark-ink blend at the same luma, over the local skin colour (median of 4.5 px offsets)
    print(f'{name:26s} n={len(pk):3d} depth med {np.median(pk):5.1f} p90 {np.percentile(pk,90):5.1f}  coreL {lum(core):5.1f} skinL {skin:5.1f} core {tuple(np.round(core).astype(int))} C* {np.hypot(lc[1],lc[2]):4.1f}  FWHM {np.median(fw):4.2f}  row-cv {cv:4.2f}')
if __name__=='__main__':
    kind=sys.argv[1] if len(sys.argv)>1 else 'bare'
    comp_path=sys.argv[2] if len(sys.argv)>2 else f'{H}/out/{kind}_defs_composite.png'
    b=dl.load_rgb(f'{T}/fix14/herright/{kind}_v14.png'); c=dl.load_rgb(comp_path)
    print('== v14')
    check('v14 serratus',b,[[868,691],[886,712],[905,734]],'polyline')
    check('v14 oblique',b,[[934,872],[940,920],[948,980],[956,1040],[957,1060]])
    check('v14 elbow',b,[[734,785],[736,800],[738,817]])
    check('v14 malleolus',b,[[742,2232],[746,2262],[752,2283],[759,2296]],'polyline')
    print('== new')
    js=json.load(open(f'{H}/{kind}_strokes.json'))
    for it in js['items']:
        if it['type']=='line': check(it['name'],c,it['points'],it.get('curve','spline'))
