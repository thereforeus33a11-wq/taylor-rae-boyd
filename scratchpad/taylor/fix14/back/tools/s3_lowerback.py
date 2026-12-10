from common14 import *
C,B=stage_load('s2')
def ss(t): t=np.clip(t,0,1); return t*t*(3-2*t)
for img in (C,B):
    bx=box(712,815,726,833); sm=bx&(lum(img)<178)&~dil(lum(img)<80,1)
    sm=dil(sm,1)&bx&~dil(lum(img)<55,2); img[:]=neighbor_fill(img,sm,r=2,excl=lum(img)<55)
    t=trace_v(img,850,906,690,half=5)
    P=smooth_pts([(p[0],p[1]) for p in t],9)
    pts=[tuple(P[i]) for i in range(0,len(P),6)]
    wid=[2.6]+[3.5]*(len(pts)-2)+[2.8]
    paint(img,stroke_cov(pts,wid),INK,'darken')
    prof=band_profile(img,903,915,955,995,'left')
    e=line_edges(img,903,915,955,995,'left'); wref=band_extent(img,903,915,e,'left').mean()
    print('wref',wref)
    r=band_paint2(img,851,906,945,995,'left',lambda y: wref*ss((y-852)/44.0),prof,minerase=13)
    img[851:906,945:995]=r[851:906,945:995]
stage_save('s3',C,B)
