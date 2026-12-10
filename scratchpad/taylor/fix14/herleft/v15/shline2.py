from common import *
b=load('w/shl_b.png')
L=lum(b)
reg=(poly([(816,512),(830,512),(862,486),(902,466),(902,452),(880,452),(846,468),(818,494)])>0.5)
pts=[]
for x in range(824,886):
    col=np.where(reg[:,x],L[:,x],999)
    y=int(np.argmin(col)); 
    if col[y]<175: pts.append((x,y,col[y]))
pts=np.array(pts,np.float32); print(pts[::6])
co=np.polyfit(pts[:,0],pts[:,1],3)
xs=np.linspace(pts[0,0],pts[-1,0],200); ys=np.polyval(co,xs)
print('resid',np.abs(np.polyval(co,pts[:,0])-pts[:,1]).max())
np.save('w/shline_pts.npy',np.stack([xs,ys],1))
