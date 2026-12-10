"""Per-row horizontal fit of a candidate body (already in original coordinates) to the original silhouette widths,
at rows where both show body (not the original's skirt/blouse-collar rows). Head rows (<545) and boots (>2200) untouched."""
import sys, json, numpy as np, cv2
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from fig import *
from align import ecc, warp
ORIG='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/user_front_clothed_51489.png'
o=load(ORIG); c=load(sys.argv[1])
cc,Wm=ecc(o,c,(560,60,1060,480)); c=warp(c,Wm)
mo=figure_mask(o); mc=figure_mask(c)
def span(m,y,legs=False):
    rs=[(a,b) for a,b in runs(m[y]) if b-a>20]
    if not legs:
        for a,b in rs:
            if a<=832<b: return a,b
        return None
    rs=[(a,b) for a,b in rs if a>420 and b<1250 and b-a>40]
    return (rs[0][0],rs[-1][1]) if rs else None
ctrl={}
bands=[(560,740,False),(890,1000,False),(1035,1072,False),(1325,1365,True),(1400,2100,True)]
for y0,y1,lg in bands:
    for y in range(y0,y1+1,5):
        so=span(mo,y,lg); sc=span(mc,y,lg)
        if so and sc: ctrl[y]=((so[1]-so[0])/(sc[1]-sc[0]), sc)
ys=np.array(sorted(ctrl)); rv=np.array([ctrl[y][0] for y in ys])
# anchors: no change at the neck and at the boots
ys=np.r_[540,ys,2140]; rv=np.r_[1.0,rv,1.0]
for yy_ in (790,800,810,820,830,840,850,860): ys=np.r_[ys,yy_]; rv=np.r_[rv,1.0]
o_=np.argsort(ys); ys=ys[o_]; rv=rv[o_]
R=np.interp(np.arange(H),ys,rv); R[:540]=1; R[2140:]=1
R=ndi.gaussian_filter1d(R,12); R[:540]=1; R=np.clip(R,0.85,1.15)
mapx=np.tile(np.arange(W,dtype=np.float32),(H,1)); mapy=np.tile(np.arange(H,dtype=np.float32)[:,None],(1,W))
xs=np.arange(W,dtype=np.float32)
for y in range(540,2200):
    lg=y>=1300
    sc=span(mc,y,lg) or span(mc,y,not lg)
    if not sc: continue
    a,b=sc; cx=(a+b)/2; half=(b-a)/2; r=R[y]
    F=45 if 840<=y<1300 else 70
    dx=xs-cx; ad=np.abs(dx); nh=half*r
    src=np.where(ad<=nh, cx+dx/r, xs - np.sign(dx)*(nh-half)*np.clip(1-(ad-nh)/F,0,1))
    mapx[y]=src
# smooth the map vertically so rows do not shear
mapx=ndi.gaussian_filter1d(mapx,8,axis=0)
out=cv2.remap(c.astype(np.float32),mapx,mapy,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
Image.fromarray(np.clip(out,0,255).round().astype(np.uint8)).save(sys.argv[2])
rep={int(y):round(float(R[y]),3) for y in (600,620,700,800,916,1050,1200,1340,1450,1700,1950,2150)}
print(json.dumps({'fit_ratio_at_rows':rep}))
