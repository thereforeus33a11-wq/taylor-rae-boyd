import numpy as np
from PIL import Image
SRC='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fly_closed/final/clothed_front.png'
a=np.asarray(Image.open(SRC).convert('RGB')).astype(float); H,W,_=a.shape
base=np.median(a[300:2200,60:200].reshape(-1,3),0)
# column profile (figure spans x 222..1453 only), rows 100..2400
colp=np.median(a[100:2400,:,:],0)-base            # W x 3
colp[230:1450]=0
rowp=np.median(a[:,60:200,:],1)-base              # H x 3 (left strip, no figure)
# bottom fringe measured across clear strip; top region flat
for p in (colp,rowp): p[np.abs(p).sum(1)<4]=0
from scipy.ndimage import uniform_filter1d
colp=uniform_filter1d(colp,9,axis=0); rowp=uniform_filter1d(rowp,9,axis=0)
C=colp[None,:,:]; R=rowp[:,None,:]
field=base+np.maximum(C,R)+np.minimum(C,R).clip(None,0)
np.save('bgfield.npy',field.astype(np.float32)); print('base',base, 'colp edge',colp[-1],'rowp edge',rowp[-1], 'corner',field[-1,-1])
