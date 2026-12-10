# s11 (bare only): shoulder tops / nape.
# - The hair locks above the shoulder line are the same objects as in the clothed image: take the clothed (crisper) pixels.
# - One clean shoulder line on the clothed line's path (no doubled grey-blue second line).
# - Under it: pale untanned skin (the collar covered it), with the thin rim band tapering out toward the hair.
# - The hair-edge outline next to the nape runs unbroken past the shoulder line.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s10')
B2=B.copy()
yy,xx=np.mgrid[0:H,0:W]
SIDES={
 'L':dict(line=[(660,446.0),(666,445.5),(671,444.8),(676,443.6),(681,442.7),(686,442.0),(691,441.2),(696,440.4),(701,439.5),(706,438.5),(710,437.6),(714,436.8)],
          lw=[3.0,3.0,3.0,3.0,3.0,2.9,2.9,2.8,2.7,2.6,2.5,2.4],
          above=(674,390,718,447), below=(664,436,713,462), band_full=676, band_zero=704, band_ref=(662,666),
          hair=[(715.6,428),(714.9,434),(714.3,440),(713.8,446),(713.5,452),(713.4,458),(713.1,464),(712.6,470),(711.6,477),(710.3,483),(709.4,488)],
          hw=[2.4,2.4,2.4,2.3,2.2,2.0,1.9,1.8,1.7,1.6,1.5]),
 'R':dict(line=[(971.0,436.8),(975,437.8),(980,439.4),(985,440.9),(990,442.0),(995,443.3),(1000,444.6),(1005,445.8),(1010,447.0),(1014,447.9),(1018,448.8),(1022,449.9),(1026,451.6),(1030,453.3)],
          lw=[2.4,2.5,2.6,2.7,2.8,2.9,2.9,3.0,3.0,3.0,3.0,3.0,3.0,3.0],
          above=(964,390,1008,449), below=(972,436,1022,464), band_full=1010, band_zero=979, band_ref=(1024,1028),
          hair=[(969.4,428),(970.0,434),(970.8,440),(971.4,446),(971.6,452),(971.5,458),(971.7,463),(972.4,468),(973.3,473),(974.1,478),(975.0,483),(976.0,487)],
          hw=[2.4,2.4,2.4,2.3,2.2,2.1,2.0,1.9,1.8,1.7,1.6,1.5]),
}
for k,s in SIDES.items():
    P=np.array(catmull(s['line'],10)); o=np.argsort(P[:,0]); P=P[o]
    ly=np.interp(np.arange(W),P[:,0],P[:,1])          # line centre y per column
    LY=ly[None,:].repeat(H,0)
    ax0,ay0,ax1,ay1=s['above']
    # above the line: clothed pixels (hair locks, lock outline, rim)
    am=box(ax0,ay0,ax1,ay1)&(yy<LY-1.0)
    B2[am]=C[am]
    # below the line: pale skin from the clean pale area underneath
    bx0,by0,bx1,by1=s['below']
    l=lum(B)
    cleanpale=(l>196)&((B[...,0]-B[...,2])>45)&~isband(B)&(B[...,2]<B[...,0]-40)
    bm=box(bx0,by0,bx1,by1)&(yy>LY+1.0)&~cleanpale
    src=box(bx0-6,by1-2,bx1+2,by1+10)&(l>185)&((B[...,0]-B[...,2])>40)&~isband(B)
    f,w=smooth_field(B,src,6.0)
    # vertical extrapolation: use the column-wise mean of the source rows where the field is weak
    colmean=np.zeros((W,3),np.float32)
    for x in range(bx0,bx1):
        ys=np.where(src[:,x])[0]
        colmean[x]=B[ys,x].mean(0) if len(ys) else np.array([240,195,172],np.float32)
    fill=np.where((w>0.05)[...,None],f,colmean[None,:,:].repeat(H,0))
    bm2=dil(bm,3)&box(bx0,by0,bx1,by1+3)&(yy>LY+1.0)
    a=np.maximum(np.clip(feather(bm2,1.2)*1.6-0.3,0,1),bm.astype(np.float32))*(bm2|bm)
    B2[:]=B2*(1-a[...,None])+fill*a[...,None]
    # rim band under the line, tapering out toward the hair
    r0,r1=s['band_ref']
    prof=[]
    for d in range(0,10):
        cols=[B[int(round(ly[x]+1.6+d)),x] for x in range(r0,r1)]
        prof.append(np.mean(cols,0))
    prof=np.array(prof)
    isb=[(p[2]>p[0]-5) for p in prof]
    nb=max(1,sum(isb)); prof=prof[:nb]
    bf,bz=s['band_full'],s['band_zero']
    xa=bx0 if bf<bz else min(bf,bz)-1
    xb=max(bf,bz)+1 if bf<bz else bx1
    for x in range(xa,xb):
        t=np.clip((x-bz)/(bf-bz),0,1)
        wdt=nb*t
        if wdt<0.2: continue
        e=ly[x]+1.5
        for y in range(int(e)-1,int(e+wdt)+3):
            dd=(y+0.5)-e
            if dd<-0.5: continue
            cov=np.clip(wdt-dd+0.5,0,1)*np.clip(dd+1.0,0,1)
            if cov<=0: continue
            col=prof[min(int(max(dd,0)/max(wdt,1e-3)*nb),nb-1)]
            B2[y,x]=B2[y,x]*(1-cov)+col*cov
    cov=stroke_cov(s['line'],s['lw'],n=10); paint(B2,cov,INK)
# hair edge over the shoulders: the same hair as the clothed image (its edge line is smooth there),
# so take the clothed hair side + line along a smooth fit of the clothed line, and redraw the line for clean AA.
def trace(img,x0,ys,thr=120):
    out=[]; xc=x0
    for y in ys:
        a=ink_centre(img,y,xc,4,thr=thr)
        if a and a[1]<=4: xc=a[0]; out.append((y,xc))
    return out
HE={'L':dict(x0=714.5,rows=(436,602),use=lambda y:(y<=445 or 462<=y<=600),copy=(446,600),side=+1,end=(600,614)),
    'R':dict(x0=970.8,rows=(436,622),use=lambda y:(y<=446 or 462<=y<=596 or y>=618),copy=(446,618),side=-1,end=None)}
for k,h in HE.items():
    pts=[(y,x) for (y,x) in trace(C,h['x0'],range(*h['rows'])) if h['use'](y)]
    Y=np.array([p[0] for p in pts],float); X=np.array([p[1] for p in pts],float)
    cf=np.polyfit(Y,X,3); fx=lambda y: np.polyval(cf,y)
    res=np.abs(fx(Y)-X); print(k,'fit max resid %.2f'%res.max())
    y0,y1=h['copy']
    for y in range(y0,y1+1):
        cx=fx(y)
        if h['side']>0: xa,xb=int(np.floor(cx-0.6)),int(cx+26)
        else: xa,xb=int(cx-26),int(np.ceil(cx+0.6))
        B2[y,xa:xb+1]=C[y,xa:xb+1]
    ys=list(range(428,y1+1,6))
    if ys[-1]!=y1: ys.append(y1)
    path=[(fx(y),y) for y in ys]
    if h['end']:   # blend into the existing line below (where both images agree)
        ea,eb=h['end']; tail=trace(B,fx(ea),range(ea+4,eb+1,4),thr=150)
        path+= [(x,y) for (y,x) in tail]
    wd=[2.6]*len(path)
    cov=stroke_cov(path,wd,n=10); paint(B2,cov,INK)
stage_save('s11',C,B2)
print('done')
