"""On pixels where v14 bare == v14 clothed: count pixels where only one image changed, and where the composites differ."""
import sys, numpy as np
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'; H=T+'/fix16/defs/herright'
pfx=sys.argv[1] if len(sys.argv)>1 else H+'/out/{k}_defs_composite.png'
ld=lambda p: np.array(Image.open(p).convert('RGB')).astype(int)
b0,c0=ld(T+'/fix14/herright/bare_v14.png'),ld(T+'/fix14/herright/clothed_v14.png')
b1,c1=ld(pfx.format(k='bare')),ld(pfx.format(k='clothed'))
sh=np.all(b0==c0,2); chb=np.any(b1!=b0,2); chc=np.any(c1!=c0,2)
only=sh&(chb^chc); diff=sh&np.any(b1!=c1,2)
L=lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
print('shared px',int(sh.sum()),'| changed only in one image (shared px):',int(only.sum()),'| composites differ on shared px:',int(diff.sum()),
      '| max luma diff there',round(float(np.abs(L(b1)-L(c1))[sh].max()),2))
if only.any():
    ys,xs=np.nonzero(only); print(' bbox',xs.min(),ys.min(),xs.max(),ys.max())
