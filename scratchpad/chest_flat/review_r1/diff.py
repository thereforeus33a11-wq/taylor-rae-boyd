import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
for v in ['front','hisleft','hisright','back']:
    a=Image.open(f'{S}/venice_help/turnaround/final/clothed_{v}.png'); b=Image.open(f'{S}/chest_flat/final/clothed_{v}.png')
    print(v,a.size,a.mode,b.size,b.mode)
    A=np.asarray(a.convert('RGB')).astype(int); B=np.asarray(b.convert('RGB')).astype(int)
    d=np.abs(A-B).max(2)
    for t in [0,8,24]:
        ys,xs=np.nonzero(d>t)
        if len(ys): print('  thr',t,'n',len(ys),'box x',xs.min(),xs.max(),'y',ys.min(),ys.max())
        else: print('  thr',t,'none')
    Image.fromarray(((d>0)*255).astype(np.uint8)).save(f'dmask_{v}.png')
