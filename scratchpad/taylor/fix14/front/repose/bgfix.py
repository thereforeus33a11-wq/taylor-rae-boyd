"""clothed only: the background where the old A-pose hands/arms were (filled during the re-pose) was mottled
(+-5 levels, grain std 3.6 vs 0.7 elsewhere). Repaint it as smooth background: low-pass of the surrounding
background + the canvas's own fine grain (tiled from a clean v13 background patch). Pixels within 4 px of the figure
(outline, halo, AA) are never touched."""
import numpy as np, cv2, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from PIL import Image
from regress import repose_region
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
def ncv(img, valid, sig):
    w=cv2.GaussianBlur(valid.astype(np.float32),(0,0),sig)
    out=np.stack([cv2.GaussianBlur(img[...,c]*valid,(0,0),sig) for c in range(3)],-1)
    return out/np.maximum(w,1e-4)[...,None], w
def bgfix(C, C13):
    g=C.mean(2); sat=C.max(2)-C.min(2)
    fig=(sat>10)|(g<185)|(g>222)
    figd=cv2.dilate(fig.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype(bool)
    R=repose_region('c')
    # the mottled area: vacated region; grow it 25 px into the background so the fix has no edge inside a blotch
    Rg=cv2.dilate(R.astype(np.uint8),np.ones((51,51),np.uint8)).astype(bool)
    Z=Rg&~figd
    valid=~figd&~Rg
    # multi-scale normalized convolution (fine scale where background is near, coarse deeper in)
    lo=None
    for sig in (240,120,60,30):
        est,w=ncv(C,valid,sig)
        k=np.clip(w/0.2,0,1)[...,None]
        lo=est if lo is None else est*k+lo*(1-k)
    # canvas grain from a clean v13 patch
    P=C13[1500:1756,20:276]
    hp=P-cv2.GaussianBlur(P,(0,0),4)
    H,W=g.shape
    tile=np.tile(hp,(H//256+1,W//256+1,1))[:H,:W]
    synth=lo+tile
    d=cv2.distanceTransform(Z.astype(np.uint8),cv2.DIST_L2,5)
    a=np.clip(d/5.0,0,1)[...,None]
    out=C*(1-a)+synth*a
    return out, Z
if __name__=='__main__':
    C=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
    C13=np.asarray(Image.open(S+'fix13/front/clothed_v13.png').convert('RGB')).astype(np.float32)
    out,Z=bgfix(C,C13)
    o=np.clip(out+0.5,0,255).astype(np.uint8)
    ch=np.abs(o.astype(int)-C.astype(int)).max(2)>0
    print('changed',ch.sum(),'outside Z',(ch&~Z).sum())
    Image.fromarray(o).save(sys.argv[2])
