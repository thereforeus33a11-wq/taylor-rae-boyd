import numpy as np
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def prof(f,tile=256):
    a=np.asarray(Image.open(D+f).convert('L'),dtype=float); h,w=a.shape
    win=np.outer(np.hanning(tile),np.hanning(tile))
    fy=np.fft.fftfreq(tile)[:,None]; fx=np.fft.fftfreq(tile)[None,:]
    r=np.sqrt(fx**2+fy**2)/0.5
    bins=np.linspace(0,1,21); acc=np.zeros(20); n=0
    for y in range(0,h-tile,tile):
        for x in range(0,w-tile,tile):
            t=a[y:y+tile,x:x+tile]; t=t-t.mean()
            if t.std()<3: continue
            P=np.abs(np.fft.fft2(t*win))**2
            for i in range(20):
                m=(r>=bins[i])&(r<bins[i+1]); acc[i]+=P[m].mean()
            n+=1
    acc/=n
    return np.log10(acc)
for f in ['9a2d88df-image.jpg','f0e82b9e-image.png','33a7fbe2-image.jpg']:
    p=prof(f); print(f[:8],' '.join('%.1f'%v for v in p))
