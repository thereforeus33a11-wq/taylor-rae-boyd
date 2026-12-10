# s9a: bare feet = clothed feet with the flip-flops removed (DECISIONS E). Built from the CLOTHED pixels:
# same silhouette, toes, heel and ankle. The foot's own sole outline (drawn on the footbed in the clothed image)
# becomes the silhouette with background below it; the straps become skin carrying the pale Y-strap tan mark;
# the dorsal contours hidden under the straps (near instep -> big toe, far instep -> far big toe) are drawn in;
# the far foot's toe-pad line becomes its silhouette with background below (the far sole is gone).
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
C=load('w/s8c_C.png'); B=load('w/s8c_B.png')
X0,Y0,X1,Y1=676,2196,1046,2416
BG=np.array(BGC,np.float32)
L=lum(C); S=sat(C); r,g,b=C[...,0],C[...,1],C[...,2]
reg=np.zeros((H,W),bool); reg[Y0:Y1,X0:X1]=True
plum=(r-g>28)&(b-g>8)&(L<140)&reg
dark=(L<80)&reg
fp=(plum|dark).astype(np.uint8)
core=cv2.morphologyEx(fp,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(6,6)))
n,lab=cv2.connectedComponents(core)
keep=[i for i in range(1,n) if plum[lab==i].mean()>0.25]
FF=np.isin(lab,keep)
skinlike=(r>150)&(r-g>25)
FF=cv2.dilate(FF.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&(fp.astype(bool)|((L<175)&~skinlike))&reg

def f_interp(pts):
    p=np.array(pts,float); return lambda x: np.interp(x,p[:,0],p[:,1])
# ---------------- geometry (centres of lines, from measurements on the clothed image) ----------------
# near sole: the foot's own sole outline (first skin row above the footbed + 2), strap anchor columns interpolated
yfb={}
skin=(r>140)&(r-g>25)&(L>120)&~FF
for x in range(700,1003):
    y=2414
    while y>2280 and not skin[y,x]: y-=1
    yfb[x]=y
xs=np.arange(700,1003); yv=np.array([yfb[x] for x in xs],float)
bad=(xs>=813)&(xs<=850)
yv[bad]=np.interp(xs[bad],xs[~bad],yv[~bad])
ys_sm=np.where(xs<850,_g1d(yv,4.0),_g1d(yv,1.2))+2.0
sole=[(699.6,2306),(699.6,2318),(699.5,2330),(700.0,2338),(701.2,2344),(703.2,2349),(706.2,2353.2),(710.0,2356.6),(715.0,2359.8),(721,2362.4),(728,2364.2)]
for x in range(736,996,4): sole.append((float(x),float(ys_sm[x-700])))
sole+= [(996,ys_sm[296]),(999.2,2353.0),(1001.3,2349.5)]
near_bot=f_interp([(p[0],p[1]) for p in sole if p[0]>=704])
near_contour=[(850,2273),(855,2276.7),(860,2280.5),(865,2283.5),(870,2287.3),(875,2290.6),(880,2293.6),(885,2296.6),(890,2299.7),(895,2302.8),(900,2305.9),(905,2309.0),(910,2312.0),(915,2315.0),(920,2318.0),(925,2321.0)]
near_seg=[(915,2315.0),(920,2318.0),(925,2321.0),(933,2324.4),(941,2327.4),(949,2329.8),(957,2331.7),(965,2334.9),(972,2337.6)]
near_toe=[(972,2337.6),(978,2339.4),(985,2341),(992,2341.5),(998,2343),(1002,2347),(1004,2352)]
near_top=f_interp([(840,2200)]+near_contour+near_seg[3:]+near_toe[1:])
far_contour=[(900,2247.6),(904,2250.2),(908,2252.6),(912,2255.6),(916,2258.2),(920,2260.2),(924,2263.0),(928,2265.2),(932,2267.0),(936,2268.6)]
far_seg=[(928,2265.2),(932,2267.0),(936,2268.6),(945,2272.4),(955,2276.4),(965,2280.0),(974,2283.2),(982,2285.4),(990,2288.5)]
far_toe=[(990,2288.5),(998,2292.0),(1006,2294.3),(1010,2296.6)]
far_top=f_interp(far_contour+far_seg[3:]+far_toe[1:])
fb=[(903.5,2307.6),(912,2309.6),(920,2311.8),(928,2314.0)]
yff={}
for x in range(928,1013):
    y=2296
    while y<2340 and not FF[y,x]: y+=1
    yff[x]=y
fx=np.arange(928,1013); fy=_g1d(np.array([yff[x] for x in fx],float),1.0)+1.0
for x in range(932,1008,4): fb.append((float(x),float(fy[x-928])))
fb+=[(1008,2312.4),(1011.0,2308.5),(1012.8,2304.0)]
far_bot=f_interp(fb)

# ---------------- classify ----------------
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
nt=near_top(xx); nb=near_bot(xx); ft=far_top(xx); fbm=far_bot(xx)
near_in=reg&(xx>=700)&(xx<=1004)&(yy>nt+1.0)&(yy<nb-1.0)
far_in=reg&(xx>=884)&(xx<=1013)&(yy>ft+1.0)&(yy<fbm-0.5)&(yy<nt-1.5)
# light halo around the flip-flops (outside them) and the near leg's light band where it now faces background
halo=reg&~FF&(S<40)&(L>150)&~bgmask(C)&(cv2.dilate(FF.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool))
tobg=(FF|halo)&~near_in&~far_in
# everything below the near sole and in the far-sole gap is background
below=reg&(xx>=700)&(xx<=1002)&(yy>nb+1.6)
gap=reg&(xx>=905)&(xx<=1013)&(yy>fbm+1.6)&(yy<nt-1.6)
infront=reg&(xx>1004)&(yy>fbm+1.6)
tobg|=below|gap|infront
# the near leg's inner light band (x 905-925) faces the gap now -> no: it is INSIDE the near foot, keep it
Bn=C.copy()
# ---------------- strap marks ----------------
GR=C[...,1]/np.maximum(C[...,0],1)
pal=(GR>0.765).astype(np.float32)
Tq=np.where((GR>0.765)[...,None],(C-PB)/PA,C)
inkish=L<110
def fill_tq(M,valid):
    """tan-equivalent colour and paleness filled into M from valid neighbours (multi-scale normalised blur)"""
    M=M.astype(np.float32); V=(valid&(M<0.5)).astype(np.float32)
    out=np.zeros((H,W,3),np.float32); po=np.zeros((H,W),np.float32)
    for sg in [30,12,6,3]:
        num=cv2.GaussianBlur(Tq*V[...,None],(0,0),sg); den=cv2.GaussianBlur(V,(0,0),sg)
        v=num/np.maximum(den[...,None],1e-4); pv=cv2.GaussianBlur(pal*V,(0,0),sg)/np.maximum(den,1e-4)
        c=np.clip(den/0.15,0,1) if sg<30 else (den>1e-3).astype(np.float32)
        out=out*(1-c[...,None])+v*c[...,None]; po=po*(1-c)+pv*c
    return out,po
def band(top,bot,x0,x1,fade=2.0):
    t=f_interp(top)(xx); bt=f_interp(bot)(xx)
    cov=np.clip(yy-t+0.5,0,1)*np.clip(bt-yy+0.5,0,1)
    cov*=np.clip((xx-x0)/fade+0.5,0,1)*np.clip((x1-xx)/fade+0.5,0,1)
    return cov
# near strap band (one band from the sole anchor to the toe post), its bottom at the sole on the anchor
ntop=[(808,2369.5),(812,2367.2),(818,2363),(824,2358.8),(830,2354.4),(836,2350.4),(842,2346.8),(848,2343.4),(854,2340.2),(860,2337.2),(866,2334.4),(872,2331.9),(878,2329.7),(884,2327.9),(890,2326.4),(896,2325.2),(902,2324.2),(908,2323.6),(914,2323.4),(920,2323.6),(926,2324.2),(932,2325.4),(938,2327.2),(944,2329.4),(950,2331.6),(956,2333.8)]
nbot=[(840,2372),(848,2369.5),(854,2364.2),(860,2360.2),(866,2356.2),(872,2352.4),(878,2349.2),(884,2346.4),(890,2344.0),(896,2342.0),(902,2340.2),(908,2338.6),(914,2337.4),(920,2336.6),(926,2336.2),(932,2336.2),(938,2336.4),(944,2337.0),(950,2337.4),(956,2335.6)]
covn=band(ntop,nbot,807,957)*near_in
ftop=[(886,2298.4),(892,2294.5),(896,2291.6),(900,2289.4),(904,2287.6),(909,2285.4),(914,2283.4),(919,2281.6),(924,2280.2),(929,2279.2),(934,2278.4),(939,2277.8),(944,2277.4),(949,2277.2),(954,2277.6),(959,2278.8),(964,2280.6),(969,2282.6),(974,2285.0),(979,2287.6)]
fbot=[(886,2302.5),(892,2300.5),(896,2302.0),(900,2303.6),(904,2305.4),(909,2305.6),(914,2303.4),(919,2300.4),(924,2297.4),(929,2295.2),(934,2292.6),(939,2291.2),(944,2289.6),(949,2288.4),(954,2288.2),(959,2287.4),(964,2288.8),(969,2289.8),(974,2290.0),(979,2289.0)]
covf=band(ftop,fbot,880,979.5)*far_in
# zones to re-skin: strap footprint (+2 px), and strap-cast dark streaks between the band and the sole
k3=np.ones((5,5),np.uint8)
Zn=(cv2.dilate((FF&near_in).astype(np.uint8),k3).astype(bool)|(covn>0))&near_in
Zf=(cv2.dilate((FF&far_in).astype(np.uint8),k3).astype(bool)|(covf>0))&far_in
locmed=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),9).astype(np.float32)
streak=near_in&(xx>=840)&(xx<=890)&(yy>=2350)&(L<locmed-10)
Zn|=cv2.dilate(streak.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&near_in
# keep the toes' own lines (toe gaps) out of the re-skin zone
toelines=near_in&(xx>=925)&(yy>2338)&(L<120)
Zn&=~toelines
validn=near_in&~Zn&~inkish&skinlike&(yy>nt+6)
validf=far_in&~Zf&~inkish&(r-g>25)&(L>100)&(yy>ft+4)
Tn,pn=fill_tq(Zn,validn); Tf,pf_=fill_tq(Zf,validf)
def skin_of(T,p): return T*(1-p[...,None])+(T*PA+PB)*p[...,None]
Bn=C.copy()
for Z,T,p,cov in [(Zn,Tn,pn,covn),(Zf,Tf,pf_,covf)]:
    base=skin_of(T,p); mark=T*PA+PB
    newc=base*(1-cov[...,None])+mark*cov[...,None]
    zs=np.clip(cv2.GaussianBlur(Z.astype(np.float32),(0,0),0.6)*1.6,0,1)*(Z|(cov>0))
    Bn=Bn*(1-zs[...,None])+newc*zs[...,None]
dz=cv2.dilate((Zn|Zf).astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)&(near_in|far_in)&(lum(Bn)>110)
Bn,nsp=despeckle(Bn,dz,thr=9,maxarea=6,k=9); print('specks removed',nsp)
Bn[tobg]=BG
# heel: nothing but background behind/below the heel outline
heelbg=reg&(xx<697.2)&(yy>2296)
Bn[heelbg]=BG
np.save('w/s9a_marks.npy',np.stack([covn,covf]).astype(np.float16))

# ---------------- lines ----------------
def stroke(img,pts,w0,w1=None,fade0=0,fade1=0,wmid=None):
    c=np.asarray(catmull([tuple(p) for p in pts],n=16),np.float32); c=resample(c,0.25)
    t=np.linspace(0,1,len(c))
    wv=np.interp(t,[0,0.5,1],[w0,wmid if wmid else (w0+(w1 or w0))/2,w1 or w0])
    x0,x1=int(c[:,0].min()-5),int(c[:,0].max()+6); y0,y1=int(c[:,1].min()-5),int(c[:,1].max()+6)
    gy,gx=np.mgrid[y0:y1,x0:x1]; P=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float32)
    best=np.full(len(P),1e9,np.float32); bi=np.zeros(len(P),int)
    for s in range(0,len(c),300):
        d=((P[:,None,:]-c[None,s:s+300,:])**2).sum(-1); j=d.argmin(1); dj=d[np.arange(len(P)),j]
        m=dj<best; best[m]=dj[m]; bi[m]=j[m]+s
    dm=np.sqrt(best); ww=wv[bi]
    cov=np.clip(ww/2+0.5-dm,0,1)
    L4=len(c)/max(1,(len(c)*0.25))   # samples per px = 4
    if fade0: cov*=np.clip(bi/(fade0*4.0),0,1)
    if fade1: cov*=np.clip((len(c)-1-bi)/(fade1*4.0),0,1)
    cov=cov.reshape(y1-y0,x1-x0)
    img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-cov[...,None])+INK*cov[...,None]
    return img
