import numpy as np
from PIL import Image
import sys
S=sys.argv[1]
def L(p):
    a=np.array(Image.open(S+'/'+p).convert('RGB')).astype(float)
    return a, 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
for name in ['fix14/front/bare_v14.png','fix16/chest/bare_v16chest.png']:
    a,l=L(name)
    ink=l<60
    print('==',name)
    # left breast: lowest ink per column in x 650-800, y 600-680
    lows=[]
    for x in range(645,800):
        ys=np.nonzero(ink[600:680,x])[0]
        if len(ys): lows.append((x,600+ys.max(),600+ys.min()))
    lows=np.array(lows)
    i=lows[:,1].argmax(); print('lowest ink (x,y)',lows[i,0],lows[i,1])
    print('ink x-range in y600-680:',lows[:,0].min(),lows[:,0].max())
    # sample bottom curve every 10 px
    print('bottom ink y by x:',[(int(x),int(y)) for x,y,_ in lows[::10]])
    # right breast
    lows2=[]
    for x in range(800,955):
        ys=np.nonzero(ink[600:680,x])[0]
        if len(ys): lows2.append((x,600+ys.max()))
    lows2=np.array(lows2); i=lows2[:,1].argmax(); print('right lowest',lows2[i])
    # lateral ink per row y 540-650 within x 640-700 (rightmost ink pixel inside = breast lateral edge)
    for y in range(545,660,5):
        xs=np.nonzero(ink[y,641:720])[0]
        print(y, 'ink x', (641+xs).tolist()[:12])
