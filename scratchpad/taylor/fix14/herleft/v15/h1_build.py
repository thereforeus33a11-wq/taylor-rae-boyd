"""her-right = mirror of the her-left master, plus her-right's own side-specific parts taken from HR v14a:
the face lock (polygon), the plain shirt front (no logo) and the near knee without the band-aid."""
from common import *
import sys
HO='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/v15/w/'
mc=sys.argv[1] if len(sys.argv)>1 else 'w/m24_c.png'
mb=sys.argv[2] if len(sys.argv)>2 else 'w/m22_b.png'
from scipy.ndimage import binary_fill_holes
LOCK=np.array([(893,100),(918,100),(945,170),(975,250),(994,300),(990,338),(952,372),(902,402),(860,428),(842,420),(846,398),(898,352),(932,322),(938,300),(924,252),(904,192),(892,140)],np.int32)
def build(master,hr,clothed):
    M=load(master)[:, ::-1].astype(np.float32); R=load(hr).astype(np.float32)
    d=np.abs(M-R).max(-1)
    out=M.copy()
    # knee without band-aid
    ba=box(800,1606,906,1734)&(d>10)
    ba=cv2.morphologyEx(ba.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))>0
    ba=binary_fill_holes(ba)
    ba=dil(ba,3)
    w=cv2.GaussianBlur(ba.astype(np.float32),(0,0),1.5)
    if clothed:
        lg=box(893,535,1000,602)&(d>10)
        lg=dil(lg,3)
        w=np.maximum(w,cv2.GaussianBlur(lg.astype(np.float32),(0,0),1.5))
    lk=np.zeros(d.shape,np.uint8); cv2.fillPoly(lk,[LOCK],1); lk=lk>0
    # the polygon alone ran along the inside of the lock's cheek-side outline in the lower part, so that outline was
    # blended with the lock-less master face and came out soft; add every pixel where HR v14a differs from the
    # (mirrored) v14a master near the lock, so the lock's own outlines come over whole
    M0=load(FX+'herleft/w/'+('pre_c.png' if clothed else 'pre_b.png'))[:, ::-1].astype(np.float32)
    d0=np.abs(M0-R).max(-1)>12
    zone=dil(lk,10)
    dm=d0&zone
    dm=cv2.morphologyEx(dm.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0
    dm=binary_fill_holes(dm)
    lk=lk|dil(dm,3)
    if clothed: lk&=(yy>=213)
    else: lk&=(yy>=110)   # head outline and ahoge root stay the master's (crisp); the lock starts at the parting
    w=np.maximum(w,cv2.GaussianBlur(lk.astype(np.float32),(0,0),1.5))
    out=M*(1-w[...,None])+R*w[...,None]
    return out,w
c,wc=build(mc,HRD+'clothed_clean_v14a.png',True)
b,wb=build(mb,HRD+'bare_clean_v14a.png',False)
save(c,HO+'h1_c.png'); save(b,HO+'h1_b.png')
np.save(HO+'h1_wc.npy',wc.astype(np.float16)); np.save(HO+'h1_wb.npy',wb.astype(np.float16))
