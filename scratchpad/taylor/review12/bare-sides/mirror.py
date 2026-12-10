from PIL import Image
import numpy as np
def mask(f):
    a=np.array(Image.open('/home/user/kyoko-agent/taylor/bare_v12/'+f+'.png')).astype(int)
    d=np.abs(a-a[5,5]).sum(2)
    return a, d>45
aL,mL=mask('herleft_bare'); aR,mR=mask('herright_bare')
aRf=aR[:,::-1]; mRf=mR[:,::-1]
W=mL.shape[1]
for y in list(range(400,2450,40)):
    xl=np.where(mL[y])[0]; xr=np.where(mRf[y])[0]
    f=lambda xs:(xs.min(),xs.max(),xs.max()-xs.min()) if len(xs) else None
    print(y, f(xl), f(xr))
ys=np.where(mL.any(1))[0]; print('L y',ys.min(),ys.max())
ys=np.where(mR.any(1))[0]; print('R y',ys.min(),ys.max())
