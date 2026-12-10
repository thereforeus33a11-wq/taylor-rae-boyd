import sys
from PIL import Image; import numpy as np
a=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
x0,x1=int(sys.argv[2]),int(sys.argv[3])
ys=[int(v) for v in sys.argv[4].split(',')]
def cls(p):
    r,g,b=p; L=(r+g+b)/3
    if L<70: return '#'
    if abs(r-0xCA)<6 and abs(g-0xCA)<6 and abs(b-0xCA)<6: return ' '
    if b>r+5 and L>150: return 'b'   # blue-grey rim / icy
    if g/max(r,1)>0.75 and L>150: return 'h' # hair cream/khaki light
    if g/max(r,1)>0.75 and L>100: return 'k'
    return 's'  # skin etc
for y in ys:
    s=''.join(cls(a[y,x]) for x in range(x0,x1))
    # compress into runs
    out=[];i=0
    while i<len(s):
        j=i
        while j<len(s) and s[j]==s[i]: j+=1
        out.append('%s[%d-%d]'%(s[i] if s[i]!=' ' else '_',x0+i,x0+j-1)); i=j
    print(y,' '.join(out))
