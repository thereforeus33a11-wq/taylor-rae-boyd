# t02: gluteal folds (tapered tails, symmetric), cleft Y branches, rounded thigh-gap top, inner-thigh lines + rim bands
import sys, json; sys.path.insert(0,sys.path[0])
from geo import *
from strokes import catmull, render, nearest
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t01.png'); C=L(D+'/stages2/C_t01.png')
c=828.5
BGc=np.array([203,202,202.])
yy,xx=np.mgrid[0:H,0:W]
# ---- traced current lines ----
fl=trace_cols(B,range(668,806,1),1238,half=4); fr=trace_cols(B,range(988,851,-1),1240,half=4)
def ser(tr):
    t=tr[~np.isnan(tr[:,1])]; return t[:,0],t[:,1]
xl,ylv=ser(fl); xr,yrv=ser(fr)
# symmetric fold: average left and mirrored right
xs=np.arange(668,803,1)+0.5
yl=np.interp(xs,xl,ylv); yr=np.interp(2*c-xs,xr[::-1],yrv[::-1])
from scipy.signal import savgol_filter
ys_=savgol_filter(0.5*(yl+yr),31,3)
# left contour: tail -> fold -> up into the Y branch to the cleft junction
fold=[(x,y) for x,y in zip(xs[::10],ys_[::10])]
tail=[(659.0,ys_[0]-1.2)]
branch=[(805.6,1232.0),(810.5,1229.0),(815.6,1224.0),(819.8,1218.0),(823.2,1212.0),(825.9,1207.5),(828.3,1204.2)]
ptsL=tail+fold+[(797.0,float(np.interp(797,xs,ys_)))]+branch
ptsL=[p for i,p in enumerate(ptsL) if i==0 or p[0]>ptsL[i-1][0]-0.01]
pathL=catmull(ptsL,12)
pathR=pathL.copy(); pathR[:,0]=2*c-pathR[:,0]
def w_fold(u):
    u=np.asarray(u,float)
    # taper in over the first 18% (tail), ~2.6 px along the fold, thinner up the branch
    a=np.clip(u/0.20,0,1); a=a*a*(3-2*a)
    b=1-0.45*np.clip((u-0.80)/0.20,0,1)
    return 0.3+2.3*a*b
# ---- gap: left thigh line -> rounded top -> right thigh line ----
left=[(803.2,1346.5),(805.5,1330.5),(807.1,1314.5),(808.4,1298.5),(809.1,1284),(808.9,1270),(808.3,1258),(808.2,1250)]
top=[(809.0,1243.0),(811.3,1238.6),(815.0,1235.6),(821.0,1233.9),(828.5,1233.4)]
ptsG=left+top+[(2*c-x,y) for x,y in top[::-1][1:]]+[(2*c-x,y) for x,y in left[::-1]]
pathG=catmull(ptsG,12)
from strokes import arclen
sG=arclen(pathG); LG=sG[-1]
# arc fraction where y crosses 1250 on each side (band taper ends)
def ufor_y(path,s,yv,first=True):
    idx=np.nonzero(path[:,1]<=yv)[0]; k=idx[0] if first else idx[-1]; return s[k]/s[-1]
u1=ufor_y(pathG,sG,1252,True); u2=ufor_y(pathG,sG,1252,False)
def w_gap(u):
    u=np.asarray(u,float); m=np.minimum(u,1-u)      # distance from the nearer end
    top=0.5*(u1+(1-u2))                              # arc fraction of y=1252 from the end
    wend=3.6; wmid=2.9; wtop=2.4
    t=np.clip(m/top,0,1); w=wend+(wmid-wend)*t
    t2=np.clip((m-top)/(0.5-top),0,1); w=np.where(m>top,wmid+(wtop-wmid)*t2,w)
    return w
def b_gap(u):
    u=np.asarray(u,float); m=np.minimum(u,1-u); top=0.5*(u1+(1-u2))
    t=np.clip(m/top,0,1)                 # 0 at the bottom end, 1 at y~1252
    bw=5.0-0.8*t                         # ~5 px at the join, ~4.2 at 1260
    taper=1-np.clip((m-top*0.80)/(top*0.30),0,1)   # taper to 0 just above y~1252
    return bw*taper*taper*(3-2*taper)
