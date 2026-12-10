import json, numpy as np, sys
from scipy import ndimage as ndi
d=json.load(open(sys.argv[1]))
for r in d:
    a=np.array(r['depth_along'],float); n=len(a)
    if n<12 or r['depth_max']<15: 
        print(f"{r['name']:45s} skip"); continue
    mid=a[int(n*0.2):int(n*0.8)]
    sm=ndi.uniform_filter1d(a,9,mode='nearest')[int(n*0.2):int(n*0.8)]
    hp=mid-sm
    print(f"{r['name']:45s} mid mean {mid.mean():6.1f}  hp std {hp.std():5.1f}  mod idx {hp.std()/mid.mean():.3f}  max dip {(-hp).max():5.1f}")
