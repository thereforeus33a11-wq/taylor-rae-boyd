import sys, numpy as np, math
from PIL import Image
from scipy import ndimage as nd
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
P={'base':S+'/fly_closed/final/clothed_front.png','A':S+'/v3/level/A/front.png','B':S+'/v3/level/B/front.png'}
def ang(p,q): return math.degrees(math.atan2(-(q[1]-p[1]), q[0]-p[0]))  # + = right side higher
for k,p in P.items():
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    R,G,B=a[...,0],a[...,1],a[...,2]; L=0.299*R+0.587*G+0.114*B
    y0,y1,x0,x1=320,410,700,1000
    sub=a[y0:y1,x0:x1]; r,g,b=sub[...,0],sub[...,1],sub[...,2]
    purple=(b-g>18)&(r-g>18)&(b>50)&(r<170)
    lab,n=nd.label(purple); sizes=nd.sum(purple,lab,range(1,n+1))
    idx=np.argsort(sizes)[::-1][:2]+1
    irises=[]
    for i in idx:
        ys,xs=np.nonzero(lab==i); irises.append((xs.mean()+x0,ys.mean()+y0,len(xs),xs.min()+x0,xs.max()+x0,ys.min()+y0,ys.max()+y0))
    irises.sort()
    # pupils: dark pixels within iris bbox expanded, lum<30
    pups=[]
    for (cx,cy,nn,xa,xb,ya,yb) in irises:
        m=np.zeros(L.shape,bool); 
        yy,xx=np.mgrid[0:L.shape[0],0:L.shape[1]]
        circ=((xx-cx)**2+(yy-cy)**2)<(0.35*(xb-xa))**2
        d=(L<35)&circ
        lb,nn2=nd.label(d)
        # component nearest centre
        if nn2==0: pups.append((np.nan,np.nan)); continue
        best=None
        for j in range(1,nn2+1):
            ys,xs=np.nonzero(lb==j); dd=(xs.mean()-cx)**2+(ys.mean()-cy)**2
            if best is None or len(xs)>best[2]: best=(xs.mean(),ys.mean(),len(xs))
        pups.append(best[:2])
    # sclera: bright low-sat pixels in eye region, per eye
    white=(L>205)&(np.abs(R-B)<25)&(np.abs(R-G)<30)
    eyes=[]
    for (cx,cy,*_) in irises:
        ys,xs=np.nonzero(white[int(cy)-25:int(cy)+25,int(cx)-75:int(cx)+75]); xs=xs+int(cx)-75; ys=ys+int(cy)-25
        # keep connected comps touching iris neighborhood
        mm=np.zeros_like(white); mm[ys,xs]=1
        lb,nn3=nd.label(mm); keep=np.zeros_like(white)
        for j in range(1,nn3+1):
            yj,xj=np.nonzero(lb==j)
            if len(xj)>15 and np.min(np.hypot(xj-cx,yj-cy))<30: keep|=(lb==j)
        ys,xs=np.nonzero(keep)
        lo=np.argmin(xs); hi=np.argmax(xs)
        eyes.append(((xs[lo],ys[lo]),(xs[hi],ys[hi]),xs.min(),xs.max()))
    print('==',k)
    for i,(ir,pu,e) in enumerate(zip(irises,pups,eyes)):
        print(' eye%d iris c=(%.1f,%.1f) n=%d bbox x%d-%d y%d-%d pupil=(%.1f,%.1f) sclera x %d..%d  white L=%.1f R=%.1f'%(i,ir[0],ir[1],ir[2],ir[3],ir[4],ir[5],ir[6],pu[0],pu[1],e[2],e[3],ir[0]-e[2],e[3]-ir[0]))
    print(' iris-line roll %.2f  pupil-line roll %.2f'%(ang(irises[0][:2],irises[1][:2]),ang(pups[0],pups[1])))
    print(' sclera outer-corner roll %.2f inner %.2f'%(ang(eyes[0][0],eyes[1][1]),ang(eyes[0][1],eyes[1][0])))
    np.save(S+'/rev_lvl/%s_eyes.npy'%k,np.array([[irises[0][0],irises[0][1],irises[1][0],irises[1][1]],[pups[0][0],pups[0][1],pups[1][0],pups[1][1]]]))
