import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
def L(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)[:, ::-1]
    return ndi.gaussian_filter(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2],0.7)
N=L(sys.argv[1]); O=L('fly_closed/final/clothed_hisright.png')
a,b=-0.2887,1343.4
for x in range(830,870,2):
    yc=a*x+b; y0=int(yc)-6
    print(x, round(yc,1), 'new', ' '.join('%3d'%v for v in N[y0:y0+13,x]), '| old', ' '.join('%3d'%v for v in O[y0:y0+13,x]))
