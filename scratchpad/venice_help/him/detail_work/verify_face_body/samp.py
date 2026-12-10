import sys
from PIL import Image
import numpy as np
SRC='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
a=np.array(Image.open(SRC).convert('RGB')).astype(int)
def s(x,y,r=2):
    p=a[y-r:y+r+1,x-r:x+r+1].reshape(-1,3)
    m=np.median(p,axis=0).astype(int)
    return '#%02X%02X%02X'%tuple(m)
for arg in sys.argv[1:]:
    name,x,y,*r=arg.split(',')
    print(name,x,y,s(int(x),int(y),int(r[0]) if r else 2))
