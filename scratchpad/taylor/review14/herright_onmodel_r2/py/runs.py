import sys
from PIL import Image
import numpy as np
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/'
def cls(p):
    r,g,b=p
    if abs(r-g)<6 and abs(g-b)<6 and 190<r<215: return 'bg'
    if r<80 and g<70 and b<70: return 'K'
    if b>r and b>g: return 'D' if r<150 else 'C'   # denim / cuff
    if r>230 and g>225 and b>220: return 'W'
    if r>150 and g<90 and b<90: return 'R'
    if r>235 and g>195 and b>160: return 'P'  # pale
    if r>200 and g>180 and b>140 and (g-b)<45 and r-b<75: return 'P'
    if r-b>70: return 'T'
    return '?'
def runs(im,x,y0,y1,vert=True):
    out=[];cur=None;st=None
    rng=range(y0,y1)
    for y in rng:
        p=im[y,x] if vert else im[x,y]
        k=cls(tuple(int(v) for v in p))
        if k!=cur:
            if cur is not None: out.append((cur,st,y-1))
            cur=k;st=y
    out.append((cur,st,y1-1))
    return ' '.join(f'{k}{a}-{b}' for k,a,b in out if b-a>=1 or k in 'K')
view=sys.argv[1]; 
c=np.asarray(Image.open(S+view+'/clothed_v14.png').convert('RGB')).astype(int)
b=np.asarray(Image.open(S+view+'/bare_v14.png').convert('RGB')).astype(int)
mode=sys.argv[2]
for a in sys.argv[5:]:
    a=int(a); y0,y1=int(sys.argv[3]),int(sys.argv[4])
    vert= mode=='col'
    print(mode,a,'C:',runs(c,a,y0,y1,vert))
    print(mode,a,'B:',runs(b,a,y0,y1,vert))
