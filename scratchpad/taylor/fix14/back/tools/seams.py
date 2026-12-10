# seams.py C B : find straight vertical/horizontal colour steps (patch seams) inside skin/cloth areas
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
for p in sys.argv[1:]:
    I=load(p); l=lum(I)
    flat=(l>100)&(np.abs(I-BG).max(2)>12)
    flat=ero(flat,3)
    res=[]
    for axis in (1,0):
        d=np.abs(np.diff(I,axis=axis)).max(2)
        if axis==1: d=np.pad(d,((0,0),(0,1)))
        else: d=np.pad(d,((0,1),(0,0)))
        # step at this pixel, flat on both sides 2 px away
        if axis==1:
            side=np.maximum(np.roll(d,2,1),np.roll(d,-2,1))
        else:
            side=np.maximum(np.roll(d,2,0),np.roll(d,-2,0))
        st=(d>=4)&(side<=2.5)&flat
        # long straight runs along the edge direction
        k=np.ones((15,1) if axis==1 else (1,15),np.float32)
        run=cv2.filter2D(st.astype(np.float32),-1,k,borderType=cv2.BORDER_CONSTANT)
        m=run>=13
        n,lab,stt,_=cv2.connectedComponentsWithStats(dil(m,1).astype(np.uint8))
        for i in range(1,n):
            x,y,w,h,a=stt[i]
            res.append(('V' if axis==1 else 'H',x,y,w,h))
    print(p.split('/')[-1],len(res)); 
    for r in res[:400]: print('  ',r)
