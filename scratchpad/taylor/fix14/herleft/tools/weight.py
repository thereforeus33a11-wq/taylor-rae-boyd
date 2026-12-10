"""line-weight guard: mean ink width per 32x32 block (coverage / half the edge length), v13 vs v14.
Catches re-stroked lines that are thinner even if they moved a little."""
import sys, numpy as np, cv2
from PIL import Image
def L(p): a=np.array(Image.open(p).convert('RGB')).astype(np.float32); return a@np.array([.299,.587,.114],np.float32)
def stats(Lm,B=32):
    cov=np.clip((185-Lm)/171,0,1)*(Lm<185)
    m=(Lm<120).astype(np.uint8)
    edge=m&(1-cv2.erode(m,np.ones((3,3),np.uint8)))
    H,W=Lm.shape; h,w=H//B,W//B
    C=cov[:h*B,:w*B].reshape(h,B,w,B).sum((1,3)); E=edge[:h*B,:w*B].reshape(h,B,w,B).sum((1,3)).astype(np.float32)
    return C,E
if __name__=='__main__':
    a=L(sys.argv[1]); b=L(sys.argv[2]); B=32
    Ca,Ea=stats(a); Cb,Eb=stats(b)
    Wa=Ca/np.maximum(Ea/2,1); Wb=Cb/np.maximum(Eb/2,1)
    ok=(Ea>=40)&(Eb>=20)
    r=np.where(ok,Wb/np.maximum(Wa,1e-3),1)
    idx=np.argwhere(ok&(r<0.85))
    for (i,j) in sorted(idx.tolist(),key=lambda t:r[t[0],t[1]]):
        print('block x %d-%d y %d-%d  w13 %.2f w14 %.2f ratio %.2f'%(j*B,j*B+B,i*B,i*B+B,Wa[i,j],Wb[i,j],r[i,j]))
    print('blocks compared',int(ok.sum()),'thinner<0.85:',len(idx))
