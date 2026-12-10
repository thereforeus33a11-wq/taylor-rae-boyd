# t01 (clothed): hem warped to the symmetric curve, skin-side edge re-anti-aliased, skin = new bare render
import sys, json; sys.path.insert(0,sys.path[0])
from geo import *
from aa import *
from scipy import ndimage as ndi
D=sys.path[0]+'/..'
C0=L(D+'/work/clothed_clean.png'); B0=L(D+'/work/bare_clean.png'); B1=L(D+'/stages2/B_t01.png')
T=json.load(open(D+'/r2/targets.json')); c=T['c']
xe=np.array(T['xe'],float)
def smoothstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- 1. visible skin elsewhere: swap the skin part of every clothed pixel (unmix with old bare) ----------
diff=np.abs(C0-B0).max(2)
garm=diff>40                       # garment (or its line) clearly differs from the bare skin
skinv=diff<1.5
Z=np.load(D+'/stages2/t01_Z.npy')
reg=cv2.dilate(Z.astype(np.uint8),np.ones((5,5),np.uint8))>0
_,idx=ndi.distance_transform_edt(~garm,return_indices=True)
G=C0[idx[0],idx[1]]
d=G-B0; a=np.clip(((C0-B0)*d).sum(2)/np.maximum((d*d).sum(2),1.0),0,1)
a=np.where(skinv,0.0,np.where(garm,1.0,a))
C1=C0+(1-a)[...,None]*(B1-B0)*reg[...,None]
# ---------- 2. hem warp (vertical, per column) ----------
def warp_side(img, xs_img, Eold, Enew):
    out=img.copy()
    for xi,eo,en in zip(xs_img,Eold,Enew):
        dlt=en-eo
        if abs(dlt)<0.05: continue
        ys=np.arange(int(en)-90,int(en)+6)
        dd=en-ys
        k=1-smoothstep(6,75,dd)
        src=ys-dlt*k
        col=img[:,xi]
        for ch in range(3):
            out[ys,xi,ch]=np.interp(src,np.arange(H),col[:,ch])
    return out
xL=xe.astype(int); xR=np.round(2*c-xe).astype(int)
EL=np.array(T['EL']); ER=np.array(T['ER']); eLs=np.array(T['eLs']); eRs=np.array(T['eRs'])
Cw=warp_side(C0,xL,eLs,EL); Cw=warp_side(Cw,xR,eRs,ER)
# ---------- 3. re-edge the skin side of the leg-opening line along E ----------
EfL=interp_fn(xe,EL); EfR=interp_fn(2*c-xe[::-1],ER[::-1])
C2=C1.copy()
def reedge(xa,xb,Ef):
    y0=int(min(Ef(np.arange(xa,xb+1))))-8; y1=int(max(Ef(np.arange(xa,xb+1))))+8
    cov=cov_below_curve(Ef,xa,xb,y0,y1)        # 1 = skin side (y > E)
    for j,x in enumerate(range(xa,xb)):
        col=Cw[y0:y1,x]; e=float(Ef(np.array([x+0.5]))[0])
        # ink colour of this column: darkest pixel just above the edge
        k0=max(int(e)-y0-5,0); k1=max(int(e)-y0+1,1)
        seg=col[k0:k1]; ink=seg[seg.mean(1).argmin()] if len(seg) else np.array([22,14,14.])
        if ink.mean()>70: ink=np.array([22,14,14.])
        for i,y in enumerate(range(y0,y1)):
            cg=1-cov[i,j]
            if cg>=0.999:
                px=Cw[y,x]
                if (y+0.5)>e-1.4 and px.mean()>ink.mean()+12: px=ink
                elif (y+0.5)>e-5 and px[0]>px[2]+25 and px.mean()>90: px=ink   # stray skin pixel inside the line
                C2[y,x]=px
            elif cg<=0.001:
                C2[y,x]=B1[y,x]
            else:
                C2[y,x]=cg*ink+(1-cg)*B1[y,x]
reedge(int(xL.min()),int(xL.max())+1,EfL)
reedge(int(xR.min()),int(xR.max())+1,EfR)
# the warped denim above the re-edged band
for xs_,Ef in ((range(int(xL.min()),int(xL.max())+1),EfL),(range(int(xR.min()),int(xR.max())+1),EfR)):
    for x in xs_:
        e=float(Ef(np.array([x+0.5]))[0])
        ys=np.arange(int(e)-90,int(e)-9)
        C2[ys,x]=Cw[ys,x]
S(C2,D+'/stages2/C_t01.png')
print('clothed done')
