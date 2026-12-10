import numpy as np, sys, cv2
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert('RGB'))
hsv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV).astype(int)
H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
def fit(name,x0,x1,y0=240,y1=295):
    sub=(slice(y0,y1),slice(x0,x1))
    aqua=((H[sub]>=75)&(H[sub]<=100)&(S[sub]>90)&(V[sub]>120))
    star=(S[sub]<60)&(V[sub]>215)
    m=(aqua).astype(np.uint8)
    cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cnts,key=cv2.contourArea); hull=cv2.convexHull(c)
    filled=np.zeros_like(m); cv2.drawContours(filled,[hull],-1,1,-1)
    # include dark rim: pixels with luma<90 adjacent within 2px of hull
    cn,_=cv2.findContours(filled,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    (cx,cy),(a,b),ang=cv2.fitEllipse(cn[0])
    # per-column height profile of the filled iris
    cols=filled.sum(0); xs=np.nonzero(cols)[0]
    left=cols[xs[:len(xs)//3]].mean(); right=cols[xs[-len(xs)//3:]].mean()
    print(f'{name}: ellipse c=({cx+x0:.1f},{cy+y0:.1f}) axes {a:.1f}x{b:.1f} angle {ang:.1f}; mean col height outer-third/inner-third: ', end='')
    return left,right
for p in sys.argv[1:2]:
    print(p.split('/')[-1])
    l=fit('L',705,790); print('left(outer) %.1f right(inner) %.1f'%l)
    r=fit('R',810,895); print('left(inner) %.1f right(outer) %.1f'%r)
