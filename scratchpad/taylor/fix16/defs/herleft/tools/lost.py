import hl, numpy as np, cv2, sys
from PIL import Image
def lum(a): return cv2.cvtColor(a,cv2.COLOR_RGB2LAB)[:,:,0].astype(np.float32)
def fg(a):
    bg=np.array([201,201,202]); d=np.abs(a.astype(int)-bg).sum(2); m=(d>30).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    return m
def lines(a):
    L=lum(a)
    # black-hat: dark thin structures up to ~7px
    bh=cv2.morphologyEx(L,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    return bh
def interior(a,er=10):
    m=fg(a); return cv2.erode(m,np.ones((er*2+1,er*2+1),np.uint8))
if __name__=='__main__':
    ref=sys.argv[1]; base=sys.argv[2]; out=sys.argv[3]
    A=hl.load(ref); B=hl.load(base)
    la=lines(A); lb=lines(B)
    inner=interior(B,8)&interior(A,8)
    # lines in ref not in base (dilate base response to allow 2px misreg)
    lbd=cv2.dilate(lb,np.ones((5,5),np.uint8))
    lost=np.clip(la-lbd,0,None)*inner
    gain=np.clip(lb-cv2.dilate(la,np.ones((5,5),np.uint8)),0,None)*inner
    img=B.astype(np.float32)*0.55+90
    k=np.clip(lost/12,0,1)[...,None]; g=np.clip(gain/12,0,1)[...,None]
    img=img*(1-k)+np.array([255,0,0])*k
    img=img*(1-g)+np.array([0,90,255])*g
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(hl.OUT+out)
    np.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herleft/tools/'+out.replace('.png','.npy'),lost.astype(np.float16))
