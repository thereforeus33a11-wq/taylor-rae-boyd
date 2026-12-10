# copy of landmarks.py with search boxes widened so they hold the eyes, bites, septum, glint and lips both before and after levelling
# Front-view head landmarks for roll / yaw / gaze measurement.
import sys, json, math, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src=sys.argv[1]; outp=sys.argv[2]
a=np.array(Image.open(src).convert('RGB')).astype(int)
R,G,B=a[...,0],a[...,1],a[...,2]; L=(R+G+B)/3
res={}
def comps(mask,x0,y0,minpx=4):
    lab,n=ndi.label(mask); out=[]
    for i in range(1,n+1):
        ys,xs=np.nonzero(lab==i)
        if len(xs)>=minpx: out.append(dict(n=int(len(xs)),cx=float(xs.mean()+x0),cy=float(ys.mean()+y0),x0=int(xs.min()+x0),x1=int(xs.max()+x0),y0=int(ys.min()+y0),y1=int(ys.max()+y0)))
    return sorted(out,key=lambda c:-c['n'])
def circfit(xs,ys):
    A=np.c_[2*xs,2*ys,np.ones(len(xs))]; b=xs**2+ys**2
    cx,cy,c=np.linalg.lstsq(A,b,rcond=None)[0]; return float(cx),float(cy),float(math.sqrt(c+cx*cx+cy*cy))
import cv2
eyes={'hisR':(728,832,340,405),'hisL':(856,956,330,398)}
for nm,(x0,x1,y0,y1) in eyes.items():
    sub=a[y0:y1,x0:x1]; r,g,b=[sub[...,i] for i in range(3)]; l=(r+g+b)/3
    iris=(b>g+18)&(r>g+8)&(r<170)&(b<190)
    iris=ndi.binary_opening(iris)
    lab,n=ndi.label(iris); big=np.argmax(np.bincount(lab.ravel())[1:])+1; iris=lab==big
    hull=cv2.convexHull(np.c_[np.nonzero(iris)[1],np.nonzero(iris)[0]].astype(np.int32))
    hm=np.zeros(iris.shape,np.uint8); cv2.fillPoly(hm,[hull],1); hm=hm.astype(bool)
    # outer boundary of iris (not the top chord): boundary pixels of hull whose y > top+3
    ys,xs=np.nonzero(hm); top=ys.min()
    bd=hm&~ndi.binary_erosion(hm); by,bx=np.nonzero(bd); k=by>top+3
    cx,cy,rad=circfit(bx[k].astype(float),by[k].astype(float))
    pup=hm&(l<45); py,px=np.nonzero(pup)
    # eye opening: loose sclera + iris + pupil, below liner; component touching iris
    scl=(np.minimum(np.minimum(r,g),b)>120)&((np.maximum(np.maximum(r,g),b)-np.minimum(np.minimum(r,g),b))<32)
    op=scl|hm
    op=ndi.binary_closing(op,iterations=1)
    lab,n=ndi.label(op); kk=lab[int(cy),int(cx)] if lab[int(cy),int(cx)] else np.argmax(np.bincount(lab.ravel())[1:])+1
    opm=lab==kk; oy,ox=np.nonzero(opm)
    li=np.argmin(ox); ri=np.argmax(ox)
    # sclera on each side of the iris along the iris-centre row band
    rowband=opm[int(cy)-2:int(cy)+3]
    res[nm]=dict(iris_circle=dict(cx=cx+x0,cy=cy+y0,r=rad),iris_mask_centroid=dict(cx=float(np.nonzero(iris)[1].mean()+x0),cy=float(np.nonzero(iris)[0].mean()+y0)),
        pupil=dict(cx=float(px.mean()+x0) if len(px) else None,cy=float(py.mean()+y0) if len(py) else None,n=int(len(px))),
        opening=dict(x0=int(ox.min()+x0),x1=int(ox.max()+x0),y0=int(oy.min()+y0),y1=int(oy.max()+y0),
              corner_left=(int(ox[li]+x0),float(oy[ox==ox[li]].mean()+y0)),corner_right=(int(ox[ri]+x0),float(oy[ox==ox[ri]].mean()+y0)),n=int(len(ox))))
    Image.fromarray(np.stack([iris*255,opm*255,pup*255],-1).astype(np.uint8)).resize(((x1-x0)*5,(y1-y0)*5),Image.NEAREST).save(outp+f'_eye_{nm}.png')
# vampire bites: dark blobs under lip
sub=L[455:490,805:885]; c=comps(sub<70,805,455,10); res["bites"]=c[:6]
# septum ring: dark+silver ring pixels
sub=a[420:465,812:866]; l=L[420:465,812:866]; c=comps(l<60,812,420,10); res['septum_dark']=c[:2]
# nose glint
sub=L[395:440,815:866]; c=comps(sub>235,815,395,3); res['nose_glint']=c[:3]
# lips
sub=a[440:475,800:890]; r,g,b=[sub[...,i] for i in range(3)]
lip=(r>170)&(r-g>45)&(r-b>40)&(g<170)
lab,n=ndi.label(lip); 
if n: 
    big=np.argmax(np.bincount(lab.ravel())[1:])+1; lm=lab==big; ys,xs=np.nonzero(lm)
    li=np.argmin(xs); ri=np.argmax(xs)
    res['lips']=dict(n=int(len(xs)),cx=float(xs.mean()+800),cy=float(ys.mean()+440),left=(int(xs[li]+800),int(ys[li]+440)),right=(int(xs[ri]+800),int(ys[ri]+440)),y0=int(ys.min()+440),y1=int(ys.max()+440))
json.dump(res,open(outp+'_landmarks.json','w'),indent=1)
print(json.dumps(res,indent=1))
