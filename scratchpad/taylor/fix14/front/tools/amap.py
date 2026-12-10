import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
p=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); st=int(sys.argv[6]) if len(sys.argv)>6 else 1
C=load(p); g=L(C)
print('     '+''.join(str((x//10)%10) if x%10==0 else ' ' for x in range(x0,x1)))
for y in range(y0,y1,st):
    s=''
    for x in range(x0,x1):
        r,gg,b=C[y,x]; l=g[y,x]
        if l<70: ch='#'
        elif l<130: ch='+'
        elif b>r+2: ch='b'
        elif r>200 and gg<60: ch='R'
        elif r>150 and gg<80 and b<80: ch='r'
        else: ch=chr(ord('a')+int(np.clip((l-130)/5,0,25)))
        s+=ch
    print('%4d %s'%(y,s))
