import numpy as np
from PIL import Image
import sys
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fly_closed/final/'
A=np.asarray(Image.open(D+'clothed_hisleft.png').convert('RGB')).astype(float)
B=np.asarray(Image.open(D+'clothed_hisright.png').convert('RGB')).astype(float)[:, ::-1]
S=np.zeros_like(B); S[:, :-5]=B[:, 5:]   # S(x)=Bm(x+5)
x0,x1,y0,y1=630,760,1150,1330
def g(a): return (255*(a/255)**0.55).clip(0,255).astype(np.uint8)
ca=g(A[y0:y1,x0:x1]); cs=g(S[y0:y1,x0:x1])
sep=np.full((y1-y0,3,3),255,np.uint8)
im=Image.fromarray(np.concatenate([ca,sep,cs],1)).resize(((2*(x1-x0)+3)*4,(y1-y0)*4),Image.NEAREST)
im.save(sys.argv[1])
