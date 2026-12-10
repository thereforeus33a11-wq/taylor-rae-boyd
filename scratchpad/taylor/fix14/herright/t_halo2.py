import sys; sys.path.insert(0,'tools')
from lib14 import *
from t_halo import outside
for nm in ['C','B']:
    I=load('w/s9d_%s.png'%nm); o,d,L=outside(I); S=sat(I)
    m=o&(S<14)&(d>1.7)&(d<2.6)&(L<182)
    print(nm,'ring px',m.sum())
    # block counts
    bs=64; Hb,Wb=H//bs,W//bs
    cnt=m[:Hb*bs,:Wb*bs].reshape(Hb,bs,Wb,bs).sum((1,3))
    idx=np.argsort(cnt.ravel())[::-1][:25]
    print(' '.join('(%d,%d):%d'%((i%Wb)*bs,(i//Wb)*bs,cnt.ravel()[i]) for i in idx))
    v=(I*0.5+100).astype(np.uint8); dm=cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool); v[dm]=[255,0,0]
    Image.fromarray(v).resize((W//3,H//3),Image.BILINEAR).save('v/halo_%s.png'%nm)
