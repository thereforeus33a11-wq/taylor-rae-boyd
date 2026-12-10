import numpy as np
from PIL import Image
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
L=lambda p: np.asarray(Image.open(R+p).convert('RGB')).astype(float)
lum=lambda a: a@[0.299,0.587,0.114]
nb=lum(L('fix16/chest/B/bare_v16chest.png')); ob=lum(L('fix14/front/bare_v14.png'))
for x in (690,709,730,760):
    print('col',x)
    print(' new', ' '.join('%d:%.0f'%(y,nb[y,x]) for y in range(510,600,4)))
    print(' v14', ' '.join('%d:%.0f'%(y,ob[y,x]) for y in range(510,600,4)))
# horizontal profile at nipple row and at 560
for y in (545,560,600):
    print('row',y,' new', ' '.join('%d:%.0f'%(x,nb[y,x]) for x in range(640,800,8)))
    print('row',y,' v14', ' '.join('%d:%.0f'%(x,ob[y,x]) for x in range(640,800,8)))
