# s9j: (1) hair-tip beads: three back hair tips (579,850), (638,875), (680,886) ended in a detached grey dot after a
# lighter pixel (the restored v12 tip halo). Each tip's last few px are redrawn as one tapered stroke continuing the
# measured stroke direction from a solid point S to a point E, over the background (only neutral/ink pixels near the
# end segment are replaced; hair fill is kept). (2) The fringe/bump cleanup of s9e/s9g re-run on the outer hair
# strand in front of the face (x >= 978), which the face exclusion box had covered; the face profile stays excluded.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import stroke
BG=np.array([201,201,202],np.float32)
def retip(I,S,E,w0,ink=None,reach=3.2,feather=1.2):
    S=np.array(S,float); E=np.array(E,float); u=(E-S)/np.linalg.norm(E-S); Ln=np.linalg.norm(E-S)
    x0,y0=int(min(S[0],E[0]))-6,int(min(S[1],E[1]))-6; x1,y1=int(max(S[0],E[0]))+7,int(max(S[1],E[1]))+7
    gy,gx=np.mgrid[y0:y1,x0:x1].astype(float); px=gx+0.5; py=gy+0.5
    t=(px-S[0])*u[0]+(py-S[1])*u[1]; tc=np.clip(t,0,Ln)
    dist=np.hypot(px-(S[0]+tc*u[0]),py-(S[1]+tc*u[1]))
    sub=I[y0:y1,x0:x1]; Ls=lum(sub); Ss=sat(sub)
    if ink is None: ink=sub[np.unravel_index(np.argmin(Ls+1000*(dist>2)),Ls.shape)]
    zone=(dist<=reach)&(t>=-0.5)&(t<=Ln+2.5)&(Ss<40)
    wz=np.clip((t+0.5)/feather,0,1)*zone                     # feather in after S
    pts=np.stack([S+u*s for s in np.linspace(-1.0,Ln,12)])
    ws=np.interp(np.linspace(-1.0,Ln,12),[-1.0,0,Ln],[w0,w0,0.15])
    a=stroke(pts,ws)[y0:y1,x0:x1]
    new=BG*(1-a[...,None])+ink*a[...,None]
    # keep anything darker that is part of the other converging outline before S (t<0 handled by wz)
    O=I.copy(); O[y0:y1,x0:x1]=sub*(1-wz[...,None])+new*wz[...,None]
    return O
C=load('w/s9i_C.png'); B=load('w/s9i_B.png')
tips=[((578.4,848.5),(579.9,852.6),1.55),((636.7,872.5),(639.7,876.1),1.8),((679.6,885.4),(684.0,888.0),2.0)]
for S,E,w in tips:
    C=retip(C,S,E,w); B=retip(B,S,E,w)
# (2) outer strand in front of the face
from s9e_fringe import fringe
from s9g_bumps import bumps
ex=np.ones((H,W),bool); ex[240:480,978:1030]=False
for nm in ['C','B']:
    I=C if nm=='C' else B
    F=fringe(I,ex); I[F]=BG
    F2=bumps(I,ex); I[F2]=BG
    print(nm,'strand fringe px',F.sum(),'bumps',F2.sum())
save(C,'w/s9j_C.png'); save(B,'w/s9j_B.png')
