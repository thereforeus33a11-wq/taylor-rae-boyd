import sys
import numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
x=int(sys.argv[2]); y0=int(sys.argv[3]); y1=int(sys.argv[4]); step=int(sys.argv[5]) if len(sys.argv)>5 else 1
for y in range(y0,y1,step):
    r,g,b=im[y,x]
    print(y,'#%02X%02X%02X'%(r,g,b), end='  ')
    if (y-y0)//step%6==5: print()
print()
