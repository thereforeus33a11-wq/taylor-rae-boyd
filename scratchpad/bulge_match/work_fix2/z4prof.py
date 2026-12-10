import numpy as np
from PIL import Image
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
L=lambda a:a@np.array([0.299,0.587,0.114])
o=L(A(R+'fly_closed/final/clothed_hisright.png',True)); n=L(A(R+'bulge_match/final/clothed_hisright.png',True))
for x0,x1 in ((795,805),(805,815),(815,825),(825,833),(833,845)):
    print('cols',x0,x1)
    for y in range(1280,1350,2):
        print('  %d old %.1f new %.1f'%(y,o[y,x0:x1].mean(),n[y,x0:x1].mean()))
