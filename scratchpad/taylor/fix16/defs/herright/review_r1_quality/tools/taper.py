import numpy as np, json, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herright/review_r1_quality/tools')
import deflib as dl
from beading import analyse, luma
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
k='bare'
b=np.asarray(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB')); c=np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB'))
Lb=luma(b); Lc=luma(c)
def tap(cov, step):
    # use coverage (sum of darkness across profile) as width proxy, smoothed lightly
    cv=gaussian_filter1d(cov.astype(float),1.0); pk=cv.max()
    nz=np.nonzero(cv>0.05*pk)[0]; i0,i1=nz[0],nz[-1]
    a=np.nonzero(cv>=0.8*pk)[0]
    d_in=(a[0]-i0)*step; d_out=(i1-a[-1])*step
    tip_in=cv[i0:i0+3].mean()/pk; tip_out=cv[i1-2:i1+1].mean()/pk
    pa=(np.argmax(cv)-i0)/max(i1-i0,1)
    return d_in,d_out,tip_in,tip_out,pa
S=json.load(open(f'{H}/{k}_strokes.json'))['items']
print('NEW lines (exact layer contribution, coverage proxy). taper px to 80% of peak (in/out), tip ratio first/last 3 rows, peak position')
for it in S:
    if it['type']!='line': continue
    C,s=dl.curve_points(it)
    rows,pk,cv,pos,vert=analyse(Lc,C,bgL=Lb)
    # step = arc length per row
    step=s[-1]/max(len(rows)-1,1)
    print(f"  {it['name']:26s} len {s[-1]:5.1f}  in {tap(cv,step)[0]:5.1f} out {tap(cv,step)[1]:5.1f}  tip {tap(cv,step)[2]:.2f}/{tap(cv,step)[3]:.2f}  pk@{tap(cv,step)[4]:.2f}")
refs={'serratus':[[868,691],[886,712],[905,734]],'oblique':[[934,872],[940,920],[948,980],[956,1040],[957,1060]],
      'elbow':[[734,785],[736,800],[738,817]],'malleolus':[[741,2232],[750,2265],[759,2296]]}
print('v14 refs (local background)')
for n,p in refs.items():
    C,s=dl.curve_points(dict(points=p,curve='spline'))
    rows,pk,cv,pos,vert=analyse(Lb,C,half=5)
    step=s[-1]/max(len(rows)-1,1); t=tap(cv,step)
    print(f"  {n:26s} len {s[-1]:5.1f}  in {t[0]:5.1f} out {t[1]:5.1f}  tip {t[2]:.2f}/{t[3]:.2f}  pk@{t[4]:.2f}")
