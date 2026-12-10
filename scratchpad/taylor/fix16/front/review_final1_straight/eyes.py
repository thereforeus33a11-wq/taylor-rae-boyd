import numpy as np, sys, cv2
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
def stats(name,x0,x1,y0=240,y1=295):
    sub=(slice(y0,y1),slice(x0,x1))
    aqua=(H[sub]>=75)&(H[sub]<=100)&(S[sub]>90)&(V[sub]>120)
    star=(S[sub]<60)&(V[sub]>215)
    ys,xs=np.nonzero(aqua)
    # iris incl. star: fill
    m=aqua.astype(np.uint8)
    cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cnts,key=cv2.contourArea); hull=cv2.convexHull(c)
    filled=np.zeros_like(m); cv2.drawContours(filled,[hull],-1,1,-1)
    fy,fx=np.nonzero(filled)
    print(f'{name}: aqua px {aqua.sum()}, hull area {filled.sum()}, bbox x {fx.min()+x0}-{fx.max()+x0} y {fy.min()+y0}-{fy.max()+y0}, centroid ({fx.mean()+x0:.2f},{fy.mean()+y0:.2f})')
    # star centroid inside iris hull
    st=star&(filled>0); sy,sx=np.nonzero(st)
    if len(sx): print(f'   star px {st.sum()} centroid ({sx.mean()+x0:.2f},{sy.mean()+y0:.2f}) bbox x {sx.min()+x0}-{sx.max()+x0} y {sy.min()+y0}-{sy.max()+y0}')
    # eye white: bright low-sat outside iris hull
    wh=(S[sub]<50)&(V[sub]>200)&(filled==0)
    wy,wx=np.nonzero(wh)
    print(f'   white px {wh.sum()} x {wx.min()+x0}-{wx.max()+x0}')
    return fx.mean()+x0, fy.mean()+y0
print(sys.argv[1].split('/')[-1])
a=stats('L',705,790); b=stats('R',810,895)
print('  iris centre mid x %.2f, dy %.2f'%((a[0]+b[0])/2, b[1]-a[1]))
