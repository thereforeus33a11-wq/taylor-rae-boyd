import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
A=np.asarray(Image.open(R+'fly_closed/final/clothed_hisleft.png').convert('RGB')).astype(float)
st=np.load('arm_v2/fixarm_state.npz'); DX=3
an=st['a_new']; al=np.zeros_like(an); al[:,:-DX]=an[:,DX:]
L=A@[0.299,0.587,0.114]
den=(L>=28)&(L<=120)&(np.abs(A[...,0]-A[...,1])<=8)&((A[...,2]-A[...,0])>=1)
edge=ndi.distance_transform_edt(al>0)<=4
c=(al>0)&den&edge; c[:1205]=False
ys,xs=np.nonzero(c)
print('px',c.sum(),'alpha>=0.5:',(c&(al>=0.5)).sum())
H,_,_=np.histogram2d(ys,xs,bins=[np.arange(1200,1500,20),np.arange(780,1000,20)])
print('rows',np.arange(1200,1500,20)[:-1]); print('cols',np.arange(780,1000,20)[:-1]); print(H.astype(int))
# view
x0,y0,x1,y1=780,1200,1000,1480
t=np.clip(A[y0:y1,x0:x1]/120*255,0,255).astype(np.uint8)
t[c[y0:y1,x0:x1]]=[0,255,0]
Image.fromarray(t).resize(((x1-x0)*3,(y1-y0)*3),Image.NEAREST).save('matte_denim.png')
