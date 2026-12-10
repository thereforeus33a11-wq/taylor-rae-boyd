"""profile pubic tuft (bare) + clothed fringe above the waistband; thigh rim cap taper; clothed belly/V-line from bare."""
from common import *
from contour import dense
from tools15 import *
from scipy.spatial import cKDTree
b=load('w/m8c_b.png'); c=load('w/m7_c.png')
g=np.load('w/mons_geo.npy',allow_pickle=True).item(); MONS=g['MONS']; FOLD=g['FOLD']
ys_m=np.array([p[1] for p in MONS]); xs_m=np.array([p[0] for p in MONS]); xm=lambda y: np.interp(y,ys_m,xs_m)
ys_f=np.array([p[1] for p in FOLD]); xs_f=np.array([p[0] for p in FOLD]); xf=lambda y: np.interp(y,ys_f,xs_f)
# ---------- thigh rim cap below the crotch: fade the bright start of the rim band ----------
L=lum(b); R,G,B=b[...,0],b[...,1],b[...,2]
din=xx-695.0
wid=np.interp(yy,[1179,1208],[0.8,5.5])
E=box(695,1177,708,1208)&(din>wid-0.5)&((R-G)<49)
V=box(690,1170,716,1216)&~E&((R-G)<49)&(L>150)&(B<G-14)
fillc=harmonic_fill(b,E,V,iters=800)
k=np.clip(din-wid+0.5,0,1)*E
b=b*(1-k[...,None])+fillc*k[...,None]
# ---------- clothed: skin/contour/V-line above the waistband taken from the bare ----------
wx=np.array([672,678,681,684,687,690,693,696,699,702,711,714,717,720,723,726,729,732,735,738,741,746],float)
wy=np.array([1069.5,1065,1062,1060,1058,1055,1052,1049,1047,1044,1036,1033,1031,1029,1026,1024,1022,1020,1018,1016,1014,1011],float)
ytop=lambda x: np.interp(x,wx,wy)
YT=ytop(xx)
reg=box(655,985,746,1075)
above=reg&(yy<YT-1.0)
c2=c.copy(); c2[above]=b[above]
# the AA row just above the waistband's top ink: re-mix the clothed ink coverage over the bare skin
row=reg&(yy>=YT-1.0)&(yy<YT)
Lc=lum(c); Lb=lum(b)
a=np.clip((Lb-Lc)/np.maximum(Lb-20,1),0,1)
mix=b*(1-a[...,None])+np.array(INK,np.float32)*a[...,None]
c2[row]=mix[row]
save(c2,'w/m9a_c.png')
# ---------- tuft strands ----------
CORE=np.array([0xE4,0xD0,0xAA],np.float32); EDGE=np.array([0xC4,0xA8,0x86],np.float32)
rng=np.random.default_rng(14141)
def depth_max(y): return np.interp(y,[1020,1045,1080,1120,1150,1166],[10,17,16,12,7,3])
S=[]
def strand(x0,y0,th,ln,w0,amp,k,ph,bend):
    t=np.linspace(0,1,max(int(ln*3),8))
    d=np.array([np.sin(th),np.cos(th)]); n=np.array([d[1],-d[0]])
    off=amp*np.sin(np.pi*k*t+ph)-amp*np.sin(ph)*(1-t)+bend*t*t
    P=np.array([x0,y0])[None]+t[:,None]*ln*d[None]+off[:,None]*n[None]
    return dict(P=P,t=t,w0=w0)
def ok_strand(s, past_max=3.5, ylim=1170):
    P=s['P']
    past=xm(P[:,1])-1.5-P[:,0]                 # >0 : beyond the outline's outer edge
    if past.max()>past_max: return False
    if P[:,1].max()>ylim: return False
    if (P[:,0]>xf(P[:,1])-2.5).any(): return False    # never across the groin fold
    return True
# (a) upper fringe: rooted in the upper pale band near the contour, tips up into the tan (flame top)
n=0; tries=0
while n<9 and tries<4000:
    tries+=1
    y0=rng.uniform(1040,1062); d0=rng.uniform(1.5,depth_max(y0)-1)
    th=np.pi+np.radians(rng.uniform(-28,22))      # pointing up, some leaning forward (+ = toward -x)
    s=strand(xm(y0)+d0,y0,th,rng.uniform(14,30),rng.uniform(1.0,1.3),rng.uniform(0.5,1.4),rng.uniform(0.8,1.8),rng.uniform(0,6.3),rng.uniform(-2,2))
    if s['P'][:,1].min()<1004: continue
    if ok_strand(s): S.append(s); n+=1
