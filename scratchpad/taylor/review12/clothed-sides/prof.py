from PIL import Image; import numpy as np
L=np.array(Image.open('/home/user/kyoko-agent/taylor/herleft_v12.png')).astype(int)
R=np.array(Image.open('/home/user/kyoko-agent/taylor/herright_v12.png')).astype(int)
Rm=R[:,::-1]
W=L.shape[1]
def prof(a):
    bg=np.array([201,201,201])
    m=np.abs(a-bg).sum(2)>40
    dark=a.sum(2)<200
    out=[]
    for y in range(a.shape[0]):
        xs=np.where(m[y])[0]; dx=np.where(dark[y])[0]
        out.append((xs.min() if len(xs) else -1, xs.max() if len(xs) else -1, dx.min() if len(dx) else -1, dx.max() if len(dx) else -1))
    return np.array(out)
pL=prof(L); pR=prof(Rm)
np.save('pL.npy',pL); np.save('pR.npy',pR)
print('y  | L: mfront mback dfront dback | Rmirror: same | diff back(dark) diff front(dark)')
for y in range(900,2420,20):
    a=pL[y]; b=pR[y]
    print(y, a, b, b[3]-a[3], b[2]-a[2])