band_cols=[(199,219,232),(186,200,213),(177,188,203),(174,185,200)]
# ---- skin under the old lines: inpaint ----
def inpaint(img,mask,r=5):
    u8=np.clip(img+0.5,0,255).astype(np.uint8)
    return cv2.inpaint(u8,mask.astype(np.uint8),r,cv2.INPAINT_TELEA).astype(np.float32)
def old_lines_mask(img,win):
    x0,y0,x1,y1=win; m=np.zeros((H,W),bool)
    l=lum(img); band=(img[...,2]>img[...,0]-8)&(l>135)&~(np.abs(img-BGc).max(2)<6)
    sub=((l<150)|band)&~(np.abs(img-BGc).max(2)<6)
    m[y0:y1,x0:x1]=sub[y0:y1,x0:x1]
    return m
# region near the new paths
def near(path,r):
    sd,_,_=nearest(xx[1150:1360,600:1060]+0.5,yy[1150:1360,600:1060]+0.5,path)
    m=np.zeros((H,W),bool); m[1150:1360,600:1060]=np.abs(sd)<r; return m
nL=near(pathL,5); nR=near(pathR,5); nG=near(pathG,9)
for nm,img in (('B',B),):
    pass
def process(img, is_clothed):
    out=img.copy()
    l=lum(img)
    bgm=np.abs(img-BGc).max(2)<6
    denim=(img[...,2]>img[...,0]+6)&(l<150)&(l>30) if is_clothed else np.zeros((H,W),bool)
    if is_clothed:
        # denim + its outline (the crotch and the leg openings): never touched here
        dn=denim|((l<60)&cv2.dilate(denim.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool))
        dn=cv2.dilate(dn.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    else:
        dn=np.zeros((H,W),bool)
    # 1. remove old fold/branch lines (skin both sides)
    mF=(nL|nR)&old_lines_mask(img,(640,1195,1010,1256))&~dn
    out=np.where(mF[...,None],inpaint(out,cv2.dilate(mF.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~dn,4),out)
    # 2. remove old gap line + inner-thigh lines + bands: gap side -> background, thigh side -> skin
    sdg,_,_=nearest(xx[1150:1360,600:1060]+0.5,yy[1150:1360,600:1060]+0.5,pathG)
    SD=np.zeros((H,W)); SD[1150:1360,600:1060]=sdg
    mG=nG&old_lines_mask(img,(780,1225,880,1350))&~dn
    neg=mG&(SD<0); pos=mG&(SD>=0)
    skin_fill=inpaint(out,cv2.dilate(neg.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)|cv2.dilate(pos.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool),5)
    out=np.where(neg[...,None],skin_fill,out)
    out=np.where(pos[...,None],BGc,out)
    # also clear the old gap fill to background on the positive side inside the window
    clr=nG&(SD>=0)&~dn&((yy>1236))
    out=np.where(clr[...,None],BGc,out)
    fill=out.copy()
    # 3. draw
    msk=~dn
    o,tL=render(out,pathL,w_fold,fill_neg=fill,fill_pos=fill,mask=msk); out=o
    o,tR=render(out,pathR[::-1],lambda u: w_fold(1-np.asarray(u)),fill_neg=fill,fill_pos=fill,mask=msk); out=o
    # gap: background on the right-hand (+) side
    bgimg=np.broadcast_to(BGc,(H,W,3))
    o,tG=render(out,pathG,w_gap,band=b_gap,band_side=-1,band_cols=band_cols,fill_neg=fill,fill_pos=bgimg,mask=msk); out=o
    # 4. join with the existing thigh lines at the bottom (rows 1338..1347 crossfade)
    wj=np.clip((1347-yy)/9.0,0,1)[...,None]*((yy>=1338)&(xx>780)&(xx<880))[...,None]
    out=out*(1-wj)+img*wj*0+out*wj   # rendering already matches the old line there (same centre/width)
    return out
B2=process(B,False)
C2=process(C,True)
S(B2,D+'/stages2/B_t02.png'); S(C2,D+'/stages2/C_t02.png')
print('done')
