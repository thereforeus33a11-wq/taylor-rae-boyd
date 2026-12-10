import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
f=np.load('bgfield.npy')
def st(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); m=np.abs(a-f).max(2)>20; m=nd.binary_erosion(m,iterations=4)
    mx,mn=a.max(2),a.min(2); sat=(mx-mn)/np.maximum(mx,1)
    L=a.mean(2); skin=m&(a[...,0]>a[...,2]+25)&(L>110)
    lap=np.abs(nd.laplace(nd.gaussian_filter(L,0.5)))
    bgm=np.abs(a-f).max(2)<6
    hp=L-nd.gaussian_filter(L,3)
    return dict(skin_sat=round(sat[skin].mean(),3),skin_L=round(L[skin].mean(),1),fig_sat=round(sat[m].mean(),3),
      lap=round(lap[m].mean(),2),dark_p5=round(np.percentile(L[m],5),1),edge_grain=round(hp[bgm].std(),2),fig_hf=round(np.abs(hp[m&skin]).mean(),2))
for p in sys.argv[1:]: print(p[-22:],st(p))
