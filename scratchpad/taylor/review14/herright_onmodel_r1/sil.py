import numpy as np, cv2, sys
from PIL import Image, ImageOps
S=sys.argv[1]
def load(f, mir=False):
    im=Image.open(S+'/'+f).convert('RGB')
    if mir: im=ImageOps.mirror(im)
    return np.asarray(im).astype(int)
def mask(a):
    bg=a[5,5]
    d=np.abs(a-bg).sum(2)
    m=(d>30).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(m,8)
    k=1+np.argmax(st[1:,4])
    m=(l==k).astype(np.uint8)
    # fill holes
    ff=m.copy(); h,w=m.shape; fm=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,fm,(0,0),1)
    return m | (1-ff)
imgs={'c14':load('fix14/herright/clothed_v14a.png'),'b14':load('fix14/herright/bare_v14a.png'),
'c13':load('fix13/herright/clothed_v13.png'),'b13':load('fix13/herright/bare_v13.png'),
'cL':load('fix13/herleft/clothed_v13.png',True),'bL':load('fix13/herleft/bare_v13.png',True)}
print('bg', {k:v[5,5] for k,v in imgs.items()})
M={k:mask(v) for k,v in imgs.items()}
for k,m in M.items():
    ys,xs=np.nonzero(m); print(k,'bbox',xs.min(),ys.min(),xs.max(),ys.max(), 'area',m.sum())
print('exact mirror c13 vs cL', np.abs(imgs['c13']-imgs['cL']).max(), (np.abs(imgs['c13']-imgs['cL']).sum(2)>0).sum())
print('exact mirror b13 vs bL', np.abs(imgs['b13']-imgs['bL']).max(), (np.abs(imgs['b13']-imgs['bL']).sum(2)>0).sum())
for a,b in [('c14','c13'),('b14','b13'),('c14','b14'),('c13','b13')]:
    x=M[a]^M[b]; print(a,b,'sil xor',x.sum())
    np.save(S+'/review14/herright_onmodel_r1/xor_%s_%s.npy'%(a,b), x)
# widths per row
for y in range(150,2450,50):
    row=[]
    for k in ['c14','c13','b14','b13']:
        xs=np.nonzero(M[k][y])[0]
        row.append((xs.min(),xs.max()) if len(xs) else None)
    print(y,row)
