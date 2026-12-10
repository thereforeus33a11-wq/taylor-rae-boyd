import numpy as np, cv2, sys
from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
bg=(np.abs(a-202).max(2)<=3)
def runs(a,axis):
    # equality with next pixel along axis
    if axis==1:
        eq=np.all(a[:,1:]==a[:,:-1],axis=2); eq=np.pad(eq,((0,0),(0,1)))
    else:
        eq=np.all(a[1:]==a[:-1],axis=2); eq=np.pad(eq,((0,1),(0,0)))
    return eq
for axis,name in [(1,'H'),(0,'V')]:
    eq=runs(a,axis)&~bg
    # run length via cumulative
    L=np.zeros(eq.shape,int)
    if axis==1:
        for x in range(eq.shape[1]):
            L[:,x]=np.where(eq[:,x],(L[:,x-1] if x>0 else 0)+1,0)
    else:
        for y in range(eq.shape[0]):
            L[y]=np.where(eq[y],(L[y-1] if y>0 else 0)+1,0)
    m=(L>=10)
    # exclude pure black ink? keep all
    n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)),connectivity=8)
    print(name,'long-run px',m.sum(),'comps',n-1)
    for i in np.argsort(-s[1:,4])[:30]+1:
        x,y,w,h,ar=s[i]; print('  ',x,y,x+w,y+h,ar, a[y+h//2,x+w//2])
