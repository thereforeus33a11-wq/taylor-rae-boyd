import numpy as np
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def grid(f):
    a=np.asarray(Image.open(D+f).convert('L'),dtype=float)
    res={}
    for ax,name in ((1,'x'),(0,'y')):
        d=np.abs(np.diff(a,axis=ax))
        prof=d.mean(axis=0 if ax==1 else 1)
        prof=prof-np.convolve(prof,np.ones(31)/31,'same')
        prof=prof[20:-20]
        F=np.abs(np.fft.rfft(prof)); fr=np.fft.rfftfreq(len(prof))
        bg=np.median(F[1:])
        out=[]
        for per in (8,8*2.97,8*2.97/2,8*2.97/3,16,2.97,):
            k=np.argmin(np.abs(fr-1/per)); 
            out.append((round(per,2), round(F[max(k-2,1):k+3].max()/bg,1)))
        # top peaks
        top=np.argsort(F[5:])[::-1][:6]+5
        res[name]=(out,[ (round(1/fr[k],2), round(F[k]/bg,1)) for k in top])
    return res
for f in ['9a2d88df-image.jpg','f0e82b9e-image.png','33a7fbe2-image.jpg']:
    r=grid(f); print(f[:8]); [print(' ',k,v) for k,v in r.items()]
