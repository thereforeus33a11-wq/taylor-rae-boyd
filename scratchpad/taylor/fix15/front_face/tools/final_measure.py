"""Straightness measures on a full 1696x2528 front image (head region)."""
import sys, numpy as np, cv2, json
from PIL import Image
def m(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int); R,G,B=a[...,0],a[...,1],a[...,2]; lum=a.mean(2)
    aq=((G-R>70)&(B-R>70)&(G>150)).astype(np.uint8); aq[:150]=0; aq[350:]=0
    aq=cv2.morphologyEx(aq,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(aq,8)
    c=sorted([(st[i,4],cen[i],st[i]) for i in range(1,n)],key=lambda t:-t[0])[:2]; c=sorted(c,key=lambda t:t[1][0])
    (aL,cL,sL),(aR,cR,sR)=c
    ang=np.degrees(np.arctan2(cR[1]-cL[1],cR[0]-cL[0])); mid=(cL+cR)/2
    # eye openings: on the iris centre row, the run of white/aqua pixels around the iris
    def opening(cc):
        y=int(round(cc[1])); x=int(round(cc[0])); row=a[y]; ok=lambda p: (p.mean()>200 and abs(int(p[0])-int(p[2]))<40) or (p[1]-p[0]>60)
        l=x
        while ok(row[l-1]): l-=1
        r=x
        while ok(row[r+1]): r+=1
        return l,r
    oL=opening(cL); oR=opening(cR)
    gaze=[round((cL[0]-(oL[0]+oL[1])/2),1), round((cR[0]-(oR[0]+oR[1])/2),1)]
    # mouth: dark pixels in a box under the nose
    yy,xx=np.where(lum[int(mid[1])+70:int(mid[1])+105, int(mid[0])-40:int(mid[0])+40]<110)
    mouth=(round(float(xx.mean()+mid[0]-40),1), round(float(yy.mean()+mid[1]+70),1), int(xx.max()-xx.min()+1)) if len(xx) else None
    # chin: lowest face-skin pixel above the jaw ink, columns mid-50..mid+50
    best=None
    for x in range(int(mid[0])-50,int(mid[0])+51):
        y=int(mid[1])+100
        while y<500 and lum[y,x]>=70: y+=1
        if best is None or y>best[1]: best=(x,y); xs=[x]
        elif y==best[1]: xs.append(x)
    chin=(round(float(np.mean(xs)),1),best[1])
    return {'irisL':[round(float(cL[0]),1),round(float(cL[1]),1),int(aL)],'irisR':[round(float(cR[0]),1),round(float(cR[1]),1),int(aR)],
            'eye_line_deg':round(float(ang),2),'eye_mid_x':round(float(mid[0]),1),'ipd':round(float(np.hypot(*(cR-cL))),1),
            'eye_openings':[oL,oR],'iris_offset_in_opening_px':gaze,'mouth_centre':mouth,'chin_vertex':chin}
for p in sys.argv[1:]:
    print(p.split('/')[-1], json.dumps(m(p), default=int))
