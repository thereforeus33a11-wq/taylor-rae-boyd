import sys
from PIL import Image; import numpy as np
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
kind=sys.argv[1]; x0,x1,y0,y1=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1
for tag,p in [('v14',f'{SCR}/fix14/front/{kind}_v14.png'),('v16',f'{SCR}/fix16/outline/front/{kind}_v16outline.png')]:
    im=np.array(Image.open(p).convert('RGB')).astype(int)
    print(tag)
    for y in range(y0,y1,step):
        s=''
        for x in range(x0,x1):
            r,g,b=im[y,x]; L=(r+g+b)/3
            if L<60: c='#'
            elif L<110: c='+'
            elif b>r+6 and L<200: c='b'
            elif b>r+6: c='c'
            elif abs(r-201)<5 and abs(g-201)<5 and abs(b-201)<5: c='.'
            elif r>b+25: c='s'
            else: c='?'
            s+=c
        print(y,s)
