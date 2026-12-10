import numpy as np, sys
sys.path.insert(0,'tools')
from widths import P, mask_fig
from PIL import Image
k=sys.argv[1]; y0,y1,st=map(int,sys.argv[2:5]); mid=int(sys.argv[5])
a=np.asarray(Image.open(P[k]).convert('RGB')).astype(int)
m=mask_fig(k,a)
for y in range(y0,y1,st):
    row=m[y]
    if not row[mid]:
        # thigh gap: report both thighs
        l=mid
        while l>0 and not row[l]: l-=1
        r=mid
        while r<len(row)-1 and not row[r]: r+=1
        # extents of left thigh and right thigh
        ll=l
        while ll>0 and row[ll]: ll-=1
        rr=r
        while rr<len(row)-1 and row[rr]: rr+=1
        print(y,'GAP',l,r,'thighs',ll+1,l,'|',r,rr-1,'w',l-ll,rr-r, 'outer',rr-1-ll-1)
        continue
    l=mid
    while l>0 and row[l]: l-=1
    r=mid
    while r<len(row)-1 and row[r]: r+=1
    print(y,l+1,r-1,r-l-1)
