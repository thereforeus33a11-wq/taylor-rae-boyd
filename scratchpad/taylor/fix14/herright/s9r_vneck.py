# s9r: V-neck skin wedge (review13 L40). Between the chest outline and the collar's top line the clothed image
# shows tan skin out to the V's tip (x ~905), but the bare's tan stopped at x ~878 and was pale beyond it, and the
# clothed wedge carried a stray second line parallel to the chest outline (x 886-898, y 503-510). Skin visible
# above the neckline is sun-exposed, so the bare's tan line must follow the collar's top edge exactly:
#  - bare: the pale skin in the wedge (outside the rim band) becomes tan via the pale/tan map (its shading kept),
#    with a crisp anti-aliased step on the collar's top edge (measured per column on the clothed image);
#  - clothed: the wedge pixels between the outline and the collar line are set to the bare's (identical skin,
#    stray line gone); the collar line's own anti-aliased top pixel is kept.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
C=load('w/s9q_C.png'); B=load('w/s9q_B.png')
Lc=lum(C); Lb=lum(B)
red=(C[...,0]-C[...,1]>90)
xs=np.arange(870,912); yo=[]; yc=[]
for x in xs:
    # bare outline: topmost ink run below y 470 in this column; its lower edge
    y=int(488+(x-870)*0.75)-7
    while Lb[y,x]>=110: y+=1
    while Lb[y,x]<110: y+=1
    yo.append(y)                       # first non-ink pixel below the outline
    # clothed collar top edge: first ink/red pixel at least 3 px below the outline that starts a run >= 3
    y2=y+1
    while not ((Lc[y2,x]<110 or red[y2,x]) and (Lc[y2+1,x]<110 or red[y2+1,x]) and (Lc[y2+2,x]<110 or red[y2+2,x])): y2+=1
    # sub-pixel edge from the AA pixel above the run
    a=np.clip((Lb[y2-1,x]-Lc[y2-1,x])/max(Lb[y2-1,x]-30,1),0,1)
    yc.append(y2-0.5-a)
yo=np.array(yo); yc=np.array(yc,float)
print('x',list(xs)); print('outline end',list(yo)); print('collar edge',list(np.round(yc,1)))
ycs=np.polyval(np.polyfit(xs,yc,2),xs)
print('collar fit',list(np.round(ycs,1)))
GR=B[...,1]/np.maximum(B[...,0],1)
dink=cv2.distanceTransform((Lb>=110).astype(np.uint8),cv2.DIST_L2,5)
B2=B.copy(); C2=C.copy(); n=0
# tan colour for the extended wedge: carried on from the bare's existing tan wedge (normalised blur), so there is
# no seam where the old wedge ended
yy,xx=np.mgrid[0:H,0:W]
valid=((GR<0.735)&(dink>2.2)&(xx>=846)&(xx<=878)&(yy>=478)&(yy<=506)).astype(np.float32)
fillc=np.zeros((H,W,3),np.float32); conf=np.zeros((H,W),np.float32)
for sg in [14,7,3.5]:
    num=cv2.GaussianBlur(B*valid[...,None],(0,0),sg); den=cv2.GaussianBlur(valid,(0,0),sg)
    v=num/np.maximum(den[...,None],1e-5); c=np.clip(den/0.08,0,1) if sg<14 else (den>1e-4).astype(np.float32)
    fillc=fillc*(1-c[...,None])+v*c[...,None]
# keep the bare's own light/shade variation (luminance ratio to its local mean), converted like the skin
Lloc=cv2.GaussianBlur(Lb,(0,0),4)
for i,x in enumerate(xs):
    for y in range(yo[i],int(np.ceil(ycs[i]))+1):
        cov=np.clip(ycs[i]-(y-0.5),0,1)                 # tan coverage of this pixel above the collar edge
        if cov<=0: continue
        rimw=np.clip((dink[y,x]-2.2)/1.0,0,1)            # keep the rim band next to the outline
        p=B[y,x]; pale=np.clip((GR[y,x]-0.755)/0.03,0,1)
        t=fillc[y,x]*np.clip(Lb[y,x]/max(Lloc[y,x],1),0.92,1.08)
        w=cov*rimw*pale
        B2[y,x]=w*t+(1-w)*p
        n+=w>0.05
for i,x in enumerate(xs):
    for y in range(yo[i],int(np.floor(ycs[i]))+1):
        if Lc[y,x]<lum(B2[y:y+1,x])[0]-25 and y>=int(np.floor(ycs[i])): continue   # collar line AA
        C2[y,x]=B2[y,x]
save(B2,'w/s9r_B.png'); save(C2,'w/s9r_C.png')
print('tanned px',n)
x0,y0,x1,y1=850,476,930,530
up=lambda I:cv2.resize(I[y0:y1,x0:x1],None,fx=7,fy=7,interpolation=cv2.INTER_NEAREST)
sep=np.full(((y1-y0)*7,6,3),(255,0,255),np.float32)
save(np.concatenate([up(C),sep,up(C2),sep,up(B),sep,up(B2)],1),'v/items/zvneck4.png')
