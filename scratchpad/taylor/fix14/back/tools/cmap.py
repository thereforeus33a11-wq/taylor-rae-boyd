# cmap.py img x0 x1 y0 y1 : per-pixel classes  # ink  m mid  L lit tan  s shade tan  P pale lit  q pale shade  b band  ' ' bg
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
im=load(sys.argv[1]); x0,x1,y0,y1=map(int,sys.argv[2:6])
print('     '+''.join(str((x//10)%10) if x%10==0 else ' ' for x in range(x0,x1)))
for y in range(y0,y1):
    s=''
    for x in range(x0,x1):
        p=im[y,x]; l=p.mean(); gr=p[1]/max(p[0],1)
        if abs(p-BG).max()<6: c=' '
        elif l<90: c='#'
        elif p[2]>p[0]-5 and l>140: c='b'
        elif gr>0.76 and l>200: c='P'
        elif gr>0.76 and l>150: c='q'
        elif l>160: c='L'
        elif l>112: c='s'
        else: c='m'
        s+=c
    print(y,s)
