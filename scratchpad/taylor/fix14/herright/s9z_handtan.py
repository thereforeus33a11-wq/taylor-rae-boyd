# s9z: DECISIONS I (user correction): in the BARE image the hand is fully tan, the same tan as the forearm, from the
# wrist to the fingertips. The glove tan (pale wrist band and pale back of the hand to just past the base knuckles) is
# removed: the pale skin is converted to tan with its form shading kept (per-channel ratio measured across the wrist and
# knuckle tan lines: lit tan / lit pale = 0.935, 0.771, 0.758, the same at both lines), so the knuckle bumps, tendons
# and the shadow side stay; the 1-2 px tan-line step pixels are converted by their pale share; the outline's inner
# anti-aliasing gets the same conversion for its skin share (only darkening; the ink itself is untouched).
# Clothed image unchanged (red fingerless glove; the fingers outside it were already tan in both).
import sys; sys.path.insert(0,'tools')
from lib14 import *
B=load('w/s9y_B.png'); C=load('w/s9y_C.png')
L=lum(B); GR=B[...,1]/np.maximum(B[...,0],1)
x0,y0,x1,y1=700,1040,850,1272
sub=(L[y0:y1,x0:x1]>=100).astype(np.uint8)
n,lab=cv2.connectedComponents(sub,connectivity=4)
I=np.zeros(L.shape,bool); I[y0:y1,x0:x1]=lab==lab[1150-y0,775-x0]
assert not I[1150,705] and not I[1100,710]
S_=sat(B)
core=I&(GR>0.765)&(L>120)&(S_>=45)          # pale skin; the low-saturation rim band on the forearm edge stays
core[:1057]=False                            # the wrist tan line is at y 1059-1061; the forearm above is shared skin
# drop stray isolated 'pale' specks in the tan forearm/fingers (small components)
n2,lab2,st2,_=cv2.connectedComponentsWithStats(core.astype(np.uint8),connectivity=8)
keep=np.zeros(n2,bool); keep[1:]=st2[1:,4]>=200
core=keep[lab2]
print('core pale px',core.sum(),'components kept',keep.sum())
r=np.array([0.935,0.771,0.758],np.float32)
f=np.zeros(L.shape,np.float32); f[core]=1
# tan-line step pixels (the 2-3 px ramp on both sides of each tan line): their pale share from the local G/R of the
# deep pale and the tan beside them
dil=cv2.dilate(core.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
deep=cv2.erode(core.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
tanpx=I&~dil&(L>120)
for y,x in np.argwhere(dil&I&~deep):
    ya,yb,xa,xb=max(y-6,0),y+7,max(x-6,0),x+7
    gt=GR[ya:yb,xa:xb][tanpx[ya:yb,xa:xb]]
    if len(gt)<3: continue                      # no tan nearby: an edge against the outline, keep f (1 in the core)
    gp=GR[ya:yb,xa:xb][deep[ya:yb,xa:xb]]
    if len(gp)<3: gp=GR[ya:yb,xa:xb][core[ya:yb,xa:xb]]
    p,t=np.median(gp),np.median(gt)
    f[y,x]=np.clip((GR[y,x]-t)/max(p-t,1e-3),0,1)
# the outline's inner AA (L<100) beside the pale core: convert its skin share
aa=cv2.dilate(core.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8)).astype(bool)&(L<100)&(L>=30)
aa[:1050]=False
for y,x in np.argwhere(aa):
    ya,yb,xa,xb=max(y-3,0),y+4,max(x-3,0),x+4
    ls=np.median(L[ya:yb,xa:xb][core[ya:yb,xa:xb]])
    f[y,x]=np.clip((L[y,x]-14)/max(ls-14,1),0,1)
fac=1-f[...,None]*(1-r)
B2=B*fac
# shading continuity across the old tan lines: the back of the hand had its own form shading (s5f) that met the tan
# fingers / forearm only through the tone step; now that the tone is the same, any shading step there would show as a
# glove-shaped edge. Per column, the converted hand side is scaled to the tan side's level at the old line, the
# correction fading out over 14 px into the hand (the forearm and the fingers are shared with the clothed image and
# stay as they are).
L2=lum(B2)
def seam(lower):
    q=np.full(W,np.nan,np.float32); yl=np.full(W,-1)
    for x in range(712,840):
        ys_=np.nonzero(core[:,x])[0]
        if len(ys_)==0: continue
        y=ys_.max() if lower else ys_.min()
        sgn=1 if lower else -1                  # direction from the line into the tan side
        tan=[L2[y+sgn*k,x] for k in range(2,6) if I[y+sgn*k,x] and not dil[y+sgn*k,x] and L2[y+sgn*k,x]>120]
        hnd=[L2[y-sgn*k,x] for k in range(2,6) if core[y-sgn*k,x] and L2[y-sgn*k,x]>120]
        if len(tan)>=3 and len(hnd)>=3: q[x]=np.median(tan)/np.median(hnd); yl[x]=y
    return q,yl
G=np.ones((H,W),np.float32)
for lower in (True,False):
    q,yl=seam(lower)
    ok=np.isfinite(q); xs_=np.nonzero(ok)[0]
    if len(xs_)<3: continue
    qs=np.interp(np.arange(W),xs_,q[xs_]); qs=np.convolve(qs,np.ones(5)/5,'same')
    ys_=np.interp(np.arange(W),xs_,yl[xs_].astype(float))
    print('lower' if lower else 'upper','seam q range %.3f-%.3f over x %d-%d'%(q[ok].min(),q[ok].max(),xs_.min(),xs_.max()))
    for x in range(xs_.min()-2,xs_.max()+3):
        for k in range(0,15):
            y=int(round(ys_[x]))-(k if lower else -k)
            if not (dil[y,x] and I[y,x]): continue
            w=max(0.0,1-k/14.0)
            G[y,x]*=1+(qs[x]-1)*w
B2=B2*G[...,None]
B2=np.minimum(B2,B)                               # never lighter than before (ink and AA safe)
# wrist: the old tan line's 2-3 ramp rows (1057-1060) are interpolated between the forearm (1056) and the hand (1061)
for x in range(744,801):
    if not (I[1056,x] and I[1061,x]) or L[1056,x]<120 or lum(B2[1061:1062,x])[0]<120: continue
    for y in range(1057,1061):
        if not I[y,x] or L[y,x]<120: continue
        t=(y-1056)/5.0; B2[y,x]=(1-t)*B2[1056,x]+t*B2[1061,x]
# the forearm's back-edge rim band was interrupted at the old wrist tan line (x 741-745, y 1059-1066: the pale hand's
# edge ramp); bridged column-wise between the clean rim rows 1058 and 1067
for x in range(741,746):
    a_,b_=B2[1058,x].copy(),B2[1067,x].copy()
    if lum(a_[None])[0]<90 or lum(b_[None])[0]<90: continue
    for y in range(1059,1067):
        if L[y,x]<60: continue
        t=(y-1058)/9.0; B2[y,x]=np.minimum((1-t)*a_+t*b_, B2[y,x]) if lum(((1-t)*a_+t*b_)[None])[0]<lum(B2[y:y+1,x])[0] else (1-t)*a_+t*b_
# clothed: the 1-2 px light line above the glove cuff's top outline (it matched the bare's old tan-line ramp) becomes
# the forearm's tan, as in the bare now
C2=C.copy(); Lc=lum(C)
for x in range(744,801):
    for y in (1057,1058):
        if Lc[y,x]>150 and C[y,x,0]>C[y,x,2]+25 and (Lc[y+1,x]<130 or Lc[y+2,x]<60):
            C2[y,x]=C[1056,x]
# leftover unconverted specks (low-saturation pale pixels the core test skipped) inside the hand: a pixel clearly
# greener/lighter than its 5x5 neighbourhood takes the neighbourhood's median colour
Lb=lum(B2); GRb=B2[...,1]/np.maximum(B2[...,0],1)
nearink=cv2.dilate((Lb<90).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
ns=0
for y,x in np.argwhere(I&(Lb>120)&~nearink):
    if y<1057: continue
    blk=B2[y-2:y+3,x-2:x+3].reshape(-1,3); gr=blk[:,1]/np.maximum(blk[:,0],1)
    if GRb[y,x]-np.median(gr)>0.04: B2[y,x]=np.median(blk,axis=0); ns+=1
print('specks',ns)
# bare only: a 1 px light halo (L ~200 on tan ~172) ran just outside the hand's front outline on the hip skin
# (y 1112-1201; in the clothed image the glove edge lies further out there). Halo pixels become the hip skin beside
# them; the line's AA pixel keeps its coverage, re-blended against that skin (never lighter).
Lb=lum(B2); nh=0
for y in range(1112,1202):
    xs_=[x for x in range(790,842) if Lb[y,x]<60]
    if not xs_: continue
    e=max(xs_); T=np.median(B2[y,e+4:e+9],axis=0); LT=lum(T[None])[0]
    if LT<150: continue
    halo=[k for k in (1,2,3) if Lb[y,e+k]>LT+6]
    for k in halo: B2[y,e+k]=T; nh+=1
    if halo and Lb[y,e+1]<LT-6:
        Lh=max(Lb[y,e+k] for k in halo); c=np.clip((Lh-Lb[y,e+1])/max(Lh-14,1),0,1)
        new=c*np.array(INK,np.float32)+(1-c)*T
        if lum(new[None])[0]<=Lb[y,e+1]+0.5: B2[y,e+1]=new
print('front-edge halo px',nh)
# skin that shows in both images stays identical: inside the hand/forearm region, wherever the clothed image shows
# skin (not the glove, not next to clothed-only ink), the bare takes the clothed pixel
Lc=lum(C2); dC=np.abs(C2-B).max(-1)
GRc=C2[...,1]/np.maximum(C2[...,0],1)
inkc=((Lc<90)&(dC>20)).astype(np.uint8); nearc=cv2.dilate(inkc,np.ones((5,5),np.uint8)).astype(bool)
Sh=I&(GRc>0.5)&(Lc>110)&(C2[...,0]>C2[...,2]+25)&~nearc
print('shared px set from clothed',(Sh&(np.abs(C2-B2).max(-1)>0.5)).sum())
B2[Sh]=C2[Sh]
C=C2
print('changed px',(np.abs(B2-B).max(-1)>0.5).sum())
save(B2,'w/s9z_B.png'); save(C,'w/s9z_C.png')
def z(I_,s): t=I_[y0:y1,x0:x1]; return np.repeat(np.repeat(t,s,0),s,1)
sep=np.full(((y1-y0)*2,6,3),255.0); sep[...,1]=0
save(np.concatenate([z(C,2),sep,z(B,2),sep,z(B2,2)],1),'v/items/s9z.png')
