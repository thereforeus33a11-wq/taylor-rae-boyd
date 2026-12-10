# s7c: pubic tuft in profile (DECISIONS E, spec 7c/8b).
# Bare: fine wavy cream wisps (cores #E4D0AA, edges #C4A886) over the mons, a soft wedge that is deepest at the
# top and narrows down to just above the top of the cleft, densest at the front contour; several wisps run a
# little past the contour (1-4 px) against the background.
# Clothed: the v13 scratchy wisps and the cream specks over the waistband's front corner are removed (skin above
# the waistband taken from the bare, which shares it), then the SAME wisp layer is drawn clipped above the
# waistband's top outline, so only the few wisps rooted above the waistband show and none crosses its outline.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
B=load('w/s7b_B.png'); C=load('w/s7b_C.png')
LB0=lum(B)
CORE=np.array([0xE4,0xD0,0xAA],np.float32); EDGE=np.array([0xC4,0xA8,0x86],np.float32)
ct=np.array([[1016,995.0],[1020,994.5],[1032,992.6],[1044,990.4],[1056,988.6],[1068,986.3],[1080,985.0],[1092,983.6],
             [1104,982.7],[1116,981.9],[1128,980.4],[1140,978.6],[1152,976.5],[1164,974.0],[1176,971.6],[1188,971.0]])
cr=np.array([[1080,950],[1092,953],[1104,956],[1116,959],[1128,961],[1140,964],[1152,966],[1164,967.8],[1174,970.2]])
xct=lambda y: np.interp(y,ct[:,0],ct[:,1])
xcr=lambda y: np.interp(y,cr[:,0],cr[:,1],left=940)
# waistband top outline (clothed): sub-pixel upper edge, fitted over x 950-983
xs=np.array([950,953,956,962,965,968,971,974,977,980,983],float)
ye=np.array([1034,1037,1039,1045,1047,1050,1053,1055,1058,1061,1064],float)-0.5
pa,pb=np.polyfit(xs,ye,1)
yedge=lambda x: pa*x+pb
print('waistband edge slope %.3f'%pa)

# ---------- wisp layout ----------
rng=np.random.default_rng(7321)
def depth(y): return np.interp(y,[1046,1070,1110,1164],[10,16,12,4])
WS=[]
def add(y0,d0,ln,th,wb,amp,k,ph,bend,al):
    WS.append(dict(y0=y0,d0=d0,ln=ln,th=th,wb=wb,amp=amp,k=k,ph=ph,bend=bend,al=al))
def rnd_common():
    return dict(wb=rng.uniform(1.05,1.35),amp=rng.uniform(0.6,1.4),k=rng.uniform(0.9,1.7),ph=rng.uniform(0,6.28),
                bend=rng.uniform(-1.6,1.6),al=rng.uniform(0.82,1.0))
# (a) hairline wisps near the contour above the waistband (they are also the clothed fringe)
for y0,d0 in [(1047,3.0),(1049,7.5),(1051,11.5),(1053,4.5),(1055,8.5),(1057,2.5),(1052,14.0)]:
    add(y0+rng.uniform(-0.6,0.6),d0+rng.uniform(-0.5,0.5),rng.uniform(12,16),np.radians(rng.uniform(-8,12)),**rnd_common())
# (b) body of the tuft: a soft wedge, deepest at the top, densest at the contour
n=0
while n<34:
    y0=rng.uniform(1056,1158)
    if rng.uniform()>depth(y0)/16: continue
    d0=1.8+depth(y0)*rng.uniform()**1.5
    if y0>=1084 and xct(y0)-d0<xcr(y0)+3.5: continue
    th=np.radians(rng.uniform(-12,10)+np.interp(y0,[1056,1160],[2,-8]))
    ln=rng.uniform(11,18)*np.interp(y0,[1056,1160],[1.0,0.65])
    add(y0,d0,ln,th,**rnd_common()); n+=1
# (c) wisps that break the silhouette: rooted just inside the contour, tips 1.5-4 px past it
for y0 in np.linspace(1062,1150,9)+rng.uniform(-3,3,9):
    add(y0,rng.uniform(1.6,3.6),rng.uniform(10,14),np.radians(rng.uniform(16,30)),**rnd_common())

