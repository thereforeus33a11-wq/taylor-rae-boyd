import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def L(p): return np.asarray(Image.open(p).convert('L')).astype(float)
for tag,p in [('orig',f'{S}/venice_help/turnaround/final/clothed_front.png'),('new',f'{S}/chest_flat/final/clothed_front.png')]:
    a=L(p)
    print(tag)
    for y0 in range(660,820,16):
        row=[]
        for x0 in range(700,1000,20):
            blk=a[y0:y0+16,x0:x0+20]
            m=blk[blk<50]
            row.append(f'{m.mean():4.1f}' if m.size>40 else '  - ')
        print(f' y{y0}',' '.join(row))
