# runs.py img x0 x1 y0 y1 step : ascii map of a region (# ink, + dark, g bg-grey, b bluish, . other)
import sys
from common14 import *
img=load(sys.argv[1]); x0,x1,y0,y1,st=map(int,sys.argv[2:7])
R=img[y0:y1,x0:x1]; l=R.mean(2); s=R.max(2)-R.min(2)
print('     '+''.join(str((x0+i)//10%10) if (x0+i)%10==0 else ' ' for i in range(x1-x0)))
for j in range(0,y1-y0,st):
    out=''
    for i in range(x1-x0):
        v=l[j,i]
        if v<90: c='#'
        elif v<160: c='+'
        elif s[j,i]<6 and abs(v-202.5)<4: c='g'
        elif R[j,i,2]>R[j,i,0]+2: c='b'
        else: c='.'
        out+=c
    print(y0+j,out)
