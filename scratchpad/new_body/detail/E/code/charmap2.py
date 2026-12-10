import sys, numpy as np
from PIL import Image
a=np.asarray(Image.open('../../tall5/T5.png').convert('RGB')).astype(float)
x0,x1,y0,y1=map(int,sys.argv[1:5])
print('     '+''.join(str((x//10)%10) if x%10==0 else ' ' for x in range(x0,x1)))
print('     '+''.join(str(int(x)%10) for x in range(x0,x1)))
for y in range(y0,y1):
    s=''
    for x in range(x0,x1):
        R,G,B=a[y,x]; L=.3*R+.59*G+.11*B; sat=max(R,G,B)-min(R,G,B)
        gr=(G+1)/(R+1)
        if L<120 and gr>=0.35 and sat<45: c='#'          # warm black / grey line
        elif gr<0.3 and R<200: c='R' if L<45 else 'r'     # iris (G tiny vs R)
        elif sat<22 and L>=95: c='s'
        elif L<160 and gr<0.75: c='b'
        else: c='.'
        s+=c
    print(f'{y:4d} '+s)
