import numpy as np
from PIL import Image
from skimage.color import rgb2lab
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
C=np.array(Image.open(B+'detail/v3/cand_A3.png').convert('RGB')).astype(int)
L=rgb2lab(C/255.)
for (x0,x1,y) in [(795,850,1110),(795,850,1150),(1045,1100,1110),(1045,1100,1150)]:
    row=L[y,x0:x1]; i=np.argmin(row[:,0])
    print('y',y,'min L at x',x0+i,'RGB',C[y,x0+i],'Lab',np.round(L[y,x0+i],1),'neighbors',C[y,x0+i-4],C[y,x0+i+4], 'Lab nb', np.round(L[y,x0+i-4],1))
