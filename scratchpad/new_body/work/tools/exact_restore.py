"""Final pass: inside the original figure (away from its outline rim) the head (above the choker) and the hands/cuffs are copied byte-for-byte from the original."""
import sys, numpy as np
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from fig import *
ORIG='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/user_front_clothed_51489.png'
O=np.asarray(Image.open(ORIG).convert('RGB')); A=np.asarray(Image.open(sys.argv[1]).convert('RGB')).copy()
fo=figure_mask(O.astype(np.float32)); yy,xx=np.mgrid[0:H,0:W]
inner=ndi.binary_erosion(fo,iterations=4)
L=(((xx-368)*-0.57+(yy-1067)*0.82)>0)&(xx<470)&(yy<1320)
R=(((xx-1269)*0.59+(yy-1071)*0.81)>0)&(xx>1195)&(yy<1320)
head=(yy<455)
m=inner&(head|L|R)
A[m]=O[m]
Image.fromarray(A).save(sys.argv[2])
same=(A==O).all(2)
print({'head_identical_pct':round(100*same[inner&head].mean(),3),'handL_identical_pct':round(100*same[inner&L].mean(),3),'handR_identical_pct':round(100*same[inner&R].mean(),3)})
