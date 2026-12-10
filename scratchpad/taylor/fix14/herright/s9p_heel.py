# s9p: (a) two far-leg rim pixels in the bare (x 831-832, y 2123/2134) that s9i's gap-fringe pass turned into
# background grey (its same-side test reached the rim through the far leg's open outline) are restored from s9h.
# (b) bare heel back outline and heel corner, rows 2300-2362: s9a's sole stroke began as a straight vertical
# segment at x 699.6 left of the heel line inherited from the clothed image, so the line doubled (light gap at
# x 701) and started with an abrupt tab at y~2305; its x<697.2 cut also clipped the line's outer anti-aliasing
# (rows 2326-2338), and its corner rim was painted on both sides of the line (grey ghost pixels outside the
# corner). Bare foot = clothed foot minus the flip-flop, so the heel line is redrawn as ONE stroke on the clothed
# heel line (measured centre, ~4.5 px), turning through the corner into the bare's sole line (measured centres,
# width tapering to the sole's), background outside, rim inside sampled just past the line.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
from linemeas import centre_width
import reink as RK
C=load('w/s9o_C.png'); B=load('w/s9o_B.png'); Bh=load('w/s9h_B.png')
B2=B.copy()
for (y,x) in [(2123,831),(2134,832)]: B2[y,x]=Bh[y,x]
L=lum(B); Lc=lum(C)
ys=np.arange(2296,2343,2)
cw=np.array([centre_width(Lc[y,692:716],692) for y in ys])
cx=_g1d(cw[:,0],1.0); wv_h=_g1d(cw[:,1],1.5)
pts=[(cx[i],float(y)) for i,y in enumerate(ys)]
pts+=[(700.8,2344.0),(701.7,2346.0),(702.8,2348.2)]
sole_cols=[704,706,708,710,714,718,722,726]
for x in sole_cols:
    c_,w_=centre_width(L[2376:2330:-1,x],0); pts.append((float(x),2376-c_))
print('control',[(round(a,2),round(b,2)) for a,b in pts])
c=np.asarray(catmull([tuple(p) for p in pts],n=16),np.float32); c=resample(c,0.2)
t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); nrm=np.stack([-t[:,1],t[:,0]],1)
# width: the clothed heel line's width, then tapering through the corner to the sole line's (~3.3)
wh=np.interp(c[:,1],ys,wv_h)
s=np.clip((c[:,1]-2334)/(2356.5-2334),0,1)**0.8
wv=wh*(1-s)+3.2*s
j=len(c)//4; side=1 if bgmask(B)[int(round(c[j,1]+nrm[j,1]*6)),int(round(c[j,0]+nrm[j,0]*6))] else -1
print('outside side',side)
x0,x1,y0,y1=688,722,2298,2366
gy,gx=np.mgrid[y0:y1,x0:x1]; P=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float32)
d2=((P[:,None,:]-c[None,:,:])**2).sum(-1); jj=d2.argmin(1); dm=np.sqrt(d2[np.arange(len(P)),jj])
sgn=np.sign(((P-c[jj])*nrm[jj]).sum(1))*side            # +1 outside, -1 inside
ww=wv[jj]; cov=np.clip(ww/2+0.5-dm,0,1)
# beyond the curve's ends the distance is to an end point: no drawing there
endok=(jj>0)&(jj<len(c)-1)
sd=c[jj]-nrm[jj]*side*(ww/2+1.4)[:,None]
rimc=RK.sample(B,sd)
orig=B[y0:y1,x0:x1].reshape(-1,3).astype(np.float32)
bgc=np.array(BGC,np.float32)[None,:]
base=np.where((sgn>0)[:,None],bgc,np.where((dm<ww/2+1.2)[:,None],rimc,orig))
# heel corner: the heel's light 1 px rim turns into the sole's 2 px grey-mauve rim band; blend colour and width
# along the curve (rows 2331-2345) instead of the old abrupt switch at y 2337
tc=np.clip((c[jj,1]-2331)/14.0,0,1)
rcol=(1-tc)[:,None]*np.array([226,211,211],np.float32)+tc[:,None]*np.array([187,174,174],np.float32)
rw=1.2+0.8*tc; u=dm-ww/2
skin=RK.sample(B,c[jj]-nrm[jj]*side*(ww/2+rw+1.6)[:,None])
kr=np.clip(rw-u+0.5,0,1)
zone=(sgn<0)&(c[jj,1]>2326)&(c[jj,1]<2352)&(u<rw+1.2)
zw=(np.clip((c[jj,1]-2326)/3,0,1)*np.clip((2352-c[jj,1])/3,0,1))[:,None]
cb=kr[:,None]*rcol+(1-kr[:,None])*skin
base=np.where(zone[:,None],zw*cb+(1-zw)*base,base)
new=cov[:,None]*INK+(1-cov[:,None])*base
xv=P[:,0]; yv=P[:,1]
a=np.clip((yv-2300)/4.0,0,1)*np.clip((718-xv)/5.0,0,1)
a*=(((dm<ww/2+3.5)|(sgn>0))&endok).astype(np.float32)
out=a[:,None]*new+(1-a[:,None])*orig
B2[y0:y1,x0:x1]=out.reshape(y1-y0,x1-x0,3)
save(B2,'w/s9p_B.png'); save(C,'w/s9p_C.png')
Ln=lum(B2)
for y in range(2300,2348,2): print(y,'B %.2f %.2f | C %.2f %.2f'%(*centre_width(Ln[y,692:716],692),*centre_width(Lc[y,692:716],692)))
for x in range(704,724,2): print('col',x,'%.2f %.2f'%centre_width(Ln[2376:2330:-1,x],0))
up=lambda I:cv2.resize(I[2276:2372,680:740],None,fx=6,fy=6,interpolation=cv2.INTER_NEAREST)
save(np.concatenate([up(B),up(B2),up(C)],1),'v/t89.png')