def wisp_curve(w):
    x0=xct(w['y0'])-w['d0']; t=np.linspace(0,1,int(w['ln']*4)+2)
    dirv=np.array([np.sin(w['th']),np.cos(w['th'])]); nrm=np.array([dirv[1],-dirv[0]])
    off=w['amp']*np.sin(np.pi*w['k']*t+w['ph'])-w['amp']*np.sin(w['ph'])*(1-t)+w['bend']*t*t
    pts=np.array([x0,w['y0']])[None]+t[:,None]*w['ln']*dirv[None]+off[:,None]*nrm[None]
    return pts,t
# tips at most 4 px past the contour line's outer edge, above the cleft top, never across the groin crease
for w in WS:
    for _ in range(40):
        pts,t=wisp_curve(w)
        past=pts[:,0]-(xct(pts[:,1])+1.6)
        lo=pts[:,0]-(xcr(pts[:,1])+1.5); lo[pts[:,1]<1084]=99
        ok=past.max()<=4.0 and pts[-1,1]<=1168 and lo.min()>=0
        if ok: break
        if past.max()>4.0: w['th']-=np.radians(2.0)
        if lo.min()<0: w['th']+=np.radians(2.0)
        if pts[-1,1]>1168: w['ln']*=0.9
print('wisps',len(WS))
cross=sum(1 for w in WS if (wisp_curve(w)[0][:,0]-(xct(wisp_curve(w)[0][:,1])+1.6)).max()>1.0)
print('wisps past the contour',cross)

def render(img, clipfn=None, Lref=None):
    out=img.copy()
    for w in WS:
        pts,t=wisp_curve(w)
        x0,x1=int(pts[:,0].min()-3),int(pts[:,0].max()+4); y0,y1=int(pts[:,1].min()-3),int(pts[:,1].max()+4)
        gy,gx=np.mgrid[y0:y1,x0:x1]; P=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float32)
        d=np.sqrt(((P[:,None,:]-pts[None,:,:])**2).sum(-1)); j=d.argmin(1); dm=d[np.arange(len(P)),j]
        tt=t[j]; wd=w['wb']*(1-tt)**0.75+0.28*tt
        fade=np.clip(tt/0.14,0,1); fade=fade*fade*(3-2*fade)         # roots grow out of the skin
        ce=np.clip((wd+0.9)/2+0.5-dm,0,1)*fade*0.80*w['al']
        cc=np.clip(wd/2+0.5-dm,0,1)*fade*w['al']
        ce=ce.reshape(y1-y0,x1-x0); cc=cc.reshape(y1-y0,x1-x0)
        if Lref is not None:   # over the black outline the strand is thinner in tone (line stays readable)
            k=np.where(Lref[y0:y1,x0:x1]<110,0.45,1.0); ce*=k; cc*=k
        if clipfn is not None:
            m=clipfn(gx,gy); ce*=m; cc*=m
        sub=out[y0:y1,x0:x1]
        sub=sub*(1-ce[...,None])+EDGE*ce[...,None]
        sub=sub*(1-cc[...,None])+CORE*cc[...,None]
        out[y0:y1,x0:x1]=sub
    return out

# ---------- bare ----------
B2=render(B,Lref=LB0)
save(B2,'w/s7c_B.png')

# ---------- clothed ----------
C2=C.copy()
yy,xx=np.mgrid[0:2496,0:1664]
sd=(yy-yedge(xx))/np.sqrt(1+pa*pa)          # signed distance to the waistband's top edge (+ = below/inside)
reg=(xx>=958)&(xx<=996)&(yy>=1015)&(yy<=1072)
# skin + contour above the waistband from the bare (identical there), AA re-mixed against the outline
covi=np.clip(sd+0.5,0,1)
above=reg&(sd<1.0)
mix=covi[...,None]*INK+(1-covi[...,None])*B
C2[above]=mix[above]
# the corner (x>=985) where the waistband meets the contour: keep clothed ink if it is darker
corner=reg&(xx>=984)&(sd>-1.5)&(sd<1.0)
C2[corner]=np.where((lum(C)[corner]<lum(C2)[corner])[:,None],C[corner],C2[corner])
clip=lambda gx,gy: np.clip(-((gy-yedge(gx))/np.sqrt(1+pa*pa))-0.6,0,1)   # vanish at the waistband outline
C3=render(C2,clipfn=clip,Lref=lum(C2))
save(C3,'w/s7c_C.png')
print('clothed changed px',(np.abs(C3-C).max(-1)>2).sum(),' bare changed px',(np.abs(B2-B).max(-1)>2).sum())
