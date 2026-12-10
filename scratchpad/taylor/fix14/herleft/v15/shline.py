from common import *
from neck import *
def model_rebuild(b, Kb1, Es, region):
    GAIN=1.22
    sk=skinness(Kb1); sm=(sk>0.5).astype(np.float32)
    S=cv2.GaussianBlur(Kb1*sm[...,None],(0,0),14)/np.maximum(cv2.GaussianBlur(sm,(0,0),14),1e-3)[...,None]
    extra=(GAIN-PA)*(Kb1-S)*np.clip((sk-0.5)/0.3,0,1)[...,None]
    P=pale_of(Kb1)+extra
    m=np.clip(yy+1-Es[None,:],0,1)
    new=Kb1+(m*sk)[...,None]*(P-Kb1)
    out=b.copy(); out[region]=new[region]
    return out
if __name__=='__main__':
    b=load('w/neck_b.png'); Kb1=load(FX+'herleft/w/Kb1.png'); Es=np.load('w/Es.npy')
    # region: the shoulder line and its white stripe; only skin-ish pixels (not hair, not outline)
    reg=(poly([(816,512),(830,512),(862,486),(902,466),(902,452),(880,452),(846,468),(818,494)])>0.5)&(lum(Kb1)>40)
    nb=model_rebuild(b,Kb1,Es,reg)
    w=np.zeros((H,W),np.float32); w[reg]=1; w=cv2.GaussianBlur(w,(0,0),0.7)
    nb=b*(1-w[...,None])+nb*w[...,None]
    save(nb,'w/shl_b.png')
