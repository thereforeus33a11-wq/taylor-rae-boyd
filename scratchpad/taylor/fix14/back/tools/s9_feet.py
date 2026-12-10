# s9: bare feet = clothed foot with the flip-flop removed (DECISIONS E).
# Silhouette follows the clothed foot/strap outer edge and toes, sole contour on the clothed footbed line.
# Strap pixels inside the foot become a crisp pale Y-strap mark; toes stay tan; one tapered outline.
import sys, json; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s8')
B2=B.copy()
c=C.astype(np.float32); l=lum(c)
plumM=((c[...,0]-c[...,1])>=12)&((c[...,2]-c[...,1])>=4)&(l<130)

FEET={
 'L':dict(box=(585,2286,770,2440),
   keep=[],
   heel=([(721.8,2342),(723.4,2349),(724.8,2356),(725.9,2363),(726.6,2370),(727.0,2376),(727.2,2381),(727.4,2385.5)],[0.5,1.3,1.9,2.3,2.6,2.8,3.0,3.4]),
   heelzone=(714,2316,735,2390),
   oldline=[(638,2308,653,2332),(717,2308,733,2332)],
   wings=[(596,2316,653,2400),(727,2318,756,2400)],
   straps=[([(641,2318),(637.6,2324),(634.4,2330),(631.6,2335),(629,2340),(626.6,2345),(624.4,2350),(622.6,2355),(621.4,2360),(621,2366),(621.6,2372),(622.8,2378),(624,2384)],9.6),
           ([(729.4,2318),(730.6,2323),(732,2328),(733.6,2333),(735,2338),(736.4,2343),(737.2,2348),(737.4,2354),(737,2360),(736.2,2366),(735,2372),(733.8,2378),(733,2384)],8.4)],
   pts=[(643.2,2296),(644.3,2300),(645.4,2305),(645.7,2309),(645.0,2313),(643.6,2316.6),(641.6,2319.6),(639.0,2322.4),
        (636.3,2325.2),(633.6,2328.0),(631.0,2330.8),(628.2,2333.6),(625.0,2336.2),(622.0,2338.8),(619.6,2341.4),
        (617.4,2344.0),(614.8,2346.6),(611.6,2348.8),(608.6,2351.0),(606.2,2353.6),(604.6,2356.6),(603.6,2360),
        (603.4,2364),(604.2,2367.6),(605.8,2370.6),(608.4,2373.2),(612,2375.2),(616.6,2376.4),(622,2377.3),
        (627.6,2378.4),(632.6,2380.4),(637,2383.2),(641,2386.6),(644.6,2390.4),(648.2,2394.0),(652.4,2397.4),
        (657.6,2400.2),(664,2402.4),(672,2403.9),(681,2404.6),(690,2404.7),(699,2404.3),(706.4,2403.0),
        (712.6,2400.8),(717.6,2397.8),(722.4,2394.2),(724.6,2391.2),(726.2,2388.2),(727.4,2385.2),(729.6,2381),
        (733.6,2377.6),(738.4,2375.2),(742.4,2372.8),(745.4,2369.8),(747.4,2366.2),(748.4,2362),(748.4,2357.4),
        (747.8,2353),(746.8,2348.8),(745.0,2344.8),(742.8,2341),(740.4,2337.4),(738,2333.8),(735.6,2330.2),
        (733.2,2326.6),(730.8,2323.0),(728.6,2319.6),(727.2,2316.2),(726.6,2312),(726.1,2306),(726.2,2300),(726.8,2296)]),
 'R':dict(box=(885,2286,1070,2440),
   keep=[],
   heel=([(927.0,2342),(925.8,2349),(924.9,2356),(924.4,2363),(924.1,2370),(924.0,2376),(924.1,2381),(924.4,2386.5)],[0.5,1.3,1.9,2.3,2.6,2.8,3.0,3.4]),
   heelzone=(916,2316,942,2392),
   oldline=[(918,2308,932,2332),(998,2308,1014,2332)],
   wings=[(895,2316,923,2400),(929,2318,946,2360),(1000,2316,1060,2400)],
   straps=[([(924.5,2318),(922.5,2324),(920.5,2329),(918.6,2335),(917.2,2341),(916,2347),(915.6,2353),(915.8,2359),(916.4,2365),(917.6,2371),(919,2377),(920,2383)],8.6),
           ([(1013,2320),(1016.5,2326),(1019.6,2332),(1022.6,2337),(1025,2342),(1027.2,2347),(1028.8,2352),(1029.8,2358),(1030.4,2364),(1030.2,2370),(1029.4,2376),(1028.6,2383)],9.4)],
   pts=[(926.9,2296),(926.9,2300),(926.9,2305),(926.3,2311),(925.8,2315.5),(924.4,2318.8),(922.2,2321.8),(920,2324.8),
        (918,2327.8),(915.8,2330.8),(913.2,2333.8),(910.4,2337),(907.6,2340.4),(905.2,2343.8),(903.4,2347.5),
        (902.4,2351.5),(902.2,2356),(902.6,2360.5),(903.6,2365),(905.8,2369),(909.2,2372.2),(913.6,2374.6),
        (918,2377.6),(921.6,2381.6),(924.4,2386.2),(926.6,2389.6),(928.6,2392.6),(931,2395.6),(934.4,2398.6),
        (939.6,2401.2),(947,2403.2),(957,2404.4),(968,2404.7),(979,2404.3),(988.6,2402.9),(996,2400.4),
        (1001.2,2397.6),(1004.4,2394.8),(1006.8,2392),(1009.0,2389),(1011.3,2386.2),(1014.3,2383.6),(1018,2381.6),
        (1023,2379.8),(1029,2378.6),(1034,2377.6),(1038.6,2376.2),(1042.2,2373.8),(1044.8,2370.6),(1046.4,2366.8),
        (1046.8,2362.8),(1046.2,2358.8),(1044.8,2355),(1042.6,2351.5),(1039.8,2348),(1036.6,2344.6),(1033.5,2341),
        (1030.3,2337.5),(1026.6,2334.6),(1023.4,2332),(1020.4,2329.4),(1017.4,2326.6),(1014.4,2323.8),(1011.4,2321),
        (1008.8,2318),(1006.8,2314.4),(1005.6,2310),(1005.6,2305),(1006.8,2300),(1008.0,2296)]),
}
TAN_LIT=np.array([228,163,138.]); TAN_SH=np.array([183,115,92.])
PALE_LIT=np.array([243,207,180.]); PALE_SH=np.array([216,168,139.])
yy,xx=np.mgrid[0:H,0:W]
info={}
for k,f in FEET.items():
    x0,y0,x1,y1=f['box']; pts=f['pts']
    path=catmull(pts,10)
    # supersampled polygon coverage (path closed by the straight top segment through the leg)
    SS=4
    poly4=np.round(path*SS).astype(np.int32)
    m4=np.zeros((H*SS//1,W*SS//1),np.uint8) if False else None
    sub=np.zeros(((y1-y0)*SS,(x1-x0)*SS),np.uint8)
    pp=(path-np.array([x0,y0]))*SS
    cv2.fillPoly(sub,[np.round(pp).astype(np.int32)],1)
    cov_in=cv2.resize(sub.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    inside=np.zeros((H,W),np.float32); inside[y0:y1,x0:x1]=cov_in
    ins=inside>0.5
    work=box(x0,2290,x1,y1)
    # strap pixels inside the foot (below the ankle)
    strap=plumM&ins&(yy>2318)&work
    Z=dil(strap,3)&ins
    grey=(sat(c)<26)&(l<190)&(l>40)
    bandM=isband(c)|((c[...,2]>c[...,0]-25)&(l>150))
    keep=np.zeros((H,W),bool)
    for kb in f['keep']: keep|=box(*kb)&(l<160)
    below=work&(yy>2318)
    oldline=np.zeros((H,W),bool)
    for ob in f['oldline']: oldline|=box(*ob)
    bad=ins&below&(Z|plumM|(l<70)|grey|bandM)
    bad|=ins&oldline&(l<150)
    hz=box(*f['heelzone'])&ins&(yy>2312)
    bad|=hz&(((c[...,0]-c[...,2])<62)&(l>135))
    bad|=hz&(yy>2330)&(l<120)
    bad&=~keep
    # band taper on the ankle just above the flare
    taper=ins&work&(yy>2306)&(yy<=2318)&bandM&~bad
    src=c.copy()
    good=ins&work&~bad&~taper&~isbg(c,8)&~keep
    sf,sw=smooth_field(src,good,3.0)
    sf2,sw2=smooth_field(src,good,7.0)
    fill=np.where((sw>0.08)[...,None],sf,sf2)
    filled=src.copy(); filled[bad]=fill[bad]
    tw=np.clip((yy-2306)/12.0,0,1)[...,None]
    filled[taper]=(src*(1-tw)+fill*tw)[taper]
    # remove thin streaks in the foot wings with a 5x5 median (cel edges survive, 1-2px lines do not)
    wing=np.zeros((H,W),bool)
    for wb in f['wings']: wing|=box(*wb)
    wing|=box(*f['heelzone'])&(yy>2318)
    wing&=ins&~keep
    u8=np.clip(filled+0.5,0,255).astype(np.uint8)
    med=cv2.medianBlur(cv2.medianBlur(u8,5),3).astype(np.float32)
    filled[wing]=med[wing]
    # grey/blue specks left from the old rim band below the ankle flare
    fl=lum(filled); cool=((sat(filled)<30)|(filled[...,2]>filled[...,0]-25))&(fl>60)
    spk=cool&ins&work&(yy>2316)
    filled[spk]=med[spk]
    # strap marks: smooth band along each strap centreline, pale skin lit at the instep, shading toward the sole
    markA=np.zeros((H,W),np.float32); pale=np.zeros((H,W,3),np.float32)
    for (cl,wdt) in f['straps']:
        cv=stroke_cov(cl,[wdt]*len(cl),n=10)
        ys0=min(p[1] for p in cl); ys1=max(p[1] for p in cl)
        t=np.clip((yy-ys0)/max(ys1-ys0,1),0,1)[...,None]
        col=PALE_LIT[None,None]*(1-t)+np.array([224,180,150.])[None,None]*t
        sel=cv>markA
        pale[sel]=col[sel]; markA=np.maximum(markA,cv)
    markA*=inside
    out=filled*(1-markA[...,None])+pale*markA[...,None]
    # outside the foot -> background (below the ankle), keep untouched leg above
    outside=(~ins)&work&(yy>2312)
    out[outside]=BG
    hp,hw=f['heel']
    hc=stroke_cov(hp,hw,n=10)*inside
    paint(out,hc,INK)
    # outline: one tapered stroke along the path
    n=len(pts); wd=[]
    for i,(px,py) in enumerate(pts):
        if py<2306: wd.append(3.0)
        elif py>2398: wd.append(4.3)
        else: wd.append(3.7)
    cov=stroke_cov(pts,wd,n=10)
    cov*=(yy>=2300)
    paint(out,cov,INK)
    B2[work]=out[work]
    info[k]=dict(strap_px=int(strap.sum()),bad=int(bad.sum()))
    np.save(f'{ST}/foot_ins_{k}.npy',ins)
    np.save(f'{ST}/foot_mark_{k}.npy',markA>0.5)
print(info)
stage_save('s9',C,B2)