# thin rim inside the sole (continues the heel's rim around the corner, tapering out toward the toes)
RIMC=np.median(C[2318:2340,701:704].reshape(-1,3),axis=0)
print('heel rim colour',RIMC)
for x in range(700,905):
    for y in range(2300,2380):
        pass
sole_np=np.array(sole)
cs=resample(np.asarray(catmull([tuple(p) for p in sole],n=16),np.float32),0.25)
gy,gx=np.mgrid[2330:2385,700:910]; P=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float32)
d=np.sqrt(((P[:,None,:]-cs[None,:,:])**2).sum(-1)); j=d.argmin(1); dm=d[np.arange(len(P)),j]
inside=(P[:,1]<near_bot(P[:,0])-0.5)|(P[:,0]<703)
rw=np.interp(P[:,0],[700,760,860,905],[2.6,2.6,1.2,0.0])
t=dm-1.5
k=np.clip(rw-t+0.5,0,1)*(t>-0.5)*inside*(P[:,1]>2336)
k=k.reshape(gy.shape)
sub=Bn[2330:2385,700:910]; Bn[2330:2385,700:910]=sub*(1-k[...,None])+RIMC*k[...,None]
# near leg/instep contour where the far strap had merged with it (x 875-925): rim band then the line
rimN=np.array([212,205,210],np.float32)
cN=resample(np.asarray(catmull([tuple(p) for p in near_contour[4:]+near_seg[3:]],n=16),np.float32),0.25)
gy,gx=np.mgrid[2280:2345,870:975]; P=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float32)
d=np.sqrt(((P[:,None,:]-cN[None,:,:])**2).sum(-1)); j=d.argmin(1); dm=d[np.arange(len(P)),j]
below_=P[:,1]>near_top(P[:,0])
rwN=np.interp(P[:,0],[870,880,925,950],[0,5.5,5.5,0])
t=dm-1.4
kN=np.clip(rwN-t+0.5,0,1)*(t>-0.6)*below_*np.clip((P[:,0]-874)/4,0,1)
kN=kN.reshape(gy.shape); sub=Bn[2280:2345,870:975]; Bn[2280:2345,870:975]=sub*(1-kN[...,None])+rimN*kN[...,None]
Bn=stroke(Bn,near_contour[4:]+near_seg[3:],2.9,2.5,fade0=3,fade1=4)
Bn=stroke(Bn,sole,2.7,3.0,fade0=0,fade1=3,wmid=3.0)
rimF=np.median(C[2250:2262,896:905].reshape(-1,3)[lum(C[2250:2262,896:905].reshape(-1,3))>170],axis=0)
cF=resample(np.asarray(catmull([tuple(p) for p in far_seg],n=16),np.float32),0.25)
gy,gx=np.mgrid[2255:2300,920:995]; P=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float32)
d=np.sqrt(((P[:,None,:]-cF[None,:,:])**2).sum(-1)); j=d.argmin(1); dm=d[np.arange(len(P)),j]
belowF=P[:,1]>far_top(P[:,0])
rwF=np.interp(P[:,0],[920,936,960],[4.0,4.0,0])
t=dm-1.3
kF=np.clip(rwF-t+0.5,0,1)*(t>-0.6)*belowF*(P[:,0]>=934)
kF=kF.reshape(gy.shape); sub=Bn[2255:2300,920:995]; Bn[2255:2300,920:995]=sub*(1-kF[...,None])+rimF*kF[...,None]
print('far rim colour',rimF)
Bn=stroke(Bn,far_seg,2.6,2.3,fade0=4,fade1=4)
Bn=stroke(Bn,fb,2.5,2.4,fade0=0,fade1=3)
out=B.copy(); out[Y0:Y1,X0:X1]=Bn[Y0:Y1,X0:X1]
# seam guard: rows 2196-2200 blend from the old bare (identical above)
for i,y in enumerate(range(2196,2202)):
    a=(i+1)/7.0; out[y,X0:X1]=a*Bn[y,X0:X1]+(1-a)*B[y,X0:X1]
save(out,'w/s9a_B.png'); save(C,'w/s9a_C.png')
print('near mark px',(covn>0.5).sum(),'far mark px',(covf>0.5).sum(),'to bg',tobg.sum())
