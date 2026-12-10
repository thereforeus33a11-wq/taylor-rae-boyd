"""master step 1: hand + glove from herright v14a (mirrored), composited over herleft's hip/denim"""
from common import *
def paste_hand(HL, HR, sil, seed=(890,1150), top=(1030,1046), dbg=None, hrbox=None):
    mx=np.max(HR,2)
    ink=mx<95
    core=ero(sil,5)
    cand=(sil&~ink).astype(np.uint8)
    n,lab=cv2.connectedComponents(cand,connectivity=8)
    ids=np.unique(lab[core&(lab>0)])
    inside=np.isin(lab,ids)&(lab>0)
    zone=dil(sil,3)
    outside=~sil
    dout=cv2.distanceTransform((~outside).astype(np.uint8),cv2.DIST_L2,5)
    comp=zone&~inside&(dout<=4.5)
    skinny=(skinness(HL)>0.4)|(skinness(HR)>0.4)
    skinny=dil(skinny,2)
    comp&=skinny
    if hrbox is not None:
        comp&=~hrbox; zone=zone|hrbox
    take=zone&~comp     # HR directly
    valid=dil(sil,7)&~zone&(np.max(HL,2)>=95)
    validR=dil(sil,7)&~zone&(mx>=95)
    SL=harmonic_fill(HL,comp,valid,iters=400)
    SR=harmonic_fill(HR,comp,validR,iters=400)
    Ls=lum(SR); Lr=lum(HR)
    a=np.clip((Ls-Lr)/np.maximum(Ls-18,1),0,1)
    out=HL.copy()
    out[take]=HR[take]
    # keep HL where HL is already the same structure (no ink difference) in the composite band
    new=SL*(1-a[...,None])+INK*a[...,None]
    out[comp]=new[comp]
    # top blend (forearm: both tan, no structure)
    t0,t1=top
    w=np.clip((yy-t0)/(t1-t0),0,1)[...,None]
    reg=(zone)&(yy<t1)
    out[reg]=(HL*(1-w)+out*w)[reg]
    return out
if __name__=='__main__':
    HLc=load(FX+'herleft/w/pre_c.png'); HLb=load(FX+'herleft/w/pre_b.png')
    HRc=loadm(HRD+'clothed_clean_v14a.png'); HRb=loadm(HRD+'bare_clean_v14a.png')
    silb=np.load('w/sil_b.npy'); silc=np.load('w/sil_c.npy')
    # clothed silhouette: the component with the glove, near the bare silhouette
    silc=silc&dil(silb,9)
    n,lab=cv2.connectedComponents(silc.astype(np.uint8),connectivity=8)
    silc=lab==lab[1150,890]
    # remove small specks from bare silhouette
    n,lab=cv2.connectedComponents(silb.astype(np.uint8),connectivity=8)
    silb=lab==lab[1150,890]
    b=paste_hand(HLb,HRb,silb)
    c=paste_hand(HLc,HRc,silc,hrbox=box(838,1058,872,1106))
    save(b,'w/m1_b.png'); save(c,'w/m1_c.png')
    np.save('w/silb.npy',silb); np.save('w/silc.npy',silc)
    print('ok')
