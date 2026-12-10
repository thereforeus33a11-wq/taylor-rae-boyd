import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
import sys
C=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
T=np.asarray(Image.open(B+'test/T0.png').convert('RGB')).astype(int)
P=json.load(open(B+'tall5/work/build_params.json'))
DX=P['DX']; hm=np.load(B+'tall5/work/headmask.npy')
ys,xs=np.where(hm)
same=(C[ys,xs]==T[ys,xs-DX]).all(1)
print('head interior pixels',len(ys),'identical',same.mean())
g=C.mean(2)
dark=g<45; lab,_=ndi.label(dark); bg=lab==lab[0,0]; fig=ndi.binary_fill_holes(~bg)
d=ndi.distance_transform_edt(fig); inn=d>5.5
yy=np.where(fig.any(1))[0]; xx=np.where(fig.any(0))[0]
print('canvas',C.shape[1],C.shape[0],'figure top',yy.min(),'bottom',yy.max(),'margin bottom',C.shape[0]-1-yy.max(),'left',xx.min(),'right margin',C.shape[1]-1-xx.max())
Lb=np.where(inn[:,:C.shape[1]//2+DX//1].any(1))[0].max()
cx=int(830.5+DX)
Lb=np.where(inn[:,cx-300:cx].any(1))[0].max(); Rb=np.where(inn[:,cx:cx+300].any(1))[0].max()
sole=(Lb+Rb)/2
skull=P['skull']; chin=P['chin']; h=chin-skull
print('soles L,R',Lb,Rb,'mean',sole,'height',sole-skull,'heads',(sole-skull)/h)
for alt in ((160,488),(160,493),(159.3,497),(157,495),(162.7,495)):
    print(' alt convention skull %.1f chin %.1f -> %.3f heads'%(alt[0],alt[1],(sole-alt[0])/(alt[1]-alt[0])))
print('bg corner mean/std',C[:60,:60].mean(),C[:60,:60].std())
