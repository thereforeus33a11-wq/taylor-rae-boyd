import sys, numpy as np
from PIL import Image
a=np.asarray(Image.open('../../tall5/T5.png').convert('RGB')).astype(int)
x0,x1,y0,y1=map(int,sys.argv[1:5])
print('     '+''.join(str((x//10)%10) if x%10==0 else ' ' for x in range(x0,x1)))
print('     '+''.join(str(x%10) for x in range(x0,x1)))
for y in range(y0,y1):
    s=''
    for x in range(x0,x1):
        R,G,B=a[y,x]; L=.3*R+.59*G+.11*B; r=R-max(G,B); sat=max(R,G,B)-min(R,G,B)
        if L<60 and r<30: c='#'
        elif L<110 and r<30: c='+'
        elif r>=30 and L<130: c='r' if L>45 else 'R'
        elif sat<20 and L>=95: c='s' if L>170 else 'g'
        elif L<170: c='b'
        else: c='.'
        s+=c
    print(f'{y:4d} '+s)
