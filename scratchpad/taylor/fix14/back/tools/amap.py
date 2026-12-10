# amap.py img x0 x1 y0 y1 step : class map: ' ' bg, # ink, p plum, b band, w pale skin, . tan, + dark skin
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
img=load(sys.argv[1]); x0,x1,y0,y1,st=map(int,sys.argv[2:7])
R=img[y0:y1,x0:x1].astype(int); l=R.mean(2)
print('     '+''.join(str((x0+i)//10%10) if (x0+i)%10==0 else ' ' for i in range(x1-x0)))
for j in range(0,y1-y0,st):
    o=''
    for i in range(x1-x0):
        r,g,b=R[j,i]; v=l[j,i]
        if abs(r-203)<4 and abs(g-202)<4 and abs(b-202)<4: c=' '
        elif r-g>=12 and b-g>=4 and v<130: c='p'
        elif v<55: c='#'
        elif b>r-10 and v>140: c='b'
        elif v<120: c='+'
        elif r-b<75 and v>178: c='w'
        else: c='.'
        o+=c
    print(y0+j,o)
