import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
files={'c14':S+'/fix14/herleft/w/pre_c.png','b14':S+'/fix14/herleft/w/pre_b.png','c13':S+'/fix13/herleft/clothed_v13.png','b13':S+'/fix13/herleft/bare_v13.png'}
for k,f in files.items():
    a=np.array(Image.open(f).convert('RGB')).astype(np.int32)
    L=a.mean(2)
    # figure mask: pixels differing from bg by >12
    fg=(np.abs(L-201)>12)|((a.max(2)-a.min(2))>12)
    n,lab,st,ce=cv2.connectedComponentsWithStats(fg.astype(np.uint8),connectivity=8)
    big=np.argmax(st[1:,4])+1
    out=[]
    for i in range(1,n):
        if i==big: continue
        x,y,w,h,ar=st[i]
        out.append((x,y,w,h,ar))
    print(k,'detached fg components:',len(out))
    for o in sorted(out,key=lambda t:-t[4])[:40]: print('  ',o)
