import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
P={'c':S+'/fix14/herright/clothed_v14a.png','b':S+'/fix14/herright/bare_v14a.png','c13':S+'/fix13/herright/clothed_v13.png','b13':S+'/fix13/herright/bare_v13.png'}
for k,p in P.items():
    a=np.asarray(Image.open(p).convert('RGB')).astype(int)
    bg=np.abs(a-np.array([201,201,202])).max(2)<=4
    n,lab,st,_=cv2.connectedComponentsWithStats(bg.astype(np.uint8),connectivity=4)
    big=np.argmax(st[1:,4])+1
    holes=[(st[i,0],st[i,1],st[i,2],st[i,3],st[i,4]) for i in range(1,n) if i!=big and st[i,4]>=1]
    # filter holes inside figure bbox
    holes=[h for h in holes if 540<h[0]<1040 and h[1]<2420]
    L=a.mean(2)
    dark=(L<90).astype(np.uint8)
    n2,lab2,st2,_=cv2.connectedComponentsWithStats(dark,connectivity=8)
    specks=[(st2[i,0],st2[i,1],st2[i,4]) for i in range(1,n2) if st2[i,4]<=6]
    print(k,'bg-islands',len(holes),'dark specks',len(specks))
    for h in sorted(holes,key=lambda h:-h[4])[:40]: print('  hole',h)
    print('  specks',specks[:80])
