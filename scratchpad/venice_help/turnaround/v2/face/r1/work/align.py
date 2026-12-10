import sys, numpy as np
from PIL import Image
# estimate shift+scale of output (resized to 640) vs input, using hair/background region outside the face ellipse
A=np.asarray(Image.open('in_head_640.png').convert('L'),dtype=np.float32)
def score(B,mask):
    d=(A-B)[mask]; return np.mean(np.abs(d))
yy,xx=np.mgrid[0:640,0:640]
face=(((xx-320)/150.0)**2+((yy-360)/190.0)**2)<1.0
mask=~face
mask[:, :] &= True
for f in sys.argv[1:]:
    O=Image.open(f).convert('L')
    best=None
    for s in [0.97,0.98,0.99,1.0,1.01,1.02,1.03]:
        n=int(round(640*s)); R=np.asarray(O.resize((n,n),Image.LANCZOS),dtype=np.float32)
        for dx in range(-8,9,2):
            for dy in range(-8,9,2):
                # place R centred with offset
                ox=(n-640)//2+dx; oy=(n-640)//2+dy
                if ox<0 or oy<0 or ox+640>n or oy+640>n:
                    P=np.zeros((640,640),np.float32)+178
                    sx0=max(ox,0); sy0=max(oy,0); sx1=min(ox+640,n); sy1=min(oy+640,n)
                    P[sy0-oy:sy1-oy, sx0-ox:sx1-ox]=R[sy0:sy1,sx0:sx1]
                else: P=R[oy:oy+640,ox:ox+640]
                sc=score(P,mask)
                if best is None or sc<best[0]: best=(sc,s,dx,dy)
    print(f, 'identity err', round(score(np.asarray(O.resize((640,640),Image.LANCZOS),dtype=np.float32),mask),2), 'best', [round(best[0],2)]+list(best[1:]))
