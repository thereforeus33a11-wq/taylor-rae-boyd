import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'.')
from shadow_metric import contact, denim
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
A=np.asarray(Image.open(R+'fly_closed/final/clothed_hisleft.png').convert('RGB')).astype(float)
N=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)[:,::-1]
st=np.load(sys.argv[2]); dx=int(sys.argv[3])
an=st['a_new']; hr=(an>=0.5); hr[:1205]=False
hl=np.zeros_like(hr); hl[:,:-dx]=hr[:,dx:]
print('his-left ',contact(A,hl))
print('his-right',contact(N,hr))
print('SH px',st['SH'].sum() if 'SH' in st.files else None)
for nm,img,h in (('L',A,hl),('R',N,hr)):
    L=img@[0.299,0.587,0.114]; d=ndi.distance_transform_edt(~h); dn=denim(img)
    m=np.zeros_like(h); m[1300:1480]=True
    print(nm,' '.join('%d:%.0f'%(k,L[m&dn&(d>k-0.5)&(d<=k+0.5)].mean()) for k in range(1,31,2)))
