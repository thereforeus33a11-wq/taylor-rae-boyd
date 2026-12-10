import sys
import numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
y=int(sys.argv[2]); x0=int(sys.argv[3]); x1=int(sys.argv[4])
for i,x in enumerate(range(x0,x1)):
    print(x,'#%02X%02X%02X'%tuple(im[y,x]),end='  ')
    if i%6==5: print()
print()
