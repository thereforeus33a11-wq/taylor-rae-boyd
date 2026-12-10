#!/usr/bin/env python3
"""tri.py x0 y0 x1 y1 scale out [imgs...]: side-by-side crops of T5 | A | A3 (or given imgs)"""
import sys
from PIL import Image
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
x0,y0,x1,y1,s=map(int,sys.argv[1:6]); out=sys.argv[6]
ims=sys.argv[7:] or [B+'tall5/T5.png',B+'detail/cand_A.png',B+'detail/v3/cand_A3.png']
cs=[]
for p in ims:
    c=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)); cs.append(c.resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST if s>=4 else Image.LANCZOS))
W=sum(c.width for c in cs)+6*(len(cs)-1); o=Image.new('RGB',(W,cs[0].height),(40,40,40)); x=0
for c in cs: o.paste(c,(x,0)); x+=c.width+6
o.save(out)
