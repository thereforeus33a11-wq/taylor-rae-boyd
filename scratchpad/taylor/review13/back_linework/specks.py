import sys, numpy as np, cv2
from PIL import Image
p=sys.argv[1]
a=np.array(Image.open(p).convert('RGB')).astype(np.float32)
L=a.mean(2)
med=cv2.medianBlur(L.astype(np.uint8),9).astype(np.float32)
dark=(med-L>28)
n,lab,st,cen=cv2.connectedComponentsWithStats(dark.astype(np.uint8),connectivity=8)
# skin mask: warm colours
r,g,b=a[...,0],a[...,1],a[...,2]
skin=(r>150)&(r-b>40)&(g>90)
skin=cv2.erode(skin.astype(np.uint8),np.ones((3,3),np.uint8),iterations=1)
out=[]
for i in range(1,n):
    x,y,w,h,ar=st[i]
    if ar>60 or ar<2: continue
    # neighbourhood mostly skin
    y0,y1,x0,x1=max(0,y-6),y+h+6,max(0,x-6),x+w+6
    if skin[y0:y1,x0:x1].mean()<0.55: continue
    out.append((int(x),int(y),int(w),int(h),int(ar)))
# exclude freckle zones (buttocks 600-1080 x, 1000-1260 y), shoulders (580-1090, 440-700)
def zone(x,y):
    if 590<=x<=1090 and 990<=y<=1265: return 'butt'
    if 580<=x<=1100 and 440<=y<=720: return 'shoulder'
    return 'other'
oth=[o for o in out if zone(o[0],o[1])=='other']
print(p.split('/')[-1],'total',len(out),'outside freckle zones',len(oth))
for o in oth: print(o)
