"""denser, slightly fuller fringe (review: v14 work fringe too sparse and thin). Reuses the shared strand model."""
import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/tools')
import numpy as np
from tuft import _strand, wb_top, CX, HALF, CORE, EDGE
from lib import stroke_cov, paint
import cv2
from s8_tuft import hair_clip
def fringe2(seed=14, nb=30):
    rng=np.random.default_rng(seed)
    out=[]
    t=np.sort(rng.uniform(-1,1,nb))
    for ti in t:
        bx=CX+ti*HALF*0.56+rng.normal(0,1.5)
        base=np.array([bx,wb_top(bx)+rng.uniform(3,7)])
        r=abs(ti)
        ang=np.sign(ti)*(np.radians(4)+np.radians(60)*r**0.9)+rng.normal(0,np.radians(6))
        length=(52-30*r**1.2)*rng.uniform(0.82,1.1)+5
        amp=rng.uniform(0.5,1.2); lam=rng.uniform(16,28)
        curl=rng.choice([-1,1])*rng.uniform(1.5,4.5)
        w0=rng.uniform(2.1,2.6)
        P=_strand(rng,base,ang,length,amp,lam,curl,w0)
        out.append((P,w0))
        if rng.uniform()<0.35 and length>22:
            j=int(len(P)*rng.uniform(0.45,0.7))
            fa=ang+rng.choice([-1,1])*np.radians(rng.uniform(18,32))
            fl=(length-j*1.5)*rng.uniform(0.45,0.8)
            Q=_strand(rng,P[j],fa,max(fl,6),amp*0.7,lam,curl*0.5,w0*0.7)
            out.append((Q,w0*0.72))
    return out
def render(img, strands, clip=None, ss=4, blur=0.45):
    H,W=img.shape[:2]
    covE=np.zeros((H,W),np.float32); covC=np.zeros((H,W),np.float32)
    for P,w0 in strands:
        pts=[tuple(p) for p in P]
        wf=lambda t,w0=w0: np.maximum(w0*(1-0.8*t**1.2),0.3)
        cE=stroke_cov((H,W),pts,lambda t,wf=wf: wf(t)+0.35,ss=ss,n=6)
        cC=stroke_cov((H,W),pts,lambda t,wf=wf: wf(t)*0.85,ss=ss,n=6)
        covE=np.maximum(covE,cE); covC=np.maximum(covC,cC)
    if blur:
        covE=cv2.GaussianBlur(covE,(0,0),blur); covC=cv2.GaussianBlur(covC,(0,0),blur)
    if clip is not None: covE*=clip; covC*=clip
    out=paint(img,np.clip(covE*1.1,0,1),EDGE,0.85)
    out=paint(out,np.clip(covC*1.15,0,1),CORE,1.0)
    return out,covE
def retuft_clothed(C):
    F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/work/'
    from PIL import Image
    a=np.array(Image.open(F+'c_s8.png').convert('RGB')).astype(np.float32)
    b=np.array(Image.open(F+'c_s8_clear.png').convert('RGB')).astype(np.float32)
    d=np.abs(a-b).max(-1)>0
    out=C.copy(); out[d]=b[d]
    S=fringe2()
    out,cov=render(out,S,clip=hair_clip(out))
    return out,cov
if __name__=='__main__':
    from PIL import Image
    RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
    C=np.load(RP+'gen/C_stage1.npy')
    C,cov=retuft_clothed(C)
    x0,x1=int(CX-50),int(CX+50)
    print('coverage %.1f%%'%(100*cov[980:1035,x0:x1].mean()), np.nonzero(cov.max(0)>0.2)[0][[0,-1]], np.nonzero(cov.max(1)>0.2)[0][[0,-1]])
    Image.fromarray(np.clip(C+0.5,0,255).astype(np.uint8)).save(RP+'z/t_tuft.png')

def retuft_bare(B):
    from tuft import patch_strands
    RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
    m=np.load(RP+'gen/b_hairmask.npy'); nh=np.load(RP+'gen/b_nohair.npy'); clip=np.load(RP+'gen/b_hairclip.npy')
    out=B.copy(); out[m]=nh[m]
    S=fringe2()+patch_strands(n=95)
    out,cov=render(out,S,clip=clip)
    return out,cov
