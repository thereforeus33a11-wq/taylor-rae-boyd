import cv2,sys,json; sys.path.insert(0,'.')
from common14 import *
C,B=stage_load('s6b')
fc=load(D+'/../../fix13/front/clothed_v13.png'); fcf=np.ascontiguousarray(fc[:,::-1])
def edges(img,ys,xref):
    pts=[]
    for y in ys:
        row=np.abs(img[y]-BG).max(1)>=10
        if not row[xref]: continue
        l=xref
        while row[l-1]: l-=1
        r=xref
        while row[r+1]: r+=1
        pts.append((l,y)); pts.append((r,y))
    return np.array(pts,float)
res={}
for nm,ysb,xb,ysf,xf in [('L',range(925,1043),None,range(925,1043),None),('R',range(925,1043),None,range(905,1025),None)]:
    pass
cfg={'L':dict(ysb=range(930,1042),fn=lambda y:int(round(556.5-(y-880)*0.41)),ysf=range(930,1042),ff=lambda y:int(round(597-(y-880)*0.32))),
     'R':dict(ysb=range(940,1042),fn=lambda y:int(round(1106+(y-880)*0.40)),ysf=range(930,1024),ff=lambda y:int(round(1107+(y-880)*0.47)))}
for k,c in cfg.items():
    pb=np.array([p for y in c['ysb'] for p in edges(C,[y],c['fn'](y))])
    pf=np.array([p for y in c['ysf'] for p in edges(fcf,[y],c['ff'](y))])
    m=np.zeros((H,W),np.uint8)
    for x,y in pb: m[int(y),int(x)]=1
    dt=cv2.distanceTransform((1-m).astype(np.uint8),cv2.DIST_L2,5)
    cf=pf.mean(0)
    def tf(p,th,s,tx,ty):
        R=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]])
        return (p-cf)@R.T*s+cf+np.array([tx,ty])
    def cost(v):
        q=tf(pf,*v); xi=np.clip(q[:,0],0,W-1).astype(int); yi=np.clip(q[:,1],0,H-1).astype(int)
        d=dt[yi,xi]
        # penalise points beyond the back rows range
        return np.mean(np.minimum(d,15)**2)
    bestc=None
    for th in np.radians(np.arange(-12,12.1,0.5)):
        for sc in [0.97,0.985,1.0,1.015,1.03]:
            q0=tf(pf,th,sc,0,0)
            for ty in range(-40,41,2):
                tx=pb[:,0].mean()-q0[:,0].mean()
                for dx in range(-12,13,2):
                    v=(th,sc,tx+dx,ty); c0=cost(v)
                    if bestc is None or c0<bestc[0]: bestc=(c0,v)
    v=list(bestc[1])
    # fine local search
    steps=[np.radians(0.25),0.005,0.5,0.5]
    for it in range(60):
        improved=False
        for i in range(4):
            for sg in (-1,1):
                w=list(v); w[i]+=sg*steps[i]
                c1=cost(w)
                if c1<cost(v): v=w; improved=True
        if not improved:
            steps=[x/2 for x in steps]
            if steps[2]<0.05: break
    class R_: pass
    best=R_(); best.x=np.array(v); best.fun=cost(v)
    print(k,best.x,np.degrees(best.x[0]),best.fun)
    res[k]=dict(th=float(best.x[0]),s=float(best.x[1]),tx=float(best.x[2]),ty=float(best.x[3]),cx=float(cf[0]),cy=float(cf[1]))
json.dump(res,open(ST+'/hands_fit.json','w'),indent=1)
