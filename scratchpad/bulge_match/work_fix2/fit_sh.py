import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'.')
from shadow_metric import contact, denim
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
A=np.asarray(Image.open(R+'fly_closed/final/clothed_hisleft.png').convert('RGB')).astype(float)
st=np.load(R+'bulge_match/work_arm/fixarm_state.npz')
an=st['a_new']; hr=(an>=0.5); hr[:1205]=False
H=np.zeros_like(hr); H[:,:-2]=hr[:,2:]
L=A@[0.299,0.587,0.114]
d=ndi.distance_transform_edt(~H)
dn=denim(A)&~ndi.binary_dilation(H,iterations=1)
reg=np.zeros_like(H); reg[1290:1500,740:1000]=True
far=dn&(d>=20)&(d<=45)&reg
w=ndi.gaussian_filter(far.astype(float),10); E=ndi.gaussian_filter(L*far,10)/np.maximum(w,1e-6)
fit=dn&(d>=1)&(d<=25)&reg&(w>0.02)
best=[]
for sg in (3,4,6,8):
  for oy in range(0,13,2):
    for ox in range(-8,3,2):
      Hs=np.zeros(H.shape,float); Hs[max(oy,0):,:]=H[:H.shape[0]-oy,:]
      Hs=np.roll(Hs,ox,axis=1)
      phi=ndi.gaussian_filter(Hs,sg)
      # L = E (1 - k phi)  ->  E - L = k E phi
      y_=(E-L)[fit]; x_=(E*phi)[fit]
      k=float((x_*y_).sum()/(x_*x_).sum())
      res=np.median(np.abs(y_-k*x_))
      best.append((res,sg,oy,ox,k))
best.sort()
for b in best[:8]: print('res %.2f sigma %d oy %d ox %d k %.3f'%b)
