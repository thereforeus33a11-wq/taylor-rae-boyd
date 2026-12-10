import sys, numpy as np, cv2, heapq
from lib import *
X0,Y0,X1,Y1 = 720,982,834,1036
alpha = np.load('tuft_alpha.npy'); H,W = alpha.shape
a = load(sys.argv[1]).astype(float)[Y0:Y1,X0:X1]; LL = lum(a)
other = (LL < 70) | (a[...,2] > a[...,0])
Mh = alpha > 0.4
# waistband top per column
yw = np.full(W, H)
for x in range(W):
    ys = np.nonzero(other[:,x] & (np.arange(H) > 30))[0]
    if len(ys): yw[x] = ys.min()
def geo(seeds):
    D = np.full((H,W), np.inf); pq=[]
    for (y,x) in seeds: D[y,x]=0; heapq.heappush(pq,(0,y,x))
    while pq:
        d,y,x = heapq.heappop(pq)
        if d > D[y,x]: continue
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy==0 and dx==0: continue
                yy,xx = y+dy,x+dx
                if 0<=yy<H and 0<=xx<W and Mh[yy,xx]:
                    nd = d + (1.4142 if dy and dx else 1.0)
                    if nd < D[yy,xx]: D[yy,xx]=nd; heapq.heappush(pq,(nd,yy,xx))
    return D
base = [(y,x) for y in range(H) for x in range(W) if Mh[y,x] and y >= yw[x]-4]
Db = geo(base)
Dbf = np.where(np.isfinite(Db), Db, -1)
mx = cv2.dilate(Dbf.astype(np.float32), np.ones((5,5),np.uint8))
tips = [(y,x) for y in range(H) for x in range(W) if Mh[y,x] and Dbf[y,x] >= 6 and Dbf[y,x] >= mx[y,x]-1e-3]
Dt = geo(tips)
frac = np.where(np.isfinite(Db)&np.isfinite(Dt), Db/np.maximum(Db+Dt,1e-6), 0)
np.save('tuft_frac.npy', frac); np.save('tuft_Db.npy', Dbf)
print('tips', len(tips))
vis = np.zeros((H,W,3)); vis[...,0] = alpha*255; vis[...,1] = np.clip((frac-0.55)/0.3,0,1)*255*Mh
for (y,x) in tips: vis[y,x] = (255,255,0)
Image.fromarray(vis.astype(np.uint8)).resize((W*5,H*5),Image.NEAREST).save('s8_frac5x.png')
