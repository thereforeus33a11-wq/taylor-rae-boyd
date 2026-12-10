from PIL import Image
import numpy as np, sys
from scipy import ndimage as ndi
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    bg=np.median(a[:30,:30].reshape(-1,3),axis=0)
    m=np.abs(a-bg).sum(2)>24
    lab,n=ndi.label(m); sz=ndi.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(sz)+1)
    ys=np.where(m.any(1))[0]
    # denim: blue dominant
    den=(b>r+25)&(b>g+10)&(b<200)&(r<130)
    lab,n=ndi.label(den); sz=ndi.sum(den,lab,range(1,n+1)); 
    big=np.isin(lab,np.where(sz>2000)[0]+1)
    dy=np.where(big.any(1))[0]; dx=np.where(big.any(0))[0]
    # red (shirt trim / visor / glove)
    red=(r>150)&(g<80)&(b<80)
    ry=np.where(red.any(1))[0]
    # white shirt
    wh=(r>225)&(g>225)&(b>225)
    wy=np.where(wh[:, :].sum(1)>30)[0]
    print(f, 'fig y',ys[0],ys[-1],'denim y',dy[0],dy[-1],'x',dx[0],dx[-1],'shirt white y',wy[0] if len(wy) else None, wy[-1] if len(wy) else None)
    # denim top per column at extremes
    cols=np.where(big.any(0))[0]
    tops=[(x,np.where(big[:,x])[0][0]) for x in cols[::20]]
    print('  denim top samples', tops)
