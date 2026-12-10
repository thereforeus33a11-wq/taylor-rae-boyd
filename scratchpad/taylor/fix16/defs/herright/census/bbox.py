import numpy as np
from PIL import Image
from scipy import ndimage as ndi
P='drive_pkg/upload/02/'
fs=[('v07',P+'v07/herright_v7.png'),('v08',P+'v08/herright_v8.png'),('v10',P+'v10/herright_v10.png'),('v11',P+'v11/herright_v11.png'),
('v12c',P+'v12/herright_v12.png'),('v12b',P+'v12/bare_herright_bare.png'),('v13c',P+'v13/herright_clothed_v13.png'),('v13b',P+'v13/herright_bare_v13.png'),
('v14ac',P+'v14a/herright_clothed_v14a.png'),('v14ab',P+'v14a/herright_bare_v14a.png'),('v14c','taylor/fix14/herright/clothed_v14.png'),('v14b','taylor/fix14/herright/bare_v14.png')]
for n,f in fs:
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(np.concatenate([a[:20].reshape(-1,3),a[-20:].reshape(-1,3)]),0)
    d=np.abs(a-bg).sum(2)>40
    lab,nl=ndi.label(d); s=ndi.sum(d,lab,range(1,nl+1)); k=np.argmax(s)+1; m=lab==k
    ys,xs=np.nonzero(m)
    # sole y: lowest; crown: top
    # row of widest at waist? give hip/knee positions later
    print(n,bg, 'x',xs.min(),xs.max(),'y',ys.min(),ys.max(),'h',ys.max()-ys.min())
