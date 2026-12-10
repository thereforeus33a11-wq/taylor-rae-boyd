import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'.')
from shadow_metric import contact, denim
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
A=np.asarray(Image.open(R+'fly_closed/final/clothed_hisleft.png').convert('RGB')).astype(float)
N=np.asarray(Image.open(R+'bulge_match/final/clothed_hisright.png').convert('RGB')).astype(float)[:,::-1]
st=np.load(R+'bulge_match/work_arm/fixarm_state.npz')
an=st['a_new']; hr=(an>=0.5); hr[:1205]=False
for sg,oy,ox,k in ((4,6,-6,0.564),(3,6,-6,0.513),(6,6,-6,0.634)):
    Hs=np.zeros(hr.shape,float); Hs[oy:,:]=hr[:hr.shape[0]-oy,:]; Hs=np.roll(Hs,ox,axis=1)
    phi=ndi.gaussian_filter(Hs,sg)
    f=1-k*phi
    L=N@[0.299,0.587,0.114]
    ap=(an>0)&(np.arange(N.shape[0])[:,None]>=1205)
    skin=(N[...,0]>105)&(N[...,0]-N[...,1]>12)&(L>75)
    bg=(L>150)&((N.max(2)-N.min(2))<25)
    app=~ap&~skin&~bg
    N2=N.copy(); N2[app]*=f[app][:,None]
    print(sg,oy,ox,k,'his-right sim',contact(N2,hr),'max darkening px',int(((1-f)>0.02)[app].sum()))
