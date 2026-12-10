import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
im=np.asarray(Image.open(D+'9a2d88df-image.jpg').convert('RGB')).astype(np.float32)
R,G,B=im[...,0],im[...,1],im[...,2]
gr=ndi.median_filter(G/np.maximum(R,1),size=(7,7))
def scan(x,ya,yb):
    col=gr[ya:yb,x]; r=R[ya:yb,x]; b=B[ya:yb,x]
    seq=[]
    for i,(g,rr,bb) in enumerate(zip(col,r,b)):
        if bb>rr+5: s='D'
        elif rr<120: s='K'
        elif g>0.765: s='P'
        elif g<0.735: s='T'
        else: s='-'
        seq.append(s)
    s=''.join(seq)
    # run-length
    runs=[];cur=s[0];st=0
    for i,ch in enumerate(s[1:],1):
        if ch!=cur: runs.append((cur,st+ya,i-st));cur=ch;st=i
    runs.append((cur,st+ya,len(s)-st))
    return [r for r in runs if r[2]>=3]
for x in list(range(360,941,40)):
    print(x, scan(x,1700,2300))
print('RIGHT')
for x in list(range(1060,1561,40)):
    print(x, scan(x,1800,2300))
