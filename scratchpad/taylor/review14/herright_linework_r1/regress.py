import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for n,a13,a14 in [('c','/fix13/herright/clothed_v13.png','/fix14/herright/clothed_v14a.png'),('b','/fix13/herright/bare_v13.png','/fix14/herright/bare_v14a.png')]:
    L13=np.asarray(Image.open(S+a13).convert('L')).astype(int); L14=np.asarray(Image.open(S+a14).convert('L')).astype(int)
    K13=(L13<90).astype(np.uint8); K14=(L14<90).astype(np.uint8)
    lost=K13 & (1-cv2.dilate(K14,np.ones((5,5),np.uint8)))
    # lightened lines: local min in 3x3 got lighter by >35 where v13 local min <80
    m13=cv2.erode(L13.astype(np.uint8),np.ones((3,3),np.uint8)).astype(int); m14=cv2.erode(L14.astype(np.uint8),np.ones((3,3),np.uint8)).astype(int)
    light=((m13<80)&(m14-m13>35)).astype(np.uint8)
    for nm,msk in [('lost',lost),('lighter',light)]:
        k=cv2.dilate(msk,np.ones((9,9),np.uint8))
        nc,lab,st,_=cv2.connectedComponentsWithStats(k)
        out=[]
        for i in range(1,nc):
            x,y,w,h,_a=st[i]; cnt=int(msk[y:y+h,x:x+w].sum())
            if cnt>=3: out.append((x,y,x+w,y+h,cnt))
        print(n,nm,len(out))
        for o in sorted(out,key=lambda o:o[1]): print('   ',o)
