import numpy as np, sys
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fly_closed/final/'
L=np.asarray(Image.open(sys.argv[1]).convert('RGB'))
R=np.asarray(Image.open(D+'clothed_hisright.png').convert('RGB'))[:, ::-1]
x0,y0,x1,y1=[int(v) for v in sys.argv[3].split(',')]
sc=float(sys.argv[4]) if len(sys.argv)>4 else 1
gam=float(sys.argv[5]) if len(sys.argv)>5 else 1.0
def g(a): return (255*(a/255.0)**gam).clip(0,255).astype(np.uint8)
sep=np.full((y1-y0,6,3),255,np.uint8)
im=np.concatenate([g(L[y0:y1,x0:x1]),sep,g(R[y0:y1,x0:x1])],1)
im=Image.fromarray(im)
if sc!=1: im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
im.save(sys.argv[2],quality=92)
