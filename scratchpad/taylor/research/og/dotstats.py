import json, sys, numpy as np
def h2a(h): return np.array([int(h[1:3],16),int(h[3:5],16),int(h[5:7],16)])
def lum(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
for f in sys.argv[1:]:
    D=json.load(open(f))
    print('==',f,'n',len(D))
    for name,sel in [('pale',lambda d:d.get('sd',0)<0),('tan',lambda d:d.get('sd',0)>=0)]:
        S=[d for d in D if sel(d)]
        if not S: continue
        ds=np.array([d['d'] for d in S]); core=np.array([h2a(d['core']) for d in S]); bg=np.array([h2a(d['bgcol']) for d in S])
        big=ds>=6
        Lc=lum(core); Lb=lum(bg)
        print(f" {name}: n={len(S)} d p10/50/90/max = {np.percentile(ds,10):.1f}/{np.median(ds):.1f}/{np.percentile(ds,90):.1f}/{ds.max():.1f}")
        for lab,m in [('all',np.ones(len(S),bool)),('d>=6',big)]:
            if m.sum()==0: continue
            o=np.argsort(Lc[m]); cc=core[m][o]
            q=lambda p: '#%02X%02X%02X'%tuple(cc[min(len(cc)-1,int(p*(len(cc)-1)))])
            print(f"   {lab}: core darkest {q(0)} p25 {q(.25)} median {q(.5)} p75 {q(.75)}; mean bg {'#%02X%02X%02X'%tuple(bg[m].mean(0).astype(int))}; contrast (bgL-coreL)/bgL median {np.median((Lb[m]-Lc[m])/Lb[m]):.2f}")
        # nearest neighbour distances
    P=np.array([[d['x'],d['y']] for d in D]); ds=np.array([d['d'] for d in D])
    if len(P)>2:
        from scipy.spatial import cKDTree
        t=cKDTree(P); dd,ii=t.query(P,2); nn=dd[:,1]
        print(f" NN dist median {np.median(nn):.1f} px; NN/diam median {np.median(nn/ds):.2f}; coverage-weighted mean dot area {np.mean(np.pi*(ds/2)**2):.1f}")
