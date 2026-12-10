import numpy as np
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
k='bare'
b=np.asarray(Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB')).astype(float)
c=np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB')).astype(float)
Lb=b@[0.299,0.587,0.114]; Lc=c@[0.299,0.587,0.114]
for y in [1080,1110,1140,1170,1195]:
    xs=range(990,1018)
    print(y,'drop ', ' '.join(f'{Lb[y,x]-Lc[y,x]:4.1f}' for x in xs))
    print(y,'base ', ' '.join(f'{Lb[y,x]:4.0f}' for x in xs))
    print(y,'R-B  ', ' '.join(f'{b[y,x,0]-b[y,x,2]:4.0f}' for x in xs))
