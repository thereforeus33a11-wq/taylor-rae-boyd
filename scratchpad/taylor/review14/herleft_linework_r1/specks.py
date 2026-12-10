import numpy as np, cv2, sys
from PIL import Image
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/review14/herleft_linework_r1'
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
files={'c14':S+'/fix14/herleft/w/pre_c.png','b14':S+'/fix14/herleft/w/pre_b.png','c13':S+'/fix13/herleft/clothed_v13.png','b13':S+'/fix13/herleft/bare_v13.png'}
for k,f in files.items():
    a=np.array(Image.open(f).convert('RGB')).astype(np.int32)
    L=a.mean(2)
    chroma=a.max(2)-a.min(2)
    # background mask: near gray 202 and low chroma
    bgish=(np.abs(L-201)<6)&(chroma<6)
    # flood the outside from the corner on bgish
    m=bgish.astype(np.uint8)
    n,lab=cv2.connectedComponents(m,connectivity=4)
    outside=(lab==lab[5,5])
    # dilate outside by 3 to get pixels adjacent to background
    near=cv2.dilate(outside.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2).astype(bool)&~outside
    # colored pixels near background: chroma > 25 and lighter than 100 (i.e., not ink)
    flag=near&(chroma>28)&(L>90)
    # exclude regions known to be colored edges (hair is near background with color) -> report anyway with location
    n2,lab2,stats,cent=cv2.connectedComponentsWithStats(flag.astype(np.uint8),connectivity=8)
    res=[(int(stats[i,0]),int(stats[i,1]),int(stats[i,2]),int(stats[i,3]),int(stats[i,4])) for i in range(1,n2)]
    print(k,'flag px',flag.sum(),'components',len(res))
    np.save(f'{R}/flag_{k}.npy',flag)
    # print components outside hair zone (y>620 or x<990)
    for r in sorted(res,key=lambda r:(r[1],r[0])):
        x,y,w,h,ar=r
        if 600<y<2420 and ar>=1:
            print('  ',x,y,w,h,ar, a[y+h//2,x+w//2])
