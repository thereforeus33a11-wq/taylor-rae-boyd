import cv2,sys; sys.path.insert(0,'.')
from common14 import *
C,B=stage_load('s7')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
bgm=np.abs(B-BG).max(2)<10
near_out=dil(bgm,5)
l=lum(B)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
bh=cv2.morphologyEx(l.astype(np.float32),cv2.MORPH_CLOSE,k)-l
LINEC=(78,36,26)
H_={'L':dict(thumb=[(374.5,1152.2),(382,1150.3),(394,1150.6),(406,1151.2),(418,1151.2),(430,1149.2),(442,1142.3),(454,1131.4),(461,1122.5)],
             wth=[2.7,2.7,2.7,2.7,2.6,2.5,2.2,1.5,0.4],x0=352,x1=506,xtop_far=1104,yb=1191,
             webs=[[(377.2,1183.5),(375.6,1186),(373,1188),(370.2,1192),(368.6,1198),(366.9,1204)],
                   [(403.0,1183.5),(401.6,1186),(399.4,1188),(397.3,1192),(395.0,1198),(393.7,1204)],
                   [(422.8,1183.5),(422.6,1186),(422.3,1188),(420.5,1192),(418.0,1198),(412.8,1204)]]),
    'R':dict(thumb=[(1205.5,1124.5),(1208,1129.2),(1214,1136.6),(1220,1142.6),(1226,1147.8),(1232,1152.2),(1238,1156.4),(1244,1159.9),(1250,1162.1),(1256,1163.9),(1262,1165.3),(1268,1166.9),(1273,1168.4)],
             wth=[0.4,1.6,2.3,2.6,2.7,2.7,2.7,2.7,2.7,2.7,2.7,2.7,2.7],x0=1168,x1=1280,xtop_far=1116,yb=1205,
             webs=[[(1218.0,1199.5),(1218.6,1202),(1220.2,1206),(1220.4,1210)],
                   [(1238.0,1201.5),(1238.6,1204),(1239.2,1206),(1240.5,1210),(1241.6,1214)],
                   [(1257.8,1199.5),(1258.9,1202),(1260.3,1206),(1261.7,1210),(1263.0,1214)]])}
B2=B.copy()
for k_,h in H_.items():
    tp=np.array(catmull(h['thumb'],10)); o=np.argsort(tp[:,0]); tp=tp[o]
    ty=np.interp(xx[0],tp[:,0],tp[:,1],left=np.nan,right=np.nan)
    top=np.where(np.isnan(ty),h['xtop_far'],ty+3.2)
    reg=(yy>top[None,:])&(yy<h['yb'])&(xx>=h['x0'])&(xx<=h['x1'])&~near_out&~bgm
    linesm=(bh>8)&dil(reg,2)
    src=dil(reg,6)&~dil(linesm,1)&(lum(B)>150)&~near_out&(yy<h['yb']+2)&(yy>top[None,:]+1)
    f,w=smooth_field(B,src,4.0)
    ok=reg&(w>0.02)
    wgt=np.clip(feather(ok,1.2)*1.6,0,1)*(dil(ok,2)&(w>0.02))
    wgt=np.maximum(wgt,ok.astype(np.float32)*(1-0.0))
    # core pixels fully replaced; a 2px rim blends so no hard seam remains
    rim=dil(ok,2)&~ok&(w>0.02)&~near_out&~bgm&(lum(B)>120)
    B2[ok]=f[ok]
    wr=np.clip(1-cv2.distanceTransform((~ok).astype(np.uint8),cv2.DIST_L2,3)/3.0,0,1)
    B2[rim]=(B[rim]*(1-wr[rim,None])+f[rim]*wr[rim,None])
    print(k_,'repaint',ok.sum(),'unfilled',(reg&~ok).sum())
    # leftover crease specks just outside the repainted core
    l2=lum(B2); bh2=cv2.morphologyEx(l2.astype(np.float32),cv2.MORPH_CLOSE,k)-l2
    spk=dil(ok,4)&~near_out&~bgm&(bh2>9)&(yy>top[None,:]+1.5)&(yy<h['yb']+1)
    if spk.any():
        spk=dil(spk,1)&~near_out&~bgm
        B2=neighbor_fill(B2,spk,r=2,excl=spk|(lum(B2)<120)|bgm)
    print(k_,'specks',spk.sum())
    # strokes: thumb line + tapered web starts
    paint(B2,stroke_cov(h['thumb'],h['wth']),LINEC)
    for wpts in h['webs']:
        wd=[0.3,0.9,1.4,1.8,2.0,2.1][:len(wpts)]
        paint(B2,stroke_cov(wpts,wd),LINEC)
stage_save('s8',C,B2)
