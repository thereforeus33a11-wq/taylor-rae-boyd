import numpy as np, sys
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def L(f):
    im=np.asarray(Image.open(D+f).convert('L'),dtype=np.float64)
    return im
def hf_frac(a,frac=1/3,tile=256):
    # average over tiles, windowed FFT, power fraction beyond frac*Nyquist (radial)
    h,w=a.shape; res=[]
    win=np.outer(np.hanning(tile),np.hanning(tile))
    fy=np.fft.fftfreq(tile)[:,None]; fx=np.fft.fftfreq(tile)[None,:]
    r=np.sqrt(fx**2+fy**2)/0.5
    for y in range(0,h-tile,tile):
        for x in range(0,w-tile,tile):
            t=a[y:y+tile,x:x+tile]; t=t-t.mean()
            if t.std()<3: continue
            P=np.abs(np.fft.fft2(t*win))**2
            P[0,0]=0
            res.append(P[r>frac].sum()/P.sum())
    return np.median(res), np.mean(res), len(res)
for f in ['9a2d88df-image.jpg','f0e82b9e-image.png','33a7fbe2-image.jpg','af7a4a11-image.png']:
    a=L(f)
    print(f, a.shape, 'hf>1/3Nyq median/mean/n', hf_frac(a))
# downsample p1 by 2.97 and compare
a=L('9a2d88df-image.jpg'); im=Image.fromarray(a.astype(np.uint8)).resize((828,1455),Image.LANCZOS)
print('p1 down to 828', hf_frac(np.asarray(im,dtype=float)))
b=L('33a7fbe2-image.jpg'); im=Image.fromarray(b.astype(np.uint8)).resize((2459,4322),Image.BICUBIC)
print('p2 up to 2459', hf_frac(np.asarray(im,dtype=float)))
