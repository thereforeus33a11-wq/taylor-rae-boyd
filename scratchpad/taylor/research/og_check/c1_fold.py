import numpy as np
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
for f in ['9a2d88df-image.jpg','f0e82b9e-image.png']:
    a=np.asarray(Image.open(D+f).convert('L'),dtype=float)
    for ax in (1,0):
        d=np.abs(np.diff(a,axis=ax)); prof=d.mean(axis=0 if ax==1 else 1)
        prof=prof/np.convolve(prof,np.ones(49)/49,'same')
        best=[]
        for per in np.arange(20,28,0.02):
            ph=(np.arange(len(prof))%per)/per
            bins=np.floor(ph*12).astype(int)
            m=np.array([prof[20:-20][bins[20:-20]==b].mean() for b in range(12)])
            best.append((m.max()-m.mean(),per))
        best.sort(reverse=True); print(f[:8],'axis',ax,[ (round(p,2),round(v,3)) for v,p in best[:4]])
