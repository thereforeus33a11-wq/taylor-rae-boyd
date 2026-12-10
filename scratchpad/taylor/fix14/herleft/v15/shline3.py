from common import *
b=load('w/shl_b.png'); L=lum(b)
reg=(poly([(816,512),(830,512),(862,486),(902,466),(902,452),(880,452),(846,468),(818,494)])>0.5)
pts=[]
for x in range(824,867):
    col=np.where(reg[:,x],L[:,x],999); y=int(np.argmin(col))
    # sub-pixel centroid of darkness around the min
    ys=np.arange(y-2,y+3); wv=np.clip(200-L[ys,x],0,None)
    pts.append((x,(ys*wv).sum()/max(wv.sum(),1e-3)))
pts=np.array(pts)
co=np.polyfit(pts[:,0]-845,pts[:,1],2)
xs=np.linspace(822,874,120); ys=np.polyval(co,xs-845)
t=np.linspace(0,1,len(xs))
wid=np.interp(t,[0,0.12,0.45,0.8,1],[0.2,1.1,1.7,1.0,0.2])
s=stroke(np.stack([xs,ys],1),wid)
col=np.array([62,36,30],np.float32)
a=(s*0.92)[...,None]
out=b*(1-a)+col*a
save(out,'w/shl2_b.png'); print('ok', co)
