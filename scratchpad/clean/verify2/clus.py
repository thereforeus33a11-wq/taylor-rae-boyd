import numpy as np, cv2
b=np.load('bmap.npy'); d=np.load('dmap.npy')
for name,m in [('blur>8',b>8),('px>48',d>48)]:
    m=cv2.dilate(m.astype(np.uint8),np.ones((15,15),np.uint8))
    n,l,st,c=cv2.connectedComponentsWithStats(m)
    idx=np.argsort(-st[1:,4])[:25]+1
    print(name,n-1)
    for i in idx:
        x,y,w,h,a=st[i]; print('  box',x,y,x+w,y+h,'area',a,'peak',round(float(b[l==i].max()),1),round(float(d[l==i].max()),1))
