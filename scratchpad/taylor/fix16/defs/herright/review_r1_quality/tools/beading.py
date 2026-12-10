"""Per-row (or per-column) peak darkness along a line: detects beading (pixel-level peak modulation),
blunt tips, and measures coverage width. Same method for new lines and v14's own lines."""
import numpy as np, json, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d, median_filter
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
def luma(a): a=a.astype(float); return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def analyse(Lc, C, half=4, bgL=None, label=''):
    """C dense centreline. Iterate over integer major-axis coordinate; darkest pixel within +-half of centre.
    Darkness = local background (max of luma at the ends of the cross-section, or bgL if given) - pixel luma."""
    dx=np.ptp(C[:,0]); dy=np.ptp(C[:,1])
    vert = dy>=dx
    a = C[:,1] if vert else C[:,0]; b = C[:,0] if vert else C[:,1]
    order=np.argsort(a); a=a[order]; b=b[order]
    rows=np.arange(int(np.ceil(a.min())), int(np.floor(a.max()))+1)
    peaks=[];covs=[];pos=[]
    for r in rows:
        bc=np.interp(r,a,b); c0=int(round(bc))
        idx=np.arange(c0-half,c0+half+1)
        if vert: prof=Lc[r,idx]; bgp=None if bgL is None else bgL[r,idx]
        else: prof=Lc[idx,r]; bgp=None if bgL is None else bgL[idx,r]
        if bgp is None:
            bg=max(np.median(prof[:2]),np.median(prof[-2:]))
            d=np.clip(bg-prof,0,None)
        else:
            d=np.clip(bgp-prof,0,None)
        peaks.append(d.max()); covs.append(d.sum()); pos.append(idx[d.argmax()])
    peaks=np.array(peaks); covs=np.array(covs)
    return rows, peaks, covs, np.array(pos), vert
def modulation(peaks, lo=0.2, hi=0.8, sig=4):
    n=len(peaks); i0=int(n*lo); i1=max(int(n*hi),i0+3)
    sm=gaussian_filter1d(peaks.astype(float),sig)
    r=(peaks-sm)[i0:i1]; m=sm[i0:i1].mean()
    return float(np.std(r)/max(m,1e-6)), float(np.abs(r).max()/max(m,1e-6))
if __name__=='__main__':
    out={}
    for k in ['bare','clothed']:
        b=np.asarray(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB'))
        c=np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB'))
        Lb=luma(b); Lc=luma(c)
        S=json.load(open(f'{H}/{k}_strokes.json'))['items']
        print(f'===== {k}: NEW lines (darkness = v14 luma - v16 luma, exact contribution of the layer incl. shade)')
        for it in S:
            if it['type']!='line': continue
            C,s=dl.curve_points(it)
            rows,pk,cv,pos,vert=analyse(Lc,C,bgL=Lb)
            if pk.max()<1: print(f"  {it['name']:28s} (absent in {k})"); continue
            m1,m2=modulation(pk)
            # tip check: rows where peak > 25% of max at the ends
            mx=pk.max(); nz=np.nonzero(pk>2)[0]
            first=pk[nz[0]:nz[0]+3] if len(nz) else []
            last=pk[nz[-1]-2:nz[-1]+1] if len(nz) else []
            print(f"  {it['name']:28s} {'V' if vert else 'H'} rows {rows[0]}-{rows[-1]} peakD max {mx:5.1f} med {np.median(pk[pk>2]) if (pk>2).any() else 0:5.1f}  mod std {m1:.3f} maxdev {m2:.3f}  tipD first {np.round(first,0)} last {np.round(last,0)}")
            out[f'{k}:{it["name"]}']=dict(rows=rows.tolist(),peak=np.round(pk,1).tolist(),cov=np.round(cv,1).tolist())
        print(f'----- {k}: v14 reference lines (darkness vs local background on v14 itself), same metric')
        refs={'serratus':[[868,691],[886,712],[905,734]],'oblique':[[934,872],[940,920],[948,980],[956,1040],[957,1060]],
              'elbow':[[734,785],[736,800],[738,817]],'malleolus':[[741,2232],[750,2265],[759,2296]],
              'groin':[[957,1020],[962,1070],[968,1120],[975,1150],[982,1168]],'underbust':[[880,618],[930,636],[981,647]]}
        for n,p in refs.items():
            C,s=dl.curve_points(dict(points=p,curve='spline'))
            # snap: re-centre per row on darkest pixel
            rows,pk,cv,pos,vert=analyse(Lb,C,half=5)
            m1,m2=modulation(pk)
            print(f"  v14 {n:24s} {'V' if vert else 'H'} rows {rows[0]}-{rows[-1]} peakD max {pk.max():5.1f} med {np.median(pk):5.1f}  mod std {m1:.3f} maxdev {m2:.3f}")
            # same metric on the NEW composite with background method (for like for like)
        print(f'----- {k}: NEW lines measured like the refs (local background on v16 composite)')
        for it in S:
            if it['type']!='line': continue
            C,s=dl.curve_points(it)
            rows,pk,cv,pos,vert=analyse(Lc,C,half=5)
            if pk.max()<1: continue
            m1,m2=modulation(pk)
            print(f"  {it['name']:28s} peakD max {pk.max():5.1f} med {np.median(pk):5.1f}  mod std {m1:.3f} maxdev {m2:.3f}")
    json.dump(out,open(f'{H}/review_r1_quality/beading_profiles.json','w'))
