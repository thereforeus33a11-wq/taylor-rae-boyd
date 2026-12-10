# s9y: clothed only (found in the final 3x sweep): the shorts' light-blue cuff flap at the thigh front
# (x 917-969, y 1150-1206).
# (1) Under the flap's bottom ink line the tan skin carried a 1 px light halo followed by a 1 px dark ring
#     (x 917-958): C differed from B there although it is the same skin. Those pixels take the bare's skin; the line's
#     own anti-aliasing pixel is re-blended against that skin with its coverage kept (ink never lightened).
# (2) The flap's tip was open: the bottom line stopped at (963,1199), 6 px short of the thigh contour, and a light
#     grey block (the old wide rim band) and a pale-skin "L" filled the corner (x 959-968, y 1197-1203). The bottom
#     line is continued on its own measured course (fit through x 946-962) to meet the contour at (970,1204),
#     tapering slightly; above it the flap face and its 1 px edge highlight are continued; below it the skin and the
#     rim band are the bare's (the rim now starts under the flap tip).
import sys; sys.path.insert(0,'tools')
from lib14 import *
C=load('w/s9x_C.png'); B=load('w/s9x_B.png')
O=C.copy(); L=lum(C); D=np.abs(C-B).max(-1)
# ---- measure the bottom line (before any change) ----
xs=[];cs=[]
for x in range(946,963):
    rows=[y for y in range(1160,1205) if L[y,x]<60 and D[y,x]>20]; r=max(rows)
    seg=np.arange(r-5,r+2); cov=np.clip((150-L[seg,x])/136.0,0,1)
    xs.append(x); cs.append((seg*cov).sum()/cov.sum())
a,b=np.polyfit(xs,cs,1); cth=np.cos(np.arctan(a))
print('line fit y = %.3f x + %.2f'%(a,b))
# ---- (1) halo / dark ring under the line, x 917-958 ----
n1=0
for x in range(917,959):
    rows=[y for y in range(1150,1200) if L[y,x]<60 and D[y,x]>20]
    if not rows: continue
    r=max(rows)
    if not (1155<=r<=1196): continue
    k=r+1
    if L[k,x]<130 and L[k,x]<lum(B[k:k+1,x])[0]-10:       # the line's AA pixel
        nb=L[k+1,x]; c=np.clip((nb-L[k,x])/max(nb-14,1),0,1)
        new=c*np.array(INK,np.float32)+(1-c)*B[k,x]
        if lum(new[None])[0]<=L[k,x]+0.5: O[k,x]=new; n1+=1
        k+=1
    for y in range(k,k+6):
        if D[y,x]>2 and L[y,x]>120 and B[y,x,1]/max(B[y,x,0],1)<0.86:
            O[y,x]=B[y,x]; n1+=1
print('halo/ring px',n1)
# (1b) the same ring along the flap's lower-left corner (x 905-925, y 1140-1170): skin pixels within 3 px of the
# flap's (clothed-only) ink that differ from the bare take the bare's skin; the AA pixels beside them keep their
# luminance (coverage) and take the skin's hue.
ink_c=((L<60)&(D>20)).astype(np.uint8)
near=cv2.dilate(ink_c,np.ones((7,7),np.uint8)).astype(bool)
reg=np.zeros_like(near); reg[1140:1171,905:926]=True
GRc=C[...,1]/np.maximum(C[...,0],1); GRb=B[...,1]/np.maximum(B[...,0],1)
cand=near&reg&(L>120)&(D>2)&(GRb<0.86)&(GRc<0.9)
O[cand]=B[cand]; n1b=int(cand.sum())
nb4=cv2.dilate(cand.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8)).astype(bool)
aa=nb4&~cand&reg&(L>=40)&(L<130)&(D>2)
for y,x in np.argwhere(aa):
    lb=lum(B[y:y+1,x])[0]; c=np.clip((lb-L[y,x])/max(lb-14,1),0,1)
    O[y,x]=c*np.array(INK,np.float32)+(1-c)*B[y,x]; n1b+=1
print('corner ring px',n1b)
# ---- (2) close the tip ----
H0=np.array([172,184,208],np.float32)
def wid(px): return float(np.interp(px,[963,969.5],[3.1,2.3]))
n2=0
for py in range(1192,1208):
    for px in range(959,971):
        ly=a*px+b; ds=(py-ly)*cth; w=wid(px)
        cov=float(np.clip(w/2+0.5-abs(ds),0,1))
        old=C[py,px]
        if L[py,px]<16: continue                                                          # solid ink core stays
        if ds>0:
            base=B[py,px] if px<=968 else old
        else:
            if px<=962 or px>=968: base=old
            else:
                F=C[1188,px]; dd=-ds
                hl=float(np.clip(1-abs(dd-(w/2+1.2))/0.9,0,1))
                base=hl*H0+(1-hl)*F
        new=cov*np.array(INK,np.float32)+(1-cov)*base
        if px>=969 and ds<=0: new=old if lum(old[None])[0]<=lum(new[None])[0] else new   # contour: only darken
        if L[py,px]<100 and lum(new[None])[0]>L[py,px]+0.5:                                # never lighten ink:
            lb=lum(base[None])[0]; c2=np.clip((lb-L[py,px])/max(lb-14,1),0,1)              # keep its coverage
            new=c2*np.array(INK,np.float32)+(1-c2)*base
        if np.abs(new-old).max()>0.5: O[py,px]=new; n2+=1
# rim pixels just below the tip (x 964-972, y 1203-1216) still carried the clothed image's bluer rim: below the line
# the rim is shared skin, so it takes the bare's.
for py in range(1203,1217):
    for px in range(964,973):
        if (py-(a*px+b))*cth>wid(px)/2+0.6 and L[py,px]>150 and np.abs(O[py,px]-B[py,px]).max()>2:
            O[py,px]=B[py,px]; n2+=1
print('tip px',n2)
# (3) the flap's lower-left corner (x 915-920, y 1158-1162): the line thinned to a light break where it turns from
# vertical to diagonal (inherited from her-left v13). The gap is filled with a stroke on the line's own centres
# (darken-only: ink is only added, nothing else changes).
from lib13 import catmull, resample
pts=[(913.5,1150),(914.5,1154),(915.3,1157),(916.6,1159.6),(918.8,1161.8),(921.3,1163.6),(924.0,1165.3)]
cc=np.asarray(catmull(pts,n=16),np.float32); cc=resample(cc,0.1)
n3=0
for py in range(1157,1164):
    for px in range(914,922):
        dm=np.sqrt(((cc-np.array([px,py],np.float32))**2).sum(1)).min()
        cov=float(np.clip(2.6/2+0.5-dm,0,1))
        if cov<=0: continue
        new=cov*np.array(INK,np.float32)+(1-cov)*O[py,px]
        if lum(new[None])[0]<lum(O[py:py+1,px])[0]-0.5: O[py,px]=new; n3+=1
print('corner gap px',n3)
save(O,'w/s9y_C.png'); save(B,'w/s9y_B.png')
x0,y0,x1,y1=900,1150,980,1215
def z(I): s=I[y0:y1,x0:x1]; return np.repeat(np.repeat(s,8,0),8,1)
sep=np.full((8*(y1-y0),6,3),255.0); sep[...,1]=0
save(np.concatenate([z(C),sep,z(O),sep,z(B)],1),'v/items/s9y.png')
