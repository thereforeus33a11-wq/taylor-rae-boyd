import sys, numpy as np, cv2
from PIL import Image
def load(p): return np.array(Image.open(p).convert('RGB')).astype(np.int32)
paths={'v14':sys.argv[1],'v15c':sys.argv[2],'v15b':sys.argv[3]}
for k,p in paths.items():
    a=load(p); r,g,b=a[...,0],a[...,1],a[...,2]
    hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
    H,S_,V=hsv[...,0],hsv[...,1],hsv[...,2]
    print('=====',k)
    # iris: cyan/aqua
    cy=(H>75)&(H<100)&(S_>90)&(V>90)
    cy[:200]=0; cy[320:]=0; cy[:, :680]=0; cy[:, 920:]=0
    n,lab,st,cen=cv2.connectedComponentsWithStats(cy.astype(np.uint8))
    comps=[(st[i,4],cen[i],st[i]) for i in range(1,n) if st[i,4]>80]
    comps.sort(key=lambda c:c[1][0])
    for c in comps: print(' iris area %d centre (%.1f,%.1f) bbox x%d-%d y%d-%d'%(c[0],c[1][0],c[1][1],c[2][0],c[2][0]+c[2][2]-1,c[2][1],c[2][1]+c[2][3]-1))
    if len(comps)>=2:
        L,Rr=comps[0],comps[-1]
        ang=np.degrees(np.arctan2(Rr[1][1]-L[1][1],Rr[1][0]-L[1][0]))
        print(' eye line %.2f deg, midpoint x %.1f, IPD %.1f'%(ang,(L[1][0]+Rr[1][0])/2,Rr[1][0]-L[1][0]))
    # eye whites: bright low-sat
    wh=(V>215)&(S_<40)
    wh[:230]=0; wh[300:]=0; wh[:, :690]=0; wh[:, 910:]=0
    # restrict to columns near irises
    for side,(x0,x1) in (('L',(690,795)),('R',(805,910))):
        m=np.zeros_like(wh); m[:,x0:x1]=wh[:,x0:x1]
        # include iris for eye opening
        m2=m|((cy)&(np.arange(a.shape[1])[None,:]>=x0)&(np.arange(a.shape[1])[None,:]<x1))
        n2,lab2,st2,cen2=cv2.connectedComponentsWithStats(m2.astype(np.uint8))
        if n2>1:
            i=1+np.argmax(st2[1:,4]); s=st2[i]
            print(' eye opening %s: x %d-%d (w %d) y %d-%d (h %d) area %d centre x %.1f'%(side,s[0],s[0]+s[2]-1,s[2],s[1],s[1]+s[3]-1,s[3],s[4],cen2[i][0]))
