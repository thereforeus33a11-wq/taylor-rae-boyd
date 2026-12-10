import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'.')
from shadow_metric import contact, denim
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
A=np.asarray(Image.open(R+'fly_closed/final/clothed_hisleft.png').convert('RGB')).astype(float)
N=np.asarray(Image.open(R+'bulge_match/final/clothed_hisright.png').convert('RGB')).astype(float)[:,::-1]
st=np.load(R+'bulge_match/work_arm/fixarm_state.npz'); DX=2
an=st['a_new']; HR=(an>=0.5); HR[:1205]=False
HL=np.zeros_like(HR); HL[:,:-DX]=(an>0)[:,DX:]; HL[:1205]=False      # his-left matte (any alpha)
LA=A@[0.299,0.587,0.114]
dL=ndi.distance_transform_edt(~HL)
dnL=denim(A)&~HL
reg=np.zeros_like(HL); reg[1180:1520,720:1020]=True
far=dnL&(dL>=18)&(dL<=40)&reg&(LA<=90)
w=ndi.gaussian_filter(far.astype(float),8); E=ndi.gaussian_filter(LA*far,8)/np.maximum(w,1e-6)
near=dnL&(dL<=26)&reg
wn=ndi.gaussian_filter(near.astype(float),float(sys.argv[1])); Ln=ndi.gaussian_filter(LA*near,float(sys.argv[1]))/np.maximum(wn,1e-6)
r=np.clip(Ln/np.maximum(E,1),0.45,1.0)
taper=1-np.clip((dL-18)/8,0,1)
r=1-(1-r)*taper
r[~(near&(w>0.01))]=1
# to his-right frame
rR=np.ones_like(r); rR[:,DX:]=r[:,:-DX]
L=N@[0.299,0.587,0.114]
skin=(N[...,0]>105)&(N[...,0]-N[...,1]>12)&(L>75); bg=(L>150)&((N.max(2)-N.min(2))<25)
app=(an==0)&~skin&~bg&(rR<0.999)
N2=N.copy(); N2[app]*=rR[app][:,None]
print('applied px',app.sum(),'his-left',contact(A,HL&(np.roll(HR,-DX,1))),'right',contact(N2,HR))
Image.fromarray(np.clip(np.round(N2[:,::-1]),0,255).astype(np.uint8)).save('proto_ratio.png')
np.save('proto_rR.npy',rR)