# (b) body: down and slightly forward over the mons, denser near the contour
n=0; tries=0
while n<28 and tries<8000:
    tries+=1
    y0=rng.uniform(1046,1150)
    dm=depth_max(y0); d0=1.4+(dm-1.4)*rng.uniform()**1.6
    th=np.radians(rng.uniform(-6,16)+np.interp(y0,[1046,1150],[0,6]))   # down, tips drifting forward (toward -x)
    th=-th
    ln=rng.uniform(13,22)*np.interp(y0,[1046,1150],[1.0,0.7])
    s=strand(xm(y0)+d0,y0,th,ln,rng.uniform(1.0,1.35),rng.uniform(0.5,1.3),rng.uniform(0.8,1.9),rng.uniform(0,6.3),rng.uniform(-1.6,1.6))
    if ok_strand(s): S.append(s); n+=1
# (c) silhouette breakers: rooted 1.5-3 px inside, tips 1.5-3.5 px past the outline
n=0; tries=0
while n<8 and tries<8000:
    tries+=1
    y0=rng.uniform(1048,1150)
    th=-np.radians(rng.uniform(14,30))
    s=strand(xm(y0)+rng.uniform(1.6,3.2),y0,th,rng.uniform(10,15),rng.uniform(0.85,1.1),rng.uniform(0.4,1.0),rng.uniform(0.8,1.5),rng.uniform(0,6.3),rng.uniform(-1,1))
    past=(xm(s['P'][:,1])-1.5-s['P'][:,0]).max()
    if past<1.5: continue
    if ok_strand(s): S.append(s); n+=1
print('strands',len(S))
np.save('w/tuft_strands.npy',np.array([np.concatenate([s['P'],np.full((len(s['P']),1),s['w0'])],1) for s in S],dtype=object),allow_pickle=True)
def render(img, clip=None, ink_alpha=None):
    out=img.copy()
    for s in S:
        P=s['P']; t=s['t']
        x0,x1=int(P[:,0].min()-3),int(P[:,0].max()+4); y0,y1=int(P[:,1].min()-3),int(P[:,1].max()+4)
        gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float64)
        Pd,tt=dense([tuple(p) for p in P],0.2)
        d,i=cKDTree(Pd).query(np.stack([gx.ravel(),gy.ravel()],1))
        tq=(tt[i]/tt[-1]).reshape(gy.shape); d=d.reshape(gy.shape)
        w=s['w0']*(1-tq)**0.7+0.3*tq
        root=np.clip(tq/0.12,0,1); root=root*root*(3-2*root)
        ce=np.clip((w+0.9)/2+0.5-d,0,1)*root*0.9
        cc=np.clip(w/2+0.5-d,0,1)*root
        if clip is not None: m=clip[y0:y1,x0:x1]; ce*=m; cc*=m
        sub=out[y0:y1,x0:x1]
        sub=sub*(1-ce[...,None])+EDGE*ce[...,None]
        sub=sub*(1-cc[...,None])+CORE*cc[...,None]
        out[y0:y1,x0:x1]=sub
    if ink_alpha is not None:     # the outline stays on top (strands pass behind it)
        out=out*(1-ink_alpha[...,None])+np.array(INK,np.float32)*ink_alpha[...,None]
    return out
# outline coverage of the mons contour (to keep the line unbroken)
Dm,Tm,_,_=poly_dist(MONS,(640,980,720,1200))
ink_a=np.clip(1.5+0.5-Dm,0,1)*((Tm>0.02)&(Tm<0.98))
b2=render(b,ink_alpha=ink_a*0.92)
save(b2,'w/m9_b.png')
# clothed: only what grows above the waistband top edge (soft clip at its outline), same strands
clipm=np.clip(YT-0.8-yy,0,1).astype(np.float32)
c3=render(c2,clip=clipm,ink_alpha=ink_a*0.92*(yy<YT-1.0))
save(c3,'w/m9_c.png')
