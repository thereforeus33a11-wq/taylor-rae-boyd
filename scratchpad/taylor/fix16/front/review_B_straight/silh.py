import numpy as np, sys
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
ims={'v14c':S+'/fix14/front/clothed_v14.png','Bc':S+'/fix16/front/B/clothed_v16face.png','v14b':S+'/fix14/front/bare_v14.png','Bb':S+'/fix16/front/B/bare_v16face.png'}
A={k:np.asarray(Image.open(v).convert('RGB')).astype(float) for k,v in ims.items()}
bg=A['v14c'][5,5]; print('bg',bg)
def edges(a,y):
    row=a[y]; d=np.abs(row-bg).sum(1)
    nb=np.nonzero(d>40)[0]
    # restrict to head area 560..1100
    nb=nb[(nb>560)&(nb<1100)]
    if len(nb)==0: return None
    return nb.min(), nb.max()
print('y  ', '  '.join('%-18s'%k for k in A))
for y in range(60,330,10):
    out=[]
    for k,a in A.items():
        e=edges(a,y)
        out.append('%4d %4d c%6.1f'%(e[0],e[1],(e[0]+e[1])/2) if e else ' '*18)
    print(y,' '.join(out))
