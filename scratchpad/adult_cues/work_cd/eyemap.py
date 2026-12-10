import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, numpy as np
view=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2].split(','))
a=C.load_canon(view).astype(int) if len(sys.argv)<4 else C.load(sys.argv[3]).astype(int)
R,G,B=a[...,0],a[...,1],a[...,2]; L=(R+G+B)/3
print('    '+''.join(str((x//10)%10) if x%10==0 else ' ' for x in range(x0,x1)))
for y in range(y0,y1):
    s=''
    for x in range(x0,x1):
        r,g,b,l=R[y,x],G[y,x],B[y,x],L[y,x]
        if l>235: c='W'
        elif l>140 and abs(r-b)<22 and r-g<28: c='.'   # sclera
        elif b>g+12 and r>g+8 and l<170: c='o' if l>60 else 'q'   # iris
        elif l<40: c='#'
        elif l<90: c='+'
        elif r-g>30: c='-'   # skin/lid
        else: c=','
        s+=c
    print('%4d'%y+s)
